// Small persisted settings store (localStorage, fails soft).

const KEY = 'pocket.settings.v1';
const defaults = {
  counting: true,
  sticking: true,
  colorNotes: false,
  metronome: false,
  countIn: 1,
  loop: true,
  mixer: null,
  muteAll: false,
  tempos: {},
  lastPattern: null,
  levelFilter: 'all',
  notationSize: 1,
  sideCollapsed: false,
  songDrums: false,
  songOffsets: {},
  loopHintSeen: false,
  coachVoice: false,
  songRates: {},
  favorites: [],
  practiced: {},
  lib: {},
};

let state = { ...defaults };
try { state = { ...defaults, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}
migrate();

/**
 * Library filters saved before the Course page was renamed: its state was kept under
 * lib.paths, and the course-order sort was called 'path'. Moved once, then saved.
 */
function migrate() {
  const lib = state.lib && typeof state.lib === 'object' ? { ...state.lib } : {};
  let changed = false;
  if (lib.paths) {
    if (!lib.course) lib.course = lib.paths;
    delete lib.paths;
    changed = true;
  }
  for (const k of Object.keys(lib)) {
    if (lib[k]?.sort === 'path') { lib[k] = { ...lib[k], sort: 'course' }; changed = true; }
  }
  if (!changed) return;
  state.lib = lib;
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
}

/**
 * What Settings' "Reset to defaults" clears: preferences only. The user's own records stay:
 * favorites, practiced, playBest, kitBest, lastPattern, lib and levelFilter (library
 * filters), loopHintSeen, coachMet and voiceHint (hints already shown) and kitOn (reconnect the kit next time).
 */
export const PREFS = [
  'counting', 'sticking', 'colorNotes', 'notationSize', 'metronome', 'countIn', 'loop', 'view', 'views', 'sideCollapsed',
  'mixer', 'muteAll', 'tempos', 'songDrums', 'songOffsets', 'songRates', 'playOpts',
  'kitScore', 'kitMute', 'kitKeys', 'kitMap', 'kitLatency', 'coachVoice',
];

export const store = {
  get: (k) => state[k],
  set(k, v) {
    state[k] = v;
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
  },
  /** Puts `keys` back to their defaults (or unset). */
  reset(keys) {
    for (const k of keys) {
      if (k in defaults) state[k] = JSON.parse(JSON.stringify(defaults[k]));
      else delete state[k];
    }
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
  },
};
