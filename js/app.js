// App controller: routing, the library pages, practice screen wiring and the playback UI loop.

import { LearnSong, coachNote } from './ui/learn-mode.js';
import { LearnSpot, LearnLesson } from './ui/learn-entries.js';
import { coach as coachSays } from './ui/coach.js';
import { Calibrate, CAL_PATTERN } from './ui/calibrate.js';
import { loadRepository, levelOf, myScoresChapter, toEntry } from './core/repo.js';
import { saveMyScore, removeMyScore } from './core/my-scores.js';
import { compilePattern } from './core/pattern.js';
import { AudioEngine } from './audio/engine.js';
import { Transport } from './audio/transport.js';
import { NotationRenderer, DOUBLE_TAP_MS } from './notation/renderer.js';
import { ScoreFollow } from './ui/score-follow.js';
import { MixerPanel } from './ui/mixer.js';
import { RecorderPanel } from './ui/recorder.js';
import { TakePlayer } from './ui/take-player.js';
import { SongSync } from './ui/song-sync.js';
import { AppDrums } from './ui/app-drums.js';
import { CardPreview } from './ui/preview.js';
import { KitPanel } from './ui/kit-panel.js';
import { PlayMode } from './ui/play-mode.js';
import { SongPop } from './ui/song-pop.js';
import { SECTIONS, renderNav, renderTabs, renderSideList, renderPage, renderChapter, toolsHTML, diffHTML, numText, coverHTML } from './ui/views.js';
import { store, PREFS } from './ui/store.js';
import { initTips, BarHelp } from './ui/tips.js';
import { Onboarding, firstPlaySpots, LEVEL_NAMES } from './ui/onboarding.js';
import { Phone, onPhone, onPhoneChange, choice } from './ui/phone.js';
import { unfinished } from './core/sets.js';
import { bonbonSVG } from './ui/bonbon.js';
import { KitView } from './visual/kit-view.js';
import { LanesView, LANE_AHEAD } from './visual/lanes-view.js';
import { Snow } from './visual/snow.js';
import { KEY_LANES } from './input/midi-kit.js';
import * as voice from './ui/voice.js';
import { practiceLog, startPracticeClock, RESUME_MIN_BARS, fmtDuration } from './core/practice-log.js';

const $ = (id) => document.getElementById(id);
const app = $('app');

const engine = new AudioEngine();
const transport = new Transport(engine);
const sync = new SongSync(transport, engine, {
  host: $('songYT'), note: $('songNote'),
  offset: $('songOffset'), earlier: $('songEarlier'), later: $('songLater'), rate: $('songRate'),
});
const drums = new AppDrums({ engine, sync, buttons: [$('drumsBtn'), $('setDrums')], unmuteAll: () => mixer.setAllMuted(false) });
let kitLoaded;
const kitReady = new Promise((ok) => (kitLoaded = ok));
const preview = new CardPreview(engine, kitReady, drums);
let repo = null;
let current = null;
let renderer = null;
let mixer = null;
let kit = null;
let lanes = null;
let ekit = null; // an electronic kit over MIDI, and the scoring of its hits (ui/kit-panel.js)
let tips = null; // tooltips on the bar's icon buttons (ui/tips.js)
let barHelp = null; // the bar's one-time help overlay
let follow = null; // keeps the bar playing in view (ui/score-follow.js)
let visualsDirty = true;
let play = null; // Drum Hero's game screen (ui/play-mode.js)
let recorder = null; // Record take: the mic, while you play your kit (ui/recorder.js)
let takePlayer = null; // a recorded take's playback screen (ui/take-player.js)
let songPop = null; // a song's card over Drum Hero's list (ui/song-pop.js)
let pendingPop = null; // a #/play/<id> link opened from outside: shown as the card
let onboarding = null; // the first-run welcome, overview and Try it (ui/onboarding.js)
let phone = null; // the phone's own screens: welcome, pattern sets, a song's screen (ui/phone.js)
let withSong = null; // the id of a song to open with its recording (the song's screen on a phone)
let clock = null; // practice time, plays and where you left off (core/practice-log.js)
const hiddenPatterns = []; // made in memory (onboarding's Try it): openable, never listed
let section = 'home'; // the library page last shown
let navList = null; // { title, ids, chapter }: the sections previous / next and the sidebar walk through
let chapterId = null; // the chapter overview on show
// Where the user last was (chapter id, section number). Backing out of a section marks
// it on the chapter overview, and backing out of a chapter marks it on the Course page.
let recent = { chapter: null, section: null };
let recentMark = null; // what the library page on show marks: { chapter } or { section }
// What the stage shows: any of the score, the kit and the falling notes, each switched on
// and off. Stored in the order they were turned on; a phone or tablet shows two at most
// (turning on a third turns off the oldest).
const VIEW_PARTS = ['score', 'kit', 'lanes'];
const OLD_VIEWS = { score: ['score'], 'score-kit': ['score', 'kit'], 'lanes-kit': ['lanes', 'kit'] }; // the old single choice
const VIEW_CYCLE = [['score'], ['score', 'kit'], ['lanes', 'kit'], ['score', 'kit', 'lanes']]; // the V key
const fewViews = matchMedia('(pointer: coarse), (max-width: 900px)');
// Bonbon never talks over the music: quiet while anything plays, and hushed when it starts.
voice.setBusy(() => isPlaying() || phone?.playing || play?.state === 'running');
transport.addEventListener('start', () => voice.cancel());
sync.addEventListener('state', () => { if (sync.isPlaying()) voice.cancel(); });
if (!voice.canSpeak) $('setVoice').hidden = true;
window.pocket = { engine, transport, sync, preview, drums, get renderer() { return renderer; }, get ekit() { return ekit; }, get phone() { return phone; } }; // handy for debugging in the console

// ---------------- Boot ----------------
async function boot() {
  repo = await loadRepository();
  renderer = new NotationRenderer($('sheet'), repo.drumMap, { onMeasureTap, onMeasureDoubleTap, onMeasureDrag });
  follow = new ScoreFollow($('sheetWrap'), { rows: scoreRows, button: $('followBtn'), overlays: () => [$('loopHint'), $('songNote')] });
  follow.onResume = () => { const i = playingBar(); if (i != null) followBar(i, { reveal: true }); };
  kit = new KitView($('kitWrap'), repo.drumMap);
  lanes = new LanesView($('lanes'), repo.drumMap);
  ekit = new KitPanel({
    engine, transport, sync, drumMap: repo.drumMap,
    renderer: () => renderer, current: () => current, lanesDirty: () => (visualsDirty = true),
    open: () => openPanel('kitPanel'), close: () => closePanel('kitPanel'),
    calibrate: () => startCalibration(),
  });
  // Keyboard as a kit: show each lane's key on the falling bars.
  const showKeys = () => { lanes.setKeys(ekit.midi.keys ? KEY_LANES : null); visualsDirty = true; };
  ekit.midi.addEventListener('status', showKeys);
  showKeys();
  play = new PlayMode({
    app, transport, sync, ekit, drums,
    isPlaying: () => (sync.active ? sync.isPlaying() : transport.playing),
    restoreView: () => applyViews(),
    restoreTempo: () => { if (current?.model) setTempo(store.get('tempos')[current.id] ?? current.model.tempo.bpm, false); },
    choose: () => goUp(),
    practise: (p, start, end) => { pendingLoop = { id: p.id, start, end }; navigate(`#/p/${encodeURIComponent(p.id)}`); },
    calibrate: () => startCalibration(),
    showScore: () => requestAnimationFrame(() => { drawScore(); renderer.setLoop(transport.loop); }),
    learn: (p) => startLearning(p, '#/play'),
    learnSpot: (p, spots, run) => startLearning(p, `#/play/${encodeURIComponent(p.id)}`, spots, run),
    kitChanged: () => { if (app.dataset.screen === 'library' && section === 'play') renderResults(false); },
  });
  songPop = new SongPop({
    sync, ekit,
    play: (p) => { play.autostart = true; navigate(`#/play/${encodeURIComponent(p.id)}`); },
    learn: (p) => startLearning(p, '#/play'),
  });
  mixer = new MixerPanel(engine, { panel: $('mixer'), rows: $('mixRows'), resetBtn: $('mixReset'), muteAllBtn: $('mixMuteAll'), openBtn: $('mixBtn') });
  $('sideFoot').innerHTML = 'Drum samples: <a href="https://github.com/sfzinstruments/karoryfer.big-rusty-drums" target="_blank" rel="noopener">Big Rusty Drums</a> by Karoryfer (CC0)';
  recorder = new RecorderPanel({ btn: $('recBtn'), panel: $('takes'), note: $('recNote'), hooks: {
    getPiece: () => current && { id: current.id, title: current.title, bpm: Math.round(transport.bpm * 1000) / 1000,
      source: sync.active ? 'song' : 'app', rate: sync.active ? sync.rate : 1 },
    getTick: () => (transport.playing ? transport.position().tick : null),
    isPlaying: () => isPlaying(),
    startPlayback: () => { if (!isPlaying()) togglePlay(); },
    stopPlayback: () => pauseEverything(false),
    canRecord: () => (!engine.ready ? 'The drums are still loading. Try again in a moment.'
      : sync.active && !sync.ready ? 'The song is still loading. Try again in a moment.' : ''),
    unlock: () => engine.unlock().catch(() => {}),
    micChanging: () => engine.expectRouteChange(),
    audioContext: () => engine.ensureContext(),
    openTake: (take) => takePlayer.open(take),
    live: showRecording,
  } });
  takePlayer = new TakePlayer({ hooks: { engine, sync, pause: () => { preview.stop(); pauseEverything(false); } } });
  tips = initTips();
  barHelp = new BarHelp($('transport'), $('barHelpBtn'));
  phone = new Phone({
    repo, app, engine, drums, kitReady, navigate, goUp, songCount: repo.songs.length,
    favs: favorites, toggleFav: toggleFavorite, openSong: openSongAs,
    onPlay: (p) => { voice.cancel(); markPracticed(p.id); clock?.restart(); updateWakeLock(); },
    onStop: () => updateWakeLock(),
  });
  // Turned, or resized across the line: the page on show is drawn again for the other layout.
  onPhoneChange(() => {
    phone.closeSheet();
    if (app.dataset.screen === 'library' && !play.on) route();
    else if (current) { renderHeader(current); updateCtx(); }
  });
  bindUI();
  bindLibrary();
  bindParts();
  bindProgress();
  applySettings();
  applyViews();
  fewViews.addEventListener('change', () => { if (!play.on) applyViews(); });
  seedHistory();
  window.addEventListener('hashchange', route);
  document.addEventListener('click', onLinkClick);
  route();
  loadKit();
  document.documentElement.classList.toggle('no-kit', !ekit.supported); // nothing to connect: the hints about it go (css/phone.css)
  onboarding = new Onboarding({
    repo, ekit, engine, transport, sync, kitReady, play, lanes, navigate,
    redraw: () => (visualsDirty = true),
    makeEntry: makeHidden,
    phone,
  });
  const firstRun = onboarding.maybeStart();
  clock = startPracticeClock(practiceNow);
  ekit.midi.addEventListener('hit', () => clock.touched());
  transport.addEventListener('start', () => clock.restart());
  transport.addEventListener('ended', () => { if (current) practiceLog.setBar(current.id, null); songEnded(); });
  transport.addEventListener('state', () => { // paused: the exact bar, not the last tick's
    if (transport.playing || !current) return;
    const bar = resumeBar(current, transport.pausedPos);
    if (bar !== undefined) practiceLog.setBar(current.id, bar);
  });
  if (!firstRun) setTimeout(welcomeBack, 600);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) hiddenAt = Date.now();
    else if (hiddenAt && Date.now() - hiddenAt > AWAY_MS) welcomeBack();
  });
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    // On local dev hosts the worker is opt-in (?sw) so edits show up immediately.
    const dev = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) && !/[?&]sw\b/.test(location.search);
    if (dev) navigator.serviceWorker.getRegistrations().then((rs) => rs.forEach((r) => r.unregister()));
    else navigator.serviceWorker.register('sw.js').catch(() => {});
  }
}

/** A pattern made in memory: openable, never listed or kept in history. */
function makeHidden(json) {
  const e = { ...toEntry(json, repo.drumMap, {}), hidden: true };
  hiddenPatterns.push(e);
  return e;
}

/** Calibrate timing on falling notes (calibrate.js); Done goes back to where it was opened. */
function startCalibration() {
  closePanels();
  if (!hiddenPatterns.some((x) => x.id === CAL_PATTERN.id)) makeHidden(CAL_PATTERN);
  const back = !location.hash || location.hash.includes(CAL_PATTERN.id) ? '#/play' : location.hash;
  if (play.on) play.exit();
  play.guide = new Calibrate({ ekit, transport, lanes, play, navigate, redraw: () => (visualsDirty = true) }, back);
  navigate(`#/play/${CAL_PATTERN.id}`);
}

/**
 * The coach (#/learn/<id>): on a full song the whole-song plan (learn-mode.js), on any other
 * lesson the lesson plan, and with `spots` (from Drum Hero's results) just those bars
 * (learn-entries.js). Leaving it goes back to `back`.
 */
function startLearning(p, back, spots = null, run = null) {
  coachSays().hide(); // a hint pointing at the way in
  if (play.on) play.exit();
  play.guide = coachFor(p, back, spots, run);
  const hash = `#/learn/${encodeURIComponent(p.id)}`;
  if (location.hash === hash) route(); else navigate(hash);
}
const isSong = (p) => p.songRef?.full === p;
/** Course lessons (and the full songs) have a coach; a deep link to anything else goes to Songs. */
const coachable = (p) => !!p?.model && (isSong(p) || (!!p.chapterRef && !p.mine));
function coachFor(p, back, spots = null, run = null) {
  const d = {
    ekit, transport, sync, drums, play, drumMap: repo.drumMap,
    navigate: (h) => { if (/^#\/play\//.test(h)) play.showKept = true; leaveTo(h); }, // Drum Hero's results, as they were
    learn: (x, b) => startLearning(x, b),
    hero: (x) => d.navigate(`#/play/${encodeURIComponent(x.id)}`),
    replay: (x) => { play.autostart = true; leaveTo(`#/play/${encodeURIComponent(x.id)}`); },
    nextLesson,
  };
  if (spots?.length) return new LearnSpot(d, p, back, spots, run || { speed: 1 });
  return isSong(p) ? new LearnSong(d, p, back) : new LearnLesson(d, p, back);
}
/** The lesson after p in the course: the next in its chapter, else the first of the next chapter. */
function nextLesson(p) {
  const c = p?.chapterRef;
  if (!c || p.mine) return null;
  const list = c.patterns;
  const n = list[list.indexOf(p) + 1] || repo.chapters[repo.chapters.indexOf(c) + 1]?.patterns[0];
  return n?.model ? n : null;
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
const findPattern = (id) => allPatterns().find((x) => x.id === id) || hiddenPatterns.find((x) => x.id === id);
const catTitle = (id) => repo.categories.find((c) => c.id === id)?.title || '';
const favorites = () => new Set(store.get('favorites') || []);
const practiced = () => store.get('practiced') || {};
const viewCtx = () => ({
  phone: onPhone() && phone ? { sets: () => phone.setCards(), choice, pig: `<span class="ph-pig" style="--w:44px">${bonbonSVG('hello', {})}</span>` } : null,
  favs: favorites(), practiced: practiced(), catTitle, playBest: store.get('playBest') || {}, playRecent: store.get('playRecent') || {},
  kit: { supported: !!ekit?.supported, connected: !!ekit?.midi.connected, name: ekit?.midi.names.join(', ') || '' },
});

// "Practise these bars" on a Play result opens the lesson looping them.
let pendingLoop = null;
function applyPendingLoop(p) {
  if (pendingLoop?.id !== p.id || !p.model) return;
  const { start, end } = pendingLoop;
  pendingLoop = null;
  store.set('loop', true);
  transport.setLoop({ enabled: true, start, end });
  updateLoopUI();
  followBar(start, { reveal: true });
}

function toggleFavorite(id) {
  const f = favorites();
  if (f.has(id)) f.delete(id); else f.add(id);
  store.set('favorites', [...f]);
}

/** Recently practiced: a lesson counts once playback starts. Keeps the 60 most recent. */
function markPracticed(id) {
  if (!id || hiddenPatterns.some((x) => x.id === id)) return;
  const all = { ...practiced(), [id]: Date.now() };
  store.set('practiced', Object.fromEntries(Object.entries(all).sort((a, b) => b[1] - a[1]).slice(0, 60)));
}

// ---------------- History ----------------
// The pages form a tree: the top-level pages (Home, Patterns, Songs, Course, My Scores)
// are siblings; a chapter's overview sits under Course; a lesson under its chapter's
// overview (an imported score under My Scores). Back (the in-app button, the browser's
// back, the iPhone swipe) goes up the tree:
// - going down (Course → chapter, chapter → lesson) adds a history entry;
// - moving sideways (previous / next lesson, a sidebar lesson, a lesson's full score,
//   another top-level page, the next chapter) replaces the current entry;
// - the in-app Back steps back in history when the entry behind is the parent, else it
//   replaces the current entry with the parent.
// Each entry's state is { pocket, key, prev }: prev is the address of the entry behind it
// (null when there is none of ours), key names it for the scroll position kept below.
// Phones have three more pages in between: the sets (and a set), a song's screen, and the long list of patterns.
const SETS_AT = /^#\/sets(\/|$)/, SONG_AT = /^#\/song\/(.+)$/, ALL_AT = /^#\/patterns\/all$/;
const LEVEL = (h) => (/^#\/(p|play|sets)\//.test(h) ? 2 : /^#\/(c|song)\//.test(h) || SETS_AT.test(h) || ALL_AT.test(h) ? 1 : 0);
const normHash = (h) => (!h || h === '#' ? '#/' : h);
const chapterOf = (h) => /^#\/c\/([^/]+)/.exec(h)?.[1] ?? null;
// The same page, give or take the section a chapter's overview opens at.
const samePage = (a, b) => !!a && !!b && (normHash(a) === normHash(b) || (chapterOf(a) !== null && chapterOf(a) === chapterOf(b)));
function parentOf(h) {
  h = normHash(h);
  if (/^#\/play\//.test(h)) return '#/play';
  if (/^#\/sets\//.test(h)) return '#/sets';
  if (SETS_AT.test(h) || ALL_AT.test(h)) return '#/patterns';
  if (SONG_AT.test(h)) return '#/songs';
  const m = /^#\/p\/(.+)$/.exec(h);
  if (m) { const p = findPattern(decodeURIComponent(m[1])); return p ? overviewHref(p) : '#/'; }
  return LEVEL(h) === 1 ? '#/course' : null;
}
// Where Back goes from the page on show: a lesson opened from a top-level page (Patterns,
// Songs, Home, My Scores) goes back to that page; otherwise up to its parent.
function upOf(h, prev = history.state?.prev) {
  const lv = LEVEL(normHash(h)), was = prev && normHash(prev);
  if (was && lv === 2 && (LEVEL(was) === 0 || SETS_AT.test(was) || SONG_AT.test(was) || ALL_AT.test(was))) return was;
  if (was && lv === 1 && LEVEL(was) === 0 && (SETS_AT.test(h) || SONG_AT.test(h))) return was; // opened from Home, Patterns or Songs
  return parentOf(h);
}
const newKey = () => Math.random().toString(36).slice(2, 10);
const entry = (prev) => ({ pocket: 1, key: newKey(), prev: prev ?? null });
const scrollByKey = new Map(); // the library's scroll position per history entry
let entryKey = null; // the entry on show
let lastHash = null; // its address
let pendingHash = null; // where to go once a history.back() lands (see goBeside)
let restoreScroll = null; // coming back to an entry: the library scroll position it had

function pushTo(h) {
  if (normHash(h) === normHash(location.hash)) return;
  history.pushState(entry(normHash(location.hash)), '', h);
  route();
}
function replaceTo(h) {
  history.replaceState(entry(history.state?.prev), '', h);
  route();
}
/** Up to the parent page: back in history when the entry behind is the parent, else in place. */
function goUp() {
  const parent = upOf(location.hash);
  if (!parent) return;
  if (samePage(history.state?.prev, parent)) history.back();
  else replaceTo(parent);
}
/** To a page beside the parent (a lesson's Next chapter): back to the parent's place, then replace it. */
function goBeside(h) {
  if (samePage(history.state?.prev, parentOf(location.hash))) { pendingHash = h; history.back(); }
  else replaceTo(h);
}
/** Out of the coach (or another mode) to where it was opened from: back in history when that's the entry behind. */
function leaveTo(h) {
  const prev = history.state?.prev;
  if (samePage(prev, h)) history.back();
  else if (prev && LEVEL(prev) === 2 && LEVEL(h) === 2) { pendingHash = h; history.back(); } // the next lesson takes the old one's place
  else navigate(h);
}
/** How an in-app link moves through the tree (see above). */
function navigate(h) {
  const from = normHash(location.hash);
  if (normHash(h) === from) return;
  const a = LEVEL(from), b = LEVEL(h);
  if (b > a) pushTo(h);
  else if (b === a) replaceTo(h);
  else if (samePage(h, upOf(from)) && samePage(history.state?.prev, h)) history.back();
  else pushTo(h);
}

// A direct link (#/p/…, #/c/… opened fresh, or a share page) has nothing of ours behind it:
// put its parents behind it so Back stays in the app. A reload keeps its entries' state.
function seedHistory() {
  if (history.state?.pocket) return;
  const h = normHash(location.hash);
  const chain = [];
  for (let p = parentOf(h); p; p = parentOf(p)) chain.unshift(p);
  if (!chain.length) return;
  history.replaceState(entry(null), '', chain[0]);
  for (let i = 1; i < chain.length; i++) history.pushState(entry(chain[i - 1]), '', chain[i]);
  history.pushState(entry(chain.at(-1)), '', h);
}

// In-app links go through navigate() instead of adding an entry each.
function onLinkClick(e) {
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest?.('a[href^="#/"]');
  if (!a || a.target) return;
  e.preventDefault();
  if (a.id === 'backBtn' || a.id === 'libBack') goUp();
  // On a phone a song's card asks how to play it first.
  else if (onPhone() && a.matches('.card.is-song') && isSong(findPattern(a.dataset.open) || {})) navigate(`#/song/${encodeURIComponent(a.dataset.open)}`);
  else navigate(a.getAttribute('href'));
}

// ---------------- Routing ----------------
// #/ home · #/patterns · #/songs · #/course · #/c/<chapter id>[/<section>] · #/mine · #/p/<id>
function route() {
  // An address typed or followed outside the app: a new entry after the one on show.
  if (!history.state?.pocket) history.replaceState(entry(lastHash), '');
  if (entryKey && app.dataset.screen === 'library') scrollByKey.set(entryKey, $('libScroll').scrollTop);
  if (pendingHash) { // goBeside's history.back() has landed on the parent
    const h = pendingHash;
    pendingHash = null;
    entryKey = history.state.key;
    return replaceTo(h);
  }
  entryKey = history.state.key;
  lastHash = normHash(location.hash);
  restoreScroll = scrollByKey.get(entryKey) ?? null;
  preview.stop(); // opening a pattern or re-showing the library ends any card preview
  closeDrawer();
  const h = location.hash;
  // The coach's note: the way back from a lesson it sent the player to, or a parked step on a song's page.
  coachNote(h, navigate, (id) => findPattern(id)?.songRef?.full?.id || null);
  const pm = /^#\/(play|learn)\/(.+)$/.exec(h);
  const pp = pm && findPattern(decodeURIComponent(pm[2]));
  const coach = pm?.[1] === 'learn';
  if (!pp) play.showKept = false; // only for the way back into Drum Hero
  if (play.on && (!pp || pp !== play.p || coach !== !!play.guide?.coach)) play.exit();
  songPop?.close();
  phone?.close();
  // The coach, its own mode: a link straight to it (or a reload) starts it, and leaving goes to the lesson.
  if (coach && pp?.model && !(play.guide?.coach && play.guide.p === pp)) {
    if (!coachable(pp)) return replaceTo('#/songs');
    play.guide = coachFor(pp, `#/p/${encodeURIComponent(pp.id)}`);
  }
  if (!coach && play.guide?.coach) play.guide = null; // Drum Hero's own link: no coach
  // A link to a song in Drum Hero shows its card over the list; Play (or a guide) opens the game.
  if (pp?.model && !coach && !play.on && !play.guide && !play.autostart && !play.showKept) { pendingPop = pp; return replaceTo('#/play'); }
  if (pp?.model) { openPattern(pp); play.enter(pp); return; }
  const m = /^#\/p\/(.+)$/.exec(h);
  if (m) {
    const p = findPattern(decodeURIComponent(m[1]));
    if (p) { openPattern(p); applyPendingLoop(p); return; }
  }
  // The phone's own pages, over the library. Anywhere else the same thing in the usual place.
  if (SETS_AT.test(h)) {
    if (!onPhone()) return replaceTo('#/patterns');
    showLibrary('patterns');
    const id = /^#\/sets\/(.+)$/.exec(h)?.[1];
    if (id && phone.showDeck(id)) return;
    phone.showSets();
    return;
  }
  const sm = SONG_AT.exec(h);
  if (sm) {
    const p = findPattern(decodeURIComponent(sm[1]));
    if (!p?.model || !isSong(p)) return replaceTo('#/songs');
    if (!onPhone()) return replaceTo(`#/p/${encodeURIComponent(p.id)}`);
    showLibrary('songs');
    phone.showSong(p);
    return;
  }
  const c = /^#\/c\/([^/]+)(?:\/(\d+))?$/.exec(h); // #/c/<chapter id>[/<section number>]
  if (c) {
    const ch = repo.chapters.find((x) => x.id === decodeURIComponent(c[1]));
    if (ch) return showLibrary('chapter', ch, c[2]);
  }
  // Old links: #/paths was the Course page and #/paths/<chapter id> a chapter's overview.
  const old = /^#\/paths(?:\/(.+))?$/.exec(h);
  if (old) {
    const ch = old[1] && repo.chapters.find((x) => x.id === decodeURIComponent(old[1]));
    replaceTo(ch ? `#/c/${encodeURIComponent(ch.id)}` : '#/course');
    return;
  }
  const s = /^#\/(patterns|songs|course|mine|play)(?:\/.*)?$/.exec(h);
  showLibrary(s ? s[1] : 'home');
  if (pendingPop && s?.[1] === 'play') songPop.show(pendingPop);
  pendingPop = null;
}

function showLibrary(sec, chapter = null, secNo = null) {
  preview.stop();
  sync.disable();
  transport.stop();
  closeMixer();
  closePanels();
  setFocus(false);
  app.dataset.screen = 'library';
  const id = chapter?.id || null;
  const sets = sec === 'patterns' && onPhone() && !allPatternsShown(); // a phone's four sets: nothing to search yet
  const tools = sets ? 'sets' : sec;
  const changed = sec !== section || id !== chapterId || $('libTools').dataset.for !== tools;
  section = sec;
  chapterId = id;
  current = null;
  recentMark = sec === 'course' && recent.chapter ? { chapter: recent.chapter }
    : chapter && recent.chapter === id && recent.section ? { section: recent.section } : null;
  if (chapter) recent = { chapter: id, section: secNo ? Number(secNo) : recent.chapter === id ? recent.section : null };
  renderNavs();
  const meta = chapter ? { title: `Ch. ${chapter.number} ${chapter.title}` } : SECTIONS.find((x) => x.id === sec);
  $('libTitle').textContent = meta.title;
  const listed = sec === 'patterns' && onPhone() && !sets;
  $('libBack').hidden = !chapter && !listed;
  $('libBack').href = listed ? '#/patterns' : '#/course';
  $('libBack').title = listed ? 'Back to the sets' : 'Back to the course';
  $('libBack').setAttribute('aria-label', $('libBack').title);
  document.title = sec === 'home' ? 'Pocket — Drum Practice' : `${chapter ? chapter.title : meta.title} — Pocket`;
  if (changed) {
    $('libTools').innerHTML = chapter || sets ? '' : toolsHTML(sec, libState(sec), repo);
    $('libTools').dataset.for = tools;
    $('libTools').hidden = !$('libTools').innerHTML;
    $('libScroll').scrollTop = 0;
  }
  // Coming back to a page puts it back where it was; otherwise it shows where the user came from.
  const back = restoreScroll;
  restoreScroll = null;
  renderResults(back === null);
  if (back !== null) $('libScroll').scrollTop = back;
  // #/c/<chapter>/<n> opens the overview at that section (also where Back returns to).
  else if (chapter && secNo) requestAnimationFrame(() => document.getElementById(`sec-${secNo}`)?.scrollIntoView({ block: 'start' }));
}

const qs = {}; // search text per page (not persisted)
const allPatternsShown = () => ALL_AT.test(normHash(location.hash));
function libState(sec) {
  if (sec === 'patterns' && onPhone() && !allPatternsShown()) return {}; // the sets: no filter shown, so none applied
  return { ...((store.get('lib') || {})[sec] || {}), q: qs[sec] || '', all: allPatternsShown() };
}
function setLibState(sec, patch) {
  if ('q' in patch) { qs[sec] = patch.q; delete patch.q; }
  if (Object.keys(patch).length) {
    const lib = { ...(store.get('lib') || {}) };
    lib[sec] = { ...(lib[sec] || {}), ...patch };
    store.set('lib', lib);
  }
}

function renderResults(reveal = true) {
  if (section === 'chapter') {
    const c = repo.chapters.find((x) => x.id === chapterId);
    renderChapter($('grid'), c, repo, viewCtx());
  } else renderPage($('grid'), section, libState(section), repo, viewCtx());
  markRecent(reveal);
}

/** Marks where the user just came from (see `recent`) and, if `reveal`, brings it into view when off-screen. */
function markRecent(reveal = true) {
  const grid = $('grid');
  let els = [];
  if (recentMark?.section && section === 'chapter') els = [document.getElementById(`sec-${recentMark.section}`)];
  else if (recentMark?.chapter && section === 'course') {
    const id = CSS.escape(recentMark.chapter);
    els = [grid.querySelector(`#chapter-${id} > .g-head`)];
  }
  els = els.filter(Boolean);
  els.forEach((el) => el.classList.add('is-recent'));
  const first = els[0];
  if (!first || !reveal) return;
  requestAnimationFrame(() => {
    const box = $('libScroll').getBoundingClientRect(), r = first.getBoundingClientRect();
    if (r.bottom <= box.top || r.top >= box.bottom) first.scrollIntoView({ block: section === 'chapter' ? 'start' : 'nearest' });
  });
}

function renderNavs() {
  const at = section === 'chapter' ? 'course' : section;
  renderTabs($('tabbar'), at);
  renderNav($('nav'), current ? null : section === 'chapter' ? 'course' : section, {
    patterns: repo.patterns.filter((p) => !p.song).length, songs: repo.songs.length, course: repo.chapters.length,
    mine: repo.mine.patterns.length || null,
  });
  if (current) {
    renderSideList($('sideList'), navList?.title || '', navItems(), current.id, { grouped: true });
    $('sideList').querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest' });
  } else if (section === 'chapter') {
    const c = repo.chapters.find((x) => x.id === chapterId);
    renderSideList($('sideList'), c ? `${c.number} · ${c.title}` : '', c?.patterns || [], null, { grouped: true });
  } else {
    // In the library the sidebar keeps favorites at hand.
    const favs = [...favorites()].map(findPattern).filter(Boolean);
    renderSideList($('sideList'), favs.length ? 'Favorites' : '', favs, null);
  }
}

// Previous / next walk through the sections of the pattern's chapter
// (or My Scores, for an imported score).
function contextFor(p) {
  if (p.mine) return { title: 'My Scores', ids: repo.mine.patterns.map((x) => x.id), chapter: null };
  const c = p.chapterRef;
  return c ? { title: `${c.number} · ${c.title}`, ids: c.patterns.map((x) => x.id), chapter: c } : { title: '', ids: [p.id], chapter: null };
}
const navItems = () => (navList?.ids || []).map(findPattern).filter(Boolean);
const nextChapter = () => navList?.chapter && repo.chapters[repo.chapters.indexOf(navList.chapter) + 1];
const overviewHref = (p) => (p.mine ? '#/mine' : p.chapterRef ? `#/c/${encodeURIComponent(p.chapterRef.id)}/${p.sectionNo}` : '#/');

function openPattern(p) {
  const switching = current && current.id !== p.id;
  if (switching || !current) { sync.attach(p); transport.stop(); }
  current = p;
  if (p.chapterRef) recent = { chapter: p.chapterRef.id, section: p.sectionNo };
  navList = contextFor(p);
  if (!p.hidden) store.set('lastPattern', p.id);
  app.dataset.screen = 'practice';
  app.dataset.kind = p.songRef?.full === p ? 'song' : p.song ? 'lesson' : 'pattern';
  if (switching) closePanels();
  renderNavs();
  renderHeader(p);
  renderContext(p);
  renderInfo(p);
  document.title = `${p.title} — Pocket`;
  if (recorder && (switching || !recorder.piece)) recorder.show();
  updatePager();
  // Opening the lesson already open (the address read again) keeps its loop and place.
  const fresh = !p.model || transport.model !== p.model;
  if (fresh) follow.reset();

  if (!p.model) {
    drawnKey = '';
    $('sheet').innerHTML = `<div class="err">This lesson could not be loaded: ${p.error}</div>`;
    return;
  }
  if (fresh) {
    transport.setModel(p.model);
    lanes.setModel(p.model);
    ekit.setModel(p.model);
    transport.setLoop({ enabled: store.get('loop'), start: 0, end: p.model.measures.length - 1 });
  }
  visualsDirty = true;
  setTempo(store.get('tempos')[p.id] ?? p.model.tempo.bpm, false);
  renderParts(p);
  showTempoRef();
  drawScore();
  heard.clear();
  if (withSong === p.id) startWithSong(p);
  else if (fresh) resumeAt(p);
  updateLoopUI();
  updatePlayUI();
  // The first practice screen labels the bar once; the loop hint waits for the next lesson.
  // The first practice screen: the coach points at Play, Tempo and Loop (not in Drum Hero,
  // which opens the lesson first, and not over a coach line already on show).
  if (store.get('barHelpSeen')) { if (store.get('loopHintSeen')) coachLessonHint(p); else showLoopHint(); }
  else setTimeout(() => { if (!play.on && current === p && !onboarding?.c.pending) firstPlaySpots($('transport')); }, 300);
}

// Previous / Next in the header: a matched pair whose tooltips name where they go. On a
// chapter's last section, Next becomes Next chapter (gold: the chapter is finished).
function setPager(btn, label, key) {
  btn.setAttribute('aria-label', label);
  btn.title = `${label} (${key})`;
}
function updatePager() {
  const list = navItems();
  const idx = list.indexOf(current);
  const prev = idx > 0 ? list[idx - 1] : null;
  const next = idx >= 0 && idx < list.length - 1 ? list[idx + 1] : null;
  const nc = idx >= 0 && idx === list.length - 1 ? nextChapter() : null;
  $('prevBtn').disabled = !prev;
  $('nextBtn').disabled = !next && !nc;
  $('nextBtn').classList.toggle('to-chapter', !!nc);
  $('nextLabel').textContent = nc ? 'Next chapter' : 'Next';
  setPager($('prevBtn'), prev ? `Previous: ${prev.title}` : 'Previous', '←');
  setPager($('nextBtn'), nc ? `Next chapter: ${nc.number} · ${nc.title}` : next ? `Next: ${next.title}` : 'Next', '→');
}

function renderHeader(p) {
  // "Yellow · Verse Groove": on a phone the song's name goes in the small line and the lesson's name gets the title.
  const song = p.songRef?.title, inSong = song && p.title.startsWith(`${song} · `);
  const whole = onPhone() && isSong(p); // a phone: the song's name, and how it's being played
  $('pTitle').innerHTML = whole ? escapeHTML(song) : inSong ? `<span class="pn-song">${escapeHTML(song)} · </span>${escapeHTML(p.title.slice(song.length + 3))}` : escapeHTML(p.title);
  $('pCover').innerHTML = p.songRef ? coverHTML(p.songRef, 'sm') : ''; // songs only; patterns keep their header
  $('pCover').hidden = !p.songRef;
  // The song's own colour stands in for the gold (css/app.css); without one, everything stays gold.
  const color = p.songRef?.color;
  app.classList.toggle('has-song', !!color);
  if (color) { app.style.setProperty('--song-d', color[0]); app.style.setProperty('--song-l', color[1]); }
  app.toggleAttribute('data-cover', !!p.songRef?.cover);
  const where = p.mine ? 'My score' : p.chapterRef ? `${numText(p)} · ${p.song ? p.chapterRef.title : p.sectionRef.title}` : '';
  const mode = whole ? `<span class="pm-mode">${sync.active ? 'With the recording' : 'The app’s drums'}</span>` : '';
  $('pMeta').innerHTML = `${mode}${inSong && !whole ? `<span class="pm-song">${escapeHTML(song)}</span>` : ''}<span class="pm-txt">${escapeHTML(where)}</span>${diffHTML(p.difficulty)}`;
  const back = $('backBtn');
  const up = upOf(location.hash);
  back.href = up;
  const top = LEVEL(up) === 0 && SECTIONS.find((x) => up === (x.id === 'home' ? '#/' : `#/${x.id}`));
  const label = top ? `Back to ${top.title}` : p.mine ? 'Back to My Scores' : 'Chapter overview';
  back.setAttribute('aria-label', label);
  back.title = label;
  updateFavBtn();
}

// Lesson info: the pattern's teaching note and the lines it was written from
// (data/lesson-notes.json), or the score's own description when it has no note.
const INFO_LINES = [['new', 'What you play'], ['tip', 'Tip'], ['ready', 'Ready when']];
function renderInfo(p) {
  const where = p.chapterRef ? `${numText(p)} · ${p.song ? p.chapterRef.title : p.sectionRef.title}` : '';
  const text = p.note || p.description || '';
  const lines = INFO_LINES.filter(([k]) => p.brief?.[k]);
  $('infoBody').innerHTML = `<p class="info-where"><span>${escapeHTML(where)}</span>${diffHTML(p.difficulty)}</p>` // on a phone the header has no room for these
    + (text ? `<p class="info-note">${escapeHTML(text)}</p>` : '')
    + (lines.length ? `<dl class="info-list">${lines.map(([k, label]) => `<div><dt>${label}</dt><dd>${escapeHTML(p.brief[k])}</dd></div>`).join('')}</dl>` : '');
  $('infoBtn').hidden = !text && !lines.length;
  if ($('infoBtn').hidden) closeInfo();
}

function updateFavBtn() {
  if (!current) return;
  const on = favorites().has(current.id);
  $('favBtn').setAttribute('aria-pressed', String(on));
  $('favBtn').setAttribute('aria-label', on ? 'Remove from favorites' : 'Add to favorites');
  $('favBtn').title = on ? 'Remove from favorites' : 'Add to favorites';
}

// ---------------- Sharing a song ----------------
// A song's link is its page in share/ (made by tools/share-cards.mjs), not the app's
// own #/p/... address: Messenger and the like only show a preview with the song's
// title and picture for a page of its own. Links always point at the published app
// (og:url in index.html), so a link shared from a local copy still works.
const SITE = document.querySelector('meta[property="og:url"]')?.content || location.href.replace(/[#?].*$/, '');

function shareURL(p) {
  const full = p?.songRef?.full;
  return full ? new URL(`share/${full.id.replace(/-full$/, '')}.html`, SITE).href : null;
}

async function shareSong(p) {
  const url = shareURL(p);
  if (!url) return;
  const title = `Practice ${p.songRef.title} with me on Pocket`;
  if (navigator.share) {
    try { await navigator.share({ title, text: title, url }); return; }
    catch (e) { if (e.name === 'AbortError') return; } // closed the share sheet; else fall back to copying
  }
  try {
    await navigator.clipboard.writeText(url);
    toast('Link copied');
  } catch {
    window.prompt('Copy this link', url);
  }
}

function toast(text) {
  let t = $('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.className = 'toast';
    t.setAttribute('role', 'status');
    document.body.append(t);
  }
  t.textContent = text;
  t.classList.add('show');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.remove('show'), 1800);
}

// The slim strip under the header appears only when there is something to play from it:
// a song's parts (Intro, Verse…) and Play with song. Song links live in Settings.
function renderContext(p) {
  const full = p.songRef?.full;
  const fl = $('fullScoreLink');
  fl.hidden = !full || full === p;
  if (full) fl.href = `#/p/${encodeURIComponent(full.id)}`;
  const share = shareURL(p);
  $('shareBtn').hidden = !share;
  const link = $('songLink');
  link.hidden = !p.song;
  if (p.song) { link.href = p.song.video; link.title = `Watch ${p.song.title} on YouTube`; }
  const sb = $('songPlayBtn');
  sb.hidden = !sync.available(p);
  sb.setAttribute('aria-pressed', String(sync.active));
  sb.onclick = () => {
    if (sync.active) {
      sync.disable();
      setTempo(store.get('tempos')[p.id] ?? p.model.tempo.bpm, false);
    } else {
      sync.enable(); // at this lesson's saved song speed
      showTempo(transport.bpm);
    }
    sb.setAttribute('aria-pressed', String(sync.active));
    requestAnimationFrame(drawScore);
  };
  // The coach: on a song's own score, the whole song; on any other course lesson, that lesson
  // (it offers the whole song from there). Leaving it comes back here.
  const cb = $('coachBtn');
  const target = coachable(p) ? p : full?.model ? full : null;
  cb.hidden = !target;
  cb.title = target === p && !isSong(p) ? 'The coach teaches you this lesson: listen, play it slowly, then speed it up' : 'The coach takes you through the whole song a piece at a time';
  cb.onclick = () => startLearning(target, `#/p/${encodeURIComponent(p.id)}`);
  updateCtx();
  updateSetThis();
}
// The App drums switch is always there; on a phone it's in the three dots, so only a song's parts are left.
const updateCtx = () => { $('ctx').hidden = !current?.model || (onPhone() && !parts.length); };

// The score is drawn again only when its width or what it shows changes (not when only
// its height does, as when Safari's toolbar comes and goes). A redraw keeps the loop and
// the reader's place: the bar at the top of the view stays there.
let drawnKey = '';
function drawScore() {
  if (!current?.model || !$('sheetWrap').offsetParent) return;
  const wrap = $('sheetWrap');
  // A lesson of a line or two grows to the height there is (not beside the coach, whose card
  // changes height as she talks). In steps, so a few pixels more or less don't redraw it.
  const fill = app.classList.contains('in-coach') ? 0 : Math.floor((wrap.clientHeight - 8) / 24) * 24;
  const opts = { counting: store.get('counting'), sticking: store.get('sticking'), size: store.get('notationSize') };
  const short = renderer.model !== current.model || renderer.short; // a long score doesn't care about the height
  const key = JSON.stringify([current.id, wrap.clientWidth, opts, short && fill]);
  if (key === drawnKey && renderer.model === current.model && $('sheet').querySelector('svg')) {
    follow.shown(); // only its height changed, or it was hidden: never undo a page turn under way
    return;
  }
  const place = follow.saved, turning = !!follow.prog;
  follow.ignore();
  renderer.render(current.model, { ...opts, fill });
  drawnKey = JSON.stringify([current.id, wrap.clientWidth, opts, renderer.short && fill]);
  wrap.classList.toggle('is-short', renderer.short && !!fill);
  renderer.setLoop(transport.loop);
  if (!transport.playing) renderer.highlight(transport.position().tick);
  rowCache = null;
  follow.restore(place);
  // A new layout can leave the bar playing out of view, and a one-bar loop never enters another line to fix it.
  const coachLoop = app.classList.contains('in-coach') && transport.loop?.enabled;
  const at = playingBar() ?? (coachLoop ? transport.loop.start : null);
  if ((turning || transport.playing) && at != null) followBar(at, { reveal: true });
}

function step(dir) {
  if (!current) return;
  const list = navItems();
  const p = list[list.indexOf(current) + dir];
  if (p) replaceTo(`#/p/${encodeURIComponent(p.id)}`); // sideways: no new history entry
  else if (dir > 0 && list.indexOf(current) === list.length - 1) {
    const nc = nextChapter();
    if (nc) goBeside(`#/c/${encodeURIComponent(nc.id)}`); // takes the place of this chapter's overview
  }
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
  const h = `#/p/${encodeURIComponent(id)}`;
  if (current?.id === id) route(); // re-importing the open score: redraw it
  else navigate(h);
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
  if (e.target.closest('[data-kit-connect]')) { ekit.midi.connect(); return; }
  const jump = e.target.closest('[data-jump]');
  if (jump) { document.getElementById(jump.dataset.jump)?.scrollIntoView({ block: 'start', behavior: 'smooth' }); return; }
  const pop = e.target.closest('[data-song-pop]');
  if (pop && !e.metaKey && !e.ctrlKey && !e.shiftKey) {
    e.preventDefault();
    e.stopPropagation();
    const p = findPattern(pop.dataset.songPop);
    if (p?.model) songPop.show(p);
    return;
  }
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
  const toggleFav = () => { if (current) { toggleFavorite(current.id); updateFavBtn(); renderNavs(); } };
  $('favBtn').onclick = toggleFav;
  $('sizeDown').onclick = () => setNotationSize(store.get('notationSize') - 0.1);
  // From a short lesson grown to fill the screen, the next size up is above what is on screen.
  $('sizeUp').onclick = () => {
    const size = store.get('notationSize'), grown = size === 1 && renderer.model === current?.model ? renderer.grown || 1 : 1;
    setNotationSize(Math.floor(size * grown * 10 + 1e-6) / 10 + 0.1);
  };
  $('sizeVal').onclick = () => setNotationSize(1);
  $('sideClose').onclick = closeDrawer;
  $('scrim').onclick = closeDrawer;
  // Nothing plays while the app can't be seen: locked screen, home screen, another app or
  // tab, or closing. Playback pauses where it was (tap Play to carry on) and the audio
  // hardware is released; a call or another app taking the audio pauses it the same way.
  document.addEventListener('visibilitychange', () => { if (document.hidden) pauseEverything(true); updateWakeLock(); });
  window.addEventListener('pagehide', () => pauseEverything(true));
  document.addEventListener('freeze', () => pauseEverything(true));
  engine.onInterrupt = () => pauseEverything(false);
  $('importFile').onchange = (e) => { const f = e.target.files[0]; e.target.value = ''; if (f) importScore(f); };
  $('prevBtn').onclick = () => step(-1);
  $('nextBtn').onclick = () => step(1);

  $('playBtn').onclick = togglePlay;
  $('restartBtn').onclick = () => {
    if (sync.active) sync.restart();
    else transport.restart();
    renderer.highlight(null);
  };
  $('loopBtn').onclick = () => {
    const enabled = !transport.loop.enabled;
    store.set('loop', enabled);
    transport.setLoop({ enabled });
    updateLoopUI();
  };
  $('loopLabel').parentElement.addEventListener('dblclick', clearLoop);
  $('loopClear').onclick = clearLoop;
  $('loopHint').onclick = hideLoopHint;

  $('tempoDown').onclick = () => setTempo(transport.bpm - 1);
  $('tempoUp').onclick = () => setTempo(transport.bpm + 1);
  holdRepeat($('tempoDown'), () => setTempo(transport.bpm - 2));
  holdRepeat($('tempoUp'), () => setTempo(transport.bpm + 2));
  // Back to the written tempo, or with the song to the recording's own speed.
  $('tempoRef').onclick = () => { if (sync.active) sync.setRate(1); else if (current?.model) setTempo(current.model.tempo.bpm); };
  // With the song the BPM follows the recording's speeds: they are picked from the speed next to it.
  $('rateBtn').onclick = () => toggleRatePop();
  $('songRate').addEventListener('click', (e) => { if (e.target.closest('[data-rate]')) { toggleRatePop(false); $('rateBtn').focus(); } });
  document.addEventListener('pointerdown', (e) => {
    if (!$('ratePop').hidden && !e.target.closest?.('#ratePop, #rateBtn, #bpmInput')) toggleRatePop(false);
  }, true);
  const bpmIn = $('bpmInput');
  bpmIn.addEventListener('focus', () => requestAnimationFrame(() => { if (!bpmIn.readOnly) bpmIn.select(); }));
  bpmIn.addEventListener('click', () => { if (bpmIn.readOnly) toggleRatePop(); });
  bpmIn.addEventListener('input', () => { bpmIn.value = bpmIn.value.replace(/\D/g, '').slice(0, 3); });
  const commit = () => {
    const v = Number(bpmIn.value);
    if (v > 0) setTempo(v); else showTempo(transport.bpm);
  };
  bpmIn.addEventListener('change', commit);
  bpmIn.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { commit(); bpmIn.blur(); }
    else if (e.key === 'Escape') { toggleRatePop(false); showTempo(transport.bpm); bpmIn.blur(); }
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
  $('mixBtn').onclick = () => { closeSettings(); mixer.toggle(true); };
  $('mixClose').onclick = closeMixer;
  $('mixMuteAll').addEventListener('click', updateMixState);
  $('mixReset').addEventListener('click', updateMixState);
  $('focusBtn').onclick = () => setFocus(!app.classList.contains('focus'));

  document.querySelectorAll('[data-toggle]').forEach((b) => (b.onclick = () => {
    const k = b.dataset.toggle;
    store.set(k, !store.get(k));
    applySettings();
    drawScore();
  }));
  document.querySelectorAll('button[data-view]').forEach((b) => (b.onclick = () => toggleView(b.dataset.view)));
  $('setBtn').onclick = () => ($('settings').hidden ? openSettings() : closeSettings());
  // Drum Hero's own gear: the same Settings, with the run paused while they're open.
  $('playSet').onclick = () => { if (!$('settings').hidden) return closeSettings(); play.pause(); openSettings(); };
  $('setClose').onclick = closeSettings;
  $('infoBtn').onclick = () => ($('info').hidden ? openInfo() : closeInfo());
  $('infoClose').onclick = closeInfo;
  $('setScrim').onclick = closePanels;
  // A tap anywhere else closes an open panel too (the header, the sidebar), but the
  // playback controls stay usable with a panel open, and the mixer opens from Settings.
  document.addEventListener('pointerdown', (e) => {
    if ($('settings').hidden && $('info').hidden && $('kitPanel').hidden) return;
    if (e.target.closest?.('.pop-panel, #setBtn, #playSet, #infoBtn, #setScrim, .transport, .mixer')) return;
    closePanels();
  }, true);
  addEventListener('resize', () => { for (const id of ['settings', 'info', 'kitPanel']) if (!$(id).hidden) placePanel(id); });
  $('fullScoreLink').addEventListener('click', closeSettings);
  $('shareBtn').onclick = () => shareSong(current);
  $('setKit').onclick = () => $('kitBtn').click(); // the kit's own panel, which replaces Settings
  $('setReset').onclick = () => askReset(true);
  $('setSetup').onclick = () => { closeSettings(); if (play.on) play.quit(); navigate('#/'); onboarding.start(); };
  $('setTour').onclick = () => { closeSettings(); onboarding.tour(); };
  $('setResetNo').onclick = () => askReset(false);
  $('setResetYes').onclick = () => {
    pauseEverything(false);
    store.reset(PREFS);
    location.reload(); // every part starts again from the defaults
  };
  // A panel taller than the screen scrolls; a fade at its foot says there is more below.
  for (const id of ['settings', 'kitPanel']) {
    const body = $(id).querySelector('.set-body');
    body.addEventListener('scroll', () => scrollCue(id), { passive: true });
    const ro = new ResizeObserver(() => scrollCue(id));
    ro.observe(body);
    for (const c of body.children) ro.observe(c);
  }

  transport.addEventListener('state', updatePlayUI);
  transport.addEventListener('seek', updatePlayUI);
  transport.addEventListener('state', () => { if (transport.playing && current) markPracticed(current.id); });
  sync.addEventListener('state', updatePlayUI);
  let wasWith = false;
  sync.addEventListener('state', () => {
    updateSetThis();
    showTempoRef();
    if (sync.active !== wasWith && current) { wasWith = sync.active; $('songPlayBtn').setAttribute('aria-pressed', String(wasWith)); renderHeader(current); }
  });
  // The recording can't play here: on a phone Bonbon says so, and offers the app's drums.
  sync.addEventListener('problem', (e) => {
    if (!onPhone() || play.on || !current) return;
    $('songNote').hidden = true; // she says it instead
    phone.ask({
      mood: 'tough',
      html: e.detail.offline ? '<b>I can’t reach the recording.</b> It needs the internet. The app’s drums always work.' : '<b>This recording can’t be played here.</b> The app’s drums can play it for you instead.',
      buttons: [{ v: 'drums', label: 'Use the app’s drums', ic: 'pad', kind: 'b' }, { v: 'no', label: 'Not now', kind: 'txt' }],
      onPick: (v) => { if (v === 'drums' && sync.active) $('songPlayBtn').click(); },
    });
  });
  $('moreBtn').onclick = moreSheet;
  $('recSignStop').onclick = () => recorder.stop(true);
  sync.addEventListener('rate', () => showTempo(transport.bpm));
  transport.addEventListener('ended', () => renderer.highlight(null));
  // A new loop range taking over while playing is drawn when it does.
  transport.addEventListener('loop', () => { if (transport.playing) lastMeasure = -1; });

  new ResizeObserver(([e]) => {
    document.documentElement.style.setProperty('--transport-h', `${Math.round(e.target.getBoundingClientRect().height)}px`);
  }).observe($('transport'));

  let rt;
  new ResizeObserver(() => { follow.ignore(400); clearTimeout(rt); rt = setTimeout(() => { drawScore(); showCoachBars(); }, 120); }).observe($('sheetWrap'));
  new ResizeObserver(() => { visualsDirty = true; rowCache = null; }).observe($('stage'));
  transport.addEventListener('loop', () => (visualsDirty = true));
  // The bars the coach is on: marked, and while she's talking (not playing) at the top of the score.
  transport.addEventListener('loop', () => { if (app.classList.contains('in-coach')) { renderer.setLoop(transport.loop); showCoachBars(); } });
  transport.addEventListener('tempo', () => (visualsDirty = true));

  document.addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const typing = !!e.target.matches?.('input:not([type="range"]), textarea, select');
    if (app.dataset.screen === 'library') {
      if (e.key === '/' && !typing) { const s = $('libSearch'); if (s) { e.preventDefault(); s.focus(); } }
      return;
    }
    if (typing) return;
    if (play.on && e.key === 'Escape' && !$('settings').hidden) { closeSettings(); return; } // not a quit
    if (play.on) { play.key(e); return; }
    const k = e.key;
    if (k === ' ') { e.preventDefault(); togglePlay(); }
    else if (k === 'ArrowLeft') step(-1);
    else if (k === 'ArrowRight') step(1);
    else if (k === 'r' || k === 'R') $('restartBtn').click();
    else if (k === 'l' || k === 'L') $('loopBtn').click();
    else if (k === 'm' || k === 'M') $('metroBtn').click();
    else if (k === 'u' || k === 'U') drums.toggle(); // D is the snare when the keyboard is the kit
    else if ((k === 'f' || k === 'F') && !narrow()) setFocus(!app.classList.contains('focus'));
    else if (k === 'v' || k === 'V') {
      const now = shownViews().join(' ');
      const cycle = VIEW_CYCLE.filter((v) => !fewViews.matches || v.length <= 2);
      const i = cycle.findIndex((v) => VIEW_PARTS.filter((x) => v.includes(x)).join(' ') === now);
      setViews(cycle[(i + 1) % cycle.length]);
    }
    else if (k === '+' || k === '=') setTempo(transport.bpm + 1);
    else if (k === '-' || k === '_') setTempo(transport.bpm - 1);
    else if (k === 'Escape') {
      if (!$('ratePop').hidden) { toggleRatePop(false); $('rateBtn').focus(); return; }
      if (!$('settings').hidden || !$('info').hidden || !$('kitPanel').hidden || mixer.open) { closeMixer(); closePanels(); }
      else if (app.classList.contains('focus')) setFocus(false);
      closeDrawer();
    }
  });
  // Focus mode is a wide-screen feature: leaving the wide layout leaves it.
  matchMedia(NARROW).addEventListener?.('change', () => { if (narrow()) setFocus(false); });
}

const NARROW = '(max-width: 760px)';
const narrow = () => matchMedia(NARROW).matches;

// Lesson info and Settings drop from the header over the practice screen: nothing
// underneath moves, stops or scrolls. One at a time; each points at its header button.
const PANEL_BTN = { settings: 'setBtn', info: 'infoBtn', kitPanel: 'kitBtn' };
// In Drum Hero the header is hidden and Settings hangs from the game's own gear.
const panelBtn = (id) => $(id === 'settings' && play?.on ? 'playSet' : onPhone() ? 'moreBtn' : PANEL_BTN[id]); // a phone's are in the three dots
function openPanel(id) {
  closeMixer();
  for (const other of Object.keys(PANEL_BTN)) if (other !== id) closePanel(other, false);
  $(id).hidden = false;
  $('setScrim').hidden = false;
  if (panelBtn(id).id !== 'moreBtn') panelBtn(id).setAttribute('aria-expanded', 'true');
  placePanel(id);
  requestAnimationFrame(() => $(id).querySelector('.set-head .icon-btn').focus({ preventScroll: true }));
  scrollCue(id);
}

function closePanel(id, refocus = true) {
  const panel = $(id);
  if (panel.hidden) return;
  const hadFocus = panel.contains(document.activeElement);
  panel.hidden = true;
  $('setScrim').hidden = $('settings').hidden && $('info').hidden && $('kitPanel').hidden;
  if (id === 'kitPanel') ekit.cancelSetup();
  const btn = panelBtn(id);
  $(PANEL_BTN[id]).setAttribute('aria-expanded', 'false');
  if (btn.hasAttribute('aria-expanded')) btn.setAttribute('aria-expanded', 'false');
  if (refocus && hadFocus) btn.focus({ preventScroll: true });
}

// Wide screens: the info panel starts under its button. Both panels aim a small notch at
// their button, wherever the header has put it.
function placePanel(id) {
  const panel = $(id), b = panelBtn(id).getBoundingClientRect();
  if (id === 'info') {
    const x = Math.min(b.left - 8, document.documentElement.clientWidth - panel.offsetWidth - 12);
    panel.style.setProperty('--x', `${Math.max(12, Math.round(x))}px`);
  }
  const r = panel.getBoundingClientRect();
  panel.style.setProperty('--notch', `${Math.round(Math.min(r.width - 22, Math.max(22, b.left + b.width / 2 - r.left)))}px`);
}

function openSettings() {
  askReset(false);
  updateSetThis();
  $('setKitGroup').hidden = !ekit?.supported;
  $('setSetupV').textContent = LEVEL_NAMES[store.get('level')] || '';
  $('setKitV').textContent = ekit?.midi.connected ? 'Connected' : ekit?.midi.keys ? 'Keyboard' : '';
  updateMixState();
  openPanel('settings');
}

// Settings' "This song" group: shown only when it has a row for the lesson open.
function updateSetThis() {
  $('setSong').hidden = !sync.active;
  $('setThis').hidden = !current || [$('songLink'), $('fullScoreLink'), $('setSong')].every((e) => e.hidden);
}

function askReset(on) {
  $('setReset').hidden = on;
  $('setResetAsk').hidden = !on;
  if (on) { $('setResetAsk').scrollIntoView({ block: 'nearest' }); $('setResetNo').focus({ preventScroll: true }); }
}

function scrollCue(id) {
  const panel = $(id), body = panel.querySelector('.set-body, .info-body');
  if (!body) return;
  panel.classList.toggle('more', body.scrollTop + body.clientHeight < body.scrollHeight - 12);
}

function toggleRatePop(open = $('ratePop').hidden) {
  if (open && (!sync.active || $('rateBtn').disabled)) open = false;
  $('ratePop').hidden = !open;
  $('rateBtn').setAttribute('aria-expanded', String(open));
  if (open) ($('songRate').querySelector('[aria-checked="true"]') || $('songRate').querySelector('button'))?.focus();
}
const closeSettings = () => closePanel('settings');
const openInfo = () => openPanel('info');
const closeInfo = () => closePanel('info');
const closePanels = () => { closePanel('settings'); closePanel('info'); closePanel('kitPanel'); };

function updateMixState() {
  $('mixState').textContent = engine.allMuted ? 'Muted' : '';
  drums.update(); // Mute all silences them too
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
  updateMixState();
}

// ---------------- Focus mode ----------------
// Only the score (or lanes) and the essential transport: no sidebar, header, lesson
// details or secondary settings. The line playing stays at the top and the screen stays awake.
function setFocus(on) {
  if (on && narrow()) on = false;
  if (on === app.classList.contains('focus')) return;
  app.classList.toggle('focus', on);
  $('focusBtn').setAttribute('aria-pressed', String(on));
  $('focusBtn').setAttribute('aria-label', on ? 'Exit focus mode' : 'Focus mode');
  $('focusBtn').setAttribute('aria-keyshortcuts', on ? 'F Escape' : 'F');
  tips?.refresh();
  $('focusIcon').setAttribute('href', on ? '#i-focus-exit' : '#i-focus');
  closePanels();
  closeMixer();
  updateWakeLock();
  visualsDirty = true;
  lastMeasure = -1;
  if (on && current?.model) {
    // After the layout settles (the score redraws for the new width).
    setTimeout(() => followBar(playingBar() ?? barOf(transport.region().start).index, { force: true }), 260);
  }
}

let wakeLock = null;
async function updateWakeLock() {
  const want = !document.hidden && (!!phone?.playing || (app.dataset.screen === 'practice' && (app.classList.contains('focus') || (!!current && isPlaying()))));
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

// Under the BPM: the tempo written on the score (a song's "Original", as its tempo mark
// says), or with the song the recording's own tempo, which can differ by a beat or so.
// Tap to go back to it. With the song the BPM also shows the recording's speed (75% · 71 BPM).
function showTempoRef() {
  const p = current;
  if (!p?.model) return;
  const ref = $('tempoRef');
  const bpm = p.model.tempo.bpm;
  const song = sync.active;
  if (song) {
    const rec = Math.round(sync.songBpm);
    ref.textContent = `Recording ${rec}`;
    ref.title = `Back to the recording's speed (100%, ${rec} BPM)`;
    ref.classList.toggle('off', sync.rate !== 1);
  } else {
    ref.textContent = `${p.song ? 'Original' : 'Written'} ${bpm}`;
    ref.title = `Back to ${bpm} BPM`;
    ref.classList.toggle('off', Math.round(transport.bpm) !== bpm);
  }
  const rb = $('rateBtn'), pct = `${Math.round(sync.rate * 100)}%`;
  rb.hidden = !song;
  rb.textContent = pct;
  rb.disabled = sync.rates.length < 2;
  rb.setAttribute('aria-label', `Song speed ${pct}`);
  rb.title = rb.disabled ? 'Song speed (this video plays at 100% only)' : 'Song speed: 100%, 75% or 50%';
  $('bpmInput').readOnly = song;
  if (!song) toggleRatePop(false);
  // Compound meters count the dotted quarter: say so next to the tempo.
  const u = p.model.tempo.unit;
  $('bpmUnit').textContent = u === 'q' ? 'BPM' : `${u === 'q.' ? '♩.' : u === 'h' ? '𝅗𝅥' : '♪'} BPM`;
}

function applySettings() {
  const collapsed = !!store.get('sideCollapsed');
  app.classList.toggle('side-collapsed', collapsed);
  document.querySelectorAll('[data-action="side"]').forEach((b) => {
    b.setAttribute('aria-expanded', String(!collapsed));
    b.setAttribute('aria-label', collapsed ? 'Show sidebar' : 'Hide sidebar');
    b.title = collapsed ? 'Show sidebar' : 'Hide sidebar';
  });
  const size = store.get('notationSize') || 1;
  $('sizeVal').textContent = `${Math.round(size * 100)}%`;
  $('sizeDown').disabled = size <= SIZE_MIN + 1e-9;
  $('sizeUp').disabled = size >= SIZE_MAX - 1e-9;
  transport.metronome = store.get('metronome');
  transport.countInBars = store.get('countIn');
  $('metroBtn').setAttribute('aria-pressed', String(transport.metronome));
  const ci = transport.countInBars;
  $('countSeg').querySelectorAll('[data-count]').forEach((b) => b.setAttribute('aria-checked', String(Number(b.dataset.count) === ci)));
  document.querySelectorAll('[data-toggle]').forEach((b) => b.setAttribute('aria-pressed', String(!!store.get(b.dataset.toggle))));
  document.documentElement.classList.toggle('notes-colored', !!store.get('colorNotes'));
  document.documentElement.classList.toggle('paper', !!store.get('paper'));
  applyTheme();
  lanes?.setOptions({ sticking: store.get('sticking'), colored: !!store.get('colorNotes') });
  updateMixState();
  visualsDirty = true;
}

/** Dark or light, and the snow. index.html sets the same class before the first paint. */
function applyTheme() {
  const dark = store.get('dark') !== false;
  document.documentElement.classList.toggle('light', !dark);
  document.querySelector('meta[name="theme-color"]').content = dark ? '#0a0a0a' : '#ffffff';
  lanes?.readColors();
  for (const s of snow) s.set(!!store.get('snow'));
}
// Beside the falling notes no flakes fall: only the drift stays.
const snow = [
  new Snow({ flakes: $('snow'), drift: $('snowDrift'), quiet: () => $('stage').dataset.view.includes('lanes') }),
  new Snow({ flakes: $('snowLib') }),
];

function storedViews() {
  let v = store.get('views');
  if (!Array.isArray(v)) v = OLD_VIEWS[store.get('view')] || ['score'];
  v = [...new Set(v)].filter((x) => VIEW_PARTS.includes(x));
  return v.length ? v : ['score'];
}
/** On screen now: the stored ones, the two newest on a phone or tablet. */
function shownViews() {
  const v = storedViews();
  return fewViews.matches ? v.slice(-2) : v;
}
function setViews(list) {
  store.set('views', list.length ? list : ['score']);
  applyViews();
}
function toggleView(part) {
  let v = shownViews();
  if (v.includes(part)) {
    if (v.length === 1) return; // one stays on
    v = v.filter((x) => x !== part);
  } else {
    v = [...v, part];
    if (fewViews.matches && v.length > 2) v.shift();
  }
  setViews(v);
}
function applyViews() {
  if (play?.on) return; // Drum Hero shows its own
  const v = shownViews();
  $('stage').dataset.view = VIEW_PARTS.filter((x) => v.includes(x)).join(' ');
  document.querySelectorAll('button[data-view]').forEach((b) => b.setAttribute('aria-pressed', String(v.includes(b.dataset.view))));
  visualsDirty = true;
  if (v.includes('score')) requestAnimationFrame(drawScore);
}

// With the song video on, the tempo snaps to the video's playback speeds.
function setTempo(bpm, save = true) {
  if (sync.active) { showTempo(sync.tempoFor(bpm, transport.bpm)); return; }
  bpm = Math.max(30, Math.min(240, Math.round(bpm)));
  transport.setTempo(bpm);
  showTempo(bpm);
  if (save && current) {
    const t = { ...store.get('tempos') };
    if (bpm === current.model.tempo.bpm) delete t[current.id]; else t[current.id] = bpm;
    store.set('tempos', t);
  }
}

const isPlaying = () => (sync.active ? sync.isPlaying() : transport.playing);
const barCount = () => current.model.measures.length;
const barOf = (tick) => current.model.measures.find((m) => tick >= m.startTick && tick < m.startTick + m.ticks) || current.model.measures[0];

/** The loop range chosen ({ start, end } bars), or null when every bar plays. */
function selection() {
  const { start, end, enabled } = transport.loop;
  return enabled && !(start === 0 && end === barCount() - 1) ? { start, end } : null;
}

// Tapping bars. There is one loop range at a time, and a new one simply replaces it.
// Stopped: a tap on a bar outside the range selects that bar, except a bar after a
// range, which extends the range to it. Playing: a tap jumps to the nearest beat (outside
// the range, the range is cleared first). A tap inside the range moves the start (stopped)
// or jumps (playing), and waits a moment in case it is the first of a double-tap, which
// clears the range instead. Drag across bars to select a range.
let tapTimer = 0;
function onMeasureTap(i, tick) {
  hideLoopHint();
  clearTimeout(tapTimer);
  tapTimer = 0;
  const sel = selection();
  if (sel && i >= sel.start && i <= sel.end) {
    tapTimer = setTimeout(() => { tapTimer = 0; jumpTo(tick); }, DOUBLE_TAP_MS);
    return;
  }
  if (isPlaying()) { jumpTo(tick); return; }
  store.set('loop', true);
  transport.setLoop(sel && i > sel.end ? { enabled: true, end: i } : { enabled: true, start: i, end: i });
  updateLoopUI();
}

// A double-tap inside the range clears it (playback carries on). Elsewhere its first tap
// has already done what a tap does, and the second is ignored.
function onMeasureDoubleTap() {
  if (!tapTimer) return;
  clearTimeout(tapTimer);
  tapTimer = 0;
  clearLoop();
}

// Drag across bars: select that continuous range (follows the finger as it moves). While
// playing, a range away from the bar playing starts at the next bar line.
function onMeasureDrag(a, b) {
  hideLoopHint();
  clearTimeout(tapTimer);
  tapTimer = 0;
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
  follow.lastRow = -1; // a jump never turns the page by itself
  if (!isPlaying()) followBar(i, { reveal: true, force: true });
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
  $('loopClear').hidden = all;
  renderer.setLoop(transport.loop);
  markParts();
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

// Once, on a course lesson after the loop hint has had its turn: the coach points at "Learn with the coach".
function coachLessonHint(p) {
  if (store.get('coachLessonHintSeen') || !coachable(p) || isSong(p)) return;
  setTimeout(async () => {
    const b = $('coachBtn');
    if (store.get('coachLessonHintSeen') || current !== p || play.on || onboarding?.c.pending || !b.offsetParent) return;
    store.set('coachLessonHintSeen', true);
    const r = await coachSays().say({ spot: b, text: 'Want a hand with this one? I’ll play it for you first, then we take it slowly and speed it up a notch at a time.', buttons: [{ label: 'Got it', value: 'ok', primary: true }] });
    if (r !== 'cancel') coachSays().hide();
  }, 700);
}

// ---------------- Song parts ----------------
// "Full song" plays everything; each labelled part (Intro, Verse, Chorus…) is practised on its own:
// tap a part to loop it from its first bar, tap it again to go back to the full song.
let parts = [];
function partsOf(model) {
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

// Chip names: a label used more than once (two "Fill"s) is numbered in order, "Fill 1", "Fill 2".
// Only the chips change; the score keeps its own labels. A label that already ends in a number
// and still repeats gets the count in brackets ("Verse 1 (2)") so it can't read as a new number.
function chipNames(list) {
  const total = {}, seen = {};
  list.forEach((s) => (total[s.label] = (total[s.label] || 0) + 1));
  return list.map((s) => {
    if (total[s.label] < 2) return s.label;
    const n = (seen[s.label] = (seen[s.label] || 0) + 1);
    return /\d$/.test(s.label) ? `${s.label} (${n})` : `${s.label} ${n}`;
  });
}

function renderParts(p) {
  const row = $('parts');
  parts = p.model ? partsOf(p.model) : [];
  row.hidden = $('partsWrap').hidden = $('partAll').hidden = !parts.length;
  $('partAll').textContent = p.song ? 'Full song' : 'All bars'; // stands before the row, so it never scrolls away
  updateCtx();
  const names = chipNames(parts);
  const bars = (s) => (s.start === s.end ? `bar ${s.start + 1}` : `bars ${s.start + 1}–${s.end + 1}`);
  row.innerHTML = parts.map((s, k) => `<button class="chip part-chip" data-k="${k}" title="Practise ${escapeHTML(names[k])}: loop ${bars(s)}">${escapeHTML(names[k])}</button>`).join('');
  row.scrollLeft = 0;
  fadeRow(row);
  activePart = -2;
  markParts();
}

function bindParts() {
  const row = $('parts');
  $('partAll').addEventListener('click', () => { hideLoopHint(); playWhole(); });
  row.addEventListener('click', (e) => {
    const b = e.target.closest('.part-chip');
    if (!b) return;
    hideLoopHint();
    const k = Number(b.dataset.k);
    if (isLoopedPart(k)) playWhole();
    else loopPart(k);
  });
  row.addEventListener('scroll', () => fadeRow(row));
  new ResizeObserver(() => fadeRow(row)).observe(row);
  // A mouse wheel only scrolls up and down: turn it sideways over the chips when they overflow.
  row.addEventListener('wheel', (e) => {
    if (e.ctrlKey || Math.abs(e.deltaX) >= Math.abs(e.deltaY) || row.scrollWidth <= row.clientWidth) return;
    e.preventDefault();
    row.scrollLeft += e.deltaY * (e.deltaMode === 1 ? 16 : 1);
  }, { passive: false });
  // The arrows at the edges page the row along, keeping a chip of overlap.
  $('partsWrap').addEventListener('click', (e) => {
    const a = e.target.closest('.parts-arrow');
    if (a) row.scrollBy({ left: Number(a.dataset.dir) * row.clientWidth * 0.75, behavior: 'smooth' });
  });
}

// Fade (and show an arrow at) each edge the row continues past. The classes go on the wrapper too,
// which holds the arrows; the row itself carries the mask.
function fadeRow(row) {
  const l = row.scrollLeft > 2, r = row.scrollLeft + row.clientWidth < row.scrollWidth - 2;
  for (const el of [row, row.parentElement]) {
    el.classList.toggle('fade-l', l);
    el.classList.toggle('fade-r', r);
  }
}

const isLoopedPart = (k) => {
  const { start, end, enabled } = transport.loop;
  return enabled && parts[k] && start === parts[k].start && end === parts[k].end;
};

function loopPart(k) {
  const s = parts[k];
  store.set('loop', true);
  transport.setLoop({ enabled: true, start: s.start, end: s.end });
  updateLoopUI();
  jumpTo(current.model.measures[s.start].startTick);
}

function playWhole() {
  clearLoop();
  if (!isPlaying()) jumpTo(0);
}

// Mark the part that is playing (or where playback will start), and which one is looped.
let activePart = -2;
function markParts() {
  if (!parts.length || !current?.model) return; // also runs while switching patterns
  const row = $('parts');
  const pos = transport.playing ? transport.position().tick : (transport.pausedPos ?? transport.region().start);
  const bar = pos == null ? -1 : barOf(pos).index;
  const k = parts.findIndex((s) => bar >= s.start && bar <= s.end);
  const { start, end } = transport.loop;
  $('partAll').setAttribute('aria-pressed', String(start === 0 && end === barCount() - 1));
  const chips = row.querySelectorAll('.part-chip');
  chips.forEach((b, j) => b.setAttribute('aria-pressed', String(isLoopedPart(j))));
  if (k === activePart) return;
  activePart = k;
  chips.forEach((b, j) => b.classList.toggle('now', j === k));
  const b = chips[k];
  if (b && row.scrollWidth > row.clientWidth) {
    // Bring the current part into view when it sits off the row or under a faded edge; centre it.
    const rb = row.getBoundingClientRect(), bb = b.getBoundingClientRect(), edge = 36;
    const x = bb.left - rb.left; // chip's left edge within the visible row
    if (x < edge || x + bb.width > rb.width - edge) {
      const left = row.scrollLeft + x - (row.clientWidth - bb.width) / 2;
      row.scrollTo({ left: Math.max(0, left), behavior: 'smooth' });
    }
  }
}

// ---------------- Tempo display ----------------
function showTempo(bpm) {
  bpm = Math.round(bpm);
  if (document.activeElement !== $('bpmInput')) $('bpmInput').value = bpm;
  showTempoRef();
}

/** Pause the practice transport, the song video and any card preview; `release` also suspends the audio. */
function pauseEverything(release) {
  preview.stop();
  phone?.stop();
  if (sync.active) sync.pause();
  else transport.pause();
  if (release) engine.sleep();
}

const togglePlay = () => {
  preview.stop();
  if (sync.active) return sync.toggle();
  return transport.toggle();
};

function escapeHTML(t) { return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

function updatePlayUI() {
  const playing = sync.active ? sync.isPlaying() : transport.playing;
  $('playIcon').setAttribute('href', playing ? '#i-pause' : '#i-play');
  $('playBtn').setAttribute('aria-label', playing ? 'Pause' : 'Play');
  tips?.refresh();
  app.classList.toggle('playing', playing);
  follow?.setPlaying(playing);
  if (!transport.playing && current?.model) {
    $('countin').classList.remove('show');
    const pos = transport.position();
    renderer.highlight(pos.tick);
    drawProgress(pos.tick);
  }
  markParts();
  updateWakeLock();
  recorder?.playbackChanged(playing);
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
let takeShown = false; // the score is showing a recorded take's place (ui/recorder.js)
function frame() {
  requestAnimationFrame(frame);
  if (!current?.model) return;
  sync.frame();
  ekit.frame(engine.audibleTime());
  if (play.on) play.frame();
  const lead = sync.leadIn();
  drawVisuals(lead);
  const ci = $('countin');
  if (lead != null) {
    // The recording plays before the drums come in: count down to them, so it doesn't look stuck.
    ci.innerHTML = `<div>${Math.ceil(lead)}<small>Drums in</small></div>`;
    ci.classList.add('show');
    return;
  }
  const take = transport.playing ? undefined : recorder?.scoreTick();
  if (take === undefined && takeShown) {
    // The take stopped: back to where playback will start.
    takeShown = false;
    renderer.highlight(transport.position().tick);
    drawProgress(null);
  }
  if (take !== undefined) {
    takeShown = true;
    // A recorded take is playing: the score follows where it was played.
    ci.classList.remove('show');
    renderer.highlight(take);
    if (take != null) {
      drawProgress(take);
      const m = barOf(take);
      if (m && m.index !== lastMeasure) { lastMeasure = m.index; followBar(m.index); markParts(); }
    }
    return;
  }
  if (!transport.playing) { ci.classList.remove('show'); return; }
  const pos = transport.position();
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
      heard.add(m.index);
      followBar(m.index);
      markParts();
    }
  }
}

// Kit and lanes share one look-around window of upcoming/past events.
let wasPlaying = false;
let settleFrames = 0;
function drawVisuals(lead) {
  const view = $('stage').dataset.view.split(' ');
  if (!view.includes('kit') && !view.includes('lanes')) return;
  const playing = transport.playing;
  if (playing !== wasPlaying) { wasPlaying = playing; settleFrames = 12; visualsDirty = true; }
  if (!playing && lead == null && !visualsDirty && settleFrames-- <= 0) return;
  visualsDirty = false;
  const win = transport.window(2.0, LANE_AHEAD);
  if (!playing && lead != null) {
    // Waiting for the drums to come in: their first notes fall in from the top as they near.
    win.playing = true;
    for (const x of win.events) x.dt += lead;
    for (const x of win.beats) x.dt += lead;
  }
  win.kitHits = ekit.laneHits(engine.audibleTime());
  if (view.includes('kit')) kit.update(win);
  if (view.includes('lanes')) lanes.draw(win);
}

// The score's lines (systems), top to bottom, in px within the scrolling area.
let rowCache = null;
function scoreRows() {
  if (rowCache) return rowCache;
  const wrap = $('sheetWrap');
  const svg = $('sheet').querySelector('svg');
  if (!svg || !current?.model) return [];
  const off = svg.getBoundingClientRect().top - wrap.getBoundingClientRect().top + wrap.scrollTop;
  const rows = [];
  current.model.measures.forEach((m, i) => {
    const r = renderer.measureRect(i);
    if (!r) return;
    const last = rows[rows.length - 1];
    if (last && Math.abs(last.top - (off + r.top)) < 2) { last.bottom = Math.max(last.bottom, off + r.bottom); last.end = i; }
    else rows.push({ top: off + r.top, bottom: off + r.bottom, start: i, end: i });
  });
  return (rowCache = rows);
}

// Keep the bar playing in view (see ui/score-follow.js), within the loop range if one is
// chosen. In focus mode the line playing is always kept at the top.
// ---------------- Practice log ----------------
// Practice time, plays and where you left off: see core/practice-log.js and docs/practice-log.md.

/** What the practice clock needs to know about this moment. */
function practiceNow() {
  if (phone?.piece) return { id: phone.piece.id, mode: 'score', playing: phone.playing, practising: true, bar: undefined };
  const mode = play?.guide?.coach ? 'coach' : play?.on ? 'play' : 'score';
  const p = mode === 'coach' ? play.guide.p : current;
  const practising = !!p && !p.hidden && (app.dataset.screen === 'practice' || !!play?.on);
  const playing = !!(isPlaying() || takePlayer?.playing);
  const bar = mode === 'score' && playing ? resumeBar(p, transport.position().tick) : undefined;
  return { id: practising ? p.id : null, mode, playing, practising, bar };
}

/**
 * The bar to reopen `p` at, for the play position `tick`: only a long score, played in the
 * score view across the whole song (not a loop of a few bars, not with the song's audio).
 */
function resumeBar(p, tick) {
  if (!p?.model || p !== current || tick == null || p.model.measures.length < RESUME_MIN_BARS || sync.active || play?.on) return undefined;
  const l = transport.loop, whole = !l.enabled || (l.start === 0 && l.end === p.model.measures.length - 1);
  return whole ? barOf(tick).index : undefined;
}

/** Opening a long score again: it starts at the bar you left it at, with a note saying so. */
function resumeAt(p) {
  if (!/^#\/p\//.test(location.hash) || pendingLoop?.id === p.id || !p.model) return;
  const bar = practiceLog.item(p.id)?.bar, ms = p.model.measures;
  if (bar == null || bar < 1 || bar >= ms.length - 1) return;
  if (transport.loop.enabled && (transport.loop.start !== 0 || transport.loop.end !== ms.length - 1)) return;
  transport.seek(ms[bar].startTick);
  requestAnimationFrame(() => { markParts(); followBar(bar, { pin: true, force: true, smooth: false }); });
  toast(`Back at bar ${bar + 1}, where you stopped`); // Restart (or R) goes back to the top
}

const AWAY_MS = 30 * 60 * 1000; // back after this long away: the coach offers to carry on
let hiddenAt = 0;
/** "Welcome back": on Home, the coach offers to carry on with what you practised last. */
async function welcomeBack() {
  const last = practiceLog.last();
  if (!last || app.dataset.screen !== 'library' || section !== 'home' || play?.on) return;
  if (coachSays().open || onboarding?.c.pending || phone?.open) return;
  const half = onPhone() && unfinished();
  if (half && half.set.patterns.some(([id]) => id === last.id)) return; // Home's Carry on already says so
  const p = findPattern(last.id);
  if (!p?.model) return;
  const coach = last.mode === 'coach' && coachable(p);
  const bar = !coach && practiceLog.item(p.id)?.bar;
  const name = p.songRef ? p.songRef.title : p.title;
  const where = coach ? ` in the coach` : bar ? `, bar ${bar + 1}` : '';
  const streak = practiceLog.streak();
  const today = practiceLog.totals().today;
  const extra = streak > 1 ? ` You’re on a ${streak}-day streak${today < 120 ? '. A few minutes today keeps it going.' : '.'}` : '';
  const v = await coachSays().say({
    mood: 'smile',
    html: `<b>Welcome back!</b> Last time you were on <b>${escapeHTML(name)}</b>${where}. Want to carry on where you left off?${extra}`,
    buttons: [{ label: 'Carry on', value: 'go', primary: true }, { label: 'Not now', value: 'no' }],
  });
  if (v === 'cancel') return;
  coachSays().hide();
  if (v === 'go') {
    if (coach) startLearning(p, '#/songs');
    else navigate(`#/p/${encodeURIComponent(p.id)}`);
  }
}

// ---------------- Phones ----------------

/** The practice screen's three dots: what isn't needed while playing. */
function moreSheet() {
  const p = current;
  if (!p?.model) return;
  const list = navItems(), at = list.indexOf(p), nc = at === list.length - 1 ? nextChapter() : null;
  const prev = list[at - 1], next = list[at + 1];
  const rec = !!recorder.rec;
  const tile = (v, ic, name, state, on, off = false) => `<button class="ph-tile${on ? ' on' : ''}${v === 'rec' ? ' rec' : ''}" data-v="${v}"${v === 'metro' || v === 'drums' ? ` aria-pressed="${!!on}"` : ''}${off ? ' disabled' : ''}>${ic ? `<svg><use href="#i-${ic}"/></svg>` : '<i></i>'}<b>${name}</b><small>${state}</small></button>`;
  const row = (v, ic, name, note = '') => `<button class="ph-line" data-v="${v}"><svg><use href="#i-${ic}"/></svg><b>${name}</b><small>${escapeHTML(note)}</small></button>`;
  const onOff = (x) => (x ? 'On' : 'Off');
  const html = `<div class="ph-tiles">
      ${tile('metro', 'metro', 'Metronome', onOff(store.get('metronome')), store.get('metronome'))}
      ${tile('drums', 'pad', 'App drums', onOff(drums.shown), drums.shown)}
      ${rec ? tile('rec', 'stop', 'Stop', 'Recording', true) : tile('rec', '', 'Record', recorder.supported ? 'Yourself' : 'Not here', false, !recorder.supported)}
      ${tile('restart', 'restart', 'Restart', `From bar ${transport.region().loop || sync.active ? transport.loop.start + 1 : 1}`)}
    </div>
    ${sync.available(p) ? row('song', 'note', sync.active ? 'Play without the recording' : 'Play with the recording') : ''}
    ${$('coachBtn').hidden ? '' : row('coach', 'path', 'Learn it with Bonbon')}
    ${$('infoBtn').hidden ? '' : row('info', 'info', isSong(p) ? 'About this song' : 'About this pattern')}
    ${prev ? row('prev', 'prev', 'Previous', prev.title) : ''}
    ${next ? row('next', 'next', 'Next', next.title) : nc ? row('next', 'next', 'Next chapter', nc.title) : ''}
    ${$('shareBtn').hidden ? '' : row('share', 'share', 'Share this song')}
    ${ekit.supported ? row('kit', 'pad', 'Electronic kit', ekit.midi.connected ? 'Connected' : '') : ''}
    ${row('set', 'gear', 'Settings')}
    ${row('help', 'view', 'What the buttons do')}`;
  const DO = {
    metro: () => $('metroBtn').click(), drums: () => drums.toggle(), restart: () => $('restartBtn').click(),
    rec: () => $('recBtn').click(), song: () => $('songPlayBtn').click(), coach: () => $('coachBtn').click(),
    info: openInfo, prev: () => step(-1), next: () => step(1), share: () => shareSong(p), kit: () => $('kitBtn').click(),
    set: openSettings, help: () => barHelp.open(),
  };
  phone.sheet(`<span class="ph-grip" aria-hidden="true"></span>${html}`, 'More', (v, b) => {
    if (v === 'metro' || v === 'drums') { // a switch: it stays open, showing the change
      DO[v]();
      const on = v === 'metro' ? !!store.get('metronome') : drums.shown;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', String(on));
      b.querySelector('small').textContent = onOff(on);
      return true;
    }
    if (v !== 'rec') phone.closeSheet(); // the microphone has to start inside the tap; the rest open on a clear screen
    DO[v]();
    return false;
  });
}

/** The microphone is on: a red sign in the header and a red edge around the score, until it stops. */
function showRecording(on, { time, level, loud }) {
  if (app.classList.contains('is-recording') !== on) {
    app.classList.toggle('is-recording', on);
    $('recSign').hidden = !on;
    $('recSay').textContent = on ? 'Recording. The microphone is on.' : 'Recording stopped.';
    $('moreBtn').setAttribute('aria-label', on ? 'More (recording)' : 'More');
  }
  if ($('recSignTime').textContent !== time) $('recSignTime').textContent = time;
  $('recSignLevel').style.transform = `scaleX(${level})`;
  $('recSign').classList.toggle('loud', loud);
}

/** What was picked on a song's screen: its recording, the coach, Drum Hero or just the score. */
function openSongAs(p, how) {
  const id = encodeURIComponent(p.id);
  if (how === 'coach') return startLearning(p, `#/song/${id}`);
  if (how === 'hero') { play.autostart = true; return navigate(`#/play/${id}`); }
  withSong = how === 'song' ? p.id : null;
  navigate(`#/p/${id}`);
}

/** The song from the top, with its recording ready: Play starts both. */
function startWithSong(p) {
  withSong = null;
  if (!sync.available(p) || sync.active) return;
  transport.pausedPos = null;
  $('songPlayBtn').click();
}

const heard = new Set(); // the bars played since the song was opened, so its end can say "start to finish" truthfully
/** A whole song played with its recording, on a phone: what next? (Not while recording: the take shows up instead.) */
async function songEnded() {
  const p = current;
  if (!onPhone() || play.on || !sync.active || !p || !isSong(p) || recorder.rec || selection()) return;
  const whole = heard.size >= barCount();
  heard.clear();
  const v = await phone.songDone(p, whole);
  if (v === 'cancel') return;
  phone.close();
  if (v === 'songs') navigate('#/songs');
  else if (v === 'home') navigate('#/');
  else {
    if (v === 'part') { sync.pause(); return pickPart(); }
    sync.restart();
    if (!sync.isPlaying()) sync.play();
  }
}

/** "Practise a tricky part": the song's parts in a sheet; the one picked loops. */
function pickPart() {
  if (!parts.length) { showLoopHint(); return; }
  const names = chipNames(parts);
  phone.sheet(`<span class="ph-grip" aria-hidden="true"></span><h2 class="ph-h">Which part?</h2><div class="ph-parts">${names.map((n, k) => `<button class="chip" data-v="${k}">${escapeHTML(n)}</button>`).join('')}</div>`,
    'Which part?', (k) => { loopPart(Number(k)); });
}

function followBar(mi, opts = {}) {
  if (!current?.model || !$('sheetWrap').offsetParent) return;
  follow.follow(mi, { loop: selection(), pin: app.classList.contains('focus'), ...opts });
}

/** In the coach, with nothing playing: the bars she's asking about, at the top of the score. */
function showCoachBars() {
  const l = transport.loop;
  if (app.classList.contains('in-coach') && l?.enabled && !transport.playing) followBar(l.start, { pin: true, force: true, smooth: false });
}

/** The bar playing, or null when none is (stopped at the start, counting in, or waiting for the recording). */
const playingBar = () => {
  const { tick } = transport.position();
  return current?.model && tick != null ? barOf(tick).index : null;
};

requestAnimationFrame(frame);
boot().catch((e) => {
  console.error(e);
  document.body.insertAdjacentHTML('beforeend', `<p style="padding:24px">Failed to start: ${e.message}</p>`);
});
