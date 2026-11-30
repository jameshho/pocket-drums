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
  "difficulty": 4,                  // 1–10
  "style": "R&B",
  "description": "…",
  "focus": ["Ghost notes", "…"],
  "tempo": { "bpm": 88, "unit": "q" },   // unit: "q", "q." (dotted quarter), "8", "h"
  "timeSignature": "4/4",
  "grouping": [2, 2, 3],            // optional beat grouping for x/8 meters (in eighths)
  "measures": [ … ]
}
```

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
