// Loads the drum map and every pattern listed in patterns/index.json.
// Adding a pattern = drop a JSON file in /patterns and list it in index.json.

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

export async function loadRepository() {
  const [drumMap, index] = await Promise.all([
    fetch('data/drum-map.json', NC).then((r) => r.json()),
    fetch('patterns/index.json', NC).then((r) => r.json()),
  ]);
  const patterns = await Promise.all(index.patterns.map(async (file, i) => {
    const json = await fetch(`patterns/${file}`, NC).then((r) => r.json());
    let model = null, error = null;
    try { model = compilePattern(json, drumMap); } catch (e) { error = e.message; console.error(file, e); }
    return { file, order: i, id: json.id, title: json.title, difficulty: json.difficulty, style: json.style,
      description: json.description, tempo: json.tempo, timeSignature: json.timeSignature || '4/4', json, model, error };
  }));
  patterns.sort((a, b) => a.difficulty - b.difficulty || a.order - b.order);
  patterns.forEach((p, i) => (p.number = i + 1));
  return { drumMap, patterns };
}
