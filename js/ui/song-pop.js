// The song card on the Drum Hero list: tapping a song opens it over the list with its
// cover, your best result and one big Play button. Speed and sound wait under "Options"
// (most people never change them); Play opens the falling notes and starts at once.

import { store } from './store.js';
import { coverHTML, playStarsHTML, diffHTML } from './views.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const SPEEDS = [1, 0.9, 0.75, 0.5]; // as in play-mode.js
const pct = (r) => `${Math.round(r * 100)}%`;
const ago = (t) => {
  const d = Math.floor((Date.now() - t) / 86400000);
  return d <= 0 ? 'today' : d === 1 ? 'yesterday' : d < 30 ? `${d} days ago` : `on ${new Date(t).toLocaleDateString()}`;
};

export class SongPop {
  /** d: { sync, ekit, play(p), learn(p) } */
  constructor(d) {
    this.d = d;
    this.p = null;
    this.el = document.createElement('div');
    this.el.className = 'song-pop';
    this.el.hidden = true;
    this.el.innerHTML = '<div class="sp-scrim" data-a="close"></div><div class="sp-card" role="dialog" aria-modal="true" aria-labelledby="spTitle"></div>';
    document.body.append(this.el);
    this.card = this.el.querySelector('.sp-card');
    this.el.addEventListener('click', (e) => this._click(e));
    document.addEventListener('keydown', (e) => {
      if (this.el.hidden) return;
      if (e.key === 'Escape') { e.preventDefault(); this.close(); }
      else if (e.key === 'Enter' && !e.target.closest('button')) { e.preventDefault(); this._play(); }
    }, true);
    d.ekit?.midi?.addEventListener('status', () => { if (!this.el.hidden) this._render(); });
  }

  get open() { return !this.el.hidden; }

  show(p) {
    this.p = p;
    this.more = false;
    const o = store.get('playOpts') || {};
    this.opts = { speed: SPEEDS.includes(o.speed) ? o.speed : 1, sound: o.sound || 'song' };
    this._render();
    this.el.hidden = false;
    requestAnimationFrame(() => this.el.classList.add('in'));
    this.card.querySelector('[data-a="play"]')?.focus({ preventScroll: true });
  }

  close() {
    if (this.el.hidden) return;
    this.el.classList.remove('in');
    this.el.hidden = true;
    this.p = null;
  }

  _render() {
    const p = this.p, song = p.songRef, { ekit } = this.d;
    const hasSong = this.d.sync.available(p);
    if (this.opts.sound === 'song' && !hasSong) this.opts.sound = 'drums';
    const best = (store.get('playBest') || {})[p.id];
    const played = (store.get('playRecent') || {})[p.id];
    const title = song ? song.title : p.title;
    const sub = song ? `${song.artist}${song.full === p ? '' : ` · ${p.title}`}` : p.chapterRef ? `${p.chapterRef.number} · ${p.chapterRef.title}` : '';
    const bpm = Math.round(p.model.tempo.bpm * this.opts.speed);
    const bars = p.model.measures.length;
    const chip = (k, v, label, on) => `<button class="chip" data-${k}="${v}" aria-pressed="${on}">${label}</button>`;
    const sounds = [['song', 'Recording'], ['drums', 'App drums'], ['click', 'Click only']].filter(([v]) => v !== 'song' || hasSong);
    const soundName = sounds.find(([v]) => v === this.opts.sound)?.[1];
    const kit = !ekit?.supported ? '<p class="sp-kit">Scoring needs an electronic kit in <b>Chrome or Edge</b>. You can still play along.</p>'
      : ekit.midi.connected ? `<p class="sp-kit ok"><i></i>${esc(ekit.midi.keys ? 'Keyboard as drums' : ekit.midi.names.join(', '))}</p>`
        : '<p class="sp-kit">No kit connected. <button class="text-btn" data-a="connect">Connect kit</button> <button class="text-btn" data-a="keys">Use the keyboard</button></p>';
    const art = song?.cover ? `<img class="sp-glow" src="${esc(song.cover)}" alt="">` : '';
    this.card.innerHTML = `${art}
      <button class="icon-btn sp-x" data-a="close" aria-label="Close"><svg><use href="#i-close"/></svg></button>
      <div class="sp-hero">${song ? coverHTML(song, 'sp-cover') : '<span class="cover is-empty sp-cover" aria-hidden="true"><svg><use href="#i-lanes"/></svg></span>'}
        <div class="sp-t"><span class="sp-kick">${song ? (song.full === p ? 'Full song' : 'Song lesson') : 'Lesson'}</span><h2 id="spTitle">${esc(title)}</h2><p>${esc(sub)}</p>
          <div class="sp-meta">${diffHTML(p.difficulty || song?.difficulty)}<span>${bars} bars · ${bpm} BPM</span></div></div></div>
      <div class="sp-best${best ? '' : ' none'}">${best
        ? `<span class="sp-lbl">High score</span><span class="sp-score">${best.score != null ? best.score.toLocaleString() : `${best.acc}%`}</span>
           <span class="sp-row">${playStarsHTML(best.stars)}${best.score != null ? `<b>${best.acc}%</b>` : ''}${best.combo ? `<span>Combo ${best.combo}</span>` : ''}${best.speed < 1 ? `<span>at ${pct(best.speed)}</span>` : ''}</span>`
        : '<span class="sp-lbl">High score</span><span class="sp-score">—</span><span class="sp-row"><span>Not played yet. Set the first one.</span></span>'}
        ${played ? `<small class="sp-when">Last played ${ago(played)}</small>` : ''}</div>
      <button class="sp-play" data-a="play"><svg><use href="#i-play"/></svg><span>${this.opts.speed < 1 ? `Play at ${pct(this.opts.speed)}` : 'Play'}</span></button>
      ${this.opts.speed < 1 ? `<button class="sp-full" data-a="full">Play at full speed <small>${Math.round(p.model.tempo.bpm)} BPM</small></button>` : ''}
      ${song?.full === p ? '<button class="sp-full sp-learn" data-a="learn"><svg><use href="#i-path"/></svg>Learn it with the coach <small>a piece at a time</small></button>' : ''}
      <button class="sp-opts" data-a="more" aria-expanded="${this.more}"><span>${pct(this.opts.speed)} speed · ${esc(soundName)}</span><svg><use href="#i-next"/></svg></button>
      <div class="sp-more" ${this.more ? '' : 'hidden'}>
        <div class="pc-row"><span>Speed</span><div class="chips">${SPEEDS.map((s) => chip('speed', s, pct(s), s === this.opts.speed)).join('')}</div></div>
        <div class="pc-row"><span>Sound</span><div class="chips">${sounds.map(([v, l]) => chip('sound', v, l, v === this.opts.sound)).join('')}</div></div>
        ${kit}
      </div>`;
  }

  _click(e) {
    const b = e.target.closest('[data-a], [data-speed], [data-sound]');
    if (!b) return;
    if (b.dataset.speed) { this.opts.speed = Number(b.dataset.speed); store.set('playOpts', this.opts); return this._render(); }
    if (b.dataset.sound) { this.opts.sound = b.dataset.sound; store.set('playOpts', this.opts); return this._render(); }
    const a = b.dataset.a;
    if (a === 'close') this.close();
    else if (a === 'more') { this.more = !this.more; this._render(); }
    else if (a === 'play') this._play();
    else if (a === 'full') { this.opts.speed = 1; this._play(); }
    else if (a === 'learn') { const p = this.p; this.close(); this.d.learn(p); }
    else if (a === 'connect') this.d.ekit.midi.connect();
    else if (a === 'keys') this.d.ekit.midi.setKeys(true);
  }

  _play() {
    const p = this.p;
    store.set('playOpts', this.opts);
    this.close();
    this.d.play(p);
  }
}
