#!/usr/bin/env node
// Regenerates the precache list + content hash inside sw.js.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const include = ['index.html', 'manifest.webmanifest', 'css', 'js', 'data', 'patterns', 'samples', 'fonts', 'icons', 'covers', 'images', 'vendor'];
const skip = /(\.map|\.md|LICENSE.*|\.txt|\.DS_Store)$/;
const syncCopy = / \d+(\.[^/.]+)?$/; // "app 2.js": a copy macOS or iCloud left beside a file, not an asset
const files = [];
const walk = (p) => {
  const abs = path.join(root, p);
  if (fs.statSync(abs).isDirectory()) fs.readdirSync(abs).sort().forEach((f) => walk(path.join(p, f)));
  else if (!skip.test(p) && !syncCopy.test(p)) files.push(p.split(path.sep).join('/'));
};
include.forEach(walk);
const hash = crypto.createHash('sha256');
for (const f of files) hash.update(f).update(fs.readFileSync(path.join(root, f)));
const version = hash.digest('hex').slice(0, 12);
const block = `// <generated>\nconst VERSION = '${version}';\nconst ASSETS = ${JSON.stringify(['./', ...files], null, 0).replace(/","/g, '",\n  "').replace('["', '[\n  "').replace('"]', '"\n]')};\n// </generated>`;
const swPath = path.join(root, 'sw.js');
const sw = fs.readFileSync(swPath, 'utf8').replace(/\/\/ <generated>[\s\S]*?\/\/ <\/generated>/, block);
fs.writeFileSync(swPath, sw);
console.log(`sw.js: ${files.length} assets, version ${version}`);
