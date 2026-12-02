// Speed trainer: starts the loop at a share of the written tempo and raises it
// by a few BPM every few passes through the loop range, up to a target.
//
// The transport emits 'wrap' exactly at the loop boundary (inside the
// scheduler), so each tempo step lands on the downbeat of the next pass.

import { store } from './store.js';

const DEFAULTS = { on: false, startPct: 70, step: 4, every: 2, targetPct: 100 };
const LIMITS = {
  startPct: { min: 30, max: 150, inc: 5 },
  step: { min: 1, max: 20, inc: 1 },
  every: { min: 1, max: 16, inc: 1 },
  targetPct: { min: 30, max: 150, inc: 5 },
};
const clampBpm = (v) => Math.max(30, Math.min(240, Math.round(v)));

export class SpeedTrainer {
  /**
   * deps: { transport, sync, pattern: () => current pattern, showTempo(bpm), restoreTempo(),
   *         els: { btn, tag, panel, close, power, note, rows } }
   */
  constructor(deps) {
    Object.assign(this, deps);
    this.passes = 0;
    this.open = false;
    this.transport.addEventListener('wrap', () => this._onWrap());
    const { els } = this;
    els.btn.onclick = () => this.toggle();
    els.tag.onclick = () => this.toggle(true);
    els.close.onclick = () => this.toggle(false);
    els.power.onclick = () => this.setOn(!this.cfg.on);
    els.panel.addEventListener('click', (e) => {
      const b = e.target.closest('[data-tr]');
      if (!b) return;
      const [key, dir] = b.dataset.tr.split(':');
      this._adjust(key, Number(dir));
    });
    this.render();
  }

  get cfg() { return { ...DEFAULTS, ...(store.get('trainer') || {}) }; }
  _save(patch) { store.set('trainer', { ...this.cfg, ...patch }); }

  /** On, a lesson is open and the recording is not setting the tempo. */
  get active() { return this.cfg.on && !this.sync.active && !!this.pattern()?.model; }
  get base() { return this.pattern().model.tempo.bpm; }
  get startBpm() { return clampBpm((this.base * this.cfg.startPct) / 100); }
  get targetBpm() { return Math.max(this.startBpm, clampBpm((this.base * this.cfg.targetPct) / 100)); }

  toggle(force) {
    this.open = force === undefined ? !this.open : force;
    if (this.open) this.onOpen?.();
    this.render();
  }

  setOn(on) {
    this._save({ on });
    if (on) {
      if (!this.transport.loop.enabled) this.enableLoop();
      if (this.active) this.begin();
    } else if (!this.sync.active) this.restoreTempo();
    this.render();
  }

  /** Back to the start tempo: on play, restart, opening a lesson, or a settings change. */
  begin() {
    if (!this.active) return;
    this.passes = 0;
    this._setBpm(this.startBpm);
  }

  _setBpm(bpm) {
    this.transport.setTempo(bpm);
    this.showTempo(bpm);
    this.render();
  }

  _onWrap() {
    if (!this.active || !this.transport.playing) return;
    this.passes++;
    const { step, every } = this.cfg;
    const bpm = Math.round(this.transport.bpm);
    if (this.passes % every === 0 && bpm < this.targetBpm) this._setBpm(Math.min(this.targetBpm, bpm + step));
    else this.render();
  }

  _adjust(key, dir) {
    const l = LIMITS[key];
    const cfg = this.cfg;
    const v = Math.max(l.min, Math.min(l.max, cfg[key] + dir * l.inc));
    const patch = { [key]: v };
    if (key === 'startPct' && cfg.targetPct < v) patch.targetPct = v;
    if (key === 'targetPct' && cfg.startPct > v) patch.startPct = v;
    this._save(patch);
    // A new start or target takes effect now if stopped; while playing, the ramp carries on.
    if ((key === 'startPct' || key === 'targetPct') && this.active && !this.transport.playing) this.begin();
    else if (key === 'targetPct' && this.active && this.transport.bpm > this.targetBpm) this._setBpm(this.targetBpm);
    this.render();
  }

  render() {
    const { els } = this;
    const cfg = this.cfg;
    const p = this.pattern();
    const blocked = this.sync.active;
    const active = this.active;
    els.panel.hidden = !this.open;
    els.btn.setAttribute('aria-expanded', String(this.open));
    els.btn.setAttribute('aria-pressed', String(cfg.on));
    els.btn.classList.toggle('blocked', cfg.on && blocked);
    els.power.setAttribute('aria-pressed', String(cfg.on));
    els.power.textContent = cfg.on ? 'On' : 'Off';
    els.power.disabled = blocked;
    els.panel.classList.toggle('blocked', blocked);
    els.panel.querySelectorAll('[data-tr]').forEach((b) => (b.disabled = blocked));

    const has = !!p?.model;
    els.rows.startPct.textContent = `${cfg.startPct}%`;
    els.rows.startBpm.textContent = has ? `${this.startBpm} BPM` : '';
    els.rows.step.textContent = `+${cfg.step}`;
    els.rows.every.textContent = `${cfg.every}`;
    els.rows.everyUnit.textContent = cfg.every === 1 ? 'loop' : 'loops';
    els.rows.targetPct.textContent = `${cfg.targetPct}%`;
    els.rows.targetBpm.textContent = has ? `${this.targetBpm} BPM` : '';

    els.tag.hidden = !active;
    if (active) {
      const bpm = Math.round(this.transport.bpm);
      const done = bpm >= this.targetBpm;
      els.tag.querySelector('b').textContent = done ? `${bpm} ✓` : `${bpm} → ${this.targetBpm}`;
      els.tag.title = done ? 'Speed trainer: at the target tempo' : `Speed trainer: +${cfg.step} BPM every ${cfg.every} ${cfg.every === 1 ? 'loop' : 'loops'}`;
    }

    let note;
    if (blocked) note = 'Off while Play with song is on: the recording sets the tempo.';
    else if (!cfg.on) note = 'Turn on to ramp the loop up from a slower tempo.';
    else if (!this.transport.loop.enabled) note = 'Turn on Loop so the range repeats.';
    else if (!has) note = '';
    else if (this.transport.playing) {
      const bpm = Math.round(this.transport.bpm);
      note = bpm >= this.targetBpm ? `At the target, ${this.targetBpm} BPM. Keep going!`
        : `Next +${cfg.step} BPM in ${cfg.every - (this.passes % cfg.every)} ${cfg.every - (this.passes % cfg.every) === 1 ? 'loop' : 'loops'}.`;
    } else note = `Press play to start at ${this.startBpm} BPM. Play again to restart the ramp.`;
    els.note.textContent = note;
  }
}
