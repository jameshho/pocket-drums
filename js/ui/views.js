// Library grid and sidebar rendering.

import { LEVELS, levelOf } from '../core/repo.js';

// Difficulty is 1–10, shown as 10 stars.
export const starText = (d) => String(d);

export function starsHTML(d) {
  let s = '';
  for (let i = 1; i <= 10; i++) s += `<svg class="${i <= d ? 'on' : ''}"><use href="#i-star"/></svg>`;
  return `<span class="stars" role="img" aria-label="${d} of 10 stars">${s}</span>`;
}

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pad = (n) => String(n).padStart(2, '0');

/** Number shown for a pattern: its place in the path, or "My" for a private score. */
export const numText = (p) => (p.mine ? 'My' : pad(p.number));

export function renderSidebar(listEl, chapters, currentId, mine) {
  const groups = mine?.patterns.length ? [mine, ...chapters] : chapters;
  listEl.innerHTML = groups.map((c) => `<div class="side-group${c.mine ? ' is-mine' : ''}"><h3><span class="ch-t">${esc(c.title)}</span><span>${c.mine ? 'This device' : `Ch ${c.number}`}</span></h3>${c.patterns.map((p) => `
      <a class="side-item${p.song ? ' is-song' : ''}" href="#/p/${esc(p.id)}" ${p.id === currentId ? 'aria-current="page"' : ''}>
        <span class="n">${numText(p)}</span><span class="t">${p.song ? '<svg class="note"><use href="#i-note"/></svg>' : ''}${esc(p.title)}</span>
        <span class="lv"><svg><use href="#i-star"/></svg>${starText(p.difficulty)}</span>
      </a>`).join('')}</div>`).join('');
}

export function renderChips(el, active, onPick) {
  const opts = [{ id: 'all', label: 'All' }, { id: 'mine', label: 'My Scores' }, { id: 'songs', label: 'Songs' }, ...LEVELS.map((l) => ({ id: l.name, label: l.name }))];
  el.innerHTML = opts.map((o) => `<button class="chip" role="tab" data-id="${o.id}" aria-selected="${o.id === active}">${o.label}</button>`).join('');
  el.onclick = (e) => {
    const b = e.target.closest('.chip');
    if (b) onPick(b.dataset.id);
  };
  // Fade the edges that have more chips past them, and keep the active chip visible.
  const fade = () => {
    el.classList.toggle('fade-l', el.scrollLeft > 2);
    el.classList.toggle('fade-r', el.scrollLeft + el.clientWidth < el.scrollWidth - 2);
  };
  el.onscroll = fade;
  requestAnimationFrame(() => {
    const sel = el.querySelector('[aria-selected="true"]');
    if (sel && el.scrollWidth > el.clientWidth) {
      const target = sel.offsetLeft - (el.clientWidth - sel.offsetWidth) / 2;
      el.scrollLeft = Math.max(0, target - el.offsetLeft);
    }
    fade();
  });
  if (!el._fadeObs && 'ResizeObserver' in window) { el._fadeObs = new ResizeObserver(fade); el._fadeObs.observe(el); }
}

function cardHTML(p) {
  const full = !!p.song?.sync;
  // The ▶ preview button sits beside the link (not inside it) so tapping it never opens the pattern.
  const listen = p.model ? `<button class="card-listen" type="button" data-preview="${esc(p.id)}" data-title="${esc(p.title)}" aria-pressed="false" aria-label="Listen to ${esc(p.title)}" title="Listen to the first 2 bars"><svg><use href="#i-play"/></svg></button>` : '';
  const song = p.song ? `<div class="song-tag"><svg><use href="#i-note"/></svg><span>${esc(p.song.title)} · ${esc(p.song.artist)}</span></div>` : '';
  return `
    <div class="card-wrap${full ? ' is-full' : ''}${listen ? ' has-listen' : ''}">
    <a class="card${p.song ? ' is-song' : ''}${full ? ' is-full' : ''}${p.mine ? ' is-mine' : ''}" href="#/p/${esc(p.id)}">
      <div class="row"><span class="num">${numText(p)}</span><span class="lvl">${p.mine ? 'Full score' : full ? 'Full song' : p.song ? 'Song' : levelOf(p.difficulty).name}</span></div>
      <h2>${esc(p.title)}</h2>
      ${song || `<div class="style">${esc(p.style)}</div>`}
      <p>${esc(p.description)}</p>
      <div class="foot">${starsHTML(p.difficulty)}<span>${full ? '<b class="pws"><svg><use href="#i-note"/></svg>Play with song</b>' : ''}${p.model ? `${p.model.measures.length} bars · ` : ''}${p.tempo?.bpm ?? ''} BPM</span></div>
    </a>${listen}</div>`;
}

function mineCardHTML(p) {
  return `<div class="mine-card">${cardHTML(p)}<button class="mine-rm" data-remove="${esc(p.id)}" aria-label="Remove ${esc(p.title)} from this device" title="Remove from this device"><svg><use href="#i-trash"/></svg></button></div>`;
}

function mineSection(mine, alwaysShow) {
  if (!mine || (!mine.patterns.length && !alwaysShow)) return '';
  const empty = mine.patterns.length ? '' : '<p class="mine-empty">No scores yet. Import a score file (.json) to keep it here.</p>';
  return `
      <section class="chapter mine">
        <header class="ch-head"><span class="ch-num">Private · on this device</span><h2>${esc(mine.title)}</h2><p>${esc(mine.intro)}</p>
          <button class="mine-import" data-import><svg><use href="#i-plus"/></svg><span>Import score</span></button></header>
        ${empty}<div class="cards">${mine.patterns.map(mineCardHTML).join('')}</div>
      </section>`;
}

/** The Songs tab: one section per song with a full score (the full score first,
 *  then its lessons), then the songs that only have a drill. */
function songsHTML(list) {
  const bySong = new Map();
  for (const p of list) {
    const key = p.song.title;
    if (!bySong.has(key)) bySong.set(key, []);
    bySong.get(key).push(p);
  }
  const groups = [...bySong.values()];
  const full = groups.filter((g) => g.some((p) => p.song.sync));
  const rest = groups.filter((g) => !g.some((p) => p.song.sync)).flat();
  const count = (n) => `${n} lesson${n === 1 ? '' : 's'}`;
  return full.map((g) => {
    const fs = g.filter((p) => p.song.sync), parts = g.filter((p) => !p.song.sync);
    return `
      <section class="chapter song-group">
        <header class="ch-head"><span class="ch-num">${esc(g[0].song.artist)}</span><h2>${esc(g[0].song.title)}</h2><p>Full score${parts.length ? ` and ${count(parts.length)}` : ''}</p></header>
        <div class="cards">${[...fs, ...parts].map(cardHTML).join('')}</div>
      </section>`;
  }).join('') + (rest.length ? `
      <section class="chapter song-group">
        <header class="ch-head"><span class="ch-num">Song drills</span><h2>More songs</h2><p>The hardest part of each song, to play along with the video.</p></header>
        <div class="cards">${rest.map(cardHTML).join('')}</div>
      </section>` : '');
}

/** filter: 'all' (chapters), 'mine', 'songs', or a level name. */
export function renderGrid(el, chapters, filter, mine) {
  const all = chapters.flatMap((c) => c.patterns);
  if (filter === 'mine') {
    el.innerHTML = mineSection(mine, true);
    return;
  }
  if (filter === 'all' || !filter) {
    el.innerHTML = mineSection(mine, false) + chapters.map((c) => `
      <section class="chapter">
        <header class="ch-head"><span class="ch-num">Chapter ${c.number}</span><h2>${esc(c.title)}</h2>${c.intro ? `<p>${esc(c.intro)}</p>` : ''}</header>
        <div class="cards">${c.patterns.map(cardHTML).join('')}</div>
      </section>`).join('');
    return;
  }
  if (filter === 'songs') {
    el.innerHTML = songsHTML(all.filter((p) => p.song));
    return;
  }
  const list = all.filter((p) => levelOf(p.difficulty).name === filter);
  el.innerHTML = `<div class="cards">${list.map(cardHTML).join('')}</div>`;
}
