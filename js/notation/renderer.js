// Notation renderer: engraves a compiled pattern model with VexFlow (SVG) and
// exposes note elements for playback highlighting. Counting, sticking,
// dynamics, measure numbers and loop markers are drawn as plain SVG so they
// can be styled and highlighted with CSS.

import { TPQ, countLabel } from '../core/pattern.js';

const SVGNS = 'http://www.w3.org/2000/svg';
const LETTERS = 'cdefgab';
const DYN_GLYPHS = { p: 'dynamicPiano', m: 'dynamicMezzo', f: 'dynamicForte' };

// Gestures on the score.
export const DOUBLE_TAP_MS = 300; // a second tap on the same bar within this is a double-tap
const DOUBLE_TAP_PX = 30; // …and within this distance of the first
const TAP_PX = 12; // a press that moves further than this is not a tap
const DRAG_PX = 10; // a drag across bars starts after this much movement

// Short lessons fill the screen: this many lines or fewer, up to this much bigger.
const SHORT_LINES = 2;
const FILL_MAX = 1.5;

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
  /**
   * onMeasureTap(index, tick): a bar was tapped; tick is the nearest beat to the tap.
   * onMeasureDoubleTap(index, tick): a second tap on the same bar, straight after a first
   * (which was reported to onMeasureTap).
   * onMeasureDrag(from, to, done): a press dragged across bars from `from` to `to`.
   */
  constructor(container, drumMap, { onMeasureTap, onMeasureDoubleTap, onMeasureDrag } = {}) {
    this.container = container;
    this.drumMap = drumMap;
    this.onMeasureTap = onMeasureTap;
    this.onMeasureDoubleTap = onMeasureDoubleTap;
    this.onMeasureDrag = onMeasureDrag;
    this.lastTap = null; // { at, x, y, m }: for double-taps (kept across redraws)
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

  /**
   * Display list for one voice: consecutive rests inside a beat group are
   * merged into the fewest conventional rests. Which rests are then hidden is
   * decided in _buildMeasure.
   * Tuplet members are never merged so tuplet indices stay valid via `map`.
   */
  _displayItems(m, voiceName) {
    const { items } = m.voices[voiceName];
    const out = [];
    const map = [];
    const groupOf = (off) => m.groups.find((g) => off >= g.start && off < g.start + g.length) || m.groups[m.groups.length - 1];
    let i = 0;
    while (i < items.length) {
      const it = items[i];
      if (!it.rest || it.wholeRest || it.tuplet != null) { map[i] = out.length; out.push({ item: it, items: [it], duration: it.duration, dots: it.dots }); i++; continue; }
      // Collect a run of plain rests inside one beat group.
      const g = groupOf(it.offset);
      let j = i, end = it.offset;
      while (j < items.length && items[j].rest && !items[j].wholeRest && items[j].tuplet == null && items[j].offset < g.start + g.length) { end = items[j].offset + items[j].ticks; j++; }
      const run = items.slice(i, j);
      const whole = it.offset === 0 && end >= m.ticks - 1 && run.length === items.length;
      const pieces = whole ? null : this._splitRest(it.offset - g.start, end - it.offset, g, m.compound || g.units > 1);
      if (whole) {
        run.forEach((_, k) => (map[i + k] = out.length));
        out.push({ item: it, items: run, wholeRest: true });
      } else if (pieces) {
        let off = it.offset;
        for (const p of pieces) {
          const members = run.filter((r) => r.offset >= off && r.offset < off + p.ticks);
          members.forEach((r) => (map[items.indexOf(r)] = out.length));
          out.push({ item: members[0] || it, items: members, duration: p.duration, dots: p.dots, offset: off, ticks: p.ticks });
          off += p.ticks;
        }
      } else {
        run.forEach((r, k) => { map[i + k] = out.length; out.push({ item: r, items: [r], duration: r.duration, dots: r.dots }); });
      }
      i = j;
    }
    for (const d of out) { d.offset ??= d.item.offset; d.ticks ??= d.items.reduce((s, r) => s + r.ticks, 0); d.rest = d.item.rest; }
    return { list: out, map };
  }

  /** Split a rest of `len` ticks starting `off` ticks into beat group `g`. */
  _splitRest(off, len, g, compound) {
    const Q = TPQ;
    const opts = [
      ['1', 0, Q * 4], ['2', 1, Q * 3], ['2', 0, Q * 2], ['4', 1, Q * 1.5], ['4', 0, Q], ['8', 1, Q * 0.75],
      ['8', 0, Q / 2], ['16', 1, Q * 0.375], ['16', 0, Q / 4], ['32', 0, Q / 8],
    ];
    const out = [];
    let guard = 0;
    while (len > 1 && guard++ < 16) {
      const pick = opts.find(([d, dots, t]) => {
        if (t > len + 1 || t > g.length + 1) return false;
        if (dots && off !== 0) return false; // dotted rests only from the start of the beat
        const base = dots ? t / 1.5 : t;
        const align = compound && base >= g.unit ? g.unit : base;
        return Math.abs(off / align - Math.round(off / align)) < 1e-6;
      });
      if (!pick) return null;
      out.push({ duration: pick[0], dots: pick[1], ticks: pick[2] });
      off += pick[2]; len -= pick[2];
    }
    return len > 1 ? null : out;
  }

  _buildMeasure(m) {
    const VF = this.VF;
    const res = { voices: [], beams: [], tuplets: [], noteObjs: [], itemNote: new Map() };
    const disp = { hands: this._displayItems(m, 'hands'), feet: this._displayItems(m, 'feet') };
    // Drum-chart convention, to keep sparse grooves readable:
    // - the feet voice shows no rests (a gap under the hands needs no symbol);
    //   silence in both voices still shows as the hands rest (a whole-bar one too);
    // - a hands rest is hidden when a kick (or any foot note) starts with it and
    //   no foot rest falls inside it, since the foot note already marks that spot.
    // Tuplet rests stay, so their brackets keep their shape.
    const feetItems = m.voices.feet.items;
    for (const d of disp.feet.list) {
      if (d.rest && d.item.tuplet == null) d.hidden = true;
    }
    for (const d of disp.hands.list) {
      if (!d.rest || d.wholeRest || d.item.tuplet != null) continue;
      const end = d.offset + d.ticks;
      const footAtStart = feetItems.some((f) => !f.rest && f.offset === d.offset);
      const footRestInside = feetItems.some((f) => f.rest && f.offset < end && f.offset + f.ticks > d.offset);
      if (footAtStart && !footRestInside) d.hidden = true;
    }
    for (const voiceName of ['hands', 'feet']) {
      const stem = voiceName === 'hands' ? VF.Stem.UP : VF.Stem.DOWN;
      const { items: rawItems, tuplets } = m.voices[voiceName];
      const { list, map } = disp[voiceName];
      const items = list.map((d) => ({ ...d.item, duration: d.duration, dots: d.dots, wholeRest: d.wholeRest || d.item.wholeRest, hidden: d.hidden }));
      const notes = items.map((it) => this._makeNote(it, voiceName, stem, m));
      rawItems.forEach((it, k) => res.itemNote.set(it, notes[map[k]]));
      for (const t of tuplets) {
        const tn = notes.slice(map[t.start], map[t.start] + t.count);
        const its = items.slice(map[t.start], map[t.start] + t.count);
        const bracketed = its.some((i) => i.rest || Number(i.duration) <= 4);
        res.tuplets.push(new VF.Tuplet(tn, {
          num_notes: t.num, notes_occupied: t.occ, bracketed, ratioed: false,
          location: voiceName === 'hands' ? VF.Tuplet.LOCATION_TOP : VF.Tuplet.LOCATION_BOTTOM,
        }));
      }
      const voice = new VF.Voice({ num_beats: m.ts.num, beat_value: m.ts.den }).setMode(VF.Voice.Mode.SOFT);
      voice.addTickables(notes);
      res.voices.push(voice);
      // Beam each beat group on its own: hidden rests leave gaps, so VexFlow
      // can't tell the beats apart from the remaining notes' lengths alone.
      for (const g of m.groups) {
        const beamable = notes.filter((n, i) => !items[i].wholeRest && !items[i].hidden && list[i].offset >= g.start && list[i].offset < g.start + g.length);
        if (beamable.length < 2) continue;
        try {
          res.beams.push(...VF.Beam.generateBeams(beamable, {
            groups: [new VF.Fraction(g.length, TPQ * 4).simplify()], stem_direction: stem, beam_rests: true, beam_middle_only: true, maintain_stem_directions: true,
          }));
        } catch (e) { console.warn('beam', e); }
      }
      notes.forEach((n, i) => res.noteObjs.push({ note: n, item: list[i].item, disp: items[i], offset: list[i].offset, ticks: list[i].ticks }));
    }
    return res;
  }

  /** A note value spanning the whole bar, for an invisible whole-bar rest. */
  _barDuration(m) {
    const fits = [['1', TPQ * 4], ['2d', TPQ * 3], ['2', TPQ * 2], ['4d', TPQ * 1.5], ['4', TPQ]];
    return (fits.find(([, t]) => Math.abs(t - m.ticks) <= 1) || fits[0])[0];
  }

  _makeNote(it, voiceName, stem, m) {
    const VF = this.VF;
    const dots = 'd'.repeat(it.dots);
    if (it.rest && it.hidden) {
      if (it.wholeRest) return new VF.GhostNote({ duration: this._barDuration(m) });
      return new VF.GhostNote({ duration: it.duration + dots });
    }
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
    n.laneOfKey = hits.map(({ def }) => (def.lane === 'hhfoot' ? 'hihat' : def.lane)); // per key, for color-coded heads
    n.kitLaneOfKey = hits.map(({ def }) => def.lane); // per key, for the kit's hit marks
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
    box.innerHTML = ''; // first, so an old score can't hold the width open
    const cw = Math.max(280, box.clientWidth);
    // Natural widths from VexFlow's minimum formatting width.
    const nat = model.measures.map((m, i) => {
      const b = this._buildMeasure(m);
      const f = new VF.Formatter().joinVoices(b.voices);
      const min = f.preCalculateMinTotalWidth(b.voices);
      const onsets = m.onsets.size;
      // Grace notes and ghost brackets sit left of their note; give them room
      // so they never crowd the previous note.
      let pad = 0;
      for (const v of ['hands', 'feet']) for (const it of m.voices[v].items) for (const h of it.hits || []) {
        if (h.grace) pad += h.grace === 'dr' ? 22 : 14;
        if (h.ghost) pad += 6;
      }
      return Math.max(min * 1.06 + 18, onsets * 22 + 30, 110) + pad;
    });
    const extra = (m, first) => (first ? 46 : 0) + (m.showTimeSig || first && m.index === 0 ? 30 : 0) + 12;

    const base = cw < 520 ? 0.74 : cw < 820 ? 0.86 : cw < 1080 ? 1 : 1.1;
    // Larger sizes zoom until the widest bar fills a line; never squeeze a bar below its natural width.
    const widest = Math.max(...model.measures.map((m, i) => nat[i] + extra(m, true))) + 12;
    const most = Math.max(base, cw / widest);
    const size = this.opts.size || 1;
    const marginX = 6;

    /** The bars of each line at a scale. */
    const systemsAt = (scale) => {
      const usable = Math.floor(cw / scale) - marginX * 2;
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
      const balanced = [];
      for (let i = 0; i < model.measures.length; i += per) balanced.push(model.measures.slice(i, i + per).map((m) => m.index));
      const fits = balanced.every((l) => l.reduce((s, i, k) => s + nat[i] + extra(model.measures[i], k === 0), 0) <= usable);
      return fits ? balanced : lines;
    };

    let scale = Math.min(base * size, most);
    let systems = systemsAt(scale);
    this.short = systems.length <= SHORT_LINES;
    // A short lesson grows to fill the height it has (opts.fill, px), unless the player chose a size.
    if (this.opts.fill && size === 1 && this.short) {
      const biggest = (lines) => {
        for (let s = Math.min(base * FILL_MAX, most); s > base; s -= 0.02) if (systemsAt(s).length <= lines) return s;
        return base;
      };
      scale = biggest(systems.length);
      // One full line can't grow: two lines of half the bars can.
      if (systems.length === 1 && scale < base * 1.25 && model.measures.length % 2 === 0) scale = Math.max(scale, biggest(SHORT_LINES));
      for (;;) {
        systems = systemsAt(scale);
        this._drawAt(scale, systems, { cw, nat, extra, marginX });
        const h = parseFloat(this.svg.style.height);
        if (scale <= base || (h <= this.opts.fill && this._labelsFit(cw / scale))) break;
        scale = Math.max(base, scale * Math.min(0.95, this.opts.fill / h));
      }
    } else this._drawAt(scale, systems, { cw, nat, extra, marginX });
    this.grown = scale / base; // how much bigger than the plain size it is drawn
  }

  /** Whether every section label ends before the next one on its line, and before the right edge. */
  _labelsFit(width) {
    const ls = [...this.svg.querySelectorAll('.mlabel')].map((e) => ({ x: Number(e.getAttribute('x')), y: e.getAttribute('y'), w: e.getComputedTextLength() }));
    return ls.every((l, i) => l.x + l.w <= (ls[i + 1]?.y === l.y ? ls[i + 1].x - 6 : width));
  }

  _drawAt(scale, systems, { cw, nat, extra, marginX }) {
    const VF = this.VF;
    const model = this.model;
    const box = this.container;
    box.innerHTML = '';
    const W = Math.floor(cw / scale);
    const usable = W - marginX * 2;

    // SVG via VexFlow renderer
    const renderer = new VF.Renderer(box, VF.Renderer.Backends.SVG);
    renderer.resize(W, 400);
    const ctx = renderer.getContext();
    ctx.setFillStyle('currentColor');
    ctx.setStrokeStyle('currentColor');
    const svg = box.querySelector('svg');
    svg.classList.add('score');
    const overlay = el('g', { class: 'overlay' }, svg); // attached early so text can be measured

    this.timeline = [];
    this.heads = new Map(); // "noteId|lane" -> notehead group, for the kit's hit marks
    this.labels = [];
    this.measureEls = [];
    this.measureBoxes = [];
    this.stops = [];
    let y = 14;

    for (const sys of systems) {
      const want = sys.reduce((s, i, k) => s + nat[i] + extra(model.measures[i], k === 0), 0);
      const isLast = sys === systems[systems.length - 1];
      const stretch = isLast && want < usable * 0.6 ? Math.min(1.35, usable / want) : usable / want;
      // Draw once, measure the real extent, then redraw so the system sits
      // exactly below the previous one (no collisions, no wasted gap).
      const hasStick = this.opts.sticking && sys.some((mi) => ['hands', 'feet'].some((v) => model.measures[mi].voices[v].items.some((it) => it.sticking)));
      const stickRow = hasStick ? 17 : 0;
      let staffTop = y + 70;
      let pass = this._drawSystem(ctx, sys, staffTop, nat, extra, stretch, marginX);
      const rowsAbove = (bb) => Math.min(staffTop - 16, bb.y - 6) - 4 - stickRow - 14;
      const top = rowsAbove(pass.bb);
      if (Math.abs(top - y) > 1) {
        pass.group.remove();
        staffTop += y - top;
        pass = this._drawSystem(ctx, sys, staffTop, nat, extra, stretch, marginX);
      }
      const { drawn, bb } = pass;
      const staffBottom = staffTop + 40;
      const below = Math.max(staffBottom + 14, bb.y + bb.height + 8);
      const above = Math.min(staffTop - 16, bb.y - 6);
      const hasDyn = drawn.some((d) => d.m.dynamicMarks.length || d.m.hairpins.length);
      const dynY = below + 12;
      const countY = (hasDyn ? dynY + 26 : below + 8);
      const stickY = above - 4;
      const numY = stickY - stickRow - 2;
      const firstInSys = new Set([sys[0]]);
      this._sysFirst = firstInSys;

      const firstStop = this.stops.length;
      for (const d of drawn) this._decorate(d, overlay, { stickY, countY, dynY, numY, staffTop });
      const sysBottom = this.opts.counting ? countY + 6 : (hasDyn ? dynY + 8 : below);
      // Playhead extent for this system: from the sticking row to the counting row.
      const phTop = (stickRow ? stickY - 13 : above - 2);
      for (let i = firstStop; i < this.stops.length; i++) Object.assign(this.stops[i], { top: phTop, bottom: sysBottom + 4 });
      // Hit areas for tapping measures
      for (const d of drawn) {
        el('rect', { x: d.x, y: numY - 12, width: d.width, height: sysBottom - numY + 14, class: 'hit', 'data-m': d.m.index }, overlay);
        Object.assign(this.measureBoxes[d.m.index], { x: d.x, y: numY - 12, width: d.width, top: numY - 12, bottom: sysBottom });
      }
      y = sysBottom + 16;
    }
    svg.appendChild(overlay);
    this._bindPointer(svg);
    // Selected bars get a soft band behind the notes.
    this.shade = el('g', { class: 'loopshade' });
    svg.insertBefore(this.shade, svg.firstChild);
    // Playhead: a soft vertical band behind the notes at the current onset,
    // a firm line through its centre, and a faint wash over the bar playing.
    this.playhead = el('rect', { class: 'playhead', rx: 6, x: 0, y: 0, width: 0, height: 0 });
    svg.insertBefore(this.playhead, svg.firstChild);
    this.barNow = el('rect', { class: 'barnow', rx: 4, x: 0, y: 0, width: 0, height: 0 });
    svg.insertBefore(this.barNow, svg.firstChild);
    this.playline = el('rect', { class: 'playline', rx: 1, x: 0, y: 0, width: 0, height: 0 });
    svg.appendChild(this.playline);
    this.barIdx = -1;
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
        // Each note needs its place on the staff before the beams settle below; the voice
        // alone only hands it over at draw time, and beams planned before that come out flat.
        b.voices.forEach((v) => { v.setStave(stave); v.getTickables().forEach((n) => n.setStave(stave)); });
        new VF.Formatter().joinVoices(b.voices).format(b.voices, avail);
        // Settle beam slopes and stem lengths before the notes draw, so accents,
        // open-hat circles and tuplet numbers clear the beams instead of landing on them.
        b.beams.forEach((bm) => { try { bm.postFormat(); } catch {} });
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

  /** Horizontal centre of a note's head(s); falls back to the glyph box. */
  _headX(note) {
    try {
      if (note.getNoteHeadBeginX && !note.isRest?.()) {
        const a = note.getNoteHeadBeginX(), z = note.getNoteHeadEndX();
        if (Number.isFinite(a) && Number.isFinite(z) && z > a) return (a + z) / 2;
      }
    } catch {}
    return note.getAbsoluteX() + (note.getGlyphWidth?.() ?? 10) / 2;
  }

  _decorate({ m, stave, b }, overlay, { stickY, countY, dynY, numY }) {
    const VF = this.VF;
    const svg = this.container.querySelector('svg');
    // Measure numbers only at the start of each system (others appear when the
    // bar is part of a loop selection); section labels always.
    const first = this._sysFirst?.has(m.index);
    const nx = stave.getX() + 2;
    const num = el('text', { x: nx, y: numY, class: first ? 'mnum' : 'mnum mid', 'data-m': m.index }, overlay);
    num.textContent = String(m.number);
    let textEnd = nx + String(m.number).length * 7;
    if (m.label) {
      const lab = el('text', { x: textEnd + 6, y: numY, class: 'mlabel' }, overlay);
      lab.textContent = m.label;
      textEnd += 6 + m.label.length * 8.6;
    }
    if (m.index === 0) this._drawTempo(overlay, Math.max(stave.getNoteStartX(), textEnd + 14), numY);

    // Note timeline (highlighting) and playhead stops
    const stopAt = new Map();
    for (const o of b.noteObjs) {
      if (o.disp.hidden) continue;
      const x = this._headX(o.note);
      const prev = stopAt.get(o.offset);
      if (!prev || (o.item.voice === 'hands' && !o.disp.rest) || (prev.rest && !o.disp.rest)) stopAt.set(o.offset, { x, rest: o.disp.rest });
      const elx = !o.disp.rest && svg.querySelector(`#vf-${CSS.escape(o.item.id)}`);
      if (elx) this.timeline.push({ start: o.item.tick, end: o.item.tick + o.item.ticks, el: elx, id: o.item.id });
      if (elx) this._tagHeads(o.note, svg);
    }
    for (const [offset, s] of stopAt) this.stops.push({ tick: m.startTick + offset, x: s.x, measure: m.index });
    const xAt = this._xAt(m, stave, stopAt);
    this.measureBoxes[m.index] = { beats: xAt ? m.groups.map((g) => ({ tick: m.startTick + g.start, x: xAt(g.start) })) : [] };

    this._drawBuzz(b, overlay);
    if (this.opts.counting) this._drawCounts(m, stave, stopAt, overlay, countY);
    if (this.opts.sticking) this._drawSticking(m, b, overlay, stickY);
    this._drawDynamics(m, stave, b, overlay, dynY);
  }

  /**
   * Give each drawn notehead group its instrument color as --nc. CSS applies
   * it only with color-coded notes on, so toggling needs no redraw. VexFlow
   * builds heads bottom-up for stems up and top-down for stems down.
   */
  _tagHeads(note, svg) {
    const lanes = note.laneOfKey, heads = note._noteHeads, skp = note.sortedKeyProps;
    if (!lanes || !heads || !skp) return;
    const up = note.getStemDirection() === this.VF.Stem.UP;
    const id = note.getAttribute('id');
    heads.forEach((nh, j) => {
      const k = skp[up ? j : skp.length - 1 - j]?.index;
      const lane = lanes[k];
      const g = lane && svg.querySelector(`#vf-${CSS.escape(nh.getAttribute('id'))}`);
      if (!g) return;
      g.style.setProperty('--nc', `var(--c-${lane})`);
      this.heads.set(`${id}|${note.kitLaneOfKey[k]}`, g);
    });
  }

  /** x of any offset in a measure, interpolated between the drawn note positions. */
  _xAt(m, stave, stopAt) {
    const known = [...stopAt.entries()].map(([off, s]) => ({ off, x: s.x })).sort((a, b) => a.off - b.off);
    if (!known.length) return null;
    const endX = stave.getNoteEndX() - 8;
    return (off) => {
      let lo = { off: 0, x: known[0].x }, hi = { off: m.ticks, x: Math.max(endX, known[known.length - 1].x + 12) };
      for (const k of known) {
        if (k.off === off) return k.x;
        if (k.off < off) lo = k; else { hi = k; break; }
      }
      return lo.x + (hi.x - lo.x) * ((off - lo.off) / Math.max(1, hi.off - lo.off));
    };
  }

  // ---------- Tapping and dragging bars ----------

  /** The bar under a client point, or -1. */
  _measureAt(cx, cy) {
    const e = document.elementFromPoint(cx, cy);
    return e?.classList?.contains('hit') && this.svg?.contains(e) ? Number(e.dataset.m) : -1;
  }

  /** Nearest beat of bar `i` to a client x. */
  _beatAt(i, cx) {
    const b = this.measureBoxes[i];
    const m = this.model.measures[i];
    if (!b?.beats?.length) return m.startTick;
    const x = (cx - this.svg.getBoundingClientRect().left) / this.scale;
    return b.beats.reduce((a, c) => (Math.abs(c.x - x) < Math.abs(a.x - x) ? c : a)).tick;
  }

  // A press on a bar is a tap unless it moves across into other bars, which drags a range.
  // On touch the sheet keeps vertical scrolling: a drag must start with a sideways move,
  // and a press that moves up or down first is a scroll (never a tap or a selection).
  // A second tap on the same bar straight after the first is a double-tap.
  _bindPointer(svg) {
    let press = null;
    svg.addEventListener('pointerdown', (e) => {
      if (!e.isPrimary || e.button !== 0 || !e.target.classList?.contains('hit')) { press = null; return; }
      press = { id: e.pointerId, touch: e.pointerType !== 'mouse', from: Number(e.target.dataset.m), to: null, x: e.clientX, y: e.clientY, scroll: false };
    });
    svg.addEventListener('pointermove', (e) => {
      if (!press || e.pointerId !== press.id || press.scroll) return;
      const dx = e.clientX - press.x, dy = e.clientY - press.y;
      if (press.to == null) {
        if (Math.hypot(dx, dy) < DRAG_PX) return;
        if (press.touch && Math.abs(dy) > Math.abs(dx)) {
          press.scroll = true; // up or down first: the page scrolls, nothing is selected
          return;
        }
      }
      const i = this._measureAt(e.clientX, e.clientY);
      if (press.to == null) {
        if (i === press.from || i < 0) return;
        try { svg.setPointerCapture(e.pointerId); } catch {}
        svg.classList.add('dragging');
        this.lastTap = null;
      }
      if (i < 0 || i === press.to) return;
      press.to = i;
      this.onMeasureDrag?.(press.from, i, false);
    });
    const end = (e, cancel) => {
      if (!press || e.pointerId !== press.id) return;
      const p = press;
      press = null;
      svg.classList.remove('dragging');
      if (p.to != null) { this.onMeasureDrag?.(p.from, p.to, true); return; }
      if (cancel || p.scroll || Math.hypot(e.clientX - p.x, e.clientY - p.y) >= TAP_PX) { this.lastTap = null; return; }
      const now = performance.now();
      const last = this.lastTap;
      const tick = this._beatAt(p.from, p.x);
      if (last && last.m === p.from && now - last.at <= DOUBLE_TAP_MS && Math.hypot(p.x - last.x, p.y - last.y) <= DOUBLE_TAP_PX) {
        this.lastTap = null;
        this.onMeasureDoubleTap?.(p.from, tick);
      } else {
        this.lastTap = { at: now, x: p.x, y: p.y, m: p.from };
        this.onMeasureTap?.(p.from, tick);
      }
    };
    svg.addEventListener('pointerup', (e) => end(e, false));
    svg.addEventListener('pointercancel', (e) => end(e, true));
    svg.addEventListener('lostpointercapture', (e) => { if (press?.to != null) end(e, false); });
    svg.addEventListener('dblclick', (e) => e.preventDefault()); // no word selection or zoom
  }

  /** Count row: every beat number plus the subdivisions the beat uses, carried through rests. */
  _drawCounts(m, stave, stopAt, overlay, countY) {
    const xAt = this._xAt(m, stave, stopAt);
    if (!xAt) return;
    const sounding = new Set();
    const counts = new Map();
    for (const v of ['feet', 'hands']) {
      for (const it of m.voices[v].items) {
        if (!it.rest) sounding.add(it.offset);
        if (it.count || !counts.has(it.offset)) counts.set(it.offset, it.count);
      }
    }
    const gcd = (a, b) => (b ? gcd(b, a % b) : a);
    const points = [];
    m.groups.forEach((g, gi) => {
      const inG = (o) => o >= g.start && o < g.start + g.length;
      const offs = [...counts.keys()].filter(inG);
      const tuplet = ['hands', 'feet'].some((v) => m.voices[v].items.some((it) => it.tuplet != null && inG(it.offset)));
      let grid;
      if (tuplet) grid = [...new Set([g.start, ...offs])].sort((a, b) => a - b);
      else {
        let step = (m.compound || g.units > 1) ? g.unit : offs.reduce((s, o) => gcd(s, o - g.start), g.length);
        step = Math.max(step, TPQ / 4);
        grid = [];
        for (let o = g.start; o < g.start + g.length - 1; o += step) grid.push(o);
      }
      for (const o of grid) {
        const label = o === g.start ? String(gi + 1) : (counts.get(o) ?? countLabel(o - g.start, g, m.compound, null));
        if (label) points.push({ o, label, beat: o === g.start });
      }
    });
    // Rest counts are a guide only: drop one if it would crowd a neighbour.
    points.forEach((p) => { p.x = xAt(p.o); p.rest = !sounding.has(p.o); });
    for (let i = 0; i < points.length; i++) {
      const p = points[i];
      if (!p.rest || p.beat) continue;
      const near = [points[i - 1], points[i + 1]].some((q) => q && !q.drop && Math.abs(q.x - p.x) < 11);
      if (near) p.drop = true;
    }
    points.forEach((p, i) => {
      if (p.drop) return;
      const cls = ['count', p.beat ? 'beat' : '', p.rest ? 'rest' : ''].filter(Boolean).join(' ');
      const t = el('text', { x: p.x, y: countY, class: cls }, overlay);
      t.textContent = p.label;
      p.el = t;
      const end = points[i + 1] ? points[i + 1].o : m.ticks;
      this.timeline.push({ start: m.startTick + p.o, end: m.startTick + end, el: t });
    });
    // A beat number that falls on a rest right beside a tuplet note: nudge the rest count clear.
    const kept = points.filter((p) => p.el);
    for (let i = 1; i < kept.length; i++) {
      const a = kept[i - 1], b = kept[i];
      const w = (q) => q.el.getComputedTextLength?.() || q.label.length * 7;
      const gap = (w(a) + w(b)) / 2 + 3;
      if (b.x - a.x >= gap) continue;
      if (a.rest && !b.rest) a.x = b.x - gap; else b.x = a.x + gap;
      a.el.setAttribute('x', a.x); b.el.setAttribute('x', b.x);
    }
    // Still crowded (three labels in too little room): a rest count gives way.
    for (let i = 1; i < kept.length; i++) {
      const a = kept[i - 1], b = kept[i];
      if (!a.el.isConnected || !b.el.isConnected) continue;
      const gap = (a.el.getComputedTextLength() + b.el.getComputedTextLength()) / 2 + 2;
      if (b.x - a.x >= gap) continue;
      const loser = b.rest ? b : a.rest ? a : null;
      if (loser) { loser.el.remove(); this.timeline = this.timeline.filter((t) => t.el !== loser.el); }
    }
  }

  /** Buzz strokes: a "z" across the stem, the usual mark for a multiple-bounce stroke. */
  _drawBuzz(b, overlay) {
    for (const o of b.noteObjs) {
      if (o.disp.rest || !o.item.hits.some((h) => h.buzz)) continue;
      try {
        const { topY, baseY } = o.note.getStemExtents();
        const x = o.note.getStemX();
        const t = el('text', { x, y: baseY + (topY - baseY) * 0.42 + 4, class: 'buzz' }, overlay);
        t.textContent = 'z';
      } catch {}
    }
  }

  /** Sticking above the staff, centred on the notehead; flams and drags show the grace hand(s) in small lower case. */
  _drawSticking(m, b, overlay, stickY) {
    const seen = new Map();
    for (const o of b.noteObjs) {
      const it = o.item;
      if (o.disp.rest || !it.sticking) continue;
      if (seen.has(o.offset) && it.voice !== 'hands') continue;
      seen.set(o.offset, { it, x: this._headX(o.note) });
    }
    for (const [offset, { it, x }] of seen) {
      const start = m.startTick + offset;
      const t = el('text', { x, y: stickY, class: it.sticking === 'B' ? 'stick both' : 'stick' }, overlay);
      t.textContent = it.sticking === 'B' ? 'RL' : it.sticking;
      this.timeline.push({ start, end: start + it.ticks, el: t });
      const grace = it.hits.find((h) => h.grace)?.grace;
      if (grace && it.sticking !== 'B') {
        const hand = it.sticking === 'R' ? 'l' : 'r';
        const g = el('text', { x: x - 4.5, y: stickY, class: 'stick grace' }, overlay);
        g.textContent = grace === 'dr' ? hand + hand : hand;
        this.timeline.push({ start, end: start + it.ticks, el: g });
      }
    }
  }

  /** Dynamics (Bravura glyphs, centred under the note) and hairpins that start after and stop before them. */
  _drawDynamics(m, stave, b, overlay, dynY) {
    if (!m.dynamicMarks.length && !m.hairpins.length) return;
    const VF = this.VF;
    const xOf = (voice, idx) => {
      const n = b.itemNote.get(m.voices[voice].items[idx]);
      return n ? this._headX(n) : stave.getNoteStartX();
    };
    const dg = el('g', { class: 'dyn' }, overlay);
    const point = 30;
    const spans = new Map();
    for (const d of m.dynamicMarks) {
      const w = [...d.value].reduce((s, ch) => s + VF.Glyph.getWidth(DYN_GLYPHS[ch], point) + 1, -1);
      let x = Math.max(stave.getX() + 4, xOf(d.voice, d.index) - w / 2);
      spans.set(`${d.voice}:${d.index}`, { x0: x, x1: x + w });
      const ctxShim = this._glyphCtx(dg);
      for (const ch of d.value) {
        const code = DYN_GLYPHS[ch];
        VF.Glyph.renderGlyph(ctxShim, x, dynY + 4, point, code);
        x += VF.Glyph.getWidth(code, point) + 1;
      }
    }
    const barEnd = stave.getX() + stave.getWidth() - 6;
    for (const hp of m.hairpins) {
      const voice = hp.voice || 'hands';
      const n = m.voices[voice].items.length;
      const to = Math.min(hp.to, n - 1);
      let x1 = xOf(voice, hp.from) - 4;
      const atStart = spans.get(`${voice}:${hp.from}`);
      if (atStart) x1 = atStart.x1 + 5;
      let x2 = to + 1 < n ? xOf(voice, to + 1) - 9 : barEnd;
      const atEnd = spans.get(`${voice}:${to + 1}`);
      if (atEnd) x2 = Math.min(x2, atEnd.x0 - 5);
      if (x2 - x1 < 14) x2 = x1 + 14;
      const h = 5.5, yc = dynY;
      const d = hp.type === '>'
        ? `M${x1} ${yc - h} L${x2} ${yc} L${x1} ${yc + h}`
        : `M${x2} ${yc - h} L${x1} ${yc} L${x2} ${yc + h}`;
      el('path', { d, class: 'hairpin' }, dg);
    }
  }

  /** Metronome mark (e.g. ♩ = 88, or ♩. = 54 for compound meters) drawn from Bravura glyphs. */
  _drawTempo(overlay, x, y) {
    const VF = this.VF;
    const tempo = this.model.tempo;
    if (!tempo?.bpm) return;
    const g = el('g', { class: 'tempo' }, overlay);
    const ctx = this._glyphCtx(g);
    const point = 24;
    const head = tempo.unit === 'h' ? 'noteheadHalf' : 'noteheadBlack';
    const hy = y - 3.5;
    VF.Glyph.renderGlyph(ctx, x, hy, point, head);
    const hw = VF.Glyph.getWidth(head, point);
    const sx = x + hw - 0.6;
    el('path', { d: `M${sx} ${hy - 0.8} L${sx} ${hy - 17}`, class: 'tempo-stem' }, g);
    if (tempo.unit === '8') VF.Glyph.renderGlyph(ctx, sx - 0.6, hy - 17, point, 'flag8thUp');
    let tx = x + hw + (tempo.unit === '8' ? 8 : 3);
    if (tempo.unit === 'q.') { VF.Glyph.renderGlyph(ctx, x + hw + 2.5, hy, point, 'augmentationDot'); tx += 6; }
    const t = el('text', { x: tx + 2, y, class: 'tempo-txt' }, g);
    t.textContent = `= ${tempo.bpm}`;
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

  // ---------- Kit hit marks ----------

  /** Color one notehead by how it was played: ok, early, late or miss (null clears it). */
  markHead(noteId, lane, kind) {
    const g = this.heads?.get(`${noteId}|${lane}`);
    if (!g) return;
    g.classList.remove('kj-ok', 'kj-early', 'kj-late', 'kj-miss');
    g._kjArrow?.remove();
    g._kjArrow = null;
    if (kind) g.classList.add(`kj-${kind}`);
    if (kind === 'early' || kind === 'late') {
      // A small arrow beside the head: pointing back for early, forward for late.
      const b = g.getBBox();
      const y = b.y + b.height / 2, x = kind === 'early' ? b.x - 3 : b.x + b.width + 3;
      const d = kind === 'early' ? `M${x} ${y - 3.5}l-5 3.5l5 3.5z` : `M${x} ${y - 3.5}l5 3.5l-5 3.5z`;
      g._kjArrow = el('path', { class: 'kj-arrow', d }, this.svg.querySelector('.overlay'));
    }
  }

  /** A hit the score didn't ask for: a red mark above the staff where it landed. Fades by itself. */
  markExtra(tick) {
    if (!this.svg || tick == null || !this.stops.length) return;
    let i = 0;
    while (i + 1 < this.stops.length && this.stops[i + 1].tick <= tick) i++;
    const a = this.stops[i], b = this.stops[i + 1];
    const x = b && b.measure === a.measure && b.tick > a.tick ? a.x + ((b.x - a.x) * (tick - a.tick)) / (b.tick - a.tick) : a.x;
    const top = a.top ?? this.measureBoxes[a.measure]?.top ?? 0;
    const overlay = this.svg.querySelector('.overlay');
    const m = el('path', { class: 'kj-extra', d: `M${x - 4} ${top + 2}l8 8m0 -8l-8 8` }, overlay);
    setTimeout(() => m.remove(), 2400);
  }

  clearMarks() {
    this.heads?.forEach((g) => { g.classList.remove('kj-ok', 'kj-early', 'kj-late', 'kj-miss'); g._kjArrow = null; });
    this.svg?.querySelectorAll('.kj-extra, .kj-arrow').forEach((e) => e.remove());
  }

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
    if (!st) {
      ph.classList.remove('show');
      this.playline?.classList.remove('show');
      this.barNow?.classList.remove('show');
      this.barIdx = -1;
      return;
    }
    ph.setAttribute('x', st.x - st.w / 2);
    ph.setAttribute('width', st.w);
    ph.setAttribute('y', st.top);
    ph.setAttribute('height', st.bottom - st.top);
    ph.classList.add('show');
    const pl = this.playline;
    pl.setAttribute('x', st.x - 1.25);
    pl.setAttribute('width', 2.5);
    pl.setAttribute('y', st.top);
    pl.setAttribute('height', st.bottom - st.top);
    pl.classList.add('show');
    if (st.measure !== this.barIdx) {
      this.barIdx = st.measure;
      const b = this.measureBoxes[st.measure];
      if (b) {
        Object.entries({ x: b.x + 1, y: b.top, width: Math.max(0, b.width - 2), height: b.bottom - b.top + 4 }).forEach(([k, v]) => this.barNow.setAttribute(k, v));
        this.barNow.classList.add('show');
      }
    }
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
    this.shade?.replaceChildren();
    const overlay = this.svg.querySelector('.overlay');
    this.measureEls.forEach((g, i) => {
      const out = enabled && !all && (i < start || i > end);
      g?.classList.toggle('out', out);
      this.svg.querySelectorAll(`.mnum[data-m="${i}"]`).forEach((n) => n.classList.toggle('sel', enabled && !all && !out));
    });
    if (enabled && !all) {
      for (let i = start; i <= end; i++) {
        const b = this.measureBoxes[i];
        if (!b) continue;
        el('rect', { x: b.x + 1, y: b.top + 2, width: b.width - 2, height: 3, class: 'loopbar' }, overlay);
        el('rect', { x: b.x + 1, y: b.top + 2, width: b.width - 2, height: b.bottom - b.top + 2, class: 'shade' }, this.shade);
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
