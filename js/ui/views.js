// Library grid and sidebar rendering.

import { LEVELS, levelOf } from '../core/repo.js';

export function starsHTML(n, total = 10) {
  let s = '';
  for (let i = 1; i <= total; i++) s += `<svg class="${i <= n ? 'on' : ''}"><use href="#i-star"/></svg>`;
  return `<span class="stars" aria-label="Difficulty ${n} of ${total}">${s}</span>`;
}

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pad = (n) => String(n).padStart(2, '0');

export function renderSidebar(listEl, patterns, currentId) {
  listEl.innerHTML = LEVELS.map((lv) => {
    const items = patterns.filter((p) => p.difficulty >= lv.min && p.difficulty <= lv.max);
    if (!items.length) return '';
    return `<div class="side-group"><h3><span>${lv.name}</span><span>${lv.min}–${lv.max}</span></h3>${items.map((p) => `
      <a class="side-item" href="#/p/${esc(p.id)}" ${p.id === currentId ? 'aria-current="page"' : ''}>
        <span class="n">${pad(p.number)}</span><span class="t">${esc(p.title)}</span>
        <span class="lv"><svg><use href="#i-star"/></svg>${p.difficulty}</span>
      </a>`).join('')}</div>`;
  }).join('');
}

export function renderChips(el, active, onPick) {
  const opts = [{ id: 'all', label: 'All' }, ...LEVELS.map((l) => ({ id: l.name, label: l.name }))];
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

export function renderGrid(el, patterns, filter) {
  const list = filter === 'all' ? patterns : patterns.filter((p) => levelOf(p.difficulty).name === filter);
  el.innerHTML = list.map((p) => `
    <a class="card" href="#/p/${esc(p.id)}">
      <div class="row"><span class="num">${pad(p.number)}</span><span class="lvl">${levelOf(p.difficulty).name}</span></div>
      <h2>${esc(p.title)}</h2>
      <div class="style">${esc(p.style)}</div>
      <p>${esc(p.description)}</p>
      <div class="foot">${starsHTML(p.difficulty)}<span>${esc(p.timeSignature)} · ${p.tempo?.bpm ?? ''} BPM</span></div>
    </a>`).join('');
}
