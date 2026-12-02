// Play with song: plays a full-song lesson along with its YouTube recording.
//
// The video leads and the transport follows it. When the video reaches the
// bar you start from, the transport starts exactly on time; if the video
// buffers, is paused or is seeked (with its own controls too), the drums stop
// and pick it up again. A lesson opts in with `song.sync.start`: the time in
// the video, in seconds, where bar 1 begins, and optionally `song.sync.bpm`,
// the recording's exact tempo when it differs slightly from the written one.
// For a recording whose tempo drifts, `song.sync.points` lists measured
// downbeats as [bar, seconds] pairs (1-based bars, sorted): positions are then
// interpolated between neighbouring points (and extrapolated past the ends with
// the first and last segment), and the drums follow each segment's tempo.
// `start` and `bpm` stay as the overall fit, shown as the song's tempo.
// `song.sync.hideVideo` plays the recording without showing the picture.
//
// The recording can be slowed down (100% / 75% / 50%, as far as the player
// supports them). The drums follow at `bpm × rate`; the chosen speed is kept
// per lesson for the next time Play with song is turned on.

import { store } from './store.js';

const API = 'https://www.youtube.com/iframe_api';
const PLAYING = 1, BUFFERING = 3;
const START_AHEAD = 0.15; // s: how far ahead the transport is started when joining mid-bar
const ARM_AHEAD = 1.0; // s: the start is scheduled this early, so slow frames can't make it late
const MAX_DRIFT = 0.09; // s: drift before the drums re-join the video
const SEEK_LEAD = 0.9; // s: a jump while playing restarts the recording this far before the tapped beat
const RATES = [1, 0.75, 0.5]; // video speeds offered, if the player supports them

let apiPromise = null;
function loadAPI() {
  if (window.YT?.Player) return Promise.resolve(window.YT);
  apiPromise ??= new Promise((resolve, reject) => {
    const prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = () => { prev?.(); resolve(window.YT); };
    const s = document.createElement('script');
    s.src = API;
    s.async = true;
    s.onerror = () => { apiPromise = null; s.remove(); reject(new Error('offline')); };
    document.head.appendChild(s);
  });
  return apiPromise;
}

const videoId = (url) => (/[?&]v=([\w-]{11})/.exec(url || '') || [])[1];

export class SongSync extends EventTarget {
  /** els: { panel, host, note, drums, offset, earlier, later, rate } */
  constructor(transport, engine, els) {
    super();
    this.t = transport;
    this.engine = engine;
    this.els = els;
    this.p = null;
    this.player = null;
    this.ready = false;
    this.active = false;
    this.rate = 1;
    this.rateAt = 0;
    this.rates = RATES; // narrowed to what the player supports once it is ready
    this.armTick = null; // tick to start from once the video gets there
    this.done = false; // the transport reached the end of the range
    this.pending = false; // transport.play() in flight
    this.vt = { raw: -1, value: 0, at: 0 };
    transport.addEventListener('ended', () => { if (this.active) this.done = true; });
    els.drums.onclick = () => {
      store.set('songDrums', !this.drumsOn);
      this._applyDrums();
    };
    els.earlier.onclick = () => this._nudge(-0.02);
    els.later.onclick = () => this._nudge(0.02);
    els.rate.onclick = (e) => {
      const b = e.target.closest('button[data-rate]');
      if (b) this.setRate(Number(b.dataset.rate));
    };
    this._showRates();
  }

  available(p) { return !!(p?.song?.sync && p.model && videoId(p.song.video)); }

  /** A lesson was opened. */
  attach(p) {
    if (this.active) this.disable();
    this.p = p;
  }

  get songBpm() { return this.p.song.sync.bpm || this.p.model.tempo.bpm; }
  get offset() { return (store.get('songOffsets') || {})[this.p.id] || 0; }
  get drumsOn() { return store.get('songDrums') !== false; }
  /** The speed last chosen for this lesson (1 if none, or if the player can't do it). */
  get savedRate() {
    const r = (store.get('songRates') || {})[this.p?.id] || 1;
    return this.rates.includes(r) ? r : 1;
  }
  get start() { return this.p.song.sync.start + this.offset; }
  get spt() { return 60 / (this.songBpm * this.p.model.unitTicks); } // video seconds per tick (overall)

  /** The measured downbeats as [{ tick, t }], or null for a straight-line sync. */
  get points() {
    const pts = this.p.song.sync.points;
    if (!Array.isArray(pts) || pts.length < 2) return null;
    if (this._pts?.p !== this.p) {
      const ms = this.p.model.measures;
      const tickOfBar = (n) => (n <= ms.length ? ms[n - 1].startTick : this.p.model.totalTicks + (n - ms.length - 1) * ms[ms.length - 1].ticks);
      this._pts = { p: this.p, list: pts.map(([bar, t]) => ({ tick: tickOfBar(bar), t })) };
    }
    return this._pts.list;
  }

  /** Index of the segment [i, i + 1] of `pts` that holds `x` (by `key`), using the end segments beyond the ends. */
  _seg(pts, key, x) {
    let i = 0;
    while (i < pts.length - 2 && x >= pts[i + 1][key]) i++;
    return i;
  }

  /** Video seconds per tick at `tick`. */
  sptAt(tick) {
    const P = this.points;
    if (!P) return this.spt;
    const i = this._seg(P, 'tick', tick);
    return (P[i + 1].t - P[i].t) / (P[i + 1].tick - P[i].tick);
  }

  tickOf(vt) {
    const P = this.points;
    if (!P) return (vt - this.start) / this.spt;
    const v = vt - this.offset, i = this._seg(P, 't', v);
    return P[i].tick + ((v - P[i].t) * (P[i + 1].tick - P[i].tick)) / (P[i + 1].t - P[i].t);
  }

  timeOf(tick) {
    const P = this.points;
    if (!P) return this.start + tick * this.spt;
    const i = this._seg(P, 'tick', tick);
    return this.offset + P[i].t + (tick - P[i].tick) * this.sptAt(tick);
  }

  /** The drum tempo that matches the recording at `tick` and the current speed. */
  tempoAt(tick) { return (60 / (this.sptAt(tick) * this.p.model.unitTicks)) * this.rate; }

  region() {
    const r = this.t.region();
    return { ...r, whole: r.start === 0 && r.end === this.p.model.totalTicks };
  }

  barTicksAt(tick) {
    const ms = this.p.model.measures;
    return (ms.find((m) => tick >= m.startTick && tick < m.startTick + m.ticks) || ms[0]).ticks;
  }

  async enable() {
    if (this.active || !this.available(this.p)) return;
    this.active = true;
    if (this.t.playing) this.t.pause();
    this.armTick = this.t.pausedPos ?? this.region().start;
    this.done = false;
    this.t.stopAtEnd = true;
    this.els.panel.hidden = false;
    this.els.panel.classList.toggle('audio-only', !!this.p.song.sync.hideVideo);
    this._applyDrums();
    this._showOffset();
    this.applyRate(this.savedRate);
    this._note(this.p.song.sync.hideVideo ? 'Loading the recording…' : 'Loading the video…');
    this._emit();
    let YT;
    try { YT = await loadAPI(); } catch {
      this._note('The song recording needs an internet connection.');
      return;
    }
    if (!this.active) return;
    const id = videoId(this.p.song.video);
    if (!this.player) {
      this.player = new YT.Player(this.els.host, {
        videoId: id,
        playerVars: { playsinline: 1, rel: 0, controls: 1, disablekb: 1 },
        events: {
          onReady: () => { this.ready = true; this._ready(); },
          onStateChange: () => { this._checkRates(); this._emit(); },
          onPlaybackRateChange: (e) => this._rateChanged(e.data),
          onError: (e) => this._note(e.data === 101 || e.data === 150 ? 'This video cannot be played inside the app. Use Play along instead.' : 'The video could not be loaded.'),
        },
      });
    } else if (this.ready) {
      if (this.player.getVideoData?.().video_id !== id) this.player.cueVideoById(id);
      this._ready();
    }
  }

  _ready() {
    if (!this.active) return;
    this._checkRates();
    this.applyRate(this.savedRate);
    this._seek(this._leadIn(this.armTick));
    this.player.pauseVideo();
    this._note('Press play. The recording starts a bar before your first bar, and the score follows it. Tap the score to jump there; while stopped, tap bars to loop a part.');
  }

  disable() {
    if (!this.active) return;
    this.active = false;
    if (this.ready) { this.player.pauseVideo(); this.player.setPlaybackRate(1); }
    if (this.t.playing) this.t.pause();
    this.rate = 1; // the caller puts the practice tempo back
    this._showRate();
    this.t.stopAtEnd = false;
    this.engine.setDrumsOn(true);
    this.els.panel.hidden = true;
    this._emit();
  }

  isPlaying() {
    if (!this.active) return false;
    const s = this.ready ? this.player.getPlayerState() : -1;
    return s === PLAYING || s === BUFFERING || this.t.playing;
  }

  toggle() { return this.isPlaying() ? this.pause() : this.play(); }

  play() {
    if (!this.ready) return;
    this.engine.unlock(); // inside the tap, so the drums may start later
    const r = this.region();
    if (this.armTick == null || this.armTick < r.start || this.armTick >= r.end) this.armTick = r.start;
    this.done = false;
    this._seek(this._leadIn(this.armTick));
    this.player.playVideo();
  }

  pause() {
    if (this.ready) this.player.pauseVideo();
    if (this.t.playing) {
      this.t.pause();
      this.armTick = this.t.pausedPos ?? this.startedFrom;
    }
    this._emit();
  }

  restart() {
    const was = this.isPlaying();
    if (this.t.playing) this.t.pause();
    this.t.pausedPos = null;
    this.armTick = this.region().start;
    this.done = false;
    if (!this.ready) return;
    if (was) this.play();
    else this._seek(this._leadIn(this.armTick));
  }

  /**
   * Jump to `tick`. While the recording plays, it is seeked to just before that
   * point and the drums re-join exactly on it; when stopped, it becomes the start.
   */
  seek(tick) {
    if (!this.active) return;
    const playing = this.isPlaying();
    if (this.t.playing) this.t.pause();
    this.t.pausedPos = tick;
    this.armTick = tick;
    this.done = false;
    if (!this.ready) return;
    if (playing) {
      this._seek(Math.max(0, this.timeOf(tick) - SEEK_LEAD * this.rate));
      this.player.playVideo();
    } else this._seek(this._leadIn(tick));
    this._emit();
  }

  /** Tempo control in song mode: snaps to the song speeds. Returns the tempo used. */
  tempoFor(bpm, current) {
    const want = bpm / this.songBpm, now = this.points ? this.rate : current / this.songBpm;
    const up = [...this.rates].sort((a, b) => a - b);
    let r;
    if (Math.abs(bpm - current) <= 2.5 && bpm !== current) {
      // Step buttons and keys move one speed at a time.
      r = bpm < current ? [...up].reverse().find((x) => x < now - 1e-6) : up.find((x) => x > now + 1e-6);
      r ??= this.rate;
    } else r = up.reduce((a, b) => (Math.abs(b - want) < Math.abs(a - want) ? b : a));
    this.setRate(r);
    return this.songBpm * this.rate;
  }

  /** The user picked a speed: use it and remember it for this lesson. */
  setRate(r) {
    if (!this.rates.includes(r)) return;
    const all = { ...(store.get('songRates') || {}) };
    if (r === 1) delete all[this.p.id]; else all[this.p.id] = r;
    store.set('songRates', all);
    this.applyRate(r);
  }

  /** Plays the recording at speed `r` with the drums at `bpm × r`, staying on the beat. */
  applyRate(r) {
    if (this.ready && this.player.getCurrentTime) this.vt = { raw: -1, value: this._videoTime(), at: performance.now() }; // rebase at the old speed
    this.rate = r;
    this.rateAt = performance.now();
    if (this.ready) this.player.setPlaybackRate(r);
    this.t.setTempo(this.songBpm * r, true);
    this._showRate();
    if (this.t.playing) this._rejoin();
    this.dispatchEvent(new Event('rate'));
  }

  /** Offers only the speeds the player supports. It reports just [1] until a video is loaded. */
  _checkRates() {
    const avail = this.player.getAvailablePlaybackRates?.() || [];
    if (avail.length < 2) return;
    const rates = RATES.filter((r) => r === 1 || avail.includes(r));
    if (rates.join() === this.rates.join()) return;
    this.rates = rates;
    this._showRates();
    if (!rates.includes(this.rate)) this.applyRate(1);
  }

  /** The player reports a speed: follow it if it was changed in the player's own menu. */
  _rateChanged(r) {
    if (!this.active || r === this.rate || !(r > 0)) return;
    if (performance.now() - this.rateAt < 1500) return; // an echo of a speed we asked for a moment ago
    this.applyRate(r);
  }

  /** Called every animation frame. */
  frame() {
    if (!this.active || !this.ready) return;
    if (this.player.getPlayerState() !== PLAYING) {
      if (this.t.playing) {
        this.t.pause();
        this.armTick = this.t.pausedPos ?? this.startedFrom; // paused before its first note: keep the start
      }
      return;
    }
    const pr = this.player.getPlaybackRate?.();
    if (pr > 0 && pr !== this.rate && performance.now() - this.rateAt > 1500) {
      this.applyRate(pr); // the player didn't take our speed (or missed telling us it changed)
      return;
    }
    const vt = this._videoTime();
    const tick = this.tickOf(vt);
    const r = this.region();

    if (this.t.playing) {
      const pos = this.t.position();
      if (pos.tick == null) return; // waiting for its first note
      if (Math.abs(vt - this.timeOf(pos.tick)) / this.rate > MAX_DRIFT) { this._rejoin(); return; } // in real seconds
      if (this.points) {
        const want = this.tempoAt(pos.tick); // follow the recording's tempo, segment by segment
        if (Math.abs(want - this.t.bpm) > 0.005) this.t.setTempo(want, true);
      }
      return;
    }
    if (this.pending || this.vt.hold != null) return; // hold: the video hasn't moved since a seek yet

    // The drums are waiting for the video.
    const endOfRange = this.done || tick >= r.end;
    if (endOfRange && (this.done || this.armTick == null)) {
      if (this.t.loop.enabled && !r.whole) {
        this.armTick = r.start;
        this.done = false;
        this._seek(this._leadIn(r.start));
      } else if (tick < r.end - this.barTicksAt(r.start)) this.done = false; // seeked back
      return; // past the end of the song: let the recording play out
    }
    if (this.armTick == null && tick < r.start - 2 * this.barTicksAt(r.start)) {
      // Seeked well before the loop range: jump to just before it.
      this.armTick = r.start;
      this._seek(this._leadIn(r.start));
      return;
    }
    let from = this.armTick ?? Math.max(r.start, tick);
    if (from < r.start || from >= r.end) from = r.start;
    let until = (this.timeOf(from) - vt) / this.rate; // real seconds until `from` sounds in the video
    if (until > ARM_AHEAD) return; // still in the lead-in
    if (until < START_AHEAD / 2) {
      from = this.tickOf(vt + START_AHEAD * this.rate);
      until = START_AHEAD;
      if (from >= r.end) return;
    }
    this.armTick = null;
    this.startedFrom = from;
    this.pending = true;
    if (this.points) this.t.setTempo(this.tempoAt(from), true);
    this.t.play({ from, at: this.engine.audibleTime() + until }).finally(() => { this.pending = false; this._emit(); });
  }

  // ---- internals ----

  /** Video time, extrapolated between the player's coarse updates. */
  _videoTime() {
    const raw = this.player.getCurrentTime();
    const now = performance.now();
    if (this.vt.hold != null) {
      // After a seek, wait until the video really plays just past the seek point: until then it
      // may still be buffering, or still report the time from before the seek.
      const moved = raw > this.vt.hold + 0.01 && raw < this.vt.hold + 2;
      if (!moved && now < this.vt.holdUntil) { this.vt.at = now; return this.vt.value; }
      this.vt = { raw, value: raw, at: now };
    }
    if (raw !== this.vt.raw) {
      const guess = this.vt.value + ((now - this.vt.at) / 1000) * this.rate;
      // Small differences are update jitter: keep the smooth estimate.
      this.vt = { raw, value: Math.abs(guess - raw) < 0.05 ? guess : raw, at: now };
    }
    return this.vt.value + ((now - this.vt.at) / 1000) * this.rate;
  }

  _seek(t) {
    this.player.seekTo(t, true);
    this.vt = { raw: -1, value: t, at: performance.now(), hold: t, holdUntil: performance.now() + 3000 };
  }

  /** Where to start the video so one bar plays before `tick` (the intro, from the top). */
  _leadIn(tick) {
    if (tick <= 0) return 0;
    return Math.max(0, this.timeOf(tick - this.barTicksAt(tick)));
  }

  _rejoin() {
    this.t.pause();
    this.armTick = null;
  }

  _nudge(d) {
    const all = { ...(store.get('songOffsets') || {}) };
    const v = Math.round((this.offset + d) * 100) / 100;
    if (Math.abs(v) < 1e-9) delete all[this.p.id]; else all[this.p.id] = v;
    store.set('songOffsets', all);
    this._showOffset();
    if (this.t.playing) this._rejoin();
  }

  _showOffset() {
    const v = this.offset;
    this.els.offset.textContent = `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(2)} s`;
  }

  _showRates() {
    this.els.rate.innerHTML = this.rates
      .map((r) => `<button type="button" role="radio" data-rate="${r}" aria-label="${r * 100}% speed">${r * 100}%</button>`)
      .join('');
    this._showRate();
  }

  _showRate() {
    for (const b of this.els.rate.querySelectorAll('button')) b.setAttribute('aria-checked', String(Number(b.dataset.rate) === this.rate));
    this.els.rate.hidden = this.rates.length < 2;
  }

  _applyDrums() {
    const on = this.drumsOn;
    this.engine.setDrumsOn(on);
    this.els.drums.setAttribute('aria-pressed', String(on));
    this.els.drums.textContent = on ? 'App drums on' : 'App drums off';
  }

  _note(text) { this.els.note.textContent = text; }
  _emit() { this.dispatchEvent(new Event('state')); }
}
