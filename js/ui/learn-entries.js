// Two more ways into the coach (learn-mode.js), each a LearnSong with its own way in,
// its own plan and its own way out. The rounds, the check-ins and the decision tree are
// LearnSong's. Design: docs/learn-song-coach.md, "What was built".
//
// LearnSpot: from Drum Hero's results, "Practise with the coach" works the bars that
//   cost the most, hardest first, each with a bar of run-up. It starts a notch or two
//   under the speed of the run and works up to that speed. No plan to read first: it
//   starts straight on the first spot. When the spots are done it offers Back to Drum
//   Hero (the same results), Play the song again, or Learn the rest of the song.
// LearnLesson: "Learn with the coach" on a course lesson. A lesson of up to four bars is
//   one step: listen, then play it slowly, then up the speed ladder. It is broken into
//   bars only when the player has a tough time, as LearnSong does. Longer lessons go
//   four bars at a time, then all together. When it's learned, the next lesson in the
//   course is one tap away. Progress is saved per lesson, under its id, like a song's.
//
// d, on top of LearnSong's: { learn(p, back), hero(p), replay(p), nextLesson(p) }.

import { store } from './store.js';
import { LearnSong, NOTCHES, startSpeed, av } from './learn-mode.js';
import * as voice from './voice.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pct = (v) => `${Math.round(v * 100)}%`;
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const WORDS = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'];
const word = (n) => WORDS[n] || String(n);

/** The notch under a speed on the coach's ladder (never under the slowest). */
const notchUnder = (v) => NOTCHES.slice().reverse().find((x) => x < v - 1e-6) ?? NOTCHES[0];
/** The ladder's notch at or under a speed (Drum Hero has the same speeds, but to be safe). */
const notchAt = (v) => NOTCHES.slice().reverse().find((x) => x <= v + 1e-6) ?? NOTCHES[0];

/**
 * Where to start a spot from a run: a notch under the speed it was played at, two when
 * most of its notes went wrong. Never above the run's speed, never under 50%.
 * spot: { ok, total } (notes on time / notes in the bars); speed: the run's.
 */
export function spotSpeed(spot, speed) {
  const run = notchAt(speed);
  let s = notchUnder(run);
  if (spot.total && spot.ok / spot.total < 0.5) s = notchUnder(s);
  return Math.min(run, s);
}

// ---------------- Practise this spot ----------------

export class LearnSpot extends LearnSong {
  /**
   * spots: [{ from, to, what, ok, total }] the hardest first: bar indexes, and what went
   * wrong there ("4 missed · 2 off the beat"); run: { speed } of the Drum Hero run.
   */
  constructor(d, p, back, spots, run) {
    super(d, p, back);
    this.run = run;
    this.goal = notchAt(run.speed);
    this.spots = spots.map((s) => ({ ...s, a: Math.max(0, s.from - 1), z: s.to, speed: spotSpeed(s, run.speed) }));
    this.at = 0;
    this.done = new Set();
    this.parked = new Set();
    this.fresh = true; // the first look starts the first spot, with no plan to read
    // The song's own plan picks these bars as tricky spots from now on.
    const hard = spots.flatMap((s) => Array.from({ length: s.to - s.from + 1 }, (_, k) => s.from + k));
    const all = store.get('learn') || {};
    this.prog.hard = [...new Set([...(this.prog.hard || []), ...hard])].slice(-12);
    all[p.id] = this.prog;
    store.set('learn', all);
  }

  get song() { return this.p.songRef?.full === this.p; }
  _label(s) { return cap(this._bars(s.from, s.to)); }

  _step(k) {
    const s = this.spots[k], run = this.run.speed;
    const ahead = s.a < s.from;
    return {
      id: `fix:${s.a}-${s.z}`, kind: 'spot', a: s.a, z: s.z, why: this._bars(s.from, s.to), rating: 6,
      speed: s.speed, target: this.goal,
      first: (sp) => `${ahead ? 'A bar of run-up first, then the hard part. ' : ''}Let’s loop ${s.from === s.to ? 'it' : 'them'} at ${pct(sp)}${sp < run ? `, under the ${pct(run)} you played it at` : ''}, then work back up to ${this.goal < 1 ? pct(this.goal) : 'full speed'}.`,
    };
  }

  /** Spot k: its first ask. */
  go(k, lead = '') {
    this.at = k;
    this.begin(-1, lead, this._step(k));
  }

  /** The next spot not yet done or parked after k, then parked ones; -1 when none are left. */
  _nextSpot(k = this.at) {
    const n = this.spots.length;
    for (let j = 1; j <= n; j++) { const i = (k + j) % n; if (!this.done.has(i) && !this.parked.has(i)) return i; }
    for (let j = 1; j <= n; j++) { const i = (k + j) % n; if (!this.done.has(i) && i !== k) return i; }
    return -1;
  }

  _where() {
    return this.spots.length > 1 ? `Hardest bars · ${this.at + 1} of ${this.spots.length}` : 'Hardest bars';
  }

  _barHTML() {
    return `<div class="lc-bar" aria-hidden="true">${this.spots.map((s, i) =>
      `<i class="${this.done.has(i) ? 'd' : this.parked.has(i) ? 'p' : ''}${i === this.at ? ' n' : ''}"></i>`).join('')}</div>`;
  }

  /** The spots, in place of the song's plan: shown when the player steps out of a spot. */
  renderSetup(pm) {
    this.pm = pm;
    if (this.fresh) {
      this.fresh = false;
      const n = this.spots.length, s = this.spots[0];
      const lead = n > 1 ? `${cap(word(n))} spots cost you the most in that run. The worst first: ${this._bars(s.from, s.to)}${s.what ? `, ${esc(s.what)}` : ''}.`
        : `${this._label(s)} cost you the most in that run${s.what ? `: ${esc(s.what)}` : ''}.`;
      this.go(0, lead);
      return true;
    }
    const left = this.spots.length - this.done.size;
    const line = this.planLine || (left ? 'These are the bars that cost you the most in that run. Pick one, or carry on where we were.'
      : `That’s every spot done. Play the ${this.song ? 'song' : 'lesson'} again and see the difference.`);
    const rows = this.spots.map((s, i) => {
      const done = this.done.has(i), parked = this.parked.has(i);
      return `<li><button class="lc-step${done ? ' is-done' : ''}${parked ? ' is-parked' : ''}${i === this.at ? ' is-now' : ''}" data-lspot="${i}">
        <span class="lc-n">${done ? '✓' : parked ? '…' : i === this.at ? '▶' : i + 1}</span><span class="lc-what"><b>${this._label(s)}</b><small>${esc(s.what || 'From your run')}${parked ? ' · parked for later' : ''}</small></span></button></li>`;
    }).join('');
    const card = $('playCard');
    card.className = 'play-card is-learn';
    card.innerHTML = `
      <div class="lc-head">${av(this._mood(`plan:${line}`, left ? 'lets-try' : 'cheer'))}<div><h2>The hardest bars</h2><p>${this.done.size} of ${this.spots.length} done · from your Drum Hero run</p></div>${voice.voiceButton()}</div>
      ${this._barHTML()}
      <p class="lc-line">${line}</p>
      <ol class="lc-steps">${rows}</ol>
      <div class="pc-actions"><button class="text-btn" data-l="whole">${this.song ? 'Learn the whole song' : 'Learn the whole lesson'}</button>
        <button class="text-btn" data-l="hero">Back to Drum Hero</button>
        ${left ? '<button class="btn-start" data-l="go">Carry on</button>' : `<button class="btn-start" data-l="replay">Play the ${this.song ? 'song' : 'lesson'} again</button>`}</div>`;
    card.hidden = false;
    card.onclick = (e) => this._click(e);
    this._speak(`plan:${line}`, line);
    pm._renderTop();
    return true;
  }

  _click(e) {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.lspot) return this.go(Number(b.dataset.lspot));
    const a = b.dataset.l;
    if (a === 'go') { const k = this.done.has(this.at) ? this._nextSpot() : this.at; return this.go(k < 0 ? this.at : k); }
    if (a === 'nextspot') return this.go(this.cur.nextSpot);
    if (a === 'hero') return this.d.hero(this.p);
    if (a === 'replay') return this.d.replay(this.p);
    if (a === 'whole') return this.d.learn(this.p, this.back);
    if (a === 'again') return this.again(`Once more at ${this.goal < 1 ? pct(this.goal) : 'full speed'}, for the fun of it.`, [], this.goal);
    return super._click(e);
  }

  /** A spot is done: tick it, and point at the next one or the way back. */
  stepDone(line) {
    const c = this.cur;
    clearTimeout(this._stopT);
    this.d.transport.stop();
    c.phase = 'done';
    this.done.add(this.at);
    this.parked.delete(this.at);
    const sp = c.round?.speed ?? 1;
    if (sp < 1) line = line.replace('at full speed', `at ${pct(sp)}`);
    const n = this._nextSpot();
    c.nextI = null;
    c.nextSpot = n;
    c.line = `${line} ${n >= 0 ? `Next: ${this._bars(this.spots[n].from, this.spots[n].to)}.`
      : `${this.spots.length > 1 ? 'That’s all the hard spots done.' : 'That spot’s sorted.'} Now play the ${this.song ? 'song' : 'lesson'} again and hear the difference.`}`;
    this.render();
    this.pm._renderTop();
  }

  _doneHTML() {
    const c = this.cur;
    const acts = c.nextSpot >= 0
      ? `<button class="text-btn" data-l="again">Play it again</button><button class="text-btn" data-l="hero">Back to Drum Hero</button>
        <button class="btn-start" data-l="nextspot">Next: ${this._bars(this.spots[c.nextSpot].from, this.spots[c.nextSpot].to)}</button>`
      : `<button class="text-btn" data-l="whole">${this.song ? 'Learn the rest of the song' : 'Learn the whole lesson'}</button><button class="text-btn" data-l="hero">Back to Drum Hero</button>
        <button class="btn-start" data-l="replay">Play the ${this.song ? 'song' : 'lesson'} again</button>`;
    return `<p class="lc-done"><span>✓</span> ${this._label(this.spots[this.at])} done</p><div class="lc-acts">${acts}</div>`;
  }

  /** Park a spot: on to the next, or back to the list when it was the last. */
  park() {
    this.parked.add(this.at);
    const n = this._nextSpot();
    if (n < 0 || this.parked.has(n)) return this.showPlan('Parked. Some bars take a few days: come back to them another time.');
    this.go(n, 'Parked for later.');
  }
}

// ---------------- A course lesson ----------------

/** A lesson's start: slow (50%, or 75% for an easy one), but never under about 50 BPM. */
function lessonSpeed(rating, level, bpm) {
  let s = rating >= 6 || level >= 5 ? 0.5 : 0.75;
  while (s < 1 && bpm * s < 50) s = NOTCHES.find((v) => v > s);
  return s;
}

/** The plan for a lesson: up to four bars is one step; longer goes four at a time, then all together. */
export function lessonSteps(p, bars) {
  const n = p.model.measures.length, bpm = p.model.tempo.bpm, level = p.difficulty || 1;
  const rate = (a, z) => Math.max(0, ...bars.slice(a, z + 1).map((b) => b.rating));
  const one = (a, z, why, extra = {}) => ({
    id: `lesson:${a}-${z}`, kind: 'lesson', a, z, why, rating: rate(a, z), speed: lessonSpeed(rate(a, z), level, bpm),
    first: (sp) => (extra.together ? `Now all ${word(n)} bars together, at ${pct(sp)}.`
      : `Let’s loop ${a === z ? 'it' : 'these bars'} at ${pct(sp)}. Once it feels easy, we’ll go up a notch.`),
    ...extra,
  });
  if (n <= 4) return [one(0, n - 1, p.title)];
  const steps = [];
  for (let a = 0; a < n; a += 4) {
    const z = Math.min(n - 1, a + 3);
    steps.push(one(a, z, z === a ? `bar ${a + 1}` : `bars ${a + 1}–${z + 1}`));
  }
  const whole = one(0, n - 1, `all ${word(n)} bars together`, { together: true });
  whole.speed = Math.max(...steps.map((s) => s.speed), 0.75);
  return [...steps, whole];
}

export class LearnLesson extends LearnSong {
  constructor(d, p, back) {
    super(d, p, back);
    this.steps = lessonSteps(p, this.plan.bars);
    if (!(this.prog.step < this.steps.length)) this.prog.step = 0;
  }

  get learned() { return this.steps.every((s) => this._st(s).done); }
  get songFull() { const f = this.p.songRef?.full; return f && f !== this.p && f.model ? f : null; }

  _where(c) {
    return this.steps.length > 1 ? `Step ${c.i + 1} of ${this.steps.length}` : 'Lesson';
  }

  renderSetup(pm) {
    this.pm = pm;
    const n = this.p.model.measures.length;
    const done = this.steps.filter((s) => this._st(s).done).length;
    const at = this.prog.step, step = this.steps[at];
    const ladder = NOTCHES.filter((v) => v >= step.speed).map(pct).join(', ').replace(/100%$/, 'full speed');
    const line = this.planLine || (this.learned ? 'You’ve learned this one. Play it again as often as you like, or go on to the next lesson.'
      : this.returning ? `Welcome back. We’ll pick up at ${esc(step.why)}${this._st(step).speed ? `, at ${pct(this._st(step).speed)}` : ''}.`
        : done ? `Next: ${esc(step.why)}.`
          : `Here’s how we’ll learn it. First you listen. Then you play it slowly, and we speed it up a notch at a time: ${ladder}. After each round you tell me how it felt.${this.steps.length > 1 ? ` It’s ${word(n)} bars, so we’ll take four at a time, then put them together.` : ''}`);
    const m = this.d.ekit.midi;
    const kit = !this.d.ekit.supported || m.connected ? ''
      : '<p class="pc-kit">No kit connected: after each round you tell me how it felt. <button class="text-btn" data-a="connect">Connect kit</button> <button class="text-btn" data-a="keys">Use the keyboard</button></p>';
    const rows = this.steps.length < 2 ? '' : `<ol class="lc-steps">${this.steps.map((s, i) => {
      const st = this._st(s);
      const mark = st.done ? '✓' : st.parked ? '…' : i === at ? '▶' : String(i + 1);
      return `<li><button class="lc-step${st.done ? ' is-done' : ''}${st.parked ? ' is-parked' : ''}${i === at ? ' is-now' : ''}" data-lstep="${i}">
        <span class="lc-n">${mark}</span><span class="lc-what"><b>${esc(cap(s.why))}</b><small>${s.together ? 'Together' : 'Listen, then slow to full speed'} · from ${pct(s.speed)}${st.parked ? ' · parked for later' : ''}${st.best != null ? ` · best ${st.best}%` : ''}</small></span></button></li>`;
    }).join('')}</ol>`;
    const best = this._st(this.steps[0]).best;
    const card = $('playCard');
    card.className = 'play-card is-learn';
    card.innerHTML = `
      <div class="lc-head">${av(this._mood(`plan:${line}`, this.learned ? 'cheer' : 'hello'))}<div><h2>Learn this lesson</h2><p>${esc(this.p.title)} · ${n} bars${this.steps.length > 1 ? ` · ${done} of ${this.steps.length} steps done` : this.learned ? ' · learned' : ''}${this.steps.length < 2 && best != null ? ` · best ${best}%` : ''}</p></div>${voice.voiceButton()}</div>
      ${this.steps.length > 1 ? this._barHTML(at) : ''}
      <p class="lc-line">${line}</p>
      ${rows}
      ${kit}
      <div class="pc-actions"><button class="text-btn" data-l="exit">Leave the coach</button>${done ? '<button class="text-btn" data-l="reset">Start over</button>' : ''}
        ${this.songFull ? '<button class="text-btn" data-l="whole">Learn the whole song</button>' : ''}
        ${this.learned && this.d.nextLesson(this.p) ? '<button class="text-btn" data-l="nextlesson">Next lesson</button>' : ''}
        <button class="btn-start" data-l="go">${this.learned ? 'Play it again' : done || this.returning ? 'Carry on' : 'Start'}</button></div>`;
    card.hidden = false;
    card.onclick = (e) => this._click(e);
    this._speak(`plan:${line}`, line);
    pm._renderTop();
    return true;
  }

  _click(e) {
    const b = e.target.closest('button');
    const a = b?.dataset.l;
    if (a === 'go' && this.learned) return this.begin(this.steps.length - 1);
    if (a === 'whole') return this.d.learn(this.songFull, this.back);
    if (a === 'nextlesson') { const n = this.d.nextLesson(this.p); if (n) this.d.learn(n, `#/p/${encodeURIComponent(n.id)}`); return; }
    return super._click(e);
  }

  /** A fresh step starts by listening; "Skip listening" goes straight to playing it slowly. */
  begin(i, lead = '', fix = null) {
    const step = fix || this.steps[i];
    const st = this._st(step);
    const fresh = !fix && !st.speed && !st.done && !step.together;
    super.begin(i, lead, fix);
    if (!fresh) return;
    const sp = startSpeed(step), pre = `${lead ? `${lead} ` : ''}`;
    const turn = (why) => this.ask(this.roundAt(sp), `${why}${step.a === step.z ? 'This bar' : 'These bars'} at ${pct(sp)}. Once it feels easy, we’ll go up a notch.`,
      [{ label: 'I know this', run: () => this.skip() }]);
    this.listen(`${pre}First, have a listen. The drums play it at ${pct(sp)} while you follow the score and air-drum on your legs. Then it’s your turn, at the same speed.`, [
      { label: 'Skip listening', run: () => turn('Straight in, then. ') },
      { label: 'I know this', run: () => this.skip() },
    ]);
  }

  /** The last step done: the lesson is learned, and the next one in the course is a tap away. */
  stepDone(line) {
    super.stepDone(line);
    const c = this.cur;
    if (c.i < 0 || c.nextI >= 0) return;
    if (!this.learned) return;
    this.prog.learned = Date.now();
    this._save();
    const next = this.d.nextLesson(this.p);
    c.next = next;
    c.line = `${line} That’s the lesson learned.${next ? ` Next in the course: ${esc(next.title)}.` : ''}`;
    this.render();
  }

  _doneHTML() {
    const c = this.cur;
    if (c.i < 0 || c.nextI >= 0 || !this.learned) return super._doneHTML();
    return `<p class="lc-done"><span>✓</span> Lesson learned</p>
      <div class="lc-acts"><button class="text-btn" data-l="again">Play it again</button><button class="text-btn" data-l="exit">Back to the lesson</button>
        ${c.next ? '<button class="btn-start" data-l="nextlesson">Next lesson</button>' : '<button class="btn-start" data-l="plan">Done</button>'}</div>`;
  }
}
