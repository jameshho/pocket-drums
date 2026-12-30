// The phone's own screens (docs/onboarding.md, track/flows): the welcome and its tour, "What
// shall we play?", the pattern sets you swipe through, a song's screen, the end of a song,
// and the sheets that come up from the bottom (the practice screen's three dots).
//
// Everything here is drawn over the app in one layer (#phone). The sets and a song's screen
// have addresses (#/sets, #/sets/<set>, #/song/<id>), so the phone's own back gesture works;
// app.js routes them here. Computers and tablets never see any of it.

import { Transport } from '../audio/transport.js';
import { compilePattern } from '../core/pattern.js';
import { NotationRenderer } from '../notation/renderer.js';
import { SETS, ROUNDS, setOf, nextSet, challengeBpm, slowerBpm, roundsOf, progressOf, saveProgress, clearProgress } from '../core/sets.js';
import { bonbonSVG } from './bonbon.js';
import { coverHTML, diffHTML } from './views.js';
import { store } from './store.js';

/** A phone: narrow, or on its side with no height to spare. css/phone.css uses the same line. */
export const PHONE = '(max-width: 760px), (max-height: 500px) and (max-width: 1000px) and (orientation: landscape)';
const query = matchMedia(PHONE);
export const onPhone = () => query.matches;
export const onPhoneChange = (fn) => query.addEventListener('change', fn);

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const icon = (n) => `<svg class="ph-i" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const pig = (mood, w, full = true) => `<div class="ph-pig" style="--w:${w}px">${bonbonSVG(mood, { full })}</div>`;
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const sizeName = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

export const levelBars = (n) => `<span class="ph-lv" role="img" aria-label="Level ${n} of ${SETS.length}">${SETS.map((_, i) => `<i${i < n ? ' class="y"' : ''}></i>`).join('')}</span>`;
const dots = (n, at, done = []) => `<div class="ph-dots" aria-hidden="true">${Array.from({ length: n }, (_, i) => `<i class="${i === at ? 'y' : done[i] ? 'd' : ''}"></i>`).join('')}</div>`;
/** One big choice: a button, or a link with `href`. */
export const choice = ({ v, href, ic, title, line, on, extra = '' }) => {
  const tag = href ? 'a' : 'button';
  return `<${tag} class="ph-ch${on ? ' on' : ''}" ${href ? `href="${esc(href)}"` : `data-v="${esc(v)}"`}>${ic ? `<span class="ph-ic">${icon(ic)}</span>` : ''}<span class="ph-ct"><b>${esc(title)}</b><small>${esc(line)}</small></span>${extra}</${tag}>`;
};

/** The three pages of the phone's tour. Pictures: images/onboarding/phone-<id>.jpg (tools/tour-shots.mjs). */
const TOUR = [
  { id: 'patterns', bold: 'Swipe for a new pattern.', text: 'Each one is a short challenge. Six of them take about ten minutes.', alt: 'A pattern to play, with the next one beside it' },
  { id: 'songs', bold: 'Play along with real songs.', text: 'The score follows the recording. Slow it down, or loop a part.', alt: 'A song’s score, playing with the recording' },
  { id: 'lessons', bold: 'Learn a piece at a time.', text: 'Short lessons, from your first beat. I’ll be there the whole way.', alt: 'The course, chapter by chapter' },
];

export class Phone {
  /**
   * d: { repo, app, engine, drums, kitReady, navigate(hash), goUp(), songCount,
   *      onPlay(p) and onStop(): the deck started or stopped, favs(), toggleFav(id),
   *      openSong(p, how): 'song' | 'coach' | 'hero' | 'score' }
   */
  constructor(d) {
    this.d = d;
    this.el = document.createElement('div');
    this.el.id = 'phone';
    this.el.className = 'phone';
    this.el.hidden = true;
    document.body.append(this.el);
    this.transport = new Transport(d.engine); // the sets' own: the practice screen's is never touched
    this.transport.stopAtEnd = true;
    this.transport.countInBars = 1;
    this.sheetEl = null;
    this.deck = null;
    this.wait = null; // resolves the screen on show with the button pressed
    this.el.addEventListener('click', (e) => {
      const b = e.target.closest('[data-v]');
      if (b && this.wait) { const w = this.wait; this.wait = null; w(b.dataset.v); }
    });
    document.addEventListener('keydown', (e) => this._key(e), true);
  }

  get open() { return !this.el.hidden; }
  get playing() { return !!this.deck?.playing; }
  /** Stops a set that is playing (a call, the screen locked). */
  stop() { if (this.playing) this.deck.stop(); }
  /** The pattern on show in a set: the practice clock counts it. */
  get piece() { return this.deck?.p || null; }

  /** Puts a screen up. `label` names it for a screen reader. */
  _show(html, label, cls = '') {
    this._leaveDeck();
    this.wait?.('cancel');
    this.wait = null;
    this.closeSheet();
    this.el.className = `phone ${cls}`;
    this.el.removeAttribute('style');
    this.el.innerHTML = html;
    this.el.hidden = false;
    this.el.setAttribute('role', 'dialog');
    this.el.setAttribute('aria-modal', 'true');
    this.el.setAttribute('aria-label', label);
    this.el.scrollTop = 0;
    this.d.app.inert = true;
    this.el.tabIndex = -1;
    this.el.focus({ preventScroll: true });
  }

  /** Like _show, and resolves with the button pressed, or 'cancel' when the screen goes some other way. */
  _ask(html, label, cls) {
    this._show(html, label, cls);
    return new Promise((ok) => (this.wait = ok));
  }

  close() {
    this.closeSheet();
    if (!this.open) return;
    this._leaveDeck();
    this.el.hidden = true;
    this.el.innerHTML = '';
    this.d.app.inert = false;
    const w = this.wait;
    this.wait = null;
    w?.('cancel');
  }

  _leaveDeck() {
    this.deck?.destroy();
    this.deck = null;
  }

  _key(e) {
    if (this.sheetEl) {
      if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); this.closeSheet(); }
      return;
    }
    if (!this.open || !this.deck || e.metaKey || e.ctrlKey || e.altKey) return;
    if (this.deck.key(e)) { e.preventDefault(); e.stopImmediatePropagation(); }
  }

  // ---------------- Welcome, tour, choice ----------------

  /** Resolves 'go', 'skip' or 'cancel'. */
  welcome() {
    return this._ask(`<div class="ph-s c">
      <div class="ph-grow ph-mid">${pig('hello', 230)}</div>
      <h1>Hi, I’m Bonbon!</h1>
      <p class="ph-lead">Welcome to Pocket. Grab some sticks, or just your knees, and let’s play something.</p>
      <div class="ph-foot"><button class="ph-b" data-v="go">Let’s go</button><button class="ph-txt" data-v="skip">Skip the tour</button></div>
    </div>`, 'Welcome to Pocket', 'split');
  }

  /** Three pages to swipe. Resolves 'done', 'skip' or 'cancel'. */
  tour({ then = false } = {}) {
    const n = TOUR.length;
    const answer = this._ask(`<div class="ph-s ph-tour">
      <div class="ph-pages">${TOUR.map((t) => `<section class="ph-page">
        <div class="ph-frame"><img src="images/onboarding/phone-${t.id}.jpg" alt="${esc(t.alt)}" width="390" height="844"></div>
        <div class="ph-row top">${pig('lets-try', 76, false)}<div class="ph-say lf"><b>${esc(t.bold)}</b> ${esc(t.text)}</div></div>
      </section>`).join('')}</div>
      <div class="ph-dotbox">${dots(n, 0)}</div>
      <div class="ph-foot ph-two"><button class="ph-txt" data-v="skip">Skip</button><button class="ph-b2" data-tour>Next</button></div>
    </div>`, 'A quick look at Pocket');
    const pages = this.el.querySelector('.ph-pages'), next = this.el.querySelector('[data-tour]');
    let at = 0;
    const last = then ? 'Let’s play' : 'Done';
    pages.addEventListener('scroll', () => {
      const i = Math.max(0, Math.min(n - 1, Math.round(pages.scrollLeft / pages.clientWidth)));
      if (i === at) return;
      at = i;
      this.el.querySelector('.ph-dotbox').innerHTML = dots(n, i);
      next.textContent = i === n - 1 ? last : 'Next';
    }, { passive: true });
    next.onclick = () => {
      if (at < n - 1) return pages.scrollTo({ left: (at + 1) * pages.clientWidth, behavior: calm() ? 'auto' : 'smooth' });
      const w = this.wait;
      this.wait = null;
      w?.('done');
    };
    return answer;
  }

  /** "What shall we play?" Resolves 'pattern', 'song', 'lesson', 'look' or 'cancel'. */
  choose() {
    return this._ask(`<div class="ph-s">
      <div class="ph-grow ph-mid ph-asks"><div class="ph-say dn">What shall we play?</div>${pig('think', 150)}</div>
      <div class="ph-foot">${choice({ v: 'pattern', ic: 'score', title: 'Play a pattern', line: 'Short, fun challenges. About 10 minutes.', on: true })}
      ${choice({ v: 'song', ic: 'note', title: 'Play a song', line: `${this.d.songCount} real songs, with the recording.` })}
      ${choice({ v: 'lesson', ic: 'path', title: 'Take a lesson', line: 'Step by step, from your first beat.' })}
      <button class="ph-txt" data-v="look">Just look around</button></div>
    </div>`, 'What shall we play?', 'split');
  }

  /** "Take a lesson": how much they've played. Resolves a level of onboarding.js, 'back' or 'cancel'. */
  level() {
    return this._ask(`<div class="ph-s">
      <button class="ph-x" data-v="back" aria-label="Back">${icon('back')}</button>
      <div class="ph-row">${pig('think', 84, false)}<div class="ph-say lf big">How much have you played?</div></div>
      <div>${choice({ v: 'beginner', title: 'Never played', line: 'Start from the first beat.' })}
      ${choice({ v: 'elementary', title: 'A little', line: 'I know a basic rock beat.' })}
      ${choice({ v: 'intermediate', title: 'I play songs', line: 'In a band, or along with music.' })}</div>
      <p class="ph-small c">This only picks where you start. You can go anywhere.</p>
    </div>`, 'How much have you played?');
  }

  // ---------------- Pattern sets ----------------

  /** #/sets: how much of a challenge? */
  showSets() {
    this._show(`<div class="ph-s">
      <button class="ph-x" data-up aria-label="Back">${icon('back')}</button>
      <div class="ph-row">${pig('lets-try', 84, false)}<h1 class="ph-say lf big">How much of a challenge?</h1></div>
      <div>${this.setCards()}</div>
      <p class="ph-small c">6 patterns each · about 10 minutes</p>
    </div>`, 'How much of a challenge?');
    this.el.querySelector('[data-up]').onclick = () => this.d.goUp();
    this.el.querySelectorAll('a[href]').forEach((a) => (a.onclick = (e) => { e.preventDefault(); this.d.navigate(a.getAttribute('href')); }));
  }

  /** The four sets, as links. Also at the top of the Patterns page. */
  setCards() {
    return SETS.map((s, i) => {
      const n = Object.keys(progressOf(s.id).done).length;
      return choice({ href: `#/sets/${s.id}`, title: s.title, line: n ? `${n} of ${s.patterns.length} played. Carry on.` : s.line, extra: levelBars(i + 1), on: !!n });
    }).join('');
  }

  /** #/sets/<id>: swipe through its patterns. False when there is no such set. */
  showDeck(id) {
    const set = setOf(id);
    if (!set) return false;
    this._show('', set.title, 'ph-deckscreen');
    this.deck = new Deck(this, set);
    return true;
  }

  // ---------------- Songs ----------------

  /** #/song/<id>: how do you want to play it? */
  showSong(p) {
    const s = p.songRef;
    const withSong = !!p.song?.sync;
    this._show(`<div class="ph-s ph-song">
      <div class="ph-row"><button class="ph-x" data-up aria-label="Back">${icon('back')}</button><span class="ph-grow"></span>${this._heart(p.id, s.title)}</div>
      <div class="ph-songtop">${coverHTML(s, 'ph-cover')}<h1>${esc(s.title)}</h1><p class="ph-by">${esc(s.artist)}</p>
        <p class="ph-facts">${diffHTML(s.difficulty)}<span>${sizeName(p.model.measures.length, 'bar')} · ${Math.round(s.bpm)} BPM</span></p></div>
      <div class="ph-songgo"><div class="ph-row">${pig('lets-try', 58, false)}<div class="ph-say lf">How do you want to play it?</div></div>
      ${withSong ? choice({ v: 'song', ic: 'play', title: 'Play with the song', line: navigator.onLine === false ? 'Needs the internet, and you’re offline now' : 'The real recording, and the score follows', on: true }) : ''}
      ${choice({ v: 'coach', ic: 'path', title: 'Learn it with Bonbon', line: 'A small piece at a time', on: !withSong })}
      ${choice({ v: 'hero', ic: 'lanes', title: 'Drum Hero', line: 'Falling notes, easy to follow' })}
      <button class="ph-txt" data-v="score">Just the score</button></div>
    </div>`, s.title, 'ph-hassong');
    this._songColor(s);
    this.el.querySelector('[data-up]').onclick = () => this.d.goUp();
    this.wait = (v) => v !== 'cancel' && this.d.openSong(p, v);
  }

  /** The whole song has been played. Resolves 'again', 'part', 'songs', 'home' or 'cancel'. */
  songDone(p, whole) {
    const answer = this._ask(`<div class="ph-s c">
      <div class="ph-grow ph-mid">${pig('cheer', 190)}</div>
      <h1>You played ${esc(p.songRef.title)}!</h1><p class="ph-lead">${whole ? 'The whole song, start to finish.' : 'Right to the end.'}</p>
      <div class="ph-foot"><button class="ph-b" data-v="again">${icon('restart')}Play it again</button>
      <button class="ph-b2" data-v="part">${icon('loop')}Practise a tricky part</button>
      <button class="ph-b2" data-v="songs">${icon('note')}Pick another song</button>
      <button class="ph-txt" data-v="home">Done for now</button></div>
    </div>`, `You played ${p.songRef.title}`, 'ph-hassong split');
    this._songColor(p.songRef);
    return answer;
  }

  _songColor(s) {
    if (!s.color) return this.el.classList.remove('ph-hassong');
    this.el.style.setProperty('--song-d', s.color[0]);
    this.el.style.setProperty('--song-l', s.color[1]);
  }

  /** A heart button that keeps itself up to date. */
  _heart(id, title) {
    const on = this.d.favs().has(id);
    setTimeout(() => this.el.querySelectorAll('[data-heart]').forEach((b) => (b.onclick = () => {
      this.d.toggleFav(b.dataset.heart);
      b.setAttribute('aria-pressed', String(this.d.favs().has(b.dataset.heart)));
    })));
    return `<button class="ph-x ph-heart" data-heart="${esc(id)}" aria-pressed="${on}" aria-label="${esc(title)} in favorites">${icon('heart')}</button>`;
  }

  // ---------------- Sheets ----------------

  /**
   * A sheet from the bottom of the screen. onPick(value, button) runs inside the tap (sound and
   * the microphone need that) and the sheet closes, unless it returns true.
   * Tapping beside it closes it when `easy`.
   */
  sheet(html, label, onPick, { easy = true, onClose } = {}) {
    this.closeSheet();
    const before = document.activeElement;
    const el = this.sheetEl = document.createElement('div');
    el.className = 'ph-sheet';
    el.innerHTML = `<div class="ph-scrim"></div><div class="ph-panel" role="dialog" aria-modal="true" aria-label="${esc(label)}" tabindex="-1">${html}</div>`;
    const wasInert = this.d.app.inert;
    this.d.app.inert = true;
    this.el.inert = true;
    this._sheetDone = () => { this.d.app.inert = wasInert; this.el.inert = false; onClose?.(); before?.focus?.({ preventScroll: true }); };
    el.addEventListener('click', (e) => {
      const b = e.target.closest('[data-v]');
      if (b && !b.disabled) { if (!onPick(b.dataset.v, b) && this.sheetEl === el) this.closeSheet(); } else if (easy && e.target.classList.contains('ph-scrim')) this.closeSheet();
    });
    document.body.append(el);
    el.querySelector('.ph-panel').focus({ preventScroll: true });
    return el;
  }

  closeSheet() {
    if (!this.sheetEl) return;
    this.sheetEl.remove();
    this.sheetEl = null;
    const f = this._sheetDone;
    this._sheetDone = null;
    f?.();
  }

  /** Bonbon asks something in a sheet. buttons: [{ v, label, ic, kind: 'b' | 'b2' | 'txt' }] */
  ask({ mood = 'think', html, buttons, onPick, easy, onClose }) {
    return this.sheet(`<div class="ph-row">${pig(mood, 86, false)}<div class="ph-say lf" role="status">${html}</div></div>
      ${buttons.map((b) => `<button class="ph-${b.kind || 'b2'}" data-v="${esc(b.v)}">${b.ic ? icon(b.ic) : ''}${esc(b.label)}</button>`).join('')}`, 'Bonbon', onPick, { easy, onClose });
  }
}

/** One set: a row of cards to swipe, and four rounds of the one in the middle. */
class Deck {
  constructor(phone, set) {
    this.ph = phone;
    this.d = phone.d;
    this.set = set;
    this.items = set.patterns.map(([id, line]) => ({ p: this.d.repo.patterns.find((x) => x.id === id), line })).filter((x) => x.p?.model);
    const kept = progressOf(set.id);
    this.done = { ...kept.done };
    this.at = Math.min(kept.at || 0, this.items.length - 1);
    this.speed = 'groove';
    this.slow = null; // the tempo after "Slow it down a little", for this card
    this.t = phone.transport;
    this.renderers = [];
    this.starting = false;
    this.token = 0;
    this._draw();
    this._frame = this._frame.bind(this);
    this.raf = requestAnimationFrame(this._frame);
  }

  get p() { return this.items[this.at]?.p; }
  get playing() { return this.starting || this.t.playing; }
  get bpm() { return this.slow ?? (this.speed === 'challenge' ? challengeBpm(this.p.model.tempo.bpm) : this.p.model.tempo.bpm); }

  _draw() {
    const el = this.ph.el, { set, items } = this;
    el.innerHTML = `<header class="ph-dtop"><div class="ph-row"><button class="ph-x" data-a="quit" aria-label="Leave this set">${icon('close')}</button><b class="ph-grow c">${esc(set.title)}</b>${levelBars(SETS.indexOf(set) + 1)}</div><div class="ph-dotbox"></div></header>
      <div class="ph-deck" tabindex="0" aria-label="Patterns, swipe for the next">${items.map(({ p, line }, i) => `<article class="ph-card" data-i="${i}" aria-label="${esc(p.title)}">
        <div class="ph-row"><span class="ph-tag">${esc(p.style)}</span><span class="ph-grow"></span>${this.ph._heart(p.id, p.title)}</div>
        <h2>${esc(p.title)}</h2><p>${esc(line)}</p><div class="sheet"></div></article>`).join('')}</div>
      <div class="ph-ctl">
        <div class="ph-seg" role="radiogroup" aria-label="Speed"><button role="radio" data-a="groove"><b>Groove</b><small></small></button><button role="radio" data-a="challenge"><b>Challenge</b><small></small></button></div>
        <div class="ph-now" role="status"></div>
        <div class="ph-keys"><button class="ph-rnd" data-a="prev" aria-label="Previous pattern">${icon('prev')}</button><button class="ph-big" data-a="play" aria-label="Play">${icon('play')}</button><button class="ph-rnd" data-a="next" aria-label="Next pattern">${icon('next')}</button></div>
      </div><div class="ph-count" aria-hidden="true" hidden></div>`;
    this.row = el.querySelector('.ph-deck');
    el.querySelector('.ph-ctl').addEventListener('click', (e) => this._act(e.target.closest('[data-a]')?.dataset.a));
    el.querySelector('[data-a="quit"]').onclick = () => this.d.goUp();
    this.row.addEventListener('scroll', () => this._scrolled(), { passive: true });
    this.row.addEventListener('click', (e) => { // a neighbour peeking in at the side
      const i = Number(e.target.closest('.ph-card')?.dataset.i);
      if (i >= 0 && i !== this.at && !this.playing) this._go(i);
    });
    // A new width (the phone turned): the scores are drawn again and the same card stays in the middle.
    let w = this.row.clientWidth;
    this.ro = new ResizeObserver(() => {
      if (this.row.clientWidth === w) return;
      w = this.row.clientWidth;
      this.renderers = [];
      this._center(false);
      this._scores();
    });
    this.ro.observe(this.row);
    this._center(false);
    this._refresh();
    document.fonts.ready.then(() => this.ph.deck === this && this._scores());
  }

  _center(smooth = true) {
    const c = this.row.children[this.at];
    this.row.scrollTo({ left: c.offsetLeft - (this.row.clientWidth - c.offsetWidth) / 2, behavior: smooth && !calm() ? 'smooth' : 'instant' });
  }

  _scrolled() {
    if (this.playing) return;
    const mid = this.row.scrollLeft + this.row.clientWidth / 2;
    let best = this.at, gap = Infinity;
    [...this.row.children].forEach((c, i) => {
      const g = Math.abs(c.offsetLeft + c.offsetWidth / 2 - mid);
      if (g < gap) { gap = g; best = i; }
    });
    if (best !== this.at) this._pick(best);
  }

  _pick(i) {
    this.at = i;
    this.slow = null;
    if (Object.keys(this.done).length) this._save();
    this._refresh();
    this._scores();
  }

  _go(i) {
    if (i < 0 || i >= this.items.length) return;
    this._center(); // from wherever a swipe left it
    this._pick(i);
    this._center();
  }

  _save() { saveProgress(this.set.id, { at: this.at, done: this.done }); }

  /** Draws the score of the card in the middle and of the two beside it, once each. */
  _scores() {
    for (const i of [this.at, this.at + 1, this.at - 1]) {
      const card = this.row.children[i];
      if (!card || this.renderers[i]) continue;
      const box = card.querySelector('.sheet'), r = this.renderers[i] = new NotationRenderer(box, this.d.repo.drumMap, {});
      box.textContent = '';
      const cs = getComputedStyle(card);
      const room = card.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - [...card.children].reduce((h, c) => h + (c === box ? 0 : c.offsetHeight + 5), 0) - 16;
      // The biggest notes that show the whole pattern without scrolling.
      for (const size of [1.1, 1, 0.9, 0.8, 0.7]) {
        try { r.render(this.items[i].p.model, { counting: true, sticking: false, size }); } catch (e) { console.error(e); break; }
        if ((box.querySelector('svg')?.getBoundingClientRect().height || 0) <= room) break;
      }
      // Still wider than a small phone's card, or a little too tall for it: shrink it. A pattern
      // too tall even then scrolls, following the bar playing.
      box.style.zoom = '';
      const { width = 0, height = 0 } = box.querySelector('svg')?.getBoundingClientRect() || {};
      const fit = Math.min(1, box.clientWidth / width, Math.max(0.8, room / height));
      if (fit < 0.99) box.style.zoom = fit;
    }
  }

  _refresh() {
    const el = this.ph.el, base = this.p.model.tempo.bpm, on = this.playing;
    el.classList.toggle('is-playing', on);
    el.querySelector('.ph-dotbox').innerHTML = dots(this.items.length, this.at, this.items.map((x) => this.done[x.p.id]))
      + `<span class="ph-sr">Pattern ${this.at + 1} of ${this.items.length}</span>`;
    [...this.row.children].forEach((c, i) => { c.classList.toggle('on', i === this.at); c.inert = i !== this.at && on; });
    for (const [k, bpm] of [['groove', base], ['challenge', challengeBpm(base)]]) {
      const b = el.querySelector(`[data-a="${k}"]`);
      b.setAttribute('aria-checked', String(!this.slow && this.speed === k));
      b.querySelector('small').textContent = `${bpm} BPM`;
    }
    const play = el.querySelector('[data-a="play"]');
    play.innerHTML = icon(on ? 'stop' : 'play');
    play.setAttribute('aria-label', on ? 'Stop' : 'Play');
    el.querySelector('[data-a="prev"]').disabled = this.at === 0;
    el.querySelector('[data-a="next"]').disabled = this.at === this.items.length - 1;
    this.row.classList.toggle('still', on);
    if (!on) { el.querySelector('.ph-count').hidden = true; this.shown = null; }
  }

  _act(a) {
    if (a === 'play') return this.playing ? this.stop() : this.play();
    if (a === 'prev') return this._go(this.at - 1);
    if (a === 'next') return this._go(this.at + 1);
    if (a === 'groove' || a === 'challenge') { this.speed = a; this.slow = null; this._refresh(); }
  }

  key(e) {
    if (e.key === ' ' && e.target.closest?.('button')) return false; // the button in focus
    const a = { ' ': 'play', ArrowLeft: 'prev', ArrowRight: 'next' }[e.key];
    if (e.key === 'Escape') { if (this.playing) this.stop(); else this.d.goUp(); return true; }
    if (!a || (a !== 'play' && this.playing)) return false;
    this._act(a);
    return true;
  }

  /** Four rounds after a one-bar count-in. Call it inside the tap. */
  async play() {
    if (this.playing) return;
    const token = ++this.token, p = this.p;
    this.starting = true;
    this.bar = null;
    this._center();
    this._refresh();
    const unlocked = this.d.engine.unlock().catch(() => {});
    this._say('Getting the drums ready…');
    await Promise.all([unlocked, this.d.kitReady]);
    if (token !== this.token) return;
    this.d.drums.override('preview', true); // heard even with the app's drums switched off
    this.t.setModel(compilePattern(roundsOf(p.json), this.d.repo.drumMap));
    this.t.setTempo(this.bpm);
    await this.t.play();
    if (token !== this.token) return;
    this.starting = false;
    this.began = true;
    this._refresh();
    if (this.t.playing) this.d.onPlay(p); else this.stop();
  }

  stop() {
    this.token++;
    this.starting = false;
    if (this.t.playing) this.t.stop();
    this.renderers[this.at]?.highlight(null);
    this.d.drums.override('preview', null);
    if (this.ph.deck === this) this._refresh();
    this.d.onStop();
  }

  _say(text, bold = '') {
    const key = bold + text;
    if (key === this.shown) return;
    this.shown = key;
    this.ph.el.querySelector('.ph-now').innerHTML = `${bold ? `<b>${esc(bold)}</b>` : ''}<span>${esc(text)}</span>`;
  }

  _frame() {
    this.raf = requestAnimationFrame(this._frame);
    if (!this.t.playing) return;
    const pos = this.t.position();
    if (!this.t.playing) return this._ended();
    const ticks = this.p.model.totalTicks;
    const round = pos.tick == null ? 1 : Math.floor(pos.tick / ticks) + 1;
    const how = this.slow ? 'Slower' : this.speed === 'challenge' ? 'Challenge' : 'Groove';
    this._say(`Round ${round} of ${ROUNDS}`, `${how} · ${this.bpm} BPM`);
    const count = this.ph.el.querySelector('.ph-count');
    count.hidden = !pos.countIn;
    if (pos.countIn && count.textContent !== String(pos.countIn.beat)) count.textContent = pos.countIn.beat;
    const tick = pos.tick == null ? null : pos.tick % ticks;
    this.renderers[this.at]?.highlight(tick);
    this._follow(tick == null ? 0 : this.p.model.measures.findIndex((m) => tick >= m.startTick && tick < m.startTick + m.ticks));
  }

  /** A pattern taller than its card (a small phone): the bar playing stays in view. */
  _follow(bar) {
    if (bar === this.bar) return;
    this.bar = bar;
    const card = this.row.children[this.at], svg = card.querySelector('.sheet svg'), r = this.renderers[this.at]?.measureRect(bar);
    if (!svg || !r || card.scrollHeight <= card.clientHeight + 1) return;
    const top = svg.getBoundingClientRect().top - card.getBoundingClientRect().top + card.scrollTop;
    if (top + r.bottom > card.scrollTop + card.clientHeight || top + r.top < card.scrollTop) card.scrollTo({ top: Math.max(0, top + r.top - 12), behavior: calm() ? 'auto' : 'smooth' });
  }

  /** All four rounds played: how did it feel? */
  _ended() {
    this.stop();
    const p = this.p, last = this.at === this.items.length - 1;
    this.ph.ask({
      mood: 'cheer', html: '<b>Four rounds!</b> How did that feel?', easy: true,
      buttons: [
        { v: 'next', label: last ? 'Nailed it, finish the set' : 'Nailed it, next one', ic: 'check', kind: 'b' },
        { v: 'again', label: 'One more go', ic: 'loop' },
        { v: 'slow', label: 'Slow it down a little' },
      ],
      onPick: (v) => {
        if (v === 'again') { this.ph.closeSheet(); this.play(); return; }
        if (v === 'slow') { this.slow = slowerBpm(this.bpm); this.ph.closeSheet(); this.play(); return; }
        this.done[p.id] = !this.slow && this.speed === 'challenge' ? 'challenge' : this.done[p.id] || 'groove';
        this.ph.closeSheet();
        if (last) return void this.finish();
        this._save();
        this._go(this.at + 1);
        this._save();
      },
    });
  }

  async finish() {
    const { set, ph, d } = this;
    const played = Object.values(this.done), fast = played.filter((x) => x === 'challenge').length;
    const up = nextSet(set);
    clearProgress(set.id);
    const v = await ph._ask(`<div class="ph-s c">
      <div class="ph-grow ph-mid">${pig('cheer', 200)}</div>
      <h1>That’s your set!</h1><p class="ph-lead">${sizeName(played.length, 'pattern')}${fast ? `, ${fast === played.length && fast > 1 ? 'all' : fast} at challenge speed` : ''}.</p>
      ${dots(this.items.length, -1, this.items.map((x) => this.done[x.p.id]))}
      <div class="ph-foot"><button class="ph-b" data-v="${up ? 'up' : 'again'}">${up ? `Try “${esc(up.title)}”` : 'Play this set again'}</button>
      <div class="ph-two"><button class="ph-b2" data-v="song">Play a song</button><button class="ph-b2" data-v="lesson">Take a lesson</button></div>
      <button class="ph-txt" data-v="home">Done for now</button></div>
    </div>`, 'That’s your set', 'split');
    if (v === 'up') d.navigate(`#/sets/${up.id}`);
    else if (v === 'again') ph.showDeck(set.id);
    else if (v === 'song') d.navigate('#/songs');
    else if (v === 'lesson') d.navigate('#/course');
    else if (v === 'home') d.navigate('#/');
  }

  destroy() {
    cancelAnimationFrame(this.raf);
    this.ro.disconnect();
    this.stop();
  }
}
