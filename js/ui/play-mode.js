// Drum Hero's game screen (#/play/<id>): a song or lesson played on an electronic
// kit with only the falling notes on show. Before a run: speed and sound. During it:
// a slim bar with the progress, Pause, Restart and Quit, and the feedback the lanes
// view draws (see visual/lanes-view.js). After it: stars, accuracy, the counts, and
// the hardest bars, each a button that loops those bars right here (a small panel
// over the lanes: speed, the app's drums on or off, each pass's score), with
// Play again one tap away.

import { store } from './store.js';
import { summarize, GOOD } from '../input/judge.js';
import { LANE_NAME, KEY_HELP } from '../input/midi-kit.js';
import { LANE_AHEAD } from '../visual/lanes-view.js';
import { coverHTML, playStarsHTML } from './views.js';
import { coach } from './coach.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const SPEEDS = [1, 0.9, 0.75, 0.5];
const pct = (r) => `${Math.round(r * 100)}%`;

/** Stars for an accuracy (0–100). */
export const starsFor = (acc) => (acc >= 95 ? 3 : acc >= 85 ? 2 : acc >= 70 ? 1 : 0);

export class PlayMode {
  /**
   * d: { app, transport, sync, ekit, isPlaying(), restoreView(), restoreTempo(),
   *      choose(), practise(p, startBar, endBar), calibrate(), learn(p), learnSpot(p, spots, run), kitChanged() }
   */
  constructor(d) {
    this.d = d;
    this.p = null;
    this.state = null; // 'setup' | 'running' | 'paused' | 'results'
    this.notes = [];
    this.extras = [];
    this.guide = null; // a guided run (onboarding's Try it): see ui/onboarding.js
    const { transport: t, sync, ekit } = d;

    ekit.judge.addEventListener('mark', (e) => {
      if (this.state !== 'running' && this.state !== 'paused') return;
      (e.detail.kind === 'extra' ? this.extras : this.notes).push(e.detail);
    });
    t.addEventListener('ended', () => { if (this.state === 'running') this.finish(); });
    ekit.judge.addEventListener('report', (e) => {
      if (this.state !== 'practice' || !e.detail.total) return;
      this.pr.scores.push(e.detail.score);
      this._renderPractice();
    });
    // The recording becomes ready (its speeds are known then) without a state change.
    for (const ev of ['state', 'rate']) sync.addEventListener(ev, () => { if (this.state === 'setup') this._renderSetup(); });
    ekit.midi?.addEventListener('status', () => {
      if (this.state === 'setup') this._renderSetup();
      d.kitChanged();
    });

    $('playQuit').onclick = () => this.quit();
    $('playPause').onclick = () => (this.state === 'running' ? this.pause() : this.state === 'paused' ? this.resume() : this.state === 'practice' ? this._togglePractice() : null);
    $('playRestart').onclick = () => {
      if (this.state === 'practice') this._practise(this.pr.a, this.pr.z);
      else if (this.state === 'running' || this.state === 'paused' || this.state === 'results') this.start();
    };
    $('playBack').onclick = () => this.back();
    $('playCard').addEventListener('click', (e) => this._onCard(e));
    // Tapping the progress bar during a run jumps to that bar.
    document.querySelector('#playTop .play-track').addEventListener('click', (e) => {
      if (this.state !== 'running' && this.state !== 'paused') return;
      const r = e.currentTarget.getBoundingClientRect();
      const m = this.p.model;
      const tick = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * m.totalTicks;
      const bar = m.measures.findLast((x) => tick >= x.startTick) || m.measures[0];
      this.jumpTo(bar.index);
    });
  }

  get on() { return !!this.p; }

  // ---------- In and out ----------

  enter(p) {
    if (this.p === p) return;
    if (this.p) this.exit();
    const { transport: t, sync, app } = this.d;
    this.p = p;
    this.auto = this.autostart && !this.guide; // Play on the song's card: no setup card, straight in
    this.autostart = false;
    this.saved = { metronome: t.metronome, loop: { ...t.loop } };
    t.setLoop({ enabled: false });
    this.hasSong = sync.available(p);
    const o = store.get('playOpts') || {};
    this.opts = { speed: SPEEDS.includes(o.speed) ? o.speed : 1, sound: o.sound || 'song' };
    if (this.guide) this.opts = this.guide.opts(p); // not stored
    if (this.opts.sound === 'song' && !this.hasSong) this.opts.sound = 'drums';
    app.classList.add('in-play');
    // The coach is its own mode: the score beside the falling notes, the bars being learned shaded.
    app.classList.toggle('in-coach', !!this.guide?.coach);
    $('stage').dataset.view = this.guide?.coach ? 'score lanes' : 'kit lanes'; // not stored: the lesson keeps its own view
    if (this.guide?.coach) this.d.showScore?.();
    $('playTop').hidden = false;
    $('playTitle').textContent = p.songRef ? p.songRef.title : p.title;
    $('playSub').textContent = p.songRef ? `${p.songRef.artist}${p.songRef.full === p ? '' : ` · ${p.title}`}` : p.chapterRef ? `${p.chapterRef.number} · ${p.chapterRef.title}` : '';
    $('playCover').innerHTML = p.songRef ? coverHTML(p.songRef, 'sm') : '';
    $('playCover').hidden = !p.songRef;
    document.title = `${$('playTitle').textContent} · ${this.guide?.coach ? (p.songRef?.full === p ? 'Song coach' : 'Coach') : 'Drum Hero'} — Pocket`;
    this._setup();
    // Back from the coach's "Practise with the coach": the results card as it was left.
    const kept = this.showKept && this.kept?.id === p.id ? this.kept : null;
    this.showKept = false;
    if (kept && !this.guide) {
      this.opts.speed = kept.speed;
      this.notes = kept.notes;
      this.extras = kept.extras;
      this.spots = kept.spots;
      this.state = 'results';
      const card = $('playCard');
      card.className = 'play-card is-results';
      card.innerHTML = kept.html;
      card.hidden = false;
      this._renderTop();
    }
    this.guide?.entered(this, p);
  }

  exit() {
    if (!this.p) return;
    const { transport: t, sync, ekit, app } = this.d;
    this.state = null;
    this._halt();
    this.pr = null;
    sync.drumsOverride = null;
    sync.disable();
    t.metronome = this.saved.metronome;
    t.setLoop(this.saved.loop);
    ekit.setPlay(null);
    app.classList.remove('in-play', 'in-coach');
    $('playTop').hidden = true;
    $('playCard').hidden = true;
    this.p = null;
    this.d.restoreView();
    this.d.restoreTempo();
    this.guide?.left(this);
  }

  quit() { if (this.guide?.leave) this.guide.leave(); else this.d.choose(); }

  // ---------- Before a run ----------

  _setup() {
    this._halt();
    this.state = 'setup';
    this._applySound();
    this._renderSetup();
  }

  _speeds() {
    // The recording plays only at the speeds the video player offers.
    return this.opts.sound === 'song' ? SPEEDS.filter((s) => this.d.sync.rates.includes(s)) : SPEEDS;
  }

  _renderSetup() {
    if (this.guide?.renderSetup?.(this)) return;
    const p = this.p, { sync, ekit } = this.d;
    if (!this._speeds().includes(this.opts.speed)) this.opts.speed = 1;
    if (this.auto) {
      if (this.opts.sound !== 'song' || sync.ready) { this.auto = false; requestAnimationFrame(() => { if (this.state === 'setup' && this.p === p) this.start(); }); return; }
      $('playCard').innerHTML = `<div class="pc-load"><span class="pc-spin"></span><p>Loading the recording…</p><button class="text-btn" data-a="choose">Cancel</button></div>`;
      $('playCard').className = 'play-card is-loading';
      $('playCard').hidden = false;
      this._renderTop();
      return;
    }
    const chip = (k, v, label, on) => `<button class="chip" data-${k}="${v}" aria-pressed="${on}">${label}</button>`;
    const sounds = [['song', 'Recording'], ['drums', 'App drums'], ['click', 'Click only']].filter(([v]) => v !== 'song' || this.hasSong);
    const best = (store.get('playBest') || {})[p.id];
    const loading = this.opts.sound === 'song' && !sync.ready;
    const kit = !ekit.supported ? '<p class="pc-kit">Scoring needs an electronic kit in <b>Chrome or Edge</b>. You can still play along.</p>'
      : ekit.midi.connected ? `<p class="pc-kit ok">${esc(ekit.midi.names.join(', '))} connected${ekit.midi.calibrated ? '' : ' · hits feel early or late?'} <button class="text-btn" data-a="calibrate">Calibrate timing</button>${ekit.midi.keys ? ` <button class="text-btn" data-a="keys">Stop using keys</button></p><p class="pc-kit">${KEY_HELP}` : ''}</p>`
        : '<p class="pc-kit">No kit connected, so nothing will be scored. <button class="text-btn" data-a="connect">Connect kit</button> <button class="text-btn" data-a="keys">Use the keyboard</button></p>';
    const bpm = Math.round((this.opts.sound === 'song' ? sync.songBpm || p.model.tempo.bpm : p.model.tempo.bpm) * this.opts.speed);
    $('playCard').innerHTML = `
      <div class="pc-head">${p.songRef ? coverHTML(p.songRef) : ''}<div><h2>${esc($('playTitle').textContent)}</h2><p>${esc($('playSub').textContent)}</p>
        ${best ? `<p class="pc-best">${playStarsHTML(best.stars)} Best ${best.acc}%${best.speed < 1 ? ` at ${pct(best.speed)} speed` : ''}</p>` : ''}</div></div>
      <div class="pc-row"><span>Speed<small>${bpm} BPM</small></span><div class="chips">${this._speeds().map((s) => chip('speed', s, pct(s), s === this.opts.speed)).join('')}</div></div>
      <div class="pc-row"><span>Sound</span><div class="chips">${sounds.map(([v, l]) => chip('sound', v, l, v === this.opts.sound)).join('')}</div></div>
      ${kit}
      <div class="pc-actions">${p.songRef?.full === p ? '<button class="text-btn pc-learn" data-a="learn">Learn it with the coach</button>' : ''}<button class="btn-start" data-a="start" ${loading ? 'disabled' : ''}>${loading ? 'Loading the recording…' : 'Start'}</button></div>`;
    $('playCard').className = 'play-card is-setup';
    $('playCard').hidden = false;
    this._renderTop();
  }

  /** Puts the chosen sound in place: the recording (loaded now so Start is quick), the app's drums, or a click. */
  _applySound() {
    const { sync, transport: t, ekit } = this.d;
    const s = this.opts.sound;
    if (s === 'song') {
      sync.drumsOverride = false; // you are the drummer
      sync.enable();
      sync._applyDrums?.();
    } else {
      sync.drumsOverride = null;
      sync.disable();
    }
    t.metronome = s === 'click'; // the score page's metronome doesn't follow you in here
    ekit.setPlay({ mute: s !== 'drums' });
  }

  _onCard(e) {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.pspeed) {
      this.pr.speed = Number(b.dataset.pspeed);
      this.d.transport.setTempo(this.p.model.tempo.bpm * this.pr.speed);
      this._renderPractice();
    } else if (b.dataset.phear) {
      this.pr.hear = !this.pr.hear;
      this.d.ekit.play.mute = !this.pr.hear;
      this.d.ekit._applyMute();
      this._renderPractice();
    } else if (b.dataset.speed) {
      this.opts.speed = Number(b.dataset.speed);
      if (!this.guide) store.set('playOpts', this.opts);
      if (this.state === 'paused') this.start(); // Pause offers a restart at another speed
      else this._renderSetup();
    } else if (b.dataset.sound) {
      this.opts.sound = b.dataset.sound;
      if (!this.guide) store.set('playOpts', this.opts);
      this._applySound();
      this._renderSetup();
    } else if (b.dataset.bars) {
      const [a, z] = b.dataset.bars.split('-').map(Number);
      this.resultsHTML = $('playCard').innerHTML;
      this._practise(a, z);
    } else {
      const a = b.dataset.a;
      if (a === 'connect') this.d.ekit.midi.connect();
      else if (a === 'keys') this.d.ekit.midi.setKeys(!this.d.ekit.midi.keys);
      else if (a === 'start' || a === 'again') this.start();
      else if (a === 'full') { this.opts.speed = 1; store.set('playOpts', this.opts); this.start(); }
      else if (a === 'resume') this.resume();
      else if (a === 'rewind') this.back();
      else if (a === 'calibrate') this.d.calibrate();
      else if (a === 'learn') this.d.learn(this.p);
      else if (a === 'coach') this._toCoach();
      else if (a === 'back') this._backToResults();
      else if (a === 'ptoggle') this._togglePractice();
      else if (a === 'setup') this._setup();
      else if (a === 'choose') this.quit();
    }
  }

  // ---------- A run ----------

  start() {
    const { transport: t, sync, ekit } = this.d;
    this._halt();
    this.pr = null;
    t.setLoop({ enabled: false });
    this.notes = [];
    this.extras = [];
    this._applySound();
    ekit.setPlay({ mute: this.opts.sound !== 'drums' }); // also clears the running totals
    this.state = 'running';
    this.lastTick = 0;
    this.startedAt = performance.now();
    $('playCard').hidden = true;
    if (this.opts.sound === 'song') {
      if (sync.rates.includes(this.opts.speed)) sync.applyRate(this.opts.speed);
      sync.restart();
      sync.play();
    } else {
      t.setTempo(this.p.model.tempo.bpm * this.opts.speed);
      t.play({ from: 0, countIn: this._countIn(0) });
    }
    this._renderTop();
    this.guide?.started(this);
  }

  /**
   * Carry on from bar `b`. Jumping ahead counts the notes skipped as missed; going
   * back drops what was scored from `b` on, so it's played and counted again.
   */
  jumpTo(b) {
    const { transport: t, sync, ekit } = this.d;
    const m = this.p.model, judge = ekit.judge;
    const from = m.measures[b].startTick;
    this.lastTick = from;
    if (this.state === 'paused') { this.state = 'running'; $('playCard').hidden = true; }
    this.startedAt = performance.now();
    if (sync.active) sync.seek(from); // stops the drums (the notes in flight are judged), then waits for the recording
    else { t.stop(); t.play({ from, countIn: this._countIn(from) }); }
    this.notes = this.notes.filter((x) => x.measure < b);
    this.extras = this.extras.filter((x) => x.measure < b);
    const have = new Set(this.notes.map((x) => x.noteId));
    for (const e of m.events) {
      const measure = judge.measureOf.get(e.noteId) ?? 0;
      if (measure >= b || e.grace || have.has(e.noteId)) continue;
      const lane = judge._lane(e.code);
      if (!lane || (judge.kitLanes && !judge.kitLanes.has(lane))) continue;
      have.add(e.noteId);
      this.notes.push({ kind: 'miss', lane, noteId: e.noteId, tick: e.tick, measure, err: 0 });
    }
    judge.restat([...this.notes, ...this.extras].sort((x, y) => (x.tick ?? 0) - (y.tick ?? 0)));
    this.lastBar = -1;
    this._renderTop();
  }

  /**
   * Back about `sec` seconds, to the start of that bar, with a count-in. What was
   * scored from there on is dropped and played again. Works while paused too.
   */
  back(sec = 15) {
    if (this.state !== 'running' && this.state !== 'paused') return;
    const m = this.p.model, t = this.d.transport;
    const now = this.lastTick ?? 0;
    const tick = Math.max(0, now - sec / t.secPerTick);
    const bar = m.measures.findLast((x) => tick >= x.startTick) || m.measures[0];
    this.jumpTo(bar.index);
    const w = document.querySelector('#lanesWrap');
    w.querySelector('.play-back-toast')?.remove();
    w.insertAdjacentHTML('beforeend', `<div class="play-back-toast">Back to bar ${bar.number ?? bar.index + 1}</div>`);
    setTimeout(() => w.querySelector('.play-back-toast')?.remove(), 1500);
  }

  /** Count-in bars: at least one, and long enough for the first notes to fall from the top of the lanes. */
  _countIn(tick) {
    const t = this.d.transport;
    const m = this.p.model.measures.find((x) => tick >= x.startTick && tick < x.startTick + x.ticks) || this.p.model.measures[0];
    return Math.max(1, t.countInBars, Math.ceil(LANE_AHEAD / (m.ticks * t.secPerTick)));
  }

  pause() {
    const { transport: t, sync } = this.d;
    if (this.state !== 'running') return;
    this.state = 'paused';
    if (sync.active) sync.pause(); else t.pause();
    const chip = (v) => `<button class="chip" data-speed="${v}" aria-pressed="${v === this.opts.speed}">${pct(v)}</button>`;
    $('playCard').innerHTML = `<h2>Paused</h2>
      <div class="pc-restart"><span>Restart at</span><div class="chips">${this._speeds().map(chip).join('')}</div></div>
      <div class="pc-actions">
      <button class="text-btn" data-a="choose">Quit</button><button class="text-btn" data-a="setup">Change sound</button><button class="text-btn" data-a="again">Restart</button>
      <button class="text-btn" data-a="rewind">Back 15 s</button><button class="btn-start" data-a="resume">Resume</button></div>`;
    $('playCard').className = 'play-card is-paused';
    $('playCard').hidden = false;
    this._renderTop();
  }

  resume() {
    const { transport: t, sync } = this.d;
    if (this.state !== 'paused') return;
    this.state = 'running';
    this.startedAt = performance.now();
    $('playCard').hidden = true;
    if (sync.active) sync.play(); else t.play({ countIn: this._countIn(t.pausedPos ?? 0) });
    this._renderTop();
  }

  // ---------- Practising bars from the results ----------

  /** Loops bars a–z under a small panel, scoring each pass; the results stay a tap away. wait: set it up, don't play yet. */
  _practise(a, z, { wait = false } = {}) {
    const { transport: t, sync, ekit } = this.d;
    const m = this.p.model;
    this._halt();
    const keep = this.pr && this.pr.a === a && this.pr.z === z ? this.pr : null;
    this.pr = { a, z, speed: keep?.speed ?? this.opts.speed, hear: keep?.hear ?? true, scores: [] };
    this.state = 'practice';
    sync.drumsOverride = null;
    sync.disable(); // the app's own drums, at any speed
    t.metronome = true;
    ekit.setPlay({ mute: !this.pr.hear });
    t.setLoop({ enabled: true, start: a, end: z });
    t.setTempo(m.tempo.bpm * this.pr.speed);
    const from = m.measures[a].startTick;
    const shown = () => { if (this.state === 'practice') { this._renderPractice(); this._renderTop(); } };
    shown();
    if (!wait) t.play({ from, countIn: this._countIn(from) }).then(shown);
  }

  _renderPractice() {
    if (this.guide?.renderPractice?.(this)) return;
    const pr = this.pr, m = this.p.model;
    const num = (i) => m.measures[i]?.number ?? i + 1;
    const label = pr.a === pr.z ? `bar ${num(pr.a)}` : `bars ${num(pr.a)}–${num(pr.z)}`;
    const playing = this.d.transport.playing;
    const scores = pr.scores.slice(-4).map((x, i, all) => `<b class="${i === all.length - 1 ? 'last' : ''}">${x}%</b>`).join('');
    const card = $('playCard');
    card.className = 'play-card is-practice';
    card.innerHTML = `
      <div class="pp-head"><span>Practising ${label}</span><button class="icon-btn" data-a="ptoggle" aria-label="${playing ? 'Pause' : 'Play'}"><svg><use href="#i-${playing ? 'pause' : 'play'}"/></svg></button></div>
      <p class="pp-scores">${scores ? `Each time through: ${scores}` : 'It loops until you go back. Each time through is scored.'}</p>
      <div class="chips">${SPEEDS.map((v) => `<button class="chip" data-pspeed="${v}" aria-pressed="${v === pr.speed}">${pct(v)}</button>`).join('')}</div>
      <div class="chips"><button class="chip" data-phear="1" aria-pressed="${pr.hear}">Hear the drums</button></div>
      <div class="pc-actions"><button class="text-btn" data-a="back">Back to results</button><button class="btn-start" data-a="again">Play again</button></div>`;
    card.hidden = false;
  }

  _togglePractice() {
    const t = this.d.transport;
    const shown = () => { if (this.state === 'practice') { this._renderPractice(); this._renderTop(); } };
    if (t.playing) t.pause();
    else t.play({ countIn: this._countIn(t.pausedPos ?? 0) }).then(shown);
    shown();
  }

  /** "Practise with the coach": the coach works the hardest bars; Back to Drum Hero brings these results back. */
  _toCoach() {
    if (!this.spots?.length) return;
    coach().hide();
    this.kept = { id: this.p.id, html: this.state === 'results' ? $('playCard').innerHTML : this.resultsHTML, speed: this.opts.speed, notes: this.notes, extras: this.extras, spots: this.spots };
    this.d.learnSpot(this.p, this.spots, { speed: this.opts.speed });
  }

  _backToResults() {
    const t = this.d.transport;
    this._halt();
    t.setLoop({ enabled: false });
    this.state = 'results';
    this._applySound();
    const card = $('playCard');
    card.className = 'play-card is-results';
    card.innerHTML = this.resultsHTML || '';
    card.hidden = false;
    this._renderTop();
  }

  /** Stops whatever is playing, without a result. */
  _halt() {
    const { transport: t, sync } = this.d;
    if (sync.active) sync.pause();
    t.stop();
  }

  finish() {
    const { sync } = this.d;
    this.state = 'results';
    if (sync.active) sync.pause(); // the recording would play out past the last bar
    if (this.guide?.finished(this)) return;
    this._results();
    this._renderTop();
    this.guide?.resultsShown(this);
  }

  /** Space pauses and resumes; Escape pauses, or leaves from the setup and results cards. */
  key(e) {
    if (this.guide?.key(e)) return;
    if (e.key === ' ') {
      e.preventDefault();
      if (this.state === 'running') this.pause();
      else if (this.state === 'paused') this.resume();
      else if (this.state === 'practice') this._togglePractice();
      else if (this.state === 'setup' && !$('playCard').querySelector('[data-a="start"]')?.disabled) this.start();
    } else if (e.key === 'ArrowLeft' && (this.state === 'running' || this.state === 'paused')) {
      e.preventDefault();
      this.back();
    } else if (e.key === 'Escape') {
      if (this.state === 'running') this.pause();
      else if (this.state === 'practice') this._backToResults();
      else this.quit();
    }
  }

  /** Every animation frame: the progress bar, and noticing playback stopped by itself (the app hidden). */
  frame() {
    if (!this.p || !this.p.model) return;
    const { transport: t, isPlaying } = this.d;
    if (this.guide?.frame(this)) return; // holding on a called note
    if (this.state === 'running' && !isPlaying() && performance.now() - this.startedAt > 2500) {
      this.state = 'running'; // pause() needs it
      this.pause();
      return;
    }
    const pos = t.position();
    if (pos.tick == null) return;
    if (this.state === 'running' || this.state === 'paused') this.lastTick = pos.tick;
    const m = this.p.model;
    $('playFill').style.width = `${Math.min(100, (100 * pos.tick) / m.totalTicks)}%`;
    const bar = m.measures.find((x) => pos.tick >= x.startTick && pos.tick < x.startTick + x.ticks);
    if (bar && bar.index !== this.lastBar) {
      this.lastBar = bar.index;
      $('playBar').textContent = `Bar ${bar.number ?? bar.index + 1} of ${m.measures.length}`;
    }
  }

  _renderTop() {
    const running = this.state === 'running' || (this.state === 'practice' && this.d.transport.playing);
    $('playPause').disabled = !['running', 'paused', 'practice'].includes(this.state);
    $('playRestart').disabled = this.state === 'setup';
    const held = this.state === 'paused' || (this.state === 'practice' && !running);
    $('playPauseIcon').setAttribute('href', held ? '#i-play' : '#i-pause');
    const label = !held ? 'Pause' : this.state === 'practice' ? 'Play' : 'Resume'; // a loop starts again; a song resumes
    $('playPause').setAttribute('aria-label', label);
    $('playPauseTxt').textContent = label;
    $('playBack').disabled = !['running', 'paused'].includes(this.state);
    if (this.state === 'setup') { $('playFill').style.width = '0%'; $('playBar').textContent = `${this.p.model.measures.length} bars`; this.lastBar = -1; }
  }

  // ---------- Results ----------

  _results() {
    const p = this.p, m = p.model, judge = this.d.ekit.judge;
    const notes = this.notes, extras = this.extras;
    store.set('playRecent', { ...(store.get('playRecent') || {}), [p.id]: Date.now() }); // Play again on the list
    const card = $('playCard');
    card.className = 'play-card is-results';
    card.hidden = false;
    // After a slower run, the next step up is one tap: the same song at full speed.
    const actions = this.opts.speed < 1 && !this.guide
      ? `<div class="pc-actions"><button class="text-btn" data-a="choose">Choose another</button><button class="text-btn" data-a="again">Again at ${pct(this.opts.speed)}</button><button class="btn-start" data-a="full">Play at full speed</button></div>`
      : `<div class="pc-actions"><button class="text-btn" data-a="choose">Choose another</button><button class="text-btn" data-a="setup">Change speed</button><button class="btn-start" data-a="again">Play again</button></div>`;
    if (notes.length < 4) {
      card.innerHTML = `<h2>Finished</h2><p class="pc-kit">Nothing was scored${this.d.ekit.midi?.connected ? '' : ': connect an electronic kit to see how you did'}.</p>${actions}`;
      return;
    }
    const s = judge.stats;
    const acc = judge.accuracy ?? 0;
    const stars = starsFor(acc);
    const sum = summarize(notes, extras, true);

    // A best counts at the speed it was played: a faster run replaces a slower one.
    const bests = { ...(store.get('playBest') || {}) };
    const prev = bests[p.id];
    const speed = this.opts.speed;
    let tag = '';
    if (!prev || speed > prev.speed || (speed === prev.speed && acc > prev.acc)) {
      bests[p.id] = { acc, stars, combo: s.bestCombo, score: s.score, speed, at: Date.now() };
      store.set('playBest', bests);
      if (prev) tag = '<span class="pr-tag">New best</span>';
    } else tag = `<span class="pr-prev">Best ${prev.acc}%${prev.speed < 1 ? ` at ${pct(prev.speed)}` : ''}</span>`;

    // The hardest bars: misses and wrong hits count most, then hits well off the beat.
    const weight = new Map();
    const add = (i, w) => weight.set(i, (weight.get(i) || 0) + w);
    for (const x of notes) {
      if (x.kind === 'miss') add(x.measure, 1);
      else if (Math.abs(x.err) > GOOD) add(x.measure, 0.5);
    }
    for (const x of extras) add(x.measure, 1);
    const top = [...weight].filter(([, w]) => w >= 1).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([i]) => i).sort((a, b) => a - b);
    const ranges = [];
    for (const i of top) {
      const r = ranges[ranges.length - 1];
      if (r && i === r.end + 1) r.end = i; else ranges.push({ start: i, end: i });
    }
    const num = (i) => m.measures[i]?.number ?? i + 1;
    const why = (r) => {
      const inR = (x) => x.measure >= r.start && x.measure <= r.end;
      const miss = notes.filter((x) => inR(x) && x.kind === 'miss').length;
      const off = notes.filter((x) => inR(x) && x.kind !== 'miss' && Math.abs(x.err) > GOOD).length;
      const ex = extras.filter(inR).length;
      return [miss && `${miss} missed`, off && `${off} off the beat`, ex && `${ex} wrong ${ex === 1 ? 'hit' : 'hits'}`].filter(Boolean).join(' · ');
    };
    // For the coach: each range with what it cost, the hardest first.
    this.spots = ranges.map((r) => {
      const inR = (x) => x.measure >= r.start && x.measure <= r.end;
      const all = notes.filter(inR);
      let w = 0;
      for (let i = r.start; i <= r.end; i++) w += weight.get(i) || 0;
      return { from: r.start, to: r.end, w, what: why(r), total: all.length, ok: all.filter((x) => x.kind !== 'miss' && Math.abs(x.err) <= GOOD).length };
    }).sort((x, y) => y.w - x.w || x.from - y.from);
    const toCoach = this.guide || !this.d.learnSpot ? '' : `<button class="pr-coach" data-a="coach"><svg aria-hidden="true"><use href="#i-path"/></svg>
      <span><b>Practise with the coach</b><small>${ranges.length > 1 ? 'These bars, the worst first' : `${ranges[0].start === ranges[0].end ? 'This bar' : 'These bars'}`}: slower first, then back up to ${speed < 1 ? pct(speed) : 'speed'}</small></span><i aria-hidden="true">›</i></button>`;
    const barsHTML = ranges.length ? `<div class="pr-bars"><h3>Hardest bars</h3>${ranges.map((r) => {
      const label = r.start === r.end ? `Bar ${num(r.start)}` : `Bars ${num(r.start)}–${num(r.end)}`;
      return `<div class="pr-bar"><span><b>${label}</b><small>${why(r)}</small></span><button class="btn-soft" data-bars="${r.start}-${r.end}">Practise ${r.start === r.end ? 'this bar' : 'these bars'}</button></div>`;
    }).join('')}${toCoach}</div>` : '<p class="pr-clean">No bar gave you real trouble.</p>';
    const lean = sum.leans.slice(0, 2).map((l) => `${LANE_NAME[l.lane] || l.lane} ${Math.abs(l.ms)} ms ${l.ms > 0 ? 'late' : 'early'} on average`).join(' · ');
    const cell = (n, label, cls = '') => `<div class="pr-cell ${cls}"><b>${n}</b><span>${label}</span></div>`;
    card.innerHTML = `
      ${playStarsHTML(stars, 'big')}
      <div class="pr-score"><span>Score</span><b>${s.score.toLocaleString('en-US')}</b></div>
      <div class="pr-acc"><b>${acc}%</b><span>accuracy${speed < 1 ? ` at ${pct(speed)} speed` : ''}</span>${tag}</div>
      <div class="pr-grid">
        ${cell(s.perfect, 'Perfect', 'g-perfect')}${cell(s.good, 'Good', 'g-good')}${cell(s.early, 'Early', 'g-off')}${cell(s.late, 'Late', 'g-off')}
        ${cell(s.miss, 'Missed', 'g-miss')}${cell(s.extra, 'Wrong hits', 'g-extra')}${cell(s.bestCombo, 'Best streak', 'g-streak')}${cell(`×${s.bestMult}`, 'Top multiplier', 'g-streak')}
      </div>
      ${lean ? `<p class="pr-lean">${esc(lean)}</p>` : ''}
      ${barsHTML}
      ${actions}`;
    if (toCoach) this._coachHint();
  }

  /** Once: Bonbon points at "Practise with the coach" on the first results that have it. */
  _coachHint() {
    if (store.get('coachSpotHintSeen')) return;
    setTimeout(async () => {
      const b = $('playCard').querySelector('.pr-coach');
      if (!b || this.state !== 'results' || store.get('coachSpotHintSeen')) return;
      store.set('coachSpotHintSeen', true);
      const r = await coach().say({ spot: b, text: 'These bars cost you the most. I can take you through them: slower first, then back up to speed. When we’re done, I’ll bring you back here.',
        buttons: [{ label: 'Not now', value: 'no' }, { label: 'Show me', value: 'yes', primary: true }] });
      if (r === 'cancel') return; // another line took over
      coach().hide();
      if (r === 'yes' && this.state === 'results' && b.isConnected) this._toCoach();
    }, 600);
  }
}
