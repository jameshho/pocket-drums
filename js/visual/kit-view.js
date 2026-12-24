// The drum kit from the drummer's seat: lights up the pad (and zone) being played.
// Pads are driven by the "pad"/"zone" fields in data/drum-map.json. Every part has its
// own colour (--c-<pad>), the same one as in the lanes and the color-coded notes.

const NS = 'http://www.w3.org/2000/svg';
const DECAY = 0.24; // seconds a hit stays lit
const ANTICIPATE = 0.45; // seconds of "next hit" ring
const LIFT = 15; // how far the top hi-hat rises when open

// Drums: the head's ellipse and the shell's depth below it. Cymbals: the ellipse and its tilt.
const PADS = {
  kick:  { type: 'kick', cx: 325, cy: 294, r: 105, label: 'Kick' },
  tom1:  { type: 'drum', cx: 253, cy: 136, rx: 67, ry: 34, depth: 55, label: 'Tom 1' },
  tom2:  { type: 'drum', cx: 398, cy: 136, rx: 70, ry: 35, depth: 57, label: 'Tom 2' },
  snare: { type: 'drum', cx: 197, cy: 280, rx: 82, ry: 39, depth: 43, label: 'Snare' },
  floor: { type: 'drum', cx: 488, cy: 284, rx: 90, ry: 42, depth: 102, label: 'Floor' },
  crash: { type: 'cymbal', cx: 158, cy: 44, rx: 98, ry: 27, tilt: -7, label: 'Crash', ly: 95 },
  ride:  { type: 'cymbal', cx: 513, cy: 56, rx: 111, ry: 31, tilt: 8, label: 'Ride', ly: 114 },
  hihat: { type: 'cymbal', cx: 93, cy: 178, rx: 72, ry: 17, tilt: -3, label: 'Hi-hat', ly: 228 },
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
    const svg = el('svg', { viewBox: '0 0 640 456', class: 'kit', role: 'img', 'aria-label': 'Drum kit' });
    const P = this.parts;
    const add = (pad, key, node) => { (P[pad] ||= {})[key] = node; return node; };
    const group = (cls, parent, id) => el('g', id ? { class: cls, style: `--pc: var(--c-${id}); --on-pc: var(--on-${id})` } : { class: cls }, parent);
    const text = (g, x, y, cls, t) => { el('text', { x, y, class: cls }, g).textContent = t; };
    const line = (g, cls, x1, y1, x2, y2) => el('line', { x1, y1, x2, y2, class: cls }, g);

    // Round shells: darker toward both sides. One shade for all of them, over each one's colour.
    const shade = el('linearGradient', { id: 'kitShade' }, el('defs', {}, svg));
    for (const [offset, o] of [[0, 0.5], [0.3, 0], [0.6, 0.08], [1, 0.55]]) el('stop', { offset, 'stop-color': '#000', 'stop-opacity': o }, shade);

    // Stands, behind everything
    const stands = group('stands', svg);
    line(stands, 'pole', 163, 60, 187, 226);
    line(stands, 'pole', 508, 74, 490, 246);
    line(stands, 'pole', 88, 196, 88, 404);
    line(stands, 'leg', 88, 388, 57, 424);
    line(stands, 'leg', 88, 388, 119, 424);
    line(stands, 'leg', 437, 410, 433, 436);
    line(stands, 'leg', 539, 410, 543, 436);

    /** A foot pedal: its plate lights up when the foot plays. */
    const pedal = (g, id, cx, y) => {
      const d = `M${cx - 14} ${y}h28l8 40h-44z`;
      el('path', { d, class: 'pedal-plate' }, g);
      add(id, 'pedal', el('path', { d, class: 'glow' }, g));
    };
    const drum = (id) => {
      const p = PADS[id], g = group('pad pad-drum', svg, id), base = p.cy + p.depth;
      const d = `M${p.cx - p.rx} ${p.cy}V${base}A${p.rx} ${p.ry} 0 0 0 ${p.cx + p.rx} ${base}V${p.cy}z`;
      el('path', { d, class: 'shell' }, g);
      el('path', { d, class: 'shade' }, g);
      for (const a of [-0.88, -0.36, 0.36, 0.88]) {
        const x = p.cx + p.rx * a, dy = p.ry * Math.sqrt(1 - a * a);
        line(g, 'lug', x, p.cy + dy + 10, x, base + dy - 9);
      }
      el('path', { d: `M${p.cx - p.rx} ${base}A${p.rx} ${p.ry} 0 0 0 ${p.cx + p.rx} ${base}`, class: 'hoop' }, g);
      const e = { cx: p.cx, cy: p.cy, rx: p.rx, ry: p.ry };
      el('ellipse', { ...e, class: 'head' }, g);
      text(g, p.cx, p.cy + 6, 'lbl', p.label);
      // The lit head brings its own name, dark or white, whichever reads on its colour.
      const lit = add(id, 'head', group('lit', g));
      el('ellipse', { ...e, class: 'fill' }, lit);
      text(lit, p.cx, p.cy + 6, 'lbl', p.label);
      el('ellipse', { ...e, class: 'hoop' }, g);
      add(id, 'rim', el('ellipse', { ...e, class: 'glow-ring' }, g));
      add(id, 'next', el('ellipse', { ...e, rx: p.rx + 8, ry: p.ry + 8, class: 'next' }, g));
    };
    const cymbal = (id) => {
      const p = PADS[id], g = group('pad pad-cymbal', svg, id);
      const turn = { transform: `rotate(${p.tilt} ${p.cx} ${p.cy})` };
      const at = (k, cls, parent, dy = 0) => el('ellipse', { cx: p.cx, cy: p.cy + dy, rx: p.rx * k, ry: p.ry * k, class: cls }, parent);
      if (id === 'hihat') at(1, 'cym under', el('g', turn, g), 12);
      // The hi-hat's top cymbal rises off the lower one when it opens (update()).
      const top = group('top', g);
      if (id === 'hihat') { line(top, 'rod', p.cx, 143, p.cx, p.cy); this.hat = top; }
      const disc = el('g', turn, top);
      at(1, 'cym', disc);
      for (const k of [0.82, 0.63, 0.44]) at(k, 'groove', disc);
      at(0.25, 'bell', disc);
      const body = add(id, 'body', group('lit', disc));
      at(1, 'fill edge', body);
      for (const k of [0.82, 0.63, 0.44]) at(k, 'groove', body);
      add(id, 'bellGlow', at(0.25, 'bell-lit', disc));
      el('circle', { cx: p.cx, cy: p.cy - 2, r: 3.5, class: 'nut' }, disc);
      const next = el('g', turn, g);
      add(id, 'next', el('ellipse', { cx: p.cx, cy: p.cy + (id === 'hihat' ? 5 : 0), rx: p.rx + 8, ry: p.ry + (id === 'hihat' ? 14 : 8), class: 'next' }, next));
      text(g, p.cx, p.ly, 'lbl lbl-cym', p.label);
    };

    // The kick stands behind the drums, its head toward you
    const k = PADS.kick, kg = group('pad pad-kick', svg, 'kick'), kc = { cx: k.cx, cy: k.cy };
    el('circle', { ...kc, r: k.r - 5, class: 'head' }, kg);
    text(kg, k.cx, k.cy - 22, 'lbl', k.label);
    const klit = add('kick', 'head', group('lit', kg));
    el('circle', { ...kc, r: k.r - 5, class: 'fill' }, klit);
    text(klit, k.cx, k.cy - 22, 'lbl', k.label);
    el('circle', { ...kc, r: k.r - 5, class: 'kick-hoop' }, kg);
    add('kick', 'next', el('circle', { ...kc, r: k.r + 8, class: 'next' }, kg));
    pedal(kg, 'kick', k.cx, 410);
    line(kg, 'rod', k.cx, k.cy + 26, k.cx, 412);
    el('circle', { cx: k.cx, cy: k.cy + 26, r: 11, class: 'beater' }, kg);

    for (const id of ['tom1', 'tom2', 'snare', 'floor']) drum(id);
    pedal(group('pad', svg, 'hihat'), 'hihat', 88, 404);
    for (const id of ['crash', 'ride', 'hihat']) cymbal(id);
    this.container.innerHTML = '';
    this.container.appendChild(svg);
    this.svg = svg;
    this.levels = new Map(); // element -> last opacity, to avoid redundant DOM writes
    this.lift = 0;
  }

  /** win: result of transport.window(DECAY, ANTICIPATE) */
  update(win) {
    const lit = new Map();
    let lift = 0; // the hi-hat: 0 closed, 0.55 half-open, 1 open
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
        if (z === 'open') lift = 1;
        if (z === 'half') lift = 0.55;
      }
    }
    if (lift !== this.lift) { this.lift = lift; this.hat.style.transform = lift ? `translateY(${-LIFT * lift}px)` : ''; }
    for (const [node, prev] of this.levels) if (!lit.has(node) && prev !== 0) { node.style.opacity = 0; this.levels.set(node, 0); }
    for (const [node, v] of lit) {
      const r = Math.round(v * 100) / 100;
      if (this.levels.get(node) !== r) { node.style.opacity = r; this.levels.set(node, r); }
    }
  }
}

KitView.DECAY = DECAY;
KitView.ANTICIPATE = ANTICIPATE;
