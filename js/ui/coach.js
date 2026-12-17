// The coach: one character who talks to the player in speech bubbles (onboarding, the
// Try-it demo, and the first look at a screen's controls). See docs/onboarding.md.
//
// The coach is Bonbon (js/ui/bonbon.js): each line asks for a mood (smile, think, cheer,
// encourage, or any of Bonbon's own: lets-try, tough, sleepy, listening) and she shows
// it. The first time she appears she says who she is; her speaker button reads the lines
// aloud (js/ui/voice.js).
//
//   const v = await coach.say({ text, mood, picture, buttons, skip, dots, place, spot });
//
// resolves with the value of the button pressed, 'skip' for the skip link, or 'cancel'
// when another line replaces it (or hide() is called). place: 'corner' (bottom-left, the
// default) or 'center' (a card in the middle over a dimmed page). spot: an element to
// spotlight; the rest of the page dims and the bubble sits beside it.

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
import { bonbonSVG, moodOf, hello, COACH_NAME } from './bonbon.js';
import { store } from './store.js';
import * as voice from './voice.js';

export { COACH_NAME };

export class Coach {
  constructor() {
    const el = this.el = document.createElement('div');
    el.className = 'coach';
    el.hidden = true;
    el.innerHTML = `
      <div class="coach-scrim"></div>
      <div class="coach-hole" hidden></div>
      <div class="coach-box" role="dialog" aria-live="polite" aria-label="${COACH_NAME}">
        <div class="coach-bubble">
          <div class="cb-pic" hidden></div>
          <p class="cb-text"></p>
          <div class="cb-extra" hidden></div>
          <div class="cb-foot"><span class="cb-dots" aria-hidden="true"></span><div class="cb-btns"></div></div>
        </div>
        <div class="coach-who">
          <span class="coach-av" aria-hidden="true"></span>
          <span class="coach-name">${COACH_NAME}</span>
          <span class="coach-voice"></span>
          <button class="cb-skip text-btn" hidden></button>
        </div>
      </div>`;
    document.body.append(el);
    this.box = el.querySelector('.coach-box');
    this.av = el.querySelector('.coach-av');
    el.addEventListener('mousedown', (e) => { if (e.target.closest('button[data-keepfocus]')) e.preventDefault(); });
    el.addEventListener('click', (e) => {
      const b = e.target.closest('button');
      if (!b || !this.pending) return;
      if (b.classList.contains('cb-skip')) this._done('skip');
      else if (b.dataset.v != null) this._done(b.dataset.v);
    });
    this._key = (e) => {
      if (!this.pending || this.el.hidden) return;
      if (e.key === 'Escape' && this.skipLabel) { e.preventDefault(); e.stopImmediatePropagation(); this._done('skip'); }
    };
    document.addEventListener('keydown', this._key, true);
    this._resize = () => this._place();
    addEventListener('resize', this._resize);
    this.pending = null;
  }

  get open() { return !this.el.hidden; }

  /** Show a line; resolves with the button's value, 'skip', or 'cancel'. */
  say(o) {
    this._done('cancel');
    let { text = '', html = null } = o;
    const intro = !store.get('coachMet'); // her first line says who she is; the speaker tip waits for the next
    if (html != null) html = hello(html); else text = hello(text);
    const { mood = 'smile', picture = null, extra = null, buttons = [{ label: 'Next', value: 'next', primary: true }],
      skip = null, dots = null, place = 'corner', spot = null, keepFocus = false, wide = false } = o;
    const el = this.el;
    this._face(mood);
    el.querySelector('.coach-voice').innerHTML = voice.voiceButton({ hint: !intro });
    el.dataset.place = spot ? 'spot' : place;
    el.classList.toggle('wide', wide || !!picture);
    el.querySelector('.coach-scrim').hidden = place !== 'center' && !spot;
    this.spot = spot;

    const pic = el.querySelector('.cb-pic');
    pic.hidden = !picture;
    if (picture) {
      pic.innerHTML = `<img src="${esc(picture.src)}" alt="${esc(picture.alt || '')}">${picture.caption ? `<span>${esc(picture.caption)}</span>` : ''}`;
      const img = pic.querySelector('img');
      img.onerror = () => { pic.classList.add('no-img'); img.remove(); };
      pic.classList.remove('no-img');
    }
    const ex = el.querySelector('.cb-extra');
    ex.hidden = !extra;
    ex.innerHTML = extra || '';

    const t = el.querySelector('.cb-text');
    clearInterval(this.typing);
    if (html != null) t.innerHTML = html;
    else this._type(t, text);
    voice.line(html ?? text);

    el.querySelector('.cb-dots').innerHTML = dots ? Array.from({ length: dots[1] }, (_, i) => `<i class="${i === dots[0] ? 'on' : i < dots[0] ? 'past' : ''}"></i>`).join('') : '';
    el.querySelector('.cb-btns').innerHTML = buttons.map((b) =>
      `<button class="${b.primary ? 'btn-start' : 'btn-soft'}" data-v="${esc(b.value)}"${keepFocus ? ' data-keepfocus' : ''}>${esc(b.label)}</button>`).join('');
    el.querySelector('.cb-foot').hidden = !buttons.length && !dots;
    const sk = el.querySelector('.cb-skip');
    this.skipLabel = skip;
    sk.hidden = !skip;
    sk.textContent = skip || '';
    if (keepFocus) sk.dataset.keepfocus = ''; else delete sk.dataset.keepfocus;

    el.hidden = false;
    this._place();
    requestAnimationFrame(() => this._place());
    el.classList.remove('in');
    void el.offsetWidth;
    el.classList.add('in');
    if (!keepFocus) (el.querySelector('.cb-btns .btn-start') || el.querySelector('.cb-btns button'))?.focus({ preventScroll: true });
    return new Promise((ok) => (this.pending = ok));
  }

  /** Change the words of the line on show, keeping its buttons and promise. */
  update({ text, mood }) {
    if (mood) this._face(mood);
    if (text != null) { this._type(this.el.querySelector('.cb-text'), text); voice.line(text); }
  }

  /** Bonbon's face for the line: redrawn only when the mood changes (her animations keep going). */
  _face(mood) {
    const m = moodOf(mood);
    if (m === this.mood && this.av.firstChild) return;
    this.mood = m;
    this.av.innerHTML = bonbonSVG(m);
  }

  hide() {
    this._done('cancel');
    voice.cancel(true);
    clearInterval(this.typing);
    this.el.hidden = true;
    this.spot = null;
  }

  _done(v) {
    const ok = this.pending;
    this.pending = null;
    ok?.(v);
  }

  /** Types the line in quickly; at once with reduced motion. */
  _type(node, text) {
    clearInterval(this.typing);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches || text.length < 4) { node.textContent = text; return; }
    const step = Math.max(1, Math.ceil(text.length / 30)); // about half a second whatever the length
    let i = 0;
    node.textContent = '';
    this.typing = setInterval(() => {
      i = Math.min(text.length, i + step);
      node.textContent = text.slice(0, i);
      if (i >= text.length) clearInterval(this.typing);
    }, 16);
  }

  /** With a spotlight: a hole over the element, the bubble above or below it. */
  _place() {
    const hole = this.el.querySelector('.coach-hole');
    const s = this.spot;
    hole.hidden = !s;
    this.box.style.left = this.box.style.top = '';
    if (!s || this.el.hidden) return;
    const r = s.getBoundingClientRect();
    const pad = 6;
    Object.assign(hole.style, { left: `${r.left - pad}px`, top: `${r.top - pad}px`, width: `${r.width + pad * 2}px`, height: `${r.height + pad * 2}px` });
    const vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
    const b = this.box.getBoundingClientRect();
    const left = Math.max(12, Math.min(r.left + r.width / 2 - 40, vw - b.width - 12));
    const below = r.bottom + pad + 14;
    const top = r.top - pad - 14 - b.height >= 12 ? r.top - pad - 14 - b.height : Math.min(below, vh - b.height - 12);
    Object.assign(this.box.style, { left: `${left}px`, top: `${top}px` });
  }
}

let shared = null;
/** The one coach on the page. */
export const coach = () => (shared ||= new Coach());
