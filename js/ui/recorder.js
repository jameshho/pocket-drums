// Record take: records the user's real kit through the microphone while they play,
// then plays the take back with Keep / Delete. Kept takes are listed per pattern or
// song (js/core/takes.js, this device only).
//
// Rec starts playback too (count-in included) and the take ends a moment after
// playback stops. While recording, where the score was is noted every 50 ms
// (`marks`: [seconds into the take, tick or null]), so playing a take back moves the
// score with it, and "With drums" plays the app's drums along with it from the same place.

import { saveTake, listTakes, deleteTake } from '../core/takes.js';

const TYPES = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg;codecs=opus'];
const pickType = () => (window.MediaRecorder?.isTypeSupported ? TYPES.find((t) => MediaRecorder.isTypeSupported(t)) : '') || '';
const TAIL = 1.5; // seconds kept after playback stops: the last crash rings on
const LEAD = 1; // seconds of the take played before the drums join in

const fmtTime = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const fmtDate = (ms) => new Date(ms).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });

/** The score position at `sec` into a take, from its marks: a tick, or null (not playing then). */
export function tickAt(marks, sec) {
  if (!marks?.length || sec < marks[0][0]) return null;
  let lo = 0, hi = marks.length - 1;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (marks[mid][0] <= sec) lo = mid; else hi = mid - 1; }
  const [s0, t0] = marks[lo];
  const next = marks[lo + 1];
  if (t0 == null || !next || next[1] == null || next[1] < t0 || next[0] - s0 > 2.5) return t0;
  return t0 + ((next[1] - t0) * (sec - s0)) / (next[0] - s0);
}

export class RecorderPanel {
  /**
   * btn: the Record button in the transport. panel: an empty element to fill.
   * hooks from the app:
   *   getPiece() → { id, title, bpm } of what's loaded now
   *   getTick() → the score's audible tick now, or null
   *   isPlaying(), startPlayback(), stopPlayback()
   *   canBack() → '' when "With drums" can play, else why not
   *   startBacking({ tick, when, bpm }) plays the app's drums from `tick`, heard
   *   `when()` seconds from now; stopBacking()
   */
  constructor({ btn, panel, hooks }) {
    this.btn = btn;
    this.panel = panel;
    this.h = hooks;
    this.rec = null;
    this.urls = [];
    this.follow = null; // { audio, marks } while a take of this piece plays: the score follows it
    this.backing = null; // the <audio> playing with the app's drums
    this.supported = !!(navigator.mediaDevices?.getUserMedia && window.MediaRecorder);
    btn.onclick = () => (this.rec ? this.stop(true) : this.start());
    if (!this.supported) {
      btn.disabled = true;
      btn.title = 'Recording needs a browser with microphone access';
    }
  }

  /** Call when a different pattern or song loads. */
  async show() {
    if (this.rec) return; // keep the recording UI while recording
    this._stopTakes();
    const piece = this.h.getPiece();
    this.piece = piece;
    const takes = piece?.id && this.supported ? await listTakes(piece.id).catch(() => []) : [];
    if (this.piece !== piece || this.rec) return;
    this._clearUrls();
    this.panel.replaceChildren();
    const pending = this.pending && this.pending.piece === piece?.id ? this.pending : null;
    this.panel.hidden = !takes.length && !pending;
    if (pending) this.panel.append(this._row(pending, true));
    if (takes.length) {
      const h = document.createElement('div');
      h.className = 'takes-head';
      h.textContent = `My takes (${takes.length})`;
      this.panel.append(h);
      for (const t of takes) this.panel.append(this._row(t, false));
    }
  }

  /** The score position a playing take is at (no app drums playing), else undefined. */
  scoreTick() {
    const f = this.follow;
    if (!f || f.audio.paused || this.backing) return undefined;
    return tickAt(f.marks, f.audio.currentTime);
  }

  /** The app calls this whenever playback starts or stops. */
  playbackChanged(playing) {
    if (this.rec) {
      if (playing) { this.sawPlay = true; clearTimeout(this.tailTimer); this.tailTimer = null; }
      else if (this.sawPlay && !this.tailTimer) this.tailTimer = setTimeout(() => this.stop(false), TAIL * 1000);
      return;
    }
    if (this.backing) {
      if (!playing && !this.backingStarting) this.backing.pause(); // stopped from the bar: the take stops too
      return;
    }
    if (playing) this._stopTakes(); // the app plays: a take playing alone stops
  }

  async start() {
    this.pending = null;
    this._stopTakes();
    let stream;
    // iOS: the 'playback' session the drums use blocks the mic.
    try { if (navigator.audioSession) navigator.audioSession.type = 'play-and-record'; } catch {}
    try {
      // Drums: turn off voice processing, which squashes and gates hits.
      stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
      });
    } catch (e) {
      try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {}
      this._notice(e?.name === 'NotAllowedError'
        ? 'Microphone blocked. Allow it for this site in the browser settings to record.'
        : 'No microphone found to record from.');
      return;
    }
    const type = pickType();
    const mr = new MediaRecorder(stream, type ? { mimeType: type } : undefined);
    const chunks = [];
    const marks = [];
    const piece = this.h.getPiece() || {};
    let t0 = performance.now();
    mr.onstart = () => { t0 = performance.now(); marks.length = 0; };
    mr.ondataavailable = (e) => e.data.size && chunks.push(e.data);
    mr.onstop = () => {
      stream.getTracks().forEach((tr) => tr.stop());
      try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {}
      clearInterval(this.timer);
      clearTimeout(this.tailTimer);
      this.tailTimer = null;
      const blob = new Blob(chunks, { type: mr.mimeType || type || 'audio/webm' });
      this.rec = null;
      this._setBtn(false);
      if (blob.size) {
        this.pending = { piece: piece.id || 'free', title: piece.title || 'Take', bpm: piece.bpm || null,
          blob, type: blob.type, duration: (performance.now() - t0) / 1000, marks: trim(marks) };
      }
      this.show();
    };
    mr.start(1000);
    this.rec = mr;
    this.sawPlay = false;
    this._setBtn(true);
    this.panel.hidden = false;
    const live = document.createElement('div');
    live.className = 'take-live';
    live.innerHTML = '<span class="rec-dot" aria-hidden="true"></span> Recording <span class="take-clock">0:00</span><span class="take-hint">Stops when playback stops</span>';
    this.panel.replaceChildren(live);
    const clock = live.querySelector('.take-clock');
    let shown = -1;
    this.timer = setInterval(() => {
      const s = (performance.now() - t0) / 1000;
      const t = this.h.getTick();
      marks.push([Math.round(s * 1000) / 1000, t == null ? null : Math.round(t)]);
      if (Math.floor(s) !== shown) { shown = Math.floor(s); clock.textContent = fmtTime(s); }
    }, 50);
    if (this.h.isPlaying()) this.sawPlay = true;
    else this.h.startPlayback();
  }

  /** byUser: Rec pressed again, so playback stops too. */
  stop(byUser) {
    if (byUser && this.h.isPlaying()) this.h.stopPlayback();
    if (this.rec && this.rec.state !== 'inactive') this.rec.stop();
  }

  _setBtn(on) {
    this.btn.setAttribute('aria-pressed', String(on));
    this.btn.classList.toggle('recording', on);
    this.btn.setAttribute('aria-label', on ? 'Stop recording' : 'Record take');
    this.btn.title = on ? 'Stop recording' : 'Record yourself through the microphone (starts playback)';
    const label = this.btn.querySelector('.rec-label');
    if (label) label.textContent = on ? 'Stop' : 'Rec';
  }

  _audio(take) {
    const url = URL.createObjectURL(take.blob);
    this.urls.push(url);
    const a = document.createElement('audio');
    a.controls = true;
    a.preload = 'metadata';
    a.src = url;
    const ours = () => take.piece === this.piece?.id && take.marks?.some((m) => m[1] != null);
    a.addEventListener('play', () => {
      // One take at a time; the app's own playback stops unless this take is being played with drums.
      for (const o of this.panel.querySelectorAll('audio')) if (o !== a) o.pause();
      if (this.backing !== a) {
        this._endBacking();
        if (this.h.isPlaying()) this.h.stopPlayback();
      }
      this.follow = ours() ? { audio: a, marks: take.marks } : null;
    });
    const end = () => {
      if (this.follow?.audio === a) this.follow = null;
      if (this.backing === a) this._endBacking();
    };
    a.addEventListener('pause', end);
    a.addEventListener('ended', end);
    a.addEventListener('seeking', () => { if (this.backing === a && !this.backingStarting) a.pause(); });
    return a;
  }

  /** Plays `take` with the app's drums, from a moment before the first note played. */
  async _withDrums(take, audio) {
    const first = take.marks?.find((m) => m[1] != null);
    if (!first) return;
    const why = this.h.canBack();
    if (why) { this._notice(why); return; }
    this._stopTakes();
    if (this.h.isPlaying()) this.h.stopPlayback();
    const from = Math.max(0, first[0] - LEAD);
    this.backing = audio;
    this.backingStarting = true;
    this.follow = null;
    try {
      audio.currentTime = from;
      await audio.play();
      // Drums come in where the first noted tick was, `first[0] - currentTime` seconds from now.
      await this.h.startBacking({ tick: first[1], when: () => Math.max(0.02, first[0] - audio.currentTime), bpm: take.bpm });
    } catch {
      this._endBacking();
    }
    this.backingStarting = false;
  }

  _endBacking() {
    if (!this.backing) return;
    const a = this.backing;
    this.backing = null;
    this.backingStarting = false;
    if (!a.paused) a.pause();
    this.h.stopBacking();
  }

  _stopTakes() {
    this._endBacking();
    for (const o of this.panel.querySelectorAll('audio')) o.pause();
    this.follow = null;
  }

  _row(t, isNew) {
    const row = document.createElement('div');
    row.className = isNew ? 'take take-new' : 'take';
    const info = document.createElement('div');
    info.className = 'take-info';
    info.textContent = isNew
      ? `New take · ${fmtTime(t.duration)}`
      : `${fmtDate(t.created)} · ${fmtTime(t.duration || 0)}${t.bpm ? ` · ${t.bpm} bpm` : ''}`;
    const audio = this._audio(t);
    const acts = document.createElement('div');
    acts.className = 'take-acts';
    if (t.marks?.some((m) => m[1] != null)) {
      const drums = btn('With drums', 'text-btn');
      drums.title = 'Play the take with the app’s drums, from where you started';
      drums.onclick = () => this._withDrums(t, audio);
      acts.append(drums);
    }
    if (isNew) {
      const keep = btn('Keep', 'text-btn');
      keep.onclick = async () => {
        keep.disabled = true;
        try {
          await saveTake(t);
          this.pending = null;
        } catch {
          keep.disabled = false;
          this._notice('Could not keep the take: this browser’s storage is full or blocked.');
          return;
        }
        this.show();
      };
      const del = btn('Delete', 'text-btn danger');
      del.onclick = () => { this.pending = null; this.show(); };
      acts.append(keep, del);
      setTimeout(() => audio.play().catch(() => {}), 0);
    } else {
      const del = btn('Delete', 'text-btn danger');
      del.setAttribute('aria-label', `Delete take from ${fmtDate(t.created)}`);
      del.onclick = async () => {
        if (!confirm('Delete this take? It can’t be brought back.')) return;
        await deleteTake(t.id).catch(() => {});
        this.show();
      };
      acts.append(del);
    }
    row.append(info, audio, acts);
    return row;
  }

  _notice(text) {
    this.panel.hidden = false;
    const n = document.createElement('div');
    n.className = 'take-notice';
    n.textContent = text;
    this.panel.prepend(n);
    setTimeout(() => { n.remove(); if (!this.panel.children.length) this.panel.hidden = true; }, 6000);
  }

  _clearUrls() {
    this.urls.forEach((u) => URL.revokeObjectURL(u));
    this.urls = [];
  }
}

function btn(text, className) {
  return Object.assign(document.createElement('button'), { className, textContent: text, type: 'button' });
}

/** Keeps only marks where the position stops following on smoothly (a start, a stop, a jump). */
function trim(marks) {
  const out = [];
  for (let i = 0; i < marks.length; i++) {
    const [s, t] = marks[i], prev = out[out.length - 1], next = marks[i + 1];
    if (!prev || !next || i === marks.length - 1) { out.push(marks[i]); continue; }
    if (t == null && prev[1] == null && next[1] == null) continue; // a run of "not playing"
    if (t != null && prev[1] != null && next[1] != null && next[1] >= t && t >= prev[1]) {
      // On a straight line from the last kept mark to the next one? Then it adds nothing.
      const want = prev[1] + ((next[1] - prev[1]) * (s - prev[0])) / (next[0] - prev[0]);
      if (Math.abs(want - t) < 2 && next[0] - prev[0] < 2) continue;
    }
    out.push(marks[i]);
  }
  return out;
}
