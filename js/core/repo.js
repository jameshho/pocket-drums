// Loads the drum map, the catalog and every pattern listed in patterns/index.json.
// Adding a pattern = drop a JSON file in /patterns and list it in a chapter of
// index.json. The order of chapters (and of patterns inside them) is the order
// of the course: numbering follows it.
//
// The same pattern objects are then organised three ways, never copied:
//   patterns: lessons without a song, grouped by data/catalog.json categories
//   songs:    one entry per song (its full score plus its lessons)
//   chapters: the course chapters, in index.json order (grouped into index.json's parts)

import { compilePattern } from './pattern.js';
import { readMyScores } from './my-scores.js';

export const LEVELS = [
  { name: 'Beginner', min: 1, max: 2 },
  { name: 'Elementary', min: 3, max: 4 },
  { name: 'Intermediate', min: 5, max: 6 },
  { name: 'Advanced', min: 7, max: 8 },
  { name: 'Expert', min: 9, max: 10 },
];

export const levelOf = (d) => LEVELS.find((l) => d >= l.min && d <= l.max) || LEVELS[LEVELS.length - 1];

const NC = { cache: 'no-cache' };

/**
 * A chapter's sections. Format 3 lists them (`sections: [{ title, note, patterns }]`, a song's
 * lessons and full score being one section with `song`); an older chapter with only
 * `patterns` gets one section per pattern, named after it.
 */
export function sectionsOf(c) {
  if (Array.isArray(c.sections)) return c.sections;
  return (c.patterns || []).map((file) => ({ title: null, patterns: [file] }));
}

/** index.json → [{ file, chapter, section }] in course order. Accepts the old flat format too. */
export function flattenIndex(index) {
  const chapters = index.chapters || [{ id: 'all', title: 'Patterns', patterns: index.patterns || [] }];
  const out = [];
  chapters.forEach((c, ci) => {
    const chapter = { index: ci, id: c.id, title: c.title, intro: c.intro || '', part: c.part || null,
      note: c.note || '', objective: c.brief?.goal || c.objective || '', ready: c.brief?.ready || '', concepts: c.concepts || [], skills: c.skills || [] };
    sectionsOf(c).forEach((sec, si) => {
      const section = { index: si, title: sec.title || null, note: sec.note || '', ready: sec.brief?.ready || '', song: sec.song || null };
      sec.patterns.forEach((file) => out.push({ file, chapter, section }));
    });
  });
  return out;
}

export async function loadRepository() {
  const [drumMap, index, catalog, notes] = await Promise.all([
    fetch('data/drum-map.json', NC).then((r) => r.json()),
    fetch('patterns/index.json', NC).then((r) => r.json()),
    fetch('data/catalog.json', NC).then((r) => r.json()),
    fetch('data/lesson-notes.json', NC).then((r) => (r.ok ? r.json() : {})).catch(() => ({})),
  ]);
  const patterns = await Promise.all(flattenIndex(index).map(async ({ file, chapter, section }, i) => {
    const json = await fetch(`patterns/${file}`, NC).then((r) => r.json());
    const p = toEntry(json, drumMap, { file, order: i, chapter, section });
    p.note = notes[p.id]?.note || ''; // the teacher's note for this pattern (data/lesson-notes.json)
    p.brief = notes[p.id]?.brief || null; // the lines it was written from: new, tip, ready (shown in Lesson info)
    return p;
  }));
  patterns.forEach((p, i) => (p.number = i + 1));
  const chapters = [];
  for (const p of patterns) {
    if (!chapters[p.chapter.index]) chapters[p.chapter.index] = { ...p.chapter, number: p.chapter.index + 1, patterns: [] };
    chapters[p.chapter.index].patterns.push(p);
  }
  // Chapters and their sections. A section is a named topic (or a song) holding one or
  // more patterns: section "3.2", its patterns "3.2a", "3.2b"….
  chapters.filter(Boolean).forEach((c, ci) => {
    c.number = ci + 1;
    c.sections = [];
    for (const p of c.patterns) {
      let sec = c.sections[p.section.index];
      if (!sec) sec = c.sections[p.section.index] = { ...p.section, number: p.section.index + 1, chapter: c, patterns: [] };
      sec.patterns.push(p);
      p.chapterRef = c; p.sectionRef = sec; p.sectionNo = sec.number;
    }
    c.sections = c.sections.filter(Boolean);
    for (const sec of c.sections) {
      if (!sec.title) sec.title = sec.patterns[0].title;
      sec.patterns.forEach((p, k) => (p.itemNo = sec.patterns.length > 1 ? k + 1 : 0));
    }
  });
  const fallback = catalog.categories[0].id;
  for (const p of patterns) {
    p.kind = p.song ? 'song' : 'pattern';
    if (!p.song) p.category = catalog.patterns[p.id] || fallback;
  }
  return {
    drumMap, catalog, patterns,
    chapters: chapters.filter(Boolean),
    parts: index.parts || [],
    categories: catalog.categories,
    songs: songsOf(patterns, catalog),
    mine: myScoresChapter(drumMap),
  };
}

const slug = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[^\w\u3400-\u9fff]+/g, '-').replace(/^-|-$/g, '');

/** One entry per song: its full score (if any) first, then its lessons in course order. */
function songsOf(patterns, catalog) {
  const by = new Map();
  for (const p of patterns) {
    if (!p.song) continue;
    const key = p.song.title;
    if (!by.has(key)) by.set(key, []);
    by.get(key).push(p);
  }
  return [...by.entries()].map(([title, list]) => {
    const full = list.find((p) => p.song.sync) || null;
    const lessons = list.filter((p) => p !== full);
    const main = full || lessons[0];
    const bpm = Math.round(full?.song.sync.bpm || main.tempo?.bpm || 0);
    const song = {
      id: slug(title), title, artist: main.song.artist, genre: catalog.songs[title]?.genre || main.style,
      cover: catalog.songs[title]?.cover || null, // optional album artwork, e.g. "covers/levitating.jpg"
      color: catalog.songs[title]?.color || null, // its own colour, [dark theme, light theme] (tools/song-colors.py)
      difficulty: main.difficulty, bpm, full, lessons, main, items: full ? [full, ...lessons] : lessons,
    };
    list.forEach((p) => (p.songRef = song));
    if (full) for (const p of lessons) if (!p.song.sync) p.song.sync = lessonSync(p, full);
    return song;
  });
}

/**
 * Play with song for a lesson that is a real passage of its song: its bars are labelled
 * "(bar N)", N counting up one at a time through the full score. The lesson's timing is
 * read off the full score's sync (each bar's time, so a drifting recording stays right).
 * Lessons whose bars come from different places in the song get none (null).
 */
function lessonSync(p, full) {
  const fs = full.song.sync, fm = full.model, lm = p.model;
  if (!fm || !lm) return null;
  const bars = (p.json.measures || []).map((m) => Number(/\(bar (\d+)\)\s*$/.exec(m.label || '')?.[1]));
  if (!bars.length || bars.some((n, i) => !(n >= 1) || (i && n !== bars[i - 1] + 1))) return null;
  const first = bars[0], last = bars[bars.length - 1];
  if (last > fm.measures.length) return null;
  const tickOfBar = (n) => (n <= fm.measures.length ? fm.measures[n - 1].startTick : fm.totalTicks);
  const spt = 60 / ((fs.bpm || fm.tempo.bpm) * fm.unitTicks);
  // The full score's downbeat times as [{ tick, t }] (as song-sync.js reads them), or a straight line.
  const pts = Array.isArray(fs.points) && fs.points.length >= 2
    ? fs.points.map(([bar, t]) => ({ tick: bar <= fm.measures.length ? fm.measures[bar - 1].startTick
      : fm.totalTicks + (bar - fm.measures.length - 1) * fm.measures[fm.measures.length - 1].ticks, t })) : null;
  const timeAt = (tick) => {
    if (!pts) return fs.start + tick * spt;
    let i = 0;
    while (i < pts.length - 2 && tick >= pts[i + 1].tick) i++;
    return pts[i].t + ((tick - pts[i].tick) * (pts[i + 1].t - pts[i].t)) / (pts[i + 1].tick - pts[i].tick);
  };
  const t0 = timeAt(tickOfBar(first)), t1 = timeAt(tickOfBar(last + 1));
  const ticks = tickOfBar(last + 1) - tickOfBar(first);
  const sync = { start: +t0.toFixed(3), bpm: +((60 * ticks) / ((t1 - t0) * lm.unitTicks)).toFixed(2), hideVideo: fs.hideVideo ?? true, fromFull: true };
  if (pts) sync.points = bars.map((n, i) => [i + 1, +timeAt(tickOfBar(n)).toFixed(3)]).concat([[bars.length + 1, +t1.toFixed(3)]]);
  return sync;
}

export function toEntry(json, drumMap, extra) {
  let model = null, error = null;
  try { model = compilePattern(json, drumMap); } catch (e) { error = e.message; console.error(json.id, e); }
  return { ...extra, id: json.id, title: json.title, difficulty: json.difficulty, style: json.style,
    description: json.description, tempo: json.tempo, timeSignature: json.timeSignature || '4/4',
    song: json.song || null, json, model, error };
}

/** The My Scores chapter, rebuilt from this device's storage (see my-scores.js). */
export function myScoresChapter(drumMap) {
  const chapter = { id: 'mine', title: 'My Scores', mine: true,
    intro: 'Full scores you import for your own practice. They are stored only on this device and are never uploaded or shared.' };
  const patterns = readMyScores().map((json, i) => ({ ...toEntry(json, drumMap, { chapter }), mine: true, number: i + 1 }));
  return { ...chapter, patterns };
}
