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

export const store = {
  get: (k) => state[k],
  set(k, v) {
    state[k] = v;
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
  },
};
