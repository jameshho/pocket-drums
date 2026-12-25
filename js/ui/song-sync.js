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
// `song.sync.hideVideo` plays the recording without showing the picture; false
// shows it behind the score, the falling notes and the kit (see showsVideo).
//
// With a loop range selected the drums lead instead: the recording starts just
// before the first selected bar with its sound off (under the count-in, if any),
// is heard from that bar on, and the drums loop the range seamlessly while the
// recording is sent back to the range's start for each pass.
//
// A lesson that is a passage of its song (`song.sync.fromFull`, see repo.js)
// is treated like a range selected in the full score, since the recording goes
// on past its last bar: with loop on the drums repeat it and the recording is
// sent back each pass; with loop off the recording stops with the drums.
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
const PREROLL = 0.5; // s: a loop's recording starts (silent) this far before its first bar, plus the count-in
const WRAP_AHEAD = 0.12; // s: a loop's recording is sent back this long before the drums wrap (seek time)
const LOOP_DRIFT = 0.12; // s: drift before a loop's recording is moved to the drums
const FIX_GAP = 1500; // ms: at least this long between those corrections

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
  /** els: { host, note, offset, earlier, later, rate } — note shows problems only; rate holds the speed choices */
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
    this.lag = 0; // see drift()
    this.rateAt = 0;
    this.rates = RATES; // narrowed to what the player supports once it is ready
    this.armTick = null; // tick to start from once the video gets there
    this.done = false; // the transport reached the end of the range
    this.pending = false; // transport.play() in flight
    this.stopping = false; // paused: the video may still report playing for a moment
    this.gen = 0; // counts pauses, so a start already in flight can tell it was cancelled
    this.vt = { raw: -1, value: 0, at: 0 };
    this.muted = false; // the recording's sound is off until the first bar
    this.wrapSent = false; // this pass's recording has been sent back to the loop start
    this.fixAt = 0;
    transport.addEventListener('ended', () => { if (this.active) this.done = true; });
    transport.addEventListener('loop', () => this._loopChanged());
    els.earlier.onclick = () => this._nudge(-0.02);
    els.later.onclick = () => this._nudge(0.02);
    els.rate.onclick = (e) => {
      const b = e.target.closest('button[data-rate]');
      if (b) this.setRate(Number(b.dataset.rate));
    };
    this._showRates();
  }

  available(p) { return !!(p?.song?.sync && p.model && videoId(p.song.video)); }

  /** The recording's picture is the stage's background just now. */
  get showsVideo() { return this.active && this.ready && this.p.song.sync.hideVideo === false; }

  /** A lesson was opened. */
  attach(p) {
    if (this.active) this.disable();
    this.p = p;
  }

  get songBpm() { return this.p.song.sync.bpm || this.p.model.tempo.bpm; }
  get offset() { return (store.get('songOffsets') || {})[this.p.id] || 0; }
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

  /** The recording's times for the falling notes, in real seconds, when its tempo changes. */
  _tempoMap() {
    if (!this.points) return null;
    return { time: (tick) => this.timeOf(tick) / this.rate, tick: (time) => this.tickOf(time * this.rate) };
  }

  /** The drum tempo that matches the recording at `tick` and the current speed. */
  tempoAt(tick) { return (60 / (this.sptAt(tick) * this.p.model.unitTicks)) * this.rate; }

  region() {
    const r = this.t.region();
    return { ...r, whole: r.start === 0 && r.end === this.p.model.totalTicks };
  }

  /** A lesson that is a passage of its song: the recording goes on past its last bar. */
  get passage() { return !!this.p.song.sync.fromFull; }

  /** A loop range is selected (or a passage loops): the drums lead and repeat it, the recording follows. */
  get looping() { return this.t.loop.enabled && (!this.region().whole || this.passage); }

  /** A whole passage without a count-in starts with its bar's lead-in heard, not silent. */
  get _hearLeadIn() { return this.passage && this.region().whole && !this.t.countInBars; }

  _loopChanged() {
    if (!this.active) return;
    this.t.stopAtEnd = !this.looping;
    this.wrapSent = false;
    if (!this.isPlaying()) { this.armTick = this.t.pausedPos; this.done = false; } // a new range starts at its first bar
  }

  barTicksAt(tick) {
    const ms = this.p.model.measures;
    return (ms.find((m) => tick >= m.startTick && tick < m.startTick + m.ticks) || ms[0]).ticks;
  }

  async enable() {
    if (this.active || !this.available(this.p)) return;
    this.active = true;
    this.t.tempoMap = this._tempoMap();
    this.lag = 0;
    if (this.t.playing) this.t.pause();
    this.armTick = this.t.pausedPos ?? this.region().start;
    this.done = false;
    this.t.stopAtEnd = !this.looping;
    this._showOffset();
    this.applyRate(this.savedRate);
    this._note('');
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
        playerVars: { playsinline: 1, rel: 0, controls: 0, disablekb: 1 },
        events: {
          onReady: () => { this.ready = true; this._ready(); },
          onStateChange: () => { this._checkRates(); this._emit(); },
          onApiChange: () => this.player.unloadModule?.('captions'), // no subtitles over the score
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
    this._cue(this.armTick);
    this.player.pauseVideo();
    this._emit(); // the picture can be shown now
  }

  disable() {
    if (!this.active) return;
    this.active = false;
    this.t.tempoMap = null;
    if (this.ready) { this.player.pauseVideo(); this.player.setPlaybackRate(1); }
    this._unmute();
    if (this.t.playing) this.t.pause();
    this.rate = 1; // the caller puts the practice tempo back
    this._showRate();
    this.t.stopAtEnd = false;
    this._emit();
  }

  isPlaying() {
    if (!this.active) return false;
    const s = this.ready ? this.player.getPlayerState() : -1;
    return s === PLAYING || s === BUFFERING || this.t.playing || this.pending;
  }

  toggle() { return this.isPlaying() ? this.pause() : this.play(); }

  play() {
    if (!this.ready) return;
    this.stopping = false;
    this.engine.unlock(); // inside the tap, so the drums may start later
    const r = this.region();
    if (this.armTick == null || this.armTick < r.start || this.armTick >= r.end) this.armTick = r.start;
    this.done = false;
    this.wrapSent = false;
    this._cue(this.armTick);
    if (this.looping && !this._hearLeadIn) this._mute(); // silent until the first selected bar
    this.player.playVideo();
  }

  pause() {
    this.stopping = true; // until the video says it has stopped, don't start the drums again
    this.gen++; // and a start already on its way is called off
    if (this.ready) this.player.pauseVideo();
    this._unmute();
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
    else this._cue(this.armTick);
  }

  /**
   * Jump to `tick`. While the recording plays, it is seeked to just before that
   * point and the drums re-join exactly on it; when stopped, it becomes the start.
   */
  seek(tick) {
    if (!this.active) return;
    const playing = this.isPlaying();
    this.done = false;
    if (this.ready && playing && this.looping && this.t.playing && this.t.position().tick != null) {
      // In a loop the drums carry on from the tapped beat and the recording is moved there.
      this.t.seek(tick);
      this._seek(this.timeOf(tick));
      this.fixAt = performance.now();
      this.wrapSent = false;
      this._emit();
      return;
    }
    if (this.t.playing) this.t.pause();
    this.t.pausedPos = tick;
    this.armTick = tick;
    if (!this.ready) return;
    if (playing && this.looping) {
      this._unmute();
      this.play(); // straight from the tapped beat, as from the start of a loop
      return;
    }
    if (playing) {
      this._seek(Math.max(0, this.timeOf(tick) - SEEK_LEAD * this.rate));
      this.player.playVideo();
    } else this._cue(tick);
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
    if (this.t.playing && !this.looping) this._rejoin(); // in a loop the recording is moved to the drums instead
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

  /**
   * How far the recording runs ahead of the drums, in real seconds (negative: behind).
   * The player hears the recording, so a kit hit is moved by this much before it is
   * graded against the drums' notes. 0 when the song isn't playing along.
   */
  drift() { return this.active ? this.lag : 0; }

  /** Smooths the gap between the video and the drums, measured once a frame. */
  _measureLag() {
    const ok = this.ready && this.t.playing && this.vt.hold == null && this.player.getPlayerState() === PLAYING;
    const pos = ok ? this.t.position() : null;
    if (pos?.tick == null) return;
    const d = (this._videoTime() - this.timeOf(pos.tick)) / this.rate;
    if (Math.abs(d) > 0.3) return; // a seek or rejoin under way
    this.lag += (d - this.lag) * 0.15;
  }

  /**
   * Real seconds until the drums come in while the recording plays the bars before
   * them (its intro, or the lead-in to a practice range), or null when they aren't waiting.
   */
  leadIn() {
    if (!this.active || !this.ready || this.vt.hold != null || this.player.getPlayerState() !== PLAYING) return null;
    if (this.t.playing) {
      const pos = this.t.position();
      if (!pos.preroll) return null;
      return (-this.t.countIn.ticks - this.t.LAt(this.engine.audibleTime())) * this.t._spt;
    }
    const vt = this._videoTime();
    const r = this.region();
    const from = this.armTick ?? r.start;
    if (this.tickOf(vt) > from) return null; // joining mid-song: no wait
    const countIn = this.looping && this.armTick != null ? this._countInSec(from, this.t.countInBars) : 0;
    const lead = (this.timeOf(from) - vt) / this.rate - countIn;
    return lead > 0 ? lead : null;
  }

  /** Called every animation frame. */
  frame() {
    if (!this.active || !this.ready) return;
    this._measureLag();
    if (this.stopping) {
      // Paused: the player takes a moment to say so, and meanwhile looks as if it still plays.
      const s = this.player.getPlayerState();
      if (s === PLAYING || s === BUFFERING) return;
      this.stopping = false;
    }
    if (this.looping && this.t.playing) { this._followDrums(); return; }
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
      this._unmute();
      if (Math.abs(vt - this.timeOf(pos.tick)) / this.rate > MAX_DRIFT) { this._rejoin(); return; } // in real seconds
      if (this.points) {
        // Follow the recording's tempo, segment by segment, and ease out what a change left behind (up to 3%).
        const ease = Math.abs(this.lag) < 0.006 ? 0 : Math.round(Math.max(-0.03, Math.min(0.03, this.lag / 2)) * 400) / 400;
        const want = this.tempoAt(this.t.cursorPos ?? pos.tick) * (1 + ease);
        if (Math.abs(want - this.t.bpm) > 0.005) this.t.setTempo(want, true);
      }
      return;
    }
    if (this.pending || this.vt.hold != null) return; // hold: the video hasn't moved since a seek yet

    // The drums are waiting for the video.
    const endOfRange = this.done || tick >= r.end;
    if (endOfRange && (this.done || this.armTick == null)) {
      if (tick < r.end - this.barTicksAt(r.start)) this.done = false; // seeked back
      else if (this.done && this.passage) { this.player.pauseVideo(); this._emit(); } // the passage is over: stop with the drums
      return; // past the end of the song: let the recording play out
    }
    if (this.armTick == null && !this.looping && tick < r.start - 2 * this.barTicksAt(r.start)) {
      // Seeked well before the range: jump to just before it.
      this.armTick = r.start;
      this._cue(r.start);
      return;
    }
    let from = this.armTick ?? Math.max(r.start, tick);
    if (from < r.start || from >= r.end) from = r.start;
    if (this.points) {
      const want = this.tempoAt(from);
      if (Math.abs(want - this.t.bpm) > 0.005) this.t.setTempo(want, true);
    }
    // In a loop the count-in plays over the silent start of the recording.
    let countIn = this.looping && this.armTick != null ? this.t.countInBars : 0; // not when re-joining
    let until = (this.timeOf(from) - vt) / this.rate; // real seconds until `from` sounds in the video
    if (until > ARM_AHEAD + this._countInSec(from, countIn)) return; // still in the lead-in
    if (until < START_AHEAD / 2) {
      from = this.tickOf(vt + START_AHEAD * this.rate);
      until = START_AHEAD;
      countIn = 0;
      if (from >= r.end) return;
    }
    this.armTick = null;
    this.startedFrom = from;
    this.pending = true;
    const gen = this.gen;
    this.t.play({ from, at: this.engine.audibleTime() + until, countIn }).finally(() => {
      this.pending = false;
      if (gen !== this.gen && this.t.playing) {
        // Paused while the drums were starting: stay paused, ready to start from the same place.
        this.t.pause();
        this.t.pausedPos = null;
        this.armTick = from;
      }
      this._emit();
    });
  }

  /** In a loop the drums lead: keep the recording with them, and send it back to the start for each pass. */
  _followDrums() {
    const pos = this.t.position();
    if (pos.tick == null) return; // count-in
    this._unmute();
    if (this.points) {
      const want = this.tempoAt(this.t.cursorPos ?? pos.tick);
      if (Math.abs(want - this.t.bpm) > 0.005) this.t.setTempo(want, true);
    }
    const r = this.region();
    const left = (r.end - pos.tick) * this.t.secPerTick; // real seconds to the end of this pass
    if (left > 2 * WRAP_AHEAD) this.wrapSent = false;
    else if (left <= WRAP_AHEAD && !this.wrapSent) {
      this.wrapSent = true;
      this._seek(this.timeOf(r.start));
      this.player.playVideo();
      this.fixAt = performance.now();
      return;
    }
    if (this.player.getPlayerState() !== PLAYING) return; // buffering: the drums keep going
    const vt = this._videoTime();
    if (this.vt.hold != null || this.wrapSent || performance.now() - this.fixAt < FIX_GAP) return;
    const want = this.timeOf(pos.tick);
    if (Math.abs(vt - want) / this.rate > LOOP_DRIFT) {
      this._seek(want + 0.05 * this.rate); // a little ahead: the seek takes a moment
      this.fixAt = performance.now();
    }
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

  /** Puts the recording where playing from `tick` starts: a bar early for the whole song, just before it for a loop. */
  _cue(tick) {
    if (!this.looping || this._hearLeadIn) { this._seek(this._leadIn(tick)); return; }
    const lead = (PREROLL + this._countInSec(tick, this.t.countInBars)) * this.rate;
    this._seek(Math.max(0, this.timeOf(tick) - lead));
  }

  /** Real seconds of `bars` count-in bars before `tick`. */
  _countInSec(tick, bars) { return bars * this.barTicksAt(tick) * this.t.secPerTick; }

  _mute() { if (!this.muted) { this.player.mute(); this.muted = true; } }
  _unmute() { if (this.muted) { this.player?.unMute(); this.muted = false; } }

  /** Where to start the video so one bar plays before `tick` (a full score's intro, from the top). */
  _leadIn(tick) {
    if (tick <= 0 && !this.p.song.sync.fromFull) return 0; // a lesson from mid-song gets a bar's lead-in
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
    if (this.t.playing && !this.looping) this._rejoin();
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
    this.dispatchEvent(new Event('rate')); // the speeds on offer changed
  }

  _showRate() {
    for (const b of this.els.rate.querySelectorAll('button')) b.setAttribute('aria-checked', String(Number(b.dataset.rate) === this.rate));
  }

  /** Problems only (offline, video can't be played): a short message over the score. */
  _note(text) {
    const n = this.els.note;
    clearTimeout(this._noteTimer);
    n.textContent = text;
    n.hidden = !text;
    if (text) this._noteTimer = setTimeout(() => (n.hidden = true), 6000);
  }
  _emit() { this.dispatchEvent(new Event('state')); }
}
