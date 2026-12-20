#!/usr/bin/env node
// Prints the song coach's plan for a song: its sections, tricky spots and steps.
//   node tools/song-plan.mjs <pattern id or file>      e.g. s42h-24k-magic-full
// Same analysis the app runs (js/core/song-analysis.js), so ratings can be tuned here.
import { readFileSync, existsSync } from 'node:fs';
import { compilePattern } from '../js/core/pattern.js';
import { analyseSong } from '../js/core/song-analysis.js';
import { detailsOf, placeDetails } from '../js/core/note-details.js';

const arg = process.argv[2];
if (!arg) { console.error('usage: node tools/song-plan.mjs <pattern id or file>'); process.exit(1); }
const file = existsSync(arg) ? arg : `patterns/${arg.replace(/\.json$/, '')}.json`;
const map = JSON.parse(readFileSync('data/drum-map.json', 'utf8'));
const model = compilePattern(JSON.parse(readFileSync(file, 'utf8')), map);
const a = analyseSong(model, (c) => map.instruments[c]?.lane || 'snare');

console.log(`${model.title || arg} · ${a.bars.length} bars · ${a.bpm} bpm`);
console.log('\nSections');
for (const s of a.sections) console.log(`  ${String(s.a + 1).padStart(3)}–${String(s.z + 1).padEnd(4)} ${s.name}`);
console.log('\nTricky spots');
for (const r of a.spots) console.log(`  bar ${r.a + 1}${r.z > r.a ? '–' + (r.z + 1) : ''}  ${r.rating.toFixed(1)}  ${r.why} (${r.section}, ×${r.count})  [${r.feats.join(' ')}]`);
console.log('\nSteps');
a.steps.forEach((s, i) => console.log(`  ${String(i + 1).padStart(2)}. ${s.kind.padEnd(7)} bars ${s.a + 1}–${s.z + 1}  ${s.rating.toFixed(1)}  ${s.why}`));

const details = detailsOf(model), home = placeDetails(a.steps, details);
console.log('\nSmall details, and the step that explains each');
for (const d of details) console.log(`  step ${String(home[d.id] + 1).padStart(2)}  ${d.name}  (${d.where.length} bar${d.where.length > 1 ? 's' : ''}, first bar ${d.where[0].bar + 1})`);
