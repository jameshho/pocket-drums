# Pattern format (v1)

Each pattern is a single JSON file in `/patterns`, listed in `patterns/index.json`.
The same file drives **both** audio playback and notation, compiled by
`js/core/pattern.js` into a shared timing model. You can add a pattern without
touching application code.

```json
{
  "format": 1,
  "id": "ghost-town",              // unique, used in URLs
  "title": "Ghost Town",
  "difficulty": 4,                  // 1–10 (shown as stars)
  "style": "R&B",
  "description": "…",
  "focus": ["Ghost notes", "…"],
  "tempo": { "bpm": 88, "unit": "q" },   // unit: "q", "q." (dotted quarter), "8", "h"
  "timeSignature": "4/4",
  "grouping": [2, 2, 3],            // optional beat grouping for x/8 meters (in eighths)
  "measures": [ … ]
}
```

### Song drills

A pattern taken from a song carries an optional `song` block. The app then
shows a "Part of …" banner with a Play along link:

```json
"song": {
  "title": "Get Lucky",
  "artist": "Daft Punk",
  "part": "Groove and the pickup at the end of each phrase",   // which part of the song this is
  "video": "https://www.youtube.com/watch?v=t1NiwohhJsw",       // must be a YouTube watch URL
  "map": [                                                       // optional song map
    { "t": 22, "section": "Verse", "mark": "A", "play": "Groove + pickup" }
  ]
}
```

`map` lists the song's sections in order. `t` is the time in seconds into the
video (approximate), `mark` is the section letter shown in the video's score
(optional), and `play` says what to play, in your own words. The app doesn't
show it; it is kept as a record of the song's structure.

A score of the whole song can add `sync` to its `song` block to get **Play
with song**, which plays the score locked to the embedded video:

```json
"sync": { "start": 4.43, "bpm": 103.08 }
```

`start` is the time in seconds in the video where bar 1 begins. `bpm` is
optional: the recording's exact tempo when it differs slightly from the
written one. `"hideVideo": true` (optional) plays only the recording's sound:
the player stays on the page but is invisible. `false` shows the picture behind
the score, the falling notes and the kit while Play with song is on. To measure both, pause the video at the downbeat of an early bar
and a late bar (the video's score cursor shows it), then fit a straight line
through the two.

When the recording's tempo drifts (a band playing without a click), one
straight line can be a beat or more off somewhere in the song. Then add
`points`, the measured downbeats as `[bar, seconds]` pairs (bar numbers are
1-based; sorted by bar and time; at least two):

```json
"sync": { "start": 13.29, "bpm": 83.93, "points": [[2, 14.59], [6, 26.43], [10, 38.17], …] }
```

The app interpolates between neighbouring points, uses the first and last
segment beyond the ends, and plays the drums at each segment's tempo. Keep
`start` and `bpm` as the overall straight-line fit: the app shows that tempo
for the song, and uses it when there are no points. One point every 4–8 bars
is plenty; time them from the score cursor (see `tools/zombie.py`).

### Index (`patterns/index.json`, format 3)

```json
{ "format": 3,
  "parts": [ { "id": "foundations", "title": "Part 1 · Foundations", "level": "Beginner", "intro": "…" } ],
  "chapters": [
    { "id": "first-grooves", "part": "foundations", "title": "First Grooves",
      "skills": ["Grooves", "Coordination"],
      "intro": "One line shown in the course list.",
      "brief": { "goal": "…", "from": "…", "expect": "…", "watch": "…", "ready": "…", "next": "…" },
      "note": "The teacher's message at the top of the chapter overview.",
      "concepts": [ { "term": "Backbeat", "text": "A short explanation." } ],
      "sections": [
        { "title": "Kick variations",
          "brief": { "goal": "…", "watch": "…", "ready": "…" },
          "note": "The teacher's message for this section.",
          "patterns": ["b01-back-porch.json", "b02-lean-forward.json"] },
        { "song": "Circles", "title": "Circles",
          "brief": { "why": "…", "how": "…", "watch": "…", "ready": "…" },
          "note": "…",
          "patterns": ["s37a-circles-groove.json", "…", "s37g-circles-full.json"] }
      ] }
] }
```

A chapter is split into sections; a section is a named topic with one or more
patterns, or one song (`song` is its title) with its lessons and full score.
Sections are numbered "2.2" and their patterns "2.2a", "2.2b" in the order they
appear here. `brief.goal` is shown as the chapter's Goal and `brief.ready` as "Ready when"
(under the chapter's goal and at the end of each section); the other `brief`
lines are not shown and are the source the `note` is written from (see
[course-notes.md](course-notes.md)). Each pattern's own note is in
`data/lesson-notes.json`, keyed by pattern id: `{ "brief": { "new", "tip",
"ready" }, "note" }`.

Older indexes still load: a chapter with `patterns` and no `sections` gets one
section per pattern, and the flat `{ "format": 1, "patterns": [...] }` loads as
a single chapter.

## Measures

```json
{
  "dynamic": "mf",                  // pp p mp mf f ff (stays in effect until changed)
  "label": "Chorus",                // optional section label shown above the bar
  "timeSignature": "7/8",           // optional change of meter
  "grouping": [2, 2, 3],            // optional
  "hands": [ …entries… ],           // upper voice (stems up): cymbals, snare, toms
  "feet":  [ …entries… ],           // lower voice (stems down): kick, hi-hat pedal
  "hairpins": [{ "type": "<", "from": 4, "to": 9, "voice": "hands" }]
}
```

`{ "copy": 0, "dynamic": "f" }` repeats an earlier measure (0-based index), with
any fields overridden. Each voice must add up exactly to the bar length; the
compiler reports the measure and the actual length if it doesn't.

## Entries

An entry is a string: `"<duration> <tokens…>"`.

| Part | Meaning |
|---|---|
| `1 2 4 8 16 32` | whole … thirty-second; add `.` or `..` for dotted |
| `r` | rest |
| instrument code | one or more simultaneous hits, e.g. `8 hh s` |
| `>` suffix | accent, e.g. `s>` |
| `( )` | ghost note, e.g. `(s)` |
| `:fl` / `:dr` | flam / drag grace notes, e.g. `s>:fl` |
| `:z` | buzz (multiple-bounce) stroke, e.g. `16 s:z R`: written with a z on the stem; plays quiet, fading bounces through the note, up to about 0.4 s. Sixteenths of `:z` in alternating sticking make a closed roll |
| `@0.6` | explicit velocity 0–1, e.g. `t1@0.6` |
| `R` `L` `B` | sticking (B = both hands) |
| `pp … ff` | dynamic change from this note on |
| `*4` | repeat the entry n times |

Tuplets are objects: `{ "tuplet": "3:2", "notes": ["8 rd", "8 (s)", "8 rd"] }`
(n notes in the time of m). Durations inside are the written values, so this
supports eighth-note triplets, sextuplets (`6:4` of 16ths), quintuplets (`5:4`),
and quarter-note triplets (`3:2` of quarters).

## Instrument codes

Defined in `data/drum-map.json`, which maps each code to a kit sound and a staff
position and notehead:

| Code | Instrument | Staff |
|---|---|---|
| `k` | Kick | F4 |
| `hp` | Hi-hat pedal | D4, x |
| `s` / `sr` / `sx` | Snare / rimshot / cross-stick | C5 (normal / slashed / x) |
| `hh` / `hf` / `ho` | Hi-hat closed / half-open (ø) / open (o) | G5, x |
| `rd` / `rb` | Ride / ride bell | F5 (x / diamond) |
| `cr` | Crash | A5, x |
| `t1` `t2` `t3` | High / mid / floor tom | E5 / D5 / A4 |

Each code also has `pad`, `zone` and `lane` fields that drive the kit view
(which pad and which part of it lights up) and the falling-note lanes. A new
code only needs these three fields to appear in both views.

Velocity comes from the current dynamic (`dynamics` in the drum map), plus
`accentBoost` for accents. Ghost notes use `ghostVelocity`. Hairpins scale
velocities across the given entry range.

Validate all patterns with `node tools/validate-patterns.mjs`.
