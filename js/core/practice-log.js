// Practice log: how long you practised (per day and per lesson or song), how many times
// you played each, your streak of days, and where you left off. Kept on this device only,
// in its own localStorage key so the ticks don't rewrite the settings.
//
// What counts as practice time (see docs/practice-log.md):
// - only on a practice screen (a lesson, a song, the coach or Drum Hero), never while browsing;
// - only while the page is on screen (a hidden tab, a locked phone or another app never count);
// - and only while you're active: in the minute after a tap, key or kit hit, or while
//   something plays, for up to six minutes after the last one (a loop left running stops counting).
// Each tick adds at most TICK seconds, so a phone that slept or a throttled tab adds nothing extra.
//
// A play is a start that keeps going for PLAY_MIN seconds of practice. Where you left off
// is the last thing practised (with its bar, for scores longer than RESUME_MIN_BARS).

const KEY = 'pocket.practice.v1';
export const TICK = 5; // seconds between ticks
export const IDLE_AFTER_INPUT = 60; // seconds of credit after a tap, key or hit, with nothing playing
export const IDLE_WHILE_PLAYING = 6 * 60; // and while something plays
export const PLAY_MIN = 30; // seconds of play before a start counts as a play
export const STREAK_MIN = 120; // seconds of practice a day needs to keep the streak
export const RESUME_MIN_BARS = 9; // a score this long or longer reopens at the bar you left
const KEEP_DAYS = 400;

const empty = () => ({ days: {}, items: {}, last: null });
let data = empty();
try {
  const d = JSON.parse(localStorage.getItem(KEY) || 'null');
  if (d && typeof d === 'object') data = { ...empty(), ...d };
} catch {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(data)); } catch {} };

/** Local calendar day as YYYY-MM-DD. */
export function dayKey(t = Date.now()) {
  const d = new Date(t);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}
const dayBefore = (key) => { const [y, m, d] = key.split('-').map(Number); return dayKey(new Date(y, m - 1, d - 1, 12).getTime()); };

/**
 * Whether this moment counts as practice. Pure, for the tests: `now` and `lastInput` in ms.
 */
export function counts({ now, lastInput, playing, visible, practising }) {
  if (!visible || !practising) return false;
  const since = (now - lastInput) / 1000;
  return since <= IDLE_AFTER_INPUT || (playing && since <= IDLE_WHILE_PLAYING);
}

/** Days in a row with at least STREAK_MIN seconds, ending today (or yesterday, when today has none yet). */
export function streakOf(days, today = dayKey()) {
  let d = (days[today] || 0) >= STREAK_MIN ? today : dayBefore(today);
  let n = 0;
  while ((days[d] || 0) >= STREAK_MIN) { n++; d = dayBefore(d); }
  return n;
}

export const practiceLog = {
  /** Adds `sec` seconds of practice to today and to the item `id` (a lesson or song's pattern id). */
  add(id, sec, extra = {}) {
    const now = Date.now(), day = dayKey(now);
    data.days[day] = (data.days[day] || 0) + sec;
    if (id) {
      const it = (data.items[id] ||= { sec: 0, plays: 0 });
      it.sec += sec;
      it.at = now;
      if ('bar' in extra) { if (extra.bar == null) delete it.bar; else it.bar = extra.bar; }
      data.last = { id, mode: extra.mode || 'score', at: now };
    }
    const keys = Object.keys(data.days);
    if (keys.length > KEEP_DAYS) for (const k of keys.sort().slice(0, keys.length - KEEP_DAYS)) delete data.days[k];
    save();
  },
  countPlay(id) {
    if (!id) return;
    (data.items[id] ||= { sec: 0, plays: 0 }).plays++;
    save();
  },
  /** Sets (or with null forgets) the bar to reopen `id` at. */
  setBar(id, bar) {
    const it = data.items[id];
    if (!it) return;
    if (bar == null) delete it.bar; else it.bar = bar;
    save();
  },
  item: (id) => data.items[id] || null,
  last: () => data.last,
  /** Seconds today, over the last 7 days (today included), and in all. */
  totals() {
    const today = dayKey();
    let week = 0, d = today;
    for (let i = 0; i < 7; i++) { week += data.days[d] || 0; d = dayBefore(d); }
    return { today: data.days[today] || 0, week, all: Object.values(data.days).reduce((a, b) => a + b, 0) };
  },
  /** The last `n` days, oldest first: [{ day, sec }]. */
  recentDays(n = 7) {
    const out = [];
    let d = dayKey();
    for (let i = 0; i < n; i++) { out.unshift({ day: d, sec: data.days[d] || 0 }); d = dayBefore(d); }
    return out;
  },
  streak: () => streakOf(data.days),
};

/** "45 s", "12 min", "1 h 20 min". */
export function fmtDuration(sec) {
  if (sec < 60) return `${Math.round(sec)} s`;
  const m = Math.round(sec / 60);
  if (m < 60) return `${m} min`;
  return `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ''}`;
}

/**
 * Runs the clock. `ctx()` returns { id, mode, playing, practising, bar } for this moment:
 * the item on show, whether anything plays, whether the screen is a practice screen,
 * and the bar to reopen at (null to forget it, undefined to leave it).
 */
export function startPracticeClock(ctx) {
  let lastInput = Date.now();
  let playStart = null; // { id, sec } while one start is being timed
  const touched = () => { lastInput = Date.now(); };
  for (const t of ['pointerdown', 'keydown', 'wheel', 'touchstart']) addEventListener(t, touched, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) touched(); });

  setInterval(() => {
    const c = ctx();
    const ok = counts({ now: Date.now(), lastInput, playing: c.playing, visible: !document.hidden, practising: c.practising && !!c.id });
    if (!c.playing || !c.id || playStart?.id !== c.id) playStart = c.playing && c.id ? { id: c.id, sec: 0, done: false } : null;
    if (!ok) return;
    practiceLog.add(c.id, TICK, { mode: c.mode, ...(c.bar !== undefined && { bar: c.bar }) });
    if (playStart && !playStart.done && (playStart.sec += TICK) >= PLAY_MIN) { playStart.done = true; practiceLog.countPlay(c.id); }
  }, TICK * 1000);

  return { touched, restart() { playStart = null; } };
}
