// The app's drums: the one place that decides whether they sound, and the switches
// that show it (the strip over the score, and Settings › Audio).
//
// The user's choice is kept twice: for practising on its own (on to begin with), and
// for Play with song (off to begin with: the recording has its own drummer). Each stays
// as it was left. Over that, a mode can hold the drums on or off for as long as it lasts,
// without touching the choice (see override()).
//
// Only this module calls engine.setDrumsOn. It mutes the drums the app plays; the click
// and the player's own hits are always heard.

import { store } from './store.js';

// Later ones win. mode: Drum Hero and the coach, where the sound is chosen on their own
// card. preview: a card's preview in the library.
const HOLDERS = ['mode', 'preview'];

export class AppDrums {
  /** d: { engine, sync, buttons, unmuteAll() } — unmuteAll turns off the Mixer's Mute all */
  constructor(d) {
    this.d = d;
    this.held = {};
    for (const b of d.buttons) b.onclick = () => this.toggle();
    d.sync.addEventListener('state', () => this.update());
    this.update();
  }

  get _pref() { return this.d.sync.active ? 'songDrums' : 'appDrums'; }

  /** Whether the drums sound now (Mute all aside). */
  get on() {
    const by = HOLDERS.findLast((k) => k in this.held);
    return by ? this.held[by] : !!store.get(this._pref);
  }

  /** What the switches show: the user's choice, and off while Mute all silences everything. */
  get shown() { return !!store.get(this._pref) && !this.d.engine.allMuted; }

  toggle() {
    const on = !this.shown;
    if (on && this.d.engine.allMuted) this.d.unmuteAll();
    store.set(this._pref, on);
    this.update();
  }

  /** Hold the drums on (true) or off (false) for `who`, one of HOLDERS; null lets go. */
  override(who, on) {
    if (on == null) delete this.held[who]; else this.held[who] = !!on;
    this.update();
  }

  update() {
    const { engine, buttons } = this.d;
    if (engine.drumsOn !== this.on) engine.setDrumsOn(this.on);
    const on = this.shown;
    for (const b of buttons) {
      b.setAttribute('aria-pressed', String(on));
      b.title = `${on ? 'Mute' : 'Play'} the app's drums${this.d.sync.active ? ' along with the recording' : ''} (U)`;
      const v = b.querySelector('[data-state]');
      if (v) v.textContent = on ? 'on' : 'off';
    }
  }
}
