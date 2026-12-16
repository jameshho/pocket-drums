// The song coach: learn a full song a piece at a time, in Drum Hero. Design and the
// open questions it answers: docs/learn-song-coach.md.
//
// The plan comes from core/song-analysis.js: each section's groove, its tricky spots
// (with a bar of run-up), the whole section, the join into it, then the whole song with
// the recording. Each step loops (PlayMode's practice loop) at a starting speed set by
// how hard it is. Two passes at 90 % or more move it one notch faster; at full speed
// that's the step done. Two passes under 70 % make it easier, one rung at a time:
// slower, then the hardest bar alone, then listening, then parking it for later.
// With no kit there's no score, so the player says how each pass went.
//
// It is a guide for PlayMode (play-mode.js: opts, entered, renderSetup, renderPractice,
// started, finished, key, frame, left, leave), like calibrate.js.
// Saved: store 'learn' → { [songId]: { step, at, hard: [bars], steps: { [stepId]: { speed, done, parked, best } } } }

import { store } from './store.js';
import { summarize } from '../input/judge.js';
import { LANE_NAME } from '../input/midi-kit.js';
import { analyseSong } from '../core/song-analysis.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const NOTCHES = [0.5, 0.75, 0.9, 1];
const pct = (v) => `${Math.round(v * 100)}%`;
const PASS = 90, STRUGGLE = 70;
const KIND = { groove: 'Groove', spot: 'Tricky spot', segment: 'Section', join: 'Join', full: 'Whole song' };
const AV = '<img class="lc-av" src="images/coach/placeholder.svg" alt="" width="40" height="40">';

/** Where a step starts: grooves just under tempo, hard spots well under. */
export function startSpeed(step) {
  if (step.kind === 'full') return 1;
  if (step.rating >= 8) return 0.5;
  if (step.rating >= 6) return 0.75;
  return 0.9;
}

export class LearnSong {
  /** d: { ekit, transport, sync, play, drumMap, navigate, redraw }; p: the full song's pattern; back: hash to leave to. */
  constructor(d, p, back) {
    this.d = d;
    this.p = p;
    this.back = back;
    this.coach = true; // play mode shows the score beside the falling notes (#/learn/<id>)
    const all = store.get('learn') || {};
    this.prog = all[p.id] || { step: 0, steps: {}, hard: [] };
    this.plan = analyseSong(p.model, (c) => d.drumMap.instruments[c]?.lane || 'snare', { hardBars: this.prog.hard || [] });
    this.steps = this.plan.steps;
    if (this.prog.step >= this.steps.length) this.prog.step = 0;
    this.returning = !!this.prog.at && Date.now() - this.prog.at > 30 * 60 * 1000;
    this.cur = null;  // the step running: { i, step, good, bad, rung, check, done }
    this.line = '';
    this._report = (e) => this.report(e.detail);
  }

  // ---------- Progress ----------

  _save() {
    this.prog.at = Date.now();
    const all = store.get('learn') || {};
    all[this.p.id] = this.prog;
    store.set('learn', all);
  }
  _st(step) { return (this.prog.steps[step.id] ||= {}); }
  _next(from) {
    for (let i = from + 1; i < this.steps.length; i++) if (!this._st(this.steps[i]).done && !this._st(this.steps[i]).parked) return i;
    // Then whatever was parked.
    const parked = this.steps.findIndex((s) => this._st(s).parked && !this._st(s).done);
    return parked >= 0 ? parked : -1;
  }

  // ---------- PlayMode hooks ----------

  opts() { return { speed: 1, sound: 'song' }; }

  entered(pm) {
    this.pm = pm;
    this.d.ekit.judge.addEventListener('report', this._report);
  }

  get scored() { return this.d.ekit.supported && this.d.ekit.midi.connected; }

  /** The plan, in place of Drum Hero's setup card. */
  renderSetup(pm) {
    this.pm = pm;
    const done = this.steps.filter((s) => this._st(s).done).length;
    const at = this.prog.step;
    const step = this.steps[at];
    const line = this.planLine || (done === this.steps.length ? 'You’ve learned the whole song. Play it through as often as you like.'
      : this.returning ? `Welcome back. Last time you got to step ${at + 1}. A pass on the groove first warms you up.`
        : done ? `Step ${at + 1} next: ${step.why}.`
          : `I’ve split ${esc(this.p.songRef?.title || this.p.title)} into ${this.steps.length} steps. The groove first, then the tricky spots, then the sections, then the whole song with the recording.`);
    const m = this.d.ekit.midi;
    const kit = !this.d.ekit.supported || m.connected ? ''
      : '<p class="pc-kit">No kit connected: you’ll tell me how each pass went. <button class="text-btn" data-a="connect">Connect kit</button> <button class="text-btn" data-a="keys">Use the keyboard</button></p>';
    const num = (i) => this.p.model.measures[i]?.number ?? i + 1;
    const rows = this.steps.map((s, i) => {
      const st = this._st(s);
      const mark = st.done ? '✓' : st.parked ? '…' : i === at ? '▶' : String(i + 1);
      const bars = s.a === s.z ? `bar ${num(s.a)}` : `bars ${num(s.a)}–${num(s.z)}`;
      return `<li><button class="lc-step${st.done ? ' is-done' : ''}${st.parked ? ' is-parked' : ''}${i === at ? ' is-now' : ''}" data-lstep="${i}">
        <span class="lc-n">${mark}</span><span class="lc-what"><b>${esc(cap(s.why))}</b><small>${KIND[s.kind]} · ${s.kind === 'full' ? `${this.plan.bars.length} bars` : bars}${st.best != null ? ` · best ${st.best}%` : ''}</small></span></button></li>`;
    }).join('');
    const card = $('playCard');
    card.className = 'play-card is-learn';
    card.innerHTML = `
      <div class="lc-head">${AV}<div><h2>Learn the song</h2><p>${done} of ${this.steps.length} steps done</p></div></div>
      <p class="lc-line">${line}</p>
      <ol class="lc-steps">${rows}</ol>
      ${kit}
      <div class="pc-actions"><button class="text-btn" data-l="exit">Leave the coach</button>${done ? '<button class="text-btn" data-l="reset">Start over</button>' : ''}
        <button class="btn-start" data-l="go">${done === this.steps.length ? 'Play the whole song' : done || this.returning ? 'Carry on' : 'Start'}</button></div>`;
    card.hidden = false;
    card.onclick = (e) => this._click(e);
    pm._renderTop();
    requestAnimationFrame(() => card.querySelector('.lc-step.is-now')?.scrollIntoView({ block: 'nearest' }));
    return true;
  }

  _click(e) {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.lstep) return this.go(Number(b.dataset.lstep));
    const a = b.dataset.l;
    if (!a) return;
    if (a === 'go') this.go(this.steps.every((s) => this._st(s).done) ? this.steps.length - 1 : this.prog.step);
    else if (a === 'exit') this.d.navigate(this.back);
    else if (a === 'reset') { this.prog = { step: 0, steps: {}, hard: [] }; this._save(); this.renderSetup(this.pm); }
    else if (a === 'plan') this.showPlan();
    else if (a === 'next') { const n = this._next(this.cur.i); if (n < 0) this.showPlan('That’s every step. Time for the whole song.'); else this.go(n); }
    else if (a === 'easier') this.easier(true);
    else if (a === 'skip') this.skip();
    else if (a === 'more') this._resume();
    else if (a === 'nailed') this.passed();
    else if (a === 'getting') { this.line = 'Keep going round. It settles after a few passes.'; this.pm._renderPractice(); }
    else if (a === 'struggling') this.easier(true);
    else if (a === 'redo') this.go(this.cur.i);
    else if (a.startsWith('loop:')) {
      const [x, z] = a.slice(5).split('-').map(Number);
      this._run({ id: `fix:${x}-${z}`, kind: 'spot', a: x, z, why: 'the bars that tripped you up', rating: 6 }, -1);
    }
  }

  showPlan(line = '') {
    this.cur = null;
    this.pm._halt();
    this.d.transport.setLoop({ enabled: false });
    this.pm.state = 'setup';
    this.planLine = line;
    this.renderSetup(this.pm);
  }

  // ---------- A step ----------

  go(i) {
    this.planLine = '';
    this.returning = false;
    this.prog.step = i;
    this._save();
    this._run(this.steps[i], i);
  }

  _run(step, i, { speed, check = false } = {}) {
    const st = i >= 0 ? this._st(step) : {};
    speed ??= st.speed ?? startSpeed(step);
    this.cur = { i, step, good: 0, bad: 0, rung: 0, check, done: false, a: step.a, z: step.z, passes: [] };
    const pm = this.pm;
    if (step.kind === 'full') {
      const { sync } = this.d;
      pm.opts = { speed, sound: pm.hasSong && sync.rates.includes(speed) ? 'song' : 'drums' };
      this.line = '';
      pm.start();
      return;
    }
    this.line = check ? 'Quick check: get it right once at full speed and we’ll move on.'
      : i >= 0 && !st.speed ? firstLine(step, speed) : `Back to ${step.why}, at ${pct(speed)}.`;
    pm.pr = null;
    pm.opts.speed = speed;
    pm._practise(step.a, step.z);
  }

  /** Skip: a quick check at full speed (scored), or straight on (not scored). */
  skip() {
    const c = this.cur;
    if (!this.scored || c.check) {
      if (c.i >= 0) this._st(c.step).skipped = true;
      this._save();
      const n = this._next(c.i);
      if (n < 0) this.showPlan(); else this.go(n);
      return;
    }
    this._run(c.step, c.i, { speed: 1, check: true });
  }

  /** The practice card while a step loops, in place of Drum Hero's. */
  renderPractice(pm) {
    const c = this.cur;
    if (!c) return false;
    const pr = pm.pr, m = this.p.model;
    const num = (i) => m.measures[i]?.number ?? i + 1;
    const bars = pr.a === pr.z ? `bar ${num(pr.a)}` : `bars ${num(pr.a)}–${num(pr.z)}`;
    if (c.i >= 0 && !c.check && !c.done) { this._st(c.step).speed = pr.speed; }
    const playing = this.d.transport.playing;
    const scores = pr.scores.slice(-4).map((x, i, all) => `<b class="${i === all.length - 1 ? 'last' : ''}${x >= PASS ? ' ok' : x < STRUGGLE ? ' low' : ''}">${x}%</b>`).join('');
    const notches = NOTCHES.slice().reverse();
    const self = !this.scored && !c.done
      ? `<div class="lc-self"><span>How was that?</span><button class="chip" data-l="nailed">Nailed it</button><button class="chip" data-l="getting">Getting there</button><button class="chip" data-l="struggling">Struggling</button></div>` : '';
    const card = $('playCard');
    card.className = 'play-card is-practice is-learn-step';
    card.innerHTML = `
      <div class="pp-head"><span>${c.i >= 0 ? `Step ${c.i + 1} of ${this.steps.length}` : 'Extra practice'} · ${bars}</span><button class="icon-btn" data-a="ptoggle" aria-label="${playing ? 'Pause' : 'Play'}"><svg><use href="#i-${playing ? 'pause' : 'play'}"/></svg></button></div>
      <div class="lc-say">${AV}<p><b>${esc(cap(c.step.why))}.</b> ${this.line}</p></div>
      ${this.scored ? `<p class="pp-scores">${scores ? `Each time through: ${scores}` : `Two passes at ${PASS}% or more and it goes up a notch.`}</p>` : ''}
      ${self}
      ${c.done ? '' : `<div class="chips">${notches.map((v) => `<button class="chip" data-pspeed="${v}" aria-pressed="${v === pr.speed}">${pct(v)}</button>`).join('')}<button class="chip" data-phear="1" aria-pressed="${pr.hear}">Hear the drums</button></div>`}
      <div class="pc-actions">${c.done
        ? `<button class="text-btn" data-l="plan">Plan</button><button class="text-btn" data-l="more">Keep practising</button><button class="btn-start" data-l="next">Next step</button>`
        : `<button class="text-btn" data-l="plan">Plan</button><button class="text-btn" data-l="easier">Easier</button><button class="text-btn" data-l="skip">${c.check || !this.scored ? 'Skip' : 'I know this'}</button>`}</div>`;
    card.hidden = false;
    card.onclick = (e) => this._click(e);
    return true;
  }

  /** A scored pass through the loop. */
  report(d) {
    const c = this.cur, pm = this.pm;
    if (!c || c.done || !pm || pm.state !== 'practice' || c.step.kind === 'full' || !d.total) return;
    const score = d.score;
    c.passes.push(score);
    if (c.i >= 0) {
      const st = this._st(c.step);
      if (pm.pr.speed === 1 && (st.best == null || score > st.best)) st.best = score;
      this._save();
    }
    if (c.check) {
      if (score >= PASS) return this.passed();
      c.check = false;
      const sp = startSpeed(c.step);
      this._setSpeed(sp);
      this.line = `Not quite. Let’s learn it properly, from ${pct(sp)}.`;
      return pm._renderPractice();
    }
    if (score >= PASS) { c.good++; c.bad = 0; } else if (score < STRUGGLE) { c.bad++; c.good = 0; } else { c.good = 0; c.bad = 0; }
    if (c.good >= 2) return this.passed();
    if (c.bad >= 2) return this.easier(false);
    this.line = tip(d, score, this.p.model);
    pm._renderPractice();
  }

  /** Two clean passes (or "Nailed it"): a notch faster, or the step is done. */
  passed() {
    const c = this.cur, pm = this.pm;
    c.good = 0; c.bad = 0;
    const sp = pm.pr.speed;
    if (sp < 1 && !c.check) {
      const up = NOTCHES.find((v) => v > sp);
      this._setSpeed(up);
      this.line = up === 1 ? 'That’s solid. Now at full speed.' : `Clean. Up to ${pct(up)}.`;
      return pm._renderPractice();
    }
    c.done = true;
    if (c.i >= 0) { const st = this._st(c.step); st.done = true; st.parked = false; st.speed = 1; }
    const n = c.i >= 0 ? this._next(c.i) : this.prog.step;
    if (c.i >= 0 && n >= 0) this.prog.step = n;
    this._save();
    this.d.transport.pause();
    this.line = n < 0 ? 'Done, and that was the last piece. Next: the whole song.' : `Done at full speed. Next up: ${this.steps[n].why}.`;
    pm._renderPractice();
    pm._renderTop();
  }

  /** Struggling (two low passes, or asked for): the next rung down. */
  easier(asked) {
    const c = this.cur, pm = this.pm;
    c.good = 0; c.bad = 0; c.check = false;
    const sp = pm.pr.speed;
    const notch = NOTCHES.slice().reverse().find((v) => v < sp);
    if (notch) {
      this._setSpeed(notch);
      this.line = asked ? `Slower, then: ${pct(notch)}.` : `That one’s fighting back. Let’s take it down to ${pct(notch)}.`;
      return pm._renderPractice();
    }
    if (c.rung === 0 && c.step.focus && (c.a !== c.step.focus[0] || c.z !== c.step.focus[1] || c.step.focus[1] > c.step.focus[0])) {
      c.rung = 1;
      const f = c.step.focus;
      const bar = f[0] === f[1] ? f[0] : this._hardest(f[0], f[1]);
      c.a = c.z = bar;
      pm.pr = null; pm.opts.speed = sp;
      this.line = `Just bar ${this.p.model.measures[bar].number} on its own, until it feels easy.`;
      return pm._practise(bar, bar);
    }
    if (c.rung <= 1 && !pm.pr.hear) {
      c.rung = 2;
      pm.pr.hear = true;
      this.d.ekit.play.mute = false;
      this.d.ekit._applyMute();
      this.line = 'Listen to it go round a few times with the drums on. Air-drum it, then join in.';
      return pm._renderPractice();
    }
    if (c.rung <= 1) {
      c.rung = 2;
      this.line = 'Listen to it go round a couple of times without playing. Air-drum it, then join in.';
      return pm._renderPractice();
    }
    // Park it.
    if (c.i >= 0) this._st(c.step).parked = true;
    this._save();
    const n = this._next(c.i);
    this.line = 'We’ll park that one and come back to it. It often clicks after a break.';
    if (n < 0 || n === c.i) return this.showPlan(this.line);
    this.prog.step = n;
    this._save();
    const keep = this.line;
    this._run(this.steps[n], n);
    this.line = `${keep} On to ${this.steps[n].why}.`;
    pm._renderPractice();
  }

  _resume() {
    const c = this.cur;
    c.done = false; c.good = 0; c.bad = 0;
    this.line = 'Keep going round as long as you like.';
    this.pm._togglePractice();
  }

  _setSpeed(v) {
    const pm = this.pm;
    pm.pr.speed = v;
    this.d.transport.setTempo(this.p.model.tempo.bpm * v);
  }

  /** The bar with the most notes rated hardest in a range. */
  _hardest(a, z) {
    let best = a;
    for (let i = a; i <= z; i++) if (this.plan.bars[i].rating > this.plan.bars[best].rating) best = i;
    return best;
  }

  // ---------- The whole song ----------

  started() {}
  key(e) {
    if (e.key === 'Escape' && this.pm?.state === 'practice') { this.showPlan(); return true; }
    return false;
  }
  frame() { return false; }

  /** The whole song ended: how it went, the bars to fix, and the plan. */
  finished(pm) {
    const c = this.cur;
    if (!c || c.step.kind !== 'full') return false;
    const st = this._st(c.step);
    const card = $('playCard');
    card.className = 'play-card is-learn';
    card.onclick = (e) => this._click(e);
    const notes = pm.notes.filter((x) => x.kind);
    if (!this.scored || notes.length < 4) {
      card.innerHTML = `<div class="lc-head">${AV}<div><h2>The whole song</h2></div></div>
        <p class="lc-line">How did that go?</p>
        <div class="pc-actions"><button class="text-btn" data-l="plan">Back to the plan</button><button class="text-btn" data-l="redo">Again</button><button class="btn-start" data-l="nailedsong">Nailed it</button></div>`;
      card.querySelector('[data-l="nailedsong"]').onclick = (e) => { e.stopPropagation(); st.done = true; this._save(); this.showPlan('You played the whole song. Brilliant.'); };
      card.hidden = false;
      return true;
    }
    const s = summarize(notes, pm.extras, true);
    const speed = pm.opts.speed;
    if (speed === 1 && (st.best == null || s.score > st.best)) st.best = s.score;
    // The bars that went worst: misses and extra hits.
    const trouble = new Map();
    for (const x of notes) if (x.kind === 'miss') trouble.set(x.measure, (trouble.get(x.measure) || 0) + 1);
    for (const x of pm.extras) trouble.set(x.measure, (trouble.get(x.measure) || 0) + 1);
    const worst = [...trouble].filter(([, n]) => n >= 2).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([m]) => m).sort((a, b) => a - b);
    this.prog.hard = [...new Set([...(this.prog.hard || []), ...worst])].slice(-12);
    const passed = s.score >= PASS && speed === 1;
    if (passed) st.done = true;
    this._save();
    const num = (i) => this.p.model.measures[i]?.number ?? i + 1;
    const line = passed ? `${s.score}% on the whole song. You’ve learned it.`
      : s.score >= STRUGGLE ? `${s.score}%${speed < 1 ? ` at ${pct(speed)}` : ''}. Nearly there.${worst.length ? ' These bars cost the most:' : ''}`
        : `${s.score}%${speed < 1 ? ` at ${pct(speed)}` : ''}. ${worst.length ? 'These bars are where it fell apart. Loop them, then try again:' : 'Try it a notch slower.'}`;
    const lean = s.leans[0] && Math.abs(s.leans[0].ms) >= 25 ? `<p class="pc-kit">Your ${esc((LANE_NAME[s.leans[0].lane] || s.leans[0].lane).toLowerCase())} ran ${Math.abs(s.leans[0].ms)} ms ${s.leans[0].ms < 0 ? 'early' : 'late'} on average.</p>` : '';
    const loops = worst.map((m) => `<button class="chip" data-l="loop:${Math.max(0, m - 1)}-${m}">Bar ${num(m)}</button>`).join('');
    const slower = NOTCHES.slice().reverse().find((v) => v < speed);
    card.innerHTML = `<div class="lc-head">${AV}<div><h2>${passed ? 'Song learned' : 'The whole song'}</h2><p>${s.ok} of ${s.total} notes on time</p></div></div>
      <p class="lc-line">${line}</p>
      ${loops ? `<div class="chips">${loops}</div>` : ''}
      ${lean}
      <div class="pc-actions"><button class="text-btn" data-l="plan">Back to the plan</button>${!passed && slower ? `<button class="text-btn" data-lslow="${slower}">Again at ${pct(slower)}</button>` : ''}<button class="btn-start" data-l="redo">${passed ? 'Play it again' : 'Again'}</button></div>`;
    const sb = card.querySelector('[data-lslow]');
    if (sb) sb.onclick = (e) => { e.stopPropagation(); this._run(c.step, c.i, { speed: Number(sb.dataset.lslow) }); };
    card.hidden = false;
    return true;
  }

  resultsShown() {}

  left() {
    this.d.ekit.judge.removeEventListener('report', this._report);
    $('playCard').onclick = null;
    if (this.d.play.guide === this) this.d.play.guide = null;
  }

  /** Quit: from a step, back to the plan; from the plan, out of the coach. */
  leave() {
    if (this.pm && this.pm.state !== 'setup') this.showPlan();
    else this.d.navigate(this.back);
  }
}

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/** The first thing said about a step. */
function firstLine(step, speed) {
  const at = `at ${pct(speed)}`;
  switch (step.kind) {
    case 'groove': return `This is most of the ${step.section ? step.section.replace(/ \d+$/, '').toLowerCase() : 'song'}${step.count > 2 ? ` (it comes round ${step.count} times)` : ''}. Loop it ${at} until it plays itself.`;
    case 'spot': return `${step.count > 1 ? `It comes up ${step.count} times. ` : ''}A bar of run-up first, then the hard part. ${cap(at)}.`;
    case 'segment': return `Now the pieces together, start to end, ${at}.`;
    case 'join': return `The change between sections, where it’s easy to lose your place. ${cap(at)}.`;
    default: return `${cap(at)}.`;
  }
}

/** A tip from a pass that wasn't clean: timing leans, misses, the worst bar. */
function tip(d, score, model) {
  const l = d.leans[0];
  if (l && Math.abs(l.ms) >= 25) {
    const lane = (LANE_NAME[l.lane] || l.lane).toLowerCase();
    return l.ms < 0 ? `${score}%. Your ${lane} is rushing (${-l.ms} ms early). Wait for the line.` : `${score}%. Your ${lane} is dragging (${l.ms} ms late). Get there a touch sooner.`;
  }
  if (d.extra > d.total * 0.2) return `${score}%. Some extra hits in there. Play only what falls.`;
  if (d.miss > d.total * 0.2) return `${score}%. Some notes got missed. Watch the lanes a bar ahead.`;
  if (d.worst && d.worst.n >= 2) return `${score}%. Bar ${model.measures[d.worst.measure]?.number ?? d.worst.measure + 1} is the one to watch.`;
  return score >= PASS ? `${score}%. One more like that.` : `${score}%. Keep going round.`;
}
