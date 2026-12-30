// The phone's pattern sets: four levels, six patterns each, always the same six, easiest
// first. Six patterns take about ten minutes. Shown by ui/phone.js; progress is kept in
// store 'sets' ({ [set id]: { at, done: { [pattern id]: 'groove' | 'challenge' }, when } }),
// which holds unfinished sets only.

import { store } from '../ui/store.js';

export const ROUNDS = 4; // how many times a pattern is played before "How did that feel?"

export const SETS = [
  {
    id: 'first-beats', title: 'First beats', line: 'Simple grooves that already sound good.',
    patterns: [
      ['half-moon', 'Slow and huge. The snare waits for beat 3.'],
      ['open-road', 'An easy ride groove, then a two-beat fill.'],
      ['downstairs', 'Three bars of beat, then walk down the drums.'],
      ['neon-floor', 'The kick on every beat. Made for dancing.'],
      ['motor-city', 'Snare on all four beats, bright and bouncy.'],
      ['saturday-night', 'Disco: the hi-hat opens between the kicks.'],
    ],
  },
  {
    id: 'the-pocket', title: 'Finding the pocket', line: 'Hip-hop, a big ballad, your first shuffle.',
    patterns: [
      ['downtown', 'Bright, with a pushed kick.'],
      ['boom-bap', 'Heavy kick, fat snare, a little lazy.'],
      ['easy-shuffle', 'Long-short, long-short.'],
      ['power-ballad', 'Slow and big, with a fill down the toms.'],
      ['city-lights', 'Quick hi-hats in one hand, and a fast fill.'],
      ['round-trip', 'Two fills in four bars. Keep the kick steady.'],
    ],
  },
  {
    id: 'pushing-it', title: 'Pushing it', line: 'Reggae, jungle toms and fast punk.',
    patterns: [
      ['one-drop', 'Reggae: nothing on beat 1, everything on 3.'],
      ['jungle-toms', 'The floor tom takes over from the hi-hat.'],
      ['house-party', 'Open hi-hats between the kicks, all night.'],
      ['ghost-town', 'Quiet snare taps hiding between the hi-hats.'],
      ['swing-time', 'Jazz: ding, ding-a-ding on the ride.'],
      ['punk-skank', 'Two notes taking turns, very fast.'],
    ],
  },
  {
    id: 'show-off', title: 'Show-off', line: 'Odd time, linear funk, half-time shuffles.',
    patterns: [
      ['rolling-shuffle', 'A shuffle on the ride, filled with ghost notes.'],
      ['linear-motion', 'One drum at a time, locked together.'],
      ['afterglow', 'Your left foot works as hard as your right.'],
      ['slow-roller', 'The half-time shuffle, a step at a time.'],
      ['seven-bridges', 'Seven beats to the bar that still flow.'],
      ['velvet-shuffle', 'Whisper-quiet ghost notes, one heavy backbeat.'],
    ],
  },
];

export const setOf = (id) => SETS.find((s) => s.id === id) || null;
export const nextSet = (set) => SETS[SETS.indexOf(set) + 1] || null;

/** Challenge speed: about an eighth faster than written, on a round number. */
export const challengeBpm = (bpm) => Math.max(Math.round(bpm) + 5, Math.round((bpm * 1.12) / 5) * 5);
/** "Slow it down a little": 15 % off the tempo just played, and never a crawl. */
export const slowerBpm = (bpm) => Math.max(40, Math.round(bpm * 0.85));

/** A pattern's score ROUNDS times over, so the last round ends by itself. */
export const roundsOf = (json) => ({ ...json, measures: Array.from({ length: ROUNDS }, () => json.measures).flat() });

const all = () => store.get('sets') || {};
export const progressOf = (id) => all()[id] || { at: 0, done: {} };
export function saveProgress(id, p) { store.set('sets', { ...all(), [id]: { ...p, when: Date.now() } }); }
export function clearProgress(id) {
  const { [id]: _, ...rest } = all();
  store.set('sets', rest);
}

/** The set last left half-way: { set, at, when }, or null. Opening one without playing it doesn't count. */
export function unfinished() {
  const open = SETS.map((set) => ({ set, ...progressOf(set.id) })).filter((x) => x.when && Object.keys(x.done).length);
  return open.sort((a, b) => b.when - a.when)[0] || null;
}
