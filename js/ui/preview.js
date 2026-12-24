// Card preview: "listen before opening". Plays the first two bars of a pattern
// at its own tempo, then stops. It drives its own Transport on the shared audio
// engine, so the practice transport's model, tempo and loop are never touched.

import { Transport } from '../audio/transport.js';

const BARS = 2;

export class CardPreview {
  /** kitReady: a promise that resolves once the drum samples are loaded. */
  constructor(engine, kitReady, drums) {
    this.drums = drums; // ui/app-drums.js: a preview is heard even with the app's drums off
    this.engine = engine;
    this.kitReady = kitReady;
    this.t = new Transport(engine);
    this.t.countInBars = 0;
    this.t.metronome = false;
    this.t.stopAtEnd = true;
    this.btn = null;
    this.id = null;
    this.poll = 0;
    this.token = 0;
  }

  get playing() { return !!this.btn; }

  /** Toggle the preview for pattern p from its ▶ button (call inside the tap). */
  toggle(p, btn) {
    if (this.id === p.id && this.btn) { this.stop(); return; }
    this.start(p, btn);
  }

  start(p, btn) {
    this.stop();
    if (!p?.model) return;
    const token = ++this.token;
    this.id = p.id;
    this._mark(btn, true);
    this.drums.override('preview', true);
    // Unlock on the tap itself: iOS only resumes audio inside a user gesture.
    const unlocked = this.engine.unlock().catch(() => {});
    Promise.all([unlocked, this.kitReady]).then(() => {
      if (token !== this.token) return; // stopped or replaced while loading
      const m = p.model, ms = m.measures;
      // Skip leading empty bars (a pickup of rests) so the preview is never silent.
      let first = ms.findIndex((x) => m.events.some((e) => e.tick >= x.startTick && e.tick < x.startTick + x.ticks));
      if (first < 0) first = 0;
      this.t.setModel(m);
      this.t.setLoop({ enabled: true, start: first, end: Math.min(ms.length - 1, first + BARS - 1) });
      this.t.setTempo(m.tempo.bpm);
      return this.t.play();
    }).then(() => {
      if (token !== this.token) return;
      if (!this.t.playing) { this.stop(); return; }
      // position() notices the end of the range and stops the transport.
      this.poll = setInterval(() => {
        this.t.position();
        if (!this.t.playing) this.stop();
      }, 80);
    }).catch((e) => { console.error(e); if (token === this.token) this.stop(); });
  }

  stop() {
    this.token++;
    clearInterval(this.poll);
    this.poll = 0;
    if (this.t.playing) this.t.stop();
    this.drums.override('preview', null);
    if (this.btn) this._mark(this.btn, false);
    this.btn = null;
    this.id = null;
  }

  _mark(btn, on) {
    if (!btn) return;
    this.btn = on ? btn : null;
    btn.setAttribute('aria-pressed', String(on));
    btn.querySelector('use')?.setAttribute('href', on ? '#i-stop' : btn.dataset.icon || '#i-play');
    const title = btn.dataset.title || '';
    btn.setAttribute('aria-label', on ? `Stop preview of ${title}` : `Listen to ${title}`);
  }
}
