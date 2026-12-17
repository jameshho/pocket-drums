// Bonbon's voice: she reads her short lines aloud with the browser's own speech
// (speechSynthesis). Off by default; switched in Settings ("Bonbon reads her lines
// aloud") or with the small speaker button beside her. See docs/learn-song-coach.md.
//
//   voice.line(text)  the line on show now: spoken when the voice is on and nothing plays
//   voice.cancel()    stop talking (the card changed, the coach hid, playback started)
//
// Never talks while the song or a pass plays (the app tells it how to know, with
// setBusy). Where speech isn't available the speaker buttons hide and nothing happens.

import { store } from './store.js';

const synth = typeof window !== 'undefined' && 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined' ? window.speechSynthesis : null;
export const canSpeak = !!synth;

// Friendly voices, best first, by name; novelty voices (macOS's Bells, Zarvox…) never.
const LIKED = ['Samantha', 'Ava', 'Allison', 'Susan', 'Karen', 'Moira', 'Tessa', 'Fiona', 'Serena', 'Kate',
  'Google US English', 'Google UK English Female', 'Microsoft Aria', 'Microsoft Jenny', 'Microsoft Libby', 'Microsoft Sonia', 'Microsoft Zira'];
const ODD = /albert|bad news|bahh|bells|boing|bubbles|cellos|deranged|good news|hysterical|jester|organ|superstar|trinoids|whisper|wobble|zarvox|grandpa|grandma|rocko|eddy|reed|sandy|shelley|flo/i;

let busy = () => false;
let current = ''; // the line on show, so switching the voice on reads it straight away
let chosen; // the voice picked, once the list is known

/** How to tell that the song or a pass is playing (the app sets this once). */
export function setBusy(fn) { busy = fn; }

export const voiceOn = () => canSpeak && !!store.get('coachVoice');

function pickVoice() {
  if (chosen !== undefined) return chosen;
  let list = [];
  try { list = synth.getVoices(); } catch {}
  if (!list.length) return null; // not loaded yet: the default voice this time
  const en = list.filter((v) => /^en/i.test(v.lang) && !ODD.test(v.name));
  const score = (v) => {
    const i = LIKED.findIndex((n) => v.name.startsWith(n));
    return (i < 0 ? 100 : i) - (/enhanced|premium|natural/i.test(v.name) ? 50 : 0) - (v.localService ? 1 : 0);
  };
  chosen = en.sort((a, b) => score(a) - score(b))[0] || null;
  return chosen;
}
if (synth) { try { synth.addEventListener?.('voiceschanged', () => { chosen = undefined; }); } catch {} }

/** Words only: no markup, no emoji, the arrows and symbols read as nothing. */
const plain = (s) => String(s ?? '').replace(/<[^>]*>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, 'and')
  .replace(/&[a-z]+;/g, ' ').replace(/[←-⇿☀-➿\u{1F300}-\u{1FAFF}]/gu, '').replace(/\s+/g, ' ').trim();

function say(text) {
  if (!voiceOn() || !text || busy()) return;
  try {
    synth.cancel();
    const u = new SpeechSynthesisUtterance(text);
    const v = pickVoice();
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'en-US';
    u.rate = 1.02;
    u.pitch = 1.15;
    synth.speak(u);
  } catch {}
}

/** The line on show now: read aloud if the voice is on. */
export function line(text) {
  current = plain(text);
  say(current);
}

/** Stop talking; `forget` also drops the line (the card went away). */
export function cancel(forget = false) {
  if (forget) current = '';
  try { synth?.cancel(); } catch {}
}

/** Switch the voice on or off, everywhere: Settings and every speaker button follow. */
export function setVoice(on) {
  store.set('coachVoice', !!on);
  store.set('voiceHint', 9); // found it: no more pointing at the button
  syncButtons();
  if (on) say(current);
  else cancel();
}

function syncButtons() {
  const on = voiceOn();
  document.querySelectorAll('[data-toggle="coachVoice"]').forEach((b) => b.setAttribute('aria-pressed', String(on)));
  document.querySelectorAll('.bb-voice').forEach((b) => {
    b.setAttribute('aria-pressed', String(on));
    b.title = b.ariaLabel = on ? 'Stop reading lines aloud' : 'Read my lines aloud';
    b.querySelector('use')?.setAttribute('href', on ? '#i-speaker' : '#i-speaker-off');
  });
  document.querySelectorAll('.bb-tip').forEach((t) => t.remove());
}

/**
 * The speaker button for a coach card. While the player hasn't found it, the first few
 * cards point at it with a little tip ("I can read my lines aloud"); `hint: false` holds it back.
 */
export function voiceButton({ hint = true } = {}) {
  if (!canSpeak) return '';
  const on = voiceOn();
  const seen = store.get('voiceHint') || 0;
  const tip = hint && seen < 3 ? '<span class="bb-tip" role="note">I can read my lines aloud!</span>' : '';
  if (tip) store.set('voiceHint', seen + 1);
  return `<span class="bb-voice-w"><button type="button" class="bb-voice icon-btn" aria-pressed="${on}" aria-label="${on ? 'Stop reading lines aloud' : 'Read my lines aloud'}" title="${on ? 'Stop reading lines aloud' : 'Read my lines aloud'}"><svg><use href="${on ? '#i-speaker' : '#i-speaker-off'}"/></svg></button>${tip}</span>`;
}

if (typeof document !== 'undefined') {
  // Any speaker button, wherever it is, and the Settings switch.
  document.addEventListener('click', (e) => {
    const b = e.target.closest?.('.bb-voice, [data-toggle="coachVoice"]');
    if (!b) return;
    if (b.classList.contains('bb-voice')) { e.stopPropagation(); setVoice(!voiceOn()); }
    else setTimeout(() => setVoice(!!store.get('coachVoice'))); // after app.js has flipped the setting
  }, true);
}
