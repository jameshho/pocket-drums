// Record take: records the user's real kit through the microphone while they play,
// then plays the take back with Keep / Delete. Keep stores the take in the app and
// downloads it as a file. Takes are listed per pattern or song (js/core/takes.js, this
// device only); one that is neither kept nor deleted stays listed as not kept, also
// after a reload, so nothing recorded is lost.
//
// Rec starts playback too (count-in included) and the take ends a moment after
// playback stops, or at once when the app is hidden or the mic is taken away. While
// recording, where the score was is noted every 50 ms (`marks`: [seconds into the take,
// tick or null]), so playing a take back moves the score with it, and its own screen
// (ui/take-player.js, "Open") can play the music along with it.

import { saveTake, listTakes, deleteTake, newTakeId } from '../core/takes.js';
import { saveFile, fileName } from '../core/save-file.js';

// AAC first: a phone's own players and file apps open .m4a, and few open webm.
const TYPES = ['audio/mp4;codecs=mp4a.40.2', 'audio/mp4', 'audio/webm;codecs=opus', 'audio/webm', 'audio/ogg;codecs=opus'];
const supportedTypes = () => TYPES.filter((t) => MediaRecorder.isTypeSupported?.(t));
const BITRATE = 128000; // the browsers' defaults can be low enough to smear cymbals
const LOUD = 0.98; // a sample this close to full scale is clipped
const TAIL = 1.5; // seconds kept after playback stops: the last crash rings on

const fmtTime = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const fmtDate = (ms) => new Date(ms).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });

/** "Title 2026-12-17 14.05.32.m4a" */
export const takeFileName = (take) => fileName(take.title || 'Take', take.created, take.blob.type);
/** See saveFile(): straight from a tap, before any await. */
const downloadTake = (take) => saveFile(take.blob, takeFileName(take));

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
   * btn: the Record button in the transport. panel: an empty element for the list of takes.
   * note: an empty element over the score, for a short line while recording.
   * hooks from the app:
   *   getPiece() → { id, title, bpm, source, rate } of what's loaded now: source is 'song'
   *   when it plays with the recording (at speed `rate`), else 'app'
   *   getTick() → the score's audible tick now, or null
   *   isPlaying(), startPlayback(), stopPlayback()
   *   canRecord() → '' when playback could start now, else why not
   *   unlock() wakes the app's audio, from a tap; micChanging() says the mic is about to
   *   open or close; audioContext() for the level meter
   *   openTake(take) opens a take's playback screen (ui/take-player.js)
   *   live(on, { time, level, loud }) while recording: the sign in the header (level 0 to 1)
   */
  constructor({ btn, panel, note, hooks }) {
    this.btn = btn;
    this.note = note;
    this.panel = panel;
    this.h = hooks;
    this.rec = null; // the recording running now, see _begin()
    this.starting = false; // waiting for the microphone (the permission question may be open)
    this.unkept = new Map(); // id → take, until it is stored
    this.urls = [];
    this.follow = null; // { audio, marks } while a take of this piece plays: the score follows it
    this.supported = !!(navigator.mediaDevices?.getUserMedia && window.MediaRecorder);
    btn.onclick = () => (this.rec ? this.stop(true) : this.start());
    // Out of sight the browser mutes the mic and may never come back: finish while it can.
    document.addEventListener('visibilitychange', () => { if (document.hidden) this._leaving(); });
    window.addEventListener('pagehide', () => this._leaving());
    if (!this.supported) {
      btn.disabled = true;
      btn.title = 'Recording needs a browser with microphone access';
    }
  }

  /** Call when a different pattern or song loads. `fresh`: id of the take just recorded. */
  async show(fresh = null) {
    const piece = this.h.getPiece();
    if (this.rec) {
      if (piece?.id !== this.rec.piece.id) this.stop(false); // left the lesson: the take ends, and shows there
      return; // keep the recording UI while recording
    }
    if (!fresh) this._stopTakes();
    if (piece?.id !== this.piece?.id) this._clearNotice(); // it was about the last lesson
    this.piece = piece;
    const stored = piece?.id && this.supported ? await listTakes(piece.id).catch(() => []) : [];
    if (this.piece !== piece || this.rec) return;
    this._clearUrls();
    const memory = [...this.unkept.values()].filter((t) => t.piece === piece?.id);
    const all = [...memory, ...stored.filter((t) => !this.unkept.has(t.id))].sort((a, b) => b.created - a.created);
    const now = all.filter((t) => t.id === fresh), takes = all.filter((t) => t.id !== fresh);
    const waiting = takes.filter((t) => t.unkept).length;
    this.panel.replaceChildren(...(this.notice ? [this.notice] : []));
    this.panel.hidden = !all.length && !this.notice;
    for (const t of now) this.panel.append(this._row(t, true));
    if (takes.length) {
      // One line until it is opened, so the list never pushes the score away.
      const h = btn(`${now.length ? 'Earlier takes' : 'My takes'} (${takes.length})${waiting ? ` · ${waiting} not kept yet` : ''}`, 'takes-head');
      const list = document.createElement('div');
      list.className = 'takes-list';
      const show = (on) => { this.listOpen = on; list.hidden = !on; h.setAttribute('aria-expanded', String(on)); if (!on) this._pauseIn(list); };
      h.onclick = () => show(list.hidden);
      for (const t of takes) list.append(this._row(t));
      this.panel.append(h, list);
      show(!!this.listOpen);
    }
  }

  /** The score position a take playing in the list is at, else undefined. */
  scoreTick() {
    const f = this.follow;
    if (!f || f.audio.paused) return undefined;
    return tickAt(f.marks, f.audio.currentTime);
  }

  /** The app calls this whenever playback starts or stops. */
  playbackChanged(playing) {
    // Opening or leaving a lesson stops playback first: once that's done, show its own takes.
    queueMicrotask(() => { if (this.h.getPiece()?.id !== (this.rec?.piece || this.piece)?.id) this.show(); });
    if (this.rec) {
      if (playing) { this.sawPlay = true; clearTimeout(this.tailTimer); this.tailTimer = null; }
      else if (this.sawPlay && !this.tailTimer) this.tailTimer = setTimeout(() => this.stop(false), TAIL * 1000);
      return;
    }
    if (playing) this._stopTakes(); // the app plays: a take playing alone stops
  }

  async start() {
    if (this.rec || this.starting) return; // a second tap while the permission question is open
    const piece = this.h.getPiece();
    const why = this.h.canRecord();
    if (!piece || why) { if (why) this._notice(why); return; }
    this._stopTakes();
    this.starting = true;
    this.btn.setAttribute('aria-busy', 'true');
    // iOS: the 'playback' session the drums use blocks the mic.
    this._session('play-and-record');
    this.h.unlock(); // inside the tap: after the wait below it no longer counts as one
    let stream = null, problem = '';
    try {
      // Drums: turn off voice processing, which squashes and gates hits.
      stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
      });
      this.h.micChanging();
      if (this.h.getPiece()?.id !== piece.id) problem = 'left';
      else if (document.hidden) problem = 'Not recording: the app went to the background.';
      else if (!this._begin(stream, piece)) problem = 'This browser could not start a recording.';
    } catch (e) {
      problem = e?.name === 'NotAllowedError' ? 'Microphone blocked. Allow it for this site in the browser settings to record.'
        : e?.name === 'NotReadableError' ? 'The microphone is in use by another app. Close it and try again.'
          : e?.name === 'NotFoundError' ? 'No microphone found to record from.'
            : 'The microphone could not be started.';
    }
    this.starting = false;
    this.btn.removeAttribute('aria-busy');
    if (!problem) return;
    stream?.getTracks().forEach((tr) => tr.stop());
    this._session('playback');
    if (problem !== 'left') this._notice(problem);
  }

  /** Starts recording `stream`; false if the browser can't. */
  _begin(stream, piece) {
    const rec = {
      stream, piece, id: newTakeId(), chunks: [], marks: [], t0: performance.now(), endedAt: 0,
      mr: null, type: '', meter: null, loud: 0, why: '', done: false,
    };
    for (const type of [...supportedTypes(), '']) {
      try {
        const mr = new MediaRecorder(stream, { ...(type && { mimeType: type }), audioBitsPerSecond: BITRATE });
        mr.onstart = () => { rec.t0 = performance.now(); rec.marks.length = 0; };
        mr.ondataavailable = (e) => { if (e.data.size) rec.chunks.push(e.data); };
        mr.onerror = () => { rec.why = 'The recording stopped because of an error. What was recorded is kept here.'; this.stop(false); };
        mr.onstop = () => this._finish(rec);
        mr.start(1000);
        rec.mr = mr;
        rec.type = type;
        break;
      } catch {} // says it supports the type but can't: try the next
    }
    if (!rec.mr) return false;
    const lost = () => {
      if (this.rec !== rec || rec.endedAt) return;
      rec.why = 'The microphone was taken away, so the take ended there.';
      this.stop(true);
    };
    for (const tr of stream.getAudioTracks()) {
      tr.onended = lost;
      tr.onmute = () => setTimeout(() => { if (tr.muted) lost(); }, 1500); // a call, or Siri
    }
    this._clearNotice();
    this.rec = rec;
    this.sawPlay = false;
    this._setBtn(true);
    this._live(rec);
    if (this.h.isPlaying()) this.sawPlay = true;
    else this.h.startPlayback();
    return true;
  }

  /**
   * While recording nothing is added above the score, so it never moves: the Record button
   * shows the time and the mic's level, and a short line over the score's foot says what
   * matters (headphones, once at the start; hits that are too loud), then goes.
   */
  _live(rec) {
    this.panel.replaceChildren();
    this.panel.hidden = true;
    const clock = this.btn.querySelector('.rec-label'), level = this.btn.querySelector('.rec-level'), bar = level.firstElementChild;
    rec.meter = this._meter(rec.stream);
    level.hidden = !rec.meter;
    let shown = -1, vol = 0, warned = -Infinity;
    if (!this.hinted) { this.hinted = true; this._say('The mic hears the app too: headphones give a clean take.', 5000); }
    this.timer = setInterval(() => {
      const now = performance.now(), s = (now - rec.t0) / 1000;
      const t = this.h.getTick();
      rec.marks.push([Math.round(s * 1000) / 1000, t == null ? null : Math.round(t)]);
      if (Math.floor(s) !== shown) { shown = Math.floor(s); clock.textContent = fmtTime(s); }
      if (!rec.meter) { this.h.live(true, { time: fmtTime(s), level: 0, loud: false }); return; }
      const { peak, clipped } = rec.meter.read();
      vol = Math.max(peak, vol * 0.85); // falls slowly enough to see
      const height = Math.max(0, Math.min(1, 1 + Math.log10(vol || 1e-6) / 2.5)); // -50 dB to 0
      bar.style.transform = `scaleX(${height})`;
      if (clipped) {
        rec.loud++;
        rec.loudUntil = now + 1500;
        // Said now and then, not on every hit: the level turning red shows each one.
        if (rec.loud > 1 && now - warned > 30000) { warned = now; this._say('Too loud for the mic: move it further from the kit.', 4000); }
      }
      const loud = now < (rec.loudUntil || 0);
      this.btn.classList.toggle('loud', loud);
      this.h.live(true, { time: fmtTime(s), level: height, loud });
    }, 50);
  }

  /** A short line over the foot of the score while recording. */
  _say(text, ms) {
    clearTimeout(this.sayTimer);
    this.note.textContent = text;
    this.note.hidden = !text;
    if (text) this.sayTimer = setTimeout(() => this._say(''), ms);
  }

  /** Reads the peak of the last moment of `stream`, or null where that can't be done. */
  _meter(stream) {
    try {
      const ctx = this.h.audioContext();
      const src = ctx.createMediaStreamSource(stream), an = ctx.createAnalyser(), mute = ctx.createGain();
      an.fftSize = 4096; // 85 ms at 48 kHz: no gap between two reads
      mute.gain.value = 0;
      src.connect(an).connect(mute).connect(ctx.destination); // some browsers only run what reaches the output
      const buf = new Float32Array(an.fftSize);
      return {
        read: () => {
          an.getFloatTimeDomainData(buf);
          let peak = 0, over = 0;
          for (const x of buf) { const v = Math.abs(x); if (v > peak) peak = v; if (v >= LOUD) over++; }
          return { peak, clipped: over > 2 };
        },
        close: () => { src.disconnect(); an.disconnect(); mute.disconnect(); },
      };
    } catch { return null; }
  }

  /** byUser: Rec pressed again, so playback stops too. */
  stop(byUser) {
    const rec = this.rec;
    if (!rec || rec.endedAt) return;
    rec.endedAt = performance.now();
    clearInterval(this.timer);
    clearTimeout(this.tailTimer);
    this.tailTimer = null;
    if (byUser && this.h.isPlaying()) this.h.stopPlayback();
    try { if (rec.mr.state !== 'inactive') rec.mr.stop(); } catch {}
    setTimeout(() => this._finish(rec), 2000); // in case the browser never says it stopped
  }

  /** The app is going out of sight or closing. */
  _leaving() {
    const rec = this.rec;
    if (!rec || rec.done) return;
    rec.why ||= 'The take ended when the app went to the background.';
    this.stop(false);
    rec.stream.getTracks().forEach((tr) => tr.stop()); // the mic is off now, not when we're back
    // The last second may never be delivered: store what is here, and _finish() replaces it.
    if (rec.chunks.length) saveTake(this._take(rec)).catch(() => {});
  }

  _take(rec) {
    const type = rec.mr.mimeType || rec.type || rec.chunks[0]?.type || 'audio/webm';
    const { piece } = rec;
    return { id: rec.id, created: Date.now(), piece: piece.id, title: piece.title || 'Take', bpm: piece.bpm || null,
      source: piece.source || 'app', rate: piece.rate || 1,
      blob: new Blob(rec.chunks, { type }), type, duration: (rec.endedAt - rec.t0) / 1000, marks: trim(rec.marks),
      loud: rec.loud > 1, unkept: true };
  }

  _finish(rec) {
    if (rec.done) return;
    rec.done = true;
    rec.endedAt ||= performance.now();
    clearInterval(this.timer);
    clearTimeout(this.tailTimer);
    this.tailTimer = null;
    rec.meter?.close();
    rec.stream.getTracks().forEach((tr) => tr.stop());
    this._session('playback');
    this.rec = null;
    this._setBtn(false);
    const here = this.h.getPiece()?.id === rec.piece.id;
    if (!rec.chunks.length) {
      this.show();
      if (here) this._notice('Nothing was recorded. Try again.');
      return;
    }
    const take = this._take(rec);
    this.unkept.set(take.id, take);
    saveTake(take).then(() => { if (this.unkept.get(take.id) === take) this.unkept.delete(take.id); }, () => {}); // stays in memory
    this.show(take.id);
    if (rec.why && here) this._notice(rec.why);
    else if (!here && this.piece) this._notice(`Your take of “${take.title}” is waiting in that lesson.`);
  }

  /** iOS: which kind of audio the app is using. Changing it briefly interrupts what plays. */
  _session(type) {
    this.h.micChanging();
    try { if (navigator.audioSession) navigator.audioSession.type = type; } catch {}
  }

  _setBtn(on) {
    this.btn.setAttribute('aria-pressed', String(on));
    this.btn.classList.toggle('recording', on);
    this.btn.setAttribute('aria-label', on ? 'Stop recording' : 'Record take');
    this.btn.title = on ? 'Stop recording' : 'Record yourself through the microphone (starts playback)';
    const label = this.btn.querySelector('.rec-label');
    if (label) label.textContent = on ? '0:00' : 'Rec';
    this.h.live(on, { time: '0:00', level: 0, loud: false });
    if (on) return;
    this.btn.classList.remove('loud');
    this.btn.querySelector('.rec-level').hidden = true;
    this._say('');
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
      // One take at a time, and the app's own playback stops.
      for (const o of this.panel.querySelectorAll('audio')) if (o !== a) o.pause();
      if (this.h.isPlaying()) this.h.stopPlayback();
      this.follow = ours() ? { audio: a, marks: take.marks } : null;
    });
    const end = () => { if (this.follow?.audio === a) this.follow = null; };
    a.addEventListener('pause', () => { if (a.paused) end(); }); // the event comes late: it may play again by then
    a.addEventListener('ended', end);
    return a;
  }

  _pauseIn(el) { for (const o of el.querySelectorAll('audio')) o.pause(); }

  _stopTakes() {
    for (const o of this.panel.querySelectorAll('audio')) o.pause();
    this.follow = null;
  }

  /** `fresh`: just recorded, so it plays straight away. */
  _row(t, fresh = false) {
    const row = document.createElement('div');
    row.className = t.unkept ? 'take take-new' : 'take';
    const info = document.createElement('div');
    info.className = 'take-info';
    const len = fmtTime(t.duration || 0);
    info.textContent = fresh ? `New take · ${len}`
      : `${t.unkept ? 'Not kept yet · ' : ''}${fmtDate(t.created)} · ${len}${t.bpm ? ` · ${Math.round(t.bpm)} bpm` : ''}`;
    const audio = this._audio(t);
    const acts = document.createElement('div');
    acts.className = 'take-acts';
    const open = btn('Open', 'text-btn');
    open.title = 'Play it with the music, set the volumes and save it';
    open.setAttribute('aria-label', fresh ? 'Open new take' : `Open take from ${fmtDate(t.created)}`);
    open.onclick = () => { this._stopTakes(); this.h.openTake(t); };
    acts.append(open);
    const del = btn('Delete', 'text-btn danger');
    if (t.unkept) {
      const keep = btn('Keep', 'text-btn take-keep');
      keep.title = 'Keep it in the app and download it as a file';
      keep.onclick = () => { keep.disabled = true; this._keep(t).finally(() => (keep.disabled = false)); };
      del.onclick = async () => {
        this.unkept.delete(t.id);
        await deleteTake(t.id).catch(() => {});
        this.show();
      };
      acts.append(keep, del);
      // May be refused (iOS wants a tap): then it just waits there.
      if (fresh && !document.hidden) setTimeout(() => { if (!this.h.isPlaying() && audio.isConnected) audio.play().catch(() => {}); }, 0);
    } else {
      const when = fmtDate(t.created);
      const down = btn('Download', 'text-btn');
      down.setAttribute('aria-label', `Download take from ${when}`);
      down.onclick = async () => {
        if (await downloadTake(t) === 'link') this._notice(`Downloading “${takeFileName(t)}”.`);
      };
      del.setAttribute('aria-label', `Delete take from ${when}`);
      del.onclick = async () => {
        if (!confirm('Delete this take? It can’t be brought back.')) return;
        await deleteTake(t.id).catch(() => {});
        this.show();
      };
      acts.append(down, del);
    }
    row.append(info, audio, acts);
    if (t.unkept && t.loud) {
      row.append(Object.assign(document.createElement('div'), { className: 'take-notice',
        textContent: 'Some hits were too loud for the mic and may sound distorted. Try it further from the kit.' }));
    }
    return row;
  }

  /** Keep: the file and the app's own copy, each whether or not the other works. */
  async _keep(t) {
    const file = downloadTake(t); // first, while the tap still counts
    const { unkept, ...kept } = t;
    const stored = await saveTake(kept).then(() => true, () => false);
    if (stored) {
      this.unkept.delete(t.id);
      this.show();
    } else this.unkept.set(t.id, t);
    const how = await file; // the share sheet can stay open a while
    const name = takeFileName(t);
    this._notice(stored
      ? { link: `Kept in the app. Downloading “${name}” too.`, shared: 'Kept in the app, and the file was handed over.',
        cancelled: 'Kept in the app. No file saved: tap Download to save one.' }[how]
      : { link: `Downloading “${name}”. The app has no copy of its own, so save the file.`,
        shared: 'The file was handed over. The app has no copy of its own.',
        cancelled: 'Not saved yet: tap Keep to try again.' }[how]);
  }

  /** A message at the top of the panel for a few seconds; it stays through a redraw. */
  _notice(text) {
    this._clearNotice();
    const n = this.notice = document.createElement('div');
    n.className = 'take-notice';
    n.setAttribute('role', 'status');
    n.textContent = text;
    this.panel.hidden = false;
    this.panel.prepend(n);
    this.noticeTimer = setTimeout(() => {
      this._clearNotice();
      if (!this.panel.children.length) this.panel.hidden = true;
    }, 9000);
  }

  _clearNotice() {
    clearTimeout(this.noticeTimer);
    this.notice?.remove();
    this.notice = null;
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
