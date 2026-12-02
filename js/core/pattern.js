// Pattern compiler: turns pattern JSON (see docs/pattern-format.md) into a
// timing model shared by the audio scheduler and the notation renderer.

export const TPQ = 3360; // ticks per quarter (divisible by 3, 5, 7 and 32nds)

const DUR_Q = { 1: 4, 2: 2, 4: 1, 8: 0.5, 16: 0.25, 32: 0.125 };
const DYN = ['pp', 'p', 'mp', 'mf', 'f', 'ff'];
const UNIT_TICKS = { h: TPQ * 2, q: TPQ, 'q.': TPQ * 1.5, 8: TPQ / 2 };
const HIT_RE = /^(\()?([a-z][a-z0-9]*)(\))?(>)?(?::(fl|dr|z))?(?:@([0-9.]+))?$/;

export class PatternError extends Error {}

function parseTimeSig(ts) {
  const [num, den] = String(ts).split('/').map(Number);
  if (!num || !den) throw new PatternError(`Bad time signature "${ts}"`);
  return { num, den };
}

/** Beat groups in ticks: compound meters group in 3s, x/4 by quarter. */
function beatGroups(ts, grouping) {
  const unit = (TPQ * 4) / ts.den;
  let g = grouping;
  if (!g) {
    if (ts.den === 8 && ts.num % 3 === 0 && ts.num > 3) g = Array(ts.num / 3).fill(3);
    else if (ts.den === 8) { g = []; let n = ts.num; while (n > 3) { g.push(2); n -= 2; } g.push(n); }
    else g = Array(ts.num).fill(1);
  }
  const total = g.reduce((a, b) => a + b, 0);
  if (total !== ts.num) throw new PatternError(`Grouping ${g.join('+')} does not match ${ts.num}/${ts.den}`);
  const out = [];
  let t = 0;
  for (const n of g) { out.push({ start: t, length: n * unit, units: n, unit }); t += n * unit; }
  return out;
}

function parseEntry(str, drumMap, where) {
  const parts = String(str).trim().split(/\s+/);
  const durTok = parts.shift();
  const m = /^(1|2|4|8|16|32)(\.{0,2})$/.exec(durTok);
  if (!m) throw new PatternError(`${where}: bad duration "${durTok}" in "${str}"`);
  const dots = m[2].length;
  let q = DUR_Q[m[1]];
  q = q * (dots === 0 ? 1 : dots === 1 ? 1.5 : 1.75);
  const entry = { duration: m[1], dots, ticks: Math.round(q * TPQ), hits: [], rest: false, sticking: null, dynamic: null, repeat: 1 };
  for (const p of parts) {
    if (p === 'r') { entry.rest = true; continue; }
    if (/^(R|L|B)$/.test(p)) { entry.sticking = p; continue; }
    if (DYN.includes(p)) { entry.dynamic = p; continue; }
    if (/^\*\d+$/.test(p)) { entry.repeat = Number(p.slice(1)); continue; }
    const h = HIT_RE.exec(p);
    if (!h || !drumMap.instruments[h[2]]) throw new PatternError(`${where}: unknown token "${p}" in "${str}"`);
    if (!!h[1] !== !!h[3]) throw new PatternError(`${where}: unbalanced ghost parentheses "${p}"`);
    entry.hits.push({ code: h[2], ghost: !!h[1], accent: !!h[4], grace: h[5] && h[5] !== 'z' ? h[5] : null, buzz: h[5] === 'z', velocity: h[6] ? Number(h[6]) : null });
  }
  if (entry.rest && entry.hits.length) throw new PatternError(`${where}: rest cannot contain hits "${str}"`);
  if (!entry.rest && !entry.hits.length) throw new PatternError(`${where}: empty note "${str}"`);
  return entry;
}

/** Expand a voice array (strings, repeats and tuplet groups) into flat items. */
function parseVoice(list, drumMap, where) {
  const items = [];
  const tuplets = [];
  const push = (raw, scale, tupletIdx, tupletNum = null) => {
    const e = parseEntry(raw, drumMap, where);
    for (let i = 0; i < e.repeat; i++) items.push({ ...e, ticks: Math.round(e.ticks * scale), tuplet: tupletIdx, tupletNum });
  };
  for (const raw of list || []) {
    if (typeof raw === 'string') { push(raw, 1, null); continue; }
    if (raw && raw.tuplet) {
      const [num, occ] = String(raw.tuplet).split(':').map(Number);
      if (!num || !occ) throw new PatternError(`${where}: bad tuplet "${raw.tuplet}"`);
      const start = items.length;
      raw.notes.forEach((n) => push(n, occ / num, tuplets.length, num));
      tuplets.push({ start, count: items.length - start, num, occ });
      continue;
    }
    throw new PatternError(`${where}: unrecognised entry ${JSON.stringify(raw)}`);
  }
  return { items, tuplets };
}

export function countLabel(offset, group, compound, tupletNum) {
  // offset: ticks from start of the beat group; group: {length, units, unit}
  if (group.units > 1 || compound) {
    const eighth = group.unit;
    if (offset % eighth === 0) return ['', '&', 'a', '&', 'a'][offset / eighth] ?? '';
    return '';
  }
  const f = offset / group.length;
  const near = (x) => Math.abs(f - x) < 1e-6;
  if (tupletNum && tupletNum !== 3 && !near(0.5)) return '';
  if (near(0.25)) return 'e';
  if (near(0.5)) return '&';
  if (near(0.75)) return 'a';
  if (near(1 / 3)) return 'trip';
  if (near(2 / 3)) return 'let';
  return '';
}

export function compilePattern(json, drumMap) {
  if (!json || !Array.isArray(json.measures) || !json.measures.length) throw new PatternError('Pattern has no measures');
  const baseTs = json.timeSignature || '4/4';
  const tempo = { bpm: json.tempo?.bpm ?? 90, unit: json.tempo?.unit ?? 'q' };
  if (!UNIT_TICKS[tempo.unit]) throw new PatternError(`Unknown tempo unit "${tempo.unit}"`);

  // Resolve {copy: n, ...overrides}
  const raw = json.measures.map((m, i, all) => {
    if (m.copy === undefined) return m;
    const src = all[m.copy];
    if (!src || src.copy !== undefined || m.copy >= i) throw new PatternError(`Measure ${i + 1}: invalid copy reference`);
    const { copy, ...over } = m;
    return { ...src, ...over };
  });

  const measures = [];
  const notes = [];
  const events = [];
  let tick = 0;
  let dynamic = json.dynamic || 'mf';
  let lastTs = null;

  raw.forEach((m, mi) => {
    const where = `Measure ${mi + 1}`;
    const tsStr = m.timeSignature || (mi === 0 ? baseTs : lastTs.str);
    const ts = { ...parseTimeSig(tsStr), str: tsStr };
    const grouping = m.grouping || (tsStr === baseTs ? json.grouping : null);
    const groups = beatGroups(ts, grouping);
    const length = (TPQ * 4 * ts.num) / ts.den;
    const compound = ts.den === 8;
    if (m.dynamic) dynamic = m.dynamic;
    const measure = {
      index: mi, number: mi + 1, ts, groups, compound, startTick: tick, ticks: length,
      label: m.label || null, dynamic: m.dynamic || null,
      showTimeSig: !lastTs || lastTs.str !== tsStr, voices: {}, hairpins: m.hairpins || [],
      dynamicMarks: [], onsets: new Map(),
    };
    if (m.dynamic) measure.dynamicMarks.push({ voice: 'hands', index: 0, value: m.dynamic });

    for (const voiceName of ['hands', 'feet']) {
      const { items, tuplets } = parseVoice(m[voiceName] || [`${voiceName === 'hands' ? 1 : 1} r`], drumMap, `${where} ${voiceName}`);
      // Default: full-measure rest if voice missing
      if (!m[voiceName]) { items.length = 0; items.push({ duration: '1', dots: 0, ticks: length, hits: [], rest: true, sticking: null, dynamic: null, tuplet: null, wholeRest: true }); }
      let t = 0;
      items.forEach((it, idx) => {
        it.id = `m${mi}-${voiceName[0]}${idx}`;
        it.voice = voiceName;
        it.measure = mi;
        it.offset = t;
        it.tick = tick + t;
        if (it.dynamic) { dynamic = it.dynamic; measure.dynamicMarks.push({ voice: voiceName, index: idx, value: it.dynamic }); }
        it.level = dynamic;
        // counting label
        const g = groups.find((gr) => t >= gr.start && t < gr.start + gr.length) || groups[groups.length - 1];
        const off = t - g.start;
        it.count = off === 0 ? String(groups.indexOf(g) + 1) : countLabel(off, g, compound, it.tupletNum);
        if (!it.rest) {
          const key = t;
          if (!measure.onsets.has(key)) measure.onsets.set(key, []);
          measure.onsets.get(key).push(it.id);
        }
        t += it.ticks;
        notes.push(it);
      });
      if (Math.abs(t - length) > 1) {
        throw new PatternError(`${where} ${voiceName}: lasts ${+(t / TPQ).toFixed(3)} quarter notes, expected ${+(length / TPQ).toFixed(3)} (${tsStr})`);
      }
      measure.voices[voiceName] = { items, tuplets };
    }

    // Velocities: dynamic level, accents, ghosts, hairpins
    const base = (lvl) => drumMap.dynamics[lvl] ?? 0.68;
    for (const voiceName of ['hands', 'feet']) {
      const { items } = measure.voices[voiceName];
      const ramp = new Map();
      for (const hp of measure.hairpins.filter((h) => (h.voice || 'hands') === voiceName)) {
        const span = Math.max(1, hp.to - hp.from);
        for (let i = hp.from; i <= hp.to; i++) {
          const p = (i - hp.from) / span;
          ramp.set(i, hp.type === '>' ? 1.12 - p * 0.4 : 0.72 + p * 0.4);
        }
      }
      items.forEach((it, idx) => {
        if (it.rest) return;
        for (const h of it.hits) {
          let v;
          if (h.velocity != null) v = h.velocity;
          else if (h.ghost) v = drumMap.ghostVelocity;
          else {
            v = base(it.level) * (ramp.get(idx) ?? 1);
            if (h.accent) v += drumMap.accentBoost;
          }
          h.vel = Math.max(0.05, Math.min(1, v));
          const inst = drumMap.instruments[h.code];
          events.push({
            tick: it.tick, sound: inst.sound, code: h.code, velocity: h.vel, noteId: it.id,
            grace: h.grace, graceVelocity: drumMap.graceVelocity, buzz: h.buzz ? it.ticks : 0,
          });
        }
      });
    }
    lastTs = ts;
    tick += length;
    measures.push(measure);
  });

  events.sort((a, b) => a.tick - b.tick);
  notes.sort((a, b) => a.tick - b.tick);
  const beats = [];
  measures.forEach((m) => m.groups.forEach((g, i) => beats.push({ tick: m.startTick + g.start, downbeat: i === 0, measure: m.index })));

  return {
    id: json.id, title: json.title, difficulty: json.difficulty, style: json.style,
    description: json.description, focus: json.focus || [], tempo, unitTicks: UNIT_TICKS[tempo.unit],
    measures, notes, events, beats, totalTicks: tick,
  };
}

export function measureAt(model, tick) {
  const ms = model.measures;
  for (let i = ms.length - 1; i >= 0; i--) if (tick >= ms[i].startTick) return ms[i];
  return ms[0];
}
