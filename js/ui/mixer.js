// Mixer panel: per-channel volume, mute and solo, plus a master "Mute all".

import { CHANNELS } from '../audio/engine.js';
import { store } from './store.js';

export class MixerPanel {
  constructor(engine, { panel, rows, resetBtn, muteAllBtn, openBtn }) {
    this.engine = engine;
    this.panel = panel;
    this.rows = rows;
    this.muteAllBtn = muteAllBtn;
    this.openBtn = openBtn;
    engine.setAllMuted(!!store.get('muteAll'));
    muteAllBtn.onclick = () => this.setAllMuted(!engine.allMuted);
    this.defaults = JSON.parse(JSON.stringify(engine.mix));
    const saved = store.get('mixer');
    if (saved) for (const c of CHANNELS) if (saved[c.id]) Object.assign(engine.mix[c.id], saved[c.id]);
    resetBtn.onclick = () => {
      for (const c of CHANNELS) engine.setChannel(c.id, { ...this.defaults[c.id] });
      this.setAllMuted(false);
      this.save();
      this.render();
    };
    this.render();
  }

  setAllMuted(on) {
    this.engine.setAllMuted(on);
    store.set('muteAll', on);
    this._showMuteAll();
  }

  _showMuteAll() {
    const on = this.engine.allMuted;
    this.muteAllBtn.setAttribute('aria-pressed', String(on));
    this.muteAllBtn.textContent = on ? 'Unmute all' : 'Mute all';
    this.panel.classList.toggle('all-muted', on);
    this.openBtn?.classList.toggle('muted', on);
    this.openBtn?.setAttribute('aria-label', on ? 'Mixer (everything muted)' : 'Mixer');
  }

  render() {
    this._showMuteAll();
    const mix = this.engine.mix;
    const anySolo = CHANNELS.some((c) => !c.utility && mix[c.id].solo);
    this.rows.innerHTML = CHANNELS.map((c) => {
      const m = mix[c.id];
      const silent = m.mute || (anySolo && !c.utility && !m.solo);
      return `${c.utility ? '<div class="mix-sep"></div>' : ''}
      <div class="mix-row ${silent ? 'silent' : ''}" data-id="${c.id}">
        <span class="name">${c.name}</span>
        <button class="ms" data-k="mute" aria-pressed="${m.mute}" aria-label="Mute ${c.name}">M</button>
        ${c.utility ? '<span></span>' : `<button class="ms" data-k="solo" aria-pressed="${m.solo}" aria-label="Solo ${c.name}">S</button>`}
        <input type="range" min="0" max="1" step="0.01" value="${m.volume}" aria-label="${c.name} volume" style="--pct:${m.volume * 100}%">
      </div>`;
    }).join('');
    this.rows.querySelectorAll('.mix-row').forEach((row) => {
      const id = row.dataset.id;
      row.querySelectorAll('.ms').forEach((b) => (b.onclick = () => {
        this.engine.setChannel(id, { [b.dataset.k]: !mix[id][b.dataset.k] });
        this.save();
        this.render();
      }));
      const r = row.querySelector('input');
      r.oninput = () => {
        r.style.setProperty('--pct', `${r.value * 100}%`);
        this.engine.setChannel(id, { volume: Number(r.value) });
        this.save();
      };
    });
  }

  save() { store.set('mixer', this.engine.mix); }
  get open() { return !this.panel.hidden; }
  toggle(force) { this.panel.hidden = force === undefined ? !this.panel.hidden : !force; }
}
