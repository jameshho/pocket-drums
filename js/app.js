// App controller: routing, practice screen wiring and the playback UI loop.

import { loadRepository, levelOf, myScoresChapter } from './core/repo.js';
import { saveMyScore, removeMyScore } from './core/my-scores.js';
import { compilePattern } from './core/pattern.js';
import { AudioEngine } from './audio/engine.js';
import { Transport } from './audio/transport.js';
import { NotationRenderer } from './notation/renderer.js';
import { renderLegend } from './notation/legend.js';
import { MixerPanel } from './ui/mixer.js';
import { SongSync } from './ui/song-sync.js';
import { CardPreview } from './ui/preview.js';
import { SpeedTrainer } from './ui/trainer.js';
import { renderSidebar, renderGrid, renderChips, starsHTML, starText, numText } from './ui/views.js';
import { store } from './ui/store.js';
import { KitView } from './visual/kit-view.js';
import { LanesView, LANE_AHEAD } from './visual/lanes-view.js';

const $ = (id) => document.getElementById(id);
const app = $('app');

const engine = new AudioEngine();
const transport = new Transport(engine);
const sync = new SongSync(transport, engine, {
  panel: $('songVideo'), host: $('songYT'), note: $('songNote'), drums: $('songDrums'),
  offset: $('songOffset'), earlier: $('songEarlier'), later: $('songLater'), rate: $('songRate'),
});
let kitLoaded;
const kitReady = new Promise((ok) => (kitLoaded = ok));
const preview = new CardPreview(engine, kitReady);
let repo = null;
let current = null;
let renderer = null;
let mixer = null;
let trainer = null;
let kit = null;
let lanes = null;
let visualsDirty = true;
const VIEWS = ['score', 'score-kit', 'lanes-kit'];
window.pocket = { engine, transport, sync, preview, get trainer() { return trainer; } }; // handy for debugging in the console

// ---------------- Boot ----------------
async function boot() {
  repo = await loadRepository();
  renderer = new NotationRenderer($('sheet'), repo.drumMap, { onMeasureTap, onMeasureDrag });
  kit = new KitView($('kitWrap'), repo.drumMap);
  lanes = new LanesView($('lanes'), repo.drumMap);
  mixer = new MixerPanel(engine, { panel: $('mixer'), rows: $('mixRows'), resetBtn: $('mixReset') });
  trainer = new SpeedTrainer({
    transport, sync,
    pattern: () => current,
    showTempo,
    restoreTempo: () => current?.model && setTempo(store.get('tempos')[current.id] ?? current.model.tempo.bpm, false),
    enableLoop: () => { store.set('loop', true); transport.setLoop({ enabled: true }); updateLoopUI(); },
    onOpen: closeMixer,
    els: {
      btn: $('trainerBtn'), tag: $('trainerTag'), panel: $('trainer'), close: $('trainerClose'), power: $('trainerPower'), note: $('trainerNote'),
      rows: Object.fromEntries(['startPct', 'startBpm', 'step', 'every', 'everyUnit', 'targetPct', 'targetBpm'].map((k) => [k, $(`tr_${k}`)])),
    },
  });
  $('sideFoot').innerHTML = 'Drum samples: <a href="https://github.com/sfzinstruments/karoryfer.big-rusty-drums" target="_blank" rel="noopener">Big Rusty Drums</a> by Karoryfer (CC0)';
  bindUI();
  bindSections();
  applySettings();
  setView(store.get('view') || 'score');
  window.addEventListener('hashchange', route);
  route();
  loadKit();
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    // On local dev hosts the worker is opt-in (?sw) so edits show up immediately.
    const dev = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) && !/[?&]sw\b/.test(location.search);
    if (dev) navigator.serviceWorker.getRegistrations().then((rs) => rs.forEach((r) => r.unregister()));
    else navigator.serviceWorker.register('sw.js').catch(() => {});
  }
}

async function loadKit() {
  const ring = $('loadRing');
  try {
    await engine.loadKit('samples/kit.json', (p) => ring.style.strokeDasharray = `${Math.round(p * 100)} 100`);
    kitLoaded();
    $('playBtn').disabled = false;
    $('playBtn').classList.add('ready');
  } catch (e) {
    console.error(e);
    $('playBtn').title = 'Could not load drum samples';
  }
}

// ---------------- Routing ----------------
function route() {
  const m = /^#\/p\/(.+)$/.exec(location.hash);
  preview.stop(); // opening a pattern or re-showing the library ends any card preview
  closeDrawer();
  if (m) {
    const id = decodeURIComponent(m[1]);
    const p = repo.patterns.find((x) => x.id === id) || repo.mine.patterns.find((x) => x.id === id);
    if (p) return openPattern(p);
  }
  showLibrary();
}

function showLibrary() {
  preview.stop();
  sync.disable();
  transport.stop();
  closeMixer();
  trainer.toggle(false);
  app.dataset.screen = 'library';
  current = null;
  renderSidebar($('sideList'), repo.chapters, null, repo.mine);
  const filter = store.get('levelFilter');
  renderChips($('levelChips'), filter, (id) => { store.set('levelFilter', id); showLibrary(); });
  renderGrid($('grid'), repo.chapters, filter, repo.mine);
  document.title = 'Pocket — Drum Practice';
}

function openPattern(p) {
  const switching = current && current.id !== p.id;
  if (switching || !current) { sync.attach(p); transport.stop(); }
  current = p;
  store.set('lastPattern', p.id);
  app.dataset.screen = 'practice';
  renderSidebar($('sideList'), repo.chapters, p.id, repo.mine);
  $('sideList').querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest' });
  $('pNum').textContent = numText(p);
  $('pTitle').textContent = p.title;
  $('pStars').outerHTML = starsHTML(p.difficulty).replace('class="stars"', 'class="stars" id="pStars"');
  $('pBadge').innerHTML = `<svg><use href="#i-star"/></svg>${starText(p.difficulty)}`;
  $('pBadge').setAttribute('aria-label', `${p.difficulty} of 10 stars`);
  $('pMeta').innerHTML = `<span class="lvl-name">${levelOf(p.difficulty).name} · </span>${escapeHTML(p.style)} · ${escapeHTML(p.timeSignature)}`;
  $('pMeta').title = `${levelOf(p.difficulty).name} · ${p.style} · ${p.timeSignature}`;
  $('pDesc').textContent = p.description || '';
  renderFacts(p);
  legendFor = null;
  renderSongBar(p);
  document.title = `${p.title} — Pocket`;
  const list = listOf(p);
  const idx = list.indexOf(p);
  $('prevBtn').disabled = idx <= 0;
  $('nextBtn').disabled = idx >= list.length - 1;
  $('sheetWrap').scrollTop = 0;

  if (!p.model) {
    $('sheet').innerHTML = `<div class="err">This lesson could not be loaded: ${p.error}</div>`;
    return;
  }
  transport.setModel(p.model);
  lanes.setModel(p.model);
  visualsDirty = true;
  transport.setLoop({ enabled: store.get('loop'), start: 0, end: p.model.measures.length - 1 });
  setTempo(store.get('tempos')[p.id] ?? p.model.tempo.bpm, false);
  renderSections(p);
  trainer.begin(); // the trainer shows its start tempo until play
  trainer.render();
  drawScore();
  updateLoopUI();
  updatePlayUI();
  showLoopHint();
}

// Song drills: show which song the pattern comes from and link the play-along video.
function renderSongBar(p) {
  const bar = $('songBar');
  bar.hidden = !p.song;
  if (!p.song) return;
  const s = p.song;
  $('songTitle').innerHTML = `Part of <b>${escapeHTML(s.title)}</b> · ${escapeHTML(s.artist)}`;
  $('songPart').textContent = s.part || '';
  $('songLink').href = s.video;
  $('songLink').title = `Watch ${s.title} on YouTube`;
  const sb = $('songPlayBtn');
  sb.hidden = !sync.available(p);
  sb.setAttribute('aria-pressed', String(sync.active));
  sb.onclick = () => {
    if (sync.active) {
      sync.disable();
      setTempo(store.get('tempos')[p.id] ?? p.model.tempo.bpm, false);
      trainer.begin();
    } else {
      sync.enable(); // at this lesson's saved song speed
      showTempo(transport.bpm);
    }
    sb.setAttribute('aria-pressed', String(sync.active));
    requestAnimationFrame(drawScore);
  };
}

function drawScore() {
  if (!current?.model || !$('sheetWrap').offsetParent) return;
  renderer.render(current.model, { counting: store.get('counting'), sticking: store.get('sticking'), size: store.get('notationSize') });
  updateLegend();
  renderer.setLoop(transport.loop);
}

// Previous/next stay inside the learning path, or inside My Scores.
const listOf = (p) => (p.mine ? repo.mine.patterns : repo.patterns);

function step(dir) {
  if (!current) return;
  const list = listOf(current);
  const p = list[list.indexOf(current) + dir];
  if (p) location.hash = `#/p/${p.id}`;
}

// ---------------- My Scores ----------------
function refreshMine() {
  repo.mine = myScoresChapter(repo.drumMap);
}

async function importScore(file) {
  let json;
  try {
    json = JSON.parse(await file.text());
    if (!json || typeof json !== 'object' || !json.id || !Array.isArray(json.measures)) throw new Error('This file is not a Pocket score.');
    compilePattern(json, repo.drumMap); // reject anything the app cannot play
  } catch (e) {
    alert(`Could not import ${file.name}.\n${e.message}`);
    return;
  }
  let id;
  try { id = saveMyScore(json); } catch {
    alert('Could not save the score: this device\'s storage is full or blocked (for example in a private window).');
    return;
  }
  refreshMine();
  location.hash = `#/p/${encodeURIComponent(id)}`;
  if (current?.id === id) route(); // re-importing the open score: redraw it
}

function onGridClick(e) {
  const pv = e.target.closest('[data-preview]');
  if (pv) {
    e.preventDefault();
    e.stopPropagation();
    const id = pv.dataset.preview;
    const p = repo.patterns.find((x) => x.id === id) || repo.mine.patterns.find((x) => x.id === id);
    if (p) preview.toggle(p, pv);
    return;
  }
  if (e.target.closest('[data-import]')) { $('importFile').click(); return; }
  const rm = e.target.closest('[data-remove]');
  if (!rm) return;
  e.preventDefault();
  const p = repo.mine.patterns.find((x) => x.id === rm.dataset.remove);
  if (!p || !confirm(`Remove "${p.title}" from this device? This cannot be undone unless you import the file again.`)) return;
  removeMyScore(p.id);
  refreshMine();
  showLibrary();
}

// ---------------- Controls ----------------
function bindUI() {
  document.querySelectorAll('[data-action="menu"]').forEach((b) => (b.onclick = () => app.classList.add('drawer')));
  document.querySelectorAll('[data-action="side"]').forEach((b) => (b.onclick = () => { store.set('sideCollapsed', !store.get('sideCollapsed')); applySettings(); }));
  $('infoBtn').onclick = () => { store.set('showInfo', !store.get('showInfo')); applySettings(); };
  $('legendClose').onclick = () => { store.set('legend', false); applySettings(); };
  $('sizeDown').onclick = () => setNotationSize(store.get('notationSize') - 0.1);
  $('sizeUp').onclick = () => setNotationSize(store.get('notationSize') + 0.1);
  $('sizeVal').onclick = () => setNotationSize(1);
  $('sideClose').onclick = closeDrawer;
  $('scrim').onclick = closeDrawer;
  $('grid').addEventListener('click', onGridClick);
  document.addEventListener('visibilitychange', () => { if (document.hidden) preview.stop(); });
  $('importFile').onchange = (e) => { const f = e.target.files[0]; e.target.value = ''; if (f) importScore(f); };
  $('prevBtn').onclick = () => step(-1);
  $('nextBtn').onclick = () => step(1);

  $('playBtn').onclick = togglePlay;
  $('restartBtn').onclick = () => {
    if (sync.active) sync.restart();
    else {
      trainer.begin(); // back to the start tempo when the trainer is on
      transport.restart();
    }
    renderer.highlight(null);
  };
  $('loopBtn').onclick = () => {
    const enabled = !transport.loop.enabled;
    store.set('loop', enabled);
    transport.setLoop({ enabled });
    updateLoopUI();
    trainer.render();
  };
  $('loopLabel').parentElement.addEventListener('dblclick', clearLoop);
  $('loopClear').onclick = clearLoop;
  $('loopHint').onclick = hideLoopHint;

  const tempo = $('tempo');
  tempo.oninput = () => setTempo(Number(tempo.value));
  $('tempoDown').onclick = () => setTempo(transport.bpm - 1);
  $('tempoUp').onclick = () => setTempo(transport.bpm + 1);
  holdRepeat($('tempoDown'), () => setTempo(transport.bpm - 2));
  holdRepeat($('tempoUp'), () => setTempo(transport.bpm + 2));
  $('tempoVal').onclick = () => current && setTempo(current.model.tempo.bpm);

  $('metroBtn').onclick = () => { store.set('metronome', !store.get('metronome')); applySettings(); };
  $('countBtn').onclick = () => { store.set('countIn', (store.get('countIn') + 1) % 3); applySettings(); };
  $('mixBtn').onclick = () => { toggleViewMenu(false); trainer.toggle(false); mixer.toggle(); $('mixBtn').setAttribute('aria-pressed', String(mixer.open)); };
  $('mixClose').onclick = closeMixer;
  document.querySelectorAll('[data-toggle]').forEach((b) => (b.onclick = () => {
    const k = b.dataset.toggle;
    store.set(k, !store.get(k));
    applySettings();
    drawScore();
  }));
  document.querySelectorAll('[data-view]').forEach((b) => {
    if (b.closest('.stage')) return;
    b.onclick = () => { setView(b.dataset.view); toggleViewMenu(false); };
  });
  $('viewBtn').onclick = (e) => { e.stopPropagation(); closeMixer(); trainer.toggle(false); toggleViewMenu(); };
  document.addEventListener('click', (e) => { if (!e.target.closest('.view-pop')) toggleViewMenu(false); });

  transport.addEventListener('state', updatePlayUI);
  transport.addEventListener('seek', updatePlayUI);
  transport.addEventListener('state', () => trainer.render());
  sync.addEventListener('state', updatePlayUI);
  sync.addEventListener('state', () => trainer.render());
  sync.addEventListener('rate', () => showTempo(transport.bpm));
  transport.addEventListener('ended', () => renderer.highlight(null));

  new ResizeObserver(([e]) => {
    document.documentElement.style.setProperty('--transport-h', `${Math.round(e.target.getBoundingClientRect().height)}px`);
  }).observe($('transport'));

  let rt;
  new ResizeObserver(() => { clearTimeout(rt); rt = setTimeout(drawScore, 120); }).observe($('sheetWrap'));
  new ResizeObserver(() => { visualsDirty = true; }).observe($('stage'));
  matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', () => { lanes.readColors(); visualsDirty = true; });
  transport.addEventListener('loop', () => (visualsDirty = true));
  transport.addEventListener('tempo', () => (visualsDirty = true));

  document.addEventListener('keydown', (e) => {
    if (app.dataset.screen !== 'practice' || e.target.matches('input, textarea') && e.key !== ' ') return;
    const k = e.key;
    if (k === ' ') { e.preventDefault(); togglePlay(); }
    else if (k === 'ArrowLeft') step(-1);
    else if (k === 'ArrowRight') step(1);
    else if (k === 'r' || k === 'R') $('restartBtn').click();
    else if (k === 'l' || k === 'L') $('loopBtn').click();
    else if (k === 'm' || k === 'M') $('metroBtn').click();
    else if (k === 'v' || k === 'V') setView(VIEWS[(VIEWS.indexOf(store.get('view')) + 1) % VIEWS.length]);
    else if (k === '+' || k === '=') setTempo(transport.bpm + 1);
    else if (k === '-' || k === '_') setTempo(transport.bpm - 1);
    else if (k === 'Escape') { closeMixer(); trainer.toggle(false); closeDrawer(); toggleViewMenu(false); }
  });
}

function holdRepeat(btn, fn) {
  let t1, t2;
  const stop = () => { clearTimeout(t1); clearInterval(t2); };
  btn.addEventListener('pointerdown', () => { stop(); t1 = setTimeout(() => (t2 = setInterval(fn, 70)), 450); });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach((ev) => btn.addEventListener(ev, stop));
}

function closeDrawer() { app.classList.remove('drawer'); }

function closeMixer() {
  mixer.toggle(false);
  $('mixBtn').setAttribute('aria-pressed', 'false');
}

// Notation size: 70–160 % of the automatic size, persisted.
const SIZE_MIN = 0.7, SIZE_MAX = 1.6;
function setNotationSize(v) {
  v = Math.round(Math.max(SIZE_MIN, Math.min(SIZE_MAX, v)) * 10) / 10;
  if (v === store.get('notationSize')) return;
  store.set('notationSize', v);
  applySettings();
  drawScore();
}

// About panel: description plus the facts that used to crowd the title bar.
function renderFacts(p) {
  const m = p.model;
  const unit = m?.tempo.unit === 'q.' ? '♩.' : m?.tempo.unit === 'h' ? '𝅗𝅥' : m?.tempo.unit === '8' ? '♪' : '♩';
  const facts = [levelOf(p.difficulty).name, p.style, p.timeSignature, m ? `${unit} = ${m.tempo.bpm}` : '', m ? `${m.measures.length} bars` : ''].filter(Boolean);
  const focus = (p.focus || m?.focus || []).map((f) => `<span class="tag">${escapeHTML(f)}</span>`).join('');
  $('pFacts').innerHTML = `<span>${facts.map(escapeHTML).join(' · ')}</span>${focus}`;
  // Compound meters count the dotted quarter: say so next to the tempo.
  $('bpmUnit').textContent = !m || m.tempo.unit === 'q' ? 'BPM' : `${unit} BPM`;
  $('tempoVal').title = m && m.tempo.unit === 'q.' ? 'Beats are dotted quarters (three eighths). Tap to reset to the suggested tempo' : 'Tap to reset to the suggested tempo';
}

let legendFor = null;
function updateLegend() {
  const show = !!store.get('legend') && !!current?.model;
  $('legend').hidden = !show;
  if (!show || legendFor === current.id) return;
  legendFor = current.id;
  renderLegend($('legendGrid'), current.model, repo.drumMap, renderer, { counting: store.get('counting') });
}

function applySettings() {
  const collapsed = !!store.get('sideCollapsed');
  app.classList.toggle('side-collapsed', collapsed);
  document.querySelectorAll('[data-action="side"]').forEach((b) => {
    b.setAttribute('aria-expanded', String(!collapsed));
    b.setAttribute('aria-label', collapsed ? 'Show sidebar' : 'Hide sidebar');
    b.title = collapsed ? 'Show sidebar' : 'Hide sidebar';
  });
  const info = !!store.get('showInfo');
  $('pInfo').hidden = !info;
  $('infoBtn').setAttribute('aria-expanded', String(info));
  $('infoBtn').setAttribute('aria-pressed', String(info));
  const size = store.get('notationSize') || 1;
  $('sizeVal').textContent = `${Math.round(size * 100)}%`;
  $('sizeDown').disabled = size <= SIZE_MIN + 1e-9;
  $('sizeUp').disabled = size >= SIZE_MAX - 1e-9;
  legendFor = null;
  updateLegend();
  transport.metronome = store.get('metronome');
  transport.countInBars = store.get('countIn');
  $('metroBtn').setAttribute('aria-pressed', String(transport.metronome));
  const ci = transport.countInBars;
  $('countBtn').setAttribute('aria-pressed', String(ci > 0));
  $('countLabel').innerHTML = ci === 0 ? 'Off' : `${ci}<span class="unit"> bar${ci > 1 ? 's' : ''}</span>`;
  $('countBtn').title = 'Count-in: ' + $('countLabel').textContent;
  $('countBtn').setAttribute('aria-label', 'Count-in: ' + $('countLabel').textContent);
  document.querySelectorAll('[data-toggle]').forEach((b) => b.setAttribute('aria-pressed', String(store.get(b.dataset.toggle))));
  lanes?.setOptions({ sticking: store.get('sticking') });
  visualsDirty = true;
}

function setView(view) {
  if (!VIEWS.includes(view)) view = 'score';
  store.set('view', view);
  $('stage').dataset.view = view;
  document.querySelectorAll('[data-view]').forEach((b) => {
    if (!b.closest('.stage')) b.setAttribute('aria-checked', String(b.dataset.view === view));
  });
  visualsDirty = true;
  if (view !== 'lanes-kit') requestAnimationFrame(drawScore);
}

function toggleViewMenu(force) {
  const menu = $('viewMenu');
  const open = force === undefined ? menu.hidden : force;
  menu.hidden = !open;
  $('viewBtn').setAttribute('aria-expanded', String(open));
}

// With the song video on, the tempo snaps to the video's playback speeds.
function setTempo(bpm, save = true) {
  if (sync.active) { showTempo(sync.tempoFor(bpm, transport.bpm)); return; }
  bpm = Math.max(30, Math.min(240, Math.round(bpm)));
  transport.setTempo(bpm);
  showTempo(bpm);
  if (trainer?.active) { trainer.render(); save = false; } // ramp tempos are not the saved tempo
  if (save && current) {
    const t = { ...store.get('tempos') };
    if (bpm === current.model.tempo.bpm) delete t[current.id]; else t[current.id] = bpm;
    store.set('tempos', t);
  }
}

const isPlaying = () => (sync.active ? sync.isPlaying() : transport.playing);
const barCount = () => current.model.measures.length;
const barOf = (tick) => current.model.measures.find((m) => tick >= m.startTick && tick < m.startTick + m.ticks) || current.model.measures[0];

// Tap a bar while playing: jump to the nearest beat. While stopped: choose bars to loop —
// first tap selects it, a second tap on another bar extends the range,
// tapping inside a multi-bar range narrows to that bar, tapping the only selected bar resets.
function onMeasureTap(i, tick) {
  hideLoopHint();
  if (isPlaying()) { jumpTo(tick); return; }
  const n = barCount();
  const { start, end, enabled } = transport.loop;
  const all = start === 0 && end === n - 1;
  let next;
  if (!enabled) next = { enabled: true, start: i, end: i };
  else if (all) next = { start: i, end: i };
  else if (start === end && i === start) next = { start: 0, end: n - 1 };
  else if (start === end) next = { start: Math.min(start, i), end: Math.max(start, i) };
  else next = { start: i, end: i };
  if (next.enabled) store.set('loop', true);
  transport.setLoop(next);
  updateLoopUI();
}

// Drag across bars: select that continuous range (follows the finger as it moves).
function onMeasureDrag(a, b) {
  hideLoopHint();
  store.set('loop', true);
  transport.setLoop({ enabled: true, start: Math.min(a, b), end: Math.max(a, b) });
  updateLoopUI();
}

/** Move playback (or the start position when stopped) to `tick`. Outside the loop range, the range resets to All. */
function jumpTo(tick) {
  const i = barOf(tick).index;
  const { start, end, enabled } = transport.loop;
  if (enabled && (i < start || i > end)) {
    transport.setLoop({ start: 0, end: barCount() - 1 });
    updateLoopUI();
  }
  if (sync.active) sync.seek(tick); else transport.seek(tick);
  lastMeasure = -1;
  if (!isPlaying()) autoScroll(i);
}

function clearLoop() {
  if (!current?.model) return;
  transport.setLoop({ start: 0, end: barCount() - 1 });
  updateLoopUI();
}

function updateLoopUI() {
  if (!current?.model) return;
  const { start, end, enabled } = transport.loop;
  const n = barCount();
  const all = start === 0 && end === n - 1;
  $('loopBtn').setAttribute('aria-pressed', String(enabled));
  $('loopLabel').textContent = start === end ? `Bar ${start + 1}` : (all ? 'All' : `${start + 1}–${end + 1}`);
  $('loopBtn').title = 'Loop — tap or drag across bars in the score to choose, × to play all';
  $('loopClear').hidden = all;
  renderer.setLoop(transport.loop);
  markSections();
}

// One-time hint, the first time any lesson is opened.
let hintTimer;
function showLoopHint() {
  if (store.get('loopHintSeen') || !current?.model) return;
  store.set('loopHintSeen', true);
  $('loopHint').hidden = false;
  clearTimeout(hintTimer);
  hintTimer = setTimeout(hideLoopHint, 7000);
}
function hideLoopHint() { clearTimeout(hintTimer); $('loopHint').hidden = true; }

// ---------------- Section buttons (full songs) ----------------
// One chip per labelled section, in order. Tap: jump to its first bar. Long-press or
// tap the active chip again: loop that section.
let sections = [];
function sectionsOf(model) {
  const out = [];
  for (const m of model.measures) {
    if (!m.label) continue;
    const label = m.label.replace(/\s*\(bar \d+\)\s*$/i, '').trim();
    if (out.length && out[out.length - 1].label === label) continue;
    out.push({ label, start: m.index });
  }
  out.forEach((s, k) => (s.end = (out[k + 1]?.start ?? model.measures.length) - 1));
  if (out.length && out[0].start > 0) out[0].start = 0; // bars before the first label belong to it
  return out.length >= 3 ? out : [];
}

function renderSections(p) {
  const row = $('sections');
  sections = p.model ? sectionsOf(p.model) : [];
  row.hidden = !sections.length;
  row.innerHTML = sections.map((s, k) => `<button class="chip sec-chip" data-k="${k}" title="${escapeHTML(s.label)} · bars ${s.start + 1}–${s.end + 1}. Long-press to loop it">${escapeHTML(s.label)}</button>`).join('');
  row.scrollLeft = 0;
  activeSection = -1;
  markSections();
}

function bindSections() {
  const row = $('sections');
  let press = null;
  row.addEventListener('pointerdown', (e) => {
    const b = e.target.closest('.sec-chip');
    if (!b) return;
    const k = Number(b.dataset.k);
    press = { k, x: e.clientX, y: e.clientY, long: false };
    press.timer = setTimeout(() => { press.long = true; loopSection(k); navigator.vibrate?.(10); }, 480);
  });
  const cancel = () => { if (press) clearTimeout(press.timer); };
  row.addEventListener('pointermove', (e) => { if (press && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 8) cancel(); });
  row.addEventListener('pointercancel', cancel);
  row.addEventListener('pointerup', cancel);
  row.addEventListener('contextmenu', (e) => { if (e.target.closest('.sec-chip')) e.preventDefault(); });
  row.addEventListener('click', (e) => {
    const b = e.target.closest('.sec-chip');
    if (!b) return;
    const k = Number(b.dataset.k);
    if (press?.k === k && press.long) { press = null; return; } // long-press already looped it
    press = null;
    hideLoopHint();
    if (k === activeSection && !isLoopedSection(k)) loopSection(k);
    else jumpTo(current.model.measures[sections[k].start].startTick);
  });
  row.addEventListener('scroll', () => fadeRow(row));
  new ResizeObserver(() => fadeRow(row)).observe(row);
}

function fadeRow(row) {
  row.classList.toggle('fade-l', row.scrollLeft > 2);
  row.classList.toggle('fade-r', row.scrollLeft + row.clientWidth < row.scrollWidth - 2);
}

const isLoopedSection = (k) => {
  const { start, end, enabled } = transport.loop;
  return enabled && sections[k] && start === sections[k].start && end === sections[k].end;
};

function loopSection(k) {
  const s = sections[k];
  store.set('loop', true);
  transport.setLoop({ enabled: true, start: s.start, end: s.end });
  updateLoopUI();
  jumpTo(current.model.measures[s.start].startTick);
}

// Highlight the section that is playing (or where playback will start).
let activeSection = -1;
function markSections() {
  if (!sections.length || !current?.model) return; // also runs while switching patterns
  const row = $('sections');
  const pos = transport.playing ? transport.position().tick : (transport.pausedPos ?? transport.region().start);
  const bar = pos == null ? -1 : barOf(pos).index;
  const k = sections.findIndex((s) => bar >= s.start && bar <= s.end);
  row.querySelectorAll('.sec-chip').forEach((b, j) => b.classList.toggle('looped', isLoopedSection(j)));
  if (k === activeSection) return;
  activeSection = k;
  row.querySelectorAll('.sec-chip').forEach((b, j) => b.setAttribute('aria-current', String(j === k)));
  const b = row.children[k];
  if (b && row.scrollWidth > row.clientWidth) {
    const left = b.offsetLeft - row.offsetLeft - (row.clientWidth - b.offsetWidth) / 2;
    row.scrollTo({ left: Math.max(0, left), behavior: 'smooth' });
  }
}

function showTempo(bpm) {
  bpm = Math.round(bpm);
  const r = $('tempo');
  r.value = bpm;
  r.style.setProperty('--pct', `${((bpm - 30) / 210) * 100}%`);
  $('bpm').textContent = bpm;
}

// With the speed trainer on, every start (after a stop or a pause) begins the ramp again.
const togglePlay = () => {
  preview.stop();
  if (sync.active) return sync.toggle();
  if (!transport.playing && trainer.active) trainer.begin();
  return transport.toggle();
};

function escapeHTML(t) { return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

function updatePlayUI() {
  const playing = sync.active ? sync.isPlaying() : transport.playing;
  $('playIcon').setAttribute('href', playing ? '#i-pause' : '#i-play');
  $('playBtn').setAttribute('aria-label', playing ? 'Pause' : 'Play');
  if (!transport.playing) {
    $('countin').classList.remove('show');
    const pos = transport.position();
    renderer.highlight(pos.tick);
  }
  markSections();
}

// ---------------- Playback UI loop ----------------
let lastMeasure = -1;
function frame() {
  requestAnimationFrame(frame);
  if (!current?.model) return;
  sync.frame();
  drawVisuals();
  if (!transport.playing) return;
  const pos = transport.position();
  const ci = $('countin');
  if (pos.countIn) {
    ci.innerHTML = `<div>${pos.countIn.beat}<small>Count-in${pos.countIn.bars > 1 ? ` ${pos.countIn.bar}/${pos.countIn.bars}` : ''}</small></div>`;
    ci.classList.add('show');
  } else ci.classList.remove('show');
  renderer.highlight(pos.tick);
  if (pos.tick != null) {
    const m = current.model.measures.find((x) => pos.tick >= x.startTick && pos.tick < x.startTick + x.ticks);
    if (m && m.index !== lastMeasure) {
      lastMeasure = m.index;
      autoScroll(m.index);
      markSections();
    }
  }
}

// Kit and lanes share one look-around window of upcoming/past events.
let wasPlaying = false;
let settleFrames = 0;
function drawVisuals() {
  const view = $('stage').dataset.view;
  if (view === 'score') return;
  const playing = transport.playing;
  if (playing !== wasPlaying) { wasPlaying = playing; settleFrames = 12; visualsDirty = true; }
  if (!playing && !visualsDirty && settleFrames-- <= 0) return;
  visualsDirty = false;
  const win = transport.window(2.0, LANE_AHEAD);
  kit.update(win);
  if (view === 'lanes-kit') lanes.draw(win);
}

function autoScroll(mi) {
  const wrap = $('sheetWrap');
  const r = renderer.measureRect(mi);
  const svg = $('sheet').querySelector('svg');
  if (!r || !svg) return;
  const top = svg.getBoundingClientRect().top - wrap.getBoundingClientRect().top + wrap.scrollTop;
  const a = top + r.top, b = top + r.bottom;
  if (a < wrap.scrollTop || b > wrap.scrollTop + wrap.clientHeight) {
    wrap.scrollTo({ top: Math.max(0, a - 12), behavior: 'smooth' });
  }
}

requestAnimationFrame(frame);
boot().catch((e) => {
  console.error(e);
  document.body.insertAdjacentHTML('beforeend', `<p style="padding:24px">Failed to start: ${e.message}</p>`);
});
