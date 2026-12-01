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

export function renderSidebar(listEl, chapters, currentId) {
  listEl.innerHTML = chapters.map((c) => `<div class="side-group"><h3><span class="ch-t">${esc(c.title)}</span><span>Ch ${c.number}</span></h3>${c.patterns.map((p) => `
      <a class="side-item${p.song ? ' is-song' : ''}" href="#/p/${esc(p.id)}" ${p.id === currentId ? 'aria-current="page"' : ''}>
        <span class="n">${pad(p.number)}</span><span class="t">${p.song ? '<svg class="note"><use href="#i-note"/></svg>' : ''}${esc(p.title)}</span>
        <span class="lv"><svg><use href="#i-star"/></svg>${starText(p.difficulty)}</span>
      </a>`).join('')}</div>`).join('');
}

export function renderChips(el, active, onPick) {
  const opts = [{ id: 'all', label: 'All' }, { id: 'songs', label: 'Songs' }, ...LEVELS.map((l) => ({ id: l.name, label: l.name }))];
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
  const song = p.song ? `<div class="song-tag"><svg><use href="#i-note"/></svg><span>${esc(p.song.title)} · ${esc(p.song.artist)}</span></div>` : '';
  return `
    <a class="card${p.song ? ' is-song' : ''}" href="#/p/${esc(p.id)}">
      <div class="row"><span class="num">${pad(p.number)}</span><span class="lvl">${p.song ? 'Song' : levelOf(p.difficulty).name}</span></div>
      <h2>${esc(p.title)}</h2>
      ${song || `<div class="style">${esc(p.style)}</div>`}
      <p>${esc(p.description)}</p>
      <div class="foot">${starsHTML(p.difficulty)}<span>${esc(p.timeSignature)} · ${p.tempo?.bpm ?? ''} BPM</span></div>
    </a>`;
}

/** filter: 'all' (chapters), 'songs', or a level name. */
export function renderGrid(el, chapters, filter) {
  const all = chapters.flatMap((c) => c.patterns);
  if (filter === 'all' || !filter) {
    el.innerHTML = chapters.map((c) => `
      <section class="chapter">
        <header class="ch-head"><span class="ch-num">Chapter ${c.number}</span><h2>${esc(c.title)}</h2>${c.intro ? `<p>${esc(c.intro)}</p>` : ''}</header>
        <div class="cards">${c.patterns.map(cardHTML).join('')}</div>
      </section>`).join('');
    return;
  }
  const list = filter === 'songs' ? all.filter((p) => p.song) : all.filter((p) => levelOf(p.difficulty).name === filter);
  el.innerHTML = `<div class="cards">${list.map(cardHTML).join('')}</div>`;
}
