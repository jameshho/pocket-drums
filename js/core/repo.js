// Loads the drum map and every pattern listed in patterns/index.json.
// Adding a pattern = drop a JSON file in /patterns and list it in a chapter of
// index.json. The order of chapters (and of patterns inside them) is the order
// of the learning path: numbering and previous/next follow it.

import { compilePattern } from './pattern.js';

export const LEVELS = [
  { name: 'Beginner', min: 1, max: 2 },
  { name: 'Novice', min: 3, max: 4 },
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
  chapters.forEach((c, ci) => c.patterns.forEach((file) => out.push({ file, chapter: { index: ci, id: c.id, title: c.title, intro: c.intro || '' } })));
  return out;
}

export async function loadRepository() {
  const [drumMap, index] = await Promise.all([
    fetch('data/drum-map.json', NC).then((r) => r.json()),
    fetch('patterns/index.json', NC).then((r) => r.json()),
  ]);
  const patterns = await Promise.all(flattenIndex(index).map(async ({ file, chapter }, i) => {
    const json = await fetch(`patterns/${file}`, NC).then((r) => r.json());
    let model = null, error = null;
    try { model = compilePattern(json, drumMap); } catch (e) { error = e.message; console.error(file, e); }
    return { file, order: i, chapter, id: json.id, title: json.title, difficulty: json.difficulty, style: json.style,
      description: json.description, tempo: json.tempo, timeSignature: json.timeSignature || '4/4',
      song: json.song || null, json, model, error };
  }));
  patterns.forEach((p, i) => (p.number = i + 1));
  const chapters = [];
  for (const p of patterns) {
    if (!chapters[p.chapter.index]) chapters[p.chapter.index] = { ...p.chapter, number: p.chapter.index + 1, patterns: [] };
    chapters[p.chapter.index].patterns.push(p);
  }
  return { drumMap, patterns, chapters: chapters.filter(Boolean) };
}
