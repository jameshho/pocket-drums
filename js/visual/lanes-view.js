// Falling-note lanes (rhythm-game style). Notes fall toward a hit line in
// real time; the kick is a full-width bar. Lanes come from "lane" in
// data/drum-map.json, and only lanes used by the current pattern are shown.

import { MULT_EVERY, MULT_MAX, multFor, ON_TIME, GOOD, LATE_WINDOW } from '../input/judge.js';

// The multiplier's colour at each step: ×1 grey, ×2 blue, ×3 purple, ×4 gold.
const MULT_COL = { 1: '#8b949e', 2: '#4c9dff', 3: '#b77cff', 4: '#e3b341' };

const LANES = [
  // Always this order, whatever a song uses: hi-hat leftmost, then crash, then snare,
  // so the keys run A S D… The hi-hat pedal, rarely written, goes at the far right.
  { id: 'hihat', label: 'Hi-hat', short: 'HH', cymbal: true },
  { id: 'crash', label: 'Crash', short: 'Cr', cymbal: true },
  { id: 'snare', label: 'Snare', short: 'Sn', cymbal: false },
  { id: 'tom1', label: 'Tom 1', short: 'T1', cymbal: false },
  { id: 'tom2', label: 'Tom 2', short: 'T2', cymbal: false },
  { id: 'floor', label: 'Floor', short: 'Fl', cymbal: false },
  { id: 'ride', label: 'Ride', short: 'Rd', cymbal: true },
  { id: 'hhfoot', label: 'HH foot', short: 'Foot', cymbal: false },
];

const ALWAYS = new Set(['hihat', 'crash', 'snare']);

export const LANE_AHEAD = 2.2; // seconds visible above the hit line
export const LANE_PAST = 0.35;
const OFF_PART = 0.3; // how bright the notes of the part the app plays stay, in a hands- or feet-only round

export class LanesView {
  constructor(canvas, drumMap) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.drumMap = drumMap;
    this.model = null;
    this.flash = new Map();
    this.opts = { sticking: true, colored: false };
    this.readColors();
    matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', () => this.readColors());
  }

  readColors() {
    const cs = getComputedStyle(document.documentElement);
    const v = (n) => cs.getPropertyValue(n).trim();
    this.c = { ink: v('--ink'), muted: v('--muted'), dim: v('--dim'), line: v('--line'), gold: v('--gold'), bg: v('--bg'), surface: v('--surface'), surface2: v('--surface-2') };
    // Instrument colors for color-coded notes; the hi-hat foot shares the hi-hat's.
    this.inst = {};
    for (const id of ['hihat', 'crash', 'ride', 'snare', 'tom1', 'tom2', 'floor', 'kick']) this.inst[id] = v(`--c-${id}`);
    this.inst.hhfoot = this.inst.hihat;
    this.hhOpen = v('--c-hhopen') || this.inst.hihat;
  }

  /** The lane's own color. The lanes are always color-coded, like the kit's rims. */
  _colorOf(lane) { return this.inst[lane] || null; }

  setModel(model) {
    this.model = model;
    const used = new Set(model.events.map((e) => this.drumMap.instruments[e.code]?.lane));
    this.lanes = LANES.filter((l) => ALWAYS.has(l.id) || used.has(l.id)); // the first three never move
    this.hasKick = used.has('kick');
    this.notesById = new Map(model.notes.map((n) => [n.id, n]));
  }

  setOptions(o) { Object.assign(this.opts, o); }

  /** The computer keyboard's kit keys ({ KeyG: 'snare', … }), shown on the hit line; null hides them. */
  setKeys(keyLanes) {
    this.keys = null;
    if (!keyLanes) return;
    this.keys = {};
    for (const [code, lane] of Object.entries(keyLanes)) this.keys[lane] = code.replace(/^Key/, '');
  }

  resize() {
    const r = this.canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    const w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
    this.dpr = dpr; this.W = r.width; this.H = r.height;
  }

  draw(win) {
    if (!this.model) return;
    this.resize();
    const { ctx, W, H, c } = this;
    if (!W || !H) return;
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    const lanes = this.lanes;
    const pad = Math.min(16, W * 0.03);
    // On a wide screen the lanes grow, leaving room at the sides for the accuracy and streak.
    const n = Math.max(1, lanes.length);
    const side = W >= 900 ? Math.min(190, W * 0.16) : 0;
    const laneW = W >= 900 ? Math.max(Math.min(96, (W - pad * 2) / n), Math.min(170, (W - side * 2) / n)) : Math.min(96, (W - pad * 2) / n);
    const totalW = laneW * lanes.length;
    const x0 = (W - totalW) / 2;
    const labelH = this.keys ? 52 : 30; // keyboard as a kit: room for a keycap under each name
    const hitY = H - labelH - Math.max(22, Math.min(110, H * 0.12)); // raised a little off the bottom
    const pps = (hitY - 8) / LANE_AHEAD; // pixels per second
    const yOf = (dt) => hitY - dt * pps;
    const laneIdx = new Map(lanes.map((l, i) => [l.id, i]));

    // Each lane glows faintly in its drum's color toward the hit line. Cymbal lanes
    // carry faint downward chevrons, the hi-hat foot lane a pedal mark.
    lanes.forEach((l, i) => {
      const lc = this.inst[l.id];
      if (!lc) return;
      const lx = x0 + i * laneW;
      const gr = ctx.createLinearGradient(0, 0, 0, hitY);
      gr.addColorStop(0, rgba(lc, 0));
      gr.addColorStop(1, rgba(lc, 0.13));
      ctx.fillStyle = gr; ctx.fillRect(lx, 0, laneW, hitY + 14);
      ctx.strokeStyle = rgba(lc, 0.16); ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      const cx = lx + laneW / 2, cw = Math.min(10, laneW * 0.14);
      if (l.cymbal) {
        for (const k of [0.3, 0.52, 0.74]) {
          const y = hitY * k;
          ctx.beginPath(); ctx.moveTo(cx - cw, y - cw * 0.6); ctx.lineTo(cx, y + cw * 0.4); ctx.lineTo(cx + cw, y - cw * 0.6); ctx.stroke();
        }
      } else if (l.id === 'hhfoot') {
        for (const k of [0.35, 0.65]) footprint(ctx, cx, hitY * k, cw, rgba(lc, 0.16));
      }
      ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
    });

    // Lane separators
    ctx.lineWidth = 1;
    ctx.strokeStyle = c.line;
    for (let i = 0; i <= lanes.length; i++) {
      const x = Math.round(x0 + i * laneW) + 0.5;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, hitY + 14); ctx.stroke();
    }

    // Beat and bar lines
    ctx.font = '600 11px Inter, sans-serif';
    ctx.textBaseline = 'middle';
    for (const { dt, b } of win?.beats || []) {
      const y = yOf(dt);
      if (y < -10 || y > hitY + 10) continue;
      ctx.strokeStyle = b.downbeat ? c.dim : c.line;
      ctx.lineWidth = b.downbeat ? 1.5 : 1;
      ctx.beginPath(); ctx.moveTo(x0, Math.round(y) + 0.5); ctx.lineTo(x0 + totalW, Math.round(y) + 0.5); ctx.stroke();
      if (b.downbeat) {
        ctx.fillStyle = c.dim;
        if (x0 > 18) { ctx.textAlign = 'right'; ctx.fillText(String(b.measure + 1), x0 - 6, y); }
        else { ctx.textAlign = 'left'; ctx.fillText(String(b.measure + 1), x0 + 3, y - 8); }
      }
    }

    // Notes: kick bars first, then gems. With a kit, a note the player hit has burst
    // (it isn't drawn), and one they missed is greyed out.
    const now = performance.now();
    const judgedAs = this._judged(win?.kitHits);
    const gemH = Math.max(12, Math.min(18, laneW * 0.22));
    const playing = win?.playing;
    // The coach's hands- or feet-only rounds: the part the app plays fades back.
    const off = (inst) => !!win?.part && !win.part.has(inst.lane);
    for (const { dt, e } of win?.events || []) {
      const inst = this.drumMap.instruments[e.code];
      if (!inst) continue;
      const y = yOf(dt);
      if (y < -gemH || y > H) continue;
      const past = dt < 0;
      const alpha = past ? Math.max(0, 1 + dt / LANE_PAST) : 1;
      const hitting = playing && dt <= 0.02 && dt > -0.12;
      const accent = e.velocity >= 0.9;
      const ghost = e.velocity <= 0.25;
      if (inst.lane === 'kick') {
        const jg = judgedAs(e, dt);
        if (jg && jg !== 'miss') continue;
        if (jg === 'miss') {
          ctx.globalAlpha = alpha * 0.5; ctx.fillStyle = c.dim;
          roundRect(ctx, x0 + 2, y - 3, totalW - 4, 6, 3); ctx.fill();
          ctx.globalAlpha = 1;
          continue;
        }
        ctx.globalAlpha = alpha * (ghost ? 0.4 : 1) * (off(inst) ? OFF_PART : 1);
        // The kick's own color, glowing, brighter in the middle; an outline for accents.
        const kc = this._colorOf('kick');
        const kh = ghost ? 5 : 8;
        ctx.shadowColor = kc; ctx.shadowBlur = hitting ? 18 : 8;
        const kg = ctx.createLinearGradient(x0, 0, x0 + totalW, 0);
        kg.addColorStop(0, kc); kg.addColorStop(0.5, brighten(kc, hitting ? 0.6 : 0.3)); kg.addColorStop(1, kc);
        ctx.fillStyle = kg;
        roundRect(ctx, x0 + 2, y - kh / 2, totalW - 4, kh, kh / 2); ctx.fill();
        ctx.shadowBlur = 0;
        if (accent) { ctx.lineWidth = 1.5; ctx.strokeStyle = c.ink; roundRect(ctx, x0, y - kh / 2 - 2, totalW, kh + 4, kh / 2 + 2); ctx.stroke(); }
        ctx.globalAlpha = 1;
        if (hitting) this.flash.set('kick', now);
      }
    }
    for (const { dt, e } of win?.events || []) {
      const inst = this.drumMap.instruments[e.code];
      const li = laneIdx.get(inst?.lane);
      if (li == null) continue;
      const lane = lanes[li];
      const y = yOf(dt);
      if (y < -gemH || y > H) continue;
      const past = dt < 0;
      const alpha = past ? Math.max(0, 1 + dt / LANE_PAST) : 1;
      if (alpha <= 0) continue;
      const jg = judgedAs(e, dt);
      if (jg && jg !== 'miss') continue; // hit: it burst at the hit line
      const missed = jg === 'miss';
      const hitting = playing && !missed && dt <= 0.02 && dt > -0.12;
      if (hitting) this.flash.set(lane.id, now);
      const ghost = e.velocity <= 0.25;
      const accent = e.velocity >= 0.9;
      const gw = laneW * (ghost ? 0.5 : 0.74);
      const gh = ghost ? gemH * 0.7 : gemH;
      const gx = x0 + li * laneW + (laneW - gw) / 2;
      const gy = y - gh / 2;
      ctx.globalAlpha = alpha * (ghost ? 0.55 : 1) * (missed ? 0.6 : 1) * (off(inst) ? OFF_PART : 1);
      // Drums are bars, cymbals glowing orbs, the hi-hat foot an outlined bar. A missed
      // note goes flat and grey.
      const lc = missed ? null : this._colorOf(lane.id);
      const openHH = lane.id === 'hihat' && (inst.zone === 'open' || inst.zone === 'half');
      const base = openHH ? this.hhOpen : lc;
      const color = missed ? c.dim : hitting ? brighten(base) : base;
      const orb = lane.cymbal && inst.zone !== 'pedal';
      const r = orb ? Math.min(gh * (ghost ? 0.55 : 0.78), laneW * 0.3) : 0;
      if (accent) {
        // Accent: a distinct outline just outside the note (shape unchanged).
        ctx.lineWidth = 1.5; ctx.strokeStyle = c.ink;
        if (orb) { ctx.beginPath(); ctx.arc(gx + gw / 2, y, r + 3.5, 0, Math.PI * 2); ctx.stroke(); }
        else { roundRect(ctx, gx - 3, gy - 3, gw + 6, gh + 6, Math.min(8, gh / 2 + 3)); ctx.stroke(); }
      }
      if (lc) { ctx.shadowColor = lc; ctx.shadowBlur = hitting ? 18 : 7; }
      if (orb) {
        // Closed: a solid orb. Open hi-hat: a hollow ring (the cymbals apart).
        // Half-open: the lower half filled.
        const ox = gx + gw / 2;
        const og = ctx.createRadialGradient(ox - r * 0.3, y - r * 0.35, r * 0.1, ox, y, r);
        og.addColorStop(0, missed ? color : brighten(color, 0.65)); og.addColorStop(1, color);
        if (inst.zone === 'open' || inst.zone === 'half') {
          // Hollow centre: the lane's chevrons don't show through.
          ctx.fillStyle = c.bg; ctx.beginPath(); ctx.arc(ox, y, r, 0, Math.PI * 2); ctx.fill();
        }
        if (inst.zone === 'open') {
          ctx.lineWidth = Math.max(2.5, r * 0.32); ctx.strokeStyle = color;
          ctx.beginPath(); ctx.arc(ox, y, r - ctx.lineWidth / 2, 0, Math.PI * 2); ctx.stroke();
        } else if (inst.zone === 'half') {
          ctx.lineWidth = Math.max(2, r * 0.22); ctx.strokeStyle = color;
          ctx.beginPath(); ctx.arc(ox, y, r - ctx.lineWidth / 2, 0, Math.PI * 2); ctx.stroke();
          ctx.shadowBlur = 0; ctx.fillStyle = og;
          ctx.beginPath(); ctx.arc(ox, y, r, 0, Math.PI); ctx.closePath(); ctx.fill();
        } else {
          ctx.fillStyle = og;
          ctx.beginPath(); ctx.arc(ox, y, r, 0, Math.PI * 2); ctx.fill();
        }
      } else if (inst.zone === 'pedal') {
        roundRect(ctx, gx, gy, gw, gh, Math.min(6, gh / 2));
        ctx.fillStyle = c.bg; ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = color; ctx.stroke();
      } else {
        roundRect(ctx, gx, gy, gw, gh, Math.min(6, gh / 2));
        ctx.fillStyle = color; ctx.fill();
        ctx.shadowBlur = 0;
        if (!missed) {
          // A lighter strip along the top, so the bar reads as a lit pad.
          ctx.fillStyle = 'rgba(255,255,255,0.28)';
          roundRect(ctx, gx + 3, gy + 2, gw - 6, Math.max(2, gh * 0.22), 2); ctx.fill();
        }
        if (inst.zone === 'rimshot' || inst.zone === 'rim') {
          ctx.lineWidth = 2; ctx.strokeStyle = c.bg;
          roundRect(ctx, gx + 3, gy + 3, gw - 6, gh - 6, 3); ctx.stroke();
        }
      }
      ctx.shadowBlur = 0;
      // Inner mark: articulation or sticking
      const note = this.notesById.get(e.noteId);
      // Open and half-open hi-hat show by their shape (ring, half orb), not a letter.
      let mark = orb && (inst.zone === 'open' || inst.zone === 'half') ? '' : inst.gem === 'o' ? 'o' : inst.gem === 'ø' ? 'ø' : inst.gem === 'x' ? '×' : inst.gem === 'bell' ? '◆' : '';
      if (!mark && e.buzz) mark = 'z';
      if (!mark && this.opts.sticking && note?.sticking && !ghost) mark = note.sticking === 'B' ? '' : note.sticking;
      if (mark && gh >= 12) {
        ctx.font = `700 ${Math.round(gh * 0.7)}px Inter, sans-serif`;
        ctx.textAlign = 'center';
        ctx.fillStyle = inst.zone === 'pedal' ? color : c.bg;
        ctx.fillText(mark, gx + gw / 2, y + 0.5);
      }
      ctx.globalAlpha = 1;
    }

    // Hit line + lane targets
    ctx.strokeStyle = c.gold; ctx.lineWidth = 3; ctx.shadowColor = c.gold; ctx.shadowBlur = 10;
    ctx.beginPath(); ctx.moveTo(x0, hitY); ctx.lineTo(x0 + totalW, hitY); ctx.stroke();
    ctx.shadowBlur = 0;
    const kickFlash = this._flash('kick', now);
    if (kickFlash > 0) {
      ctx.globalAlpha = kickFlash * 0.35; ctx.fillStyle = this._colorOf('kick') || c.gold;
      ctx.fillRect(x0, hitY - 2, totalW, 6); ctx.globalAlpha = 1;
    }
    ctx.textBaseline = 'middle';
    lanes.forEach((l, i) => {
      const cx = x0 + i * laneW + laneW / 2;
      const f = this._flash(l.id, now);
      const lc = this._colorOf(l.id);
      if (lc) {
        // Lane indicator: a faint target in the lane's color on the hit line.
        ctx.globalAlpha = 0.45; ctx.lineWidth = 1.5; ctx.strokeStyle = lc;
        roundRect(ctx, x0 + i * laneW + 4, hitY - gemH / 2 - 3, laneW - 8, gemH + 6, 7); ctx.stroke();
        ctx.globalAlpha = 1;
      }
      if (f > 0) {
        ctx.globalAlpha = f * 0.9; ctx.fillStyle = lc || c.gold;
        if (lc) { ctx.shadowColor = lc; ctx.shadowBlur = 18 * f; }
        roundRect(ctx, x0 + i * laneW + 4, hitY - gemH / 2 - 3, laneW - 8, gemH + 6, 7); ctx.fill();
        ctx.globalAlpha = 1; ctx.shadowBlur = 0;
      }
      ctx.fillStyle = lc || c.muted; ctx.textAlign = 'center';
      ctx.font = `600 ${laneW < 56 ? 10 : 11}px Inter, sans-serif`;
      ctx.fillText(laneW < 56 ? l.short : l.label, cx, hitY + 33); // just under the hit line
      // Keyboard as a kit: the lane's key in a keycap under its name.
      const key = this.keys?.[l.id];
      if (key) this._keycap(key, cx, hitY + 55, lc, 20);
    });
    this._drawKitHits(win.kitHits, { x0, laneW, totalW, hitY, yOf, gemH, laneIdx, H });
    if (this.hasKick && !(this.kickWordUntil > performance.now())) {
      const kc = this._colorOf('kick');
      ctx.fillStyle = kc || (kickFlash > 0 ? c.gold : c.dim); ctx.textAlign = 'center';
      ctx.font = '600 10px Inter, sans-serif';
      if (this.keys?.kick) {
        const tw = ctx.measureText('KICK').width, left = x0 + totalW / 2 - (tw + 22) / 2;
        ctx.textAlign = 'left'; ctx.fillText('KICK', left, hitY + 14);
        this._keycap(this.keys.kick, left + tw + 14, hitY + 14, kc);
      } else ctx.fillText('KICK', x0 + totalW / 2, hitY + 14);
    }
    // The coach's call (onboarding's Try it): the drum to hit glows and pulses at the line,
    // its key above it (bigger after a while with no hit). The kick spans every lane.
    const g = this.guide;
    if (g) {
      const pulse = 0.5 + 0.5 * Math.sin(performance.now() / 170);
      const gc = this._colorOf(g.lane) || c.gold;
      const i = laneIdx.get(g.lane);
      const gx = i == null ? x0 : x0 + i * laneW, gw = i == null ? totalW : laneW;
      ctx.save();
      ctx.globalAlpha = 0.12 + 0.12 * pulse; ctx.fillStyle = gc; ctx.fillRect(gx, 0, gw, hitY + 14);
      ctx.globalAlpha = 1; ctx.strokeStyle = gc; ctx.lineWidth = 3; ctx.shadowColor = gc; ctx.shadowBlur = 12 + 12 * pulse;
      roundRect(ctx, gx + 2, hitY - gemH / 2 - 7, gw - 4, gemH + 14, 9); ctx.stroke();
      ctx.restore();
      if (g.key) this._keycap(g.key, gx + gw / 2, hitY - gemH - (g.big ? 48 : 30), gc, g.big ? 48 : 30);
    }
  }

  /** A keyboard key as a small keycap centered on (x, y), outlined in the lane's color. */
  _keycap(key, x, y, color, size = 16) {
    const { ctx, c } = this, w = size, h = size;
    ctx.save();
    ctx.fillStyle = c.surface2 || c.surface; ctx.strokeStyle = color || c.muted; ctx.lineWidth = 1;
    roundRect(ctx, x - w / 2, y - h / 2, w, h, 4); ctx.fill(); ctx.stroke();
    ctx.fillStyle = c.ink; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = `700 ${size > 24 ? Math.round(size * 0.5) : size > 16 ? 12 : 10}px Inter, sans-serif`;
    ctx.fillText(key, x, y + 0.5);
    ctx.restore();
  }

  /** (event, dt) -> the grade the player earned on that note, or undefined if not judged yet. */
  _judged(hits) {
    const by = new Map();
    for (const h of hits || []) {
      if (h.noteId == null || h.kind === 'extra') continue;
      (by.get(h.noteId) || by.set(h.noteId, []).get(h.noteId)).push(h);
    }
    return (e, dt) => by.get(e.noteId)?.find((h) => Math.abs(h.at - dt) < 0.04)?.grade;
  }

  /**
   * The player's own strokes from an electronic kit. Each hit bursts at the hit line in
   * its grade's colour and a word rises from it (Perfect, Good, Early, Late, Miss); a ring
   * rides down with the notes where it landed. A hit where no note was asked for flashes
   * the lane red. Above the lanes: accuracy, the combo, and a timing meter.
   */
  _drawKitHits(hits, g) {
    if (!hits) return;
    const { ctx, c } = this;
    // Perfect gold, Good green, Early red, Late blue; a wrong drum red.
    const col = { perfect: c.gold, good: '#3fb950', early: '#ff5c5c', late: '#4c9dff', miss: '#f0883e', extra: '#f85149' };
    const word = { perfect: 'Perfect', good: 'Good', early: 'Early', late: 'Late', miss: 'Miss' };
    const laneX = (lane) => (g.laneIdx.has(lane) ? g.x0 + g.laneIdx.get(lane) * g.laneW : null);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    // Only the newest word per lane shows, so fast hi-hats don't pile words up.
    const newest = new Map();
    for (const h of hits) {
      if (!word[h.grade]) continue;
      const wAge = h.kind === 'miss' ? -h.dt - LATE_WINDOW : -h.dt;
      if (wAge < 0) continue;
      const cur = newest.get(h.lane);
      if (!cur || wAge < cur.wAge) newest.set(h.lane, { h, wAge });
    }
    for (const h of hits) {
      const age = -h.dt;
      // A hit nothing grades (the song's intro, the count-in) lights up in the drum's own color.
      const color = h.kind === 'tap' ? this.inst[h.lane] || c.gold : col[h.grade] || col.extra;
      const lx = laneX(h.lane);
      const kick = h.lane === 'kick';
      // Wrong drum: the lane (or the kick bar) flashes red.
      if (h.kind === 'extra') {
        const a = Math.max(0, 1 - age / 0.3);
        if (a > 0) {
          ctx.globalAlpha = a * 0.28; ctx.fillStyle = color;
          if (lx != null) ctx.fillRect(lx + 1, 0, g.laneW - 2, g.hitY + 14);
          else if (kick) ctx.fillRect(g.x0, g.hitY - 10, g.totalW, 20);
        }
      }
      // A missed note: its target flashes orange once the note has gone by.
      if (h.kind === 'miss') {
        const k = (age - LATE_WINDOW) / 0.4;
        if (k >= 0 && k < 1) {
          ctx.globalAlpha = (1 - k) * 0.8; ctx.strokeStyle = color; ctx.lineWidth = 2.5;
          if (kick) { roundRect(ctx, g.x0, g.hitY - 6, g.totalW, 12, 6); ctx.stroke(); }
          else if (lx != null) { roundRect(ctx, lx + 4, g.hitY - g.gemH / 2 - 3, g.laneW - 8, g.gemH + 6, 7); ctx.stroke(); }
        }
      }
      // Every hit lights its lane up from the hit line in its grade's color.
      if (h.kind !== 'miss' && h.kind !== 'extra') {
        const a = Math.max(0, 1 - age / 0.35);
        if (a > 0) {
          const top = g.hitY * 0.55;
          if (kick) {
            ctx.globalAlpha = a * 0.5; ctx.fillStyle = color;
            roundRect(ctx, g.x0, g.hitY - 9, g.totalW, 18, 9); ctx.fill();
          } else if (lx != null) {
            const lg = ctx.createLinearGradient(0, top, 0, g.hitY + 14);
            lg.addColorStop(0, rgba(color, 0)); lg.addColorStop(1, rgba(color, 0.5));
            ctx.globalAlpha = a; ctx.fillStyle = lg; ctx.fillRect(lx + 1, top, g.laneW - 2, g.hitY + 14 - top);
          }
        }
      }
      // The ring where the stroke landed, riding down with the notes.
      if (h.kind !== 'miss' && h.kind !== 'tap') {
        const a = Math.max(0, 1 - age / 0.8);
        if (a > 0) {
          const y = g.yOf(h.dt);
          ctx.globalAlpha = a; ctx.strokeStyle = color; ctx.lineWidth = 4;
          if (kick) { roundRect(ctx, g.x0 + 1, y - 4, g.totalW - 2, 8, 4); ctx.stroke(); }
          else if (lx != null) { roundRect(ctx, lx + 6, y - g.gemH / 2 - 1, g.laneW - 12, g.gemH + 2, 6); ctx.stroke(); }
          else { ctx.fillStyle = color; ctx.font = '700 13px Inter, sans-serif'; ctx.fillText('×', g.x0 + g.totalW + 10, y); }
        }
      }
      // Burst at the hit line, in the drum's own color: a radial flare and a growing ring.
      if (h.kind !== 'miss' && h.kind !== 'extra') {
        const k = age / 0.28;
        if (k >= 0 && k < 1) {
          const lc = this.inst[h.lane] || color;
          const fx = kick ? g.x0 + g.totalW / 2 : lx != null ? lx + g.laneW / 2 : null;
          if (fx != null) {
            const fr = (kick ? g.totalW * 0.5 : g.laneW * 0.9) * (0.5 + k * 0.7);
            const rg = ctx.createRadialGradient(fx, g.hitY, 0, fx, g.hitY, fr);
            rg.addColorStop(0, rgba(brighten(lc, 0.5), 0.85 * (1 - k)));
            rg.addColorStop(0.4, rgba(lc, 0.45 * (1 - k)));
            rg.addColorStop(1, rgba(lc, 0));
            ctx.globalAlpha = 1; ctx.fillStyle = rg;
            if (kick) { ctx.save(); ctx.translate(fx, g.hitY); ctx.scale(1, 0.25); ctx.translate(-fx, -g.hitY); }
            ctx.beginPath(); ctx.arc(fx, g.hitY, fr, 0, Math.PI * 2); ctx.fill();
            if (kick) ctx.restore();
          }
          if (h.grade === 'perfect' && fx != null && !kick) {
            // A gold slash across the target.
            ctx.globalAlpha = (1 - k) * 0.9; ctx.strokeStyle = c.gold; ctx.lineWidth = 2.5; ctx.lineCap = 'round';
            const sw = g.laneW * (0.3 + k * 0.25);
            ctx.beginPath(); ctx.moveTo(fx - sw, g.hitY + sw * 0.35); ctx.lineTo(fx + sw, g.hitY - sw * 0.35); ctx.stroke();
            ctx.lineCap = 'butt';
          }
          const grow = 4 + k * 10;
          ctx.globalAlpha = (1 - k) * 0.9; ctx.strokeStyle = lc; ctx.lineWidth = 2.5 * (1 - k) + 1;
          if (kick) { roundRect(ctx, g.x0 - grow, g.hitY - 3 - grow / 2, g.totalW + grow * 2, 6 + grow, 6); ctx.stroke(); }
          else if (lx != null) {
            roundRect(ctx, lx + 4 - grow, g.hitY - g.gemH / 2 - 3 - grow, g.laneW - 8 + grow * 2, g.gemH + 6 + grow * 2, 8); ctx.stroke();
            ctx.globalAlpha = (1 - k) * 0.65; ctx.fillStyle = color; // the target fills in the grade's color
            roundRect(ctx, lx + 4, g.hitY - g.gemH / 2 - 3, g.laneW - 8, g.gemH + 6, 7); ctx.fill();
          }
        }
      }
      // The word, rising and fading.
      const w = word[h.grade];
      const wAge = h.kind === 'miss' ? age - LATE_WINDOW : age; // a miss is known once its window closes
      if (w && wAge >= 0 && wAge < 0.75 && newest.get(h.lane)?.h === h && (lx != null || kick)) {
        const cx = kick ? g.x0 + g.totalW / 2 : lx + g.laneW / 2;
        // The kick's word sits in place of its label under the hit line; the others rise.
        const y = kick ? g.hitY + 14 : g.hitY - g.gemH - 10 - wAge * 46;
        if (kick) this.kickWordUntil = performance.now() + (0.75 - wAge) * 1000;
        const size = g.laneW < 56 ? 12 : 17;
        ctx.globalAlpha = Math.min(1, (0.75 - wAge) / 0.3);
        ctx.font = `800 ${wAge < 0.08 ? size + 3 : size}px Inter, sans-serif`;
        ctx.lineWidth = 3; ctx.strokeStyle = c.bg; ctx.strokeText(w, cx, y);
        ctx.fillStyle = color; ctx.fillText(w, cx, y);
        if (!kick && (h.grade === 'early' || h.grade === 'late' || h.grade === 'good') && h.err != null) {
          // How far off, in ms: red early, blue late.
          const ms = Math.round(h.err * 1000);
          const t = `${ms > 0 ? '+' : '−'}${Math.abs(ms)} ms`;
          ctx.font = `700 ${size - 2}px Inter, sans-serif`;
          ctx.strokeText(t, cx, y + size + 2);
          ctx.fillStyle = ms < 0 ? col.early : col.late; ctx.fillText(t, cx, y + size + 2);
        }
      }
    }
    ctx.globalAlpha = 1;
    this._drawHud(hits, g, col);
  }

  /**
   * The scoreboard. Left: the score (counting up), the multiplier with its progress pips,
   * and the streak, big. Right: accuracy. In the middle: a banner at streak milestones
   * and multiplier steps, "Streak lost" when a long one breaks, and at ×4 the lanes'
   * edges burn gold. The timing meter sits at the top centre.
   */
  _drawHud(hits, g, col) {
    const s = hits.stats;
    if (!s || !s.notes) { this.hud = null; return; }
    const { ctx, c, W } = this;
    const now = performance.now();
    const h = this.hud || (this.hud = { score: 0, combo: 0, comboAt: 0, at: now, banner: null, lost: null });
    // Count the score up toward the real one; snap down after a restart or a jump back.
    const dt = Math.min(0.1, (now - h.at) / 1000); h.at = now;
    if ((s.score || 0) < h.score) h.score = s.score || 0;
    else h.score += ((s.score || 0) - h.score) * Math.min(1, dt * 9);
    if (s.score - h.score < 1) h.score = s.score || 0;
    // Streak changes: a pulse on each hit, banners at milestones, a flash when one breaks.
    if (s.combo !== h.combo) {
      const last = h.combo;
      if (s.combo > last) {
        h.comboAt = now;
        if (s.combo - last <= 3) { // a real hit, not a recount after a jump
          const mile = [25, 50, 100, 150, 200, 300, 400, 500].find((m) => last < m && s.combo >= m)
            || (s.combo >= 600 && Math.floor(last / 100) < Math.floor(s.combo / 100) ? Math.floor(s.combo / 100) * 100 : 0);
          const mUp = multFor(s.combo) > multFor(last);
          if (mile) h.banner = { text: `${mile} NOTE STREAK!`, color: c.gold, at: now };
          else if (mUp) h.banner = { text: `×${multFor(s.combo)} MULTIPLIER`, color: MULT_COL[multFor(s.combo)], at: now };
        }
      } else if (s.combo === 0 && last >= 10) h.lost = { n: last, at: now };
      h.combo = s.combo;
    }

    const wide = W >= 900;
    // Sized to the room beside the lanes; smaller, over the lanes, when they fill the width.
    const k = wide ? Math.max(0.6, Math.min(1, (g.x0 - 8) / 200)) : 0.6;
    const px = (n) => Math.round(n * k);
    const lx = 14;
    const mult = s.mult || 1;
    const mc = MULT_COL[mult];
    const font = (w, size) => `${w} ${px(size)}px Inter, sans-serif`;
    ctx.textBaseline = 'alphabetic';

    // At ×4 the edges of the lanes burn gold.
    if (mult >= MULT_MAX) {
      const a = 0.45 + 0.25 * Math.sin(now / 160);
      for (const [x, dir] of [[g.x0, 1], [g.x0 + g.totalW, -1]]) {
        const gr = ctx.createLinearGradient(x, 0, x + dir * 26, 0);
        gr.addColorStop(0, rgba(c.gold, a)); gr.addColorStop(1, rgba(c.gold, 0));
        ctx.fillStyle = gr; ctx.fillRect(dir > 0 ? x : x - 26, 0, 26, g.hitY + 20);
      }
    }

    // Score.
    ctx.textAlign = 'left';
    ctx.fillStyle = c.muted; ctx.font = font(700, 12);
    ctx.fillText('SCORE', lx, px(22));
    ctx.fillStyle = c.ink; ctx.font = font(800, 40);
    ctx.fillText(Math.round(h.score).toLocaleString('en-US'), lx, px(60));

    // Multiplier: a badge with ten pips toward the next step.
    const by = px(100), br = px(24);
    const bx = lx + br;
    ctx.globalAlpha = 1;
    ctx.fillStyle = rgba(mc, mult > 1 ? 0.18 : 0.08);
    ctx.beginPath(); ctx.arc(bx, by, br, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = mc; ctx.lineWidth = px(3);
    ctx.beginPath(); ctx.arc(bx, by, br, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = mult > 1 ? mc : c.muted; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = font(800, 22); ctx.fillText(`×${mult}`, bx, by + 1);
    const into = mult >= MULT_MAX ? MULT_EVERY : s.combo % MULT_EVERY;
    const pw = px(9), pg = px(3), pxs = bx + br + px(12);
    for (let i = 0; i < MULT_EVERY; i++) {
      ctx.fillStyle = i < into ? (mult >= MULT_MAX ? c.gold : MULT_COL[Math.min(MULT_MAX, mult + 1)]) : (c.surface2 || c.line);
      roundRect(ctx, pxs + i * (pw + pg), by - px(5), pw, px(10), px(3)); ctx.fill();
    }
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.fillStyle = c.muted; ctx.font = font(700, 11);
    ctx.fillText(mult >= MULT_MAX ? 'MAX MULTIPLIER' : 'MULTIPLIER', pxs, by - px(12));

    // The streak, big, pulsing on each hit; it shakes and says so when a long one breaks.
    const lost = h.lost && now - h.lost.at < 1400 ? (now - h.lost.at) / 1400 : null;
    if (s.combo >= 2) {
      const pulse = h.comboAt ? Math.max(0, 1 - (now - h.comboAt) / 200) : 0;
      ctx.fillStyle = s.combo >= 50 ? c.gold : s.combo >= 25 ? brighten(c.gold, 0.4) : c.ink;
      ctx.font = font(900, 76 + pulse * 16);
      if (pulse > 0.6 && s.combo >= 25) { ctx.shadowColor = c.gold; ctx.shadowBlur = 18 * pulse; }
      ctx.fillText(`${s.combo}`, lx, px(196));
      ctx.shadowBlur = 0;
      ctx.fillStyle = c.muted; ctx.font = font(800, 13);
      ctx.fillText('NOTE STREAK', lx, px(218));
    } else if (lost != null) {
      const shake = (1 - lost) * px(8) * Math.sin(now / 22);
      ctx.globalAlpha = 1 - lost;
      ctx.fillStyle = col.extra; ctx.font = font(900, 76);
      ctx.fillText(`${h.lost.n}`, lx + shake, px(196));
      ctx.font = font(800, 13); ctx.fillText('STREAK LOST', lx, px(218));
      ctx.globalAlpha = 1;
    }
    if (s.bestCombo >= 10 && wide) {
      ctx.fillStyle = c.dim; ctx.font = font(700, 12);
      ctx.fillText(`Best ${s.bestCombo}`, lx, px(240));
    }

    // Accuracy on the right.
    ctx.textAlign = 'right';
    const rx = W - 14;
    ctx.fillStyle = c.ink; ctx.font = font(800, 40);
    ctx.fillText(`${hits.accuracy}%`, rx, px(60));
    ctx.fillStyle = c.muted; ctx.font = font(700, 12);
    ctx.fillText('ACCURACY', rx, px(22));

    // The banner over the lanes.
    if (h.banner) {
      const t = (now - h.banner.at) / 1300;
      if (t >= 1) h.banner = null;
      else {
        const cx = g.x0 + g.totalW / 2, cy = g.hitY * 0.34;
        const pop = t < 0.12 ? 0.6 + (t / 0.12) * 0.55 : t < 0.2 ? 1.15 - ((t - 0.12) / 0.08) * 0.15 : 1;
        ctx.save();
        ctx.globalAlpha = t > 0.7 ? (1 - t) / 0.3 : 1;
        ctx.translate(cx, cy - t * 18); ctx.scale(pop, pop);
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = `900 ${Math.round(Math.min(46, g.totalW / 11))}px Inter, sans-serif`;
        ctx.lineWidth = 6; ctx.strokeStyle = c.bg; ctx.strokeText(h.banner.text, 0, 0);
        ctx.shadowColor = h.banner.color; ctx.shadowBlur = 20;
        ctx.fillStyle = h.banner.color; ctx.fillText(h.banner.text, 0, 0);
        ctx.restore();
      }
    }
    ctx.textAlign = 'left';

    // Timing meter: early to the left, late to the right, ±150 ms full scale.
    if (!s.errs.length) return;
    const mw = Math.min(220, W * 0.42), mx = (W - mw) / 2, my = 18;
    const xOf = (err) => mx + mw / 2 + Math.max(-1, Math.min(1, err / 0.15)) * (mw / 2);
    ctx.globalAlpha = 0.9;
    ctx.fillStyle = c.surface2 || c.line; roundRect(ctx, mx, my - 5, mw, 10, 5); ctx.fill();
    ctx.fillStyle = col.good; ctx.globalAlpha = 0.25; ctx.fillRect(xOf(-GOOD), my - 5, xOf(GOOD) - xOf(-GOOD), 10);
    ctx.fillStyle = col.perfect; ctx.globalAlpha = 0.45; ctx.fillRect(xOf(-ON_TIME), my - 5, xOf(ON_TIME) - xOf(-ON_TIME), 10);
    ctx.globalAlpha = 1; ctx.fillStyle = c.ink; ctx.fillRect(mx + mw / 2 - 0.5, my - 7, 1, 14);
    s.errs.forEach((e, i) => {
      const a = (i + 1) / s.errs.length;
      ctx.globalAlpha = 0.25 + 0.75 * a;
      ctx.fillStyle = Math.abs(e) <= ON_TIME ? col.perfect : Math.abs(e) <= GOOD ? col.good : e < 0 ? col.early : col.late;
      ctx.fillRect(xOf(e) - 1.5, my - (i === s.errs.length - 1 ? 9 : 6), 3, i === s.errs.length - 1 ? 18 : 12);
    });
    ctx.globalAlpha = 1;
    const last = s.errs.slice(-8);
    const mean = last.reduce((a, b) => a + b, 0) / last.length;
    ctx.fillStyle = c.muted; ctx.font = '600 10px Inter, sans-serif';
    ctx.fillStyle = col.early; ctx.textAlign = 'left'; ctx.fillText('EARLY', mx, my + 20);
    ctx.fillStyle = col.late; ctx.textAlign = 'right'; ctx.fillText('LATE', mx + mw, my + 20);
    ctx.textAlign = 'center';
    const ms = Math.round(mean * 1000);
    ctx.fillStyle = c.muted;
    ctx.fillStyle = Math.abs(ms) <= 12 ? col.perfect : ms < 0 ? col.early : col.late;
    ctx.fillText(Math.abs(ms) <= 5 ? 'on the beat' : `${Math.abs(ms)} ms ${ms < 0 ? 'early' : 'late'}`, mx + mw / 2, my + 20);
    ctx.textBaseline = 'middle';
  }

  _flash(id, now) {
    const t = this.flash.get(id);
    if (t == null) return 0;
    const k = 1 - (now - t) / 160;
    return k > 0 ? k : 0;
  }
}

/** A lighter tint of a #rrggbb color, for notes that are sounding now. */
function brighten(hex, k = 0.35) {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex || '');
  if (!m) return hex;
  const n = parseInt(m[1], 16);
  const ch = (sh) => Math.round(((n >> sh) & 255) + (255 - ((n >> sh) & 255)) * k);
  return `rgb(${ch(16)}, ${ch(8)}, ${ch(0)})`;
}

/** A color (#rrggbb or rgb()) with an alpha. */
function rgba(color, a) {
  let r, g, b;
  const m = /^#?([0-9a-f]{6})$/i.exec(color || '');
  if (m) { const n = parseInt(m[1], 16); r = n >> 16; g = (n >> 8) & 255; b = n & 255; }
  else { const p = /(\d+)\D+(\d+)\D+(\d+)/.exec(color || ''); if (!p) return color; [r, g, b] = [+p[1], +p[2], +p[3]]; }
  return `rgba(${r}, ${g}, ${b}, ${a})`;
}

/** A small footprint (sole and heel), for the pedal lane. */
function footprint(ctx, cx, cy, s, color) {
  ctx.fillStyle = color;
  ctx.beginPath(); ctx.ellipse(cx, cy - s * 0.4, s * 0.55, s * 0.85, 0, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(cx, cy + s * 0.95, s * 0.42, s * 0.45, 0, 0, Math.PI * 2); ctx.fill();
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
