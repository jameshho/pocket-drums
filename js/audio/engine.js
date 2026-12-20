// Audio engine: loads a sample kit described by samples/kit.json and plays
// velocity-layered, round-robin hits at precise AudioContext times.
// It knows nothing about patterns or notation.

export const CHANNELS = [
  { id: 'kick', name: 'Kick' },
  { id: 'snare', name: 'Snare' },
  { id: 'hihat', name: 'Hi-Hat' },
  { id: 'toms', name: 'Toms' },
  { id: 'ride', name: 'Ride' },
  { id: 'crash', name: 'Crash' },
  { id: 'click', name: 'Click', utility: true },
];

const MASTER_GAIN = 0.9;

export class AudioEngine {
  constructor() {
    this.ctx = null;
    this.kit = null;
    this.instruments = {}; // id -> {layers: AudioBuffer[][], node, channel, rr}
    this.channels = {};
    this.mix = Object.fromEntries(CHANNELS.map((c) => [c.id, { volume: c.id === 'click' ? 0.7 : 0.8, mute: false, solo: false }]));
    this.voices = new Set();
    this.chokeOf = {};
    this.chokeVoices = {};
    this.clickBuffers = null;
    this.ready = false;
    this.allMuted = false;
    this.onInterrupt = null; // called when the system takes the audio away (call, other app, page hidden)
  }

  ensureContext() {
    if (this.ctx) return this.ctx;
    const AC = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AC({ latencyHint: 'interactive' });
    const ctx = this.ctx;
    this.sleeping = false;
    // iOS reports 'interrupted' (Safari) or 'suspended' when a call or another app takes the
    // audio; anything scheduled would then play late or not at all, so let the app pause.
    ctx.onstatechange = () => {
      const lost = () => ctx === this.ctx && ctx.state !== 'running' && !this.sleeping;
      if (!lost()) return;
      if (performance.now() < (this.routeUntil || 0)) {
        // Only the mic opening or closing: carry on, unless the audio really is gone.
        ctx.resume().catch(() => {});
        setTimeout(() => { if (lost()) this.onInterrupt?.(); }, 800);
      } else this.onInterrupt?.();
    };

    this.master = ctx.createGain();
    this.master.gain.value = this.allMuted ? 0 : MASTER_GAIN;
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -8; comp.knee.value = 6; comp.ratio.value = 3;
    comp.attack.value = 0.003; comp.release.value = 0.12;
    this.master.connect(comp).connect(ctx.destination);

    // Small room: short generated impulse response on a send bus.
    this.bus = ctx.createGain();
    this.bus.gain.value = this.drumsOn === false ? 0 : 1;
    this.bus.connect(this.master);
    const verb = ctx.createConvolver();
    verb.buffer = this._roomImpulse(0.9);
    const send = ctx.createGain();
    send.gain.value = 0.14;
    this.bus.connect(send).connect(verb).connect(this.master);
    // Your own strokes (the computer keyboard as a kit): heard even when the app's drums are muted.
    this.kitBus = ctx.createGain();
    this.kitBus.connect(this.master);
    this.kitBus.connect(send);

    for (const c of CHANNELS) {
      const g = ctx.createGain();
      g.connect(c.id === 'click' ? this.master : this.bus);
      this.channels[c.id] = g;
    }
    this._applyMix();
    this.clickBuffers = { hi: this._click(1760, 0.9), lo: this._click(1180, 0.6) };
    for (const inst of Object.values(this.instruments)) this._wire(inst); // after a rebuild
    return ctx;
  }

  /** The mic is about to open or close: on iOS that interrupts the audio for a moment. */
  expectRouteChange(ms = 2000) { this.routeUntil = performance.now() + ms; }

  /** An instrument's level and pan nodes, into its mixer channel. */
  _wire(inst) {
    const ctx = this.ctx;
    inst.node = ctx.createGain();
    inst.node.gain.value = inst.def.level ?? 1;
    let out = inst.node;
    if (ctx.createStereoPanner) {
      const pan = ctx.createStereoPanner();
      pan.pan.value = inst.def.pan ?? 0;
      inst.node.connect(pan);
      out = pan;
    }
    out.connect(this.channels[inst.def.channel] || this.bus);
    inst.kitNode = ctx.createGain();
    inst.kitNode.gain.value = inst.def.level ?? 1;
    inst.kitNode.connect(this.kitBus);
  }

  /**
   * The app can't be seen (screen locked, another app or tab, closing): silence
   * everything and hand the audio hardware back, so nothing plays in the background.
   * The next unlock() (a tap on Play) wakes it.
   */
  sleep() {
    if (!this.ctx) return;
    this.stopAll(0.01);
    this.sleeping = true;
    if (this.ctx.state === 'running') this.ctx.suspend().catch(() => {});
  }

  /** Mute or unmute everything the app plays: drums and the metronome click. */
  setAllMuted(on) {
    this.allMuted = on;
    if (this.master) this.master.gain.setTargetAtTime(on ? 0 : MASTER_GAIN, this.ctx.currentTime, 0.015);
  }

  /** Mute or unmute every drum (the metronome click stays on). */
  setDrumsOn(on) {
    this.drumsOn = on;
    if (this.bus) this.bus.gain.setTargetAtTime(on ? 1 : 0, this.ctx.currentTime, 0.02);
  }

  /** Must be called from a user gesture (iOS). */
  async unlock() {
    this.ensureContext();
    try { if (navigator.audioSession && navigator.audioSession.type !== 'play-and-record') navigator.audioSession.type = 'playback'; } catch {} // recording (ui/recorder.js) needs the mic
    this.sleeping = false;
    if (this.ctx.state !== 'running') await this._wake();
    const ctx = this.ctx; // _wake() may have replaced it
    const src = ctx.createBufferSource();
    src.buffer = ctx.createBuffer(1, 1, ctx.sampleRate);
    src.connect(ctx.destination);
    src.start();
  }

  /**
   * Resume the context. After the phone was locked or a call, iOS can leave it
   * 'interrupted' so resume() hangs or fails; then start a fresh context (the
   * decoded samples are kept) so the drums are never silent.
   */
  async _wake() {
    // Already interrupted: start the new context now, while still inside the tap.
    if (this.ctx.state === 'interrupted' || this.ctx.state === 'closed') this._rebuild();
    const ctx = this.ctx;
    const ok = await Promise.race([
      ctx.resume().then(() => ctx.state === 'running', () => false),
      new Promise((r) => setTimeout(() => r(false), 600)),
    ]);
    if (ok || ctx.state === 'running' || ctx !== this.ctx) return;
    this._rebuild();
    await this.ctx.resume().catch(() => {});
  }

  _rebuild() {
    console.warn('Audio did not resume; starting a new audio context');
    const old = this.ctx;
    this.voices.clear();
    Object.values(this.chokeVoices).forEach((v) => v.clear());
    old.onstatechange = null;
    if (old.state !== 'closed') old.close().catch(() => {});
    this.ctx = null;
    this.ensureContext();
    this.ctx.resume().catch(() => {}); // inside the tap when called from one
  }

  async loadKit(url, onProgress = () => {}) {
    const ctx = this.ensureContext();
    const res = await fetch(url, { cache: 'no-cache' });
    const kit = await res.json();
    this.kit = kit;
    const base = new URL(kit.baseUrl, new URL(url, location.href));
    const jobs = [];
    for (const [id, def] of Object.entries(kit.instruments)) {
      const inst = { def, channel: def.channel, layers: def.layers.map((l) => new Array(l.length)), last: {} };
      this._wire(inst);
      this.instruments[id] = inst;
      def.layers.forEach((files, li) => files.forEach((f, fi) => jobs.push({ inst, li, fi, url: new URL(f, base).href })));
    }
    for (const [group, ids] of Object.entries(kit.chokeGroups || {})) {
      ids.forEach((id) => (this.chokeOf[id] = group));
      this.chokeVoices[group] = new Set();
    }
    let done = 0;
    const failures = [];
    const worker = async () => {
      while (jobs.length) {
        const j = jobs.shift();
        try {
          const data = await (await fetch(j.url)).arrayBuffer();
          j.inst.layers[j.li][j.fi] = await new Promise((ok, err) => {
            const p = ctx.decodeAudioData(data, ok, err); // callback form for older Safari
            if (p && p.catch) p.catch(err);
          });
        } catch (e) {
          failures.push(j.url);
        }
        onProgress(++done / total);
      }
    };
    const total = jobs.length;
    await Promise.all(Array.from({ length: 6 }, worker));
    // Drop any samples that failed to decode so playback never throws.
    for (const inst of Object.values(this.instruments)) {
      inst.layers = inst.layers.map((l) => l.filter(Boolean)).filter((l) => l.length);
    }
    this.ready = true;
    if (failures.length) console.warn(`${failures.length} samples failed to load`, failures);
    return { failures };
  }

  /** Context time currently reaching the speakers. */
  audibleTime() {
    const c = this.ctx;
    if (!c) return 0;
    if (c.getOutputTimestamp) {
      const ts = c.getOutputTimestamp();
      if (ts.contextTime > 0 && ts.performanceTime > 0) {
        const t = ts.contextTime + (performance.now() - ts.performanceTime) / 1000;
        // While the output changes (the mic opening, headphones) this can be far off for a
        // moment, and the score would jump there: believe it only near the context's own clock.
        if (t <= c.currentTime + 0.1 && t >= c.currentTime - 1) return t;
      }
    }
    return c.currentTime - (c.outputLatency || c.baseLatency || 0);
  }

  /** Your own stroke, now: through its own bus, so it sounds when the app's drums are off. */
  strike(sound, velocity = 0.8) {
    if (!this.ctx || !this.kitBus) return;
    this.hit(sound, this.ctx.currentTime, velocity, true);
  }

  hit(sound, time, velocity, own = false) {
    const inst = this.instruments[sound];
    if (!inst || !inst.layers.length) return;
    const ctx = this.ctx;
    const v = Math.max(0.02, Math.min(1, velocity * (0.97 + Math.random() * 0.06)));
    const n = inst.layers.length;
    const li = Math.min(n - 1, Math.floor(Math.pow(v, 1.25) * n));
    const layer = inst.layers[li];
    let ri = Math.floor(Math.random() * layer.length);
    if (layer.length > 1 && ri === inst.last[li]) ri = (ri + 1) % layer.length;
    inst.last[li] = ri;

    // Choke: a new hi-hat hit closes any ringing open hat.
    const group = this.chokeOf[sound];
    if (group) {
      for (const voice of this.chokeVoices[group]) {
        if (voice.start < time) {
          voice.gain.gain.setTargetAtTime(0, time, 0.018);
          try { voice.src.stop(time + 0.2); } catch {}
          this.chokeVoices[group].delete(voice);
        }
      }
    }

    const src = ctx.createBufferSource();
    src.buffer = layer[ri];
    const gain = ctx.createGain();
    gain.gain.value = 0.42 + 0.58 * v;
    src.connect(gain).connect(own && inst.kitNode ? inst.kitNode : inst.node);
    src.start(Math.max(time, ctx.currentTime));
    const voice = { src, gain, start: time };
    this.voices.add(voice);
    if (group && (sound === 'hh-open' || sound === 'hh-half')) this.chokeVoices[group].add(voice);
    src.onended = () => {
      this.voices.delete(voice);
      if (group) this.chokeVoices[group].delete(voice);
      gain.disconnect();
    };
  }

  click(time, accent) {
    const ctx = this.ctx;
    const src = ctx.createBufferSource();
    src.buffer = accent ? this.clickBuffers.hi : this.clickBuffers.lo;
    src.connect(this.channels.click);
    src.start(Math.max(time, ctx.currentTime));
    const voice = { src, gain: null, start: time };
    this.voices.add(voice);
    src.onended = () => this.voices.delete(voice);
  }

  /** Stop everything: cancel future hits, fade ringing ones. */
  stopAll(fade = 0.08) {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    for (const v of this.voices) {
      try {
        if (v.start > now) v.src.stop();
        else if (v.gain) { v.gain.gain.cancelScheduledValues(now); v.gain.gain.setTargetAtTime(0, now, fade / 3); v.src.stop(now + fade * 2); }
      } catch {}
    }
    this.voices.clear();
    Object.values(this.chokeVoices).forEach((s) => s.clear());
  }

  // ---- Mixer ----
  setChannel(id, patch) {
    Object.assign(this.mix[id], patch);
    this._applyMix();
  }

  _applyMix() {
    if (!this.ctx) return;
    const anySolo = CHANNELS.some((c) => !c.utility && this.mix[c.id].solo);
    for (const c of CHANNELS) {
      const m = this.mix[c.id];
      let g = m.mute ? 0 : m.volume;
      if (anySolo && !c.utility && !m.solo) g = 0;
      const gain = this.channels[c.id].gain;
      gain.setTargetAtTime(g * g * 1.6, this.ctx.currentTime, 0.015);
    }
  }

  // ---- Generated utility sounds ----
  _click(freq, amp) {
    const ctx = this.ctx;
    const len = Math.round(ctx.sampleRate * 0.06);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      const t = i / ctx.sampleRate;
      d[i] = amp * Math.exp(-t * 70) * (Math.sin(2 * Math.PI * freq * t) + 0.35 * Math.sin(2 * Math.PI * freq * 2.01 * t));
    }
    return buf;
  }

  _roomImpulse(seconds) {
    const ctx = this.ctx;
    const len = Math.round(ctx.sampleRate * seconds);
    const buf = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) {
      const d = buf.getChannelData(ch);
      let lp = 0;
      for (let i = 0; i < len; i++) {
        const t = i / ctx.sampleRate;
        lp += 0.35 * ((Math.random() * 2 - 1) - lp); // gentle low-pass for a warmer room
        d[i] = lp * Math.exp(-t * 7.5) * (t < 0.008 ? t / 0.008 : 1);
      }
    }
    return buf;
  }
}
