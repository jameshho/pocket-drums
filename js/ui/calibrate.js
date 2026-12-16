// Calibrate by playing: Drum Hero with sixteen snare notes falling on the beat. Hit
// each one as it reaches the line (any drum or key counts); the app measures how far
// your hits land from the notes and sets the hit timing (the ± by the timing meter)
// so that the way you play scores as on time. It covers everything between you and
// the app at once: the kit or keyboard, the sound, and the screen.
//
// It is a guide for PlayMode (see play-mode.js: opts, entered, started, finished, key,
// frame, left), like onboarding's Try it.

import { KEY_LANES } from '../input/midi-kit.js';

const BEATS = 16;
export const CAL_PATTERN = {
  format: 1, id: 'calibrate', title: 'Calibrate timing', difficulty: 1, style: 'Rock',
  description: 'Hit each note as it reaches the line.',
  tempo: { bpm: 80, unit: 'q' }, timeSignature: '4/4',
  measures: Array.from({ length: BEATS / 4 }, () => ({ hands: ['4 s', '4 s', '4 s', '4 s'] })),
};
const KEY_OF = Object.fromEntries(Object.entries(KEY_LANES).map(([code, lane]) => [lane, code.replace(/^Key/, '')]));
const ms = (s) => Math.round(s * 1000);

export class Calibrate {
  /** d: { ekit, transport, lanes, navigate(hash), redraw() }; back: the hash to return to. */
  constructor(d, back) {
    this.d = d;
    this.back = back || '#/play';
    this.offs = [];
    this._hit = (e) => this.hit(e.detail);
  }

  opts() { return { speed: 1, sound: 'click' }; }

  entered() { this.d.ekit.midi.addEventListener('hit', this._hit); }

  /** Drum Hero's setup card, replaced by this one. */
  renderSetup(pm) { this.pm = pm; this._intro(); return true; }

  _intro(msg = '') {
    const m = this.d.ekit.midi;
    const how = m.keys && !m.hasMidi ? `Press <kbd>${KEY_OF.snare}</kbd> (or any drum key)` : 'Hit the snare (or any pad)';
    const card = document.getElementById('playCard');
    card.className = 'play-card is-cal';
    card.innerHTML = `<h2>Calibrate timing</h2>
      ${msg ? `<p class="pc-cal-msg">${msg}</p>` : ''}
      <p>${BEATS} notes fall on the beat. ${how} exactly as each one touches the line, as steadily as you can.</p>
      <p class="pc-kit">The app measures where your hits land and sets the timing for you. Now: <b>${this._now()}</b>.</p>
      ${m.connected ? '' : '<p class="pc-kit">No kit connected. <button class="text-btn" data-a="connect">Connect kit</button> <button class="text-btn" data-a="keys">Use the keyboard</button></p>'}
      <div class="pc-actions"><button class="text-btn" data-a="choose">Cancel</button><button class="btn-start" data-a="start" ${m.connected ? '' : 'disabled'}>Start</button></div>`;
    card.hidden = false;
  }

  _now() {
    const v = ms(this.d.ekit.midi.latency);
    return v === 0 ? '0 ms' : `${v > 0 ? '+' : '−'}${Math.abs(v)} ms`;
  }

  started() {
    this.offs = [];
    this.d.lanes.guide = { lane: 'snare', key: this.d.ekit.midi.keys ? KEY_OF.snare : null, big: false };
  }

  /** Where a hit landed against the nearest beat, in seconds (+ late). */
  hit({ time }) {
    const pm = this.pm, t = this.d.transport;
    if (!pm || pm.state !== 'running' || !t.playing) return;
    const L = t.LAt(time), beat = t.model.unitTicks;
    if (L < -beat / 2 || L > (BEATS - 0.5) * beat) return;
    const n = Math.max(0, Math.min(BEATS - 1, Math.round(L / beat)));
    const err = (L - n * beat) * t._spt;
    // One hit per note: keep the one nearest the note.
    const prev = this.offs.find((o) => o.n === n);
    if (prev) { if (Math.abs(err) < Math.abs(prev.err)) prev.err = err; }
    else this.offs.push({ n, err });
  }

  key() { return false; }
  frame() { return false; }

  /** The run ended: measure, set the timing, and say what changed. */
  finished(pm) {
    this.d.lanes.guide = null;
    const m = this.d.ekit.midi;
    const errs = this.offs.map((o) => o.err).sort((a, b) => a - b);
    if (errs.length < 10) { this._intro(`Only ${errs.length} of ${BEATS} hits were heard. Try again, one hit for every note.`); return true; }
    const med = errs[errs.length >> 1];
    const spread = errs[Math.floor(errs.length * 0.8)] - errs[Math.floor(errs.length * 0.2)];
    if (spread > 0.08) { this._intro(`Those hits were too uneven to measure (they spread over ${ms(spread)} ms). Try again, as steadily as you can.`); return true; }
    const before = ms(m.latency);
    m.setShiftMs(before + ms(med));
    const after = ms(m.latency);
    const lean = Math.abs(ms(med)) < 8 ? 'right on the notes' : `${Math.abs(ms(med))} ms ${med > 0 ? 'late' : 'early'}`;
    const card = document.getElementById('playCard');
    card.className = 'play-card is-cal';
    card.innerHTML = `<h2>Calibrated</h2>
      <p class="pc-cal-big">${after === 0 ? '0' : `${after > 0 ? '+' : '−'}${Math.abs(after)}`} <small>ms</small></p>
      <p>Your hits landed ${lean}${Math.abs(ms(med)) < 8 ? ', so little needed changing' : ''}. Hit timing went from ${before} ms to ${after} ms, so the way you play now scores as on time.</p>
      <p class="pc-kit">Run it again to check: it should land close to 0. You can still nudge it with the ± by the timing meter.</p>
      <div class="pc-actions"><button class="text-btn" data-a="again">Run it again</button><button class="btn-start" data-a="choose">Done</button></div>`;
    card.hidden = false;
    return true;
  }

  resultsShown() {}

  left() {
    this.d.lanes.guide = null;
    this.d.ekit.midi.removeEventListener('hit', this._hit);
    if (this.d.play.guide === this) this.d.play.guide = null;
  }

  /** Done or Cancel: back where calibration was opened from. */
  leave() { this.d.navigate(this.back); }
}
