// Tooltips for icon-only buttons, and a one-time overlay that labels the transport bar.
//
// A button opts in with data-tip: its text is the tooltip's name (empty means use the
// aria-label, which follows the button's state, e.g. Play/Pause). aria-keyshortcuts gives
// the key shown beside it, data-hint an optional second line. One shared tooltip shows on
// mouse hover, on keyboard focus and on a long press on touch (the press then doesn't click).

import { store } from './store.js';

const KEY_NAMES = { Escape: 'Esc', ArrowLeft: '←', ArrowRight: '→' };
const keysOf = (el) => (el.getAttribute('aria-keyshortcuts') || '').split(/\s+/).filter(Boolean).map((k) => KEY_NAMES[k] || k);
const nameOf = (el) => el.dataset.tip || el.getAttribute('aria-label') || '';
const keysHTML = (keys) => keys.map((k) => `<kbd>${esc(k)}</kbd>`).join('<span class="tip-or">/</span>');
function esc(t) { return String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

const HOVER_MS = 400, LONG_PRESS_MS = 450, TOUCH_HIDE_MS = 1600, M = 8;

export function initTips() {
  const tip = document.createElement('div');
  tip.className = 'tip';
  tip.setAttribute('role', 'tooltip');
  tip.hidden = true;
  document.body.append(tip);

  let target = null, showTimer = 0, hideTimer = 0, lastHidden = 0, swallowClick = null;
  const tipped = (n) => n?.closest?.('[data-tip]');

  function render() {
    const keys = keysOf(target), hint = target.dataset.hint;
    tip.innerHTML = `<span class="tip-row"><span class="tip-name">${esc(nameOf(target))}</span>${keys.length ? `<span class="tip-keys">${keysHTML(keys)}</span>` : ''}</span>`
      + (hint ? `<span class="tip-hint">${esc(hint)}</span>` : '');
  }
  // Above the button (the bar is at the bottom of the screen), below it if there's no room,
  // and kept inside the window; the arrow still points at the button's centre.
  function place() {
    const r = target.getBoundingClientRect();
    const vw = document.documentElement.clientWidth;
    const t = tip.getBoundingClientRect();
    let top = r.top - t.height - 10;
    const below = top < M;
    if (below) top = r.bottom + 10;
    const cx = r.left + r.width / 2;
    const left = Math.max(M, Math.min(cx - t.width / 2, vw - t.width - M));
    tip.classList.toggle('below', below);
    tip.style.left = `${left}px`;
    tip.style.top = `${top}px`;
    tip.style.setProperty('--arrow-x', `${Math.max(12, Math.min(cx - left, t.width - 12))}px`);
  }
  function show(el) {
    clearTimeout(showTimer); clearTimeout(hideTimer);
    if (!el.isConnected || !el.getClientRects().length) return;
    target = el;
    render();
    tip.hidden = false;
    place();
  }
  function hide() {
    clearTimeout(showTimer); clearTimeout(hideTimer);
    if (!tip.hidden) lastHidden = performance.now();
    tip.hidden = true;
    target = null;
  }
  const refresh = () => { if (target && !tip.hidden) { render(); place(); } };

  // Mouse (and pen): after a short pause, or at once when moving along from another tooltip.
  document.addEventListener('pointerover', (e) => {
    if (e.pointerType === 'touch') return;
    const el = tipped(e.target);
    if (!el || el === target) return;
    clearTimeout(showTimer);
    const warm = !tip.hidden || performance.now() - lastHidden < 500;
    if (warm) show(el); else showTimer = setTimeout(() => show(el), HOVER_MS);
  });
  document.addEventListener('pointerout', (e) => {
    if (e.pointerType === 'touch') return;
    const el = tipped(e.target);
    if (!el || el.contains(e.relatedTarget)) return;
    clearTimeout(showTimer);
    if (el === target && document.activeElement !== el) hide();
  });
  // Keyboard focus only: a click also focuses, but then the hover tooltip is enough.
  document.addEventListener('focusin', (e) => {
    const el = tipped(e.target);
    if (el && el.matches(':focus-visible')) show(el);
  });
  document.addEventListener('focusout', (e) => { if (tipped(e.target) === target) hide(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hide(); }, true);
  // The button's own state may change on click (Play becomes Pause).
  document.addEventListener('click', (e) => { if (tipped(e.target) === target) requestAnimationFrame(refresh); });

  // Touch: a long press shows the tooltip for a moment and doesn't press the button.
  let press = null;
  document.addEventListener('pointerdown', (e) => {
    swallowClick = null; // a long press that ended without a click
    if (e.pointerType !== 'touch') return;
    const el = tipped(e.target);
    if (!el) return;
    press = { el, x: e.clientX, y: e.clientY, timer: setTimeout(() => { show(el); swallowClick = el; }, LONG_PRESS_MS) };
  }, { passive: true });
  const endPress = () => {
    if (!press) return;
    clearTimeout(press.timer);
    if (target === press.el) hideTimer = setTimeout(hide, TOUCH_HIDE_MS);
    press = null;
  };
  document.addEventListener('pointermove', (e) => {
    if (press && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 10) { clearTimeout(press.timer); press = null; }
  }, { passive: true });
  document.addEventListener('pointerup', endPress);
  document.addEventListener('pointercancel', endPress);
  document.addEventListener('click', (e) => {
    if (!swallowClick) return;
    const el = swallowClick;
    swallowClick = null;
    if (el.contains(e.target)) { e.preventDefault(); e.stopPropagation(); }
  }, true);
  document.addEventListener('contextmenu', (e) => { if (tipped(e.target)) e.preventDefault(); });

  addEventListener('resize', hide);
  addEventListener('scroll', hide, true);
  return { show, hide, refresh };
}

// ---------------- The bar's help overlay ----------------
// Labels each visible control in place: the page above the bar dims, each control gets a
// ring, and a label sits above it on a short line (stacked in rows where labels would touch).
// Shown once on the first practice screen (remembered as 'barHelpSeen') and from the "?" button.
const ITEMS = [
  ['#loopBtn', 'Loop'],
  ['#restartBtn', 'Restart'],
  ['#playBtn', 'Play / Pause'],
  ['#metroBtn', 'Metronome'],
  ['#moreBtn', 'Metronome, recording and more'],
  ['#kitBtn', 'Electronic kit'],
  ['.t-tempo', 'Tempo', ['−', '+']],
  ['[data-view="score"]', 'Show the score'],
  ['[data-view="kit"]', 'Show the kit'],
  ['[data-view="lanes"]', 'Show the falling notes'],
  ['#focusBtn', 'Focus mode'],
];

export class BarHelp {
  constructor(bar, button) {
    this.bar = bar;
    this.button = button;
    this.el = null;
    button.addEventListener('click', () => this.open());
    this._key = (e) => {
      if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); }
      this.close();
    };
    this._resize = () => this.layout();
    addEventListener('hashchange', () => this.close());
  }

  get isOpen() { return !!this.el; }

  /** The first time only. Returns whether it opened. */
  maybeShowOnce() {
    if (store.get('barHelpSeen') || this.isOpen || !this.bar.getClientRects().length) return false;
    this.open();
    return true;
  }

  open() {
    if (this.el) return;
    store.set('barHelpSeen', true);
    this.restoreFocus = document.activeElement;
    const el = this.el = document.createElement('div');
    el.className = 'bar-help';
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-modal', 'true');
    el.setAttribute('aria-label', 'What the controls do');
    el.tabIndex = -1;
    el.addEventListener('click', () => this.close());
    document.body.append(el);
    this.button.setAttribute('aria-expanded', 'true');
    this.layout();
    document.addEventListener('keydown', this._key, true);
    addEventListener('resize', this._resize);
    el.focus({ preventScroll: true });
    requestAnimationFrame(this._resize); // again once the bar has settled
  }

  close() {
    if (!this.el) return;
    this.el.remove();
    this.el = null;
    this.button.setAttribute('aria-expanded', 'false');
    document.removeEventListener('keydown', this._key, true);
    removeEventListener('resize', this._resize);
    this.restoreFocus?.focus?.({ preventScroll: true });
  }

  layout() {
    const el = this.el;
    if (!el) return;
    const vw = document.documentElement.clientWidth;
    const bar = this.bar.getBoundingClientRect();
    const barTop = bar.top;
    // Everything but the bar dims.
    el.innerHTML = `<div class="bh-hole" style="left:${bar.left}px;top:${bar.top}px;width:${bar.width}px;height:${bar.height}px"></div>`;

    // Shortcuts only where there's likely a keyboard (not on a phone).
    const showKeys = matchMedia('(hover: hover), (pointer: fine)').matches;
    const items = [];
    for (const [sel, name, keyList] of ITEMS) {
      const c = this.bar.querySelector(sel);
      if (!c || !c.getClientRects().length || getComputedStyle(c).visibility === 'hidden') continue;
      const r = c.getBoundingClientRect();
      if (!r.width) continue;
      const keys = !showKeys ? [] : keyList || keysOf(c).filter((k) => k !== 'Esc');
      const ring = document.createElement('div');
      ring.className = 'bh-ring';
      Object.assign(ring.style, { left: `${r.left - 3}px`, top: `${r.top - 3}px`, width: `${r.width + 6}px`, height: `${r.height + 6}px` });
      const label = document.createElement('div');
      label.className = 'bh-label';
      label.innerHTML = `${esc(name)}${keys.length ? ` <span class="tip-keys">${keysHTML(keys)}</span>` : ''}`;
      el.append(ring, label);
      items.push({ r, cx: r.left + r.width / 2, label, w: label.offsetWidth, h: label.offsetHeight });
    }

    // Rows of labels upward from the bar: each label goes in the lowest row with room for it.
    const rows = [];
    const gap = 6, rowH = (items[0]?.h || 26) + 8, base = barTop - 18;
    for (const it of items.sort((a, b) => a.cx - b.cx)) {
      const left = Math.max(M, Math.min(it.cx - it.w / 2, vw - it.w - M));
      let row = rows.findIndex((right) => right + gap <= left);
      if (row < 0) { row = rows.length; rows.push(0); }
      rows[row] = left + it.w;
      const top = base - it.h - row * rowH;
      Object.assign(it.label.style, { left: `${left}px`, top: `${top}px` });
      it.top = top;
    }
    // Each label's line down to its control. On a two-row bar (a phone) a line to the lower
    // row passes behind the controls above it: it breaks off there instead of crossing them.
    for (const it of items) {
      const end = it.r.top - 3;
      const gaps = items.filter((o) => o !== it && o.r.left - 3 <= it.cx && it.cx <= o.r.right + 3 && o.r.bottom <= it.r.top + 1)
        .map((o) => [o.r.top - 6, o.r.bottom + 4]).sort((a, b) => a[0] - b[0]);
      let y = it.top + it.h;
      for (const [a, b] of [...gaps, [end, end]]) {
        if (a > y) {
          const line = document.createElement('div');
          line.className = 'bh-line';
          Object.assign(line.style, { left: `${it.cx}px`, top: `${y}px`, height: `${Math.min(a, end) - y}px` });
          el.append(line);
        }
        y = Math.max(y, b);
      }
    }
    const head = document.createElement('div');
    head.className = 'bh-head';
    head.innerHTML = `<b>The practice controls</b><span>${matchMedia('(hover: hover)').matches ? 'Click anywhere or press Esc to close' : 'Tap anywhere to close'}</span>`;
    Object.assign(head.style, { left: `${bar.left}px`, right: `${vw - bar.right}px` });
    el.append(head);
    head.style.top = `${Math.max(M, base - rows.length * rowH - head.offsetHeight - 10)}px`;
  }
}
