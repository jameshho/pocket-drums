// Notation legend: explains only the drum symbols and markings that appear in
// the current pattern, each drawn with the same VexFlow engraving as the score.

const SVGNS = 'http://www.w3.org/2000/svg';
const DYN_GLYPHS = { p: 'dynamicPiano', m: 'dynamicMezzo', f: 'dynamicForte' };

function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (parent) parent.appendChild(e);
  return e;
}

/** Collect what the pattern actually uses. */
function usage(model) {
  const u = { codes: new Set(), accent: false, ghost: false, fl: false, dr: false, tuplets: new Set(), dyn: new Set(), cresc: false, dim: false, stick: false, both: false, rest: false };
  for (const m of model.measures) {
    for (const v of ['hands', 'feet']) {
      for (const it of m.voices[v].items) {
        if (it.rest) { u.rest = true; continue; }
        if (it.sticking) u.stick = true;
        if (it.sticking === 'B') u.both = true;
        if (it.tupletNum) u.tuplets.add(it.tupletNum);
        for (const h of it.hits) {
          u.codes.add(h.code);
          if (h.accent) u.accent = true;
          if (h.ghost) u.ghost = true;
          if (h.grace === 'fl') u.fl = true;
          if (h.grace === 'dr') u.dr = true;
        }
      }
    }
    for (const d of m.dynamicMarks) u.dyn.add(d.value);
    for (const h of m.hairpins) { if (h.type === '>') u.dim = true; else u.cresc = true; }
  }
  return u;
}

export function renderLegend(container, model, drumMap, renderer, opts = {}) {
  container.innerHTML = '';
  if (!model) return;
  const VF = window.Vex.Flow;
  const u = usage(model);
  const map = drumMap.instruments;
  const keyOf = (code) => {
    const d = map[code];
    return d.head && d.head !== 'n' ? `${d.key}/${d.head}` : d.key;
  };

  // One entry = a tiny stave with notes built by `build(VF)` plus a caption.
  const entry = (title, text, build, width = 54) => {
    const card = document.createElement('div');
    card.className = 'lg-item';
    const fig = document.createElement('div');
    fig.className = 'lg-fig';
    card.appendChild(fig);
    try {
      const r = new VF.Renderer(fig, VF.Renderer.Backends.SVG);
      const H = 116;
      r.resize(width, H);
      const ctx = r.getContext();
      ctx.setFillStyle('currentColor');
      ctx.setStrokeStyle('currentColor');
      const svg = fig.querySelector('svg');
      svg.setAttribute('viewBox', `0 0 ${width} ${H}`);
      svg.style.width = ''; svg.style.height = '';
      svg.removeAttribute('width'); svg.removeAttribute('height');
      svg.classList.add('score');
      build(VF, ctx, svg, width);
    } catch (e) { console.warn('legend', title, e); }
    const cap = document.createElement('div');
    cap.className = 'lg-cap';
    cap.innerHTML = `<b>${title}</b><span>${text}</span>`;
    card.appendChild(cap);
    container.appendChild(card);
  };

  const staveFor = (VF, ctx, width) => {
    const st = new VF.Stave(0, 30, width, { space_above_staff_ln: 0, space_below_staff_ln: 0, fill_style: 'currentColor' });
    st.setBegBarType(VF.Barline.type.NONE).setEndBarType(VF.Barline.type.NONE);
    st.setContext(ctx);
    const g = ctx.openGroup('staff');
    st.draw();
    ctx.closeGroup();
    g?.classList.add('staff');
    return st;
  };
  const drawNotes = (VF, ctx, st, notes, extra = () => {}) => {
    const voice = new VF.Voice({ num_beats: 4, beat_value: 4 }).setMode(VF.Voice.Mode.SOFT);
    voice.addTickables(notes);
    new VF.Formatter().joinVoices([voice]).format([voice], Math.max(10, st.getWidth() - 22));
    st.setNoteStartX?.(st.getX() + 8);
    voice.draw(ctx, st);
    extra();
  };
  const note = (VF, code, mods = {}) => {
    const d = map[code];
    const up = d.voice !== 'feet';
    const n = new VF.StaveNote({ keys: [keyOf(code)], duration: mods.duration || 'q', stem_direction: up ? 1 : -1, auto_stem: false });
    const pos = up ? VF.Modifier.Position.ABOVE : VF.Modifier.Position.BELOW;
    if (mods.accent) n.addModifier(new VF.Articulation('a>').setPosition(pos), 0);
    if (mods.ghost) { n.addModifier(new VF.Parenthesis(VF.Modifier.Position.LEFT), 0); n.addModifier(new VF.Parenthesis(VF.Modifier.Position.RIGHT), 0); }
    if (d.mark === 'open') n.addModifier(new VF.Articulation('ah').setPosition(VF.Modifier.Position.ABOVE), 0);
    if (d.mark === 'half') n.addModifier(new VF.Annotation('ø').setFont('Inter', 13, 'normal').setVerticalJustification(VF.Annotation.VerticalJustify.TOP), 0);
    if (mods.grace) {
      const count = mods.grace === 'dr' ? 2 : 1;
      const gns = Array.from({ length: count }, () => new VF.GraceNote({ keys: [keyOf(code)], duration: count === 2 ? '16' : '8', slash: count === 1, stem_direction: 1 }));
      const grp = new VF.GraceNoteGroup(gns, count === 2);
      if (count === 2) grp.beamNotes();
      n.addModifier(grp, 0);
    }
    return n;
  };
  const one = (code, mods, width) => (VF, ctx, svg, w) => {
    const st = staveFor(VF, ctx, w);
    drawNotes(VF, ctx, st, [note(VF, code, mods)]);
  };

  // Instruments, top of the staff first.
  const order = ['cr', 'hh', 'hf', 'ho', 'rd', 'rb', 't1', 't2', 's', 'sr', 'sx', 't3', 'k', 'hp'];
  const notes = {
    hh: 'Closed hi-hat, played with a stick.',
    ho: 'Open hi-hat: the “o” means lift the foot so it rings.',
    hf: 'Half-open hi-hat (ø): loosen the foot slightly for a sizzle.',
    hp: 'Hi-hat closed with the foot (x below the staff).',
    sr: 'Rimshot: hit the head and rim together.',
    sx: 'Cross-stick: stick laid across the rim for a click.',
    rb: 'Ride bell: the diamond means play the cup.',
    rd: 'Ride cymbal, on the bow.',
    cr: 'Crash cymbal (x above the staff).',
  };
  for (const code of order.filter((c) => u.codes.has(c)).concat([...u.codes].filter((c) => !order.includes(c)))) {
    const d = map[code];
    if (!d) continue;
    entry(d.name, notes[code] || `${d.voice === 'feet' ? 'Foot' : 'Hand'}: ${d.name.toLowerCase()}.`, one(code, {}));
  }
  if (u.accent) entry('Accent', 'Play this note noticeably louder.', one('s', { accent: true }));
  if (u.ghost) entry('Ghost note', 'Notes in brackets are barely touched — very soft.', one('s', { ghost: true }));
  if (u.fl) entry('Flam', 'A soft grace note just before the main stroke, other hand (sticking lR / rL).', one('s', { grace: 'fl' }), 64);
  if (u.dr) entry('Drag', 'Two soft grace strokes with one hand before the main note (sticking llR).', one('s', { grace: 'dr' }), 70);
  for (const n of [...u.tuplets].sort()) {
    entry({ 3: 'Triplet', 5: 'Quintuplet', 6: 'Sextuplet', 7: 'Septuplet' }[n] || `${n}-tuplet`, `${n} evenly spaced notes in the space normally taken by ${n === 3 ? 2 : n === 6 ? 4 : n === 5 ? 4 : n - 1}.`, (VF, ctx, svg, w) => {
      const st = staveFor(VF, ctx, w);
      const ns = Array.from({ length: n === 6 ? 6 : n }, () => new VF.StaveNote({ keys: ['c/5'], duration: n === 6 || n === 5 ? '16' : '8', stem_direction: 1, auto_stem: false }));
      const beam = new VF.Beam(ns);
      const tup = new VF.Tuplet(ns, { num_notes: n, notes_occupied: n === 3 ? 2 : 4, ratioed: false, bracketed: false });
      drawNotes(VF, ctx, st, ns, () => { beam.setContext(ctx).draw(); tup.setContext(ctx).draw(); });
    }, n >= 5 ? 96 : 76);
  }
  if (u.dyn.size || u.cresc || u.dim) {
    const vals = ['pp', 'p', 'mp', 'mf', 'f', 'ff'].filter((v) => u.dyn.has(v));
    const text = [vals.length ? `${vals.join(', ')} set the volume, from pp (very soft) to ff (very loud).` : '', u.cresc ? 'Opening wedge: get gradually louder.' : '', u.dim ? 'Closing wedge: get gradually softer.' : ''].filter(Boolean).join(' ');
    entry('Dynamics', text, (VF, ctx, svg, w) => {
      const g = el('g', { class: 'dyn' }, svg);
      const shim = renderer._glyphCtx(g);
      let x = 4;
      const first = vals[0] || 'mf';
      for (const ch of first) { VF.Glyph.renderGlyph(shim, x, 62, 30, DYN_GLYPHS[ch]); x += VF.Glyph.getWidth(DYN_GLYPHS[ch], 30) + 1; }
      x += 6;
      if (u.cresc || !u.dim) el('path', { class: 'hairpin', d: `M${w - 4} ${52} L${x} ${58} L${w - 4} ${64}` }, g);
      else el('path', { class: 'hairpin', d: `M${x} ${52} L${w - 4} ${58} L${x} ${64}` }, g);
    }, 86);
  }
  if (u.stick) {
    entry('Sticking', `R = right hand, L = left.${u.both ? ' RL = both together.' : ''}${u.fl || u.dr ? ' Small letters are the grace-note hand.' : ''}`, (VF, ctx, svg) => {
      el('text', { x: 14, y: 58, class: 'stick' }, svg).textContent = 'R';
      el('text', { x: 32, y: 58, class: 'stick' }, svg).textContent = 'L';
      if (u.fl) { el('text', { x: 51, y: 58, class: 'stick grace' }, svg).textContent = 'l'; el('text', { x: 56, y: 58, class: 'stick' }, svg).textContent = 'R'; }
    }, 70);
  }
  if (opts.counting !== false) {
    entry('Counting', 'Say the counts aloud. Grey counts fall on rests — keep counting through them.', (VF, ctx, svg) => {
      [['1', 'count beat', 10], ['e', 'count rest', 26], ['&', 'count', 42], ['a', 'count rest', 58]].forEach(([t, c, x]) => {
        el('text', { x, y: 58, class: c }, svg).textContent = t;
      });
    }, 70);
  }
  if (model.tempo?.unit === 'q.') {
    entry('Tempo ♩.', 'In compound meters the beat is a dotted quarter: three eighth notes per click.', (VF, ctx, svg) => {
      const g = el('g', { class: 'tempo' }, svg);
      const shim = renderer._glyphCtx(g);
      VF.Glyph.renderGlyph(shim, 10, 60, 30, 'noteheadBlack');
      const hw = VF.Glyph.getWidth('noteheadBlack', 30);
      el('path', { class: 'tempo-stem', d: `M${10 + hw - 0.6} 59 L${10 + hw - 0.6} 36` }, g);
      VF.Glyph.renderGlyph(shim, 10 + hw + 3, 60, 30, 'augmentationDot');
    }, 54);
  }
}
