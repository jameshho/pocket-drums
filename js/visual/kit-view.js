// Top-down drum kit that lights up the pad (and zone) being played.
// Pads are driven by the "pad"/"zone" fields in data/drum-map.json.

const NS = 'http://www.w3.org/2000/svg';
const DECAY = 0.24; // seconds a hit stays lit
const ANTICIPATE = 0.45; // seconds of "next hit" ring

// Drummer's perspective: hi-hat left, floor tom and ride right.
const PADS = {
  kick:  { type: 'kick', cx: 330, cy: 300, rx: 80, ry: 46, label: 'Kick' },
  snare: { type: 'drum', cx: 212, cy: 268, r: 58, label: 'Snare' },
  tom1:  { type: 'drum', cx: 266, cy: 150, r: 48, label: 'Tom 1' },
  tom2:  { type: 'drum', cx: 392, cy: 146, r: 50, label: 'Tom 2' },
  floor: { type: 'drum', cx: 450, cy: 288, r: 64, label: 'Floor' },
  hihat: { type: 'cymbal', cx: 84, cy: 220, r: 60, label: 'Hi-hat' },
  crash: { type: 'cymbal', cx: 158, cy: 86, r: 70, label: 'Crash' },
  ride:  { type: 'cymbal', cx: 534, cy: 150, r: 80, label: 'Ride', bell: true },
};

function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent?.appendChild(e);
  return e;
}

export class KitView {
  constructor(container, drumMap) {
    this.container = container;
    this.drumMap = drumMap;
    this.parts = {};
    this._build();
  }

  _build() {
    const svg = el('svg', { viewBox: '0 0 620 400', class: 'kit', role: 'img', 'aria-label': 'Drum kit' });
    const P = this.parts;
    const add = (pad, key, node) => { (P[pad] ||= {})[key] = node; return node; };

    // Pedals first (under everything)
    for (const [pad, x] of [['hihat', 72], ['kick', 318]]) {
      const g = el('g', { class: 'pedal', style: `--pc: var(--c-${pad})` }, svg);
      el('rect', { x, y: pad === 'kick' ? 338 : 318, width: 24, height: 56, rx: 6, class: 'pedal-plate' }, g);
      add(pad, 'pedal', el('rect', { x, y: pad === 'kick' ? 338 : 318, width: 24, height: 56, rx: 6, class: 'glow' }, g));
    }

    const order = ['kick', 'snare', 'floor', 'tom1', 'tom2', 'hihat', 'crash', 'ride'];
    for (const id of order) {
      const p = PADS[id];
      // --pc: this part's color for color-coded notes (unused when off).
      const g = el('g', { class: `pad pad-${p.type}`, style: `--pc: var(--c-${id})` }, svg);
      if (p.type === 'kick') {
        el('ellipse', { cx: p.cx, cy: p.cy, rx: p.rx, ry: p.ry, class: 'shell' }, g);
        el('ellipse', { cx: p.cx, cy: p.cy, rx: p.rx - 7, ry: p.ry - 6, class: 'head' }, g);
        add(id, 'head', el('ellipse', { cx: p.cx, cy: p.cy, rx: p.rx - 7, ry: p.ry - 6, class: 'glow' }, g));
        add(id, 'next', el('ellipse', { cx: p.cx, cy: p.cy, rx: p.rx + 5, ry: p.ry + 5, class: 'next' }, g));
        el('text', { x: p.cx, y: p.cy + 4, class: 'lbl lbl-drum' }, g).textContent = p.label;
      } else if (p.type === 'drum') {
        el('circle', { cx: p.cx, cy: p.cy, r: p.r, class: 'shell' }, g);
        el('circle', { cx: p.cx, cy: p.cy, r: p.r - 7, class: 'head' }, g);
        add(id, 'head', el('circle', { cx: p.cx, cy: p.cy, r: p.r - 7, class: 'glow' }, g));
        add(id, 'rim', el('circle', { cx: p.cx, cy: p.cy, r: p.r - 3, class: 'glow-ring' }, g));
        add(id, 'next', el('circle', { cx: p.cx, cy: p.cy, r: p.r + 5, class: 'next' }, g));
        el('text', { x: p.cx, y: p.cy + 4, class: 'lbl lbl-drum' }, g).textContent = p.label;
      } else {
        // Hi-hat: a lifted top cymbal outline shows when open/half-open.
        if (id === 'hihat') add(id, 'lift', el('circle', { cx: p.cx - 7, cy: p.cy - 9, r: p.r, class: 'lift' }, g));
        el('circle', { cx: p.cx, cy: p.cy, r: p.r, class: 'cym' }, g);
        el('circle', { cx: p.cx, cy: p.cy, r: p.r * 0.68, class: 'groove' }, g);
        el('circle', { cx: p.cx, cy: p.cy, r: p.r * 0.24, class: 'bell' }, g);
        add(id, 'body', el('circle', { cx: p.cx, cy: p.cy, r: p.r, class: 'glow' }, g));
        add(id, 'bellGlow', el('circle', { cx: p.cx, cy: p.cy, r: p.r * 0.24, class: 'glow' }, g));
        add(id, 'next', el('circle', { cx: p.cx, cy: p.cy, r: p.r + 5, class: 'next' }, g));
        el('circle', { cx: p.cx, cy: p.cy, r: 3, class: 'nut' }, g);
        el('text', { x: p.cx, y: p.cy + p.r * 0.52, class: 'lbl lbl-cym' }, g).textContent = p.label;
      }
    }
    this.container.innerHTML = '';
    this.container.appendChild(svg);
    this.svg = svg;
    this.levels = new Map(); // element -> last opacity, to avoid redundant DOM writes
  }

  /** win: result of transport.window(DECAY, ANTICIPATE) */
  update(win) {
    const lit = new Map();
    const set = (node, v) => { if (node) lit.set(node, Math.max(lit.get(node) || 0, Math.min(1, v))); };
    if (win) {
      for (const { dt, e } of win.events) {
        const inst = this.drumMap.instruments[e.code];
        const parts = this.parts[inst?.pad];
        if (!parts) continue;
        if (dt <= 0.005) {
          const age = -dt;
          if (age > DECAY || !win.playing) continue;
          const k = Math.pow(1 - age / DECAY, 1.4) * (0.3 + 0.7 * Math.pow(e.velocity, 0.8));
          switch (inst.zone) {
            case 'rimshot': set(parts.head, k); set(parts.rim, k); break;
            case 'rim': set(parts.rim, k); break;
            case 'bell': set(parts.bellGlow, k); set(parts.body, k * 0.25); break;
            case 'bow': set(parts.body, k * 0.8); break;
            case 'pedal': set(parts.pedal, k); set(parts.body, k * 0.25); break;
            case 'open': set(parts.body, k); set(parts.lift, 1); break;
            case 'half': set(parts.body, k); set(parts.lift, 0.55); break;
            case 'head': set(parts.head, k); if (inst.pad === 'kick') set(parts.pedal, k); break;
            default: set(parts.body ?? parts.head, k);
          }
        } else if (dt <= ANTICIPATE) {
          set(parts.next, (1 - dt / ANTICIPATE) * 0.9);
        }
      }
      // Keep the hi-hat visibly open until it is closed again.
      const hh = win.events.filter((x) => x.dt <= 0.005 && this.drumMap.instruments[x.e.code]?.pad === 'hihat').pop();
      if (hh && win.playing) {
        const z = this.drumMap.instruments[hh.e.code].zone;
        if (z === 'open') set(this.parts.hihat.lift, 1);
        if (z === 'half') set(this.parts.hihat.lift, 0.55);
      }
    }
    for (const [node, prev] of this.levels) if (!lit.has(node) && prev !== 0) { node.style.opacity = 0; this.levels.set(node, 0); }
    for (const [node, v] of lit) {
      const r = Math.round(v * 100) / 100;
      if (this.levels.get(node) !== r) { node.style.opacity = r; this.levels.set(node, r); }
    }
  }
}

KitView.DECAY = DECAY;
KitView.ANTICIPATE = ANTICIPATE;
