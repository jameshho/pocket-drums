// Small persisted settings store (localStorage, fails soft).

const KEY = 'pocket.settings.v1';
const defaults = {
  counting: true,
  sticking: true,
  colorNotes: false,
  paper: false, // the score in black on cream paper
  dark: true, // the app's own choice, not the device's
  snow: true, // a few flakes, and a drift above the practice controls (visual/snow.js)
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
  appDrums: true, // the app's drums, practising without the recording (ui/app-drums.js)
  songDrums: false, // and with Play with song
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
 * Settings saved by older versions, moved once, then saved. Library filters from before the Course page was renamed
 * (its state was kept under lib.paths, and the course-order sort was called 'path'), and the old "Mute app drums".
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
  // "Mute app drums" in the kit panel became the App drums switch, which is the other way round.
  if ('kitMute' in state) {
    if (state.kitMute) state.appDrums = false;
    delete state.kitMute;
    changed = true;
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
  'dark', 'snow', 'counting', 'sticking', 'colorNotes', 'paper', 'notationSize', 'metronome', 'countIn', 'loop', 'view', 'views', 'sideCollapsed',
  'mixer', 'muteAll', 'tempos', 'appDrums', 'songDrums', 'songOffsets', 'songRates', 'playOpts',
  'kitScore', 'kitKeys', 'kitMap', 'kitLatency', 'coachVoice',
  'takeLevels', 'takeNudge', 'songFileStarts',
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
