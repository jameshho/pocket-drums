// Grades the player's hits from an electronic kit against the notes the app
// plays. Every scheduled note becomes an expected hit at its audio time; each
// kit hit is matched to the nearest unmatched expected hit on the same lane.
// A pass is one time through the loop range; each finished pass gives a report.

// Forgiving on purpose, like a rhythm game: a hit should count when it feels right.
export const ON_TIME = 0.05; // seconds either side that count as on time ("Perfect")
const WINDOW = 0.15; // furthest a hit can come before its note and still count for it
export const LATE_WINDOW = 0.2; // and after it: a late hit still counts (and keeps the streak)
export const GOOD = 0.1; // a hit this close still counts as "Good" in the falling-note feedback

/** The word a hit earns in the falling-note feedback. */
export function gradeOf(x) {
  if (x.kind === 'miss' || x.kind === 'extra') return x.kind;
  const e = Math.abs(x.err);
  return e <= ON_TIME ? 'perfect' : e <= GOOD ? 'good' : x.err < 0 ? 'early' : 'late';
}
const POINTS = { perfect: 1, good: 0.75, early: 0.4, late: 0.4, miss: 0, extra: 0 };
// Drum Hero's score: points per hit, times a multiplier that climbs one step every
// MULT_EVERY hits in a row, up to MULT_MAX. A miss or a wrong hit drops it back to ×1.
const SCORE = { perfect: 100, good: 75, early: 40, late: 40, miss: 0, extra: 0 };
export const MULT_EVERY = 10;
export const MULT_MAX = 4;
export const multFor = (combo) => Math.min(MULT_MAX, 1 + Math.floor(combo / MULT_EVERY));

export class Judge extends EventTarget {
  constructor(transport, drumMap) {
    super();
    this.t = transport;
    this.drumMap = drumMap;
    this.model = null;
    this.on = false;
    this.passes = []; // open passes, oldest first; the last one is being scheduled
    this.recent = []; // judged hits for the lanes view: { time, lane, kind }
    this.measureOf = new Map();
    this.lanesUsed = new Set();
    this.kitLanes = null; // lanes the kit has pads for; notes on others aren't graded
    this.part = null; // lanes being practised on their own (the coach's hands or feet); null: all
    this.resetStats();
  }

  /** Running totals since playback started from stopped (or Drum Hero's run began). */
  resetStats() {
    this.stats = { notes: 0, points: 0, score: 0, mult: 1, bestMult: 1, combo: 0, bestCombo: 0, lostCombo: 0, errs: [], perfect: 0, good: 0, early: 0, late: 0, miss: 0, extra: 0 };
  }

  /** 0–100, or null before the first judged note. */
  get accuracy() {
    const s = this.stats;
    return s.notes ? Math.round((100 * s.points) / s.notes) : null;
  }

  setModel(model) {
    this.model = model;
    this.measureOf = new Map(model.notes.map((n) => [n.id, n.measure]));
    this.lanesUsed = new Set(model.events.map((e) => this._lane(e.code)));
    this.reset();
  }

  setOn(on) {
    this.on = on;
    this.reset();
  }

  reset() {
    this.passes = [];
    this.recent = [];
  }

  _lane(code) { return this.drumMap.instruments[code]?.lane || null; }

  // ---------- Fed by the transport ----------

  /** Playback started (or a new loop pass began): open a pass. */
  begin(full) {
    if (!this.on) return;
    this.passes.push({ expected: [], extras: [], full, cut: false });
  }

  /** A note was just scheduled to sound at audio time `time`. */
  scheduled(e, time) {
    if (!this.on || !this.model) return;
    if (!this.passes.length) this.begin(false);
    const lane = this._lane(e.code);
    if (!lane || (this.kitLanes && !this.kitLanes.has(lane))) return; // a drum this kit doesn't have
    if (this.part && !this.part.has(lane)) return; // the other limbs' part, which the app plays
    const exp = { time, lane, tick: e.tick, noteId: e.noteId, measure: this.measureOf.get(e.noteId) ?? 0, grace: !!e.grace, buzz: e.buzz ? e.buzz * this.t.secPerTick : 0, kind: null, err: 0 };
    this.passes[this.passes.length - 1].expected.push(exp);
    this._emit('expect', exp); // the score clears the last pass's mark on this note
  }

  /** Playback stopped or jumped: notes that will no longer sound are dropped, the open passes end. */
  halt(now, report) {
    if (!this.on) return;
    for (const p of this.passes) {
      p.expected = p.expected.filter((x) => x.kind || x.time <= now - LATE_WINDOW);
      p.cut = true;
    }
    this.sweep(Infinity);
    for (const p of this.passes) this._finish(p, report);
    this.passes = [];
  }

  // ---------- Fed by the kit ----------

  /** A kit hit at audio time `time` on `lane` (null: a pad the map doesn't know). */
  /** Returns true when the hit was graded (a note or a wrong drum), false when it wasn't. */
  hit(lane, time, velocity) {
    if (!this.on || !this.t.playing || !lane) return false;
    if (this.part && !this.part.has(lane)) return false; // playing along on the part the app plays
    let best = null, bestPass = null;
    for (const p of this.passes) {
      for (const x of p.expected) {
        if (x.kind || x.lane !== lane) continue;
        const d = Math.abs(time - x.time);
        if (time - x.time >= -WINDOW && time - x.time <= LATE_WINDOW && (!best || d < Math.abs(time - best.time))) { best = x; bestPass = p; }
      }
    }
    if (best) {
      best.err = time - best.time;
      best.kind = Math.abs(best.err) <= ON_TIME ? 'ok' : best.err < 0 ? 'early' : 'late';
      this._mark(best, time);
      return true;
    }
    if (this._forgiven(lane, time)) return false;
    const pass = this._passAt(time);
    if (!pass) return false;
    const extra = { time, lane, velocity, kind: 'extra' };
    const L = this.t.LAt(time);
    extra.tick = L >= 0 ? this.t.posOf(L) : null;
    if (extra.tick == null) return false; // during the count-in
    extra.measure = this.model.measures.findLast?.((m) => extra.tick >= m.startTick)?.index ?? 0;
    pass.extras.push(extra);
    this._mark(extra, time);
    return true;
  }

  /**
   * Strokes the score asks for but doesn't grade one by one: the grace notes
   * before a flam or drag, the bounces of a buzz roll, and a hi-hat pedal the
   * pattern never uses (many kits send one whenever the pedal closes).
   */
  _forgiven(lane, time) {
    if (lane === 'hhfoot' && !this.lanesUsed.has('hhfoot')) return true;
    for (const p of this.passes) {
      for (const x of p.expected) {
        if (x.lane !== lane) continue;
        if (x.grace && time < x.time && x.time - time < 0.09) return true;
        if (x.buzz && time > x.time && time < x.time + x.buzz + 0.03) return true;
        if (x.kind && Math.abs(time - x.time) < 0.03) return true; // a double trigger of a hit already counted
      }
    }
    return false;
  }

  _passAt(time) {
    for (let i = this.passes.length - 1; i >= 0; i--) {
      const ex = this.passes[i].expected;
      if (ex.length && ex[0].time - WINDOW <= time) return this.passes[i];
    }
    return this.passes[0] || null;
  }

  // ---------- Called every frame ----------

  /** Notes whose window has passed unplayed become misses; finished passes are reported. */
  sweep(now) {
    if (!this.on) return;
    for (const p of this.passes) {
      for (const x of p.expected) {
        if (!x.kind && x.time + LATE_WINDOW < now) { x.kind = 'miss'; this._mark(x, x.time); }
      }
    }
    // Every pass but the one being scheduled is done once its notes are all judged.
    while (this.passes.length > 1 && this.passes[0].expected.every((x) => x.kind)) this._finish(this.passes.shift(), true);
    const cut = this.recent.findIndex((r) => now - r.time < 1);
    if (cut > 0) this.recent.splice(0, cut);
    else if (cut < 0) this.recent.length = 0;
  }

  _mark(x, time) {
    this._count(x);
    // at: the note's own time, so the lanes view can find the note this hit was for.
    this.recent.push({ time, lane: x.lane, kind: x.kind, grade: gradeOf(x), err: x.err || 0, noteId: x.noteId, at: x.time });
    this._emit('mark', x);
  }

  /** Running totals counted again from these judged notes and wrong hits, in order (after a jump in Drum Hero). */
  restat(list) {
    this.resetStats();
    for (const x of list) this._count(x);
  }

  _count(x) {
    const g = gradeOf(x);
    const s = this.stats;
    s.notes++;
    s.points += POINTS[g];
    s[g]++;
    if (g === 'miss' || g === 'extra') {
      if (s.combo) s.lostCombo = s.combo; // the streak that just ended, for the "streak lost" flash
      s.combo = 0;
      s.mult = 1;
    } else {
      s.bestCombo = Math.max(s.bestCombo, ++s.combo);
      s.score += SCORE[g] * s.mult; // the multiplier the hit was played at
      s.mult = multFor(s.combo);
      s.bestMult = Math.max(s.bestMult, s.mult);
      s.errs.push(x.err);
      if (s.errs.length > 16) s.errs.shift();
    }
  }

  _finish(p, report) {
    const notes = p.expected.filter((x) => x.kind);
    if (!report || notes.length < 4) return;
    this._emit('report', summarize(notes, p.extras, p.full && !p.cut));
  }

  _emit(type, detail) { this.dispatchEvent(new CustomEvent(type, { detail })); }
}

/** One pass in numbers and in words. */
export function summarize(notes, extras, full) {
  const total = notes.length;
  const count = (k) => notes.filter((x) => x.kind === k).length;
  const ok = count('ok'), early = count('early'), late = count('late'), miss = count('miss');
  const score = Math.round((100 * ok) / Math.max(1, total + extras.length));
  const onTime = Math.round((100 * ok) / Math.max(1, total));

  // Average offset per drum, when it leans one way clearly enough to say.
  const leans = [];
  const byLane = new Map();
  for (const x of notes) if (x.kind !== 'miss') (byLane.get(x.lane) || byLane.set(x.lane, []).get(x.lane)).push(x.err);
  for (const [lane, errs] of byLane) {
    if (errs.length < 3) continue;
    const mean = errs.reduce((s, e) => s + e, 0) / errs.length;
    if (Math.abs(mean) >= 0.012) leans.push({ lane, ms: Math.round(mean * 1000) });
  }
  leans.sort((a, b) => Math.abs(b.ms) - Math.abs(a.ms));

  // The bar with the most misses and extra hits.
  const trouble = new Map();
  for (const x of notes) if (x.kind === 'miss') trouble.set(x.measure, (trouble.get(x.measure) || 0) + 1);
  for (const x of extras) trouble.set(x.measure, (trouble.get(x.measure) || 0) + 1);
  let worst = null;
  for (const [m, n] of trouble) if (!worst || n > worst.n) worst = { measure: m, n };

  // Notes and slips (misses and wrong hits) per drum, so the coach can tell hands from feet.
  const lanes = {};
  const slot = (l) => (lanes[l] ||= { n: 0, miss: 0 });
  for (const x of notes) { const o = slot(x.lane); o.n++; if (x.kind === 'miss') o.miss++; }
  for (const x of extras) slot(x.lane).miss++;

  return { total, ok, early, late, miss, extra: extras.length, score, onTime, leans, worst, full, lanes };
}
