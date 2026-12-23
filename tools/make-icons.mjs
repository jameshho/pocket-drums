#!/usr/bin/env node
// Renders icons/icon.svg (the drawing, a full square) to the PNG sizes phones ask for. macOS does the drawing (sips), no dependencies.
// The maskable one keeps the striped background and shrinks the rest, so a round mask doesn't cut the ears.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const icons = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'icons');
const svg = fs.readFileSync(path.join(icons, 'icon.svg'), 'utf8');
const [, open, body] = svg.match(/^([\s\S]*?<svg[^>]*>)([\s\S]*)<\/svg>/);
const STRIPE = /<path [^>]*stroke="#628DC3"[^>]*\/>/g, GROUND = /<rect width="1024" height="1024" fill="[^"]*"\/>/;
const back = body.match(GROUND)[0] + body.match(STRIPE).join('');
const maskable = `${open}${back}<g transform="translate(112 112) scale(.78)">${body.replace(GROUND, '').replace(STRIPE, '')}</g></svg>`;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'icons-'));
for (const [size, name, art] of [[180, 'icon-180.png', svg], [192, 'icon-192.png', svg], [512, 'icon-512.png', svg], [512, 'icon-maskable-512.png', maskable]]) {
  const file = path.join(tmp, 'x.svg');
  fs.writeFileSync(file, art);
  execFileSync('/usr/bin/sips', ['-s', 'format', 'png', '-Z', String(size), file, '--out', path.join(icons, name)], { stdio: 'ignore' });
}
fs.rmSync(tmp, { recursive: true });
console.log('icons written');
