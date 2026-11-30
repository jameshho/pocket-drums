// Notation renderer: engraves a compiled pattern model with VexFlow (SVG) and
// exposes note elements for playback highlighting. Counting, sticking,
// dynamics, measure numbers and loop markers are drawn as plain SVG so they
// can be styled and highlighted with CSS.

import { TPQ } from '../core/pattern.js';

const SVGNS = 'http://www.w3.org/2000/svg';
const LETTERS = 'cdefgab';
const DYN_GLYPHS = { p: 'dynamicPiano', m: 'dynamicMezzo', f: 'dynamicForte' };

function keyLine(key) {
  const [l, o] = key.split('/');
  return Number(o) * 7 + LETTERS.indexOf(l.toLowerCase());
}

function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (parent) parent.appendChild(e);
  return e;
}

export class NotationRenderer {
  constructor(container, drumMap, { onMeasureTap } = {}) {
    this.container = container;
    this.drumMap = drumMap;
    this.onMeasureTap = onMeasureTap;
    this.model = null;
    this.opts = { counting: true, sticking: true };
    this.active = new Set();
    this.timeline = [];
  }

  get VF() { return window.Vex.Flow; }

  render(model, opts = {}) {
    this.model = model;
    Object.assign(this.opts, opts);
    this._draw();
  }

  setOptions(opts) {
    Object.assign(this.opts, opts);
    if (this.model) this._draw();
  }

  // ---------- Building VexFlow objects ----------

  _buildMeasure(m) {
    const VF = this.VF;
    const res = { voices: [], beams: [], tuplets: [], noteObjs: [] };
    for (const voiceName of ['hands', 'feet']) {
      const stem = voiceName === 'hands' ? VF.Stem.UP : VF.Stem.DOWN;
      const { items, tuplets } = m.voices[voiceName];
      const notes = items.map((it) => this._makeNote(it, voiceName, stem, m));
      for (const t of tuplets) {
        const tn = notes.slice(t.start, t.start + t.count);
        const its = items.slice(t.start, t.start + t.count);
        const bracketed = its.some((i) => i.rest || Number(i.duration) <= 4);
        res.tuplets.push(new VF.Tuplet(tn, {
          num_notes: t.num, notes_occupied: t.occ, bracketed, ratioed: false,
          location: voiceName === 'hands' ? VF.Tuplet.LOCATION_TOP : VF.Tuplet.LOCATION_BOTTOM,
        }));
      }
      const voice = new VF.Voice({ num_beats: m.ts.num, beat_value: m.ts.den }).setMode(VF.Voice.Mode.SOFT);
      voice.addTickables(notes);
      res.voices.push(voice);
      const groups = m.groups.map((g) => new VF.Fraction(g.length, TPQ * 4).simplify());
      const beamable = notes.filter((n, i) => !items[i].wholeRest);
      try {
        res.beams.push(...VF.Beam.generateBeams(beamable, {
          groups, stem_direction: stem, beam_rests: true, beam_middle_only: true, maintain_stem_directions: true,
        }));
      } catch (e) { console.warn('beam', e); }
      notes.forEach((n, i) => res.noteObjs.push({ note: n, item: items[i] }));
    }
    return res;
  }

  _makeNote(it, voiceName, stem, m) {
    const VF = this.VF;
    const dots = 'd'.repeat(it.dots);
    if (it.rest) {
      const key = it.wholeRest ? (voiceName === 'hands' ? 'b/4' : 'd/4') : (voiceName === 'hands' ? 'e/5' : 'd/4');
      const dur = it.wholeRest ? 'wr' : it.duration + dots + 'r';
      const n = new VF.StaveNote({ keys: [key], duration: dur, stem_direction: stem, auto_stem: false });
      if (it.wholeRest) n.setCenterAlignment?.(true);
      if (it.dots) VF.Dot.buildAndAttach([n], { all: true });
      n.setAttribute('id', it.id);
      return n;
    }
    const hits = it.hits.map((h) => ({ h, def: this.drumMap.instruments[h.code] }))
      .sort((a, b) => keyLine(a.def.key) - keyLine(b.def.key));
    const keys = hits.map(({ def }) => (def.head && def.head !== 'n' ? `${def.key}/${def.head}` : def.key));
    const n = new VF.StaveNote({ keys, duration: it.duration + dots, stem_direction: stem, auto_stem: false });
    n.setAttribute('id', it.id);
    if (it.dots) VF.Dot.buildAndAttach([n], { all: true });
    const above = voiceName === 'hands' ? VF.Modifier.Position.ABOVE : VF.Modifier.Position.BELOW;
    if (hits.some(({ h }) => h.accent)) n.addModifier(new VF.Articulation('a>').setPosition(above), 0);
    hits.forEach(({ h, def }, idx) => {
      if (h.ghost) {
        n.addModifier(new VF.Parenthesis(VF.Modifier.Position.LEFT), idx);
        n.addModifier(new VF.Parenthesis(VF.Modifier.Position.RIGHT), idx);
      }
      if (def.mark === 'open') n.addModifier(new VF.Articulation('ah').setPosition(VF.Modifier.Position.ABOVE), idx);
      if (def.mark === 'half') {
        const a = new VF.Annotation('ø').setFont('Inter', 13, 'normal').setVerticalJustification(VF.Annotation.VerticalJustify.TOP);
        n.addModifier(a, idx);
      }
      if (h.grace) {
        const gkey = def.head && def.head !== 'n' ? `${def.key}/${def.head}` : def.key;
        const count = h.grace === 'dr' ? 2 : 1;
        const gns = Array.from({ length: count }, () => new VF.GraceNote({
          keys: [gkey], duration: count === 2 ? '16' : '8', slash: count === 1, stem_direction: VF.Stem.UP,
        }));
        const group = new VF.GraceNoteGroup(gns, count === 2);
        if (count === 2) group.beamNotes();
        n.addModifier(group, idx);
      }
    });
    return n;
  }

  // ---------- Layout & drawing ----------

  _draw() {
    const VF = this.VF;
    const model = this.model;
    const box = this.container;
    box.innerHTML = '';
    const cw = Math.max(280, box.clientWidth);
    const scale = cw < 520 ? 0.74 : cw < 820 ? 0.86 : 1;
    const W = Math.floor(cw / scale);
    const marginX = 6;
    const usable = W - marginX * 2;

    // Natural widths from VexFlow's minimum formatting width.
    const nat = model.measures.map((m, i) => {
      const b = this._buildMeasure(m);
      const f = new VF.Formatter().joinVoices(b.voices);
      const min = f.preCalculateMinTotalWidth(b.voices);
      const onsets = m.onsets.size;
      return Math.max(min * 1.06 + 18, onsets * 22 + 30, 110);
    });
    const extra = (m, first) => (first ? 46 : 0) + (m.showTimeSig || first && m.index === 0 ? 30 : 0) + 12;

    // Greedy fit, then balance measures per line.
    const lines = [];
    let cur = [], wsum = 0;
    model.measures.forEach((m, i) => {
      const w = nat[i] + extra(m, cur.length === 0);
      if (cur.length && wsum + w > usable) { lines.push(cur); cur = []; wsum = 0; }
      cur.push(i); wsum += nat[i] + extra(m, cur.length === 1);
    });
    if (cur.length) lines.push(cur);
    const maxPer = Math.max(...lines.map((l) => l.length));
    const per = Math.ceil(model.measures.length / Math.ceil(model.measures.length / maxPer));
    let balanced = [];
    for (let i = 0; i < model.measures.length; i += per) balanced.push(model.measures.slice(i, i + per).map((m) => m.index));
    const fits = balanced.every((l) => l.reduce((s, i, k) => s + nat[i] + extra(model.measures[i], k === 0), 0) <= usable);
    const systems = fits ? balanced : lines;

    // SVG via VexFlow renderer
    const renderer = new VF.Renderer(box, VF.Renderer.Backends.SVG);
    renderer.resize(W, 400);
    const ctx = renderer.getContext();
    ctx.setFillStyle('currentColor');
    ctx.setStrokeStyle('currentColor');
    const svg = box.querySelector('svg');
    svg.classList.add('score');
    const overlay = el('g', { class: 'overlay' });

    this.timeline = [];
    this.labels = [];
    this.measureEls = [];
    this.measureBoxes = [];
    this.stops = [];
    let y = 4;

    for (const sys of systems) {
      const want = sys.reduce((s, i, k) => s + nat[i] + extra(model.measures[i], k === 0), 0);
      const isLast = sys === systems[systems.length - 1];
      const stretch = isLast && want < usable * 0.6 ? Math.min(1.35, usable / want) : usable / want;
      // Draw once, measure the real extent, and redraw lower if the top would
      // collide with the previous system.
      let staffTop = y + 92;
      let pass = this._drawSystem(ctx, sys, staffTop, nat, extra, stretch, marginX);
      const rowsAbove = (bb) => {
        const above = Math.min(staffTop - 26, bb.y - 10);
        return above - 6 - (this.opts.sticking ? 22 : 4) - 18;
      };
      const top = rowsAbove(pass.bb);
      if (top < y) {
        pass.group.remove();
        staffTop += y - top;
        pass = this._drawSystem(ctx, sys, staffTop, nat, extra, stretch, marginX);
      }
      const { drawn, bb } = pass;
      const staffBottom = staffTop + 40;
      const below = Math.max(staffBottom + 22, bb.y + bb.height + 14);
      const above = Math.min(staffTop - 26, bb.y - 10);
      const dynY = below + 14;
      const hasDyn = drawn.some((d) => d.m.dynamicMarks.length || d.m.hairpins.length);
      const countY = (hasDyn ? dynY + 24 : below + 10);
      const stickY = above - 6;
      const numY = stickY - (this.opts.sticking ? 22 : 4);

      const firstStop = this.stops.length;
      for (const d of drawn) this._decorate(d, overlay, { stickY, countY, dynY, numY, staffTop });
      const sysBottom = this.opts.counting ? countY + 12 : (hasDyn ? dynY + 10 : below);
      // Playhead extent for this system: from the sticking row to the counting row.
      const phTop = (this.opts.sticking ? stickY - 14 : staffTop - 22);
      for (let i = firstStop; i < this.stops.length; i++) Object.assign(this.stops[i], { top: phTop, bottom: sysBottom + 4 });
      // Hit areas for tapping measures
      for (const d of drawn) {
        const r = el('rect', { x: d.x, y: numY - 18, width: d.width, height: sysBottom - numY + 20, class: 'hit', 'data-m': d.m.index }, overlay);
        r.addEventListener('click', () => this.onMeasureTap?.(d.m.index));
        this.measureBoxes[d.m.index] = { x: d.x, y: numY - 18, width: d.width, top: numY - 18, bottom: sysBottom };
      }
      y = sysBottom + 18;
    }
    svg.appendChild(overlay);
    // Playhead: a soft vertical band behind the notes at the current onset.
    this.playhead = el('rect', { class: 'playhead', rx: 6, x: 0, y: 0, width: 0, height: 0 });
    svg.insertBefore(this.playhead, svg.firstChild);
    this.stops.sort((a, b) => a.tick - b.tick);
    this.stops.forEach((st, i) => {
      const prev = this.stops[i - 1], next = this.stops[i + 1];
      const gaps = [prev && prev.top === st.top ? st.x - prev.x : 40, next && next.top === st.top ? next.x - st.x : 40];
      st.w = Math.max(14, Math.min(30, Math.min(...gaps) * 0.9));
    });
    this.stopIdx = -1;
    const H = Math.ceil(y + 8);
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.setAttribute('width', String(Math.round(W * scale)));
    svg.setAttribute('height', String(Math.round(H * scale)));
    svg.style.width = `${Math.round(W * scale)}px`;
    svg.style.height = `${Math.round(H * scale)}px`;
    this.svg = svg;
    this.scale = scale;
    this.timeline.sort((a, b) => a.start - b.start);
    this.active.clear();
    this._applyLoop();
  }

  _drawSystem(ctx, sys, staffTop, nat, extra, stretch, marginX) {
    const VF = this.VF;
    const model = this.model;
    let x = marginX;
    const sysGroup = ctx.openGroup('system');
    const drawn = [];
    {
      sys.forEach((mi, k) => {
        const m = model.measures[mi];
        const width = (nat[mi] + extra(m, k === 0)) * stretch;
        const mg = ctx.openGroup('measure', `m${mi}`);
        const stave = new VF.Stave(x, staffTop, width, { space_above_staff_ln: 0, space_below_staff_ln: 0, fill_style: 'currentColor' });
        if (k === 0) stave.addClef('percussion');
        if (m.showTimeSig || (k === 0 && mi === 0)) stave.addTimeSignature(m.ts.str);
        if (mi === model.measures.length - 1) stave.setEndBarType(VF.Barline.type.END);
        stave.setContext(ctx);
        const sg = ctx.openGroup('staff');
        stave.draw();
        ctx.closeGroup();
        sg && sg.classList.add('staff');
        const b = this._buildMeasure(m);
        const start = stave.getNoteStartX();
        const avail = stave.getNoteEndX() - start - 14;
        new VF.Formatter().joinVoices(b.voices).format(b.voices, avail);
        b.voices.forEach((v) => v.draw(ctx, stave));
        b.beams.forEach((bm) => bm.setContext(ctx).draw());
        b.tuplets.forEach((t) => t.setContext(ctx).draw());
        ctx.closeGroup();
        this.measureEls[mi] = mg;
        drawn.push({ m, stave, b, x, width });
        x += width;
      });
      ctx.closeGroup();
    }
    return { group: sysGroup, drawn, bb: sysGroup.getBBox() };
  }

  _decorate({ m, stave, b }, overlay, { stickY, countY, dynY, numY, staffTop }) {
    const VF = this.VF;
    const svg = this.container.querySelector('svg');
    // Measure number and section label
    const nx = stave.getX() + (stave.getModifiers?.().length > 2 && m.index !== 0 ? 4 : 4);
    const num = el('text', { x: nx, y: numY, class: 'mnum', 'data-m': m.index }, overlay);
    num.textContent = String(m.number);
    if (m.label) {
      const lab = el('text', { x: nx + 18, y: numY, class: 'mlabel' }, overlay);
      lab.textContent = m.label;
    }
    // Per-note timeline (for highlighting) and counting/sticking rows
    const byOnset = new Map();
    const stopAt = new Map();
    for (const { note, item } of b.noteObjs) {
      const sx = note.getAbsoluteX() + (note.getGlyphWidth?.() ?? 10) / 2;
      const prevStop = stopAt.get(item.offset);
      if (!prevStop || (item.voice === 'hands' && !item.rest)) stopAt.set(item.offset, sx);
      const elx = svg.querySelector(`#vf-${CSS.escape(item.id)}`);
      if (!item.rest && elx) {
        this.timeline.push({ start: item.tick, end: item.tick + item.ticks, el: elx, id: item.id });
      }
      if (item.rest) continue;
      const x = note.getAbsoluteX() + (note.getGlyphWidth?.() ?? 10) / 2;
      const o = byOnset.get(item.offset) || { x, ticks: item.ticks, count: item.count, sticking: null };
      o.ticks = Math.min(o.ticks, item.ticks);
      if (item.voice === 'hands') o.x = x;
      if (item.sticking && item.voice === 'hands') o.sticking = item.sticking;
      byOnset.set(item.offset, o);
    }
    for (const [offset, x] of stopAt) this.stops.push({ tick: m.startTick + offset, x, measure: m.index });
    for (const [offset, o] of byOnset) {
      const start = m.startTick + offset;
      if (this.opts.counting && o.count) {
        const t = el('text', { x: o.x, y: countY, class: /^\d+$/.test(o.count) ? 'count beat' : 'count' }, overlay);
        t.textContent = o.count;
        this.timeline.push({ start, end: start + o.ticks, el: t });
      }
      if (this.opts.sticking && o.sticking) {
        const t = el('text', { x: o.x, y: stickY, class: 'stick' }, overlay);
        t.textContent = o.sticking === 'B' ? 'R L' : o.sticking;
        if (o.sticking === 'B') t.setAttribute('class', 'stick both');
        this.timeline.push({ start, end: start + o.ticks, el: t });
      }
    }
    // Dynamics (Bravura glyphs) and hairpins
    const xOf = (voice, idx) => {
      const item = m.voices[voice].items[idx];
      const found = b.noteObjs.find((n) => n.item === item);
      return found ? found.note.getAbsoluteX() : stave.getNoteStartX();
    };
    const dg = el('g', { class: 'dyn' }, overlay);
    for (const d of m.dynamicMarks) {
      let x = xOf(d.voice, d.index) - 4;
      const point = 30;
      const ctxShim = this._glyphCtx(dg);
      for (const ch of d.value) {
        const code = DYN_GLYPHS[ch];
        VF.Glyph.renderGlyph(ctxShim, x, dynY + 4, point, code);
        x += VF.Glyph.getWidth(code, point) + 1;
      }
    }
    for (const hp of m.hairpins) {
      const voice = hp.voice || 'hands';
      const x1 = xOf(voice, hp.from) + 2;
      const x2 = xOf(voice, Math.min(hp.to, m.voices[voice].items.length - 1)) + 12;
      const h = 5;
      const [ya, yb] = hp.type === '>' ? [h, 0] : [0, h];
      el('path', { d: `M${x2} ${dynY - 4 - yb} L${x1} ${dynY - 4 - ya} L${x2} ${dynY - 4 + yb}`, class: 'hairpin' }, dg);
      if (hp.type !== '>') el('path', { d: `M${x1} ${dynY - 4} L${x2} ${dynY - 4 - h} M${x1} ${dynY - 4} L${x2} ${dynY - 4 + h}`, class: 'hairpin' }, dg);
    }
  }

  /** Minimal canvas-like shim so VexFlow glyphs can draw into an SVG group. */
  _glyphCtx(group) {
    let d = '';
    const flush = () => { if (d) { el('path', { d, class: 'dyn-glyph' }, group); d = ''; } };
    return {
      beginPath() { d = ''; }, moveTo(x, y) { d += `M${x} ${y}`; }, lineTo(x, y) { d += `L${x} ${y}`; },
      bezierCurveTo(a, b, c, e, f, g) { d += `C${a} ${b} ${c} ${e} ${f} ${g}`; },
      quadraticCurveTo(a, b, c, e) { d += `Q${a} ${b} ${c} ${e}`; }, closePath() { d += 'Z'; },
      fill() { flush(); }, stroke() { flush(); }, save() {}, restore() {}, setFillStyle() {}, openGroup() {}, closeGroup() {},
    };
  }

  // ---------- Playback highlighting & loop display ----------

  highlight(tick) {
    const next = new Set();
    if (tick != null) {
      for (const t of this.timeline) {
        if (t.start > tick) break;
        if (tick < t.end) next.add(t.el);
      }
    }
    for (const e of this.active) if (!next.has(e)) e.classList.remove('on');
    for (const e of next) if (!this.active.has(e)) e.classList.add('on');
    this.active = next;
    this._movePlayhead(tick);
  }

  _movePlayhead(tick) {
    const ph = this.playhead;
    if (!ph) return;
    let idx = -1;
    if (tick != null) {
      let lo = 0, hi = this.stops.length - 1;
      while (lo <= hi) { const mid = (lo + hi) >> 1; if (this.stops[mid].tick <= tick) { idx = mid; lo = mid + 1; } else hi = mid - 1; }
    }
    if (idx === this.stopIdx) return;
    this.stopIdx = idx;
    const st = this.stops[idx];
    if (!st) { ph.classList.remove('show'); return; }
    ph.setAttribute('x', st.x - st.w / 2);
    ph.setAttribute('width', st.w);
    ph.setAttribute('y', st.top);
    ph.setAttribute('height', st.bottom - st.top);
    ph.classList.add('show');
  }

  setLoop(loop) {
    this.loop = loop;
    this._applyLoop();
  }

  _applyLoop() {
    if (!this.svg || !this.loop) return;
    const { start, end, enabled } = this.loop;
    const all = start === 0 && end === this.model.measures.length - 1;
    this.svg.querySelectorAll('.loopbar').forEach((e) => e.remove());
    const overlay = this.svg.querySelector('.overlay');
    this.measureEls.forEach((g, i) => {
      const out = enabled && !all && (i < start || i > end);
      g?.classList.toggle('out', out);
      this.svg.querySelectorAll(`.mnum[data-m="${i}"]`).forEach((n) => n.classList.toggle('sel', enabled && !all && !out));
    });
    if (enabled && !all) {
      for (let i = start; i <= end; i++) {
        const b = this.measureBoxes[i];
        if (b) el('rect', { x: b.x + 1, y: b.top + 2, width: b.width - 2, height: 3, class: 'loopbar' }, overlay);
      }
    }
  }

  /** Box of a measure in CSS pixels relative to the SVG, for auto-scrolling. */
  measureRect(i) {
    const b = this.measureBoxes?.[i];
    if (!b) return null;
    return { top: b.top * this.scale, bottom: b.bottom * this.scale };
  }
}
