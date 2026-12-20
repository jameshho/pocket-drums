// The song coach: learn a full song a piece at a time. Design, and the decision tree
// this follows: docs/learn-song-coach.md, section 3.
//
// The plan comes from core/song-analysis.js: each section's groove, its tricky spots
// (with a bar of run-up), the whole section, the join into it, then the whole song with
// the recording. Every step is worked in rounds of three beats:
//   ask   — the coach says what it wants to play next and waits for OK;
//   play  — the bars loop a set number of times, then stop on the bar line;
//   check — "How did that feel?": confident / still need more practice / tough time.
// The answer picks the next ask: a notch faster, the same again with a tip, slower,
// broken down into a smaller piece (which goes back into its range once it's solid),
// a listen round, or parking the step. With a kit the scores question an answer
// ("the last pass was 64 %, one more?") but never overrule it.
//
// Three more branches hang off the tree (docs/learn-song-coach.md, "Hands, feet, lessons
// and parked steps"):
//   hands or feet on their own — the app drums play the other part and only this one is
//     scored; then the other part, then both together;
//   a course lesson — a spot that leans on a technique the course teaches can send the
//     player to its lesson and back (the "Back to the coach" note, coachNote below);
//   parked steps — listed on the plan, suggested again a few days later, and on Songs.
//
// It is a guide for PlayMode (play-mode.js: opts, entered, renderSetup, renderPractice,
// started, finished, key, frame, left, leave), like calibrate.js.
// Saved: store 'learn' → { [songId]: { step, at, title, hard: [bars],
//   steps: { [stepId]: { speed, done, parked, parkedAt, bars, why, reviewAt, lesson, best, skipped } } } }
// The small details (core/note-details.js): a step that brings a sign or rhythm the player
// hasn't met explains it before its first ask, with a picture of the count, and offers the
// bar on its own, to hear or to try slowly. It's a piece on the stack like a broken-down
// one, marked `detail`. Every ask also lists the details in its bars, to open again.
//   prog.seen: { [detailId]: true }, explained in this song; store 'learnDetails': in any song.
// store 'learnDetour' → { song, title, step, lesson, name, at }: the way back from a course lesson.
// store 'learnHints' → { part, course, parked }: first-time lines already said.
// store 'learnAgain' → { song, step }: "Another go" on a song's page, for the plan to open on.

import { store } from './store.js';
import { summarize } from '../input/judge.js';
import { LANE_NAME } from '../input/midi-kit.js';
import { analyseSong } from '../core/song-analysis.js';
import { detailsOf, placeDetails, inRange } from '../core/note-details.js';
import { bonbonSVG, hello } from './bonbon.js';
import * as voice from './voice.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pct = (v) => `${Math.round(v * 100)}%`;

// ---------- The tunables ----------
export const NOTCHES = [0.5, 0.75, 0.9, 1];
const PASS = 90, STRUGGLE = 70;
/** Passes in a round: short loops go round more often. */
const passesFor = (a, z) => { const n = z - a + 1; return n <= 2 ? 4 : n <= 4 ? 3 : 2; };
const checkPasses = (a, z) => (z - a + 1 <= 4 ? 2 : 1);
const LISTEN_PASSES = 2;
/** "Still need more practice" this many times in a row at one setting offers a notch slower. */
const PLATEAU = 3;
/** Hands or feet on their own, with a kit: when this share of a round's slips (misses and
 *  wrong hits), and at least LIMB_SLIPS of them, were in one part. */
const LIMB_SHARE = 0.7, LIMB_SLIPS = 3;
/** Each part needs this many notes in the bars to be worth playing on its own. */
const LIMB_NOTES = 4;
/** The "I'm having a tough time" in a step at which a course lesson becomes the coach's pick (before it, it's an alternative). */
const COURSE_AT = 2;
/** Parked steps: suggested again once parked this many days, then not again for REVIEW_GAP days. */
const REVIEW_AFTER = 2, REVIEW_GAP = 3;
/** New details explained in a row before a step's first ask; the rest are a tap away, and the next step brings them up. */
const DETAILS_MAX = 2;
/** Names listed under a step on the plan, and buttons on an ask. */
const DETAILS_LISTED = 4;
/** The way back from a course lesson stays on show this many hours. */
const DETOUR_HOURS = 12;
const DAY = 24 * 3600 * 1000;
/**
 * Course lessons for a spot's technique, the first match wins (the tags in
 * docs/onboarding.md, "How it joins the course"). feats: from core/song-analysis.js's rateBar.
 */
const COURSE = [
  { feats: ['tuplet'], id: 'one-trip-let', name: 'One Trip Let', chapter: 'Triplets & Shuffle', say: () => 'This is a triplet rhythm.' },
  { feats: ['ghost'], id: 'whisper-and-crack', name: 'Whisper & Crack', chapter: 'Ghost Notes & Funk', say: () => 'There are ghost notes in here.' },
  { feats: ['kick-double', 'independence'], id: 'in-between', name: 'In Between', chapter: 'Sixteenth Notes', say: (f) => (f.has('kick-double') ? 'This is a double kick.' : 'This is a kick between the hand notes.') },
  { feats: ['open-hh'], id: 'breathing-room', name: 'Breathing Room', chapter: 'Hi-Hat Sounds & Feel', say: () => 'This is an open hi-hat off the beat.' },
  { feats: ['hits'], id: 'stop-hits', name: 'Stop Hits', chapter: 'Stops, Hits & Pushes', say: () => 'This is a stop with hits.' },
  { feats: ['snare-run', 'fast-hands'], id: 'singles', name: 'Singles', chapter: 'Sticking & Rudiments', say: () => 'This is fast single strokes.' },
  { feats: ['toms'], id: 'downstairs', name: 'Downstairs', chapter: 'First Fills', say: () => 'This is a fill around the toms.' },
];
/** A step's "why" (song-analysis.js's whyOf) → the feature it names. */
const WHY_FEAT = { triplet: 'tuplet', 'double kick': 'kick-double', 'kick between': 'independence', toms: 'toms', 'snare run': 'snare-run', hits: 'hits', 'fast hands': 'fast-hands' };
/** A detail (core/note-details.js) → the feature whose course lesson teaches it. */
const detailFeat = (id) => (/^(trip|sext)/.test(id) ? 'tuplet' : id === 'ghost' ? 'ghost' : id === 'kick-double' ? 'kick-double' : id === 'kick-between' ? 'independence' : id === 'open-hh' ? 'open-hh' : null);
const OTHER = { hands: 'feet', feet: 'hands' };

export const KIND = { groove: 'Groove', spot: 'Tricky spot', segment: 'Section', join: 'Join', full: 'Whole song' };
// Bonbon on the card (bonbon.js): her face follows the moment, and her speaker button
// reads the line aloud (voice.js). A reaction (cheer, tough, sleepy) stays with the line it came with.
const PHASE_MOOD = { ask: 'lets-try', play: 'listening', check: 'think', done: 'cheer' };
const REACT = { good: 'cheer', tough: 'tough' };
export const av = (mood) => `<span class="lc-av" aria-hidden="true">${bonbonSVG(mood)}</span>`;
/** Tips for "more practice" with no kit to listen to. */
const TIPS = {
  groove: [
    'Count it out loud, “1 e & a”. Let the hi-hat keep time and fit the rest around it.',
    'Keep it relaxed. A groove sounds best when it feels easy, not when it’s loud.',
    'Read a bar ahead on the score, not the bar you’re playing.',
  ],
  spot: [
    'Say the rhythm out loud once before you play it.',
    'Let the run-up bar set the time, then keep that time through the hard bar.',
    'Keep the strokes small and low. Big movements are what make fast notes late.',
  ],
  segment: [
    'Think about where each bar is going, not where you are.',
    'If you slip, keep the hi-hat or ride going and drop back in. Don’t stop.',
    'Read a bar ahead on the score, not the bar you’re playing.',
  ],
  join: [
    'Look at the new section a bar before it comes.',
    'Keep the time going right through the change. It’s the hands that move, not the beat.',
    'Count the last bar before the change out loud.',
  ],
};

/** Where a step starts: grooves just under tempo, hard spots well under (or where the step says). */
export function startSpeed(step) {
  if (step.speed) return step.speed;
  if (step.kind === 'full') return 1;
  if (step.rating >= 8) return 0.5;
  if (step.rating >= 6) return 0.75;
  return 0.9;
}

export class LearnSong {
  /** d: { ekit, transport, sync, play, drumMap, navigate }; p: the full song's pattern; back: hash to leave to. */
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
    this.details = detailsOf(p.model);
    this.home = placeDetails(this.steps, this.details); // which step explains each
    this.returning = !!this.prog.at && Date.now() - this.prog.at > 30 * 60 * 1000;
    // The lanes each part plays: hands and feet, from the drum map's voices.
    this.limbs = { hands: new Set(), feet: new Set() };
    for (const inst of Object.values(d.drumMap.instruments)) this.limbs[inst.voice === 'feet' ? 'feet' : 'hands'].add(inst.lane);
    // Back from a course lesson: the coach picks the step up again (entered).
    const det = store.get('learnDetour');
    if (det?.song === p.id) {
      store.set('learnDetour', null);
      if (Date.now() - det.at < DETOUR_HOURS * 3600 * 1000 && this.steps[det.step]) { this.detour = det; this.returning = false; }
    }
    // "Another go" on a song's page (coachNote): the plan opens on that parked step's suggestion.
    const again = store.get('learnAgain');
    if (again?.song === p.id) {
      store.set('learnAgain', null);
      const i = this.steps.findIndex((s) => s.id === again.step);
      if (i >= 0) { this.reviewI = i; this.returning = false; }
    }
    // The step being worked:
    // { i, step, stack: [{ a, z, target, pieces, part?, parts? }], phase: ask|play|check|done, offer: { round, alts, okLabel, okRun },
    //   round: { a, z, speed, passes, part?, listen?, check?, full?, push? }, scores, last, lanes, wraps, more, tough,
    //   listened, hear, hearPart, line, token, nextI }
    // part: 'hands' or 'feet' played alone (the app plays the other); parts: { 'a-z': Set } the parts done on their own.
    this.cur = null;
    this._report = (e) => this.report(e.detail);
    this._wrap = () => this.onWrap();
    this._start = () => this.onStart();
  }

  // ---------- Progress ----------

  _save() {
    this.prog.at = Date.now();
    this.prog.title = this.p.songRef?.title || this.p.title; // for the Songs page and the notes outside the coach
    const all = store.get('learn') || {};
    all[this.p.id] = this.prog;
    store.set('learn', all);
  }
  _st(step) { return step.id.startsWith('fix:') ? {} : (this.prog.steps[step.id] ||= {}); }
  /** The step after `from`: the next one not done or parked, then parked ones, then the whole song. */
  _next(from) {
    for (let i = from + 1; i < this.steps.length; i++) if (!this._st(this.steps[i]).done && !this._st(this.steps[i]).parked) return i;
    const parked = this.steps.findIndex((s, i) => i !== from && this._st(s).parked && !this._st(s).done && s.kind !== 'full');
    if (parked >= 0) return parked;
    const full = this.steps.findIndex((s) => s.kind === 'full' && !this._st(s).done);
    return full === from ? -1 : full;
  }
  get fullIndex() { return this.steps.findIndex((s) => s.kind === 'full'); }
  _num(i) { return this.p.model.measures[i]?.number ?? i + 1; }
  _bars(a, z) { return a === z ? `bar ${this._num(a)}` : `bars ${this._num(a)}–${this._num(z)}`; }

  // ---------- PlayMode hooks ----------

  opts() { return { speed: 1, sound: 'song' }; }

  entered(pm) {
    this.pm = pm;
    this.d.ekit.judge.addEventListener('report', this._report);
    this.d.transport.addEventListener('wrap', this._wrap);
    this.d.transport.addEventListener('start', this._start);
    const det = this.detour;
    if (det) {
      this.detour = null;
      const step = this.steps[det.step];
      const st = this._st(step);
      const sp = st.speed ?? startSpeed(step);
      this.begin(det.step, `Welcome back from ${esc(det.name)}. Let’s see if it helped: ${this._bars(step.a, step.z)} at ${pct(sp)}.`, null, true);
    }
  }

  get scored() { return this.d.ekit.supported && this.d.ekit.midi.connected; }

  /** The plan, in place of Drum Hero's setup card. */
  renderSetup(pm) {
    this.pm = pm;
    if (this.cur?.phase === 'ask' && this.cur.offer.round?.full) return this.render();
    const done = this.steps.filter((s) => this._st(s).done).length;
    const at = this.prog.step;
    const step = this.steps[at];
    const review = this.planLine ? null : this._review();
    const line = this.planLine || (review ? `You parked ${esc(this._parkedWhat(review.st, review.step))} ${dayWord(review.st.parkedAt)}. Want another go?` : done === this.steps.length ? 'You’ve learned the whole song. Play it through as often as you like.'
      : this.returning ? `Welcome back. Last time you got to step ${at + 1}, ${esc(step.why)}. We’ll pick up there.`
        : done ? `Step ${at + 1} next: ${esc(step.why)}.`
          : `I’ve split ${esc(this.p.songRef?.title || this.p.title)} into ${this.steps.length} steps: the groove first, then the tricky spots, then the sections, then the whole song with the recording. Each step goes the same way. I suggest something, you play it, then you tell me how it felt.`);
    if (this._intro == null) this._intro = hello(''); // the first time anyone meets her: who she is
    const said = `${this.planLine ? '' : this._intro}${line}`;
    const mood = this._mood(`plan:${line}`, done === this.steps.length || (this.fullIndex >= 0 && this._st(this.steps[this.fullIndex]).done) ? 'cheer' : 'hello');
    const m = this.d.ekit.midi;
    const reviewActs = review ? `<div class="lc-acts lc-review"><button class="text-btn" data-l="snooze">Not now</button><button class="text-btn lc-go" data-lstep="${review.i}">Another go</button></div>` : '';
    const parked = this.steps.map((s, i) => ({ s, i, st: this._st(s) })).filter((x) => x.st.parked && !x.st.done);
    const parkedHTML = parked.length ? `<div class="lc-parked"><p class="lc-sub">Parked for later</p><ul>${parked.map(({ s, i, st }) => `<li><span><b>${esc(cap(s.why))}</b><small>${s.kind === 'full' ? 'the whole song' : this._bars(s.a, s.z)}${st.parkedAt ? ` · ${dayWord(st.parkedAt)}` : ''}${st.lesson ? ' · went to a lesson' : ''}</small></span><button class="text-btn" data-lstep="${i}">Try again</button></li>`).join('')}</ul></div>` : '';
    const kit = !this.d.ekit.supported || m.connected ? ''
      : '<p class="pc-kit">No kit connected: after each round you tell me how it felt. <button class="text-btn" data-a="connect">Connect kit</button> <button class="text-btn" data-a="keys">Use the keyboard</button></p>';
    const rows = this.steps.map((s, i) => {
      const st = this._st(s);
      const learn = st.done ? [] : this.details.filter((d) => this.home[d.id] === i);
      const mark = st.done ? '✓' : st.parked ? '…' : i === at ? '▶' : String(i + 1);
      return `<li><button class="lc-step${st.done ? ' is-done' : ''}${st.parked ? ' is-parked' : ''}${i === at ? ' is-now' : ''}" data-lstep="${i}">
        <span class="lc-n">${mark}</span><span class="lc-what"><b>${esc(cap(s.why))}</b><small>${KIND[s.kind]} · ${s.kind === 'full' ? `${this.plan.bars.length} bars` : this._bars(s.a, s.z)}${st.parked ? ' · parked for later' : ''}${st.best != null ? ` · best ${st.best}%` : ''}</small>${learn.length ? `<small class="lc-new">You’ll learn: ${esc(names(learn))}</small>` : ''}</span></button></li>`;
    }).join('');
    const card = $('playCard');
    card.className = 'play-card is-learn';
    card.innerHTML = `
      <div class="lc-head">${av(mood)}<div><h2>Learn the song</h2><p>${done} of ${this.steps.length} steps done</p></div>${voice.voiceButton()}</div>
      ${this._barHTML(at)}
      <p class="lc-line">${said}</p>
      ${reviewActs}
      ${parkedHTML}
      <ol class="lc-steps">${rows}</ol>
      ${kit}
      <div class="pc-actions"><button class="text-btn" data-l="exit">Leave the coach</button>${done ? '<button class="text-btn" data-l="reset">Start over</button>' : ''}
        <button class="btn-start" data-l="go">${done === this.steps.length ? 'Play the whole song' : done || this.returning ? 'Carry on' : 'Start'}</button></div>`;
    card.hidden = false;
    card.onclick = (e) => this._click(e);
    this._speak(`plan:${line}`, said);
    pm._renderTop();
    // Bring the current step into view inside the step list only: scrollIntoView would scroll the
    // card too, and on a phone that hides Bonbon and the heading.
    requestAnimationFrame(() => {
      const now = card.querySelector('.lc-step.is-now'), list = now?.closest('.lc-steps');
      if (!list) return;
      const top = now.getBoundingClientRect().top - list.getBoundingClientRect().top + list.scrollTop, bottom = top + now.offsetHeight;
      if (top < list.scrollTop) list.scrollTop = top;
      else if (bottom > list.scrollTop + list.clientHeight) list.scrollTop = bottom - list.clientHeight;
    });
    return true;
  }

  /** A parked step to suggest again: parked a few days ago and not suggested lately (once per visit). */
  _review() {
    if (this.reviewI !== undefined) {
      const st = this.reviewI != null && this._st(this.steps[this.reviewI]);
      return st && st.parked && !st.done ? { i: this.reviewI, step: this.steps[this.reviewI], st } : null;
    }
    const due = dueParked(this.prog);
    this.reviewI = due ? this.steps.findIndex((s) => s.id === due.id) : null;
    if (this.reviewI < 0) this.reviewI = null;
    if (this.reviewI == null) return null;
    const st = this._st(this.steps[this.reviewI]);
    st.reviewAt = Date.now(); // said once; not again for REVIEW_GAP days
    this._save();
    return { i: this.reviewI, step: this.steps[this.reviewI], st };
  }

  /** "bars 9–12 (the triplet fill)". */
  _parkedWhat(st, step) { return `${step.kind === 'full' ? 'the whole song' : this._bars(step.a, step.z)} (${step.why})`; }

  /** The step bar: a segment per step, filled when done, hatched when parked, gold for this one. */
  _barHTML(now) {
    return `<div class="lc-bar" aria-hidden="true">${this.steps.map((s, i) => {
      const st = this._st(s);
      return `<i class="${st.done ? 'd' : st.parked ? 'p' : ''}${i === now ? ' n' : ''}"></i>`;
    }).join('')}</div>`;
  }

  _click(e) {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.lstep) return this.begin(Number(b.dataset.lstep));
    if (b.dataset.feel) { this._react = REACT[b.dataset.feel] ? { mood: REACT[b.dataset.feel] } : null; return this.feel(b.dataset.feel); }
    if (b.dataset.lalt) return this.cur?.offer?.alts[Number(b.dataset.lalt)]?.run();
    if (b.dataset.lspeed) return this.setSpeed(Number(b.dataset.lspeed));
    if (b.dataset.ldetail) return this.openDetail(b.dataset.ldetail);
    if (b.dataset.lpart) return this.setPart(b.dataset.lpart);
    if (b.dataset.lhearpart) return this._hearPart(!this.cur?.hearPart);
    const a = b.dataset.l;
    if (!a) return;
    if (a === 'go') this.begin(this.steps.every((s) => this._st(s).done) ? this.fullIndex : this.prog.step);
    else if (a === 'exit') this.d.navigate(this.back);
    else if (a === 'reset') { this._forgetDetails(); this.prog = { step: 0, steps: {}, hard: [] }; this._save(); this.renderSetup(this.pm); }
    else if (a === 'plan') this.showPlan();
    else if (a === 'snooze') { this.reviewI = null; this.renderSetup(this.pm); }
    else if (a === 'ok') this.ok();
    else if (a === 'stop') { this.d.transport.stop(); this.roundOver(); }
    else if (a === 'next') { const n = this.cur.nextI; if (n == null || n < 0) this.showPlan('That’s every step done.'); else this.begin(n); }
    else if (a === 'again') this.again('Once more at full speed, for the fun of it.', [], 1);
    else if (a.startsWith('loop:')) {
      const [x, z] = a.slice(5).split('-').map(Number);
      this.fix(x, z, 'Let’s loop the bars that tripped you up, then back to the whole song.');
    }
  }

  showPlan(line = '') {
    clearTimeout(this._stopT);
    this.cur = null;
    this._part(null);
    this.pm._halt();
    this.d.transport.setLoop({ enabled: false });
    this.pm.state = 'setup';
    this.planLine = line;
    this.renderSetup(this.pm);
  }

  // ---------- A step ----------

  /** Start step i (or an extra practice step `fix` when i < 0): its first ask. own: the lead is the whole line. */
  begin(i, lead = '', fix = null, own = false) {
    const step = fix || this.steps[i];
    this.planLine = '';
    const back = this.returning ? 'Welcome back. ' : '';
    this.returning = false;
    if (i >= 0) { this.prog.step = i; this._save(); }
    const st = this._st(step);
    this.cur = {
      i, step, phase: 'ask', offer: null, round: null, scores: [], last: null, lanes: {}, wraps: 0, more: 0, tough: 0, token: 0, hear: true, hearPart: false,
      stack: [{ a: step.a, z: step.z, target: step.target ?? 1, pieces: new Set() }], listened: new Set(), nextI: null, line: '',
    };
    const pre = `${back}${lead ? `${lead} ` : ''}`;
    if (step.kind === 'full') {
      const speed = st.speed ?? 1;
      const full = { full: true, a: step.a, z: step.z };
      const whole = (pre) => this.ask({ ...full, speed },
        `${pre}${st.done ? 'The whole song again, with the recording.' : 'This is it: the whole song, start to finish, with the recording. Ready?'}`,
        speed > 0.75 ? [{ label: 'Slower first, at 75%', run: () => this.ask({ ...full, speed: 0.75 }, 'At 75% then. If the recording can’t play that slowly, the app’s drums play instead.') }] : []);
      return this._teachNew(whole, pre);
    }
    const speed = st.speed ?? startSpeed(step);
    const line = (pre) => own ? lead : st.speed && !st.done ? `${pre}Back to ${esc(step.why)}, at ${pct(speed)}, where you left it.` : `${pre}${firstLine(step, speed)}`;
    const first = (pre) => this.ask(this.roundAt(speed), line(pre), [
      { label: 'Listen first', run: () => this.listen('Good idea. The drums play it while you watch the score and air-drum along on your legs.') },
      { label: 'I know this', run: () => this.skip() },
    ]);
    return own ? first(pre) : this._teachNew(first, pre);
  }

  // ---------- The small details ----------

  _detail(id) { return this.details.find((d) => d.id === id); }

  /** The details in some bars: the ones this step explains first. */
  _detailsIn(a, z) {
    const i = this.cur?.i ?? -1;
    return this.details.filter((d) => inRange(d, a, z)).sort((x, y) => (this.home[y.id] === i) - (this.home[x.id] === i));
  }

  /** The step's details the player hasn't met, in this song or another. */
  _newDetails() {
    const c = this.cur, seen = this.prog.seen || {}, known = store.get('learnDetails') || {};
    if (c.i < 0) return [];
    return this._detailsIn(c.step.a, c.step.z).filter((d) => this.home[d.id] <= c.i && !seen[d.id] && !known[d.id]);
  }

  /** Explain the step's new details one at a time, then go on to its first ask. first(lead): that ask. */
  _teachNew(first, pre = '', n = 0) {
    const next = n < DETAILS_MAX ? this._newDetails()[0] : null;
    if (!next) return first(pre);
    this.teach(next.id, (lead) => this._teachNew(first, lead, n + 1), pre);
  }

  /** Start over: this song's details are explained again. */
  _forgetDetails() {
    const known = { ...(store.get('learnDetails') || {}) };
    for (const d of this.details) delete known[d.id];
    store.set('learnDetails', known);
  }

  _seeDetail(id) {
    (this.prog.seen ||= {})[id] = true;
    store.set('learnDetails', { ...(store.get('learnDetails') || {}), [id]: true });
    this._save();
  }

  /**
   * Explain one detail, with the easiest of its bars set up to hear or to try slowly.
   * then(lead): what comes after, said straight after "Got it" or once the bar is solid.
   */
  teach(id, then, pre = '') {
    const c = this.cur, d = this._detail(id), top = c.stack[0];
    const spots = d.where.filter((w) => w.bar >= top.a && w.z <= top.z);
    const w = (spots.length ? spots : d.where).reduce((x, y) => (hardness(this.plan.bars, y) < hardness(this.plan.bars, x) ? y : x));
    const speed = NOTCHES[0], target = c.step.kind === 'full' ? 0.9 : Math.max(speed, startSpeed(c.step));
    const round = () => ({ a: w.bar, z: w.z, speed, passes: passesFor(w.bar, w.z), part: null, push: { a: w.bar, z: w.z, target, pieces: new Set(), detail: id, pic: w.pic, then } });
    const known = this.prog.seen?.[id];
    this.ask(round(), pre.trim(), [
      { label: known ? 'Back' : 'Got it, carry on', run: () => { this._seeDetail(id); then(''); } },
      { label: 'Hear it', run: () => { this._seeDetail(id); c.offer.round = { ...round(), listen: true, passes: LISTEN_PASSES }; this.ok(); } },
    ], 'Try it slowly', null, { id, w });
  }

  /** A detail's button on an ask: explain it, then come back to the same ask. */
  openDetail(id) {
    const c = this.cur;
    if (c?.phase !== 'ask' || !this._detail(id)) return;
    const { round, alts, okLabel, okRun } = c.offer, line = c.line;
    this.teach(id, (lead) => this.ask(round, lead ? `${lead}Back to where we were.` : line, alts, okLabel, okRun));
  }

  /** The detail being practised on its own bar, if any: its piece on the stack. */
  _detailPiece() { return this.cur?.stack.findLast((s) => s.detail) || null; }

  /** A round on the range being worked (the top of the stack) at a speed. */
  roundAt(speed, range = this.cur.stack.at(-1)) {
    return { a: range.a, z: range.z, speed, passes: passesFor(range.a, range.z), part: range.part || null };
  }

  // ---------- Ask ----------

  /** The coach suggests a round and waits. alts: [{ label, run }]; okRun: what OK does when it isn't playing the round. */
  ask(round, line, alts = [], okLabel = 'OK, let’s go', okRun = null, detail = null) {
    const c = this.cur, pm = this.pm;
    clearTimeout(this._stopT);
    c.phase = 'ask';
    c.offer = { round, alts, okLabel, okRun };
    c.detail = detail;
    c.line = line;
    this._part(round && !round.full && !round.listen && !round.check ? round.part : null);
    if (!round || round.full) {
      pm._halt();
      if (round?.full) { this.d.transport.setLoop({ enabled: false }); pm.state = 'setup'; }
      this.render();
      pm._renderTop();
      return;
    }
    // Set the loop up on the score and the lanes, without playing.
    pm.pr = null;
    pm.opts.speed = round.speed;
    pm._practise(round.a, round.z, { wait: true });
    this._hear(round.listen || !!round.part || c.hear); // in a hands- or feet-only round the app plays the other part
  }

  /**
   * Hands or feet on their own (null: both). The transport leaves the part's notes for the
   * player (unless they want to hear it too), the judge scores only those, and the lanes
   * view fades the rest.
   */
  _part(part) {
    const t = this.d.transport, j = this.d.ekit.judge;
    const lanes = part ? this.limbs[part] : null;
    const inst = this.d.drumMap.instruments;
    t.part = lanes;
    j.part = lanes;
    t.quiet = lanes ? (e) => !this.cur?.hearPart && lanes.has(inst[e.code]?.lane) : null;
  }

  _hearPart(on) {
    const c = this.cur;
    if (!c) return;
    c.hearPart = on;
    this.render();
  }

  /** Notes per part in some bars. */
  _limbNotes(a, z) {
    const n = { hands: 0, feet: 0 };
    for (const b of this.plan.bars.slice(a, z + 1)) for (const x of b.ev) n[this.limbs.feet.has(x.lane) ? 'feet' : 'hands']++;
    return n;
  }
  _hasLimbs(a, z) { const n = this._limbNotes(a, z); return n.hands >= LIMB_NOTES && n.feet >= LIMB_NOTES; }

  /** With a kit: the part most of this round's slips were in, when it's clear enough. */
  _limbBias() {
    let hands = 0, feet = 0;
    for (const [lane, o] of Object.entries(this.cur.lanes || {})) {
      if (this.limbs.feet.has(lane)) feet += o.miss; else hands += o.miss;
    }
    const n = hands + feet;
    if (!this.scored || n < LIMB_SLIPS) return null;
    const part = feet > hands ? 'feet' : 'hands';
    return Math.max(hands, feet) / n >= LIMB_SHARE ? part : null;
  }

  /** Which part to try alone with nothing to go on: the feet when they double up, else the hands. */
  _limbFirst(a, z) {
    const f = new Set(this.plan.bars.slice(a, z + 1).flatMap((b) => b.feats));
    return f.has('kick-double') || f.has('independence') ? 'feet' : 'hands';
  }

  /** Play one part alone: the app plays the other. Pushed like a broken-down piece. */
  limbRound(part, speed, why = '', alts = []) {
    const top = this.cur.stack.at(-1);
    const round = { a: top.a, z: top.z, speed, passes: passesFor(top.a, top.z), part, push: { a: top.a, z: top.z, target: speed, pieces: new Set(), part } };
    const scoredNote = this.scored ? ` Only your ${part} are scored.` : '';
    this.ask(round, `${why ? `${why} ` : ''}How about we play only the ${part} part? The app plays the ${OTHER[part]}, so you can put all your attention on your ${part}.${scoredNote}${this._hint('part', ' You can pick Hands or Feet above OK any time.')}`, alts);
  }

  /** A first-time line, said once ever. */
  _hint(key, text) {
    const h = store.get('learnHints') || {};
    if (h[key]) return '';
    h[key] = Date.now();
    store.set('learnHints', h);
    return text;
  }

  /** In an ask, Both · Hands · Feet changes what the player plays. */
  setPart(want) {
    const c = this.cur;
    if (!c || c.phase !== 'ask' || !c.offer.round) return;
    const r = c.offer.round;
    if (r.full || r.listen || r.check) return;
    const part = want === 'both' ? null : want;
    if ((r.part || null) === part) return;
    const sp = r.speed;
    if (r.push) {
      // The piece this ask would start: it takes the part (or drops it, when it was only the part).
      if (!part && r.push.part && r.push.a === c.stack.at(-1).a && r.push.z === c.stack.at(-1).z) delete r.push;
      else r.push.part = part;
      r.part = part;
      return this.ask(r, part ? `Just the ${part} then: the app plays the ${OTHER[part]}.` : 'Both together then.', c.offer.alts, c.offer.okLabel, c.offer.okRun);
    }
    if (!part) {
      // Back out of the hands- or feet-only pieces.
      while (c.stack.length > 1 && c.stack.at(-1).part) c.stack.pop();
      const top = c.stack.at(-1);
      return this.ask(this.roundAt(sp), `Both together then: ${this._bars(top.a, top.z)} at ${pct(sp)}.`);
    }
    if (c.stack.at(-1).part) {
      for (let k = c.stack.length - 1; k > 0 && c.stack[k].part; k--) c.stack[k].part = part;
      return this.ask(this.roundAt(sp), `Just the ${part} then: the app plays the ${OTHER[part]}.`);
    }
    this.limbRound(part, sp);
  }

  /** The course lesson for this step's technique, when it has one and the player hasn't been yet. */
  _course() {
    const c = this.cur, step = c.step;
    const own = detailFeat(this._detailPiece()?.detail || '');
    if (c.i < 0 || (!own && !['spot', 'groove'].includes(step.kind)) || this._st(step).lesson) return null;
    if (own) { const hit = COURSE.find((x) => x.feats.includes(own)); return { ...hit, line: '', just: true }; }
    const [a, z] = step.focus || [step.a, step.z];
    const f = new Set(this.plan.bars.slice(a, z + 1).flatMap((b) => b.feats));
    // The lesson for what the step is named after ("the triplet fill") comes first; then the table's order.
    const named = Object.entries(WHY_FEAT).find(([w]) => step.why?.includes(w))?.[1];
    const mine = named && f.has(named) && COURSE.find((x) => x.feats.includes(named));
    const hit = mine || COURSE.find((x) => x.feats.some((k) => f.has(k)));
    return hit ? { ...hit, line: mine ? '' : hit.say(f), just: !!mine } : null;
  }

  /** The course link: "This is a triplet fill. Triplets & Shuffle has a lesson on it…". alts: the ladder's other rungs. */
  offerCourse(co, alts) {
    const first = this._hint('course', ' I’ll keep your place, and a “Back to the coach” button will be waiting on the lesson.');
    this.ask(null, `${co.line ? `${co.line} ` : ''}<i>${esc(co.chapter)}</i> has a five-minute lesson on ${co.just ? 'just this' : 'it'}, “${esc(co.name)}”. Want to try that and come back?${first}`,
      alts, 'Try the lesson', () => this.detourTo(co));
  }

  /** Yes to the lesson: park the step, remember the way back, and open the lesson. */
  detourTo(co) {
    const c = this.cur;
    const st = this._st(c.step);
    st.lesson = co.id;
    this._parkStep(c.step);
    store.set('learnDetour', { song: this.p.id, title: this.p.songRef?.title || this.p.title, step: c.i, lesson: co.id, name: co.name, at: Date.now() });
    this.d.navigate(`#/p/${encodeURIComponent(co.id)}`);
  }

  _hear(on) {
    const pr = this.pm.pr;
    if (!pr) return;
    pr.hear = on;
    this.d.drums.override('mode', on);
  }

  /** OK: play the round that was asked for. */
  ok() {
    const c = this.cur, pm = this.pm, t = this.d.transport;
    if (!c || c.phase !== 'ask') return;
    const { round, okRun } = c.offer;
    if (okRun) return okRun();
    if (c.detail) this._seeDetail(c.detail.id);
    c.detail = null;
    this._enter(round);
    if (round.full) {
      const { sync } = this.d;
      pm.opts = { speed: round.speed, sound: pm.hasSong && sync.rates.includes(round.speed) ? 'song' : 'drums' };
      if (c.i >= 0) { this._st(c.step).speed = round.speed; this._save(); }
      pm.start();
      return;
    }
    const from = this.p.model.measures[round.a].startTick;
    t.play({ from, countIn: pm._countIn(from) }).then(() => { if (this.cur === c) { this.render(); pm._renderTop(); } });
    this.render();
    pm._renderTop();
  }

  /** The round starts: a broken-down piece goes on the stack, and the step's speed is saved. */
  _enter(round) {
    const c = this.cur;
    c.round = round;
    c.phase = 'play';
    c.wraps = 0;
    c.scores = [];
    c.last = null;
    c.lanes = {};
    c.token++;
    if (round.push) { c.stack.push(round.push); delete round.push; }
    if (round.listen) { c.listened.add(`${round.a}-${round.z}`); this._hear(true); }
    if (c.i >= 0 && c.stack.length === 1 && !round.check && !round.listen && !round.full) {
      this._st(c.step).speed = round.speed;
      this._save();
    }
  }

  /** In an ask, a notch on the speed ladder changes the round's speed. */
  setSpeed(v) {
    const c = this.cur;
    if (!c || c.phase !== 'ask' || !c.offer.round) return;
    const r = c.offer.round;
    r.speed = v;
    if (r.push) r.push.target = Math.max(r.push.target, v);
    if (!r.full && this.pm.pr) {
      this.pm.pr.speed = v;
      this.d.transport.setTempo(this.p.model.tempo.bpm * v);
    }
    c.line = `At ${pct(v)} then.`;
    this.render();
  }

  // ---------- Play ----------

  /** Playback started some other way (the Play button, Space): an ask plays its round, a check-in plays the round again. */
  onStart() {
    const c = this.cur;
    if (!c || this.pm?.state !== 'practice') return;
    if (c.phase === 'ask' && c.offer.round && !c.offer.round.full && !c.offer.okRun) this._enter(c.offer.round);
    else if (c.phase === 'check' && c.round && !c.round.full) this._enter({ ...c.round, check: false, listen: false });
    else if (c.phase === 'done') this._enter({ ...this.roundAt(1), passes: Infinity });
    else return;
    requestAnimationFrame(() => this.render());
  }

  /** One pass through the loop is done. After the last, stop on the bar line. */
  onWrap() {
    const c = this.cur, t = this.d.transport;
    if (!c || c.phase !== 'play' || !c.round || c.round.full || this.pm?.state !== 'practice') return;
    c.wraps++;
    if (c.wraps < c.round.passes) { this.render(); return; }
    // The wrap is scheduled a little ahead of what's heard: stop just before the next pass sounds.
    const ms = Math.max(0, (t.timeOfL(t.cursorL) - t.engine.audibleTime()) * 1000 - 25);
    const tok = c.token;
    clearTimeout(this._stopT);
    this._stopT = setTimeout(() => {
      if (this.cur !== c || c.token !== tok || c.phase !== 'play') return;
      t.stop();
      this.roundOver();
    }, ms);
  }

  /** A scored pass through the loop. */
  report(d) {
    const c = this.cur, pm = this.pm;
    if (!c || c.phase !== 'play' || !c.round || c.round.full || c.round.listen || !pm || pm.state !== 'practice' || !d.total) return;
    c.scores.push(d.score);
    c.last = d;
    for (const [lane, o] of Object.entries(d.lanes || {})) { const x = (c.lanes[lane] ||= { n: 0, miss: 0 }); x.n += o.n; x.miss += o.miss; }
    if (c.i >= 0 && c.stack.length === 1 && c.round.speed === 1) {
      const st = this._st(c.step);
      if (st.best == null || d.score > st.best) st.best = d.score;
      this._save();
    }
    this.render();
  }

  /** The round's passes are done (or Stop): listen rounds hand over, check rounds may decide, the rest check in. */
  roundOver() {
    const c = this.cur;
    if (!c || !c.round || c.phase !== 'play') return;
    clearTimeout(this._stopT);
    const r = c.round;
    this.pm._renderTop();
    if (r.listen) return this.ask(this.roundAt(r.speed), `Your turn. Same bars, at ${pct(r.speed)}. Play along this time.`);
    if (r.check && this.scored) {
      const best = c.scores.length ? Math.max(...c.scores) : null;
      if (best != null && best >= PASS) return this.stepDone(`${best}%. You do know it.`);
      const sp = startSpeed(c.step);
      return this.ask(this.roundAt(sp, c.stack[0]), `${best == null ? 'I didn’t catch that one.' : `Not quite yet: ${best}%.`} Let’s learn it properly, from ${pct(sp)}.`);
    }
    c.phase = 'check';
    c.line = this._read();
    this.render();
  }

  /** What the coach says before "How did that feel?". */
  _read() {
    const c = this.cur, s = c.scores, r = c.round;
    if (r.check) return 'That was the check at full speed.';
    if (!s.length && c.wraps < r.passes && r.passes !== Infinity) return 'Stopped there.';
    if (!this.scored || !s.length) return r.passes === Infinity ? 'Nice.' : `That’s ${r.passes === 1 ? 'the round' : `${r.passes} times round`}${r.speed < 1 ? ` at ${pct(r.speed)}` : ''}.`;
    const last = s.at(-1);
    if (last >= PASS) return 'That sounded solid to me.';
    if (last < STRUGGLE) return 'That one fought back a bit.';
    return 'Getting closer.';
  }

  // ---------- Check in: the decision tree (docs/learn-song-coach.md, section 3) ----------

  feel(answer) {
    const c = this.cur;
    if (!c || c.phase !== 'check') return;
    if (c.round.full) return this.feelSong(answer);
    if (c.round.check && answer !== 'good') {
      const sp = startSpeed(c.step);
      return this.ask(this.roundAt(sp, c.stack[0]), `No problem. Let’s learn it properly, from ${pct(sp)}.`);
    }
    if (answer === 'good') return this.confident();
    if (answer === 'more') return this.practise();
    return this.easier();
  }

  /** I'm confident: one notch faster, back into the bigger range, or the step is done. */
  confident() {
    const c = this.cur, r = c.round;
    c.more = 0;
    if (r.check) return this.stepDone('Then it’s ticked off.');
    const last = c.scores.at(-1);
    if (this.scored && last != null && last < STRUGGLE) {
      return this.again(`Glad it felt good. The last time through was ${last}%, though. One more at ${pct(r.speed)} to be sure?`,
        [{ label: 'Speed up anyway', run: () => this.up() }], r.speed, 'One more');
    }
    this.up();
  }

  /** Up the ladder: a notch faster toward the range's target, then back into the bigger range, then done. */
  up(lead = '', alts = null) {
    const c = this.cur, sp = c.round.speed, top = c.stack.at(-1);
    const pre = lead ? `${lead} ` : '';
    if (sp < top.target) {
      const n = NOTCHES.find((v) => v > sp && v <= top.target) ?? top.target;
      return this.ask(this.roundAt(n), `${pre}${lead ? '' : 'Good. '}${n === 1 ? 'Now at full speed.' : `Let’s try it at ${pct(n)}.`}`,
        alts || [{ label: `Stay at ${pct(sp)} once more`, run: () => this.again(`${pct(sp)} once more.`, [], sp) }]);
    }
    if (c.stack.length > 1) {
      const piece = c.stack.pop(), parent = c.stack.at(-1);
      if (piece.detail) return piece.then(`${pre}That’s the ${esc(lower(this._detail(piece.detail).name))} sorted. `);
      if (piece.part && piece.part !== parent.part) return this._partDone(piece, parent, pre);
      parent.pieces.add(`${piece.a}-${piece.z}`);
      return this.ask(this.roundAt(piece.target), `${pre}${cap(this._bars(piece.a, piece.z))} is solid. Now put it back in: ${this._bars(parent.a, parent.z)} at ${pct(piece.target)}.`);
    }
    this.stepDone(`${pre}That’s ${esc(c.step.why)} at full speed.`);
  }

  /** A hands- or feet-only piece is solid: the other part on its own, then both together. */
  _partDone(piece, parent, pre) {
    const key = `${piece.a}-${piece.z}`, sp = piece.target;
    const done = ((parent.parts ||= {})[key] ||= new Set());
    done.add(piece.part);
    const other = OTHER[piece.part];
    const both = { a: piece.a, z: piece.z, speed: sp, passes: passesFor(piece.a, piece.z), part: parent.part || null };
    const same = piece.a === parent.a && piece.z === parent.z;
    // Both together on the piece's bars: pushed when they're a smaller piece, so it goes back in after.
    const together = (line) => this.ask(same ? this.roundAt(sp) : { ...both, push: { a: piece.a, z: piece.z, target: sp, pieces: new Set(), part: parent.part || null } }, line);
    const noun = cap(piece.part);
    if (!done.has(other) && this._limbNotes(piece.a, piece.z)[other] >= LIMB_NOTES) {
      const round = { ...both, part: other, push: { a: piece.a, z: piece.z, target: sp, pieces: new Set(), part: other } };
      return this.ask(round, `${pre}The ${piece.part} are solid. Now the ${other} on their own: the app plays the ${piece.part}.`,
        [{ label: 'Skip to both together', run: () => together(`Both together then: ${this._bars(piece.a, piece.z)} at ${pct(sp)}.`) }]);
    }
    if (!same) parent.pieces.add(key);
    together(`${pre}${done.size > 1 ? 'Both parts are solid' : `${noun} solid`}. Now put them together: ${this._bars(piece.a, piece.z)} at ${pct(sp)}, hands and feet.`);
  }

  /** Still need more practice: the same again with a tip, unless the scores say ready or it has stalled. */
  practise() {
    const c = this.cur, sp = c.round.speed, s = c.scores;
    c.more++;
    if (this.scored && s.length >= 2 && s.at(-1) >= PASS && s.at(-2) >= PASS && sp < c.stack.at(-1).target) {
      c.more = 0;
      return this.up(`Your last two were ${s.at(-2)}% and ${s.at(-1)}%. That sounds ready to me.`, [{ label: `One more at ${pct(sp)}`, run: () => this.again('Once more, then.', [], sp) }]);
    }
    const slower = NOTCHES.slice().reverse().find((v) => v < sp);
    if (c.more >= PLATEAU && slower) {
      c.more = 0;
      return this.ask(this.roundAt(slower), `We’ve been round this a few times. A notch slower often locks it in. Try ${pct(slower)}?`,
        [{ label: `Keep at ${pct(sp)}`, run: () => this.again(`${pct(sp)} it is. ${this._tip()}`, [], sp) }]);
    }
    const alts = slower ? [{ label: 'Slow it down', run: () => this.ask(this.roundAt(slower), `${pct(slower)} then. No rush.`) }] : [];
    // With a kit, when the slips were mostly in one part: that part on its own.
    const top = c.stack.at(-1), bias = !top.part && this._hasLimbs(top.a, top.z) && this._limbBias();
    if (bias) alts.push({ label: `Just the ${bias}`, run: () => this.limbRound(bias, sp, `Most of the slips were in your ${bias}.`) });
    this.again(`Same again. ${this._tip()}`, alts, sp);
  }

  /** Ask for the same round again. */
  again(line, alts = [], speed = this.cur.round?.speed ?? this.cur.offer?.round?.speed ?? 1, okLabel) {
    this.ask(this.roundAt(speed), line, alts, okLabel);
  }

  _tip() {
    const c = this.cur, top = c.stack.at(-1), piece = this._detailPiece();
    // On a detail's own bar: its tip first, then the usual ones.
    if (piece && !piece.tipped) { piece.tipped = true; return this._detail(piece.detail).tip; }
    if (this.scored && c.last) {
      const w = c.last.worst, d = w && w.n >= 2 && this._detailsIn(w.measure, w.measure)[0];
      const said = tip(c.last, c.last.score, this.p.model);
      return d && said.startsWith('Bar ') ? `${said} It has the ${esc(lower(d.name))}. ${d.tip}` : said;
    }
    const own = this._detailsIn(top.a, top.z).filter((d) => this.home[d.id] === c.i).map((d) => `${cap(lower(d.name))}: ${d.tip}`);
    const list = [...own, ...(TIPS[c.step.kind] || TIPS.segment)];
    c.tipAt = ((c.tipAt ?? -1) + 1) % list.length;
    return list[c.tipAt];
  }

  /** I'm having a tough time: the coach picks one change and says why; the others stay as alternatives. */
  easier(skipCourse = false) {
    const c = this.cur, sp = c.round.speed, top = c.stack.at(-1);
    // On a detail's own bar, what usually goes wrong with it is the first thing to say.
    const det = this._detailPiece();
    if (det && !det.tipped) { det.tipped = true; return this.again(this._detail(det.detail).tip, [{ label: 'Leave it for now', run: () => this._leaveDetail() }], NOTCHES[0]); }
    c.more = 0;
    if (!skipCourse) c.tough++;
    const slower = sp > 0.75 ? 0.75 : sp > 0.5 ? 0.5 : null;
    const w = c.last?.worst;
    const hint = this.scored && w && w.n >= 2 && w.measure >= top.a && w.measure <= top.z ? w.measure : null;
    const piece = this._piece(top, hint);
    const heard = c.listened.has(`${top.a}-${top.z}`);
    // Hands or feet on their own: with a kit when the slips were mostly in one part,
    // without one as a rung after the first slow-down.
    const canLimb = !top.part && this._hasLimbs(top.a, top.z);
    const bias = canLimb && this._limbBias();
    const limb = canLimb ? bias || this._limbFirst(top.a, top.z) : null;
    const opts = {
      slow: slower && { label: `Slow it down to ${pct(slower)}`, run: (why) => this.ask(this.roundAt(slower), `${why || 'Let’s take the pressure off.'} ${pct(slower)}, and no rush.`, this._others('slow', opts)) },
      piece: piece && { label: `Just ${this._bars(piece[0], piece[1])}`, run: (why) => this.breakDown(piece, sp, why, this._others('piece', opts)) },
      listen: !heard && { label: 'Listen to it first', run: (why) => this.listen(`${why ? `${why} ` : ''}Let’s just listen first. The drums play it while you watch the score and air-drum along.`, this._others('listen', opts)) },
      limb: limb && { label: `Just the ${limb}`, run: (why) => this.limbRound(limb, sp, why, this._others('limb', opts)) },
    };
    // A course lesson for the technique: an alternative at first, the coach's pick on the COURSE_AT-th tough time.
    const co = !skipCourse && !c.courseSaid && this._course();
    if (co && c.tough >= COURSE_AT) {
      c.courseSaid = true;
      return this.offerCourse(co, [{ label: 'Stay here', run: () => this.easier(true) }, { label: 'Park it for now', run: () => this.park() }]);
    }
    if (co) opts.course = { label: `Try the ${co.name} lesson`, run: () => { c.courseSaid = true; this.offerCourse(co, [{ label: 'Stay here', run: () => this.easier(true) }]); } };
    if (bias) return opts.limb.run(`Most of the slips were in your ${bias}.`);
    if (hint != null && piece) return opts.piece.run(`Most of the slips were in bar ${this._num(hint)}.`);
    if (sp >= 0.9 && slower) return opts.slow.run('');
    if (limb && !this.scored && !c.limbSaid) { c.limbSaid = true; return opts.limb.run('Let’s take one part at a time.'); }
    if (piece) return opts.piece.run(top.z - top.a + 1 >= 4 ? 'Let’s split it in two.' : 'Let’s break it down.');
    if (slower) return opts.slow.run('Slower again.');
    if (!heard) return opts.listen.run('');
    this.ask(null, 'This one’s fighting back, and that’s fine: some spots take a few days. Let’s park it and come back to it after the rest.',
      [{ label: 'Keep trying', run: () => this.again('Once more, then. Breathe out and keep it loose.', [], sp) }], 'Park it, move on', () => this.park());
  }

  /** Off the detail's own bar, back to the step. */
  _leaveDetail() {
    const c = this.cur, piece = this._detailPiece();
    c.stack.length = c.stack.indexOf(piece);
    c.tough = 0;
    piece.then('It often comes by itself once the bars around it are easy. ');
  }

  /** The other ways to make it easier, as alternatives on an ask, and parking. */
  _others(not, opts) {
    const out = Object.entries(opts).filter(([k, o]) => k !== not && k !== 'course' && o).map(([, o]) => ({ label: o.label, run: () => o.run('') }));
    // The course lesson, when there is one, takes the second place.
    const co = opts.course && not !== 'course' ? [{ label: opts.course.label, run: () => opts.course.run() }] : [];
    return [...out.slice(0, co.length ? 1 : 2), ...co, { label: 'Park it for now', run: () => this.park() }];
  }

  /** The next piece of a range: halves of 4 bars or more, single bars below that; the hardest not yet practised. */
  _piece(top, hint) {
    const n = top.z - top.a + 1;
    if (n < 2) return null;
    let list = [];
    if (n >= 4) { const mid = top.a + Math.ceil(n / 2) - 1; list = [[top.a, mid], [mid + 1, top.z]]; }
    else for (let b = top.a; b <= top.z; b++) list.push([b, b]);
    list = list.filter(([a, z]) => !top.pieces.has(`${a}-${z}`));
    if (!list.length) return null;
    if (hint != null) { const h = list.find(([a, z]) => hint >= a && hint <= z); if (h) return h; }
    const rate = ([a, z]) => Math.max(...this.plan.bars.slice(a, z + 1).map((b) => b.rating));
    return list.sort((x, y) => rate(y) - rate(x) || x[0] - y[0])[0];
  }

  /** Break it down: loop a smaller piece until it's solid at the speed the range was at, then put it back. */
  breakDown([a, z], speed, why, alts) {
    const part = this.cur.stack.at(-1).part || null;
    const round = { a, z, speed, passes: passesFor(a, z), part, push: { a, z, target: speed, pieces: new Set(), part } };
    this.ask(round, `${why ? `${why} ` : ''}Just ${this._bars(a, z)}${part ? `, ${part} only,` : ''} on ${a === z ? 'its' : 'their'} own at ${pct(speed)}, until it feels easy.`, alts);
  }

  listen(line, alts = []) {
    const c = this.cur, sp = c.round?.speed ?? c.offer?.round?.speed ?? startSpeed(c.step);
    const r = this.roundAt(sp);
    this.ask({ ...r, part: null, listen: true, passes: Math.min(LISTEN_PASSES, r.passes) }, line, alts, 'OK, play it for me');
  }

  /** I know this: one check round at full speed. */
  skip() {
    const c = this.cur, top = c.stack[0];
    if (c.i >= 0) { this._st(c.step).skipped = true; this._save(); }
    this.ask({ ...this.roundAt(1, top), check: true, passes: checkPasses(top.a, top.z) },
      this.scored ? 'Show me, then: full speed. One pass at 90% or more and it’s ticked off.' : 'Show me, then: full speed, and tell me how it felt.',
      [{ label: 'Actually, teach me', run: () => this.begin(c.i, '', c.i < 0 ? c.step : null) }]);
  }

  /** Park it: marked for later; the next step starts. */
  park() {
    const c = this.cur;
    this._react = { mood: 'sleepy' };
    this._parkStep(c.step);
    const n = c.i >= 0 ? this._next(c.i) : this.fullIndex;
    const later = this._hint('parked', ' It’s on the plan under “Parked for later”, and I’ll suggest it again in a few days.');
    if (n < 0 || n === c.i) return this.showPlan(`Parked.${later} That was the last step for now: have a rest and come back to it.`);
    this.begin(n, `Parked for later.${later}`);
  }

  /** Mark a step parked, with when, for the plan's list and the review a few days on. */
  _parkStep(step) {
    if (step.id.startsWith('fix:')) return;
    const st = this._st(step);
    st.parked = true;
    st.parkedAt = Date.now();
    st.bars = step.kind === 'full' ? 'the whole song' : this._bars(step.a, step.z);
    st.why = step.why;
    delete st.reviewAt;
    this._save();
  }

  /** The step is done: tick it off and point at the next one. */
  stepDone(line) {
    const c = this.cur, pm = this.pm;
    clearTimeout(this._stopT);
    this.d.transport.stop();
    c.phase = 'done';
    if (c.i >= 0) { const st = this._st(c.step); st.done = true; st.parked = false; st.speed = 1; }
    const n = c.i >= 0 ? this._next(c.i) : this.fullIndex;
    if (c.i >= 0 && n >= 0) this.prog.step = n;
    this._save();
    c.nextI = n;
    c.line = `${line} ${n < 0 ? 'That was the last piece.' : c.i < 0 ? 'Now the whole song again.' : `Next up: ${esc(this.steps[n].why)}.`}`;
    this.render();
    pm._renderTop();
  }

  /** An extra step on some bars (from the whole song's results); done leads back to the whole song. */
  fix(a, z, lead) {
    this.begin(-1, lead, { id: `fix:${a}-${z}`, kind: 'spot', a, z, why: 'the bars that tripped you up', rating: 6 });
  }

  // ---------- The card ----------

  renderPractice() { return this.render(); }

  render() {
    const c = this.cur;
    if (!c) return false;
    const card = $('playCard');
    const pr = this.pm.pr;
    if (pr && c.phase === 'play' && !c.round?.listen && !c.round?.part) c.hear = pr.hear;
    const round = c.phase === 'ask' ? c.offer.round : c.round;
    const big = !!round?.full;
    card.className = `play-card is-learn-step is-${c.phase}${big ? ' is-learn' : ' is-practice'}`;
    const range = round || c.stack.at(-1);
    const where = this._where(c);
    // The way in, when a piece is broken down.
    const trail = c.stack.map((s) => [s.a, s.z, s.part]);
    if (c.phase === 'ask' && round?.push) trail.push([round.a, round.z, round.push.part]);
    // Hands or feet on the same bars: one place in the trail, not two.
    for (let k = trail.length - 1; k > 0; k--) if (trail[k][0] === trail[k - 1][0] && trail[k][1] === trail[k - 1][1]) trail.splice(k - 1, 1);
    const way = trail.length > 1 ? `<p class="lc-trail">${trail.map(([a, z, part], k) => `<span${k === trail.length - 1 ? ' class="now"' : ''}>${cap(this._bars(a, z))}${part && part !== trail[k - 1]?.[2] ? `, ${part} only` : ''}</span>`).join('<i>›</i>')}</p>` : '';
    const target = round?.push ? round.push.target : c.stack.at(-1).target;
    const ladder = round && c.phase !== 'done' ? `<div class="lc-ladder" role="group" aria-label="Speed">${NOTCHES.map((v) => `<button class="lc-notch${v <= round.speed ? ' on' : ''}${v === round.speed ? ' now' : ''}${v === target && v < 1 ? ' goal' : ''}" data-lspeed="${v}"${c.phase === 'ask' ? '' : ' disabled'} aria-pressed="${v === round.speed}">${pct(v)}</button>`).join('')}</div>` : '';
    const score = c.result?.score ?? c.scores.at(-1);
    const mood = this._mood(`${c.phase}:${c.line}`, c.phase !== 'check' ? PHASE_MOOD[c.phase]
      : score != null ? (score >= PASS ? 'cheer' : score < STRUGGLE ? 'tough' : 'think') : round?.full ? 'cheer' : 'think');
    // A detail being explained takes her line's place; on its own bar, the count stays on show.
    const det = c.phase === 'ask' ? c.detail : null, piece = this._detailPiece();
    const title = piece && c.phase !== 'done' ? this._detail(piece.detail).name : cap(c.step.why);
    const said = det ? this._detailHTML(det, mood) : `<div class="lc-say">${av(mood)}<p><b>${esc(title)}.</b> ${c.line}</p></div>
      ${piece && c.phase !== 'done' ? picHTML(piece.pic) : c.phase === 'ask' ? this._chipsHTML(round) : ''}`;
    if (det) card.classList.add('is-detail');
    // Two halves: what she says, and the controls. Side by side in the dock on a wide screen.
    card.innerHTML = `<div class="lc-main">
      <div class="lc-top">${this._barHTML(c.i)}${voice.voiceButton()}<button class="text-btn" data-l="plan">Plan</button></div>
      <p class="lc-where">${where} · ${range.full ? `${this.plan.bars.length} bars` : this._bars(range.a, range.z)}${round?.part && !round.listen ? ` · ${round.part} only` : ''}</p>
      ${way}
      ${said}
      </div><div class="lc-ctl">
      ${det ? '' : ladder}
      ${this[`_${c.phase}HTML`](round)}</div>`;
    card.hidden = false;
    card.onclick = (e) => this._click(e);
    if (det) { const d = this._detail(det.id); this._speak(`detail:${d.id}`, `${c.line} ${d.name}. ${d.what} ${d.play}`); }
    else this._speak(`${c.phase === 'play' ? 'ask' : c.phase}:${c.line}`, `${title}. ${c.line}`);
    return true;
  }

  /** One detail: its sign, what it is, the count as a picture, how to play it. */
  _detailHTML({ id, w }, mood) {
    const d = this._detail(id);
    return `${this.cur.line ? `<p class="lc-lead">${this.cur.line}</p>` : ''}
      <div class="lc-det-h">${av(mood)}<div><b>${esc(d.name)}</b><small>${this._bars(w.bar, w.z)}${d.where.length > 1 ? ` · in ${d.where.length} bars of the song` : ''}</small></div>${d.tag ? `<span class="lc-tag" aria-hidden="true">${esc(d.tag)}</span>` : ''}</div>
      <div class="lc-det"><p>${esc(d.what)}</p>${picHTML(w.pic)}<p><b>How to play it:</b> ${esc(d.play)}</p></div>`;
  }

  /** The details in an ask's bars, to open. */
  _chipsHTML(round) {
    const list = !round || round.part ? [] : this._detailsIn(round.a, round.z).slice(0, DETAILS_LISTED);
    if (!list.length) return '';
    return `<div class="lc-dets"><span>In here</span>${list.map((d) => `<button class="lc-dchip" data-ldetail="${d.id}" title="What it is and how to play it">${d.tag ? `<i aria-hidden="true">${esc(d.tag)}</i>` : ''}${esc(d.name)}</button>`).join('')}</div>`;
  }

  /** Bonbon's mood: the reaction to the last answer while its line is on show, else `mood`. */
  _mood(key, mood) {
    const r = this._react;
    if (r && (r.key == null || r.key === key)) { r.key = key; return r.mood; }
    this._react = null;
    return mood;
  }

  /** Reads a line aloud once, when it's new (voice.js: only if the voice is on and nothing plays). */
  _speak(key, text) {
    if (this._said === key) return;
    this._said = key;
    voice.line(text);
  }

  /** The card's first line: which step this is. */
  _where(c) { return c.i >= 0 ? `Step ${c.i + 1} of ${this.steps.length} · ${KIND[c.step.kind]}` : 'Extra practice'; }

  _askHTML(round) {
    const { alts, okLabel } = this.cur.offer;
    const what = !round ? '' : round.full ? `<p class="lc-plan">Once through${round.speed < 1 ? `, at ${pct(round.speed)}` : ''}, then we check in</p>`
      : `<p class="lc-plan">${round.listen ? 'You listen' : round.check ? 'Full speed' : round.part ? `You play the ${round.part}, the app the ${OTHER[round.part]}` : 'You play'} · ${round.passes} time${round.passes > 1 ? 's' : ''} round, then we check in</p>`;
    // Both · Hands · Feet: what the player plays, on a round where both parts have enough notes.
    const parts = round && !this.cur.detail && !round.full && !round.listen && !round.check && this._hasLimbs(round.a, round.z)
      ? `<div class="lc-parts" role="group" aria-label="What you play"><span>You play</span>${['both', 'hands', 'feet'].map((k) => `<button class="lc-part${(round.part || 'both') === k ? ' now' : ''}" data-lpart="${k}" aria-pressed="${(round.part || 'both') === k}">${cap(k)}</button>`).join('')}</div>` : '';
    return `${what}${parts}
      <div class="lc-acts">${alts.map((x, k) => `<button class="text-btn" data-lalt="${k}">${esc(x.label)}</button>`).join('')}
        <button class="btn-start" data-l="ok">${esc(okLabel)}</button></div>`;
  }

  _playHTML(round) {
    const c = this.cur, playing = this.d.transport.playing;
    if (round.full) return '';
    const dots = round.passes === Infinity ? '<span>Going round as long as you like</span>'
      : `${Array.from({ length: round.passes }, (_, k) => {
        const s = c.scores[k];
        return `<i class="${k < c.wraps ? 'd' : ''}${k === c.wraps ? ' n' : ''}${s == null ? '' : s >= PASS ? ' ok' : s < STRUGGLE ? ' low' : ' mid'}"></i>`;
      }).join('')}<span>${round.listen ? 'Listening' : 'Pass'} ${Math.min(c.wraps + 1, round.passes)} of ${round.passes}</span>`;
    return `<div class="lc-passes">${dots}</div>
      ${this._scoresHTML('Each time through')}
      <div class="lc-acts">${round.part && !round.listen ? `<button class="chip" data-lhearpart="1" aria-pressed="${!!c.hearPart}">Hear your ${round.part} too</button>` : `<button class="chip" data-phear="1" aria-pressed="${!!this.pm.pr?.hear}">Hear the drums</button>`}
        <button class="icon-btn" data-a="ptoggle" aria-label="${playing ? 'Pause' : 'Play'}"><svg><use href="#i-${playing ? 'pause' : 'play'}"/></svg></button>
        <button class="text-btn" data-l="stop">${round.passes === Infinity ? 'Done' : 'Stop'}</button></div>`;
  }

  _scoresHTML(label) {
    const s = this.cur.scores;
    if (!this.scored || !s.length) return '';
    return `<p class="pp-scores">${label}: ${s.map((x, k) => `<b class="${k === s.length - 1 ? 'last' : ''}${x >= PASS ? ' ok' : x < STRUGGLE ? ' low' : ''}">${x}%</b>`).join('')}</p>`;
  }

  _checkHTML(round) {
    if (round.full) return this._songHTML();
    const top = this.cur.stack.at(-1);
    const goodSub = round.check ? 'Tick it off' : round.speed < top.target ? 'A notch faster' : this.cur.stack.length > 1 ? 'Put it back in' : 'Tick it off';
    return `${this._scoresHTML('This round')}${this._feelHTML(goodSub)}`;
  }

  _feelHTML(goodSub) {
    return `<p class="lc-q">How did that feel?</p>
      <div class="lc-feels">
        <button class="lc-feel is-good" data-feel="good"><b>I’m confident</b><small>${goodSub}</small></button>
        <button class="lc-feel is-more" data-feel="more"><b>Still need more practice</b><small>Same again</small></button>
        <button class="lc-feel is-tough" data-feel="tough"><b>I’m having a tough time</b><small>Let’s make it easier</small></button>
      </div>`;
  }

  _doneHTML() {
    const c = this.cur;
    const next = c.nextI == null || c.nextI < 0 ? 'Back to the plan' : c.i < 0 ? 'The whole song' : 'Next step';
    return `<p class="lc-done"><span>✓</span> ${c.i >= 0 ? `Step ${c.i + 1} done` : 'Done'}</p>
      <div class="lc-acts"><button class="text-btn" data-l="again">Play it again</button><button class="btn-start" data-l="next">${next}</button></div>`;
  }

  // ---------- The whole song ----------

  started() {}
  key(e) {
    const c = this.cur;
    if (e.key === 'Escape' && c && this.pm?.state !== 'running') { this.showPlan(); return true; }
    if (c?.phase === 'ask' && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault?.();
      const f = document.activeElement;
      if (f?.tagName === 'BUTTON' && $('playCard').contains(f)) f.click(); // the button with focus, as the keyboard expects
      else this.ok();
      return true;
    }
    return false;
  }
  frame() { return false; }

  /** The whole song ended: how it went, the bars to fix, then the same check-in. */
  finished(pm) {
    const c = this.cur;
    if (!c || !c.round?.full) return false;
    const st = this._st(c.step);
    const notes = pm.notes.filter((x) => x.kind);
    const speed = pm.opts.speed;
    c.phase = 'check';
    c.result = { speed, score: null, worst: [], ok: 0, total: 0, lean: null };
    if (this.scored && notes.length >= 4) {
      const s = summarize(notes, pm.extras, true);
      if (speed === 1 && (st.best == null || s.score > st.best)) st.best = s.score;
      // The bars that went worst: misses and extra hits.
      const trouble = new Map();
      for (const x of notes) if (x.kind === 'miss') trouble.set(x.measure, (trouble.get(x.measure) || 0) + 1);
      for (const x of pm.extras) trouble.set(x.measure, (trouble.get(x.measure) || 0) + 1);
      const worst = [...trouble].filter(([, n]) => n >= 2).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([m]) => m);
      this.prog.hard = [...new Set([...(this.prog.hard || []), ...worst])].slice(-12);
      this._save();
      const at = speed < 1 ? ` at ${pct(speed)}` : '';
      c.result = { speed, score: s.score, worst, ok: s.ok, total: s.total, lean: s.leans[0] && Math.abs(s.leans[0].ms) >= 25 ? s.leans[0] : null };
      c.line = s.score >= PASS ? `${s.score}%${at}. That was really good.`
        : s.score >= STRUGGLE ? `${s.score}%${at}. Nearly there.${worst.length ? ' These bars cost the most:' : ''}`
          : `${s.score}%${at}. ${worst.length ? 'These bars are where it fell apart:' : 'A tough one.'}`;
    } else {
      c.line = 'That’s the whole song, start to finish.';
    }
    this.render();
    return true;
  }

  _songHTML() {
    const r = this.cur.result;
    const loops = [...r.worst].sort((a, b) => a - b).map((m) => `<button class="chip" data-l="loop:${Math.max(0, m - 1)}-${m}">Bar ${this._num(m)}</button>`).join('');
    const lean = r.lean ? `<p class="pc-kit">Your ${esc((LANE_NAME[r.lean.lane] || r.lean.lane).toLowerCase())} ran ${Math.abs(r.lean.ms)} ms ${r.lean.ms < 0 ? 'early' : 'late'} on average.</p>` : '';
    return `${r.total ? `<p class="pp-scores">${r.ok} of ${r.total} notes on time</p>` : ''}
      ${loops ? `<div class="chips">${loops}</div>` : ''}
      ${lean}
      ${this._feelHTML(r.speed < 1 ? 'A notch faster' : 'Song learned')}`;
  }

  /** The check-in after the whole song. */
  feelSong(answer) {
    const c = this.cur, r = c.result;
    const full = { full: true, a: c.step.a, z: c.step.z };
    if (answer === 'good') {
      if (r.speed < 1) {
        const up = NOTCHES.find((v) => v > r.speed);
        return this.ask({ ...full, speed: up }, up === 1 ? 'Now at full speed, with the recording.' : `Up to ${pct(up)}.`);
      }
      if (r.score != null && r.score < PASS) {
        return this.ask({ ...full, speed: 1 }, `Glad it felt good. ${r.score}% though: let’s get it over ${PASS}%. Once more?`,
          [{ label: 'Call it learned', run: () => this.songLearned() }], 'Once more');
      }
      return this.songLearned();
    }
    if (answer === 'more') {
      const m = r.worst[0];
      const alts = m != null ? [{ label: `Loop bar ${this._num(m)} first`, run: () => this.fix(Math.max(0, m - 1), m, `Bar ${this._num(m)} cost the most.`) }] : [];
      return this.ask({ ...full, speed: r.speed }, 'Again, then. It gets easier every time through.', alts);
    }
    if (r.worst.length) {
      const m = r.worst[0];
      return this.fix(Math.max(0, m - 1), m, `Bar ${this._num(m)} cost the most. Let’s loop it, with a bar of run-up.`);
    }
    const slower = NOTCHES.slice().reverse().find((v) => v < r.speed);
    if (slower) {
      return this.ask({ ...full, speed: slower }, `Let’s take it down to ${pct(slower)}. If the recording can’t play that slowly, the app’s drums play instead.`,
        [{ label: 'Back to the plan', run: () => this.showPlan() }]);
    }
    this.showPlan('The whole song is a big ask. Pick a step from the plan to go over again, then come back to it.');
  }

  songLearned() {
    const st = this._st(this.cur.step);
    st.done = true; st.parked = false;
    this._save();
    this.showPlan(`You’ve learned ${esc(this.p.songRef?.title || this.p.title)}. Brilliant. Try it in Drum Hero for a score.`);
  }

  resultsShown() {}

  left() {
    clearTimeout(this._stopT);
    this._part(null);
    this.d.ekit.judge.removeEventListener('report', this._report);
    this.d.transport.removeEventListener('wrap', this._wrap);
    this.d.transport.removeEventListener('start', this._start);
    $('playCard').onclick = null;
    voice.cancel(true);
    if (this.d.play.guide === this) this.d.play.guide = null;
  }

  /** Quit: from a step, back to the plan; from the plan, out of the coach. */
  leave() {
    if (this.cur || (this.pm && this.pm.state !== 'setup')) this.showPlan();
    else this.d.navigate(this.back);
  }
}

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const lower = (s) => s.charAt(0).toLowerCase() + s.slice(1);
const names = (list) => `${list.slice(0, DETAILS_LISTED).map((d) => lower(d.name)).join(', ')}${list.length > DETAILS_LISTED ? ' and more' : ''}`;
const hardness = (bars, w) => Math.max(...bars.slice(w.bar, w.z + 1).map((b) => b.rating));

/** The count as a picture: the words over a row of slots for the hands and one for the feet. */
const CELL = { hit: '●', small: '•', big: '⬤', open: 'open', shut: 'shut', up: '↑', down: '↓' };
function picHTML(pic) {
  if (!pic) return '';
  const cls = (i) => (pic.beats.includes(i) ? ' beat' : '');
  const on = pic.labels.map((_, i) => pic.rows.some((r) => r.cells[i]));
  return `<div class="lc-pic" style="--n:${pic.labels.length}" aria-hidden="true">
    <span></span>${pic.labels.map((t, i) => `<b class="${cls(i)}${on[i] ? '' : ' off'}">${esc(t)}</b>`).join('')}
    ${pic.rows.map((r) => `<span>${r.name}</span>${r.cells.map((x, i) => `<i class="${cls(i)} ${x ? `c-${x}` : ''}">${CELL[x] || ''}</i>`).join('')}`).join('')}</div>`;
}

/** The first thing said about a step. */
function firstLine(step, speed) {
  if (step.first) return step.first(speed); // a step made outside the plan says its own first line
  const at = `at ${pct(speed)}`;
  switch (step.kind) {
    case 'groove': return `How about we start with the groove? It’s most of the ${step.section ? esc(step.section.replace(/ \d+$/, '').toLowerCase()) : 'song'}${step.count > 2 ? `, and it comes round ${step.count} times` : ''}. Let’s loop it ${at}.`;
    case 'spot': return `${step.count > 1 ? `This comes up ${step.count} times, so it’s worth getting right. ` : ''}A bar of run-up first, then the hard part. Let’s try it ${at}.`;
    case 'segment': return `Now the pieces together, start to end, ${at}.`;
    case 'join': return `Now the change between sections, where it’s easy to lose your place. ${cap(at)}.`;
    default: return `${cap(at)}.`;
  }
}

/** A tip from a pass that wasn't clean: timing leans, misses, the worst bar. */
function tip(d, score, model) {
  const l = d.leans[0];
  if (l && Math.abs(l.ms) >= 25) {
    const lane = (LANE_NAME[l.lane] || l.lane).toLowerCase();
    return l.ms < 0 ? `Your ${lane} is rushing (${-l.ms} ms early). Wait for the line.` : `Your ${lane} is dragging (${l.ms} ms late). Get there a touch sooner.`;
  }
  if (d.extra > d.total * 0.2) return 'Some extra hits in there. Play only what falls.';
  if (d.miss > d.total * 0.2) return 'Some notes got missed. Read the lanes a bar ahead.';
  if (d.worst && d.worst.n >= 2) return `Bar ${model.measures[d.worst.measure]?.number ?? d.worst.measure + 1} is the one to watch.`;
  return score >= PASS ? 'That last one was clean. Do it again.' : 'Keep it loose and keep going.';
}

// ---------- Parked steps and the way back, outside the coach ----------

/** "today", "yesterday", "on Monday", "on 3 Dec". */
export function dayWord(t) {
  const d = new Date(t), now = new Date();
  const days = Math.round((new Date(now.toDateString()) - new Date(d.toDateString())) / DAY);
  if (days <= 0) return 'today';
  if (days === 1) return 'yesterday';
  if (days < 7) return `on ${d.toLocaleDateString('en-GB', { weekday: 'long' })}`;
  return `on ${d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}`;
}

/** A song's parked step to suggest again (the longest parked), or null: parked REVIEW_AFTER days ago, not suggested in REVIEW_GAP. */
export function dueParked(prog, now = Date.now()) {
  let best = null;
  for (const [id, st] of Object.entries(prog?.steps || {})) {
    if (!st.parked || st.done || !st.parkedAt || !st.bars) continue;
    if (now - st.parkedAt < REVIEW_AFTER * DAY || (st.reviewAt && now - st.reviewAt < REVIEW_GAP * DAY)) continue;
    if (!best || st.parkedAt < best.st.parkedAt) best = { id, st };
  }
  return best && { id: best.id, ...best.st };
}

/** Every song's parked steps, the longest parked first: [{ song, title, bars, why, parkedAt }]. For the Songs page. */
export function parkedSpots() {
  const out = [];
  for (const [song, prog] of Object.entries(store.get('learn') || {})) {
    for (const st of Object.values(prog.steps || {})) {
      if (st.parked && !st.done && st.bars) out.push({ song, title: prog.title || '', bars: st.bars, why: st.why || '', parkedAt: st.parkedAt || 0 });
    }
  }
  return out.sort((a, b) => a.parkedAt - b.parkedAt);
}

/**
 * The coach's note outside the coach, called on every route change. Two kinds:
 *   the way back from a course lesson the coach sent the player to ("Back to the coach"),
 *     on every page but the coach and Drum Hero, until it's used, closed or DETOUR_HOURS old;
 *   on a song's page, a step of that song parked a few days ago ("Want another go?"),
 *     at most once every REVIEW_GAP days per step.
 * songOf(id): the full song's id for a pattern id (the song's own pages), or null.
 */
export function coachNote(hash, navigate, songOf) {
  let el = document.getElementById('coachNote');
  const hide = () => { if (el) el.hidden = true; };
  if (/^#\/(play|learn)\//.test(hash) || hash === '#/play') return hide();
  let html = '', go = null, close = null;
  const det = store.get('learnDetour');
  if (det && Date.now() - det.at > DETOUR_HOURS * 3600 * 1000) store.set('learnDetour', null);
  else if (det) {
    html = `<p><b>${esc(det.title)}</b>: Bonbon is keeping your place while you try ${esc(det.name)}.</p>`;
    go = { label: 'Back to the coach', to: `#/learn/${encodeURIComponent(det.song)}` };
    close = () => store.set('learnDetour', null);
  }
  const m = !html && /^#\/p\/(.+)$/.exec(hash);
  const song = m && songOf(decodeURIComponent(m[1]));
  if (song) {
    const all = store.get('learn') || {};
    const due = dueParked(all[song]);
    if (due) {
      all[song].steps[due.id].reviewAt = Date.now(); // said once; not again for a few days
      store.set('learn', all);
      html = `<p>You parked ${esc(due.bars)} (${esc(due.why)}) ${dayWord(due.parkedAt)}. Want another go?</p>`;
      go = { label: 'Another go', to: `#/learn/${encodeURIComponent(song)}`, run: () => store.set('learnAgain', { song, step: due.id }) };
    }
  }
  if (!html) return hide();
  if (!el) {
    el = document.createElement('div');
    el.id = 'coachNote';
    el.className = 'coach-note';
    el.setAttribute('role', 'status');
    document.body.append(el);
  }
  el.innerHTML = `${av('hello')}${html}
    <button class="btn-start" data-cn="go">${esc(go.label)}</button><button class="icon-btn" data-cn="x" aria-label="Close"><svg><use href="#i-close"/></svg></button>`;
  el.hidden = false;
  requestAnimationFrame(() => placeNote(el)); // after the route has drawn its page
  if (!placeNote.on) { placeNote.on = true; addEventListener('resize', () => placeNote(document.getElementById('coachNote'))); }
  el.onclick = (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    el.hidden = true;
    if (b.dataset.cn === 'x') close?.();
    else { go.run?.(); navigate(go.to); }
  };
}

// Sits just above the play controls when a page shows them (taller on a phone), else at its CSS place.
function placeNote(el) {
  if (!el || el.hidden) return;
  const bar = document.getElementById('transport');
  const r = bar?.offsetParent ? bar.getBoundingClientRect() : null;
  el.style.bottom = r && r.height && r.top < innerHeight ? `${Math.round(innerHeight - r.top + 10)}px` : '';
}
