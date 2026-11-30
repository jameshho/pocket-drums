#!/usr/bin/env node
// Builds the bundled drum kit from Karoryfer "Big Rusty Drums" (CC0 1.0).
// Source: https://github.com/sfzinstruments/karoryfer.big-rusty-drums
//
// Downloads a curated subset (velocity layers x round robins), mixes close
// and overhead mics to mono, trims silence, encodes FLAC (macOS afconvert)
// and writes samples/kit.json. The app only reads kit.json, so the kit can be
// swapped for any other sample set that follows the same map format.
//
// Usage: node tools/build-samples.mjs <cacheDir>

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const REPO = 'sfzinstruments/karoryfer.big-rusty-drums';
const BRANCH = 'main';
const RAW = `https://raw.githubusercontent.com/${REPO}/${BRANCH}/`;
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, 'samples', 'kit');
const CACHE = path.resolve(process.argv[2] || path.join(ROOT, '.sample-cache'));

// id: instrument id used by patterns/engine
// dir: source folder, mics: {micFolder: gain}, vl: source velocity layers (soft -> loud)
const SPEC = [
  { id: 'kick',      channel: 'kick',  dir: 'kick_24/kick',       mics: { kick: 1.0, oh: 0.45 }, vl: [1, 3, 5, 8, 10, 12, 14], rr: [1, 2, 3], maxLen: 1.4 },
  { id: 'snare',     channel: 'snare', dir: 'snare_14/center',    mics: { top: 1.0, btm: 0.4, oh: 0.55 }, vl: [1, 2, 3, 5, 7, 9, 10], rr: [1, 2, 3], maxLen: 1.4 },
  { id: 'rimshot',   channel: 'snare', dir: 'snare_14/rimshot',   mics: { top: 1.0, btm: 0.35, oh: 0.55 }, vl: [1, 3, 5, 6], rr: [1, 2, 3], maxLen: 1.6 },
  { id: 'crossstick',channel: 'snare', dir: 'snare_14/sidestick', mics: { top: 1.0, btm: 0.15, oh: 0.5 }, vl: [1, 2, 3, 4], rr: [1, 2], maxLen: 0.8 },
  { id: 'hh-closed', channel: 'hihat', dir: 'hihat_14/cl',        mics: { cl: 1.0, oh: 0.6 }, vl: [1, 2, 3, 4, 5, 6], rr: [1, 2, 3], maxLen: 0.9 },
  { id: 'hh-half',   channel: 'hihat', dir: 'hihat_14/ho',        mics: { cl: 1.0, oh: 0.6 }, vl: [1, 2, 3, 4], rr: [1, 2], maxLen: 1.6 },
  { id: 'hh-open',   channel: 'hihat', dir: 'hihat_14/open',      mics: { cl: 1.0, oh: 0.6 }, vl: [1, 3, 5, 6], rr: [1, 2], maxLen: 2.6 },
  { id: 'hh-pedal',  channel: 'hihat', dir: 'hihat_14/chik',      mics: { cl: 1.0, oh: 0.6 }, vl: [2, 4, 5], rr: [1, 2], maxLen: 0.6 },
  { id: 'ride',      channel: 'ride',  dir: 'ride_22/rd',         mics: { cl: 0.8, oh: 0.8 }, vl: [1, 3, 5, 7, 9, 10], rr: [1, 2], maxLen: 3.5 },
  { id: 'ride-bell', channel: 'ride',  dir: 'ride_22/bl',         mics: { cl: 0.8, oh: 0.8 }, vl: [1, 2, 3, 4], rr: [1, 2], maxLen: 3.5 },
  { id: 'crash',     channel: 'crash', dir: 'crash_17/cr',        mics: { cl: 0.7, oh: 0.9 }, vl: [2, 3, 4, 5], rr: [1, 2], maxLen: 4.5 },
  { id: 'tom-high',  channel: 'toms',  dir: 'tom_14/center',      mics: { cl: 1.0, oh: 0.5 }, vl: [1, 3, 5, 6], rr: [1, 2], maxLen: 1.6 },
  { id: 'tom-mid',   channel: 'toms',  dir: 'tom_15/center',      mics: { cl: 1.0, oh: 0.5 }, vl: [1, 3, 5, 7], rr: [1, 2], maxLen: 1.8 },
  { id: 'tom-floor', channel: 'toms',  dir: 'tom_18/center',      mics: { cl: 1.0, oh: 0.5 }, vl: [1, 3, 6, 8], rr: [1, 2], maxLen: 2.2 },
];

// Default stereo position (audience view) and mix level per instrument.
const MIX = {
  kick: { pan: 0, level: 1.0 }, snare: { pan: 0.04, level: 0.85 }, rimshot: { pan: 0.04, level: 0.85 },
  crossstick: { pan: 0.04, level: 0.7 }, 'hh-closed': { pan: 0.32, level: 0.55 }, 'hh-half': { pan: 0.32, level: 0.55 },
  'hh-open': { pan: 0.32, level: 0.55 }, 'hh-pedal': { pan: 0.32, level: 0.5 }, ride: { pan: -0.35, level: 0.5 },
  'ride-bell': { pan: -0.35, level: 0.5 }, crash: { pan: 0.4, level: 0.55 }, 'tom-high': { pan: 0.15, level: 0.8 },
  'tom-mid': { pan: -0.08, level: 0.8 }, 'tom-floor': { pan: -0.28, level: 0.85 },
};

async function fetchJSON(url) {
  const r = await fetch(url, { headers: { 'User-Agent': 'drum-practice-build' } });
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  return r.json();
}

async function download(rel, dest) {
  if (fs.existsSync(dest) && fs.statSync(dest).size > 0) return;
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  const r = await fetch(RAW + rel.split('/').map(encodeURIComponent).join('/'));
  if (!r.ok) throw new Error(`${r.status} ${rel}`);
  fs.writeFileSync(dest, Buffer.from(await r.arrayBuffer()));
}

function readWav(file) {
  const b = fs.readFileSync(file);
  let p = 12, fmt, data;
  while (p < b.length - 8) {
    const id = b.toString('ascii', p, p + 4), size = b.readUInt32LE(p + 4);
    if (id === 'fmt ') fmt = { ch: b.readUInt16LE(p + 10), rate: b.readUInt32LE(p + 12), bits: b.readUInt16LE(p + 22) };
    if (id === 'data') data = b.subarray(p + 8, p + 8 + size);
    p += 8 + size + (size & 1);
  }
  if (!fmt || fmt.bits !== 16) throw new Error('Unexpected WAV format ' + file);
  const frames = data.length / 2 / fmt.ch, out = new Float32Array(frames);
  for (let i = 0; i < frames; i++) {
    let s = 0;
    for (let c = 0; c < fmt.ch; c++) s += data.readInt16LE((i * fmt.ch + c) * 2) / 32768;
    out[i] = s / fmt.ch;
  }
  return { rate: fmt.rate, samples: out };
}

function writeWav(file, samples, rate) {
  const b = Buffer.alloc(44 + samples.length * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + samples.length * 2, 4); b.write('WAVE', 8);
  b.write('fmt ', 12); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34);
  b.write('data', 36); b.writeUInt32LE(samples.length * 2, 40);
  for (let i = 0; i < samples.length; i++) {
    const v = Math.max(-1, Math.min(1, samples[i]));
    b.writeInt16LE(Math.round(v * 32767), 44 + i * 2);
  }
  fs.writeFileSync(file, b);
}

function decode(flac) {
  const wav = flac.replace(/\.flac$/, '.wav');
  if (!fs.existsSync(wav)) execFileSync('afconvert', ['-f', 'WAVE', '-d', 'LEI16', flac, wav]);
  return readWav(wav);
}

function trim(samples, rate, maxLen) {
  const thr = Math.pow(10, -66 / 20);
  let end = samples.length - 1;
  while (end > 0 && Math.abs(samples[end]) < thr) end--;
  end = Math.min(end + Math.round(rate * 0.02), Math.round(maxLen * rate), samples.length);
  const out = samples.slice(0, end);
  const fade = Math.min(Math.round(rate * (maxLen > 2 ? 0.4 : 0.06)), out.length);
  for (let i = 0; i < fade; i++) out[out.length - 1 - i] *= i / fade;
  return out;
}

async function main() {
  console.log('Fetching file list…');
  const tree = await fetchJSON(`https://api.github.com/repos/${REPO}/git/trees/${BRANCH}?recursive=1`);
  const blobs = tree.tree.filter((t) => t.type === 'blob').map((t) => t.path);
  fs.rmSync(OUT, { recursive: true, force: true });
  const kit = {
    name: 'Big Rusty Drums',
    author: 'Karoryfer Samples',
    source: `https://github.com/${REPO}`,
    license: 'CC0-1.0',
    baseUrl: 'kit/',
    instruments: {},
  };

  for (const spec of SPEC) {
    process.stdout.write(`${spec.id} `);
    const layers = [];
    const rendered = [];
    for (const vl of spec.vl) {
      const files = [];
      for (const rr of spec.rr) {
        let mix = null, rate = 44100;
        for (const [mic, gain] of Object.entries(spec.mics)) {
          const re = new RegExp(`^Samples/${spec.dir}/${mic}/[^/]*_vl${vl}_rr${rr}\\.flac$`);
          const rel = blobs.find((b) => re.test(b));
          if (!rel) throw new Error(`Missing ${spec.dir}/${mic} vl${vl} rr${rr}`);
          const local = path.join(CACHE, rel);
          await download(rel, local);
          const w = decode(local);
          rate = w.rate;
          if (!mix) mix = new Float32Array(w.samples.length);
          if (w.samples.length > mix.length) { const m = new Float32Array(w.samples.length); m.set(mix); mix = m; }
          for (let i = 0; i < w.samples.length; i++) mix[i] += w.samples[i] * gain;
        }
        const name = `${spec.id}/v${layers.length + 1}-${rr}`;
        rendered.push({ name, rate, samples: trim(mix, rate, spec.maxLen) });
        files.push(`${name}.flac`);
      }
      layers.push(files);
    }
    // Normalise each instrument as a whole so relative layer dynamics are preserved.
    let peak = 0;
    for (const r of rendered) for (const s of r.samples) peak = Math.max(peak, Math.abs(s));
    const scale = 0.95 / peak;
    for (const r of rendered) {
      for (let i = 0; i < r.samples.length; i++) r.samples[i] *= scale;
      const wav = path.join(OUT, r.name + '.wav');
      fs.mkdirSync(path.dirname(wav), { recursive: true });
      writeWav(wav, r.samples, r.rate);
      execFileSync('afconvert', ['-f', 'flac', '-d', 'flac', wav, wav.replace(/\.wav$/, '.flac')]);
      fs.rmSync(wav);
    }
    kit.instruments[spec.id] = { channel: spec.channel, ...MIX[spec.id], layers };
  }
  kit.chokeGroups = { hihat: ['hh-closed', 'hh-half', 'hh-open', 'hh-pedal'] };
  fs.writeFileSync(path.join(ROOT, 'samples', 'kit.json'), JSON.stringify(kit, null, 2) + '\n');
  console.log('\nDone →', path.relative(ROOT, OUT));
}

main().catch((e) => { console.error(e); process.exit(1); });
