// Small persisted settings store (localStorage, fails soft).

const KEY = 'pocket.settings.v1';
const defaults = {
  counting: true,
  sticking: true,
  metronome: false,
  countIn: 1,
  loop: true,
  mixer: null,
  muteAll: false,
  tempos: {},
  lastPattern: null,
  levelFilter: 'all',
  legend: false,
  notationSize: 1,
  sideCollapsed: false,
  showInfo: false,
  songDrums: true,
  songOffsets: {},
  loopHintSeen: false,
  songRates: {},
  favorites: [],
  practiced: {},
  lib: {},
};

let state = { ...defaults };
try { state = { ...defaults, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}

export const store = {
  get: (k) => state[k],
  set(k, v) {
    state[k] = v;
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
  },
};
