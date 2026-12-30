// The onboarding tour pictures (images/onboarding/*.png): drives headless Chrome over CDP.
// Run the app (port 8173), then: node tools/tour-shots.mjs http://localhost:8173 <out dir>
// and downsize: sips -Z 960 <out>/<name>.png --out images/onboarding/<name>.png
// The phone's tour has its own three (phone-*.jpg): ONLY_PHONE=1 node tools/tour-shots.mjs <url> <out dir>, then
// sips -Z 1200 -s format jpeg -s formatOptions 80 <out>/<name>.png --out images/onboarding/<name>.jpg
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const [base, out] = process.argv.slice(2);
const prof = mkdtempSync(join(tmpdir(), 'pocket-shots-'));
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
  '--headless=new', '--remote-debugging-port=9333', `--user-data-dir=${prof}`, '--window-size=1280,720',
  '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--hide-scrollbars', 'about:blank']);
const w = (ms) => new Promise((r) => setTimeout(r, ms));
setTimeout(() => { console.log('timeout'); process.exit(1); }, 90000);
let ws;
for (let i = 0; i < 50; i++) {
  try { const l = await (await fetch('http://127.0.0.1:9333/json')).json(); const pg = l.find((x) => x.type === 'page'); ws = new WebSocket(pg.webSocketDebuggerUrl); break; } catch { await w(200); }
}
await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const cmd = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expr) => { const r = await cmd('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) console.error(expr.slice(0, 60), r.result.exceptionDetails.exception?.description); return r.result?.result?.value; };
const go = async (hash) => { await cmd('Page.navigate', { url: `${base}/${hash}` }); await w(2500); };
const shot = async (name) => { const r = await cmd('Page.captureScreenshot', { format: 'png' }); writeFileSync(`${out}/${name}.png`, Buffer.from(r.result.data, 'base64')); console.log('saved', name); };
await cmd('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
await cmd('Page.enable');
await go('#/');
await ev(`localStorage.setItem('pocket.settings.v1', JSON.stringify({onboarded:true, barHelpSeen:true, toured:true, playOpts:{speed:1,sound:'drums'}})); 1`);
await cmd('Page.reload'); await w(2500);

// The phone's pages (ui/phone.js, TOUR): a pattern in a set, a song with its recording, the course.
if (process.env.ONLY_PHONE) {
  await cmd('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  await go('?phone#/sets/the-pocket'); await ev(`document.querySelector('#phone [data-a="next"]').click(); 1`); await w(1200); await shot('phone-patterns');
  await go('?song#/song/yellow-full'); await ev(`document.querySelector('#phone [data-v="song"]').click(); 1`); await w(700);
  await ev(`document.getElementById('songNote').hidden = true; pocket.phone.closeSheet(); { const m = pocket.renderer.model.measures[1]; pocket.renderer.highlight(m.startTick + m.ticks / 2); } 1`); await shot('phone-songs');
  await go('?course#/course'); await shot('phone-lessons');
  chrome.kill(); process.exit(0);
}

if (!process.env.ONLY_DH) {
await go('#/course'); await shot('course');
await go('#/songs'); await shot('songs');
await go('#/p/the-scientist-full'); await ev(`document.getElementById('songPlayBtn').click(); 1`); await w(6000); await shot('play-with-song');
}

// Drum Hero, played by key presses sent at each note's time: then the results card.
const song = process.argv[4] || 'circles-full';
await go(`#/play/${song}`); console.log('at', song);
await ev(`(async () => {
  const m = pocket.ekit.midi; if (!m.keys) m.setKeys(true);
  await new Promise(r => setTimeout(r, 1500));
  document.querySelector('#playCard .btn-start, #playCard [data-act="start"], #playCard button.primary')?.click();
  return 1; })()`); console.log('started', await ev(`JSON.stringify([pocket.transport.playing, document.querySelector('#playCard')?.hidden])`));
await ev(`(() => {
  const t = pocket.transport, j = pocket.ekit.judge, KEYS = {crash:'KeyA',hihat:'KeyS',snare:'KeyD',tom1:'KeyG',tom2:'KeyH',floor:'KeyJ',ride:'KeyK',kick:'KeyB',hhfoot:'KeyC'};
  const evs = t.model.events; const seen = new Set();
  window.__bot = setInterval(() => {
    const p = t.position(); if (p.tick == null) return;
    for (const e of evs) {
      if (seen.has(e)) continue;
      e.__off ??= (Math.random() < 0.75 ? (Math.random() - 0.5) * 0.02 : (Math.random() < 0.5 ? -1 : 1) * (0.035 + Math.random() * 0.03));
      if (e.tick <= p.tick - e.__off / t.secPerTick) {
        seen.add(e);
        if (e.tick < p.tick - 0.12 / t.secPerTick) continue;
        const code = KEYS[j._lane(e.code)]; if (!code) continue;
        const k = { code, key: code.slice(3).toLowerCase(), bubbles: true };
        window.dispatchEvent(new KeyboardEvent('keydown', k)); window.dispatchEvent(new KeyboardEvent('keyup', k));
      }
    }
  }, 4);
  return 1; })()`);
await w(+process.env.DH_WAIT || 14000); await shot('drum-hero');
await w(6000);
await ev(`clearInterval(window.__bot); setTimeout(() => pocket.transport.dispatchEvent(new Event('ended')), 50); 1`);
console.log('ended sent'); await w(1500);
console.log('card', await ev(`document.getElementById('playCard').hidden + ' ' + document.getElementById('playCard').textContent.slice(0,80)`));
await shot('scoring');
chrome.kill(); process.exit(0);
