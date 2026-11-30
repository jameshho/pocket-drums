#!/usr/bin/env node
// Validates every pattern listed in patterns/index.json with the app's own compiler.
import fs from 'node:fs';
import path from 'node:path';
import { compilePattern } from '../js/core/pattern.js';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const drumMap = JSON.parse(fs.readFileSync(path.join(root, 'data/drum-map.json'), 'utf8'));
const index = JSON.parse(fs.readFileSync(path.join(root, 'patterns/index.json'), 'utf8'));
let failed = 0;
const ids = new Set();
for (const file of index.patterns) {
  try {
    const json = JSON.parse(fs.readFileSync(path.join(root, 'patterns', file), 'utf8'));
    const m = compilePattern(json, drumMap);
    if (ids.has(m.id)) throw new Error('Duplicate id ' + m.id);
    ids.add(m.id);
    const codes = new Set(m.events.map((e) => e.code));
    console.log(`✓ ${file.padEnd(26)} ★${String(m.difficulty).padEnd(3)} ${m.measures.length} bars  ${m.events.length} hits  [${[...codes].join(' ')}]`);
  } catch (e) {
    failed++;
    console.log(`✗ ${file}: ${e.message}`);
  }
}
process.exit(failed ? 1 : 0);
