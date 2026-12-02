// Falling-note lanes (rhythm-game style). Notes fall toward a hit line in
// real time; the kick is a full-width bar. Lanes come from "lane" in
// data/drum-map.json, and only lanes used by the current pattern are shown.

const LANES = [
  { id: 'hhfoot', label: 'HH foot', short: 'Foot', cymbal: false },
  { id: 'hihat', label: 'Hi-hat', short: 'HH', cymbal: true },
  { id: 'crash', label: 'Crash', short: 'Cr', cymbal: true },
  { id: 'snare', label: 'Snare', short: 'Sn', cymbal: false },
  { id: 'tom1', label: 'Tom 1', short: 'T1', cymbal: false },
  { id: 'tom2', label: 'Tom 2', short: 'T2', cymbal: false },
  { id: 'floor', label: 'Floor', short: 'Fl', cymbal: false },
  { id: 'ride', label: 'Ride', short: 'Rd', cymbal: true },
];

export const LANE_AHEAD = 2.2; // seconds visible above the hit line
export const LANE_PAST = 0.35;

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
  }

  /** The lane's own color when color-coding is on, else null. */
  _colorOf(lane) { return this.opts.colored ? this.inst[lane] || null : null; }

  setModel(model) {
    this.model = model;
    const used = new Set(model.events.map((e) => this.drumMap.instruments[e.code]?.lane));
    this.lanes = LANES.filter((l) => used.has(l.id));
    this.hasKick = used.has('kick');
    this.notesById = new Map(model.notes.map((n) => [n.id, n]));
  }

  setOptions(o) { Object.assign(this.opts, o); }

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
    const laneW = Math.min(96, (W - pad * 2) / Math.max(1, lanes.length));
    const totalW = laneW * lanes.length;
    const x0 = (W - totalW) / 2;
    const labelH = 30;
    const hitY = H - labelH - 22;
    const pps = (hitY - 8) / LANE_AHEAD; // pixels per second
    const yOf = (dt) => hitY - dt * pps;
    const laneIdx = new Map(lanes.map((l, i) => [l.id, i]));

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

    // Notes: kick bars first, then gems
    const now = performance.now();
    const gemH = Math.max(12, Math.min(18, laneW * 0.22));
    const playing = win?.playing;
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
        ctx.globalAlpha = alpha * (ghost ? 0.4 : 1);
        const kc = this._colorOf('kick');
        if (kc) {
          // Color mode: the kick's own color, a brighter glow while it sounds, an outline for accents.
          if (hitting) { ctx.shadowColor = kc; ctx.shadowBlur = 14; }
          ctx.fillStyle = hitting ? brighten(kc) : kc;
          roundRect(ctx, x0 + 2, y - 3, totalW - 4, 6, 3); ctx.fill();
          ctx.shadowBlur = 0;
          if (accent) { ctx.lineWidth = 1.5; ctx.strokeStyle = c.ink; roundRect(ctx, x0, y - 5, totalW, 10, 5); ctx.stroke(); }
        } else {
          ctx.fillStyle = hitting || accent ? c.gold : c.muted;
          roundRect(ctx, x0 + 2, y - 3, totalW - 4, 6, 3); ctx.fill();
        }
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
      const hitting = playing && dt <= 0.02 && dt > -0.12;
      if (hitting) this.flash.set(lane.id, now);
      const ghost = e.velocity <= 0.25;
      const accent = e.velocity >= 0.9;
      const gw = laneW * (ghost ? 0.5 : 0.74);
      const gh = ghost ? gemH * 0.7 : gemH;
      const gx = x0 + li * laneW + (laneW - gw) / 2;
      const gy = y - gh / 2;
      ctx.globalAlpha = alpha * (ghost ? 0.55 : 1);
      const lc = this._colorOf(lane.id);
      const color = lc ? (hitting ? brighten(lc) : lc) : hitting || accent ? c.gold : c.ink;
      if (lc && accent) {
        // Accent: a distinct outline just outside the gem (shape unchanged).
        ctx.lineWidth = 1.5; ctx.strokeStyle = c.ink;
        roundRect(ctx, gx - 3, gy - 3, gw + 6, gh + 6, Math.min(8, gh / 2 + 3)); ctx.stroke();
      }
      if (lc && hitting) { ctx.shadowColor = lc; ctx.shadowBlur = 16; }
      roundRect(ctx, gx, gy, gw, gh, Math.min(6, gh / 2));
      if (lane.cymbal || inst.zone === 'pedal') {
        ctx.fillStyle = c.bg; ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = color; ctx.stroke();
      } else {
        ctx.fillStyle = color; ctx.fill();
        if (inst.zone === 'rimshot' || inst.zone === 'rim') {
          ctx.lineWidth = 2; ctx.strokeStyle = c.bg;
          roundRect(ctx, gx + 3, gy + 3, gw - 6, gh - 6, 3); ctx.stroke();
        }
      }
      ctx.shadowBlur = 0;
      // Inner mark: articulation or sticking
      const note = this.notesById.get(e.noteId);
      let mark = inst.gem === 'o' ? 'o' : inst.gem === 'ø' ? 'ø' : inst.gem === 'x' ? '×' : inst.gem === 'bell' ? '◆' : '';
      if (!mark && e.buzz) mark = 'z';
      if (!mark && this.opts.sticking && note?.sticking && !ghost) mark = note.sticking === 'B' ? '' : note.sticking;
      if (mark && gh >= 12) {
        ctx.font = `700 ${Math.round(gh * 0.7)}px Inter, sans-serif`;
        ctx.textAlign = 'center';
        ctx.fillStyle = lane.cymbal || inst.zone === 'pedal' ? color : c.bg;
        ctx.fillText(mark, gx + gw / 2, y + 0.5);
      }
      ctx.globalAlpha = 1;
    }

    // Hit line + lane targets
    ctx.strokeStyle = c.gold; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x0, hitY); ctx.lineTo(x0 + totalW, hitY); ctx.stroke();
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
      ctx.fillText(laneW < 56 ? l.short : l.label, cx, H - labelH / 2 - 4);
    });
    if (this.hasKick) {
      const kc = this._colorOf('kick');
      ctx.fillStyle = kc || (kickFlash > 0 ? c.gold : c.dim); ctx.textAlign = 'center';
      ctx.font = '600 10px Inter, sans-serif';
      ctx.fillText('KICK', x0 + totalW / 2, hitY + 14);
    }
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

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
