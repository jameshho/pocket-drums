#!/usr/bin/env node
// Link previews for sharing a song (Messenger, WhatsApp, iMessage, Slack...).
//
// Those apps build a preview by fetching the link on their own servers, which don't run
// JavaScript and drop everything after '#', so the app itself (index.html#/p/...) can't
// give one per song. For each song this writes:
//
//   share/<slug>.html  a tiny page with the preview tags ("Practice Zombie with me on
//                      Pocket", a line about it, a 1200 × 630 picture) that sends people
//                      straight on to the song in the app
//   share/<slug>.jpg   that picture: the album cover beside the title, rendered by Chrome
//
// plus share/pocket.jpg for the app's own link (index.html). Songs come from
// tools/songs/<slug>.json; the cover from covers/<slug>.jpg when there is one.
//
//   node tools/share-cards.mjs            # every song
//   node tools/share-cards.mjs zombie     # some songs
//   node tools/share-cards.mjs --pages    # pages only, no pictures (no Chrome needed)
//
// Needs Google Chrome (or set CHROME=/path/to/chrome-or-chromium). The share pages are
// not part of the offline app, so build-sw.mjs leaves share/ out.

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const P = (...p) => path.join(root, ...p);

// Where the app is published (GitHub Pages): og:url in index.html. Preview tags need full addresses.
const SITE = fs.readFileSync(P('index.html'), 'utf8').match(/property="og:url" content="([^"]+)"/)?.[1];
if (!SITE) throw new Error('index.html has no <meta property="og:url">');
const W = 1200, H = 630;

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function songs() {
  const all = fs.readdirSync(P('patterns')).filter((f) => f.endsWith('.json') && f !== 'index.json')
    .map((f) => JSON.parse(fs.readFileSync(P('patterns', f), 'utf8')));
  return fs.readdirSync(P('tools/songs')).filter((f) => f.endsWith('.json')).map((f) => {
    const slug = f.slice(0, -5);
    const full = all.find((p) => p.id === `${slug}-full`);
    if (!full) throw new Error(`${slug}: no pattern with id "${slug}-full"`);
    const lessons = all.filter((p) => p !== full && p.song?.title === full.song.title).length;
    const bpm = Math.round(full.song.sync?.bpm || full.tempo.bpm);
    const cover = fs.existsSync(P('covers', `${slug}.jpg`)) ? `covers/${slug}.jpg` : null;
    return { slug, id: full.id, title: full.song.title, artist: full.song.artist, bpm, lessons, cover };
  });
}

const blurb = (s) => `Full score${s.lessons ? ` and ${s.lessons} short lessons` : ''}, with sheet music and sampled drums. ${s.bpm} BPM.`;

// ---------------- The picture ----------------
const RING = `<svg viewBox="0 0 64 64" width="44" height="44"><circle cx="32" cy="32" r="19.2" fill="none" stroke="#c9a54c" stroke-width="4"/><circle cx="32" cy="32" r="5.2" fill="#c9a54c"/></svg>`;

function cardHTML(s) {
  const u = (rel) => pathToFileURL(P(rel)).href;
  const fonts = [400, 600, 700].map((w) => `@font-face{font-family:Inter;font-weight:${w};src:url(${u(`fonts/inter-latin-${w}-normal.woff2`)})}`).join('');
  const cover = s?.cover ? u(s.cover) : null;
  const long = s && [...s.title].length > 18;
  const art = cover ? `<img class="cover" src="${cover}">` : `<div class="cover blank">${RING.replace(/44/g, '200')}</div>`;
  const glow = cover ? `<div class="bg" style="background-image:url(${cover})"></div>` : '';
  const text = s
    ? `<div class="kicker">Practice with me</div>
       <div class="title${long ? ' long' : ''}">${esc(s.title)}</div>
       <div class="artist">${esc(s.artist)}</div>
       <div class="meta">Full score ${s.lessons ? `· ${s.lessons} lessons ` : ''}· ${s.bpm} BPM</div>`
    : `<div class="kicker">Drum practice</div>
       <div class="title">Learn real songs on the drums</div>
       <div class="meta">Sheet music · sampled drums · a course from the first beat</div>`;
  return `<!doctype html><meta charset="utf-8"><style>${fonts}
  *{margin:0;box-sizing:border-box}
  html,body{width:${W}px;height:${H}px;overflow:hidden;background:#0a0a0a;color:#f5f5f3;
    font-family:Inter,"PingFang TC","PingFang SC","Hiragino Sans",sans-serif}
  .bg{position:absolute;inset:-60px;background-size:cover;background-position:center;filter:blur(48px) saturate(1.2);opacity:.45}
  .shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,10,10,.35),rgba(10,10,10,.92) 52%)}
  .wrap{position:absolute;inset:0;display:flex;align-items:center;gap:64px;padding:0 72px}
  .cover{flex:none;width:470px;height:470px;border-radius:20px;object-fit:cover;box-shadow:0 24px 60px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.08)}
  .blank{display:grid;place-items:center;background:#141414}
  .text{min-width:0;flex:1}
  .kicker{color:#c9a54c;font-weight:600;font-size:30px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:18px}
  .title{font-weight:700;font-size:76px;line-height:1.04;letter-spacing:-.02em;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
  .title.long{font-size:60px}
  .artist{font-size:36px;color:#c9c9c4;margin-top:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .meta{font-size:26px;color:#8d8d88;margin-top:30px}
  .brand{position:absolute;right:56px;bottom:44px;display:flex;align-items:center;gap:12px;font-weight:700;font-size:34px}
  .brand b{color:#c9a54c}
  </style>
  ${glow}<div class="shade"></div>
  <div class="wrap">${art}<div class="text">${text}</div></div>
  <div class="brand">${RING}<span>Pocket<b>.</b></span></div>`;
}

function findChrome() {
  const tries = [process.env.CHROME,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
  const c = tries.find((t) => t && fs.existsSync(t));
  if (!c) throw new Error('Chrome not found: install it or set CHROME=/path/to/chrome (or use --pages)');
  return c;
}

function render(chrome, html, out) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pocket-card-'));
  try {
    const page = path.join(tmp, 'card.html');
    const png = path.join(tmp, 'card.png');
    fs.writeFileSync(page, html);
    execFileSync(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
      '--allow-file-access-from-files', '--virtual-time-budget=3000', `--window-size=${W},${H}`,
      `--screenshot=${png}`, pathToFileURL(page).href], { stdio: 'ignore' });
    // JPEG keeps the picture around 100 KB (sips is on every Mac; elsewhere the PNG is kept).
    try { execFileSync('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '85', png, '--out', out], { stdio: 'ignore' }); }
    catch { fs.copyFileSync(png, out); }
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
}

// ---------------- The page ----------------
function pageHTML(s) {
  const url = `${SITE}share/${s.slug}.html`;
  const app = `../#/p/${encodeURIComponent(s.id)}`;
  const title = `Practice ${s.title} with me on Pocket`;
  // No <meta http-equiv="refresh">: Facebook follows it and would read the app's tags instead.
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(blurb(s))}">
<link rel="canonical" href="${esc(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Pocket">
<meta property="og:url" content="${esc(url)}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(blurb(s))}">
<meta property="og:image" content="${esc(`${SITE}share/${s.slug}.jpg`)}">
<meta property="og:image:width" content="${W}">
<meta property="og:image:height" content="${H}">
<meta property="og:image:alt" content="${esc(`${s.title} by ${s.artist}`)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a0a0a">
<link rel="icon" href="../icons/icon.svg" type="image/svg+xml">
<script>location.replace(${JSON.stringify(app)});</script>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0a0a0a;color:#f5f5f3;font:18px system-ui,sans-serif}a{color:#c9a54c}</style>
</head>
<body><a href="${esc(app)}">Open ${esc(s.title)} in Pocket</a></body>
</html>
`;
}

// ---------------- Main ----------------
const args = process.argv.slice(2);
const pagesOnly = args.includes('--pages');
const only = args.filter((a) => !a.startsWith('--'));
const list = songs().filter((s) => !only.length || only.includes(s.slug));
const missing = only.filter((o) => !list.some((s) => s.slug === o));
if (missing.length) { console.error(`unknown song: ${missing.join(', ')} (no tools/songs/<slug>.json)`); process.exit(1); }

fs.mkdirSync(P('share'), { recursive: true });
const chrome = pagesOnly ? null : findChrome();
if (chrome && !only.length) render(chrome, cardHTML(null), P('share', 'pocket.jpg'));
for (const s of list) {
  fs.writeFileSync(P('share', `${s.slug}.html`), pageHTML(s));
  if (chrome) render(chrome, cardHTML(s), P('share', `${s.slug}.jpg`));
  console.log(`share/${s.slug}.html${chrome ? ' + .jpg' : ''}  ${s.title}`);
}
