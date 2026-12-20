// The small print of a score, for the coach (ui/learn-mode.js; docs/learn-song-coach.md,
// "The small details"): finds the notes a learner may not know how to read, count or play
// (an open hi-hat and when it closes, a beat split in three, uneven sixteenths, a flam…)
// and says each one in a few short lines, with a picture of the beat it falls in.
//
//   detailsOf(model)          → [{ id, name, tag, what, play, tip, where: [{ bar, z, pic }] }]
//     (z: the bar it ends in, the next one when an open hi-hat is shut there)
//   placeDetails(steps, list) → { [id]: index of the step that teaches it }
//
// pic: { labels: ['1', 'e', …], beats: [slot indexes a beat starts on], rows: [{ name, cells }] };
// a cell is '' or one of: hit, small (a quiet hit), big (a loud one), open, shut, up, down.
// Plain data, no DOM: the same on every visit, so "already taught" can be saved by id.

import { TPQ } from './pattern.js';

const SIX = ['', 'e', '&', 'a'];
const TRIP = ['', 'trip', 'let'];
const SEXT = ['', 'trip', 'let', '&', 'trip', 'let'];
const HAT = new Set(['hh', 'hf', 'ho', 'hp']);

/** What the coach says. what: how it looks and what it is; play: how to do it; tip: when it isn't sitting yet. */
const TEXT = {
  'trip-even': { name: 'Triplet', tag: '3', what: 'Three notes under a 3: one beat split into three equal parts. Say “1 trip let, 2 trip let”, every word the same length.', play: 'All three notes are even, so don’t rush the first two. Say “trip let” out loud as you hit them.', tip: 'If it sounds like “quick-quick-slow”, the first two are too fast. Spread them over the whole beat.' },
  'trip-gap': { name: 'Long-short triplet', tag: '3', what: 'A beat split into three, with the middle part left out: long, short. It isn’t two even halves. That uneven pair is the shuffle, or swing, feel.', play: 'Say “1 trip let” and play only on “1” and “let”. The short note sits right up against the next beat.', tip: 'Whisper the “trip” you’re leaving out. Without it, the pair slides back to even eighths.' },
  'trip-part': { name: 'Triplet with a gap', tag: '3', what: 'The beat is still split into three equal parts, but not every part has a note. The rest under the 3 is one of the parts, so it’s counted too.', play: 'Say all of “1 trip let” and play only the filled parts. The silent part takes exactly as long as a note.', tip: 'Tap all three parts on your leg first, then take away the silent one.' },
  'trip-split': { name: 'Triplet with a quick pair', tag: '3', what: 'A triplet beat that isn’t even: one long note over the first two parts, then the last part cut into two quick notes.', play: 'Hold “1 trip”, then fit both quick notes into “let”. They lead straight into the next beat.', tip: 'Play it as plain long-short first. Then double the short note.' },
  'trip-quarter': { name: 'Triplet over two beats', tag: '3', what: 'Three even notes spread across two beats. Only the first lands on a beat: the other two fall either side of the next one.', play: 'Count “1 trip let 2 trip let” and play every second word: “1”, “let”, “trip”. Keep your foot on the beat.', tip: 'Let the three notes float evenly. If the second one lands on the beat, it’s late.' },
  'trip-16': { name: 'Sixteenth triplet', tag: '3', what: 'Three quick notes inside half a beat. It takes the same time as two normal sixteenths.', play: 'Aim for the note after the three. Start them on time, keep them small, and let them run into it.', tip: 'Slow it right down and count “& trip let” until the three are even.' },
  sextuplet: { name: 'Six in a beat', tag: '6', what: 'Six even notes in one beat: two triplets back to back. Say “1 trip let & trip let”.', play: 'Alternate your hands, right left right left right left. “1” and “&” each start a group of three.', tip: 'Feel it as two groups of three, with the second group starting exactly on “&”.' },
  'six-all': { name: 'Sixteenth notes', tag: '1e&a', what: 'One beat split into four equal notes, joined by two beams. Say “1 e & a”.', play: 'Keep all four the same length and volume. The number and the “&” are where you’d play normal eighths.', tip: 'Count out loud. When the counting is even, the hands follow.' },
  'six-023': { name: 'Uneven three: long-short-short', tag: '1 &a', what: 'Three notes in a beat, but not a triplet. The beat is split into four, and the “e” is skipped: one long note, then two quick ones.', play: 'Say “1 … & a”. The first note lasts as long as the other two together.', tip: 'If all three sound even, it has turned into a triplet. Wait longer after the first note.' },
  'six-012': { name: 'Uneven three: short-short-long', tag: '1e&', what: 'Three notes in a beat, but not a triplet. The beat is split into four, and the “a” is skipped: two quick notes, then a long one.', play: 'Say “1 e & …”. Play the first two close together, then leave room before the next beat.', tip: 'Don’t rush into the next beat. The gap after “&” is part of the rhythm.' },
  'six-013': { name: 'Uneven three: short-long-short', tag: '1e a', what: 'Three notes in a beat, but not a triplet. The beat is split into four, and the “&” is skipped, so the middle note is the long one.', play: 'Say “1 e … a”. Think “&” silently in the gap, then catch the “a” just before the next beat.', tip: 'Whisper the missing “&”. It keeps the last note from coming early.' },
  'six-03': { name: 'Dotted pair', tag: '1 a', what: 'A dotted note and a short one. The dot makes a note half as long again, so the first fills three quarters of the beat and the second gets the last quarter.', play: 'Say “1 e & a” and play on “1” and “a”. The short note belongs to the beat that’s coming.', tip: 'If it feels lazy, the second note is early. Wait for the “a”.' },
  'six-23': { name: 'Notes after the beat', tag: '&a', what: 'The beat itself is empty. Two quick notes follow on “& a” and lead into the next beat.', play: 'Breathe in on the beat, then play “& a”.', tip: 'Tap your foot on the empty beat, so you know where the two notes start from.' },
  'six-off': { name: 'Off-beat sixteenths', tag: 'e a', what: 'The beat is split into four, with notes on the in-between parts, “e” or “a”, and gaps where you’d expect one.', play: 'Say the whole “1 e & a” and play only the filled parts.', tip: 'Play all four quietly first. Then leave out the ones that aren’t written.' },
  thirty: { name: 'Thirty-second notes', tag: '32', what: 'Three beams: eight notes to a beat, twice as fast as sixteenths. Here they’re a quick burst, not a whole beat to count.', play: 'Let the sticks bounce, with small strokes from the wrists. Aim for the note the burst runs into.', tip: 'Play the burst as single slower notes first, then double each one.' },
  'kick-double': { name: 'Double kick', tag: 'kk', what: 'Two kicks a sixteenth apart, the quarter of a beat between “&” and “a”, for example. The hand only plays along with one of them.', play: 'Keep your heel light and let the pedal bounce into the second one. Don’t press it into the head.', tip: 'Play just the kicks and say the count. Add the hands when the feet are easy.' },
  'kick-between': { name: 'Kick between the hands', tag: 'k', what: 'This kick falls on an “e” or an “a”, where no hand plays. It sits in the gap between two hand notes.', play: 'Keep the hand steady and drop the kick into the gap. Hand, foot, hand.', tip: 'Tap it on your knees first: hand on one, foot on the floor, evenly.' },
  'open-hh': { name: 'Open hi-hat', tag: 'o', what: 'A small “o” over the x means an open hi-hat. It rings until the next hi-hat note shuts it, so when you close it matters as much as when you open it.', play: 'Lift your toes just as the stick lands, then press the pedal down exactly on the next hi-hat note. You should hear “tsss-t”.', tip: 'If it only clanks, lift a little earlier. If it keeps ringing, your foot is closing late.' },
  'open-foot': { name: 'Open hi-hat, shut by foot', tag: 'o', what: 'The “o” means an open hi-hat. Here the foot shuts it alone, where an x is written under the staff: no stick on that one.', play: 'Lift your toes as the stick lands, let it ring, then press the pedal down on the x. The “chick” is a note too.', tip: 'Practise only the foot: up on the “o”, down on the x.' },
  'open-wash': { name: 'Open hi-hat all the way', tag: 'oo', what: 'An “o” over every hi-hat note: it stays open and the notes ring into each other. This is the loud, splashy sound of a chorus.', play: 'Rest your foot lightly on the pedal so the cymbals just touch. Hit the edge with the side of the stick.', tip: 'Too thin? You’ve opened it too far. Let the cymbals brush each other.' },
  'half-open': { name: 'Half-open hi-hat', tag: 'ø', what: 'A circle with a line through it means half open: the cymbals just touch and sizzle.', play: 'Ease the pedal up a little, without lifting your foot off it.', tip: 'Listen for a sizzle. A ring means it’s too open, a tick means it’s shut.' },
  'hat-foot': { name: 'Hi-hat with the foot', tag: 'x', what: 'An x below the staff is the hi-hat pedal: you close it with your left foot and don’t use a stick.', play: 'Press down quickly for a clean “chick”, and lift again straight after.', tip: 'Play it along with a steady count before you add the hands.' },
  ghost: { name: 'Ghost notes', tag: '( )', what: 'A note in brackets is a ghost note: so quiet that you feel it more than hear it.', play: 'Start with the stick an inch or two above the drum and just let it drop. Keep the main snare hits loud.', tip: 'If you can hear it clearly over the hi-hat, it’s too loud.' },
  flam: { name: 'Flam', tag: 'fl', what: 'The tiny note in front of the main one makes a flam. Two sticks land almost together and sound like one fat hit. The tiny note has no count of its own.', play: 'Hold one stick low and the other high, and drop both at once. The low one lands first, softly. The high one lands on the beat.', tip: 'Two separate hits? Bring the sticks closer together. One flat hit? Keep the low stick lower.' },
  drag: { name: 'Drag', tag: 'dr', what: 'Two tiny notes in front of the main one make a drag: a quick, soft double bounce into the hit.', play: 'Let one stick bounce twice, very low, then hit the main note with the other hand, on the beat.', tip: 'Don’t try to hit the two small notes one by one. Let them bounce.' },
  buzz: { name: 'Buzz stroke', tag: 'z', what: 'A z on the stem means a buzz: the stick is pressed in so it bounces many times.', play: 'Squeeze the stick lightly as it lands and let it buzz on the drum. Change hands so the buzzes join up.', tip: 'Press less. Too much pressure kills the bounce.' },
  accent: { name: 'Accent', tag: '>', what: 'The “>” is an accent: play that note louder than the ones around it.', play: 'Start the stick higher for the accent, and keep the other notes low.', tip: 'Make the quiet notes quieter instead of hitting the accent harder.' },
  'cross-stick': { name: 'Cross-stick', tag: 'x', what: 'An x on the snare line is a cross-stick: a dry click from the rim.', play: 'Lay the stick across the drum with your palm on the head, and knock the other end on the rim.', tip: 'Slide the stick along until the click is at its fullest, and remember that spot.' },
  rimshot: { name: 'Rimshot', tag: '/', what: 'A slash through the snare note is a rimshot: the stick hits the head and the rim together, for a loud crack.', play: 'Drop your hand a little so the stick lands flat across the head and the rim.', tip: 'If you only get the rim, raise your hand slightly.' },
  bell: { name: 'Ride bell', tag: '◆', what: 'A diamond on the ride line is the bell: the dome in the middle of the cymbal. It’s a clear ping that cuts through.', play: 'Hit the dome with the side of the stick, not the tip.', tip: 'Move your whole arm to the bell. Don’t reach for it with the wrist.' },
  push: { name: 'Early crash', tag: '&!', what: 'This crash comes before the beat, not on it, and the beat after it is left empty. It’s called a push.', play: 'Count through it. Hit the crash, then say the empty beat out loud so you don’t come back in too soon.', tip: 'Keep your foot or your voice going on the beats. The crash moves, the beat doesn’t.' },
  'odd-bar': { name: 'A bar of another length', tag: '', what: '', play: 'Count this bar out loud, and start the next “1” straight after its last beat.', tip: 'Loop the count with no sticks first, until the early “1” stops surprising you.' },
};

/** Most surprising first: which details a step with many of them teaches first. */
const ORDER = ['odd-bar', 'trip-even', 'trip-gap', 'trip-quarter', 'trip-part', 'trip-split', 'trip-16', 'sextuplet', 'six-all', 'six-023', 'six-012', 'six-013', 'six-03', 'six-23',
  'six-off', 'open-hh', 'open-foot', 'open-wash', 'half-open', 'push', 'flam', 'drag', 'ghost', 'kick-double', 'kick-between', 'cross-stick', 'thirty', 'hat-foot', 'bell', 'rimshot', 'accent', 'buzz'];

export function detailsOf(model) {
  const found = new Map();
  const add = (id, bar, pic = null, z = bar) => {
    let d = found.get(id);
    if (!d) found.set(id, d = { id, ...TEXT[id], where: [] });
    if (d.where.at(-1)?.bar !== bar) d.where.push({ bar, z: Math.min(z, model.measures.length - 1), pic });
  };
  // Every hi-hat note in the song, in order: what shuts an open one may be in the next bar.
  const hats = model.events.filter((e) => HAT.has(e.code)).sort((a, b) => a.tick - b.tick);
  const usual = mostCommon(model.measures.map((m) => m.ts.str));

  model.measures.forEach((m, bar) => {
    const voice = (v) => m.voices[v].items.filter((it) => !it.rest);
    const hands = voice('hands'), feet = voice('feet');
    const all = [...hands, ...feet];
    if (!all.length) return;
    if (m.ts.str !== usual && m.showTimeSig) {
      add('odd-bar', bar);
      const d = found.get('odd-bar');
      if (!d.what) { d.name = `A bar of ${m.ts.str}`; d.tag = m.ts.str; d.what = `This bar is in ${m.ts.str}, not ${usual} like most of the song, so the next “1” comes at a different time.`; }
    }

    // ---- Threes and sixes ----
    const wide = new Set(); // notes of a triplet over two beats: off the beat, but no push
    const halves = new Map(); // half-beat triplets can be shared between hands and feet
    for (const [v, notes] of [['hands', hands], ['feet', feet]]) {
      const items = m.voices[v].items;
      for (const t of m.voices[v].tuplets) {
        const g = items.slice(t.start, t.start + t.count), start = g[0].offset;
        const len = Math.round(g.reduce((s, x) => s + x.ticks, 0));
        const on = g.filter((x) => !x.rest).map((x) => x.offset - start);
        if (!on.length) continue;
        if (near(len, TPQ * 2) && t.num === 3) { g.forEach((x) => wide.add(x)); if (on.length > 1) add('trip-quarter', bar, pic(m, start, 6, 2, TRIP, hands, feet)); continue; }
        if (near(len, TPQ / 2) && t.num === 3) { halves.set(start, [...(halves.get(start) || []), ...on]); continue; }
        if (!near(len, TPQ)) continue;
        if (t.num === 6) { add('sextuplet', bar, pic(m, start, 6, 1, SEXT, hands, feet)); continue; }
        if (t.num !== 3) continue;
        const slots = on.map((x) => (x * 3) / TPQ);
        const key = slots.map((x) => (near(x, Math.round(x), 0.01) ? Math.round(x) : '+')).join('');
        if (key === '0') continue; // one note on the beat: nothing to count
        if (key.includes('+')) add('trip-split', bar, pic(m, start, 6, 1, SEXT.map((x, i) => (i % 2 ? '' : TRIP[i / 2])), hands, feet));
        else add(key === '012' ? 'trip-even' : key === '02' ? 'trip-gap' : 'trip-part', bar, pic(m, start, 3, 1, TRIP, hands, feet));
      }
    }
    for (const [start, on] of halves) {
      if (new Set(on.map((x) => Math.round((x * 6) / TPQ))).size > 1) add('trip-16', bar, pic(m, start - (start % TPQ), 6, 1, SEXT, hands, feet));
    }

    // ---- Beats split in four ----
    if (!m.compound) {
      for (const g of m.groups) {
        if (!near(g.length, TPQ)) continue;
        const inBeat = (list) => list.filter((x) => x.offset >= g.start && x.offset < g.start + TPQ);
        const h = inBeat(hands), f = inBeat(feet).filter((x) => x.hits.some((y) => y.code === 'k'));
        if ([...h, ...f].some((x) => x.tuplet != null)) continue;
        if (h.some((x) => x.duration === '32')) { add('thirty', bar, pic(m, g.start, 8, 1, ['', '', 'e', '', '&', '', 'a', ''], hands, feet)); continue; }
        const four = () => pic(m, g.start, 4, 1, SIX, hands, feet);
        const key = [...new Set(h.map((x) => ((x.offset - g.start) * 4) / TPQ))].join('');
        if (/[13]/.test(key)) add({ '0123': 'six-all', '023': 'six-023', '012': 'six-012', '013': 'six-013', '03': 'six-03', 23: 'six-23' }[key] || 'six-off', bar, four());
        const hs = new Set(h.map((x) => x.offset)), ks = f.map((x) => x.offset);
        if (ks.some((x, i) => i && ks[i] - ks[i - 1] <= TPQ / 4)) add('kick-double', bar, four());
        else if (ks.some((x) => (x - g.start) % (TPQ / 2) !== 0 && !hs.has(x))) add('kick-between', bar, four());
      }
    }

    // ---- The hi-hat, open and shut ----
    for (const it of all) {
      for (const x of it.hits) {
        if (x.code === 'hf') add('half-open', bar);
        if (x.code === 'hp' && !found.get('hat-foot')?.where.some((w) => w.bar === bar)) {
          const prev = hats.findLast((e) => e.tick < it.tick);
          if (prev?.code !== 'ho') add('hat-foot', bar);
        }
        if (x.code !== 'ho') continue;
        const k = hats.findIndex((e) => e.code === 'ho' && e.tick === it.tick);
        const next = hats.slice(k + 1).find((e) => e.tick > it.tick);
        if (!next || next.code === 'ho') { if (next && hats.filter((e) => e.code === 'ho' && e.tick >= m.startTick && e.tick < m.startTick + m.ticks).length >= 3) add('open-wash', bar); continue; }
        if (hats.slice(0, k).findLast((e) => e.tick < it.tick)?.code === 'ho') continue; // the end of a wash
        if (next.tick - it.tick > TPQ * 2) continue; // rings on: nothing shuts it nearby
        add(next.code === 'hp' ? 'open-foot' : 'open-hh', bar, hatPic(m, it.offset, next.tick - m.startTick, next.code === 'hp'), next.tick >= m.startTick + m.ticks ? bar + 1 : bar);
      }
    }

    // ---- Single notes with something extra ----
    for (const it of all) {
      for (const x of it.hits) {
        if (x.grace === 'fl') add('flam', bar);
        if (x.grace === 'dr') add('drag', bar);
        if (x.buzz) add('buzz', bar);
        if (x.ghost) add('ghost', bar, loudPic(m, hands));
        if (x.accent) add('accent', bar, loudPic(m, hands));
        if (x.code === 'sx') add('cross-stick', bar);
        if (x.code === 'sr') add('rimshot', bar);
        if (x.code === 'rb') add('bell', bar);
      }
      // A crash off the beat with nothing on the beat after it.
      if (!m.compound && it.hits.some((x) => x.code === 'cr') && it.offset % TPQ !== 0 && !wide.has(it)) {
        const beat = Math.ceil(it.offset / TPQ) * TPQ;
        const after = model.notes.some((n) => !n.rest && n.tick === m.startTick + beat);
        if (!after && m.startTick + beat < model.totalTicks) add('push', bar, beat >= m.ticks ? null : it.tuplet != null ? pic(m, beat - TPQ, 6, 2, TRIP, hands, feet) : pic(m, beat - TPQ, 8, 2, SIX, hands, feet), beat < m.ticks ? bar : bar + 1);
      }
    }
  });
  return [...found.values()].sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id));
}

/** How many new details a step takes on before the rest wait for a later one. */
const ROOM = { groove: 2, spot: 2, join: 1, segment: 3 };

/**
 * Which step teaches each detail: the first one whose bars have it and that has room; with
 * no room anywhere, the last one that has it. A detail only the whole song has goes there.
 */
export function placeDetails(steps, list) {
  const load = steps.map(() => 0), home = {};
  for (const d of list) {
    const can = steps.map((s, i) => i).filter((i) => steps[i].kind !== 'full' && inRange(d, steps[i].a, steps[i].z));
    const i = can.find((k) => load[k] < (ROOM[steps[k].kind] ?? 1)) ?? can.at(-1) ?? steps.findIndex((s) => s.kind === 'full');
    home[d.id] = i;
    if (i >= 0) load[i]++;
  }
  return home;
}

export const inRange = (d, a, z) => d.where.some((w) => w.bar >= a && w.z <= z);

// ---------- The pictures ----------

/** `beats` beats from `start`, in `slots` slots: where the hands and the feet play. */
function pic(m, start, slots, beats, words, hands, feet) {
  const len = (TPQ * beats) / slots, per = slots / beats;
  const first = Math.floor(start / TPQ);
  const at = (list) => Array.from({ length: slots }, (_, i) => (list.some((x) => near(x.offset, start + i * len)) ? 'hit' : ''));
  const rows = [{ name: 'Hands', cells: at(hands) }, { name: 'Feet', cells: at(feet) }].filter((r) => r.cells.some(Boolean));
  return { labels: Array.from({ length: slots }, (_, i) => (i % per === 0 ? String(first + i / per + 1) : words[i % per] || '')), beats: Array.from({ length: beats }, (_, i) => i * per), rows };
}

/** From the open note to the one that shuts it: the stick (or only the foot), and the foot's up and down. */
function hatPic(m, open, shut, byFoot) {
  if (m.compound || open % (TPQ / 4) || shut % (TPQ / 4)) return null;
  const fine = open % (TPQ / 2) || shut % (TPQ / 2);
  const len = fine ? TPQ / 4 : TPQ / 2, per = TPQ / len;
  const from = open - (open % TPQ), slots = Math.max(per, Math.ceil((shut + 1 - from) / len));
  const word = (i) => { const t = from + i * len, beat = Math.floor(t / TPQ); return t % TPQ ? SIX[((t % TPQ) * 4) / TPQ] : t >= m.ticks ? String(Math.round((t - m.ticks) / TPQ) + 1) : String(beat + 1); };
  const cells = (o, s) => Array.from({ length: slots }, (_, i) => (i === (open - from) / len ? o : i === (shut - from) / len ? s : ''));
  return { labels: Array.from({ length: slots }, (_, i) => word(i)), beats: Array.from({ length: slots }, (_, i) => i).filter((i) => i % per === 0), rows: [{ name: 'Stick', cells: cells('open', byFoot ? '' : 'shut') }, { name: 'Foot', cells: cells('up', 'down') }] };
}

/** The bar's snare in sixteenths, loud and quiet. Nothing when it has triplets or faster notes. */
function loudPic(m, hands) {
  if (m.compound || m.ticks > TPQ * 4) return null;
  const sn = hands.filter((x) => x.hits.some((y) => y.code === 's' || y.code === 'sr'));
  if (!sn.length || sn.some((x) => x.offset % (TPQ / 4))) return null;
  const slots = m.ticks / (TPQ / 4);
  const cells = Array.from({ length: slots }, (_, i) => {
    const h = sn.find((x) => x.offset === (i * TPQ) / 4)?.hits.find((y) => y.code === 's' || y.code === 'sr');
    return !h ? '' : h.ghost ? 'small' : h.accent ? 'big' : 'hit';
  });
  return { labels: Array.from({ length: slots }, (_, i) => (i % 4 ? SIX[i % 4] : String(i / 4 + 1))), beats: Array.from({ length: slots / 4 }, (_, i) => i * 4), rows: [{ name: 'Snare', cells }] };
}

const near = (a, b, e = 2) => Math.abs(a - b) < e;
function mostCommon(list) {
  const n = new Map();
  for (const x of list) n.set(x, (n.get(x) || 0) + 1);
  return [...n].sort((a, b) => b[1] - a[1])[0]?.[0];
}
