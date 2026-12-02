#!/usr/bin/env node
// Validates every pattern listed in patterns/index.json with the app's own compiler.
import fs from 'node:fs';
import path from 'node:path';
import { compilePattern } from '../js/core/pattern.js';
import { flattenIndex } from '../js/core/repo.js';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const drumMap = JSON.parse(fs.readFileSync(path.join(root, 'data/drum-map.json'), 'utf8'));
const index = JSON.parse(fs.readFileSync(path.join(root, 'patterns/index.json'), 'utf8'));
const catalog = JSON.parse(fs.readFileSync(path.join(root, 'data/catalog.json'), 'utf8'));
const categories = new Set(catalog.categories.map((c) => c.id));
let failed = 0;
const ids = new Set();
let lastChapter = null;
for (const { file, chapter } of flattenIndex(index)) {
  if (chapter.title !== lastChapter) { console.log(`\n— ${chapter.title}`); lastChapter = chapter.title; }
  try {
    const json = JSON.parse(fs.readFileSync(path.join(root, 'patterns', file), 'utf8'));
    const m = compilePattern(json, drumMap);
    if (ids.has(m.id)) throw new Error('Duplicate id ' + m.id);
    ids.add(m.id);
    const codes = new Set(m.events.map((e) => e.code));
    const song = json.song ? `  ♪ ${json.song.title}` : '';
    // data/catalog.json: every pattern without a song has a category, every song a genre.
    if (!json.song && !categories.has(catalog.patterns[json.id])) throw new Error(`add "${json.id}" to a category in data/catalog.json`);
    if (json.song && !catalog.songs[json.song.title]?.genre) throw new Error(`add a genre for "${json.song.title}" in data/catalog.json`);
    if (json.song && !/^https:\/\/www\.youtube\.com\/watch\?v=[\w-]{11}$/.test(json.song.video || '')) throw new Error('song.video must be a YouTube watch URL');
    if (json.song?.sync && !(Number.isFinite(json.song.sync.start) && json.song.sync.start >= 0)) throw new Error('song.sync.start must be the video time (seconds) where bar 1 begins');
    if (json.song?.sync?.bpm != null && !(json.song.sync.bpm > 0)) throw new Error('song.sync.bpm must be a tempo');
    if (json.song?.sync?.hideVideo != null && typeof json.song.sync.hideVideo !== 'boolean') throw new Error('song.sync.hideVideo must be true or false');
    const pts = json.song?.sync?.points;
    if (pts != null) {
      if (!Array.isArray(pts) || pts.length < 2) throw new Error('song.sync.points must list at least two [bar, seconds] downbeats');
      pts.forEach((pt, i) => {
        if (!Array.isArray(pt) || pt.length !== 2 || !Number.isInteger(pt[0]) || pt[0] < 1 || pt[0] > m.measures.length + 1 || !Number.isFinite(pt[1]) || pt[1] < 0)
          throw new Error(`song.sync.points[${i}] must be [bar (1–${m.measures.length + 1}), seconds]`);
        if (i && !(pt[0] > pts[i - 1][0] && pt[1] > pts[i - 1][1])) throw new Error(`song.sync.points[${i}] must come after the previous point (bar and time)`);
      });
    }
    (json.song?.map || []).forEach((row, i, all) => {
      if (!Number.isFinite(row.t) || row.t < 0 || !row.section || !row.play) throw new Error(`song.map[${i}] needs t (seconds), section and play`);
      if (i && row.t <= all[i - 1].t) throw new Error(`song.map[${i}] must come after the previous section`);
    });
    console.log(`✓ ${file.padEnd(30)} ★${String(m.difficulty).padEnd(3)} ${m.measures.length} bars  ${m.events.length} hits  [${[...codes].join(' ')}]${song}`);
  } catch (e) {
    failed++;
    console.log(`✗ ${file}: ${e.message}`);
  }
}
for (const id of Object.keys(catalog.patterns)) {
  if (!ids.has(id)) { failed++; console.log(`✗ data/catalog.json lists "${id}", which is not in patterns/index.json`); }
}
process.exit(failed ? 1 : 0);
