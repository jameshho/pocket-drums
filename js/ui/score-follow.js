// Keeps the bar playing in view without moving the score more than it has to.
//
// The score stays still while the bar playing can be seen. A loop range that fits on
// screen is shown whole and then never moves. Otherwise the score turns a page when the
// line playing is the last one in view (that line goes to the top, never past the end
// of the loop range), or when the bar playing is out of view. In focus mode the line
// playing is always at the top.
//
// Scrolling by hand pauses all this (playback carries on) until the score has been left
// alone for FOLLOW_RESUME_MS; then it follows again, moving only if the bar playing is out
// of view. "Follow playback" shows while it is paused and resumes it at once.
//
// Positions are kept as a bar plus an offset (an anchor), so a redraw at a new size, a
// hidden score shown again, or a new lesson layout puts the reader back at the same bar.

export const FOLLOW_RESUME_MS = 2500; // ms after the last manual scroll before following again
const PROG_MS = 1200; // a scroll we started stays ours until it arrives or makes no progress for this long
const TOP_PAD = 6; // px kept above a line brought to the top
const BOTTOM_PAD = 8;
const SCROLL_KEYS = new Set(['PageUp', 'PageDown', 'Home', 'End', 'ArrowUp', 'ArrowDown']);

export class ScoreFollow {
  /**
   * wrap: the scrolling element. rows(): the score's lines top to bottom, in px within
   * the scrolling area ({ top, bottom, start, end } with bar indices). button: the Follow
   * playback button. overlays(): elements that may float over the bottom of the score.
   */
  constructor(wrap, { rows, button, overlays = () => [] }) {
    this.wrap = wrap;
    this.rows = rows;
    this.button = button;
    this.overlays = overlays;
    this.suspended = false;
    this.playing = false;
    this.prog = null; // { target, until }: a scroll we started
    this.ignoreUntil = 0; // layout changes (redraws, resizes) move the scroll position too
    this.touching = false;
    this.lastRow = -1; // the line last followed; -1 after a start, jump or resume
    this.saved = { m: 0, delta: 0, h: 1, top: true };
    this.onResume = null;
    this._timer = 0;
    this._bind();
  }

  _bind() {
    const w = this.wrap;
    const userInput = () => { this.prog = null; };
    w.addEventListener('wheel', userInput, { passive: true });
    let ty = 0;
    w.addEventListener('touchstart', (e) => { this.touching = true; ty = e.touches[0]?.clientY ?? 0; }, { passive: true });
    w.addEventListener('touchmove', (e) => { if (Math.abs((e.touches[0]?.clientY ?? ty) - ty) > 8) userInput(); }, { passive: true });
    const up = (e) => { if (!e.touches?.length) this.touching = false; };
    w.addEventListener('touchend', up, { passive: true });
    w.addEventListener('touchcancel', up, { passive: true });
    w.addEventListener('pointerdown', (e) => { if (e.target === w) userInput(); }); // the scrollbar
    document.addEventListener('keydown', (e) => { if (SCROLL_KEYS.has(e.key) && !e.target.matches?.('input, textarea, select')) userInput(); });
    w.addEventListener('scroll', () => this._onScroll(), { passive: true });
    this.button.addEventListener('click', () => this.resume(true));
  }

  _onScroll() {
    const w = this.wrap;
    if (!w.offsetParent || !w.clientHeight) return; // hidden: keep the saved place
    if (this.rows().length) this.saved = this.anchor(); // no lines: being redrawn, which empties it
    if (this.prog) {
      // Ours until it arrives, or stalls (no step for PROG_MS). Scrolling by hand clears it at once.
      const t = performance.now();
      if (Math.abs(w.scrollTop - this.prog.target) < 2 || t > this.prog.until) this.prog = null;
      else this.prog.until = t + PROG_MS;
      return;
    }
    if (!this.touching && performance.now() < this.ignoreUntil) return;
    this.suspend();
  }

  /** The user scrolled: stop following until the score has been left alone for a while. */
  suspend() {
    this.suspended = true;
    clearTimeout(this._timer);
    this._timer = setTimeout(() => this.resume(false), FOLLOW_RESUME_MS);
    this._showButton();
  }

  /** Follow again (now = the button was tapped). onResume brings the bar playing into view if it is out of it. */
  resume(now) {
    clearTimeout(this._timer);
    if (!this.suspended) return;
    this.suspended = false;
    this.lastRow = -1;
    this._showButton();
    // Stopped, there is nothing to follow: the score stays where it was scrolled to.
    if (this.playing) this.onResume?.(now);
  }

  setPlaying(on) {
    if (on && !this.playing) {
      // Pressing play follows again (scrolling while stopped only looked around), and
      // starting never turns a page by itself.
      clearTimeout(this._timer);
      this.suspended = false;
      this.lastRow = -1;
    }
    this.playing = on;
    this._showButton();
  }

  _showButton() { this.button.hidden = !(this.suspended && this.playing); }

  /** Moving the score ourselves: layout changes for a moment, so ignore its scroll events. */
  ignore(ms = 250) { this.ignoreUntil = Math.max(this.ignoreUntil, performance.now() + ms); }

  /** What part of the scrolling area can really be seen, in its own px. */
  view() {
    const w = this.wrap;
    const wr = w.getBoundingClientRect();
    const inner = wr.top + w.clientTop;
    let top = w.scrollTop, bottom = top + w.clientHeight;
    const vv = window.visualViewport;
    if (vv && vv.scale <= 1.01) {
      top += Math.max(0, vv.offsetTop - inner);
      bottom -= Math.max(0, inner + w.clientHeight - (vv.offsetTop + vv.height));
    }
    for (const el of this.overlays()) {
      if (!el || el.hidden || !el.offsetParent) continue;
      const r = el.getBoundingClientRect();
      if (!r.height || r.bottom <= wr.top || r.top >= wr.bottom) continue;
      if (r.top > wr.top + w.clientHeight / 2) bottom = Math.min(bottom, w.scrollTop + r.top - inner - 4);
    }
    return { top, bottom: Math.max(top + 40, bottom) };
  }

  /**
   * The bar `mi` is playing (or was jumped to). opts.loop: { start, end } bars of a loop
   * range, or null; opts.pin: keep its line at the top (focus mode); opts.reveal: only
   * bring it into view if it is out of view; opts.force: even while suspended;
   * opts.smooth: false to go there at once (with pin).
   */
  follow(mi, { loop = null, pin = false, reveal = false, force = false, smooth = true } = {}) {
    if (this.suspended && !force) return;
    const rows = this.rows();
    const k = rows.findIndex((r) => mi >= r.start && mi <= r.end);
    if (k < 0) return;
    const entered = this.lastRow >= 0 && k !== this.lastRow;
    this.lastRow = k;
    const w = this.wrap;
    const v = this.view();
    const topInset = v.top - w.scrollTop, height = v.bottom - v.top;
    const atTop = (y) => y - TOP_PAD - topInset; // scrollTop that puts y at the top of the view
    const atBottom = (y) => y + BOTTOM_PAD - topInset - height; // …or at the bottom
    const row = rows[k];
    const seen = (r) => r.top >= v.top - 1 && r.bottom <= v.bottom + 1;
    if (pin) return this.scrollTo(atTop(row.top), smooth);
    let first = 0, last = rows.length - 1, fits = false;
    if (loop) {
      const f = rows.findIndex((r) => loop.start <= r.end), l = rows.findLastIndex((r) => loop.end >= r.start);
      if (f >= 0 && l >= 0 && k >= f && k <= l) {
        first = f; last = l;
        fits = rows[last].bottom - rows[first].top + TOP_PAD + BOTTOM_PAD <= height;
      }
    }
    // Stay put while the line playing is in view, unless playback has just reached the
    // last line in view and more of the range follows (then turn the page).
    if (seen(row) && (reveal || !entered || k >= last || seen(rows[k + 1]))) return;
    if (fits) {
      // The whole range fits: show all of it, by the shortest move. It then stays put.
      return this.scrollTo(rows[first].top - TOP_PAD < v.top ? atTop(rows[first].top) : atBottom(rows[last].bottom));
    }
    // The line playing goes to the top, but the score never scrolls past the range's last line.
    this.scrollTo(Math.min(atTop(row.top), atBottom(rows[last].bottom)));
  }

  scrollTo(top, smooth = true) {
    const w = this.wrap;
    top = Math.round(Math.max(0, Math.min(top, w.scrollHeight - w.clientHeight)));
    if (this.prog && Math.abs(this.prog.target - top) < 2) return; // already on its way there
    if (Math.abs(w.scrollTop - top) < 2) return;
    this.prog = { target: top, until: performance.now() + PROG_MS };
    // Far away, sliding past line after line takes seconds: go straight there.
    const near = Math.abs(w.scrollTop - top) < 2 * w.clientHeight;
    w.scrollTo({ top, behavior: smooth && near ? 'smooth' : 'instant' });
  }

  /** Where the reader is: the first line in view, as a bar and an offset into its line. */
  anchor() {
    const w = this.wrap;
    const rows = this.rows();
    if (!rows.length || w.scrollTop <= 1) return { m: 0, delta: 0, h: 1, top: true };
    const r = rows.find((x) => x.bottom > w.scrollTop) || rows[rows.length - 1];
    return { m: r.start, delta: w.scrollTop - r.top, h: r.bottom - r.top, top: false };
  }

  /** Put the reader back at an anchor (after a redraw, or when the score is shown again). */
  restore(a = this.saved) {
    const w = this.wrap;
    if (!a || !w.clientHeight) return;
    let top = 0;
    if (!a.top) {
      const r = this.rows().find((x) => a.m >= x.start && a.m <= x.end);
      if (!r) return;
      top = r.top + a.delta * ((r.bottom - r.top) / (a.h || 1));
    }
    top = Math.round(Math.max(0, Math.min(top, w.scrollHeight - w.clientHeight)));
    this.saved = a;
    if (Math.abs(w.scrollTop - top) < 2) return;
    this.ignore();
    this.prog = { target: top, until: performance.now() + PROG_MS };
    w.scrollTo({ top, behavior: 'instant' });
  }

  /** Hiding the score puts its scroll position back to 0: shown again, go back to the saved place. */
  shown() { if (!this.prog && this.wrap.scrollTop <= 1) this.restore(); }

  /** A different lesson: start at the top, following. */
  reset() {
    clearTimeout(this._timer);
    this.suspended = false;
    this.lastRow = -1;
    this.prog = null;
    this._showButton();
    this.saved = { m: 0, delta: 0, h: 1, top: true };
    this.ignore();
    this.wrap.scrollTop = 0;
  }
}
