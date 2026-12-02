// Loads the drum map, the catalog and every pattern listed in patterns/index.json.
// Adding a pattern = drop a JSON file in /patterns and list it in a chapter of
// index.json. The order of chapters (and of patterns inside them) is the order
// of the learning paths: numbering follows it.
//
// The same pattern objects are then organised three ways, never copied:
//   patterns: lessons without a song, grouped by data/catalog.json categories
//   songs:    one entry per song (its full score plus its lessons)
//   chapters: the course units, in index.json order (grouped into index.json's parts)

import { compilePattern } from './pattern.js';
import { readMyScores } from './my-scores.js';

export const LEVELS = [
  { name: 'Beginner', min: 1, max: 2 },
  { name: 'Elementary', min: 3, max: 4 },
  { name: 'Intermediate', min: 5, max: 6 },
  { name: 'Advanced', min: 7, max: 8 },
  { name: 'Expert', min: 9, max: 10 },
];

export const levelOf = (d) => LEVELS.find((l) => d >= l.min && d <= l.max) || LEVELS[LEVELS.length - 1];

const NC = { cache: 'no-cache' };

/** index.json → [{ file, chapter }] in path order. Accepts the old flat format too. */
export function flattenIndex(index) {
  const chapters = index.chapters || [{ id: 'all', title: 'Patterns', patterns: index.patterns || [] }];
  const out = [];
  chapters.forEach((c, ci) => c.patterns.forEach((file) => out.push({ file, chapter: { index: ci, id: c.id, title: c.title, intro: c.intro || '', part: c.part || null,
    objective: c.objective || '', concepts: c.concepts || [], skills: c.skills || [] } })));
  return out;
}

export async function loadRepository() {
  const [drumMap, index, catalog] = await Promise.all([
    fetch('data/drum-map.json', NC).then((r) => r.json()),
    fetch('patterns/index.json', NC).then((r) => r.json()),
    fetch('data/catalog.json', NC).then((r) => r.json()),
  ]);
  const patterns = await Promise.all(flattenIndex(index).map(async ({ file, chapter }, i) => {
    const json = await fetch(`patterns/${file}`, NC).then((r) => r.json());
    return toEntry(json, drumMap, { file, order: i, chapter });
  }));
  patterns.forEach((p, i) => (p.number = i + 1));
  const chapters = [];
  for (const p of patterns) {
    if (!chapters[p.chapter.index]) chapters[p.chapter.index] = { ...p.chapter, number: p.chapter.index + 1, patterns: [] };
    chapters[p.chapter.index].patterns.push(p);
  }
  // Chapters and their sections: each pattern is one section of its chapter ("3.2").
  chapters.filter(Boolean).forEach((c, ci) => {
    c.number = ci + 1;
    c.patterns.forEach((p, k) => { p.chapterRef = c; p.sectionNo = k + 1; });
  });
  const fallback = catalog.categories[0].id;
  for (const p of patterns) {
    p.kind = p.song ? 'song' : 'pattern';
    if (!p.song) p.category = catalog.patterns[p.id] || fallback;
  }
  return {
    drumMap, catalog, patterns,
    chapters: chapters.filter(Boolean),
    parts: index.parts || [],
    categories: catalog.categories,
    songs: songsOf(patterns, catalog),
    mine: myScoresChapter(drumMap),
  };
}

const slug = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[^\w\u3400-\u9fff]+/g, '-').replace(/^-|-$/g, '');

/** One entry per song: its full score (if any) first, then its lessons in path order. */
function songsOf(patterns, catalog) {
  const by = new Map();
  for (const p of patterns) {
    if (!p.song) continue;
    const key = p.song.title;
    if (!by.has(key)) by.set(key, []);
    by.get(key).push(p);
  }
  return [...by.entries()].map(([title, list]) => {
    const full = list.find((p) => p.song.sync) || null;
    const lessons = list.filter((p) => p !== full);
    const main = full || lessons[0];
    const bpm = Math.round(full?.song.sync.bpm || main.tempo?.bpm || 0);
    const song = {
      id: slug(title), title, artist: main.song.artist, genre: catalog.songs[title]?.genre || main.style,
      cover: catalog.songs[title]?.cover || null, // optional album artwork, e.g. "covers/levitating.jpg"
      difficulty: main.difficulty, bpm, full, lessons, main, items: full ? [full, ...lessons] : lessons,
    };
    list.forEach((p) => (p.songRef = song));
    return song;
  });
}

function toEntry(json, drumMap, extra) {
  let model = null, error = null;
  try { model = compilePattern(json, drumMap); } catch (e) { error = e.message; console.error(json.id, e); }
  return { ...extra, id: json.id, title: json.title, difficulty: json.difficulty, style: json.style,
    description: json.description, tempo: json.tempo, timeSignature: json.timeSignature || '4/4',
    song: json.song || null, json, model, error };
}

/** The My Scores chapter, rebuilt from this device's storage (see my-scores.js). */
export function myScoresChapter(drumMap) {
  const chapter = { id: 'mine', title: 'My Scores', mine: true,
    intro: 'Full scores you import for your own practice. They are stored only on this device and are never uploaded or shared.' };
  const patterns = readMyScores().map((json, i) => ({ ...toEntry(json, drumMap, { chapter }), mine: true, number: i + 1 }));
  return { ...chapter, patterns };
}
