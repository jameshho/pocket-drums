// The electronic-kit panel on the practice screen: connect a kit over USB MIDI,
// check its pads, calibrate the timing, and score the player's hits against the
// lesson. The computer keyboard can stand in for a kit, for trying it without one.
// Only shown where the browser has Web MIDI (Chrome and Edge).

import { MidiKit, PAD_STEPS, LANE_NAME, DEFAULT_MAP, KEY_LANES, KEY_HELP, LANE_SOUND, midiSupported } from '../input/midi-kit.js';
import { Judge } from '../input/judge.js';
import { store } from './store.js';

const $ = (id) => document.getElementById(id);

export class KitPanel {
  /**
   * deps: { engine, transport, sync, drumMap, renderer(), lanesDirty(), current(),
   *         open(), close() } — open/close show and hide the panel like the other pop-panels.
   */
  constructor(deps) {
    this.d = deps;
    this.supported = midiSupported();
    this.midi = new MidiKit(deps.engine);
    this.judge = new Judge(deps.transport, deps.drumMap);
    this.taps = []; // hits nothing graded: { time, lane }
    this.scoring = store.get('kitScore') !== false;
    this.muteDrums = !!store.get('kitMute');
    this.setup = null; // the pad check or calibration on show
    this.reportTimer = 0;
    this.play = null; // Drum Hero's run: { mute } — scores always, no toast or lesson best
    $('kitBtn').hidden = !this.supported;
    if (!this.supported) return;
    this._bind();
    this._applyKitLanes();
    // Reconnect without asking when the browser already allows it.
    if (store.get('kitOn')) {
      navigator.permissions?.query({ name: 'midi' }).then((s) => { if (s.state === 'granted') this.midi.connect(); }).catch(() => {});
    }
    this._render();
  }

  get active() { return this.midi.connected && (this.scoring || this.play); }

  setModel(model) {
    this.judge.setModel(model);
    this._update();
  }

  /** Every animation frame while a lesson is open. */
  frame(now) {
    if (this.judge.on) this.judge.sweep(now);
  }

  /** The player's recent hits for the lanes view, timed against `now`. */
  laneHits(now) {
    if (!this.judge.on) return null;
    const list = this.judge.recent.map((r) => ({ dt: r.time - now, lane: r.lane, kind: r.kind, grade: r.grade, err: r.err, noteId: r.noteId, at: r.at - now }));
    this.taps = this.taps.filter((x) => now - x.time < 1);
    for (const x of this.taps) list.push({ dt: x.time - now, lane: x.lane, kind: 'tap', grade: 'tap', err: 0, at: x.time - now });
    list.stats = this.judge.stats;
    list.accuracy = this.judge.accuracy;
    return list;
  }

  // ---------- Wiring ----------

  _bind() {
    const { transport: t, sync, engine } = this.d;
    $('kitBtn').onclick = () => {
      if (!$('kitPanel').hidden) return this.d.close();
      $('kitMsg').hidden = true;
      this._render();
      this.d.open();
    };
    $('kitClose').onclick = () => this.d.close();
    $('kitConnect').onclick = () => (this.midi.hasMidi ? this.midi.disconnect() : this.midi.connect());
    $('kitKeys').onclick = () => this.midi.setKeys(!this.midi.keys);
    // Keys are drums only while something plays, so the letter shortcuts still work when stopped.
    // With the song, the recording plays its intro before the drums start: that counts as playing.
    this.midi.keysLive = () => this.judge.on && (t.playing || (sync.active && sync.isPlaying()));
    // Hit timing (the ± by the timing meter and in Settings): 5 ms a tap, 1 ms with Shift,
    // the middle resets it. A click doesn't take focus, so Space still pauses a run.
    document.querySelectorAll('[data-nudge]').forEach((b) => {
      if (b.tagName !== 'BUTTON') return;
      b.addEventListener('mousedown', (e) => e.preventDefault());
      b.addEventListener('click', (e) => {
        const dir = Number(b.dataset.nudge);
        this.midi.setShiftMs(dir ? this.midi.shiftMs + dir * (e.shiftKey ? 1 : 5) : 0);
      });
    });
    $('kitScore').onclick = () => { this.scoring = !this.scoring; store.set('kitScore', this.scoring); this._update(); };
    $('kitMute').onclick = () => { this.muteDrums = !this.muteDrums; store.set('kitMute', this.muteDrums); this._applyMute(); this._render(); };
    $('kitPads').onclick = () => this._padCheck();
    $('kitCal').onclick = () => this._calibrate();

    this.midi.addEventListener('status', () => { this._applyKitLanes(); this._update(); });
    this.midi.addEventListener('hit', (e) => {
      const { lane, time, velocity } = e.detail;
      // A real kit makes its own sound; a key needs the app to play its drum.
      if (e.detail.keys && lane) engine.strike(LANE_SOUND[lane], velocity / 127);
      // Playing along to the recording: the player follows the video, so grade against its clock.
      if (!this.judge.hit(lane, time + sync.drift(), velocity) && lane) {
        // Not graded (the intro, the count-in, a drum the part doesn't use): the lane still lights up.
        this.taps.push({ time, lane });
        if (this.taps.length > 32) this.taps.shift();
      }
      this.d.lanesDirty();
    });

    t.onNote = (e, time) => this.judge.scheduled(e, time);
    t.addEventListener('start', () => {
      this._update();
      if (!this.play && !sync.active) this.judge.resetStats(); // Drum Hero and the song keep theirs across pauses
      this.judge.begin(t.basePos <= t.region().start);
    });
    t.addEventListener('wrap', () => this.judge.begin(true));
    t.addEventListener('jump', () => { this.judge.halt(engine.audibleTime(), false); this.judge.begin(false); });
    t.addEventListener('state', () => { if (!t.playing) this.judge.halt(engine.audibleTime(), true); });
    t.addEventListener('loop', () => { const p = this.judge.passes.at(-1); if (p) p.full = false; });
    sync.addEventListener('state', () => { this._applyMute(); this._update(); });

    this.judge.addEventListener('expect', (e) => this.d.renderer()?.markHead(e.detail.noteId, e.detail.lane, null));
    this.judge.addEventListener('mark', (e) => {
      const x = e.detail, r = this.d.renderer();
      if (!r) return;
      if (x.kind === 'extra') r.markExtra(x.tick);
      else r.markHead(x.noteId, x.lane, x.kind);
    });
    this.judge.addEventListener('report', (e) => this._report(e.detail));
  }

  /** Scoring runs while a kit is connected and scoring is on (always in Drum Hero). */
  _update() {
    const on = this.active;
    if (on !== this.judge.on) {
      this.judge.setOn(on);
      if (!on) this.d.renderer()?.clearMarks();
    }
    this._applyMute();
    this._render();
  }

  _applyMute() {
    if (this.d.sync.active) return; // Play with song has its own App drums switch
    const mute = this.play ? this.play.mute : this.muteDrums && this.midi.connected;
    this.d.engine.setDrumsOn(!mute);
  }

  /** Drum Hero takes over scoring for a run (null hands it back). */
  setPlay(play) {
    this.play = play;
    this.judge.resetStats();
    this._update();
  }

  _applyKitLanes() {
    this.judge.kitLanes = new Set(Object.values(this.midi.map));
    if (this.midi.keys) for (const l of Object.values(KEY_LANES)) this.judge.kitLanes.add(l);
  }

  // ---------- Panel ----------

  _render() {
    if (!this.supported) return;
    const m = this.midi, c = m.connected;
    const pressed = (id, on) => $(id).setAttribute('aria-pressed', String(on));
    const btn = $('kitBtn');
    btn.classList.toggle('live', c);
    btn.setAttribute('aria-pressed', String(this.active));
    const status = {
      off: 'Connect an electronic kit over USB to see how your playing lines up.',
      asking: 'Allow MIDI in the browser prompt…',
      denied: 'MIDI access was refused. Allow it from the lock icon in the address bar, then try again.',
      none: 'No kit found. Plug it in over USB and switch it on.',
      connected: `${m.names.join(', ')} connected`,
    }[m.state];
    $('kitStatus').textContent = status;
    $('kitStatus').classList.toggle('ok', c);
    $('kitConnect').textContent = m.hasMidi ? 'Disconnect' : m.access ? 'Look again' : 'Connect';
    pressed('kitKeys', m.keys);
    $('kitKeysHelp').textContent = KEY_HELP;
    $('kitKeysHelp').hidden = !m.keys;
    $('kitPads').hidden = $('kitCal').hidden = !m.hasMidi;
    pressed('kitScore', this.scoring);
    pressed('kitMute', this.muteDrums);
    $('kitOpts').hidden = !c;
    $('kitPadsV').textContent = m.mapped ? 'Done' : 'Not yet';
    $('kitCalV').textContent = m.calibrated ? `${Math.round(m.latency * 1000)} ms` : 'Not yet';
    const ms = m.shiftMs;
    document.querySelectorAll('[data-nudge-v]').forEach((v) => (v.textContent = `${ms > 0 ? '+' : ms < 0 ? '−' : ''}${Math.abs(ms)} ms`));
    $('hitNudge').hidden = !this.judge.on;
    this._renderBest();
  }

  _renderBest() {
    const cur = this.d.current();
    const best = cur && store.get('kitBest')?.[cur.id];
    $('kitBest').textContent = best ? `Best on this lesson: ${best.score}% at ${best.bpm} BPM` : '';
    $('kitBest').hidden = !best;
  }

  // ---------- Pad check ----------

  _padCheck() {
    if (!this.midi.hasMidi) return;
    this.d.transport.pause();
    const got = {}; // lane -> Set of note numbers
    const skipped = new Set();
    let i = 0;
    const box = $('kitSetup');
    const show = () => {
      const s = PAD_STEPS[i];
      const notes = [...(got[s.lane] || [])];
      box.innerHTML = `
        <p class="kit-step">${i + 1} of ${PAD_STEPS.length}: hit <b>${s.label}</b> a few times.</p>
        <p class="kit-got">${notes.length ? `Heard note ${notes.join(', ')}` : 'Waiting…'}</p>
        <div class="kit-actions">
          <button class="text-btn" data-a="cancel">Cancel</button>
          ${s.optional ? '<button class="text-btn" data-a="skip">I don’t have one</button>' : ''}
          <button class="text-btn primary" data-a="next" ${notes.length ? '' : 'disabled'}>${i === PAD_STEPS.length - 1 ? 'Finish' : 'Next'}</button>
        </div>`;
    };
    const finish = () => {
      // Start from the usual note numbers, drop drums the kit doesn't have, then add what was heard.
      const map = {};
      for (const [n, lane] of Object.entries(DEFAULT_MAP)) if (!skipped.has(lane)) map[n] = lane;
      const heard = new Set(Object.values(got).flatMap((s) => [...s]));
      for (const n of heard) delete map[n];
      for (const [lane, s] of Object.entries(got)) for (const n of s) map[n] = lane;
      this.midi.saveMap(map);
      this._applyKitLanes();
      this._endSetup('Pads saved.');
    };
    box.onclick = (e) => {
      const a = e.target.closest('[data-a]')?.dataset.a;
      if (a === 'cancel') return this._endSetup();
      if (a === 'skip') skipped.add(PAD_STEPS[i].lane);
      if (a === 'skip' || a === 'next') {
        if (++i >= PAD_STEPS.length) return finish();
        show();
      }
    };
    this.midi.capture = ({ note }) => {
      const lane = PAD_STEPS[i].lane;
      // A note already given to an earlier pad (a hi-hat chick while learning the snare) stays there.
      if (Object.entries(got).some(([l, s]) => l !== lane && s.has(note))) return;
      (got[lane] ||= new Set()).add(note);
      show();
    };
    this._startSetup();
    show();
  }

  // ---------- Timing calibration ----------

  async _calibrate() {
    if (!this.midi.hasMidi) return;
    const { engine, transport } = this.d;
    transport.pause();
    await engine.unlock();
    const box = $('kitSetup');
    const gap = 0.6, lead = 4, taps = 8;
    const t0 = engine.ctx.currentTime + 0.5;
    const clicks = [];
    for (let k = 0; k < lead + taps; k++) {
      const at = t0 + k * gap;
      engine.click(at, k % 4 === 0);
      if (k >= lead) clicks.push(at);
    }
    const hits = [];
    box.innerHTML = `
      <p class="kit-step">Listen to four clicks, then hit the snare with the next eight.</p>
      <p class="kit-got" id="kitCalGot">0 of ${taps}</p>
      <div class="kit-actions"><button class="text-btn" data-a="cancel">Cancel</button></div>`;
    let done = false;
    const end = (msg) => { if (done) return; done = true; clearTimeout(timer); this._endSetup(msg); };
    box.onclick = (e) => { if (e.target.closest('[data-a="cancel"]')) { engine.stopAll?.(); end(); } };
    this.midi.capture = ({ time }) => {
      hits.push(time);
      const n = Math.min(taps, hits.filter((h) => h > clicks[0] - gap / 2).length);
      const g = $('kitCalGot');
      if (g) g.textContent = `${n} of ${taps}`;
    };
    const timer = setTimeout(() => {
      const offs = [];
      for (const c of clicks) {
        const near = hits.filter((h) => Math.abs(h - c) < gap * 0.4).sort((a, b) => Math.abs(a - c) - Math.abs(b - c))[0];
        if (near != null) offs.push(near - c);
      }
      if (offs.length < 5) return end('Not enough hits were heard. Try again, hitting the snare with each click.');
      offs.sort((a, b) => a - b);
      const med = offs[offs.length >> 1];
      const spread = offs[Math.floor(offs.length * 0.8)] - offs[Math.floor(offs.length * 0.2)];
      if (spread > 0.06) return end('Those hits were too uneven to measure. Try again, as steadily as you can.');
      this.midi.saveLatency(med);
      end(`Done: your hits reach the app ${Math.abs(Math.round(med * 1000))} ms ${med >= 0 ? 'late' : 'early'}, and scoring allows for it.`);
    }, (t0 - engine.ctx.currentTime + (lead + taps) * gap + 0.4) * 1000);
  }

  _startSetup() {
    $('kitMain').hidden = true;
    $('kitSetup').hidden = false;
  }

  _endSetup(msg) {
    this.midi.capture = null;
    $('kitSetup').hidden = true;
    $('kitSetup').innerHTML = '';
    $('kitMain').hidden = false;
    $('kitMsg').textContent = msg || '';
    $('kitMsg').hidden = !msg;
    this._render();
  }

  /** Close the pad check or calibration if the panel closes. */
  cancelSetup() {
    if (!$('kitSetup').hidden) this._endSetup();
  }

  // ---------- Report ----------

  _report(r) {
    if (this.play) return; // Drum Hero shows its own results
    const cur = this.d.current();
    const model = cur?.model;
    const parts = [`<b>${r.score}%</b> on time`];
    for (const l of r.leans.slice(0, 2)) parts.push(`${(LANE_NAME[l.lane] || l.lane).toLowerCase()} ${Math.abs(l.ms)} ms ${l.ms > 0 ? 'late' : 'early'} on average`);
    if (r.miss) parts.push(`${r.miss} missed`);
    if (r.extra) parts.push(`${r.extra} extra`);
    if (r.worst?.n > 1) parts.push(`most trouble in bar ${model?.measures[r.worst.measure]?.number ?? r.worst.measure + 1}`);
    if (!r.miss && !r.extra && !r.leans.length && r.score >= 90) parts.push('clean');
    let tag = r.full ? '' : 'Part run · ';
    if (r.full && cur) {
      const bests = { ...(store.get('kitBest') || {}) };
      const bpm = Math.round(this.d.transport.bpm);
      const prev = bests[cur.id];
      if (!prev || r.score > prev.score || (r.score === prev.score && bpm > prev.bpm)) {
        if (prev) tag = 'New best · ';
        bests[cur.id] = { score: r.score, bpm };
        store.set('kitBest', bests);
        this._renderBest();
      }
    }
    const box = $('kitReport');
    box.innerHTML = `${tag}${parts.join(' · ')}`;
    box.hidden = false;
    box.classList.remove('fade');
    clearTimeout(this.reportTimer);
    this.reportTimer = setTimeout(() => box.classList.add('fade'), 9000);
  }
}
