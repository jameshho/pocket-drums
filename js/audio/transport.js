// Transport: look-ahead scheduler that plays a compiled pattern model through
// the AudioEngine. Handles tempo, measure looping, count-in and metronome.
// Emits 'wrap' each time playback reaches the end of the loop range and repeats.
// A new loop range chosen while playing, away from where playback is, takes over at
// the next bar line: the notes already queued finish, then the new range starts.
//
// Time model: a monotonically increasing "linear tick" L. L < 0 is the
// count-in; L >= 0 maps onto pattern ticks via posOf(), which wraps inside the
// loop region. Audio time <-> L is linear around an anchor so tempo can change
// mid-playback without glitches.

const LOOKAHEAD = 0.14; // seconds scheduled ahead
const INTERVAL = 25; // ms between scheduler runs

function makeTicker(fn) {
  try {
    const src = `let id;onmessage=e=>{clearInterval(id);if(e.data>0)id=setInterval(()=>postMessage(0),e.data)}`;
    const w = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
    w.onmessage = fn;
    return { start: () => w.postMessage(INTERVAL), stop: () => w.postMessage(0) };
  } catch {
    let id;
    return { start: () => { clearInterval(id); id = setInterval(fn, INTERVAL); }, stop: () => clearInterval(id) };
  }
}

export class Transport extends EventTarget {
  constructor(engine) {
    super();
    this.engine = engine;
    this.model = null;
    this.bpm = 90;
    this.loop = { enabled: true, start: 0, end: 0 };
    this.countInBars = 0;
    this.metronome = false;
    this.playing = false;
    this._past = []; // the last few tempos: { anchorTime, anchorL, spt }
    this.tempoMap = null; // { time(tick), tick(time) }: a recording's own timing, in real seconds
    this.pausedPos = null;
    this.stopAtEnd = false; // play the loop range once, then end (used with the song video)
    this.ticker = makeTicker(() => this._schedule());
  }

  setModel(model) {
    this.stop();
    this.model = model;
    this.loop = { enabled: this.loop.enabled, start: 0, end: model.measures.length - 1 };
    this.pausedPos = null;
    this._clearSwitch();
  }

  get secPerTick() { return 60 / (this.bpm * this.model.unitTicks); }

  /** The range playing now: the chosen loop, or the previous one until a pending change takes over. */
  region(loop = this._live || this.loop) {
    const ms = this.model.measures;
    if (!loop.enabled) return { start: 0, end: this.model.totalTicks, loop: false };
    const a = ms[loop.start], b = ms[loop.end];
    return { start: a.startTick, end: b.startTick + b.ticks, loop: !this.stopAtEnd };
  }

  _wrap(raw, r = this.region()) {
    if (r.loop) {
      if (raw >= r.end) raw = r.start + ((raw - r.end) % (r.end - r.start));
      return raw;
    }
    return raw < r.end ? raw : null;
  }

  posOf(L) {
    if (L < 0) return null;
    const p = this._prev; // just before a loop change took over: the old mapping
    if (p && L < p.L) return this._wrap(p.basePos + (L - p.baseL), this.region(p.loop));
    return this._wrap(this.basePos + (L - this.baseL));
  }
  timeOfL(L) { return this.anchorTime + (L - this.anchorL) * this._spt; }
  LAt(time) {
    // Just after a tempo change the audible time is still before it: use the tempo of then.
    for (let i = this._past.length - 1; i >= 0 && time < (this._past[i + 1]?.anchorTime ?? this.anchorTime); i--) {
      const a = this._past[i];
      if (i === 0 || time >= a.anchorTime) return a.anchorL + (time - a.anchorTime) / a.spt;
    }
    return this.anchorL + (time - this.anchorTime) / this._spt;
  }

  /** Where the scheduler is, a moment ahead of what is heard: a new tempo takes effect here. */
  get cursorPos() { return this.playing && Number.isFinite(this.cursorL) ? this.posOf(this.cursorL) : null; }

  /** exact: keep a fractional tempo (the song video's playback rate times its tempo). */
  setTempo(bpm, exact = false) {
    bpm = Math.max(15, Math.min(240, exact ? bpm : Math.round(bpm)));
    if (this.playing) {
      // Re-anchor at the scheduler cursor so already-queued audio stays valid.
      const L = Number.isFinite(this.cursorL) ? this.cursorL : this.LAt(this.engine.ctx.currentTime);
      const at = this.timeOfL(L);
      if (at > this.anchorTime) this._past = [...this._past.slice(-7), { anchorTime: this.anchorTime, anchorL: this.anchorL, spt: this._spt }];
      this.anchorTime = at;
      this.anchorL = L;
      this.bpm = bpm;
      this._spt = this.secPerTick;
    } else this.bpm = bpm;
    this._emit('tempo');
  }

  /**
   * Change the loop range. While playing: if playback is inside the new range it carries
   * on and simply wraps at the new end; if not, the new range starts at the next bar line
   * (the queued notes play out, nothing overlaps). Calls before then (a drag still moving)
   * just update the range that will take over.
   */
  setLoop(patch) {
    const ms = this.model.measures.length;
    const next = { ...this.loop, ...patch };
    const moved = next.start !== this.loop.start || next.enabled !== this.loop.enabled;
    next.start = Math.max(0, Math.min(ms - 1, next.start));
    next.end = Math.max(next.start, Math.min(ms - 1, next.end));
    if (this.playing && this.cursorL < 0) {
      // During the count-in: start inside the new range.
      this.loop = next;
      this._clearSwitch();
      const r = this.region();
      if (this.basePos < r.start || this.basePos >= r.end) this.basePos = r.start;
    } else if (this.playing && Number.isFinite(this.cursorL)) {
      const pos = this.posOf(this.cursorL); // under the range playing now
      const live = this._live || this.loop;
      this.loop = next;
      const r = this.region(next);
      if (pos != null && pos >= r.start && pos < r.end) {
        const prev = { L: this.cursorL, baseL: this.baseL, basePos: this.basePos, loop: live };
        this._clearSwitch();
        this._prev = prev; // audio already queued before the cursor follows the old range
        this.baseL = this.cursorL;
        this.basePos = pos;
      } else if (this._switchL == null) {
        const m = this.model.measures.find((x) => pos >= x.startTick && pos < x.startTick + x.ticks);
        const into = m ? pos - m.startTick : 0;
        this._live = live;
        this._switchL = this.cursorL + (m && into > 1e-6 ? m.ticks - into : 0);
        this._prev = null;
      }
    } else {
      this.loop = next;
      if (this.pausedPos != null) {
        // A new range plays from its first bar.
        const r = this.region();
        if (moved || this.pausedPos < r.start || this.pausedPos >= r.end) this.pausedPos = null;
      }
    }
    this._emit('loop');
  }

  /**
   * opts.from: tick to start at (default: the paused position or the range start).
   * opts.at: audio-context time at which `from` should be heard; skips the count-in
   * unless opts.countIn (bars) asks for one, which then ends exactly at `at`.
   */
  async play(opts = {}) {
    if (this.playing || !this.model || !this.engine.ready) return;
    await this.engine.unlock();
    if (this.playing) return;
    const ctx = this.engine.ctx;
    const r = this.region();
    const startPos = opts.from ?? this.pausedPos ?? r.start;
    const m = this.model.measures.find((x) => startPos >= x.startTick && startPos < x.startTick + x.ticks) || this.model.measures[0];
    const bars = opts.countIn ?? (opts.at != null ? 0 : this.countInBars);
    this.countIn = { ticks: m.ticks * bars, measure: m, bars };
    this._spt = this.secPerTick;
    this._past = [];
    this.anchorL = -this.countIn.ticks;
    if (opts.at == null) this.anchorTime = ctx.currentTime + 0.08;
    else if (bars) this.anchorTime = opts.at - this.countIn.ticks * this._spt; // clicks already due are skipped
    else this.anchorTime = Math.max(opts.at, ctx.currentTime + 0.01);
    this.cursorL = Math.max(this.anchorL, this.LAt(ctx.currentTime));
    this.baseL = 0;
    this.basePos = startPos;
    this._clearSwitch();
    this.endL = null;
    this.wrapL = -Infinity;
    this.playing = true;
    this._emit('start'); // before any note is scheduled
    this.ticker.start();
    this._schedule();
    this._emit('state');
  }

  /**
   * Move the play position to `tick`. While playing, the queued notes are dropped
   * and playback carries on from `tick` straight away (a count-in in progress is cut short);
   * when stopped, `tick` becomes the start position.
   */
  seek(tick) {
    if (!this.model) return;
    if (!this.playing) { this.pausedPos = tick; this._emit('seek'); return; }
    this.engine.stopAll(0.02);
    const L = Math.max(0, this.LAt(this.engine.ctx.currentTime + 0.04));
    this._clearSwitch();
    this.baseL = L;
    this.basePos = tick;
    this.cursorL = L;
    this.endL = null;
    this._emit('jump'); // before the notes from the new position are scheduled
    this._schedule();
    this._emit('seek');
  }

  pause() {
    if (!this.playing) return;
    const L = this.LAt(this.engine.audibleTime());
    const pos = L >= 0 ? this.posOf(L) : null;
    this.pausedPos = pos == null ? null : pos;
    this._halt();
  }

  stop() {
    this.pausedPos = null;
    if (this.playing) this._halt();
    else this._emit('state');
  }

  restart() {
    const was = this.playing;
    this.stop();
    if (was) this.play();
  }

  toggle() { return this.playing ? this.pause() : this.play(); }

  _halt() {
    if (this._live) {
      // Paused before a new range took over: it starts from its first bar.
      this._clearSwitch();
      const r = this.region();
      if (this.pausedPos != null && (this.pausedPos < r.start || this.pausedPos >= r.end)) this.pausedPos = null;
    }
    this._clearSwitch();
    this.playing = false;
    this.ticker.stop();
    this.engine.stopAll();
    this._emit('state');
  }

  /** Current audible position for the UI. */
  position() {
    if (!this.playing) {
      return { playing: false, tick: this.pausedPos, countIn: null };
    }
    const L = this.LAt(this.engine.audibleTime());
    if (this.endL != null && L >= this.endL) {
      this.stop();
      this._emit('ended');
      return { playing: false, tick: null, countIn: null };
    }
    if (L < 0) {
      if (L < -this.countIn.ticks) return { playing: true, tick: null, countIn: null, preroll: true };
      const into = L + this.countIn.ticks;
      const m = this.countIn.measure;
      const within = into % m.ticks;
      const bar = Math.floor(into / m.ticks);
      let beat = 0;
      m.groups.forEach((g, i) => { if (within >= g.start) beat = i; });
      return { playing: true, tick: null, countIn: { beat: beat + 1, bar: bar + 1, bars: this.countIn.bars, beats: m.groups.length } };
    }
    // Just after a jump the audible time can still be before the new base: show the base.
    // (Just after a loop change took over, posOf still knows the old range.)
    return { playing: true, tick: this.posOf(this._prev && L < this.baseL ? L : Math.max(L, this.baseL)), countIn: null };
  }

  /**
   * Events and beats around the audible position, in seconds relative to "now"
   * (negative = already sounded). Follows looping exactly like the scheduler.
   * When stopped, previews from the paused position / loop start.
   * With a tempoMap (a recording whose tempo changes), what is ahead is spaced by its times.
   */
  window(pastSec, aheadSec) {
    const model = this.model;
    if (!model) return null;
    const playing = this.playing;
    const spt = playing ? this._spt : this.secPerTick;
    let Lnow, baseL, basePos;
    if (playing) {
      Lnow = this.LAt(this.engine.audibleTime());
      baseL = this.baseL; basePos = this.basePos;
    } else {
      Lnow = 0; baseL = 0; basePos = this.pausedPos ?? this.region().start;
    }
    const events = [], beats = [];
    let l = Math.max(Lnow - pastSec / spt, 0);
    const L1 = Lnow + aheadSec / spt;
    // Mappings from linear ticks to pattern ticks, in order: before a loop change took
    // over (just played), now, and after a pending change takes over.
    const maps = [];
    const prev = playing && this._prev;
    if (prev) maps.push({ until: prev.L, baseL: prev.baseL, basePos: prev.basePos, r: this.region(prev.loop) });
    const sw = playing ? this._switchL : null;
    maps.push({ until: sw ?? Infinity, baseL, basePos, r: this.region() });
    if (sw != null) maps.push({ until: Infinity, baseL: sw, basePos: this.region(this.loop).start, r: this.region(this.loop) });
    let r = this.region();
    let guard = 0;
    const map = this.tempoMap;
    let ahead = Math.max(0, -Lnow) * spt; // seconds from now to l, once l is past now
    while ((map && l >= Lnow ? ahead < aheadSec - 1e-6 : l < L1) && guard++ < 64) {
      const mp = maps.find((x) => l < x.until - 1e-6) || maps[maps.length - 1];
      r = mp.r;
      const pos = this._wrap(mp.basePos + (l - mp.baseL), r);
      if (pos == null) break;
      const mapped = map && l >= Lnow;
      const span = mapped ? map.tick(map.time(pos) + aheadSec - ahead) - pos : (map ? Lnow : L1) - l;
      const chunk = Math.min(span, r.end - pos, mp.until - l);
      const hi = pos + chunk;
      if (mapped) {
        const t0 = map.time(pos) - ahead;
        for (const e of model.events) if (e.tick >= pos && e.tick < hi) events.push({ dt: map.time(e.tick) - t0, e });
        for (const b of model.beats) if (b.tick >= pos && b.tick < hi) beats.push({ dt: map.time(b.tick) - t0, b });
        ahead += map.time(hi) - map.time(pos);
        l += chunk;
        if (!r.loop && hi >= r.end) break;
        continue;
      }
      for (const e of model.events) if (e.tick >= pos && e.tick < hi) events.push({ dt: (l + e.tick - pos - Lnow) * spt, e });
      for (const b of model.beats) if (b.tick >= pos && b.tick < hi) beats.push({ dt: (l + b.tick - pos - Lnow) * spt, b });
      l += chunk;
      if (!r.loop && hi >= r.end) break;
    }
    return { playing, spt, events, beats, part: this.part || null };
  }

  _schedule() {
    if (!this.playing) return;
    const ctx = this.engine.ctx;
    const horizonL = this.LAt(ctx.currentTime + LOOKAHEAD);
    let l = this.cursorL;
    const model = this.model;
    while (l < horizonL) {
      if (this._switchL != null && l >= this._switchL - 1e-6) this._takeOver(this._switchL);
      if (l < 0) {
        const end = Math.min(0, horizonL);
        const m = this.countIn.measure;
        for (let b = 0; b < this.countIn.bars; b++) {
          m.groups.forEach((g, i) => {
            const at = -this.countIn.ticks + b * m.ticks + g.start;
            if (at >= l && at < end) this.engine.click(this.timeOfL(at), i === 0);
          });
        }
        l = end;
        continue;
      }
      const pos = this.posOf(l);
      if (pos == null) break;
      const r = this.region();
      const chunk = Math.min(horizonL - l, r.end - pos, this._switchL != null ? this._switchL - l : Infinity);
      const hi = pos + chunk;
      for (const e of model.events) {
        if (e.tick < pos || e.tick >= hi) continue;
        const t = this.timeOfL(l + (e.tick - pos));
        // quiet(e): a note the app leaves for the player (the coach's hands- or feet-only
        // rounds; this.part names their lanes, for the lanes view). It isn't sounded, but
        // the judge still expects it.
        if (this.quiet?.(e)) { this.onNote?.(e, t); continue; }
        if (e.grace) {
          const gap = Math.min(0.032, this._spt * model.unitTicks * 0.08);
          const n = e.grace === 'dr' ? 2 : 1;
          for (let k = n; k >= 1; k--) this.engine.hit(e.sound, t - gap * k * (n === 2 ? 0.75 : 1), e.graceVelocity * (e.velocity + 0.2));
        }
        this.engine.hit(e.sound, t, e.velocity);
        this.onNote?.(e, t); // the kit judge expects this note at t
        if (e.buzz) {
          // Buzz (multiple-bounce) stroke: quiet, fading bounces through the written
          // note value, up to the length a pressed stroke rings (about 0.4 s).
          const len = Math.min(e.buzz * this._spt, 0.4);
          const n = Math.max(2, Math.round(len / 0.03));
          for (let k = 1; k < n; k++) this.engine.hit(e.sound, t + (len * k) / n, e.velocity * (0.5 - 0.22 * (k / n)));
        }
      }
      if (this.metronome) {
        for (const b of model.beats) {
          if (b.tick >= pos && b.tick < hi) this.engine.click(this.timeOfL(l + (b.tick - pos)), b.downbeat);
        }
      }
      l += chunk;
      if (r.loop && hi >= r.end - 1e-6 && !(l < this.wrapL + 1)) {
        // One pass through the loop range is done. Listeners may change the
        // tempo here: setTempo re-anchors at the cursor, i.e. on the boundary.
        this.wrapL = l;
        this.cursorL = l;
        this._emit('wrap');
      }
      if (!r.loop && hi >= r.end) {
        this.endL = l + model.unitTicks * 0.25; // let the last notes ring briefly before stopping
        l = Infinity;
        break;
      }
    }
    this.cursorL = Math.max(this.cursorL, Math.min(l, horizonL));
    if (l === Infinity) this.cursorL = Infinity;
  }

  /** A pending loop change takes over at linear tick L: the new range plays from its first bar. */
  _takeOver(L) {
    this._prev = { L, baseL: this.baseL, basePos: this.basePos, loop: this._live };
    this._live = null;
    this._switchL = null;
    this.baseL = L;
    this.basePos = this.region().start;
    this.wrapL = L;
    this._emit('loop');
  }

  _clearSwitch() { this._live = null; this._switchL = null; this._prev = null; }

  _emit(type) { this.dispatchEvent(new Event(type)); }
}
