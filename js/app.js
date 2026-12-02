// App controller: routing, the library pages, practice screen wiring and the playback UI loop.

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
import { SECTIONS, renderNav, renderSideList, renderPage, toolsHTML, diffHTML } from './ui/views.js';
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
let section = 'home'; // the library page last shown
let navList = null; // { title, ids }: what previous / next and the sidebar walk through
let lastListing = { section: null, ids: [] }; // what the library page on show lists
const VIEWS = ['score', 'score-kit', 'lanes-kit'];
window.pocket = { engine, transport, sync, preview, get trainer() { return trainer; } }; // handy for debugging in the console

// ---------------- Boot ----------------
async function boot() {
  repo = await loadRepository();
  renderer = new NotationRenderer($('sheet'), repo.drumMap, { onMeasureTap, onMeasureDrag });
  kit = new KitView($('kitWrap'), repo.drumMap);
  lanes = new LanesView($('lanes'), repo.drumMap);
  mixer = new MixerPanel(engine, { panel: $('mixer'), rows: $('mixRows'), resetBtn: $('mixReset'), muteAllBtn: $('mixMuteAll'), openBtn: $('moreBtn') });
  trainer = new SpeedTrainer({
    transport, sync,
    pattern: () => current,
    showTempo,
    restoreTempo: () => current?.model && setTempo(store.get('tempos')[current.id] ?? current.model.tempo.bpm, false),
    enableLoop: () => { store.set('loop', true); transport.setLoop({ enabled: true }); updateLoopUI(); },
    onOpen: () => { closeMixer(); closeMenus(); },
    els: {
      btn: $('trainerBtn'), tag: $('trainerTag'), panel: $('trainer'), close: $('trainerClose'), power: $('trainerPower'), note: $('trainerNote'),
      rows: Object.fromEntries(['startPct', 'startBpm', 'step', 'every', 'everyUnit', 'targetPct', 'targetBpm'].map((k) => [k, $(`tr_${k}`)])),
    },
  });
  $('sideFoot').innerHTML = 'Drum samples: <a href="https://github.com/sfzinstruments/karoryfer.big-rusty-drums" target="_blank" rel="noopener">Big Rusty Drums</a> by Karoryfer (CC0)';
  bindUI();
  bindLibrary();
  bindSections();
  bindProgress();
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

// ---------------- Lookups ----------------
const allPatterns = () => [...repo.patterns, ...repo.mine.patterns];
const findPattern = (id) => allPatterns().find((x) => x.id === id);
const catTitle = (id) => repo.categories.find((c) => c.id === id)?.title || '';
const favorites = () => new Set(store.get('favorites') || []);
const practiced = () => store.get('practiced') || {};
const viewCtx = () => ({ favs: favorites(), practiced: practiced(), catTitle });

function toggleFavorite(id) {
  const f = favorites();
  if (f.has(id)) f.delete(id); else f.add(id);
  store.set('favorites', [...f]);
}

/** Recently practiced: a lesson counts once playback starts. Keeps the 60 most recent. */
function markPracticed(id) {
  if (!id) return;
  const all = { ...practiced(), [id]: Date.now() };
  store.set('practiced', Object.fromEntries(Object.entries(all).sort((a, b) => b[1] - a[1]).slice(0, 60)));
}

// ---------------- Routing ----------------
// #/ home · #/patterns · #/songs · #/paths[/<path id>] · #/mine · #/p/<id>
function route() {
  preview.stop(); // opening a pattern or re-showing the library ends any card preview
  closeDrawer();
  const h = location.hash;
  const m = /^#\/p\/(.+)$/.exec(h);
  if (m) {
    const p = findPattern(decodeURIComponent(m[1]));
    if (p) return openPattern(p);
  }
  const s = /^#\/(patterns|songs|paths|mine)(?:\/(.+))?$/.exec(h);
  showLibrary(s ? s[1] : 'home', s?.[2] && decodeURIComponent(s[2]));
}

function showLibrary(sec, anchor = null) {
  preview.stop();
  sync.disable();
  transport.stop();
  closeMixer();
  closeMenus();
  trainer.toggle(false);
  setFocus(false);
  app.dataset.screen = 'library';
  const changed = sec !== section || $('libTools').dataset.for !== sec;
  section = sec;
  current = null;
  renderNavs();
  const meta = SECTIONS.find((x) => x.id === sec);
  $('libTitle').textContent = meta.title;
  document.title = sec === 'home' ? 'Pocket — Drum Practice' : `${meta.title} — Pocket`;
  if (changed) {
    $('libTools').innerHTML = toolsHTML(sec, libState(sec), repo);
    $('libTools').dataset.for = sec;
    $('libTools').hidden = !$('libTools').innerHTML;
    $('libScroll').scrollTop = 0;
  }
  renderResults();
  if (anchor) requestAnimationFrame(() => $(`path-${anchor}`)?.scrollIntoView({ block: 'start' }));
}

const qs = {}; // search text per page (not persisted)
function libState(sec) { return { ...((store.get('lib') || {})[sec] || {}), q: qs[sec] || '' }; }
function setLibState(sec, patch) {
  if ('q' in patch) { qs[sec] = patch.q; delete patch.q; }
  if (Object.keys(patch).length) {
    const lib = { ...(store.get('lib') || {}) };
    lib[sec] = { ...(lib[sec] || {}), ...patch };
    store.set('lib', lib);
  }
}

function renderResults() {
  const ids = renderPage($('grid'), section, libState(section), repo, viewCtx());
  lastListing = { section, ids };
}

function renderNavs() {
  renderNav($('nav'), current ? null : section, {
    patterns: repo.patterns.filter((p) => !p.song).length, songs: repo.songs.length, paths: repo.chapters.length,
    mine: repo.mine.patterns.length || null,
  });
  if (current) {
    renderSideList($('sideList'), navList?.title || '', navItems(), current.id, practiced());
    $('sideList').querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest' });
  } else {
    // In the library the sidebar keeps favorites at hand.
    const favs = [...favorites()].map(findPattern).filter(Boolean);
    renderSideList($('sideList'), favs.length ? 'Favorites' : '', favs, null, practiced());
  }
}

// What previous / next walk through: the list the lesson was opened from,
// else the list it was already in, else its song or course unit.
const pathOf = (p) => repo.chapters.find((c) => c.patterns.includes(p));
function pathContext(p) {
  const c = pathOf(p);
  return c ? { title: c.title, ids: c.patterns.map((x) => x.id) } : { title: '', ids: [p.id] };
}
const songContext = (p) => ({ title: p.songRef.title, ids: p.songRef.items.map((x) => x.id) });

function contextFor(p) {
  const from = lastListing.section;
  if (from && from !== 'home' && lastListing.ids.includes(p.id)) {
    if (from === 'paths') return pathContext(p);
    if (from === 'songs' && p.songRef) return songContext(p);
    return { title: SECTIONS.find((s) => s.id === from).title, ids: lastListing.ids };
  }
  if (navList?.ids.includes(p.id)) return navList;
  if (p.mine) return { title: 'My Scores', ids: repo.mine.patterns.map((x) => x.id) };
  if (p.songRef) return songContext(p);
  return pathContext(p);
}
const navItems = () => (navList?.ids || []).map(findPattern).filter(Boolean);

function openPattern(p) {
  const switching = current && current.id !== p.id;
  if (switching || !current) { sync.attach(p); transport.stop(); }
  current = p;
  navList = contextFor(p);
  lastListing = { section: null, ids: [] }; // only the first open after browsing follows the listing
  store.set('lastPattern', p.id);
  app.dataset.screen = 'practice';
  app.dataset.kind = p.song?.sync ? 'song' : p.song ? 'lesson' : 'pattern';
  closeMenus();
  renderNavs();
  renderHeader(p);
  $('pDesc').textContent = p.description || '';
  renderFacts(p);
  legendFor = null;
  renderContext(p);
  document.title = `${p.title} — Pocket`;
  const list = navItems();
  const idx = list.indexOf(p);
  $('prevBtn').disabled = idx <= 0;
  $('nextBtn').disabled = idx < 0 || idx >= list.length - 1;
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
  showTempoRef();
  trainer.begin(); // the trainer shows its start tempo until play
  trainer.render();
  drawScore();
  updateLoopUI();
  updatePlayUI();
  showLoopHint();
}

function renderHeader(p) {
  $('pTitle').textContent = p.title;
  const bits = [];
  if (p.song) bits.push(`<span>${escapeHTML(p.song.artist)}</span>`);
  else if (p.mine) bits.push('<span>My score</span>');
  else bits.push(`<span>${escapeHTML(catTitle(p.category))}</span>`);
  bits.push(`<span class="pm-style">${escapeHTML(p.songRef?.genre || p.style)}</span>`);
  $('pMeta').innerHTML = `${diffHTML(p.difficulty)}<span class="pm-txt">${bits.join('<span class="sep">·</span>')}</span>`;
  updateFavBtn();
}

function updateFavBtn() {
  if (!current) return;
  const on = favorites().has(current.id);
  $('favBtn').setAttribute('aria-pressed', String(on));
  $('favBtn').setAttribute('aria-label', on ? 'Remove from favorites' : 'Add to favorites');
  $('favBtn').title = on ? 'Remove from favorites' : 'Add to favorites';
}

// The strip under the header: technique tags and the speed trainer (patterns), the song a
// lesson belongs to, or a full song's sections and Play with song.
function renderContext(p) {
  const info = $('ctxInfo');
  if (p.song?.sync) info.innerHTML = '';
  else if (p.song) info.innerHTML = `<span class="ctx-song"><svg><use href="#i-note"/></svg><b>${escapeHTML(p.song.title)}</b><span>${escapeHTML(p.song.part || '')}</span></span>`;
  else info.innerHTML = (p.json?.focus || []).slice(0, 3).map((f) => `<span class="tag">${escapeHTML(f)}</span>`).join('');
  const full = p.songRef?.full;
  const fl = $('fullScoreLink');
  fl.hidden = !full || full === p;
  if (full) fl.href = `#/p/${encodeURIComponent(full.id)}`;
  const link = $('songLink');
  link.hidden = !p.song;
  if (p.song) { link.href = p.song.video; link.title = `Watch ${p.song.title} on YouTube`; }
  $('trainerBtn').hidden = !!p.song?.sync;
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
    updateMoreState();
    requestAnimationFrame(drawScore);
  };
}

function drawScore() {
  if (!current?.model || !$('sheetWrap').offsetParent) return;
  renderer.render(current.model, { counting: store.get('counting'), sticking: store.get('sticking'), size: store.get('notationSize') });
  updateLegend();
  renderer.setLoop(transport.loop);
}

function step(dir) {
  if (!current) return;
  const list = navItems();
  const p = list[list.indexOf(current) + dir];
  if (p) location.hash = `#/p/${encodeURIComponent(p.id)}`;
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

// ---------------- Library ----------------
function bindLibrary() {
  const tools = $('libTools');
  tools.addEventListener('input', (e) => {
    if (e.target.id !== 'libSearch') return;
    setLibState(section, { q: e.target.value });
    renderResults();
  });
  tools.addEventListener('change', (e) => {
    const k = e.target.closest('select')?.dataset.k;
    if (!k) return;
    setLibState(section, { [k]: e.target.value });
    renderResults();
  });
  tools.addEventListener('click', (e) => {
    const b = e.target.closest('.chip');
    if (!b) return;
    const k = b.parentElement.dataset.k;
    setLibState(section, { [k]: b.dataset.v });
    b.parentElement.querySelectorAll('.chip').forEach((c) => c.setAttribute('aria-pressed', String(c === b)));
    renderResults();
  });
  $('grid').addEventListener('click', onGridClick);
}

function onGridClick(e) {
  const fav = e.target.closest('[data-fav]');
  if (fav) {
    e.preventDefault();
    toggleFavorite(fav.dataset.fav);
    renderResults();
    renderNavs();
    return;
  }
  const pv = e.target.closest('[data-preview]');
  if (pv) {
    e.preventDefault();
    e.stopPropagation();
    const p = findPattern(pv.dataset.preview);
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
  showLibrary(section);
}

// ---------------- Controls ----------------
function bindUI() {
  document.querySelectorAll('[data-action="menu"]').forEach((b) => (b.onclick = () => app.classList.add('drawer')));
  document.querySelectorAll('[data-action="side"]').forEach((b) => (b.onclick = () => { store.set('sideCollapsed', !store.get('sideCollapsed')); applySettings(); }));
  $('backBtn').onclick = (e) => {
    // Back to the library page the lesson was opened from.
    e.preventDefault();
    location.hash = section === 'home' ? '#/' : `#/${section}`;
  };
  $('favBtn').onclick = () => { if (current) { toggleFavorite(current.id); updateFavBtn(); } };
  $('legendClose').onclick = () => { store.set('legend', false); applySettings(); };
  $('sizeDown').onclick = () => setNotationSize(store.get('notationSize') - 0.1);
  $('sizeUp').onclick = () => setNotationSize(store.get('notationSize') + 0.1);
  $('sizeVal').onclick = () => setNotationSize(1);
  $('sideClose').onclick = closeDrawer;
  $('scrim').onclick = closeDrawer;
  document.addEventListener('visibilitychange', () => { if (document.hidden) preview.stop(); updateWakeLock(); });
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
  $('tempoRef').onclick = () => current?.model && setTempo(current.model.tempo.bpm);
  const bpmIn = $('bpmInput');
  bpmIn.addEventListener('focus', () => requestAnimationFrame(() => bpmIn.select()));
  bpmIn.addEventListener('input', () => { bpmIn.value = bpmIn.value.replace(/\D/g, '').slice(0, 3); });
  const commit = () => {
    const v = Number(bpmIn.value);
    if (v > 0) setTempo(v); else showTempo(transport.bpm);
  };
  bpmIn.addEventListener('change', commit);
  bpmIn.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { commit(); bpmIn.blur(); }
    else if (e.key === 'Escape') { showTempo(transport.bpm); bpmIn.blur(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setTempo(transport.bpm + 1); bpmIn.value = Math.round(transport.bpm); bpmIn.select(); }
    else if (e.key === 'ArrowDown') { e.preventDefault(); setTempo(transport.bpm - 1); bpmIn.value = Math.round(transport.bpm); bpmIn.select(); }
  });
  bpmIn.addEventListener('blur', () => showTempo(transport.bpm));

  $('metroBtn').onclick = () => { store.set('metronome', !store.get('metronome')); applySettings(); };
  $('countSeg').onclick = (e) => {
    const b = e.target.closest('[data-count]');
    if (!b) return;
    store.set('countIn', Number(b.dataset.count));
    applySettings();
  };
  $('mixBtn').onclick = () => { closeMenus(); trainer.toggle(false); mixer.toggle(true); };
  $('mixClose').onclick = closeMixer;
  $('mixMuteAll').addEventListener('click', updateMoreState);
  $('mixReset').addEventListener('click', updateMoreState);
  $('trainerOpen').onclick = () => { closeMenus(); trainer.toggle(true); };
  $('trainerPower').addEventListener('click', updateMoreState);
  $('focusBtn').onclick = () => setFocus(!app.classList.contains('focus'));

  document.querySelectorAll('[data-toggle]').forEach((b) => (b.onclick = () => {
    const k = b.dataset.toggle;
    store.set(k, !store.get(k));
    applySettings();
    drawScore();
  }));
  document.querySelectorAll('[data-view]').forEach((b) => (b.onclick = () => setView(b.dataset.view)));
  bindPop($('setBtn'), $('setMenu'));
  bindPop($('moreBtn'), $('moreMenu'));
  document.addEventListener('click', (e) => { if (!e.target.closest('.pop')) closeMenus(); });

  transport.addEventListener('state', updatePlayUI);
  transport.addEventListener('seek', updatePlayUI);
  transport.addEventListener('state', () => trainer.render());
  transport.addEventListener('state', () => { if (transport.playing && current) markPracticed(current.id); });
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
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const typing = !!e.target.matches?.('input:not([type="range"]), textarea, select');
    if (app.dataset.screen === 'library') {
      if (e.key === '/' && !typing) { const s = $('libSearch'); if (s) { e.preventDefault(); s.focus(); } }
      return;
    }
    if (typing) return;
    const k = e.key;
    if (k === ' ') { e.preventDefault(); togglePlay(); }
    else if (k === 'ArrowLeft') step(-1);
    else if (k === 'ArrowRight') step(1);
    else if (k === 'r' || k === 'R') $('restartBtn').click();
    else if (k === 'l' || k === 'L') $('loopBtn').click();
    else if (k === 'm' || k === 'M') $('metroBtn').click();
    else if (k === 'f' || k === 'F') setFocus(!app.classList.contains('focus'));
    else if (k === 'v' || k === 'V') setView(VIEWS[(VIEWS.indexOf(store.get('view')) + 1) % VIEWS.length]);
    else if (k === '+' || k === '=') setTempo(transport.bpm + 1);
    else if (k === '-' || k === '_') setTempo(transport.bpm - 1);
    else if (k === 'Escape') {
      if (app.querySelector('.menu:not([hidden])') || mixer.open || trainer.open) { closeMixer(); trainer.toggle(false); closeMenus(); }
      else if (app.classList.contains('focus')) setFocus(false);
      closeDrawer();
    }
  });
}

function bindPop(btn, menu) {
  btn.addEventListener('click', (e) => {
    e.stopPropagation();
    const open = menu.hidden;
    closeMenus();
    if (open) { closeMixer(); trainer.toggle(false); }
    menu.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
  });
}

function closeMenus() {
  for (const [b, m] of [['setBtn', 'setMenu'], ['moreBtn', 'moreMenu']]) {
    $(m).hidden = true;
    $(b).setAttribute('aria-expanded', 'false');
  }
}

// The More menu says what is on inside it.
function updateMoreState() {
  if (!trainer) return;
  const on = trainer.cfg.on;
  $('trainerState').textContent = on ? (sync.active ? 'Paused' : 'On') : 'Off';
  $('trainerOpen').classList.toggle('on', !!on);
  $('mixState').textContent = engine.allMuted ? 'Muted' : '';
  $('moreBtn').classList.toggle('has-on', !!on && !sync.active);
}

function holdRepeat(btn, fn) {
  let t1, t2;
  const stop = () => { clearTimeout(t1); clearInterval(t2); };
  btn.addEventListener('pointerdown', () => { stop(); t1 = setTimeout(() => (t2 = setInterval(fn, 70)), 450); });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach((ev) => btn.addEventListener(ev, stop));
}

function closeDrawer() { app.classList.remove('drawer'); }

function closeMixer() {
  mixer?.toggle(false);
  updateMoreState();
}

// ---------------- Focus mode ----------------
// Only the score (or lanes) and the essential transport: no sidebar, header, lesson
// details or secondary settings. The line playing stays at the top and the screen stays awake.
function setFocus(on) {
  if (on === app.classList.contains('focus')) return;
  app.classList.toggle('focus', on);
  $('focusBtn').setAttribute('aria-pressed', String(on));
  $('focusBtn').setAttribute('aria-label', on ? 'Exit focus mode' : 'Focus mode');
  $('focusBtn').title = on ? 'Exit focus mode (F or Esc)' : 'Focus mode (F)';
  $('focusIcon').setAttribute('href', on ? '#i-focus-exit' : '#i-focus');
  closeMenus();
  closeMixer();
  trainer?.toggle(false);
  updateWakeLock();
  visualsDirty = true;
  lastMeasure = -1;
  if (on && current?.model) {
    // After the layout settles (the score redraws for the new width).
    setTimeout(() => autoScroll(barOf(transport.position().tick ?? transport.region().start).index, true), 260);
  }
}

let wakeLock = null;
async function updateWakeLock() {
  const want = !document.hidden && app.dataset.screen === 'practice' && (app.classList.contains('focus') || (!!current && isPlaying()));
  try {
    if (want && !wakeLock && 'wakeLock' in navigator) {
      wakeLock = await navigator.wakeLock.request('screen');
      wakeLock.addEventListener('release', () => { wakeLock = null; });
    } else if (!want && wakeLock) {
      const w = wakeLock;
      wakeLock = null;
      await w.release();
    }
  } catch { wakeLock = null; } // not supported, or refused (low battery, page not visible)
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

// About panel: description plus the facts.
function renderFacts(p) {
  const m = p.model;
  const unit = m?.tempo.unit === 'q.' ? '♩.' : m?.tempo.unit === 'h' ? '𝅗𝅥' : m?.tempo.unit === '8' ? '♪' : '♩';
  const facts = [`Level ${p.difficulty} · ${levelOf(p.difficulty).name}`, p.style, p.timeSignature, m ? `${unit} = ${m.tempo.bpm}` : '', m ? `${m.measures.length} bars` : ''].filter(Boolean);
  // Patterns already show their techniques in the strip above the score.
  const focus = !p.song ? '' : (p.focus || p.json?.focus || []).map((f) => `<span class="tag">${escapeHTML(f)}</span>`).join('');
  // Where the lesson sits in the course, and what its unit is for.
  const u = p.mine ? null : pathOf(p);
  const unitLink = !u ? '' : `<a class="p-unit" href="#/paths/${encodeURIComponent(u.id)}"><b>Unit ${u.number} · ${escapeHTML(u.title)}</b>${u.objective ? `<span>Goal: ${escapeHTML(u.objective)}</span>` : ''}</a>`;
  $('pFacts').innerHTML = `<span>${facts.map(escapeHTML).join(' · ')}</span>${focus}${unitLink}`;
  // Compound meters count the dotted quarter: say so next to the tempo.
  $('bpmUnit').textContent = !m || m.tempo.unit === 'q' ? 'BPM' : `${unit} BPM`;
}

// Under the BPM: a song's original tempo, or a pattern's written tempo. Tap to go back to it.
function showTempoRef() {
  const p = current;
  if (!p?.model) return;
  const ref = $('tempoRef');
  const bpm = p.model.tempo.bpm;
  const orig = p.song ? Math.round(p.song.sync?.bpm || bpm) : null;
  ref.textContent = orig ? `Original ${orig}` : `Written ${bpm}`;
  ref.title = `Back to ${bpm} BPM`;
  ref.classList.toggle('off', Math.round(transport.bpm) !== bpm);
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
  $('pInfo').hidden = !store.get('showInfo');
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
  $('countSeg').querySelectorAll('[data-count]').forEach((b) => b.setAttribute('aria-checked', String(Number(b.dataset.count) === ci)));
  document.querySelectorAll('[data-toggle]').forEach((b) => b.setAttribute('aria-pressed', String(!!store.get(b.dataset.toggle))));
  lanes?.setOptions({ sticking: store.get('sticking') });
  updateMoreState();
  visualsDirty = true;
}

function setView(view) {
  if (!VIEWS.includes(view)) view = 'score';
  store.set('view', view);
  $('stage').dataset.view = view;
  document.querySelectorAll('[data-view]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.view === view)));
  visualsDirty = true;
  if (view !== 'lanes-kit') requestAnimationFrame(drawScore);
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
  $('loopBtn').title = 'Loop (L) — tap or drag across bars in the score to choose, × to play all';
  $('loopClear').hidden = all;
  renderer.setLoop(transport.loop);
  markSections();
  drawProgress();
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

// ---------------- Song sections ----------------
// "Full song" plays everything; each labelled section is practised on its own:
// tap a section to loop it from its first bar, tap it again to go back to the full song.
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
  row.innerHTML = !sections.length ? '' : '<button class="chip sec-chip sec-all" data-k="all" title="Play the whole song">Full song</button>'
    + sections.map((s, k) => `<button class="chip sec-chip" data-k="${k}" title="Practise ${escapeHTML(s.label)}: loop bars ${s.start + 1}–${s.end + 1}">${escapeHTML(s.label)}</button>`).join('');
  row.scrollLeft = 0;
  $('ctxInfo').hidden = sections.length > 0;
  activeSection = -2;
  markSections();
}

function bindSections() {
  const row = $('sections');
  row.addEventListener('click', (e) => {
    const b = e.target.closest('.sec-chip');
    if (!b) return;
    hideLoopHint();
    if (b.dataset.k === 'all') { playWhole(); return; }
    const k = Number(b.dataset.k);
    if (isLoopedSection(k)) playWhole();
    else loopSection(k);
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

function playWhole() {
  clearLoop();
  if (!isPlaying()) jumpTo(0);
}

// Mark the section that is playing (or where playback will start), and which one is looped.
let activeSection = -2;
function markSections() {
  if (!sections.length || !current?.model) return; // also runs while switching patterns
  const row = $('sections');
  const pos = transport.playing ? transport.position().tick : (transport.pausedPos ?? transport.region().start);
  const bar = pos == null ? -1 : barOf(pos).index;
  const k = sections.findIndex((s) => bar >= s.start && bar <= s.end);
  const { start, end } = transport.loop;
  row.querySelector('.sec-all')?.setAttribute('aria-pressed', String(start === 0 && end === barCount() - 1));
  const chips = row.querySelectorAll('.sec-chip:not(.sec-all)');
  chips.forEach((b, j) => b.setAttribute('aria-pressed', String(isLoopedSection(j))));
  if (k === activeSection) return;
  activeSection = k;
  chips.forEach((b, j) => b.classList.toggle('now', j === k));
  const b = chips[k];
  if (b && row.scrollWidth > row.clientWidth) {
    const left = b.offsetLeft - row.offsetLeft - (row.clientWidth - b.offsetWidth) / 2;
    row.scrollTo({ left: Math.max(0, left), behavior: 'smooth' });
  }
}

// ---------------- Tempo display ----------------
function showTempo(bpm) {
  bpm = Math.round(bpm);
  const r = $('tempo');
  r.value = bpm;
  r.style.setProperty('--pct', `${((bpm - 30) / 210) * 100}%`);
  if (document.activeElement !== $('bpmInput')) $('bpmInput').value = bpm;
  if (current?.model) $('tempoRef').classList.toggle('off', bpm !== current.model.tempo.bpm);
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
  $('playBtn').title = playing ? 'Pause (Space)' : 'Play (Space)';
  app.classList.toggle('playing', playing);
  if (!transport.playing && current?.model) {
    $('countin').classList.remove('show');
    const pos = transport.position();
    renderer.highlight(pos.tick);
    drawProgress(pos.tick);
  }
  markSections();
  updateWakeLock();
}

// ---------------- Progress bar ----------------
// The whole piece left to right, with the loop range marked; tap or drag to move there.
function drawProgress(tick) {
  if (!current?.model || transport.model !== current.model) return; // mid-switch between lessons
  const total = current.model.totalTicks || 1;
  const { start, end, enabled } = transport.loop;
  const ms = current.model.measures;
  const all = start === 0 && end === ms.length - 1;
  const a = ms[start].startTick / total, b = (ms[end].startTick + ms[end].ticks) / total;
  const loop = $('progLoop');
  loop.hidden = !enabled || all;
  loop.style.left = `${a * 100}%`;
  loop.style.width = `${(b - a) * 100}%`;
  const t = tick ?? (transport.playing ? null : transport.pausedPos ?? transport.region().start);
  if (t == null) return;
  const f = Math.max(0, Math.min(1, t / total));
  $('progFill').style.width = `${f * 100}%`;
  $('progHead').style.left = `${f * 100}%`;
  const bar = barOf(t);
  const pr = $('progress');
  pr.setAttribute('aria-valuemax', String(ms.length));
  pr.setAttribute('aria-valuenow', String(bar.index + 1));
  pr.setAttribute('aria-valuetext', `Bar ${bar.number} of ${ms.length}`);
  pr.title = `Bar ${bar.number} of ${ms.length}`;
}

function bindProgress() {
  const pr = $('progress');
  let dragging = false;
  const tickAt = (x) => {
    const r = pr.getBoundingClientRect();
    const f = Math.max(0, Math.min(0.9999, (x - r.left) / r.width));
    return barOf(f * current.model.totalTicks).startTick; // snap to the start of a bar
  };
  pr.addEventListener('pointerdown', (e) => {
    if (!current?.model) return;
    dragging = true;
    pr.setPointerCapture(e.pointerId);
    const t = tickAt(e.clientX);
    jumpTo(t);
    drawProgress(t);
  });
  pr.addEventListener('pointermove', (e) => {
    if (!dragging || isPlaying()) return;
    const t = tickAt(e.clientX);
    if (t !== transport.pausedPos) { jumpTo(t); drawProgress(t); }
  });
  ['pointerup', 'pointercancel'].forEach((ev) => pr.addEventListener(ev, () => (dragging = false)));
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
    drawProgress(pos.tick);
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

// Keep the bar that is playing in view. In focus mode its line is kept at the top,
// so the lines that follow are visible without touching the screen.
function autoScroll(mi, force = false) {
  const wrap = $('sheetWrap');
  const r = renderer.measureRect(mi);
  const svg = $('sheet').querySelector('svg');
  if (!r || !svg) return;
  const top = svg.getBoundingClientRect().top - wrap.getBoundingClientRect().top + wrap.scrollTop;
  const a = top + r.top, b = top + r.bottom;
  const focus = app.classList.contains('focus');
  const target = Math.max(0, a - (focus ? 4 : 12));
  if (focus || force) {
    if (Math.abs(wrap.scrollTop - target) > 2) wrap.scrollTo({ top: target, behavior: 'smooth' });
  } else if (a < wrap.scrollTop || b > wrap.scrollTop + wrap.clientHeight) {
    wrap.scrollTo({ top: target, behavior: 'smooth' });
  }
}

requestAnimationFrame(frame);
boot().catch((e) => {
  console.error(e);
  document.body.insertAdjacentHTML('beforeend', `<p style="padding:24px">Failed to start: ${e.message}</p>`);
});
