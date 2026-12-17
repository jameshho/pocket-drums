// Song analysis for the coach (ui/learn-mode.js; design in docs/learn-song-coach.md).
//
// Once per song: fingerprint every bar (its notes as lane @ tick within the bar), group
// the bars that are the same pattern, rate each pattern 0–10 for how hard it is, pick
// the tricky spots and plan the path through the song's sections:
//
//   for each section, in order: its groove (when new), its tricky spots (when new),
//   the whole section (when new), the join with the section before; then the full song.
//
// Sections come from the bar labels in the score (Intro, Verse 1, Hook…). A section that
// repeats one already planned, bar for bar, adds nothing. Everything here is plain data
// and deterministic, so step ids stay the same between visits and progress can be saved.

import { TPQ } from './pattern.js';

/** The tunables. The rating weights were set by ear against the songs in the app. */
export const ANALYSIS = {
  spotRating: 6,        // a pattern rated this or more is a tricky spot wherever it is
  oneOffRating: 3.5,    // a one-off (1–2 times in the song) needs this much to count
  grooveRepeats: 4,     // a pattern this common is a groove
  spotsPerSection: 3,   // at most this many spots per section, the hardest first
  maxSpotBars: 2,       // a spot is at most this many bars (plus the run-up bar)
};

const HANDS_OFF = new Set(['kick', 'hhfoot']);
const TOMS = new Set(['tom1', 'tom2', 'floor']);
const LANE_WORD = { hihat: 'hi-hat', crash: 'crash', ride: 'ride', snare: 'snare', tom1: 'high tom', tom2: 'mid tom', floor: 'floor tom', kick: 'kick', hhfoot: 'hi-hat pedal' };

/**
 * model: a pattern model (core/pattern.js); laneOf(code) → lane id.
 * hardBars: bar indexes the player scored badly in earlier Drum Hero runs.
 * Returns { bars, sections, spots, steps }.
 */
export function analyseSong(model, laneOf, { hardBars = [] } = {}) {
  const bpm = model.tempo?.bpm || 100;
  const secPerTick = 60 / (bpm * TPQ);
  const ms = model.measures;

  // ---- 1. Fingerprint every bar ----
  const evByBar = ms.map(() => []);
  for (const e of model.events) {
    if (e.grace) continue;
    const i = ms.findIndex((m) => e.tick >= m.startTick && e.tick < m.startTick + m.ticks);
    if (i >= 0) evByBar[i].push({ lane: laneOf(e.code), code: e.code, at: e.tick - ms[i].startTick, v: e.velocity });
  }
  const bars = ms.map((m, i) => {
    const ev = evByBar[i].sort((a, b) => a.at - b.at || (a.lane < b.lane ? -1 : 1));
    const key = `${m.ticks}|` + ev.map((x) => `${x.code}@${x.at}`).join(',');
    return { i, key, ev, ticks: m.ticks, label: m.label, rating: 0, feats: [] };
  });

  // ---- 2. Group them ----
  const count = new Map();
  for (const b of bars) count.set(b.key, (count.get(b.key) || 0) + 1);
  for (const b of bars) {
    b.count = count.get(b.key);
    const r = rateBar(b, secPerTick);
    b.rating = r.rating;
    b.feats = r.feats;
  }

  // ---- Sections, from the bar labels ----
  const sections = [];
  for (const b of bars) {
    if (b.i === 0 || b.label) sections.push({ name: b.label || 'Start', a: b.i, z: b.i });
    else sections[sections.length - 1].z = b.i;
  }
  // No labels: eight-bar chunks.
  if (sections.length === 1 && bars.length > 12) {
    sections.length = 0;
    for (let a = 0; a < bars.length; a += 8) sections.push({ name: `Bars ${a + 1}–${Math.min(bars.length, a + 8)}`, a, z: Math.min(bars.length - 1, a + 7) });
  }
  // Number repeated names (Hook, Hook → Hook 1, Hook 2) so the coach can tell them apart.
  const seen = new Map();
  for (const s of sections) seen.set(s.name, (seen.get(s.name) || 0) + 1);
  const nth = new Map();
  for (const s of sections) {
    if (seen.get(s.name) > 1 && !/\d$/.test(s.name)) { nth.set(s.name, (nth.get(s.name) || 0) + 1); s.name = `${s.name} ${nth.get(s.name)}`; }
    s.keys = bars.slice(s.a, s.z + 1).map((b) => b.key).join('/');
  }

  // ---- 3–4. The tricky spots ----
  const hard = new Set(hardBars);
  const spots = [];
  const spotKeys = new Set();
  for (const s of sections) {
    // The section's groove: its most common bar. Bars that are just the groove are never spots.
    const inSec = bars.slice(s.a, s.z + 1);
    const tally = new Map();
    for (const b of inSec) tally.set(b.key, (tally.get(b.key) || 0) + 1);
    const grooveKey = [...tally].sort((x, y) => y[1] - x[1])[0]?.[0];
    s.grooveKey = grooveKey;
    s.grooveBar = inSec.find((b) => b.key === grooveKey)?.i ?? s.a;
    const grooveRating = bars[s.grooveBar].rating;
    const cand = inSec.filter((b) => b.ev.length && b.key !== grooveKey && (
      (b.rating >= ANALYSIS.spotRating && b.rating >= grooveRating + 0.5) ||
      hard.has(b.i) ||
      (b.count <= 2 && b.rating >= ANALYSIS.oneOffRating && b.rating >= grooveRating + 1)));
    // Neighbouring candidates make one spot, up to maxSpotBars long.
    const runs = [];
    for (const b of cand) {
      const last = runs[runs.length - 1];
      if (last && b.i === last.z + 1 && b.i - last.a < ANALYSIS.maxSpotBars) last.z = b.i;
      else runs.push({ a: b.i, z: b.i });
    }
    for (const r of runs) {
      const rbars = bars.slice(r.a, r.z + 1);
      r.key = rbars.map((b) => b.key).join('/');
      r.rating = Math.max(...rbars.map((b) => b.rating));
      r.hard = rbars.some((b) => hard.has(b.i));
      r.feats = [...new Set(rbars.flatMap((b) => b.feats))];
      r.section = s.name;
      r.why = whyOf(r, rbars, bars[s.grooveBar]);
      r.count = countRuns(bars, rbars.map((b) => b.key));
    }
    const best = runs.filter((r) => !spotKeys.has(r.key)).sort((x, y) => y.rating - x.rating || x.a - y.a).slice(0, ANALYSIS.spotsPerSection).sort((x, y) => x.a - y.a);
    for (const r of best) { spotKeys.add(r.key); spots.push(r); }
    s.spots = best;
  }

  // ---- 5. The path ----
  const steps = [];
  const grooves = new Set(), secKeys = new Set(), joins = new Set();
  sections.forEach((s, si) => {
    const fresh = !secKeys.has(s.keys);
    secKeys.add(s.keys);
    const gb = bars[s.grooveBar];
    const newGroove = gb.ev.length && !grooves.has(s.grooveKey) && bars.slice(s.a, s.z + 1).filter((b) => b.key === s.grooveKey).length >= 2;
    if (newGroove) {
      grooves.add(s.grooveKey);
      // Two bars: the groove and the bar after it, when that's still in the section.
      const z = s.grooveBar + 1 <= s.z ? s.grooveBar + 1 : s.grooveBar;
      steps.push(step('groove', s.grooveBar, z, `the ${s.name.replace(/ \d+$/, '').replace(/ groove$/i, '').toLowerCase()} groove`, gb.rating, { section: s.name, count: gb.count }));
    }
    for (const r of s.spots) {
      const a = Math.max(0, r.a - 1); // a bar before it as a run-up
      steps.push(step('spot', a, r.z, r.why, r.rating, { section: s.name, count: r.count, focus: [r.a, r.z] }));
    }
    // The whole section, when it's new and has something in it to put together.
    if (fresh && s.z - s.a >= 2 && (s.spots.length || (newGroove && s.z - s.a >= 3))) {
      steps.push(step('segment', s.a, s.z, `the whole ${s.name}`, Math.max(...bars.slice(s.a, s.z + 1).map((b) => b.rating)), { section: s.name }));
    }
    // The way in from the section before: its last two bars and this one's first two,
    // once for each new pair of bars around the join.
    const prev = sections[si - 1];
    // Only where something changes: a new groove, or a fill or hit going into it.
    const changes = prev && (prev.grooveKey !== s.grooveKey || bars[s.a - 1].key !== prev.grooveKey || bars[s.a].key !== s.grooveKey);
    if (changes) {
      const a = Math.max(prev.a, s.a - 2), z = Math.min(s.z, s.a + 1);
      const k = bars.slice(a, z + 1).map((b) => b.key).join('/');
      const r = Math.max(...bars.slice(a, z + 1).map((b) => b.rating));
      const worth = prev.grooveKey !== s.grooveKey ? true : r >= Math.max(2.5, bars[s.grooveBar].rating + 1);
      if (worth && !/^your fill/i.test(s.name) && !joins.has(k) && new Set(k.split('/')).size > 1) {
        joins.add(k);
        steps.push(step('join', a, z, `${prev.name} into ${s.name}`, r, { section: s.name, from: prev.name }));
      }
    }
  });
  steps.push(step('full', 0, bars.length - 1, 'the whole song', Math.max(...bars.map((b) => b.rating)), {}));
  return { bars, sections, spots, steps, bpm };
}

function step(kind, a, z, why, rating, more) {
  return { id: `${kind}:${a}-${z}`, kind, a, z, why, rating: Math.round(rating * 10) / 10, ...more };
}

/** How many times a run of bars (its keys in order) appears in the song. */
function countRuns(bars, keys) {
  let n = 0;
  for (let i = 0; i + keys.length <= bars.length; i++) if (keys.every((k, j) => bars[i + j].key === k)) n++;
  return n;
}

/** A bar's rating, 0–10, and the features that earned it. */
export function rateBar(b, secPerTick) {
  const ev = b.ev;
  if (!ev.length) return { rating: 0, feats: [] };
  const feats = [];
  let r = 0;
  const onsets = [...new Set(ev.map((x) => x.at))];
  const secs = b.ticks * secPerTick;
  // Notes per second (distinct onsets).
  const nps = onsets.length / secs;
  r += clamp((nps - 2) / 1.6, 0, 3);
  if (nps >= 6) feats.push('fast');
  // The fastest gap on the hands.
  const hand = [...new Set(ev.filter((x) => !HANDS_OFF.has(x.lane)).map((x) => x.at))].sort((x, y) => x - y);
  const hg = minGap(hand) * secPerTick;
  if (hg < 0.085) { r += 2; feats.push('fast-hands'); } else if (hg < 0.125) r += 1;
  // Kick doubles: two kicks a sixteenth or less apart.
  const kick = [...new Set(ev.filter((x) => x.lane === 'kick').map((x) => x.at))].sort((x, y) => x - y);
  const kg = minGap(kick);
  if (kg <= TPQ / 4) { r += kg * secPerTick < 0.13 ? 2 : 1.4; feats.push('kick-double'); }
  // Triplets and other tuplets: onsets off the 32nd-note grid.
  if (onsets.some((t) => t % (TPQ / 8) !== 0)) { r += 1.5; feats.push('tuplet'); }
  // Hands and feet against each other: kicks with no hand note at the same time, off the eighth grid.
  const handSet = new Set(hand);
  const between = kick.filter((t) => !handSet.has(t) && t % (TPQ / 2) !== 0).length;
  if (between >= 4) { r += 1.5; feats.push('independence'); } else if (between >= 2) { r += 0.8; feats.push('independence'); }
  // Moving around the kit.
  const toms = new Set(ev.filter((x) => TOMS.has(x.lane)).map((x) => x.lane));
  const tomNotes = ev.filter((x) => TOMS.has(x.lane)).length;
  if (toms.size >= 3) { r += 1.5; feats.push('toms'); } else if (toms.size === 2 || tomNotes >= 4) { r += 0.8; feats.push('toms'); }
  // Open hi-hat off the beat.
  if (ev.some((x) => x.code === 'ho' && x.at % TPQ !== 0)) { r += 0.5; feats.push('open-hh'); }
  // Stops and hits: few notes, mostly cymbals with kick, room around them.
  if (onsets.length <= 4 && ev.some((x) => x.lane === 'crash')) feats.push('hits');
  // A snare roll: many snare notes in a row.
  if (ev.filter((x) => x.lane === 'snare').length >= 6 && !ev.some((x) => x.lane === 'hihat' || x.lane === 'ride')) feats.push('snare-run');
  // Ghost notes: quiet snare notes between the loud ones (a tag for the course link; not rated).
  if (ev.filter((x) => x.lane === 'snare' && x.v != null && x.v <= 0.25).length >= 2) feats.push('ghost');
  return { rating: Math.round(clamp(r, 0, 10) * 10) / 10, feats };
}

/** A short "why" for a spot, from its features: "the triplet fill", "the fast double kick". */
function whyOf(r, rbars, groove) {
  const f = new Set(r.feats);
  const where = rbars.length > 1 || r.a ? '' : '';
  const fillish = f.has('toms') || f.has('snare-run') || f.has('tuplet');
  let w;
  if (f.has('tuplet') && fillish) w = 'the triplet fill';
  else if (f.has('tuplet')) w = 'the triplet feel';
  else if (f.has('kick-double') && f.has('fast')) w = 'the fast double kick';
  else if (f.has('toms')) w = 'the fill around the toms';
  else if (f.has('snare-run')) w = 'the snare run';
  else if (f.has('kick-double')) w = 'the double kick';
  else if (f.has('independence')) w = 'the kick between the hand notes';
  else if (f.has('hits')) w = 'the stop and the hits';
  else if (f.has('fast-hands')) w = 'the fast hands';
  else if (f.has('open-hh')) w = 'the open hi-hat';
  else if (r.hard) w = 'the bar that tripped you up last time';
  else {
    // What's different from the groove: name the drum that changes most.
    const g = new Map(), here = new Map();
    for (const x of groove.ev) g.set(x.lane, (g.get(x.lane) || 0) + 1);
    for (const b of rbars) for (const x of b.ev) here.set(x.lane, (here.get(x.lane) || 0) + 1 / rbars.length);
    const lane = [...here].sort((x, y) => Math.abs(y[1] - (g.get(y[0]) || 0)) - Math.abs(x[1] - (g.get(x[0]) || 0)))[0]?.[0];
    w = lane ? `the ${LANE_WORD[lane] || lane} change` : 'the change';
  }
  return w + where;
}

function minGap(ticks) {
  let g = Infinity;
  for (let i = 1; i < ticks.length; i++) g = Math.min(g, ticks[i] - ticks[i - 1]);
  return g;
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
