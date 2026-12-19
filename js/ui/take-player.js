// The playback screen for one recorded take: the take together with what it was played to,
// a volume for each side, and saving either the recording or a mix.
//
// The music is one of: the song (its video, or the user's own audio file of it), the app's
// drums, a click, or nothing. Everything but the video goes through one audio graph
// (audio/take-mix.js), so it can be balanced on any device and saved. The video's sound
// can't be saved, and on iOS its volume can't be set either.
//
// It keeps to itself: it has its own video player and its own audio nodes, and never touches
// the transport, the mixer, the app-drums choice or Play with song, so closing it leaves
// nothing to put back. With the video, the take follows the video: it starts when the video
// really plays, waits while it buffers, and is moved onto it if they drift apart.

import { store } from './store.js';
import { saveFile, fileName } from '../core/save-file.js';
import { getSongFile, putSongFile, removeSongFile } from '../core/song-files.js';
import { takeRuns, takeHits, songParts, songClips, mixGraph, playHit, playClip, firstHit, decodeBlob, renderMix, mixSize } from '../audio/take-mix.js';
import { recordingLag } from '../audio/rec-lag.js';

const AHEAD = 0.4; // s: sounds are scheduled this early
const VIDEO_LEAD = 0.6; // s: the video starts (silent) this long before the take
const VIDEO_WAIT = 12000; // ms without the video playing before the take goes on alone
const SWITCH = 0.12; // s: the video is sent to a loop's next pass this early (seek time)
const DRIFT = 0.05; // s between take and video before the take is moved
const MAX_SONG = 15 * 60; // s: a longer file takes too much memory once decoded
const PLAYING = 1, PAUSED = 2, ENDED = 0;
const iOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

const fmt = (s) => { s = Math.max(0, Math.floor(s)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const sign = (s) => (s > 0 ? '+' : s < 0 ? '−' : '');
const ms = (s) => `${sign(s)}${Math.abs(Math.round(s * 1000))} ms`;
const secs = (s) => `${sign(s)}${Math.abs(s).toFixed(2)} s`;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** Slider per cent → gain: even steps to the ear. 200% is 4 times, for a quiet phone recording. */
const gainOf = (pct) => (pct / 100) ** 2;
const icon = (id) => `<svg aria-hidden="true"><use href="#i-${id}"/></svg>`;

const MUSIC = {
  song: { tab: 'Song', save: 'My drums + song', file: 'my drums and song' },
  drums: { tab: 'App drums', save: 'My drums + app drums', file: 'my drums and app drums' },
  click: { tab: 'Click', save: 'My drums + click', file: 'my drums and click' },
  none: { tab: 'Take only', save: 'My drums + music', file: '' },
};

// ---------------- The song's video ----------------

let apiPromise = null;
function loadAPI() {
  if (window.YT?.Player) return Promise.resolve(window.YT);
  apiPromise ??= new Promise((resolve, reject) => {
    const prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = () => { prev?.(); resolve(window.YT); };
    const s = document.createElement('script');
    s.src = 'https://www.youtube.com/iframe_api';
    s.onerror = () => { apiPromise = null; s.remove(); reject(new Error('offline')); };
    document.head.append(s);
  });
  return apiPromise;
}

class Video {
  /** host: an element to put the player in. onError(message). */
  constructor(host, id, onError) {
    this.ready = false;
    this.failed = '';
    this.gone = false;
    this.rate = 1;
    this.clock = { raw: -1, value: 0, at: 0, hold: null };
    const fail = (why) => { if (!this.gone) { this.failed = why; onError(why); } };
    loadAPI().then((YT) => {
      if (this.gone) return;
      const el = document.createElement('div');
      host.replaceChildren(el);
      this.player = new YT.Player(el, {
        videoId: id,
        playerVars: { playsinline: 1, rel: 0, controls: 0, disablekb: 1 },
        events: {
          onReady: () => { if (!this.gone) { this.ready = true; this.setVolume(this.volume ?? 1); } },
          onError: () => fail('The song’s video can’t be played here. Your take still plays on its own.'),
        },
      });
    }, () => fail('The song needs an internet connection. Your take still plays on its own.'));
  }

  get state() { return this.ready ? this.player.getPlayerState() : -1; }
  /** Really playing, and past the last seek. */
  get running() { this.time(); return this.state === PLAYING && this.clock.hold == null; }

  /** Seconds into the video now. The player reports its time only a few times a second. */
  time() {
    const c = this.clock, now = performance.now(), raw = this.player.getCurrentTime();
    if (c.hold != null) {
      if (!(raw > c.hold + 0.01 && raw < c.hold + 3 && this.state === PLAYING)) return c.hold;
      this.clock = { raw, value: raw, at: now, hold: null };
      return raw;
    }
    if (this.state !== PLAYING) return raw;
    const guess = c.value + ((now - c.at) / 1000) * this.rate;
    if (raw === c.raw) return guess;
    this.clock = { raw, value: Math.abs(guess - raw) < 0.05 ? guess + (raw - guess) * 0.2 : raw, at: now, hold: null };
    return this.clock.value;
  }

  seek(t) { this.player.seekTo(t, true); this.clock = { raw: -1, value: t, at: performance.now(), hold: t }; }
  play(rate) { this.rate = rate; this.player.setPlaybackRate(rate); this.player.playVideo(); }
  pause() { if (this.ready) this.player.pauseVideo(); }
  mute(on) { if (on !== this.muted) { this.muted = on; if (on) this.player.mute(); else this.player.unMute(); } }
  setVolume(v) { this.volume = v; if (this.ready) this.player.setVolume(Math.round(v * 100)); }
  destroy() { this.gone = true; try { this.player?.destroy?.(); } catch {} }
}

// ---------------- The screen ----------------

export class TakePlayer {
  /**
   * hooks: {
   *   engine, sync: the app's AudioEngine and SongSync (only read; sync.p is the open lesson)
   *   pause() stops whatever the app itself is playing
   * }
   */
  constructor({ hooks }) {
    this.h = hooks;
    this.take = null;
    this._build();
    document.addEventListener('keydown', (e) => this._key(e), true);
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.pause(); });
    document.addEventListener('freeze', () => this.pause());
    window.addEventListener('pagehide', () => this.pause());
    window.addEventListener('hashchange', () => this.close());
  }

  get isOpen() { return !!this.take; }
  get playing() { return this.state === 'playing' || this.state === 'waiting'; }

  /** Opens the screen for `take` (a record from core/takes.js) of the lesson that is open now. */
  async open(take) {
    this.close();
    this.h.pause();
    const awake = this.h.engine.unlock().catch(() => {}); // in the tap, for recordingLag()
    this.take = take;
    const run = (this.run = {}); // replaced on close: an answer that comes later is dropped
    this.state = 'loading';
    this.pos = 0;
    this.buffer = this.element = this.song = this.songBuffer = this.songFile = this.videoId = null;
    this.problem = '';
    this.hitsOf = {};
    const { sync } = this.h, p = sync.p?.id === take.piece ? sync.p : null;
    this.model = p?.model || null;
    this.duration = take.duration || 0;
    this.runs = takeRuns(take.marks, this.model, take.bpm, this.duration);
    if (p && take.source !== 'app' && sync.available(p)) {
      this.song = songParts(this.runs, (t) => sync.timeOf(t), this.duration, { rate: take.source ? take.rate : undefined, endTick: this.model.totalTicks });
      this.videoId = /[?&]v=([\w-]{11})/.exec(p.song.video)[1];
    }
    const lv = store.get('takeLevels') || {};
    this.levels = { take: lv.take ?? 100, music: lv.music ?? 70 };
    this.nudge = store.get('takeNudge') || 0;
    this.recLag = 0; // s the recording is late by itself, on top of which the user's nudge counts
    this.later = (store.get('songFileStarts') || {})[this.videoId] || 0;
    this.modes = [...(this.song ? ['song'] : []), ...(this.runs.length ? ['drums', 'click'] : []), 'none'];
    this.mode = this.modes[0];
    this._dropMix();
    this._say('');
    this._render();
    this.el.showModal();
    if (this.song) {
      const f = await getSongFile(this.videoId);
      if (this.run !== run) return;
      if (f) this._useFile(f);
      this._music();
      this._render();
    }
    try {
      const buffer = await decodeBlob(this.h.engine, take.blob);
      if (this.run !== run) return;
      this.buffer = oneChannel(buffer);
      this.duration = buffer.duration;
      await awake;
      const lag = await recordingLag(this.h.engine.ctx, take.blob.type);
      if (this.run !== run) return;
      this.recLag = lag;
    } catch {
      if (this.run !== run) return;
      if (!(await this._plain(run))) return;
    }
    this.state = 'idle';
    this._render();
    if (!this.el.contains(document.activeElement) || document.activeElement.dataset.a === 'close') this.$.play.focus({ preventScroll: true });
  }

  /** A take the audio graph can't read may still play in the browser's own player: alone. */
  async _plain(run) {
    const a = new Audio(), url = URL.createObjectURL(this.take.blob);
    const ok = await new Promise((done) => {
      a.onloadedmetadata = () => done(true);
      a.onerror = () => done(false);
      setTimeout(done, 5000, false);
      a.src = url;
    });
    if (this.run !== run) { URL.revokeObjectURL(url); return false; }
    this.modes = ['none'];
    this._setMode('none');
    if (ok) {
      this.element = a;
      if (Number.isFinite(a.duration)) this.duration = a.duration;
      a.onended = () => this._ended();
      this._say('This recording can only be played on its own on this device.');
    } else {
      URL.revokeObjectURL(url);
      this.problem = 'This recording can’t be played on this device. You can still save it and open it elsewhere.';
      this._say(this.problem);
    }
    return true;
  }

  close() {
    if (!this.take) return;
    this.pause();
    this.run = null;
    this._dropMix();
    this.video?.destroy();
    if (this.element) URL.revokeObjectURL(this.element.src);
    const g = this.graph;
    if (g) setTimeout(() => g.close(), 100); // after the fade-out
    this.take = this.graph = this.video = this.buffer = this.element = this.song = this.songBuffer = this.songFile = this.model = null;
    this.runs = [];
    this.hits = [];
    this.hitsOf = {};
    this.$.host.replaceChildren();
    if (this.el.open) this.el.close();
  }

  // ---------------- Playing ----------------

  /** Straight from a tap: iOS starts sound only then. */
  async play() {
    if (!this.take || this.playing || this.problem || this.state === 'loading') return;
    this.h.pause();
    if (this.mix && !this.mix.blob) this._dropMix();
    if (this.pos >= this.duration - 0.05) this.pos = 0;
    const go = (this.going = {});
    this.state = 'waiting';
    this._showPlay();
    if (this.element) {
      this.element.currentTime = this.pos;
      this.element.volume = Math.min(1, gainOf(this.levels.take));
      try { await this.element.play(); } catch { if (this.going === go) { this.pause(); this._say('The recording could not be started. Try again.'); } return; }
      if (this.going === go) { this.state = 'playing'; this._run(); }
      return;
    }
    this.part = null;
    const video = this._usesVideo() && this.video?.ready && !this.video.failed ? this.video : null;
    if (video) this._cueVideo(video, this.pos); // in the tap too
    else if (this._usesVideo()) this._say(this.video?.failed || 'The song is still loading. Your take plays on its own for now.');
    try { await this.h.engine.unlock(); } catch {}
    if (this.going !== go) return;
    if (this.reading) await this.reading;
    if (this.going !== go) return;
    this._graph();
    if (!video) this._sound(this.pos, this.graph.ctx.currentTime + 0.08);
    this._run();
  }

  pause() {
    this.going = null;
    if (!this.playing) return;
    this.pos = clamp(this._heard(), 0, this.duration);
    this.state = 'idle';
    clearInterval(this.timer);
    this.element?.pause();
    this.video?.pause();
    this._silence();
    this._showPlay();
    this._showPos();
  }

  seek(pos) {
    const was = this.playing;
    if (was) this.pause();
    this.pos = clamp(pos, 0, this.duration);
    this._showPos();
    if (was) this.play();
  }

  _ended() {
    this.pause();
    this.pos = 0;
    this._showPos();
  }

  _usesVideo() { return this.mode === 'song' && !this._fileOn(); }
  _fileOn() { return !!this.songFile && this.song?.rate === 1; }

  /** The second of the take being heard now. */
  _heard() {
    if (this.element) return this.element.currentTime;
    if (!this.clock || this.state !== 'playing') return this.pos;
    return Math.max(this.pos, this.clock.pos + this.h.engine.audibleTime() - this.clock.at);
  }

  _graph() {
    const { engine } = this.h;
    if (this.graph?.ctx !== engine.ctx) {
      this.graph?.close();
      this.graph = mixGraph(engine.ctx, engine);
      this.graph.take.gain.value = gainOf(this.levels.take);
      this.graph.music.gain.value = gainOf(this.levels.music);
    }
    return this.graph;
  }

  _hits() {
    if (this.mode !== 'drums' && this.mode !== 'click') return [];
    if (!this.h.engine.ready) return [];
    // Counted in for as many bars as the silence before the first note has room for.
    return (this.hitsOf[this.mode] ??= takeHits(this.h.engine, this.model, this.runs, this.mode, 2));
  }

  _clips() { return this.mode === 'song' && this._fileOn() && this.songBuffer ? songClips(this.song, this.songBuffer, this.later) : []; }

  /** Take and music from second `pos`, at context time `when`. */
  _sound(pos, when) {
    this._silence();
    const g = this.graph, { ctx } = g, off = pos - this._shift();
    if (off < this.buffer.duration) {
      const src = ctx.createBufferSource(), fade = ctx.createGain(), at = when + Math.max(0, -off);
      src.buffer = this.buffer;
      src.connect(fade).connect(g.take);
      fade.gain.setValueAtTime(0, at);
      fade.gain.linearRampToValueAtTime(1, at + 0.008);
      src.start(at, Math.max(0, off));
      this._keep({ src, g: fade });
    }
    for (const c of this._clips()) this._keep(playClip(g, c, pos, when));
    this.hits = this._hits();
    this.next = firstHit(this.hits, pos);
    this.pos = pos;
    this.clock = { pos, at: when };
    this.state = 'playing';
    this._schedule();
    this._showPlay();
  }

  /** Seconds the take is moved against the music (negative: earlier). */
  _shift() { return this.nudge - this.recLag; }

  _keep(node) {
    if (!node) return;
    this.sources.add(node);
    node.src.addEventListener('ended', () => { node.g.disconnect(); this.sources.delete(node); });
  }

  _schedule() {
    const { pos, at } = this.clock, until = pos + this.graph.ctx.currentTime + AHEAD - at;
    while (this.next < this.hits.length && this.hits[this.next].time < until) this._keep(playHit(this.graph, this.hits[this.next++], pos, at));
  }

  _silence() {
    for (const { src, g } of this.sources) {
      const now = g.context.currentTime;
      g.gain.cancelScheduledValues(now);
      g.gain.setTargetAtTime(0, now, 0.004);
      try { src.stop(now + 0.04); } catch {}
    }
    this.sources.clear();
  }

  /** The same place again with a changed line-up or song start. */
  _again() {
    if (this.state !== 'playing' || this.element) return;
    const when = this.graph.ctx.currentTime + 0.05;
    this._sound(this.clock.pos + when - this.clock.at, when);
  }

  _run() {
    clearInterval(this.timer);
    this.timer = setInterval(() => this._tick(), 40);
  }

  _tick() {
    if (!this.element) {
      const { engine } = this.h;
      // A call, Siri, or the app put its audio to sleep.
      if (engine.ctx !== this.graph.ctx || engine.ctx.state !== 'running') { this.pause(); return; }
      if (this.part) this._follow();
      if (this.state === 'playing') this._schedule();
    }
    if (this.state !== 'playing') return;
    if (!this.element && this._heard() >= this.duration) { this._ended(); return; }
    this._showPos();
  }

  // ---------------- The video ----------------

  /** The stretch of the video that belongs at `pos`, or is next. */
  _partAt(pos) { const { parts } = this.song; return parts.find((p) => pos < p.to) || parts[parts.length - 1]; }

  _cueVideo(v, pos) {
    const { rate } = this.song;
    this.part = this._partAt(pos);
    this.startAt = pos;
    this.waitFrom = performance.now();
    this.stall = 0;
    this.lag = null;
    v.mute(true);
    v.seek(Math.max(0, this.part.at + rate * (pos - VIDEO_LEAD)));
    v.play(rate);
  }

  _follow() {
    const v = this.video, { rate } = this.song, now = performance.now(), { engine } = this.h, { ctx } = this.graph;
    if (this.state === 'waiting') {
      if (v.failed || now - this.waitFrom > VIDEO_WAIT) {
        v.pause();
        this.part = null;
        this._say(v.failed || 'The song isn’t loading. Your take plays on its own.');
        this._sound(this.startAt, ctx.currentTime + 0.08);
        return;
      }
      if (!v.running) return;
      // Start the take so that it is heard when the video gets there. The first moments of a
      // take can be from before the video began: those are skipped.
      const at = engine.audibleTime() + this.startAt - (v.time() - this.part.at) / rate;
      const late = Math.max(0, ctx.currentTime + 0.06 - at);
      this._sound(this.startAt + late, at + late);
      this.fixedAt = now;
      return;
    }
    const heard = this._heard();
    v.mute(heard < this.part.from - 0.02 || heard > this.part.to);
    const part = this._partAt(heard + SWITCH);
    if (part !== this.part) { // a loop's next pass, or on after a pause
      this.part = part;
      v.seek(Math.max(0, part.at + rate * (heard + SWITCH)));
      v.play(rate);
      this.lag = null;
      this.stall = 0;
      return;
    }
    const st = v.state;
    if (st === ENDED) return;
    if (!v.running) {
      if (st === PAUSED && v.clock.hold == null) { this.pause(); return; } // from a headset or the lock screen
      this.stall ||= now;
      if (now - this.stall < 600) return;
      // Buffering: wait for it, then go on from here.
      this.startAt = this.pos = heard;
      this._silence();
      this.state = 'waiting';
      this.waitFrom = now;
      this._showPlay();
      return;
    }
    this.stall = 0;
    const d = (v.time() - part.at) / rate - heard;
    this.lag = this.lag == null ? d : this.lag + (d - this.lag) * 0.15;
    if (now - this.fixedAt < 1000 || Math.abs(this.lag) < DRIFT) return;
    this.fixedAt = now;
    if (Math.abs(this.lag) > 1) v.seek(Math.max(0, part.at + rate * (heard + SWITCH)));
    else {
      const when = ctx.currentTime + 0.05;
      this._sound(this.clock.pos + when - this.clock.at + this.lag, when);
    }
    this.lag = null;
  }

  /** Gets the chosen music ready: the video loads now, so it can start inside the tap. */
  _music() {
    if (this._usesVideo()) {
      if (this.video?.failed) { this.video.destroy(); this.video = null; } // perhaps online again
      this.video ??= new Video(this.$.host, this.videoId, (why) => { if (this._usesVideo()) this._say(why); });
      this.video.setVolume(gainOf(this.levels.music));
    } else this.video?.pause();
  }

  _setMode(mode) {
    if (mode === this.mode) return;
    const was = this.playing;
    this.pause();
    this.mode = mode;
    this._dropMix();
    this._say('');
    this._music();
    this._render();
    if (was) this.play();
  }

  // ---------------- The user's own song file ----------------

  /** rec: { name, blob } from core/song-files.js. */
  _useFile(rec) {
    this.songFile = rec;
    if (this.song.rate !== 1) return; // not used for this take, see _render()
    const run = this.run, current = () => this.run === run && this.songFile === rec;
    this.reading = this._decodeSong(rec.blob).then((b) => { if (current()) this.songBuffer = b; }, () => {
      if (!current()) return;
      this.songFile = null;
      this._say('Your song file could not be read. Choose it again.');
      this._music();
    }).then(() => { if (this.run === run) { this.reading = null; this._render(); } });
  }

  async _decodeSong(blob) {
    const seconds = await new Promise((done) => {
      const a = new Audio(), url = URL.createObjectURL(blob), end = (v) => { URL.revokeObjectURL(url); done(v); };
      a.preload = 'metadata';
      a.onloadedmetadata = () => end(a.duration);
      a.onerror = () => end(0);
      setTimeout(end, 4000, 0);
      a.src = url;
    });
    if (seconds > MAX_SONG && seconds !== Infinity) throw new Error('long');
    return decodeBlob(this.h.engine, blob);
  }

  async _pickFile(file) {
    if (!file || !this.take) return;
    const { run, videoId } = this;
    this.pause();
    this._dropMix();
    this._say('Reading the file…');
    let buffer;
    try { buffer = await this._decodeSong(file); } catch (e) {
      if (this.run === run) {
        this._say(e.message === 'long' ? 'That file is too long. Choose one under 15 minutes.'
          : 'This file can’t be read. It may be copy-protected, or in a format this device doesn’t play. Try an MP3 or M4A.');
      }
      return;
    }
    if (this.run !== run) return;
    this.pause();
    this.songFile = { name: file.name, blob: file };
    this.songBuffer = buffer;
    this._setLater(0);
    this._music();
    this._render();
    const kept = await putSongFile(videoId, file.name, file);
    if (this.run === run) this._say(kept ? 'Kept on this device for this song. If it comes in early or late, adjust the song start.' : 'There is no room to keep this file, so it works until you close the app.');
  }

  async _removeFile() {
    const { videoId } = this;
    this.pause();
    this._dropMix();
    this.songFile = this.songBuffer = null;
    this._setLater(0);
    this._say('Song file removed from this device.');
    this._music();
    this._render();
    await removeSongFile(videoId);
  }

  _setLater(v) {
    this.later = Math.round(clamp(v, -120, 120) * 100) / 100;
    const all = { ...(store.get('songFileStarts') || {}) };
    if (this.later) all[this.videoId] = this.later; else delete all[this.videoId];
    store.set('songFileStarts', all);
  }

  // ---------------- Saving ----------------

  async _save(blob, name) {
    const { run } = this, how = await saveFile(blob, name);
    if (this.run === run) this._say(how === 'link' ? `Downloading “${name}”.` : how === 'shared' ? 'Saved.' : '');
  }

  /** '' when a mix can be made now, else why not. */
  _whyNoMix() {
    if (this.mode === 'none') return this.modes.length > 1 ? 'Choose what to play with above to save a mix.' : 'There is no music to mix with this take.';
    if (this._usesVideo()) {
      return this.song.rate === 1 ? 'The video’s sound can’t be saved in a file. Use your own song file, or choose App drums.'
        : 'The video’s sound can’t be saved in a file. Choose App drums to save a mix.';
    }
    if (this.mode === 'song' && !this.songBuffer) return 'Reading your song file…';
    if (this.mode !== 'song' && !this.h.engine.ready) return 'The app’s drums are still loading.';
    return '';
  }

  /** First tap: makes the file. Second tap: saves it, since iOS shares only straight from a tap. */
  async _mixTap() {
    const { mix, take } = this;
    if (mix?.blob) { this._save(mix.blob, fileName(`${take.title || 'Take'} - ${MUSIC[this.mode].file}`, take.created, 'audio/wav')); return; }
    if (mix) { this._dropMix(); return; } // Cancel
    if (this._whyNoMix() || !this.buffer) return;
    this.pause();
    const stop = new AbortController(), m = (this.mix = { stop, done: 0 });
    this._say('');
    this._showMix();
    try {
      const blob = await renderMix({
        engine: this.h.engine, take: this.buffer, hits: this._hits(), clips: this._clips(), nudge: this._shift(),
        takeGain: gainOf(this.levels.take), musicGain: gainOf(this.levels.music), signal: stop.signal,
        onProgress: (p) => { m.done = p; if (this.mix === m) this._showMix(); },
      });
      if (this.mix === m) m.blob = blob;
    } catch {
      if (this.mix !== m) return;
      this.mix = null;
      this._say('The mix could not be made. Your device may be short of memory.');
    }
    this._showMix();
  }

  /** Stops making the mix, or forgets it: it no longer matches the settings. */
  _dropMix() {
    this.mix?.stop.abort();
    this.mix = null;
    this._showMix();
  }

  // ---------------- Screen ----------------

  _build() {
    const el = (this.el = document.createElement('dialog'));
    el.className = 'take-player';
    el.setAttribute('aria-labelledby', 'tpTitle');
    const step = (a, v, label, text) => `<button class="tp-step" data-${a}="${v}" aria-label="${label}">${text}</button>`;
    el.innerHTML = `<div class="tp-card">
      <header class="tp-head"><div><h2 id="tpTitle"></h2><p data-el="meta"></p></div>
        <button class="icon-btn" data-a="close" aria-label="Close">${icon('close')}</button></header>
      <div class="tp-transport">
        <button class="tp-play" data-a="play" data-el="play"></button>
        <div class="tp-seek"><input type="range" data-el="seek" min="0" step="0.1" aria-label="Position">
          <div class="tp-times"><span data-el="now">0:00</span><span data-el="len"></span></div></div>
      </div>
      <p class="tp-say" data-el="say" role="status"></p>
      <section data-el="withRow"><h3 id="tpWith">Play with</h3><div class="seg tp-seg" role="radiogroup" aria-labelledby="tpWith" data-el="modes"></div></section>
      <section class="tp-levels"><h3>Volume</h3>
        <label class="tp-level"><span>My drums</span><input type="range" data-level="take" min="0" max="200" step="5"><output></output></label>
        <label class="tp-level" data-el="musicRow"><span data-el="musicName"></span><input type="range" data-level="music" min="0" max="100" step="5"><output></output></label>
        <p class="tp-hint" data-el="musicHint">The video’s volume can’t be changed on iPhone and iPad. Balance it with My drums.</p>
        <p class="tp-hint" data-el="micHint">Recorded without headphones? Then the music is in your recording too.</p>
      </section>
      <section data-el="fileRow"><h3>My song file</h3>
        <p class="tp-hint" data-el="fileHint"></p>
        <div class="tp-btns"><button class="tp-btn" data-a="pick" data-el="pick"></button><button class="text-btn danger" data-a="remove" data-el="remove">Remove</button></div>
        <input type="file" data-el="file" accept="audio/*,.mp3,.m4a,.aac,.wav,.flac,.ogg" hidden>
        <div class="tp-adjust" data-el="startRow"><span>Song start</span><div class="tp-steps">
          ${step('later', -1, 'Song one second earlier', '−1 s')}${step('later', -0.1, 'Song a tenth of a second earlier', '−0.1')}${step('later', -0.01, 'Song a hundredth of a second earlier', '−0.01')}
          <output data-el="later"></output>
          ${step('later', 0.01, 'Song a hundredth of a second later', '+0.01')}${step('later', 0.1, 'Song a tenth of a second later', '+0.1')}${step('later', 1, 'Song one second later', '+1 s')}</div></div>
      </section>
      <section class="tp-adjust" data-el="lineRow"><div><h3>Line up</h3><p class="tp-hint">If your drums sound late, move them earlier.</p></div><div class="tp-steps">
        ${step('nudge', -0.01, 'My drums earlier', icon('minus'))}<output data-el="nudge"></output>${step('nudge', 0.01, 'My drums later', icon('plus'))}</div></section>
      <section><h3>Save</h3><div class="tp-btns">
        <button class="tp-btn" data-a="save">Drums only</button><button class="tp-btn" data-a="mix" data-el="mix"></button></div>
        <p class="tp-hint" data-el="mixHint"></p></section>
    </div><div class="tp-video" data-el="host" aria-hidden="true"></div>`;
    this.$ = Object.fromEntries([...el.querySelectorAll('[data-el]')].map((n) => [n.dataset.el, n]));
    this.sources = new Set();
    this.runs = [];
    this.hits = [];
    document.body.append(el);
    el.addEventListener('close', () => { if (!el.open) this.close(); }); // Escape too. The event comes late: it may be open again
    el.addEventListener('click', (e) => {
      if (e.target === el && e.detail) { this.close(); return; } // beside the card
      const b = e.target.closest('button');
      if (!b || !this.take) return;
      const { a, mode, nudge, later } = b.dataset;
      if (a === 'close') this.close();
      else if (a === 'play') this._toggle();
      else if (a === 'save') this._save(this.take.blob, fileName(this.take.title || 'Take', this.take.created, this.take.blob.type));
      else if (a === 'mix') this._mixTap();
      else if (a === 'pick') this.$.file.click();
      else if (a === 'remove') this._removeFile();
      else if (mode) this._setMode(mode);
      else if (nudge || later) {
        if (nudge) {
          this.nudge = Math.round(clamp(this.nudge + Number(nudge), -0.5, 0.5) * 100) / 100;
          store.set('takeNudge', this.nudge);
        } else this._setLater(this.later + Number(later));
        this._dropMix();
        this._showSteps();
        this._again();
      }
    });
    el.addEventListener('input', (e) => {
      const r = e.target;
      if (r === this.$.seek) { this.dragging = true; this._showPos(Number(r.value)); return; }
      const which = r.dataset.level;
      if (!which) return;
      this.levels[which] = Number(r.value);
      this._showLevels();
      const g = gainOf(this.levels[which]);
      this.graph?.[which].gain.setTargetAtTime(g, this.graph.ctx.currentTime, 0.015);
      if (which === 'music') this.video?.setVolume(g);
      else if (this.element) this.element.volume = Math.min(1, g);
      this._dropMix();
    });
    el.addEventListener('change', (e) => {
      const t = e.target;
      if (t === this.$.seek) { this.dragging = false; this.seek(Number(t.value)); }
      else if (t === this.$.file) { this._pickFile(t.files[0]); t.value = ''; }
      else if (t.dataset.level) store.set('takeLevels', { ...this.levels });
    });
  }

  _toggle() { if (this.playing) this.pause(); else this.play(); }

  /** While open, the app's own keys (Space, arrows, letters) must not reach it. */
  _key(e) {
    if (!this.take) return;
    e.stopImmediatePropagation();
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === ' ' && !e.target.closest?.('button')) { e.preventDefault(); this._toggle(); }
    else if (/^Arrow/.test(e.key) && e.target.closest?.('[role="radio"]')) {
      e.preventDefault();
      const n = this.modes.length, i = this.modes.indexOf(this.mode) + (/Right|Down/.test(e.key) ? 1 : -1);
      this._setMode(this.modes[(i + n) % n]);
      this.$.modes.querySelector('[aria-checked="true"]').focus();
    }
  }

  _say(text) { this.$.say.textContent = text; }

  _render() {
    const { $, take, mode } = this;
    if (!take) return;
    this.el.querySelector('h2').textContent = take.title || 'Take';
    const when = new Date(take.created).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
    const rate = this.song?.rate ?? take.rate ?? 1;
    $.meta.textContent = [when, fmt(this.duration), rate !== 1 ? `${Math.round(rate * 100)}% speed` : take.bpm ? `${Math.round(take.bpm)} bpm` : ''].filter(Boolean).join(' · ');
    $.len.textContent = fmt(this.duration);
    $.seek.max = this.duration;
    $.withRow.hidden = this.modes.length < 2;
    const focused = $.modes.contains(document.activeElement);
    $.modes.innerHTML = this.modes.map((m) => `<button role="radio" data-mode="${m}" aria-checked="${m === mode}" tabindex="${m === mode ? 0 : -1}">${MUSIC[m].tab}</button>`).join('');
    if (focused) $.modes.querySelector('[aria-checked="true"]').focus();
    const locked = iOS && this._usesVideo();
    $.musicRow.hidden = mode === 'none' || locked;
    $.musicName.textContent = MUSIC[mode].tab;
    $.musicHint.hidden = !locked;
    $.micHint.hidden = mode === 'none';
    // The song file
    const file = this.songFile, slow = this.song && this.song.rate !== 1;
    $.fileRow.hidden = mode !== 'song';
    $.fileHint.textContent = slow ? `Your own song file plays at full speed only. This take was played at ${Math.round(this.song.rate * 100)}%, so it plays with the video.`
      : file ? file.name : 'Have the song as a file? Use it here to set its volume and save it with your drums. It stays on this device.';
    $.pick.textContent = file ? 'Replace' : 'Use my own song file';
    $.pick.hidden = slow;
    $.remove.hidden = !file;
    $.startRow.hidden = !file || slow;
    $.lineRow.hidden = mode === 'none';
    this._showPlay();
    this._showPos();
    this._showLevels();
    this._showSteps();
    this._showMix();
  }

  _showPlay() {
    const b = this.$.play;
    b.disabled = this.state === 'loading' || !!this.problem;
    b.classList.toggle('busy', this.state === 'waiting' || this.state === 'loading');
    b.innerHTML = icon(this.playing ? 'pause' : 'play');
    b.setAttribute('aria-label', this.playing ? 'Pause' : 'Play');
  }

  /** at: where the seek bar is being dragged to. */
  _showPos(at) {
    if (at == null && this.dragging) return;
    const pos = at ?? clamp(this._heard(), 0, this.duration), { seek, now } = this.$;
    if (at == null) seek.value = pos;
    seek.style.setProperty('--pct', `${this.duration ? (pos / this.duration) * 100 : 0}%`);
    seek.setAttribute('aria-valuetext', fmt(pos));
    now.textContent = fmt(pos);
  }

  _showLevels() {
    for (const r of this.el.querySelectorAll('[data-level]')) {
      const v = this.levels[r.dataset.level];
      r.value = v;
      r.style.setProperty('--pct', `${(v / r.max) * 100}%`);
      r.nextElementSibling.textContent = `${v}%`;
    }
  }

  _showSteps() {
    this.$.nudge.textContent = ms(this.nudge);
    this.$.later.textContent = secs(this.later);
  }

  _showMix() {
    if (!this.take) return;
    const { mix: b, mixHint: hint } = this.$, { mix } = this, why = this._whyNoMix();
    const mb = (bytes) => Math.max(1, Math.round(bytes / 1e6));
    b.classList.toggle('ready', !!mix?.blob);
    b.disabled = !mix && (!!why || !this.buffer);
    b.textContent = mix?.blob ? `Save mix (${mb(mix.blob.size)} MB)`
      : mix ? `Making the mix… ${Math.round(mix.done * 100)}% · Cancel` : MUSIC[this._usesVideo() ? 'none' : this.mode].save;
    hint.textContent = why || (mix?.blob ? 'Your mix is ready.' : `The mix is made at the volumes above, as a WAV file of about ${mb(mixSize(this.h.engine, this.duration))} MB.`);
  }
}

/** A phone's mic records the same on both sides: one copy is enough to keep in memory. */
function oneChannel(buf) {
  if (buf.numberOfChannels < 2) return buf;
  const a = buf.getChannelData(0), b = buf.getChannelData(1);
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return buf;
  const one = new AudioBuffer({ length: buf.length, numberOfChannels: 1, sampleRate: buf.sampleRate });
  one.copyToChannel(a, 0);
  return one;
}
