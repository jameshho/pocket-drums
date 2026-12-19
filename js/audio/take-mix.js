// What backs a recorded take (ui/take-player.js): works out from the take's marks when the
// app's drums, its clicks or the song's recording sounded, plays them, and renders the take
// and the backing into one WAV file.
//
// A take's marks say where the score was at moments of the recording: [seconds, tick or
// null]. They are read every 50 ms with a few ms of jitter, so each stretch of playback is
// fitted with straight lines (one per tempo) instead of being followed mark by mark.
//
// Playing and saving use the same sounds and the same audio graph, so the file sounds like
// what was heard. Nothing here touches the app's transport, mixer or engine state: it only
// reads the engine's decoded samples and channel volumes.

const FIT = 0.03; // s: how far marks may lie from a straight line (their jitter)
const EDGE = 0.06; // s: a little more than the time between two marks
const CHUNK = 30; // s rendered at a time: a long take never needs all of its mix in memory
const PREROLL = 3; // s rendered before each piece and dropped, for the room and the limiter to settle
const RING = 8; // s: no sample rings longer than this
const FADE = 0.01; // s: a song clip fades in and out this fast, so a cut doesn't click

// ---------------- Marks → stretches of playback ----------------

/** s = at + tick * spt, through `pts` ([s, tick]); too short for a slope of its own: `spt` is used. */
function fitLine(pts, spt) {
  const n = pts.length, ms = pts.reduce((a, p) => a + p[0], 0) / n, mt = pts.reduce((a, p) => a + p[1], 0) / n;
  if (n > 3 && pts[n - 1][0] - pts[0][0] > 0.8) {
    let st = 0, tt = 0;
    for (const [s, t] of pts) { st += (s - ms) * (t - mt); tt += (t - mt) ** 2; }
    if (tt > 0 && st > 0) spt = st / tt;
  }
  return { at: ms - mt * spt, spt };
}

/** One line per tempo: split where the marks are furthest from a single one. */
function fitLines(pts, spt) {
  const line = fitLine(pts, spt);
  let worst = 0, k = 0;
  pts.forEach(([s, t], i) => { const d = Math.abs(line.at + t * line.spt - s); if (d > worst) { worst = d; k = i; } });
  if (worst <= FIT || pts.length < 8 || pts[pts.length - 1][0] - pts[0][0] < 1) return [{ ...line, t0: pts[0][1], t1: pts[pts.length - 1][1] }];
  k = Math.max(3, Math.min(pts.length - 4, k));
  return [...fitLines(pts.slice(0, k + 1), line.spt), ...fitLines(pts.slice(k), line.spt)];
}

/**
 * The stretches of a take in which the score played straight on, in order:
 * { from, to: seconds into the take, pts: its marks, lines: [{ at, spt, t0, t1 }] }.
 * A pause, a jump and each pass of a loop start a new one. Ticks run from t0 up to, not
 * including, t1; the ends reach out to the bar line the playback started or wrapped at.
 * `open`: the score was already playing when the recording began.
 */
export function takeRuns(marks, model, bpm, duration) {
  if (!model || !marks?.length) return [];
  const nominal = 60 / ((bpm || model.tempo.bpm) * model.unitTicks);
  const groups = [];
  let g = null;
  marks.forEach(([s, t], i) => {
    if (t == null) { g = null; return; }
    const p = g?.pts[g.pts.length - 1];
    if (p) {
      const ds = s - p[0];
      if (t >= p[1] && Math.abs((t - p[1]) * nominal - ds) <= 0.04 + 0.6 * ds) { g.pts.push([s, t]); g.last = i; return; }
    }
    groups.push(g = { pts: [[s, t]], first: i, last: i });
  });
  const bars = [...model.measures.map((m) => m.startTick), model.totalTicks];
  return groups.map(({ pts, first, last }) => {
    while (pts.length > 1 && pts[1][1] === pts[0][1]) pts.shift(); // just after a jump the position waits
    const lines = fitLines(pts, nominal);
    const a = lines[0], b = lines[lines.length - 1];
    const before = marks[first - 1]?.[0], after = marks[last + 1]?.[0];
    // Playback began between two marks: at the bar line there, if there is one.
    const bar = bars.filter((x) => x <= a.t0 + 1 && a.at + x * a.spt >= (before ?? 0) - EDGE).pop();
    a.t0 = before == null ? Math.max(0, -a.at / a.spt) : bar ?? Math.max(0, a.t0 - 0.03 / a.spt);
    const hi = after ?? Math.min(duration, pts[pts.length - 1][0] + EDGE);
    b.t1 = bars.find((x) => x >= b.t1 - 1 && b.at + x * b.spt <= hi + EDGE) ?? Math.max(b.t1 + 1, (hi - b.at) / b.spt);
    return { pts, lines, from: a.at + a.t0 * a.spt, to: b.at + b.t1 * b.spt, open: before == null };
  });
}

/**
 * Where the song's recording was during the take, or null when the take wasn't played at one
 * of the `rates` the recording can have: { rate, parts: [{ from, to, at }] }. From `from` to
 * `to` (seconds into the take) the recording is at `at + rate * seconds`.
 * timeOf(tick): the recording's time at a score position.
 */
export function songParts(runs, timeOf, duration, { rate, rates = [1, 0.75, 0.5], endTick = Infinity } = {}) {
  if (!runs.length) return null;
  const long = runs.reduce((a, b) => (b.to - b.from > a.to - a.from ? b : a));
  const p = long.pts, q = p[p.length - 1];
  const speed = (timeOf(q[1]) - timeOf(p[0][1])) / (q[0] - p[0][0]);
  if (!rate) {
    rate = rates.reduce((a, b) => (Math.abs(b - speed) < Math.abs(a - speed) ? b : a));
    if (!(q[0] - p[0][0] > 1) || Math.abs(speed / rate - 1) > 0.03) return null;
  }
  const parts = [];
  for (const r of runs) {
    const at = r.pts.map(([s, t]) => timeOf(t) - rate * s).sort((x, y) => x - y);
    const mid = at[at.length >> 1];
    if (at[0] < mid - 0.2 || at[at.length - 1] > mid + 0.2) return null; // played at some other tempo
    const prev = parts[parts.length - 1];
    if (prev && Math.abs(prev.at - mid) < 0.06) { prev.to = r.to; continue; } // the recording went straight on
    // The recording is heard for a moment before the score joins it: its intro, or a lead-in bar.
    const lead = prev ? Math.min(r.from - prev.to, 2) : r.from;
    parts.push({ from: Math.max(r.from - lead, -mid / rate, 0), to: r.to, at: mid });
  }
  // After the last note the recording plays on; after a stop it doesn't.
  const last = runs[runs.length - 1], end = last.lines[last.lines.length - 1].t1;
  if (end >= endTick - 1) parts[parts.length - 1].to = duration;
  return { rate, parts };
}

// ---------------- What sounds when ----------------

/** The same choices each time, so a saved mix is what was heard. */
function random(seed) {
  return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/**
 * Every sound the app makes over the take, sorted: { time, buffer, gain, out, choke? }.
 * kind: 'drums' (with the count-in) or 'click' (every beat). countIn: at most this many
 * bars counted in, as far as the silence before the first note has room for them.
 */
export function takeHits(engine, model, runs, kind, countIn = 0) {
  const raw = [], rnd = random(7), last = {};
  const click = (time, accent) => raw.push({ time, click: accent ? 'hi' : 'lo' });
  let bars = null;
  runs.forEach((run, i) => {
    const gap = run.from - (runs[i - 1]?.to ?? 0);
    const a = run.lines[0];
    const m = model.measures.find((x) => a.t0 >= x.startTick && a.t0 < x.startTick + x.ticks);
    if (m && !run.open) {
      const fits = Math.floor((gap + 0.05) / (m.ticks * a.spt));
      bars ??= Math.min(countIn, fits);
      for (let b = 1; b <= Math.min(bars, fits); b++) m.groups.forEach((g, j) => click(run.from - (b * m.ticks - g.start) * a.spt, j === 0));
    }
    for (const { at, spt, t0, t1 } of run.lines) {
      const inside = (x) => x.tick >= t0 - 0.5 && x.tick < t1 - 0.5;
      if (kind === 'click') { for (const b of model.beats) if (inside(b)) click(at + b.tick * spt, b.downbeat); continue; }
      for (const e of model.events) {
        if (!inside(e)) continue;
        const t = at + e.tick * spt, hit = (time, velocity) => raw.push({ time, sound: e.sound, velocity });
        // Grace notes and buzz strokes as in audio/transport.js.
        if (e.grace) {
          const g = Math.min(0.032, spt * model.unitTicks * 0.08), n = e.grace === 'dr' ? 2 : 1;
          for (let k = n; k >= 1; k--) hit(t - g * k * (n === 2 ? 0.75 : 1), e.graceVelocity * (e.velocity + 0.2));
        }
        hit(t, e.velocity);
        if (e.buzz) {
          const len = Math.min(e.buzz * spt, 0.4), n = Math.max(2, Math.round(len / 0.03));
          for (let k = 1; k < n; k++) hit(t + (len * k) / n, e.velocity * (0.5 - 0.22 * (k / n)));
        }
      }
    }
  });
  raw.sort((a, b) => a.time - b.time);
  const open = {}, out = [];
  for (const r of raw) {
    if (r.click) { if (engine.clickBuffers) out.push({ time: r.time, buffer: engine.clickBuffers[r.click], gain: 1, out: 'click' }); continue; }
    const inst = engine.instruments[r.sound];
    if (!inst?.layers.length) continue;
    // Which sample, how loud and what chokes it: as in audio/engine.js hit().
    const v = Math.max(0.02, Math.min(1, r.velocity * (0.97 + rnd() * 0.06)));
    const li = Math.min(inst.layers.length - 1, Math.floor(v ** 1.25 * inst.layers.length)), layer = inst.layers[li];
    let ri = Math.floor(rnd() * layer.length);
    if (layer.length > 1 && ri === last[r.sound + li]) ri = (ri + 1) % layer.length;
    last[r.sound + li] = ri;
    const h = { time: r.time, buffer: layer[ri], gain: 0.42 + 0.58 * v, out: r.sound };
    const group = engine.chokeOf[r.sound];
    if (group) {
      for (const o of open[group] || []) if (o.time < h.time) o.choke = h.time;
      open[group] = (open[group] || []).filter((o) => o.choke == null);
      if (r.sound === 'hh-open' || r.sound === 'hh-half') open[group].push(h);
    }
    out.push(h);
  }
  return out;
}

/**
 * The user's own file of the song as clips under the take, from songParts() at full speed:
 * { time, buffer, offset, length }. later: seconds the song is moved against the lesson's timing.
 */
export function songClips(song, buffer, later = 0) {
  if (song.rate !== 1) return [];
  return song.parts.map(({ from, to, at }) => {
    const time = Math.max(from, later - at), offset = time + at - later;
    return { time, buffer, offset, length: Math.min(to - time, buffer.duration - offset) };
  }).filter((c) => c.length > 0.02);
}

// ---------------- Audio graph ----------------

const CEILING = 0.97, KNEE = 0.8, SPAN = 8;
/** Straight up to KNEE, then bending towards CEILING: nothing that reaches the output clips. */
function softCurve() {
  const n = 16385, c = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const x = ((i / (n - 1)) * 2 - 1) * SPAN, a = Math.abs(x);
    c[i] = a <= KNEE ? x : Math.sign(x) * (KNEE + (CEILING - KNEE) * Math.tanh((a - KNEE) / (CEILING - KNEE)));
  }
  return c;
}

function room(ctx) {
  const rnd = random(3), len = Math.round(ctx.sampleRate * 0.9), buf = ctx.createBuffer(2, len, ctx.sampleRate);
  for (let ch = 0; ch < 2; ch++) {
    const d = buf.getChannelData(ch);
    let lp = 0;
    for (let i = 0; i < len; i++) {
      const t = i / ctx.sampleRate;
      lp += 0.35 * ((rnd() * 2 - 1) - lp);
      d[i] = lp * Math.exp(-t * 7.5) * (t < 0.008 ? t / 0.008 : 1);
    }
  }
  return buf;
}

/** The output both sides meet in: `take` and `music` are gains to set, with a limiter behind them. */
export function mixGraph(ctx, engine) {
  const gain = (v, to) => { const g = ctx.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
  const comp = (o, to) => { const c = ctx.createDynamicsCompressor(); for (const k in o) c[k].value = o[k]; c.connect(to); return c; };
  const shape = ctx.createWaveShaper();
  shape.curve = softCurve();
  shape.connect(ctx.destination);
  // The browser's compressor also turns everything up by (1 / its gain at full scale) ^ 0.6: undo it.
  const limit = comp({ threshold: -4, knee: 0, ratio: 20, attack: 0.002, release: 0.15 }, gain(10 ** ((-4 * 0.95 * 0.6) / 20) / SPAN, shape));
  const take = gain(1, limit), music = gain(1, limit);
  // The app's drums as audio/engine.js plays them: channel volumes, pan, a small room, its compressor.
  const master = gain(0.9, comp({ threshold: -8, knee: 6, ratio: 3, attack: 0.003, release: 0.12 }, music));
  const verb = ctx.createConvolver();
  verb.buffer = room(ctx);
  verb.connect(master);
  const bus = gain(1, master);
  bus.connect(gain(0.14, verb));
  const outs = { song: music };
  // Volumes from the mixer, but not its mutes: a drum muted for practice is still part of the music here.
  const level = (id) => (engine.mix[id]?.volume ?? 0.8) ** 2 * 1.6;
  const out = (id) => {
    if (outs[id]) return outs[id];
    if (id === 'click') return (outs.click = gain(level('click'), master));
    const { def } = engine.instruments[id];
    let to = bus;
    if (ctx.createStereoPanner) { to = ctx.createStereoPanner(); to.pan.value = def.pan ?? 0; to.connect(bus); }
    return (outs[id] = gain((def.level ?? 1) * level(def.channel), to));
  };
  return { ctx, take, music, out, close() { shape.disconnect(); limit.disconnect(); } };
}

/** Plays hit `h` where the take's second `pos` falls at context time `when`; one already ringing joins midway. */
export function playHit(graph, h, pos, when) {
  const { ctx } = graph, skip = Math.max(0, pos - h.time);
  if (skip >= h.buffer.duration || (h.choke != null && h.choke + 0.1 < pos)) return null;
  const src = ctx.createBufferSource(), g = ctx.createGain();
  src.buffer = h.buffer;
  g.gain.value = h.gain;
  src.connect(g).connect(graph.out(h.out));
  src.start(when + Math.max(0, h.time - pos), skip);
  if (h.choke != null) {
    const c = when + Math.max(0, h.choke - pos);
    g.gain.setTargetAtTime(0, c, 0.018);
    src.stop(c + 0.2);
  }
  src.onended = () => g.disconnect();
  return { src, g };
}

/** The same for a clip of the song. */
export function playClip(graph, c, pos, when) {
  const { ctx } = graph, skip = Math.max(0, pos - c.time);
  if (skip >= c.length) return null;
  const at = when + Math.max(0, c.time - pos), end = at + c.length - skip;
  const src = ctx.createBufferSource(), g = ctx.createGain();
  src.buffer = c.buffer;
  src.connect(g).connect(graph.out('song'));
  g.gain.setValueAtTime(0, at);
  g.gain.linearRampToValueAtTime(1, at + FADE);
  g.gain.setValueAtTime(1, Math.max(at + FADE, end - FADE));
  g.gain.linearRampToValueAtTime(0, Math.max(at + FADE, end) + 0.001);
  src.start(at, c.offset + skip, c.length - skip);
  src.onended = () => g.disconnect();
  return { src, g };
}

/** Index of the first hit that can still be heard at `pos`. */
export function firstHit(hits, pos) {
  let lo = 0, hi = hits.length;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (hits[mid].time < pos - RING) lo = mid + 1; else hi = mid; }
  return lo;
}

// ---------------- Files ----------------

const mixRate = (engine) => { const r = engine.ctx?.sampleRate; return r >= 44100 && r <= 48000 ? r : 44100; };
const OfflineCtx = () => window.OfflineAudioContext || window.webkitOfflineAudioContext;

/** Decodes an audio Blob at the rate mixes are made in. Rejects when the browser can't read it. */
export async function decodeBlob(engine, blob) {
  const data = await blob.arrayBuffer();
  const ctx = new (OfflineCtx())(1, 1, mixRate(engine));
  const buf = await new Promise((ok, err) => ctx.decodeAudioData(data, ok, (e) => err(e || new Error('undecodable')))?.catch?.(err)); // callbacks for older Safari
  if (!buf?.length) throw new Error('empty');
  return buf;
}

function wavHeader(frames, rate) {
  const v = new DataView(new ArrayBuffer(44)), bytes = frames * 4;
  const str = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, 'RIFF'); v.setUint32(4, 36 + bytes, true); str(8, 'WAVEfmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true);
  v.setUint32(24, rate, true); v.setUint32(28, rate * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true);
  str(36, 'data'); v.setUint32(40, bytes, true);
  return v.buffer;
}

/** The size of the file renderMix() makes, in bytes. */
export const mixSize = (engine, seconds) => 44 + Math.ceil(seconds * mixRate(engine)) * 4;

/**
 * The take and its backing as one 16-bit stereo WAV Blob, as long as the take.
 * take: its AudioBuffer. hits, clips: the backing. nudge: seconds the take is moved
 * (negative: earlier). takeGain, musicGain as set on the graph. onProgress(0…1). signal: AbortSignal.
 */
export async function renderMix({ engine, take, hits = [], clips = [], nudge = 0, takeGain = 1, musicGain = 1, onProgress, signal }) {
  const rate = mixRate(engine), frames = Math.ceil(take.duration * rate), parts = [wavHeader(frames, rate)];
  const stopped = () => { if (signal?.aborted) throw new DOMException('Stopped', 'AbortError'); };
  for (let a = 0; a < frames; a += CHUNK * rate) {
    const b = Math.min(frames, a + CHUNK * rate), start = Math.max(0, a - PREROLL * rate), from = start / rate;
    const ctx = new (OfflineCtx())(2, b - start, rate), graph = mixGraph(ctx, engine);
    graph.take.gain.value = takeGain;
    graph.music.gain.value = musicGain;
    const src = ctx.createBufferSource(), off = from - nudge;
    src.buffer = take;
    src.connect(graph.take);
    if (off < take.duration) src.start(Math.max(0, -off), Math.max(0, off));
    for (const c of clips) if (c.time < b / rate) playClip(graph, c, from, 0);
    for (let i = firstHit(hits, from); i < hits.length && hits[i].time < b / rate; i++) playHit(graph, hits[i], from, 0);
    const buf = await new Promise((ok, err) => { // the event form for older Safari
      ctx.oncomplete = (e) => ok(e.renderedBuffer);
      ctx.startRendering()?.catch?.(err);
    });
    stopped();
    const L = buf.getChannelData(0), R = buf.getChannelData(1), n = b - a, skip = a - start;
    const pcm = new Int16Array(n * 2);
    for (let i = 0; i < n; i++) {
      pcm[i * 2] = Math.max(-1, Math.min(1, L[i + skip])) * 32767;
      pcm[i * 2 + 1] = Math.max(-1, Math.min(1, R[i + skip])) * 32767;
    }
    parts.push(new Blob([pcm])); // the browser may keep a Blob outside the page's memory
    onProgress?.(b / frames);
    await new Promise((r) => setTimeout(r));
    stopped();
  }
  return new Blob(parts, { type: 'audio/wav' });
}
