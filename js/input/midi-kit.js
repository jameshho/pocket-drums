// An electronic drum kit over USB MIDI (Web MIDI: Chrome and Edge only).
// Turns note-ons into hits on the app's lanes, timed on the audio clock,
// and keeps the pad map and the timing calibration on this device.

import { store } from '../ui/store.js';

/**
 * Note numbers most electronic kits send (General MIDI drums, with the
 * Roland V-Drums extras: rims, cymbal edges and bells). The pad check
 * replaces any of them with what the player's own kit sends.
 */
const DEFAULT_MAP = {
  36: 'kick', 35: 'kick',
  38: 'snare', 40: 'snare', 37: 'snare', 39: 'snare',
  42: 'hihat', 46: 'hihat', 22: 'hihat', 26: 'hihat',
  44: 'hhfoot',
  48: 'tom1', 50: 'tom1',
  45: 'tom2', 47: 'tom2',
  43: 'floor', 58: 'floor', 41: 'floor',
  49: 'crash', 55: 'crash', 57: 'crash', 52: 'crash',
  51: 'ride', 59: 'ride', 53: 'ride',
};

/** The pads the pad check asks for, in order. Optional ones can be skipped. */
export const PAD_STEPS = [
  { lane: 'kick', label: 'Kick' },
  { lane: 'snare', label: 'Snare (hit the head, then the rim)' },
  { lane: 'hihat', label: 'Hi-hat, closed and open' },
  { lane: 'hhfoot', label: 'Hi-hat pedal (press it shut)', optional: true },
  { lane: 'tom1', label: 'Tom 1 (high)' },
  { lane: 'tom2', label: 'Tom 2 (middle)', optional: true },
  { lane: 'floor', label: 'Floor tom' },
  { lane: 'crash', label: 'Crash (every crash cymbal)' },
  { lane: 'ride', label: 'Ride (bow, edge and bell)', optional: true },
];

export const LANE_NAME = {
  kick: 'Kick', snare: 'Snare', hihat: 'Hi-hat', hhfoot: 'Hi-hat pedal', tom1: 'Tom 1',
  tom2: 'Tom 2', floor: 'Floor tom', crash: 'Crash', ride: 'Ride',
};

/**
 * The computer keyboard as a stand-in kit, for trying the app without one.
 * Keys by position (KeyboardEvent.code), so other layouts work the same.
 * Only keys with no other job: Space, F (focus), V (view), R, L and M stay shortcuts.
 */
/** The sound each lane makes when you play it on the computer keyboard. */
export const LANE_SOUND = { ride: 'ride', crash: 'crash', hihat: 'hh-closed', snare: 'snare', tom1: 'tom-high', tom2: 'tom-mid', floor: 'tom-floor', hhfoot: 'hh-pedal', kick: 'kick' };

export const KEY_LANES = {
  // The home row, left to right as the lanes and a kit run (skipping F): crash and hi-hat
  // under the left hand, snare, then the toms, floor and ride under the right.
  KeyA: 'crash', KeyS: 'hihat', KeyD: 'snare',
  KeyG: 'tom1', KeyH: 'tom2', KeyJ: 'floor', KeyK: 'ride',
  KeyC: 'hhfoot', KeyB: 'kick', // the feet on the bottom row, either side of V
};

/** The key map as shown in the kit panel. */
export const KEY_HELP = 'A crash · S hi-hat · D snare · G H toms · J floor · K ride · B kick · C pedal';

const KEYS_ID = 'keys';

export const midiSupported = () => typeof navigator !== 'undefined' && !!navigator.requestMIDIAccess;

export class MidiKit extends EventTarget {
  constructor(engine) {
    super();
    this.engine = engine;
    this.access = null;
    this.inputs = new Map(); // id -> MIDIInput
    this.listen = (e) => this._message(e);
    const saved = store.get('kitMap');
    this.map = saved && typeof saved === 'object' ? { ...saved } : { ...DEFAULT_MAP };
    this.latency = Number(store.get('kitLatency')) || 0; // seconds a hit arrives late, from calibration
    this.state = 'off'; // off | asking | denied | none | connected
    this.error = '';
    this.capture = null; // the pad check or calibration takes hits while it runs
    this.keysLive = () => true; // the kit panel says when keys count as drums (while playing)
    this.coachListening = false; // the coach is waiting for a hit: keys count as drums even when stopped
    this.onKey = (e) => this._key(e);
    if (store.get('kitKeys')) this.setKeys(true);
  }

  /** Names of the connected kits, for "V31 connected". */
  get names() { return [...this.inputs.values()].map((i) => i.name || 'Kit'); }
  get connected() { return this.inputs.size > 0; }
  /** A real kit over MIDI (not only the keyboard). */
  get hasMidi() { return [...this.inputs.keys()].some((id) => id !== KEYS_ID); }
  get keys() { return this.inputs.has(KEYS_ID); }

  /** Turn the keyboard kit on or off. It stays on across visits. */
  setKeys(on) {
    if (on === this.keys) return;
    if (on) {
      this.inputs.set(KEYS_ID, { name: 'Computer keyboard' });
      window.addEventListener('keydown', this.onKey, true);
    } else {
      this.inputs.delete(KEYS_ID);
      window.removeEventListener('keydown', this.onKey, true);
    }
    store.set('kitKeys', on);
    this._setState();
    this._emit('status');
  }

  _key(e) {
    const lane = KEY_LANES[e.code];
    if (!lane || e.repeat || e.metaKey || e.ctrlKey || e.altKey || this.capture) return;
    if (e.target.closest?.('input, textarea, select, [contenteditable]')) return;
    if (!this.keysLive() && !this.coachListening) return; // stopped: the letters keep their usual jobs (the coach can listen)
    e.preventDefault();
    e.stopImmediatePropagation();
    const time = this.toContextTime(e.timeStamp || performance.now());
    this.dispatchEvent(new CustomEvent('hit', { detail: { note: null, velocity: 100, lane, time: time - this.latency, keys: true } }));
  }

  _setState() {
    this.state = this.inputs.size ? 'connected' : this.access ? 'none' : 'off';
  }
  get calibrated() { return store.get('kitLatency') != null; }
  get mapped() { return !!store.get('kitMap'); }

  async connect() {
    if (!midiSupported()) { this.state = 'off'; return false; }
    if (this.access) { this._scan(); return this.connected; }
    this.state = 'asking';
    this._emit('status');
    try {
      this.access = await navigator.requestMIDIAccess({ sysex: false });
    } catch (err) {
      this.state = 'denied';
      this.error = err?.message || String(err);
      this._emit('status');
      return false;
    }
    this.access.onstatechange = () => this._scan();
    this._scan();
    store.set('kitOn', true);
    return this.connected;
  }

  disconnect() {
    for (const [id, i] of this.inputs) {
      if (id === KEYS_ID) continue;
      i.removeEventListener('midimessage', this.listen);
      this.inputs.delete(id);
    }
    if (this.access) this.access.onstatechange = null;
    this.access = null;
    this._setState();
    store.set('kitOn', false);
    this._emit('status');
  }

  _scan() {
    if (!this.access) return;
    const seen = new Set();
    for (const input of this.access.inputs.values()) {
      if (input.state !== 'connected') continue;
      seen.add(input.id);
      if (!this.inputs.has(input.id)) {
        input.addEventListener('midimessage', this.listen);
        this.inputs.set(input.id, input);
      }
    }
    for (const [id, input] of this.inputs) {
      if (id !== KEYS_ID && !seen.has(id)) { input.removeEventListener('midimessage', this.listen); this.inputs.delete(id); }
    }
    this._setState();
    this._emit('status');
  }

  _message(e) {
    const d = e.data;
    if (!d || d.length < 3) return;
    const type = d[0] & 0xf0;
    if (type !== 0x90 || d[2] === 0) return; // note-ons only; the kit's control messages are not graded
    const when = e.timeStamp || performance.now();
    this.hit(d[1], d[2], this.toContextTime(when));
  }

  /** performance.now() time -> the audio context time that was being heard then. */
  toContextTime(perfMs) {
    const c = this.engine.ctx;
    if (!c) return 0;
    if (c.getOutputTimestamp) {
      const ts = c.getOutputTimestamp();
      if (ts.contextTime > 0 && ts.performanceTime > 0) return ts.contextTime + (perfMs - ts.performanceTime) / 1000;
    }
    return c.currentTime - (c.outputLatency || c.baseLatency || 0) - (performance.now() - perfMs) / 1000;
  }

  /**
   * One stroke: note number, velocity (1-127), and the audio time it was heard.
   * Also the entry point for simulated hits when testing without a kit.
   */
  hit(note, velocity, time) {
    if (this.capture) { this.capture({ note, velocity, time }); return; }
    const lane = this.map[note];
    this.dispatchEvent(new CustomEvent('hit', { detail: { note, velocity, lane: lane || null, time: time - this.latency } }));
  }

  /** Pad check result: note number -> lane for every pad that was hit. */
  saveMap(map) {
    this.map = { ...map };
    store.set('kitMap', this.map);
  }

  resetMap() {
    this.map = { ...DEFAULT_MAP };
    store.set('kitMap', null);
  }

  saveLatency(sec) {
    this.latency = sec;
    store.set('kitLatency', sec);
  }

  /**
   * Hit timing, the ± by the timing meter, in ms: + counts your hits that much earlier
   * (for hits that arrive late), − later. It is the kit latency in ms.
   */
  get shiftMs() { return Math.round(this.latency * 1000); }
  setShiftMs(ms) {
    this.saveLatency(Math.max(-300, Math.min(300, Math.round(ms))) / 1000);
    this._emit('status');
  }

  _emit(type) { this.dispatchEvent(new Event(type)); }
}

export { DEFAULT_MAP };
