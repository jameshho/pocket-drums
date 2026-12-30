// Library rendering: navigation, the Home / Patterns / Songs / Course / My Scores
// pages, and the shared pieces they are built from (cards, rows, the difficulty
// indicator). Every page shows the same pattern objects; nothing is copied.

import { LEVELS, levelOf } from '../core/repo.js';
import { parkedSpots, dayWord } from './learn-mode.js';
import { practiceLog, fmtDuration } from '../core/practice-log.js';
import { unfinished } from '../core/sets.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pad = (n) => String(n).padStart(2, '0');
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

/** Number shown for a pattern: chapter, section and its place in it ("3.2b"), or "My" for a private score. */
export const numText = (p) => (p.mine ? 'My' : p.chapterRef ? `${p.chapterRef.number}.${p.sectionNo}${p.itemNo ? String.fromCharCode(96 + p.itemNo) : ''}` : pad(p.number));
const secNum = (sec) => `${sec.chapter.number}.${sec.number}`;
const songOf = (sec) => (sec.song ? sec.patterns[0]?.songRef : null);

// ---------------- Difficulty ----------------
// One indicator everywhere: five stars, in half stars (level 1–10). The level and its
// name are in the tooltip and for screen readers only.
export function diffHTML(d) {
  if (!d) return '';
  const lvl = levelOf(d).name;
  return `<span class="stars" style="--v:${d * 10}%" title="Level ${d} of 10 · ${lvl}" role="img" aria-label="Level ${d} of 10, ${lvl}"></span>`;
}

// ---------------- Album covers ----------------
// A square cover for a song: its artwork when data/catalog.json gives one
// ("cover": "covers/<file>.jpg"), else a neutral placeholder. Patterns have none.
export function coverHTML(song, cls = '') {
  if (!song) return '';
  return song.cover
    ? `<span class="cover ${cls}"><img src="${esc(song.cover)}" alt="" loading="lazy" decoding="async"></span>`
    : `<span class="cover is-empty ${cls}" aria-hidden="true"><svg><use href="#i-note"/></svg></span>`;
}

// ---------------- Navigation ----------------
export const SECTIONS = [
  { id: 'home', title: 'Home', icon: 'i-home' },
  { id: 'patterns', title: 'Patterns', icon: 'i-score' },
  { id: 'songs', title: 'Songs', icon: 'i-note' },
  { id: 'play', title: 'Drum Hero', icon: 'i-lanes' },
  { id: 'course', title: 'Course', icon: 'i-path' },
  { id: 'mine', title: 'My Scores', icon: 'i-folder' },
];

export function renderNav(el, active, counts) {
  el.innerHTML = SECTIONS.map((s) => `
    <a class="nav-item" href="#/${s.id === 'home' ? '' : s.id}" ${s.id === active ? 'aria-current="page"' : ''}>
      <svg><use href="#${s.icon}"/></svg><span>${s.title}</span>${counts[s.id] != null ? `<small>${counts[s.id]}</small>` : ''}
    </a>`).join('');
}

/** The bar at the bottom of the library on phones. My Scores is reached from Home there. */
export function renderTabs(el, active) {
  const on = active === 'mine' ? 'home' : active;
  el.innerHTML = SECTIONS.filter((s) => s.id !== 'mine').map((s) => `
    <a href="#/${s.id === 'home' ? '' : s.id}" ${s.id === on ? `aria-current="${s.id === active ? 'page' : 'true'}"` : ''}><svg><use href="#${s.icon}"/></svg><span>${s.title}</span></a>`).join('');
}

/**
 * The list beside the practice screen: the lessons around the open one. With `grouped`, a
 * chapter's patterns are shown under their sections ("2.2 Kick variations", then
 * "2.2a", "2.2b"); a section of one pattern with the section's name is just that pattern.
 */
export function renderSideList(el, title, items, currentId, { grouped = false } = {}) {
  if (!items.length) { el.innerHTML = ''; return; }
  const chapter = items[0].chapterRef;
  const bySection = grouped && !!chapter && items.every((p) => p.chapterRef === chapter && p.sectionRef);
  let body = '';
  if (!bySection) body = items.map((p) => sideItem(p, currentId)).join('');
  else {
    const groups = [];
    for (const p of items) {
      const last = groups[groups.length - 1];
      if (last && last.sec === p.sectionRef) last.list.push(p);
      else groups.push({ sec: p.sectionRef, list: [p] });
    }
    body = groups.map(({ sec, list }) => {
      const song = songOf(sec);
      const head = song ? song.title : sec.title;
      if (!song && list.length === 1 && list[0].title === head) return sideItem(list[0], currentId);
      return `<div class="side-sec${song ? ' is-song' : ''}" role="group" aria-label="${esc(`${secNum(sec)} ${head}`)}">`
        + `<h4><span class="n">${secNum(sec)}</span><span class="t">${esc(head)}</span></h4>`
        + list.map((p) => sideItem(p, currentId, list.length === 1, head)).join('') + '</div>';
    }).join('');
  }
  el.innerHTML = `<h3>${esc(title)}</h3>${body}`;
}

// `under`: the only pattern under its section's heading, which already shows the number.
// `head`: the group heading above the row. A title "<head> · <part>" shows only "<part>"
// there (the heading already says the song); the full title stays its name and tooltip.
function sideItem(p, currentId, under = false, head = '') {
  const prefix = head ? `${head} · ` : '';
  const short = prefix && p.title.startsWith(prefix) && p.title.length > prefix.length ? p.title.slice(prefix.length) : '';
  const label = under || short ? ` aria-label="${esc(`${numText(p)} ${p.title}`.trim())}"` : '';
  return `<a class="side-item${p.song ? ' is-song' : ''}" href="#/p/${esc(p.id)}" ${p.id === currentId ? 'aria-current="page"' : ''}${label}${short ? ` title="${esc(p.title)}"` : ''}>
    <span class="n">${under ? '' : numText(p)}</span><span class="t">${esc(short || p.title)}</span>
  </a>`;
}

// ---------------- Cards and rows ----------------
const favBtn = (id, favs, title) => `<button class="fav" type="button" data-fav="${esc(id)}" aria-pressed="${favs.has(id)}" aria-label="${favs.has(id) ? 'Remove from' : 'Add to'} favorites: ${esc(title)}" title="${favs.has(id) ? 'Remove from favorites' : 'Add to favorites'}"><svg><use href="#i-heart"/></svg></button>`;
const listenBtn = (p) => (p.model ? `<button class="listen" type="button" data-preview="${esc(p.id)}" data-title="${esc(p.title)}" aria-pressed="false" aria-label="Listen to ${esc(p.title)}" title="Listen to the first 2 bars"><svg><use href="#i-play"/></svg></button>` : '');

/**
 * A pattern's rhythm as a small picture: one bar, cymbals over drums over the feet, a faint
 * line on each beat. It shows the first bar; for a fill, the bar with the most different drums.
 */
export function beatHTML(p, cls = '') {
  const ms = p.model?.measures;
  if (!ms?.length) return '';
  const evs = p.model.events.filter((e) => !e.grace);
  const of = (m) => evs.filter((e) => e.tick >= m.startTick && e.tick < m.startTick + m.ticks);
  let m = ms[0];
  if (p.category === 'fills') {
    const kinds = (x) => new Set(of(x).map((e) => e.code)).size;
    for (const x of ms) if (kinds(x) > kinds(m)) m = x;
  }
  const list = of(m);
  if (!list.length) return '';
  const X = (t) => +(4 + (t / m.ticks) * 192).toFixed(1);
  const row = (e) => (/kick|pedal/.test(e.sound) ? 'f' : /hh|ride|crash/.test(e.sound) ? 'c' : 'd');
  const marks = { c: new Set(), d: new Set(), g: new Set(), f: new Set() };
  for (const e of list) { const k = row(e); marks[k === 'd' && e.velocity < 0.35 ? 'g' : k].add(X(e.tick - m.startTick)); }
  const path = (k, y, h) => (marks[k].size ? `<path class="bt-${k}" d="${[...marks[k]].map((x) => `M${x} ${y}v${h}`).join('')}"/>` : '');
  const beats = m.groups.map((g) => `M${X(g.start)} 0v36`).join('');
  return `<svg class="beat ${cls}" viewBox="0 0 200 36" preserveAspectRatio="none" aria-hidden="true"><path class="bt-b" d="${beats}"/>${path('c', 5, 0.01)}${path('d', 15, 6)}${path('g', 18, 0.01)}${path('f', 28, 5)}</svg>`;
}

export function patternCard(p, ctx) {
  const tech = (p.json?.focus || [])[0] || p.style;
  const cat = ctx.note ? ctx.note : p.mine ? 'My score' : p.song ? `${p.song.title} · Lesson` : ctx.inCategory ? p.style : ctx.catTitle(p.category);
  return `<div class="card-wrap">
    <a class="card" href="#/p/${esc(p.id)}" data-open="${esc(p.id)}" title="${esc(p.description || '')}">
      <span class="c-kicker${ctx.note ? ' is-note' : ''}">${esc(cat)}</span>
      <h3>${esc(p.title)}</h3>
      <span class="c-sub">${esc(tech)}</span>
      ${beatHTML(p)}
      <span class="c-foot">${diffHTML(p.difficulty)}<span class="c-facts">${p.model ? plural(p.model.measures.length, 'bar') : ''}</span></span>
    </a>${favBtn(p.id, ctx.favs, p.title)}${listenBtn(p)}${p.mine ? `<button class="mine-rm" data-remove="${esc(p.id)}" aria-label="Remove ${esc(p.title)} from this device" title="Remove from this device"><svg><use href="#i-trash"/></svg></button>` : ''}
  </div>`;
}

export function songCard(s, ctx) {
  const lessons = s.lessons.length ? ` · ${plural(s.lessons.length, 'lesson')}` : '';
  const st = songStats(s, ctx);
  const facts = st.plays || st.sec >= 60 ? [st.plays && `Played ${st.plays}×`, st.sec >= 60 && fmtDuration(st.sec)].filter(Boolean).join(' · ') : `${s.bpm} BPM${lessons}`;
  const kicker = ctx.note || (ctx.byGenre ? (s.full ? 'Full score' : 'Song lessons') : s.genre);
  return `<div class="card-wrap">
    <a class="card is-song" href="#/p/${esc(s.main.id)}" data-open="${esc(s.main.id)}">
      <span class="c-song">${coverHTML(s)}<span class="c-song-t">
        <span class="c-kicker${ctx.note ? ' is-note' : ''}">${esc(kicker)}</span>
        <h3>${esc(s.title)}</h3>
        <span class="c-sub">${esc(s.artist)}</span>
      </span></span>
      <span class="c-foot">${diffHTML(s.difficulty)}<span class="c-facts">${esc(facts)}</span></span>
    </a>${favBtn(s.main.id, ctx.favs, s.title)}${listenBtn(s.main)}
  </div>`;
}

/** A compact row, for the course and recent lists. */
export function rowHTML(p, ctx, { num = true } = {}) {
  const sub = p.song ? `${p.song.title} · ${p.song.artist}` : p.mine ? 'My score' : ctx.catTitle(p.category);
  return `<a class="row-item${p.song ? ' is-song' : ''}" href="#/p/${esc(p.id)}" data-open="${esc(p.id)}">
    ${num ? `<span class="r-n">${numText(p)}</span>` : ''}
    <span class="r-t">${p.songRef ? coverHTML(p.songRef) : ''}<span class="r-tt"><b>${esc(p.title)}</b><small>${esc(sub)}</small></span></span>
    ${diffHTML(p.difficulty)}
  </a>`;
}

// ---------------- Search, filter, sort ----------------
const hay = (p, ctx) => [p.title, p.style, p.description, ...(p.json?.focus || []), p.song?.title, p.song?.artist, p.category && ctx.catTitle(p.category)].join(' ').toLowerCase();
const matches = (text, q) => !q || q.toLowerCase().split(/\s+/).filter(Boolean).every((w) => text.includes(w));
const inLevel = (d, level) => !level || level === 'all' || levelOf(d).name === level;
const byName = (a, b) => a.title.localeCompare(b.title);

const PATTERN_SORTS = [
  ['course', 'Course order'], ['level-asc', 'Easiest first'], ['level-desc', 'Hardest first'], ['tempo', 'Tempo'], ['name', 'Name'],
];
const SONG_GROUPS = [['genre', 'Genre'], ['artist', 'Artist'], ['level', 'Difficulty'], ['tempo', 'Tempo'], ['played', 'Played or not'], ['name', 'A–Z']];
const COURSE_SORTS = [['course', 'Course order'], ['level-asc', 'Easiest first'], ['name', 'Name']];
const SORTERS = {
  course: (a, b) => a.number - b.number,
  'level-asc': (a, b) => a.difficulty - b.difficulty || a.number - b.number,
  'level-desc': (a, b) => b.difficulty - a.difficulty || a.number - b.number,
  tempo: (a, b) => (a.tempo?.bpm ?? 0) - (b.tempo?.bpm ?? 0) || byName(a, b),
  name: byName,
};

const select = (k, label, opts, val) => `<label class="sel sel-${k}"><span>${label}</span><select data-k="${k}">${opts.map(([v, t]) => `<option value="${v}"${v === val ? ' selected' : ''}>${t}</option>`).join('')}</select></label>`;
/** Chapters that have patterns of their own (not only songs), for the Patterns page's Chapter filter. */
const patternChapters = (repo) => repo.chapters.filter((c) => c.patterns.some((p) => !p.song));
const chapterSelect = (val, repo) => select('chapter', 'Chapter', [['all', 'All chapters'], ...patternChapters(repo).map((c) => [esc(c.id), `${c.number} · ${esc(c.title)}`])], val || 'all');
const levelSelect = (val) => select('level', 'Level', [['all', 'All levels'], ...LEVELS.map((l) => [l.name, `${l.name} (${l.min}–${l.max})`])], val || 'all');
const chips = (k, opts, val) => `<div class="chips" role="group" data-k="${k}">${opts.map(([v, t]) => `<button class="chip" data-v="${esc(v)}" aria-pressed="${v === val}">${esc(t)}</button>`).join('')}</div>`;

/** The search / filter / sort bar of a library page. */
export function toolsHTML(section, st, repo) {
  const search = (ph) => `<label class="search"><svg><use href="#i-search"/></svg><input type="search" id="libSearch" placeholder="${ph}" value="${esc(st.q || '')}" autocomplete="off" enterkeyhint="search"></label>`;
  if (section === 'patterns') {
    return search('Search patterns, techniques, styles')
      + chips('cat', [['all', 'All'], ...repo.categories.map((c) => [c.id, c.title])], st.cat || 'all')
      + `<div class="selects">${chapterSelect(st.chapter, repo)}${levelSelect(st.level)}${select('sort', 'Sort', PATTERN_SORTS, st.sort || 'course')}</div>`;
  }
  if (section === 'songs') {
    const genres = [...new Set(repo.songs.map((s) => s.genre))].sort();
    return search('Search songs, artists, lessons')
      + chips('genre', [['all', 'All genres'], ...genres.map((g) => [g, g])], st.genre || 'all')
      + `<div class="selects">${levelSelect(st.level)}${select('group', 'Group by', SONG_GROUPS, st.group || 'genre')}</div>`;
  }
  if (section === 'course') {
    return search('Search the course')
      + `<div class="selects">${levelSelect(st.level)}${select('sort', 'Sort', COURSE_SORTS, st.sort || 'course')}</div>`;
  }
  if (section === 'mine') return search('Search my scores');
  if (section === 'play') {
    return search('Search songs and lessons')
      + chips('type', [['song', 'Songs'], ['lesson', 'Lessons']], st.type || 'song');
  }
  return '';
}

const empty = (text) => `<p class="empty">${text}</p>`;
const cards = (html) => `<div class="cards">${html}</div>`;
const group = (title, intro, body, extra = '') => `<section class="group"><header class="g-head"><h2>${esc(title)}</h2>${intro ? `<p>${esc(intro)}</p>` : ''}${extra}</header>${body}</section>`;

/**
 * Renders one library page into el. Returns the ids shown, in order, so
 * previous / next on the practice screen can follow what the user was browsing.
 */
export function renderPage(el, section, st, repo, ctx) {
  const ids = [];
  const take = (list) => { list.forEach((p) => ids.push(p.id)); return list; };
  let html = '';

  if (section === 'home') {
    html = `<div class="home">${homeHTML(repo, ctx, take)}</div>`;
  } else if (section === 'patterns') {
    let list = repo.patterns.filter((p) => !p.song && inLevel(p.difficulty, st.level) && matches(hay(p, ctx), st.q));
    if (st.cat && st.cat !== 'all') list = list.filter((p) => p.category === st.cat);
    const ch = st.chapter && st.chapter !== 'all' ? repo.chapters.find((c) => c.id === st.chapter) : null;
    if (ch) list = list.filter((p) => p.chapterRef === ch);
    const courseOrder = (st.sort || 'course') === 'course';
    list.sort(SORTERS[st.sort] || SORTERS.course);
    if (ctx.phone && !st.all) {
      // A phone starts with the four sets; the long list is a tap away (#/patterns/all).
      html = `<p class="lead">Pick a challenge: six short patterns, about 10 minutes.</p><div class="ph-list">${ctx.phone.sets()}</div>
        <a class="btn-soft ph-all" href="#/patterns/all">See all ${list.length} patterns<svg><use href="#i-next"/></svg></a>`;
    } else if (!list.length) html = empty('No patterns match. Try another search, chapter or level.');
    else if (ch && courseOrder) {
      // One chapter in course order: its sections, in order.
      html = `<p class="lead">${esc(ch.intro)}</p>` + ch.sections.map((sec) => {
        const inSec = list.filter((p) => p.sectionRef === sec);
        return inSec.length ? group(`${secNum(sec)} ${sec.title}`, '', cards(take(inSec).map((p) => patternCard(p, ctx)).join(''))) : '';
      }).join('');
    } else if ((st.cat || 'all') === 'all' && courseOrder) {
      html = repo.categories.map((c) => {
        const inCat = list.filter((p) => p.category === c.id);
        const inGroup = { ...ctx, inCategory: true };
        return inCat.length ? group(c.title, c.intro, cards(take(inCat).map((p) => patternCard(p, inGroup)).join(''))) : '';
      }).join('');
    } else {
      const c = repo.categories.find((x) => x.id === st.cat);
      html = (c ? `<p class="lead">${esc(c.intro)}</p>` : '') + cards(take(list).map((p) => patternCard(p, ctx)).join(''));
    }
  } else if (section === 'songs') {
    let list = repo.songs.filter((s) => inLevel(s.difficulty, st.level)
      && (!st.genre || st.genre === 'all' || s.genre === st.genre)
      && s.items.some((p) => matches(hay(p, ctx) + ' ' + s.genre.toLowerCase(), st.q)));
    const g = st.group || 'genre';
    const groups = new Map();
    const keyOf = {
      genre: (s) => s.genre,
      artist: (s) => s.artist,
      level: (s) => levelOf(s.difficulty).name,
      tempo: (s) => (s.bpm < 90 ? 'Slow · under 90 BPM' : s.bpm < 110 ? 'Medium · 90–109 BPM' : 'Fast · 110 BPM and up'),
      played: (s) => (songStats(s, ctx).at ? 'Played' : 'Not played yet'),
      name: () => '',
    }[g] || ((s) => s.genre);
    const within = { played: (a, b) => songStats(b, ctx).at - songStats(a, ctx).at || a.title.localeCompare(b.title), level: (a, b) => a.difficulty - b.difficulty || a.title.localeCompare(b.title), tempo: (a, b) => a.bpm - b.bpm }[g] || ((a, b) => a.title.localeCompare(b.title));
    list.sort(within);
    for (const s of list) {
      const k = keyOf(s);
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(s);
    }
    const order = g === 'level' ? LEVELS.map((l) => l.name) : g === 'played' ? ['Played', 'Not played yet'] : g === 'tempo' ? [...groups.keys()].sort((a, b) => ['S', 'M', 'F'].indexOf(a[0]) - ['S', 'M', 'F'].indexOf(b[0])) : [...groups.keys()].sort();
    html = !list.length ? empty('No songs match. Try another search, genre or level.')
      : order.filter((k) => groups.has(k)).map((k) => {
        const songs = groups.get(k);
        songs.forEach((s) => take(s.items));
        const body = cards(songs.map((s) => songCard(s, { ...ctx, byGenre: g === 'genre' })).join(''));
        return k ? group(k, '', body) : body;
      }).join('');
    // Continue and Try next: only on the whole list, not while searching or filtering.
    if (!st.q && (!st.genre || st.genre === 'all') && (!st.level || st.level === 'all')) html = songsTopHTML(repo, ctx) + html;
    // Steps parked with the song coach, the longest waiting first: a few, and not while searching or filtering.
    const parked = !st.q && (!st.genre || st.genre === 'all') && (!st.level || st.level === 'all') ? parkedSpots().slice(0, 3) : [];
    if (parked.length) {
      const rows = parked.map((x) => `<li><a href="#/learn/${encodeURIComponent(x.song)}"><b>${esc(x.title)}</b><span>${esc(x.bars)}${x.why ? ` · ${esc(x.why)}` : ''}</span><small>Parked ${esc(dayWord(x.parkedAt))}</small></a></li>`).join('');
      html = group('Parked with the coach', 'Spots you set aside in Learn this song. Another go when you’re ready.', `<ul class="parked-list">${rows}</ul>`) + html;
    }
  } else if (section === 'course') {
    const sort = SORTERS[st.sort] || SORTERS.course;
    const filtered = !!st.q || (st.level && st.level !== 'all');
    let lastPart = null;
    html = repo.chapters.map((c) => {
      const list = c.patterns.filter((p) => inLevel(p.difficulty, st.level) && matches(hay(p, ctx), st.q)).sort(sort);
      if (!list.length) return '';
      const part = repo.parts.find((x) => x.id === c.part);
      const partHead = part && part !== lastPart ? `<header class="part-head" id="part-${esc(part.id)}"><h2>${esc(part.title)}</h2><span class="part-lv">${esc(part.level || '')}</span><p>${esc(part.intro || '')}</p></header>` : '';
      lastPart = part || lastPart;
      return partHead + chapterHTML(c, take(list), ctx, filtered || (st.sort && st.sort !== 'course'));
    }).join('') || empty('Nothing in the course matches.');
    if (html && !filtered) html = outlineHTML(repo) + html;
  } else if (section === 'mine') {
    const list = repo.mine.patterns.filter((p) => matches(hay(p, ctx), st.q));
    html = `<p class="lead">${esc(repo.mine.intro)}</p><button class="btn-soft" data-import><svg><use href="#i-plus"/></svg><span>Import score</span></button>`
      + (list.length ? cards(take(list).map((p) => patternCard(p, ctx)).join('')) : empty(repo.mine.patterns.length ? 'No scores match.' : 'No scores yet. Import a score file (.json) to keep it here.'));
  } else if (section === 'play') {
    html = playHTML(repo, st, ctx, take);
  }
  el.innerHTML = html;
  return ids;
}

// ---------------- Songs you've played, and what to try next ----------------
// Simple rules, no learning: see docs/practice-log.md.

/** Practice on a song (its full score and its lessons): seconds, plays, when last, best Drum Hero stars. */
export function songStats(s, ctx) {
  let sec = 0, plays = 0, at = 0, stars = 0;
  for (const p of s.items) {
    const it = practiceLog.item(p.id);
    if (it) { sec += it.sec || 0; plays += it.plays || 0; at = Math.max(at, it.at || 0); }
    at = Math.max(at, ctx.practiced?.[p.id] || 0, ctx.playRecent?.[p.id] || 0, ctx.playBest?.[p.id]?.at || 0);
    stars = Math.max(stars, ctx.playBest?.[p.id]?.stars || 0);
  }
  return { sec, plays, at, stars };
}

/** Comfortable with a song: played 3 times, 15 minutes on it, or 2 stars in Drum Hero. */
const comfortable = (st) => st.plays >= 3 || st.sec >= 15 * 60 || st.stars >= 2;

/**
 * Up to four songs to try next, each with why. The level to aim at is the hardest song you're
 * comfortable with (or, before any, the easiest one you've played). Then: a step up (up to one
 * star harder), at your level (up to half a star easier), and easier ones last. In each, the genre
 * you've practised most comes first. Nothing played yet: the easiest songs.
 */
export function recommendSongs(repo, ctx, n = 4) {
  const stats = new Map(repo.songs.map((s) => [s, songStats(s, ctx)]));
  const played = repo.songs.filter((s) => stats.get(s).at);
  const fresh = repo.songs.filter((s) => !stats.get(s).at);
  const d = (s) => s.difficulty || 1;
  if (!played.length) return fresh.sort((a, b) => d(a) - d(b) || a.title.localeCompare(b.title)).slice(0, n).map((s) => ({ s, why: 'Good first song' }));
  const comf = played.filter((s) => comfortable(stats.get(s)));
  const base = comf.length ? Math.max(...comf.map(d)) : Math.min(...played.map(d));
  const genreTime = new Map();
  for (const s of played) genreTime.set(s.genre, (genreTime.get(s.genre) || 0) + stats.get(s).sec + 60);
  const fav = [...genreTime].sort((a, b) => b[1] - a[1])[0]?.[0];
  const order = (a, b) => (b.genre === fav) - (a.genre === fav) || d(a) - d(b) || a.title.localeCompare(b.title);
  const up = fresh.filter((s) => d(s) > base && d(s) <= base + 2).sort(order);
  const level = fresh.filter((s) => d(s) <= base && d(s) >= base - 1).sort((a, b) => (b.genre === fav) - (a.genre === fav) || d(b) - d(a) || a.title.localeCompare(b.title)); // nearest your level first
  const easier = fresh.filter((s) => d(s) < base - 1).sort((a, b) => d(b) - d(a));
  const out = [];
  const add = (list, why, k) => { for (const s of list.slice(0, k)) if (out.length < n && !out.some((x) => x.s === s)) out.push({ s, why }); };
  add(up, comf.length ? 'A step up' : 'A step up, when ready', comf.length ? 2 : 1);
  add(level, 'At your level', n);
  add(up, 'A step up', n);
  add(easier, 'Easy win', n);
  return out;
}

/** The Songs page's top: Continue (songs played, newest first) and Try next. */
function songsTopHTML(repo, ctx) {
  const played = repo.songs.map((s) => ({ s, st: songStats(s, ctx) })).filter((x) => x.st.at).sort((a, b) => b.st.at - a.st.at).slice(0, 4);
  const rec = recommendSongs(repo, ctx);
  let html = '';
  if (played.length) html += group('Continue', 'Songs you’ve been playing, the latest first.', cards(played.map(({ s, st }) => songCard(s, { ...ctx, note: `Played ${dayWord(st.at)}` })).join('')));
  if (rec.length) html += group('Try next', played.length ? 'Picked from the songs you’ve played and how hard they are.' : 'The easiest songs, to start with.', cards(rec.map(({ s, why }) => songCard(s, { ...ctx, note: why })).join('')));
  return html;
}

/** Home's practice line: today, this week, the streak, and the last seven days as bars. */
function practiceHTML() {
  const t = practiceLog.totals();
  if (!t.all) return '';
  const streak = practiceLog.streak();
  const days = practiceLog.recentDays(7);
  const max = Math.max(...days.map((x) => x.sec), 60);
  const names = ['S', 'M', 'T', 'W', 'T', 'F', 'S'];
  const bars = days.map((x) => {
    const [y, m, dd] = x.day.split('-').map(Number);
    const wd = new Date(y, m - 1, dd).getDay();
    return `<span class="pr-day" title="${esc(fmtDuration(x.sec))}"><i style="height:${Math.round((x.sec / max) * 100)}%"></i><small>${names[wd]}</small></span>`;
  }).join('');
  return `<section class="group practice-sum"><header class="g-head"><h2>Your practice</h2></header>
    <div class="pr-box"><dl class="pr-stats">
      <div><dt>Today</dt><dd>${esc(fmtDuration(t.today))}</dd></div>
      <div><dt>This week</dt><dd>${esc(fmtDuration(t.week))}</dd></div>
      <div><dt>Streak</dt><dd>${streak ? esc(plural(streak, 'day')) : '–'}</dd></div>
    </dl><div class="pr-week" aria-label="Practice over the last seven days">${bars}</div></div>
    <p class="pr-note">Counted while you practise on a lesson, a song or with the coach. Time left idle doesn’t count.</p></section>`;
}

// ---------------- Play ----------------
// Songs and lessons to play with falling notes on an electronic kit, each with
// its best result. Links go to #/play/<id>.

/** One to three stars for a result, drawn filled or empty. */
export function playStarsHTML(n, cls = '') {
  return `<span class="p-stars ${cls}" role="img" aria-label="${n} of 3 stars">${[1, 2, 3].map((i) => `<svg class="${i <= n ? 'on' : ''}"><use href="#i-star"/></svg>`).join('')}</span>`;
}
const bestHTML = (b) => (b ? `<span class="play-best">${playStarsHTML(b.stars)}<b>${b.acc}%</b></span>` : '<span class="play-best none">Not played</span>');

function kitBannerHTML(k) {
  if (!k.supported) return `<div class="kit-banner"><svg><use href="#i-pad"/></svg><p>Playing here is scored from an electronic kit over USB, which needs <b>Chrome or Edge</b>. You can still play along; nothing is scored.</p></div>`;
  if (k.connected) return `<div class="kit-banner ok"><svg><use href="#i-pad"/></svg><p><b>${esc(k.name)}</b> connected. Pick a song or lesson and play it on the kit as the notes fall.</p></div>`;
  return `<div class="kit-banner"><svg><use href="#i-pad"/></svg><p>Connect your electronic kit over USB to be scored as you play.</p><button class="btn-soft" data-kit-connect>Connect kit</button></div>`;
}

function playHTML(repo, st, ctx, take) {
  const type = st.type || 'song';
  let body = '';
  if (type === 'song') {
    const list = repo.songs.filter((s) => s.items.some((p) => matches(hay(p, ctx) + ' ' + s.genre.toLowerCase(), st.q)))
      .sort((a, b) => (a.difficulty || 0) - (b.difficulty || 0) || a.title.localeCompare(b.title)); // 1 star first, A–Z within each
    const tiles = (songs, all = true) => cards(songs.map((s) => {
      if (all) take([s.main]); // the ids of the full list, once
      return `<div class="card-wrap"><a class="card is-song play-tile" href="#/play/${esc(s.main.id)}" data-song-pop="${esc(s.main.id)}">
        <span class="c-song">${coverHTML(s)}<span class="c-song-t">
          <span class="c-kicker">${esc(s.full ? 'Full song' : 'Song lessons')}</span>
          <h3>${esc(s.title)}</h3>
          <span class="c-sub">${esc(s.artist)}</span>
        </span></span>
        <span class="c-foot">${diffHTML(s.difficulty)}${bestHTML(ctx.playBest[s.main.id])}</span>
      </a></div>`;
    }).join(''));
    if (!list.length) body = empty('No songs match.');
    else if (st.q) body = tiles(list);
    else {
      // Play again: the songs played last, newest first. Recommended: songs not played yet
      // at the level of the ones gone well (two stars or more), easiest first.
      const recent = { ...Object.fromEntries(Object.entries(ctx.playBest).map(([id, b]) => [id, b.at || 1])), ...(ctx.playRecent || {}) }; // a best is a play too
      const again = list.filter((s) => recent[s.main.id]).sort((a, b) => recent[b.main.id] - recent[a.main.id]).slice(0, 6);
      const good = list.filter((s) => (ctx.playBest[s.main.id]?.stars || 0) >= 2).map((s) => s.difficulty || 1);
      const level = good.length ? Math.max(...good) : 1;
      const fresh = list.filter((s) => !recent[s.main.id] && !ctx.playBest[s.main.id]);
      const rec = [...fresh.filter((s) => (s.difficulty || 1) >= level && (s.difficulty || 1) <= level + 1), ...fresh.filter((s) => (s.difficulty || 1) < level)].slice(0, 4);
      body = (again.length ? group('Play again', '', tiles(again, false)) : '')
        + (rec.length ? group('Recommended', good.length ? 'New songs at your level.' : 'Good songs to start with.', tiles(rec, false)) : '')
        + group('All songs', '', tiles(list));
    }
  } else {
    body = repo.chapters.map((c) => {
      const list = c.patterns.filter((p) => !p.song && p.model && matches(hay(p, ctx), st.q));
      if (!list.length) return '';
      take(list);
      const rows = list.map((p) => `<a class="row-item play-row" href="#/play/${esc(p.id)}" data-song-pop="${esc(p.id)}">
        <span class="r-n">${numText(p)}</span>
        <span class="r-t"><span class="r-tt"><b>${esc(p.title)}</b><small>${esc((p.json?.focus || [])[0] || p.style || '')}</small></span></span>
        ${bestHTML(ctx.playBest[p.id])}
      </a>`).join('');
      return group(`${c.number} · ${c.title}`, '', `<div class="rows">${rows}</div>`);
    }).join('') || empty('No lessons match.');
  }
  return kitBannerHTML(ctx.kit) + body;
}

/**
 * One chapter in the course list: what it teaches, then its sections (each opens at its
 * place in the chapter overview). While searching, filtering or sorting, the matching
 * patterns are listed instead.
 */
function chapterHTML(c, list, ctx, flat) {
  const skills = c.skills.length ? ` · ${c.skills.map(esc).join(' · ')}` : '';
  const rows = flat ? list.map((p) => rowHTML(p, ctx)).join('') : c.sections.map((sec) => {
    const song = songOf(sec);
    const sub = song ? `Song · ${song.artist}` : sec.patterns.length > 1 ? sec.patterns.map((p) => p.title).join(' · ') : (sec.patterns[0].title !== sec.title ? sec.patterns[0].title : (sec.patterns[0].json?.focus || [])[0] || '');
    const top = Math.max(...sec.patterns.map((p) => p.difficulty || 0));
    return `<a class="row-item${song ? ' is-song' : ''}" href="#/c/${esc(c.id)}/${sec.number}">
      <span class="r-n">${secNum(sec)}</span>
      <span class="r-t">${song ? coverHTML(song) : ''}<span class="r-tt"><b>${esc(sec.title)}</b><small>${esc(sub)}</small></span></span>
      ${diffHTML(top)}
    </a>`;
  }).join('');
  return `<section class="group chapter-group" id="chapter-${esc(c.id)}"><header class="g-head"><span class="ch-num" aria-hidden="true">${c.number}</span><span class="g-kicker">Chapter ${c.number}${skills}</span><h2><a class="u-link" href="#/c/${esc(c.id)}">${esc(c.title)}<svg><use href="#i-next"/></svg></a></h2><p>${esc(c.intro)}</p></header><div class="rows">${rows}</div></section>`;
}

/** The course's parts in one slim row: each jumps to its place in the list below. */
function outlineHTML(repo) {
  if (!repo.parts.length) return '';
  return `<nav class="part-jump" aria-label="Parts of the course">${repo.parts.map((part, i) =>
    `<button class="chip" data-jump="part-${esc(part.id)}"><b>${i + 1}</b> ${esc(part.title.replace(/^Part \d+\s*·\s*/, ''))}</button>`).join('')}</nav>`;
}

/**
 * A chapter overview: the teacher's note and goal, the words it introduces, then every
 * section with its own note and its patterns. The practice screen's back button returns here.
 */
export function renderChapter(el, c, repo, ctx) {
  if (!c) { el.innerHTML = empty('This chapter does not exist.'); return; }
  const part = repo.parts.find((x) => x.id === c.part);
  const i = repo.chapters.indexOf(c);
  const prev = repo.chapters[i - 1], next = repo.chapters[i + 1];
  const first = c.patterns[0];
  const kicker = [part?.title, `Chapter ${c.number}`, c.skills.join(' · ')].filter(Boolean).map(esc).join(' · ');
  // The finish line, from brief.ready: a concrete test for moving on (no tracking, only text).
  const readyHTML = (text) => (text ? `<p class="u-goal u-ready"><b>Ready when</b> ${esc(text)}</p>` : '');
  const goal = (c.objective ? `<p class="u-goal"><b>Goal</b> ${esc(c.objective)}</p>` : '') + readyHTML(c.ready);
  const guide = c.concepts.length ? `<details class="ch-guide"><summary>Words you'll meet</summary><dl>${c.concepts.map((k) => `<div><dt>${esc(k.term)}</dt><dd>${esc(k.text)}</dd></div>`).join('')}</dl></details>` : '';
  const item = (p) => {
    const sub = (p.json?.focus || []).slice(0, 3).join(' · ');
    const text = p.note || p.description || '';
    return `<li><a class="ch-sec${p.song ? ' is-song' : ''}" href="#/p/${esc(p.id)}">
      <span class="r-n">${numText(p)}</span>
      <span class="ch-sec-t"><span class="ch-sec-tt"><b>${esc(p.title)}</b>${sub ? `<small>${esc(sub)}</small>` : ''}${text ? `<span class="ch-desc">${esc(text)}</span>` : ''}</span></span>
      ${diffHTML(p.difficulty)}
    </a></li>`;
  };
  const secs = c.sections.map((sec) => {
    const song = songOf(sec);
    return `<section class="ch-part${song ? ' is-song' : ''}" id="sec-${sec.number}">
      <header class="ch-part-h">${song ? coverHTML(song) : ''}<span><span class="g-kicker">${secNum(sec)}${song ? ' · Song' : ''}</span><h3>${esc(sec.title)}</h3>${song ? `<small>${esc(song.artist)}</small>` : ''}</span></header>
      ${sec.note ? `<p class="ch-note">${esc(sec.note)}</p>` : ''}
      <ol class="ch-secs">${sec.patterns.map(item).join('')}</ol>
      ${readyHTML(sec.ready)}
    </section>`;
  }).join('');
  const navLink = (ch, dir) => (ch ? `<a class="ch-nav-${dir}" href="#/c/${esc(ch.id)}"><small>${dir === 'prev' ? 'Previous' : 'Next'} chapter</small><b>${ch.number} · ${esc(ch.title)}</b></a>` : '<span></span>');
  el.innerHTML = `<article class="chapter">
    <header class="ch-head">
      ${kicker ? `<span class="g-kicker">${kicker}</span>` : ''}
      <h2>${esc(c.title)}</h2>
      <p class="ch-intro">${esc(c.note || c.intro)}</p>
      ${goal}
      ${first ? `<a class="btn-start" href="#/p/${esc(first.id)}"><svg><use href="#i-play"/></svg>Start with ${numText(first)} · ${esc(first.title)}</a>` : ''}
    </header>
    ${guide}
    ${secs}
    <nav class="ch-nav" aria-label="Chapters">${navLink(prev, 'prev')}${navLink(next, 'next')}</nav>
  </article>`;
}

/** Home's big card: what you practised last, and one button back to where you stopped. */
function resumeHTML(p, logged, ctx) {
  const song = p.songRef, it = practiceLog.item(p.id);
  const coach = logged?.id === p.id && logged.mode === 'coach';
  const at = logged?.id === p.id ? logged.at : ctx.practiced[p.id];
  const title = song?.full === p ? song.title : p.title;
  const sub = song ? song.artist : p.chapterRef ? `${numText(p)} · ${p.sectionRef?.title || p.chapterRef.title}` : p.style || '';
  const facts = [it?.plays && `Played ${it.plays}×`, it?.sec >= 60 && fmtDuration(it.sec)].filter(Boolean).join(' · ');
  const go = coach ? 'Back to the coach' : it?.bar ? `Carry on at bar ${it.bar + 1}` : 'Carry on';
  return `<div class="card-wrap resume">
    ${song?.cover ? `<img class="rs-glow" src="${esc(song.cover)}" alt="">` : ''}
    ${song ? coverHTML(song, 'rs-art') : `<span class="cover rs-art rs-beat" aria-hidden="true">${beatHTML(p) || '<svg><use href="#i-score"/></svg>'}</span>`}
    <div class="rs-t">
      <span class="c-kicker is-note">${at ? `Played ${esc(dayWord(at))}` : 'Last played'}</span>
      <h3>${esc(title)}</h3>
      <span class="c-sub">${esc(sub)}</span>
      <span class="rs-facts">${diffHTML(p.difficulty)}<span>${esc(facts)}</span></span>
      <div class="rs-go"><a class="btn-start" href="#/${coach ? 'learn' : 'p'}/${encodeURIComponent(p.id)}"><svg><use href="#i-play"/></svg>${go}</a>${listenBtn(p).replace('</button>', '<span>Listen</span></button>').replace('#i-play', '#i-speaker').replace('data-preview', 'data-icon="#i-speaker" data-preview')}</div>
    </div>${favBtn(p.id, ctx.favs, title)}
  </div>`;
}

/** The top of Home on a phone: one Carry on (a set left half-way, or what was played last), then the three things to do. */
function phoneHomeHTML(repo, ctx, last, logged, nextUp) {
  const half = unfinished();
  const inSet = half && (!logged || half.when >= logged.at || half.set.patterns.some(([id]) => id === logged.id));
  let html = '';
  if (inSet) {
    const p = repo.patterns.find((x) => x.id === half.set.patterns[half.at]?.[0]);
    html = `<section class="group"><a class="ph-carry" href="#/sets/${half.set.id}"><span><small class="ph-tag">Carry on</small><b>${esc(half.set.title)}</b><span>Pattern ${half.at + 1} of ${half.set.patterns.length} · ${esc(p?.title)}</span></span><i><svg><use href="#i-play"/></svg></i></a></section>`;
  } else if (last) html = `<section class="group"><header class="g-head"><h2>Continue</h2></header><div class="continue">${resumeHTML(last, logged, ctx)}</div></section>`;
  const lesson = nextUp && !nextUp.song ? nextUp : null;
  return `${html}<section class="group ph-new"><header class="ph-row">${ctx.phone.pig}<h2>${html ? 'Or something new?' : 'What shall we play?'}</h2></header><div class="ph-list">
    ${ctx.phone.choice({ href: '#/sets', ic: 'score', title: 'Play a pattern', line: 'About 10 minutes.', on: !html })}
    ${ctx.phone.choice({ href: '#/songs', ic: 'note', title: 'Play a song', line: `${repo.songs.length} real songs.` })}
    ${ctx.phone.choice({ href: lesson ? `#/p/${encodeURIComponent(lesson.id)}` : '#/course', ic: 'path', title: 'Take a lesson', line: lesson ? `Next: ${lesson.title}.` : 'Step by step, from your first beat.' })}
  </div></section>`;
}

function homeHTML(repo, ctx, take) {
  const all = [...repo.patterns, ...repo.mine.patterns];
  const find = (id) => all.find((p) => p.id === id);
  const recent = Object.entries(ctx.practiced).sort((a, b) => b[1] - a[1]).map(([id]) => find(id)).filter(Boolean);
  const favs = [...ctx.favs].map(find).filter(Boolean);
  let html = '';

  const logged = practiceLog.last();
  const last = (logged && find(logged.id)) || recent[0];
  const nextUp = last && !last.mine && repo.patterns.find((p) => p.number === last.number + 1 && !ctx.practiced[p.id]);
  if (ctx.phone) html += phoneHomeHTML(repo, ctx, last, logged, nextUp);
  else if (last) {
    html += `<section class="group"><header class="g-head"><h2>Continue</h2></header><div class="continue">${resumeHTML(last, logged, ctx)}${
      nextUp ? (nextUp.songRef?.full === nextUp ? songCard(nextUp.songRef, { ...ctx, note: 'Next up' }) : patternCard(nextUp, { ...ctx, note: 'Next up' })) : ''}</div></section>`;
  } else {
    const first = repo.patterns[0];
    html += `<section class="group welcome"><header class="g-head"><h2>Start practicing</h2><p>Follow the course from the first lesson, or pick a pattern or a song.</p></header><div class="cards">${patternCard(first, ctx)}</div></section>`;
  }

  html += practiceHTML();
  html += group('Favorites', '', favs.length ? cards(take(favs).map((p) => (p.songRef?.full === p ? songCard(p.songRef, ctx) : patternCard(p, ctx))).join(''))
    : empty('Tap the heart on any pattern or song to keep it here.'));
  if (recent.length) html += group('Recently practiced', '', `<div class="rows">${take(recent.slice(0, 8)).map((p) => rowHTML(p, ctx, { num: false })).join('')}</div>`);

  html += `<section class="group"><header class="g-head"><h2>Browse</h2></header><div class="tiles">
    <a class="tile" href="#/patterns"><svg><use href="#i-score"/></svg><b>Patterns</b><small>${repo.patterns.filter((p) => !p.song).length} grooves, fills, rudiments and techniques</small></a>
    <a class="tile" href="#/songs"><svg><use href="#i-note"/></svg><b>Songs</b><small>${repo.songs.length} songs with full scores and section lessons</small></a>
    <a class="tile" href="#/course"><svg><use href="#i-path"/></svg><b>Course</b><small>${repo.chapters.length} chapters from your first count to odd meters, each with a goal, a teacher's note and a song to play</small></a>
    <a class="tile only-tabs" href="#/mine"><svg><use href="#i-folder"/></svg><b>My Scores</b><small>${repo.mine.patterns.length ? plural(repo.mine.patterns.length, 'score') + ' you imported' : 'Scores you import yourself'}</small></a>
  </div></section>`;
  return html;
}
