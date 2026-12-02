# Pocket — drum practice

An offline-first drum practice PWA for phones, iPads and desktops. It has 203
lessons organised into a 16-unit course and rated on one 10-level difficulty scale, engraved drum notation with
synced highlighting, a sampled acoustic kit, tempo from 30 to 240 BPM, bar
looping, count-in, a metronome, a mixer and a speed trainer.

## Library

The sidebar (collapsible on desktop, a drawer on phones) has five sections:

- **Home**: Continue (the last lesson practiced and the next one in the course),
  **Favorites** (tap the heart on any card or in a lesson's header) and
  **Recently practiced** (a lesson counts once playback starts).
- **Patterns**: every lesson without a song, in five categories: Fundamentals,
  Grooves, Fills, Rudiments, and Coordination & Techniques. Cards show the
  difficulty, the main technique and the number of bars.
- **Songs**: one card per song (its full score, plus its section lessons in the
  sidebar once opened), grouped by genre, artist, difficulty or tempo. Cards
  show the artist, difficulty, genre and original BPM.
- **Course**: the 16 units in four parts, with an outline and progress. Each
  unit states its goal and explains its new concepts before its lessons. It
  lists the same patterns and songs as the other pages; nothing is copied.
- **My Scores**: scores you import (see below).

Each page has search (press `/`), filters (category, genre, level) and a sort or
group-by menu. Categories and genres live in `data/catalog.json`. The ▶ on each
card plays the first two bars, so you can hear a pattern before opening it.
Previous / next and the sidebar list in a lesson follow the page it was opened
from.

Difficulty is 1–10 everywhere, in five tiers: Beginner (1–2), Elementary (3–4),
Intermediate (5–6), Advanced (7–8) and Expert (9–10). The indicator shows the
tier as five bars, then the level.

## Practice

The header holds the title, artist or category, difficulty, a favorite button,
the view selector, the settings menu (about this lesson, counting, sticking,
symbol legend and notation size) and previous / next. Under it, a slim strip
shows a pattern's techniques and the **Speed trainer**, a song lesson's song
and a link to its full score, or a full song's sections and **Play with song**.

The toolbar at the bottom keeps play / pause, restart, loop and metronome, and
the tempo in large numbers (type a value, use − / +, or the slider on wide
screens). Under the tempo is the pattern's written tempo, or the song's original
BPM; tap it to go back to it. **⋯** opens count-in, the speed trainer and the
mixer (with Mute all). A thin bar along the top of the toolbar shows progress
through the whole piece and the loop range; tap or drag it to move. In the score
a gold line marks the note playing, the bar playing is shaded, and bars outside
the loop range fade.

While playing, tap anywhere in the score to jump to the nearest beat. While
stopped, tap a first and last bar, or drag across bars, to choose what to loop;
the × on the Loop button goes back to all bars. On a full song, **Full song**
plays everything and each section button (Intro, Verse, Chorus…) loops that
section from its first bar; tap it again to go back to the full song.

The **Speed trainer** starts a loop slower than written (70% by default) and
adds a few BPM every couple of passes until it reaches the target tempo
(`js/ui/trainer.js`). It is off while Play with song sets the tempo.

**Focus mode** (the corners button, or `F`; `Esc` leaves) hides the sidebar,
header, lesson details and secondary settings, keeps only play, restart, loop,
metronome and tempo, keeps the line playing at the top of the screen, and keeps
the screen awake where the browser supports it (the Screen Wake Lock API). The
screen is also kept awake while playing.

Three ways to read a pattern (header selector, or press `V`):

- **Score**: notation only.
- **Score + Kit**: notation beside or above a top-down kit whose pads light up
  per hit (head, rim, bell, open/half-open hi-hat, pedals) with a ring before
  the next hit.
- **Lanes + Kit**: notes fall toward a gold hit line, one lane per drum, with the
  kick as a full-width bar. Accents are gold, ghosts are small and faded, and
  open/half hi-hat, cross-stick and bell are marked inside the note.

Keys: Space play / pause, R restart, L loop, M metronome, + / − tempo, ← / →
previous / next, V view, F focus mode.

Plain HTML, CSS and JavaScript (ES modules), with no build step. The only runtime
dependency is VexFlow, bundled locally.

## Run

```bash
python3 tools/serve.py        # http://localhost:8173 (no-cache dev server)
```

Any static file server works. On `localhost` the service worker is skipped so
edits show up immediately. Add `?sw` to the URL to test offline mode locally.

## Architecture

```
data/drum-map.json      instrument codes → kit sound + staff position/notehead, velocity rules
data/catalog.json       pattern categories and song genres for the library
patterns/*.json         pattern data (single source of truth), listed in patterns/index.json
samples/kit.json        sample map: instruments → velocity layers → round-robin files
js/core/pattern.js      compiler: pattern JSON → shared timing model (measures, notes, events, beats)
js/core/repo.js         loads drum map, catalog + patterns; builds categories, songs and paths
js/audio/engine.js      Web Audio engine: layered/round-robin samples, hi-hat choke, mixer, room
js/audio/transport.js   look-ahead scheduler: tempo, looping, count-in, metronome, position
js/notation/renderer.js VexFlow engraving + counting/sticking/dynamics + highlight/loop display
js/visual/kit-view.js   top-down kit with per-zone hit glows
js/visual/lanes-view.js falling-note lanes (canvas)
js/ui/views.js          library pages, cards, rows and the difficulty indicator
js/ui/*.js, js/app.js   interface: routing, practice screen, toolbar, focus mode, mixer, settings
js/ui/song-sync.js      Play with song: YouTube recording drives the transport
sw.js                   precaches everything for offline use
```

The audio engine and the notation renderer both read the same compiled model.
Each note has one id, and the transport reports the audible pattern position
(output-latency compensated), which the renderer maps to note elements.

Tempo changes only change event times. Every hit is an individual sample, so
pitch never changes.

## Beginner path

`patterns/b01-…` to `b20-…` are generated by `tools/beginner-path.py`, which
writes each groove on a beat grid. The course now spreads them over its units
(see below); the list is the order they were written in:

1. One extra kick on the 'and' of 3.
2. A kick right before the snare.
3. Quarter-note hi-hat.
4. Four on the floor.
5. Quarter-note fill.
6. Half-time.
7. Open hi-hat.
8. Motown snare.
9. Eighth-note tom fill.
10. Disco.
11. Kick pairs.
12. Syncopated snare.
13. Verse/chorus with crash-ride.
14. One-hand sixteenths.
15. Sixteenth fill.
16. Two-hand sixteenths.
17. Ride with hi-hat foot.
18. Sixteenth tom fills.
19. Shuffle.
20. Song-form finale.

Open Road, Downtown and Lantern Waltz sit at matching points in the order.

## The course

The course is one route from the first count to odd meters, set in
`patterns/index.json`: four parts, 16 units. Each unit has a goal
(`objective`), short explanations of what is new (`concepts`), skill tags and
its lessons in order. Lessons are numbered in course order, not by difficulty.
A lesson's About panel shows its unit and the unit's goal.

The order follows the sequence that graded syllabi and method books share
(RSL Rockschool and Trinity Rock & Pop grades, Alfred's Drum Method, Reed's
*Syncopation*, Stone's *Stick Control*, the Drumeo Method, the Vic Firth / PAS
rudiment tiers): pulse and counting, the eighth-note beat and kick variations,
groove–fill–groove phrases, sixteenths, the first rudiments and their use on
the kit, dynamics and accents, triplet feels, the hi-hat foot and
independence, ghost notes, then odd meters. Every part ends in songs.

| Part | Unit | Teaches |
|---|---|---|
| 1 · Foundations | 1 Pulse & Counting | quarter notes, rests, eighth notes, a beat built one limb at a time |
| | 2 First Grooves | eighth-note rock beat, kick variations, four on the floor |
| | 3 First Fills | quarter and eighth fills, short fills, crash on 1, ride, verse to chorus |
| | 4 Hi-Hat Sounds & Feel | open hi-hat, disco, half time, Motown snare, off-beat snares |
| 2 · Building Blocks | 5 Sixteenth Notes | subdivision ladder, one- and two-hand sixteenths, sixteenth fills, kicks on the 'a' |
| | 6 Sticking & Rudiments | singles, doubles, paradiddle, flams and drags, each as a fill |
| | 7 Dynamics & Accents | p and f, crescendo, moving accents, the train beat |
| | 8 Stops, Hits & Song Form | cross-stick, counting rests, hits, stabs, pushes, an eight-bar song |
| | 9 Repertoire I | Levitating, Yellow, Get Lucky, Thriller, Circles |
| 3 · Styles & Coordination | 10 A Tour of Styles | hip-hop, house, reggae, waltz (3/4), tom groove, punk |
| | 11 Triplets & Shuffle | triplets, shuffle, triplet fills, 12/8, quarter-note triplets |
| | 12 Four-Limb Independence | hi-hat foot, moving the kick or snare over an ostinato, swing, bossa nova |
| | 13 Repertoire II | Dance Monkey, 海闊天空, 红色高跟鞋, Boulevard of Broken Dreams, Eye of the Tiger, Viva la Vida, Perfect, Don't Stop Believin', Uptown Funk, Zombie, Basket Case |
| 4 · Intermediate & Beyond | 14 Ghost Notes & Funk | ghost-note control, paradiddle funk, linear playing |
| | 15 Repertoire III | Livin' On A Prayer, Dani California, Mr. Brightside, Smells Like Teen Spirit, Californication, Fly Me to the Moon, Everlong, Hysteria |
| | 16 Odd Meters & Advanced Studies | tom melodies, 7/8, 5/4, 3 against 4, half-time shuffle |

`patterns/c01-…` to `c23-…` are the core-skill lessons written for the course
(counting, subdivisions, rudiments, accents, independence, triplets, swing,
bossa nova, ghost-note control), generated by `tools/course.py`.

## Songs

The song lessons (`patterns/s01-…` to `s20-…`, generated by
`tools/song-path.py`) teach real songs. The prep patterns now sit in the units
that teach their skill, and the songs are in the three Repertoire units:

1. A **prep pattern** teaches the hard part on its own.
2. A **song drill** (marked ♪) shows that part as it appears in the song.
3. The drill's **Video** button opens the matching play-along video on
   YouTube.

Levitating goes further. After its build-up drill come four 4-bar lessons on
the parts of the song that are new at that point (rests and pickups, the ride
and tom walk-down, the bridge build, half time and the drums-out chorus),
taken from the full score by `tools/levitating-lessons.py`. Then the whole song
is a lesson of its own, **Levitating · Full Score**.

Every song now works this way: four 4-bar lessons on its hardest parts, then
**<Song> · Full Score**, the whole song from where the drums come in. Songs
that started with a single drill (Get Lucky, Thriller, Dance Monkey, Eye of the
Tiger, Livin' On A Prayer) keep it as the first step. Each full score is
written by its own script, `tools/<song>.py`, and its lessons by
`tools/<song>-lessons.py`, which takes bars from the full score; the bar
numbers in a lesson's labels are the full score's.

| Song | Full score | Lessons |
|---|---|---|
| Levitating | 86 bars | rests and pickups, ride and tom walk-down, bridge build, half time |
| Get Lucky | 118 bars | ride intro, verse snare run, tom pickups, breakdown |
| Thriller | 161 bars | intro stabs, groove fills, bridge, coda |
| Yellow | 87 bars | open hi-hat intro, verse groove, chorus and its stop, tom fill and outro |
| Dance Monkey | 78 bars | verse grooves, into the chorus, chorus fills, last chorus |
| Eye of the Tiger | 99 bars | intro stabs, intro fills, verse fills, last-chorus fill |
| 海闊天空 | 68 bars | verse to pre-chorus, build, chorus and open hi-hats, last-chorus fills |
| 红色高跟鞋 | 71 bars | verse grooves, pre-chorus 'a'-of-2 snare, last-chorus 16th hi-hat and stop, flam/drag and double-tom fills |
| Boulevard of Broken Dreams | 84 bars | verse groove, chorus, bridge stabs, chorus endings |
| Viva la Vida | 117 bars | verse cross-stick, build, chorus toms, bridge fills |
| Livin' On A Prayer | 110 bars | intro and verse, chorus, hits and pushes, build with 3/4 triplets |
| Dani California | 113 bars | verse groove, pre-chorus run, chorus, sextuplet fill and outro |
| Zombie | 104 bars | intro & crash pushes, cross-stick verse, instrumental riff, last chorus |
| Mr. Brightside | 128 bars | verse groove, pre-chorus toms into the chorus, stop & snare-tom fill, bridge build |
| Uptown Funk | 128 bars | verse groove and endings, pre-chorus build, chorus sixteenths and flams, outro fills |
| Smells Like Teen Spirit | 139 bars | intro flam fill and groove, verse and pre-chorus, fill into the chorus, triplet break |
| Don't Stop Believin' | 88 bars | pre-chorus groove and toms, stop hits, ride-bell groove and build, chorus |
| Basket Case | 108 bars | verse groove and crash push, band-entrance snare fill, open hi-hat and flams, snare and tom fills |
| Perfect | 55 bars | 12/8 groove and stop, chorus fills and interlude, snare and flam fills, ride last chorus |
| Fly Me to the Moon | 72 bars | hi-hat swing, ride and triplet build, instrumental kicks and hits, snare doubles and crash triplets |
| Californication | 122 bars | verse groove, pre-chorus push & snare fill, chorus pushes & stop, tom fills & ending |
| Everlong | 151 bars | verse groove, chorus crashes every three eighths, stabs & pushes, snare build & outro |
| Circles | 89 bars | verse openings, groove & snare fill, chorus fills, bridge & pickup |
| Hysteria | 83 bars | intro & riff groove, verse groove & flam fill, syncopated chorus, builds & ending |

### Play with song

A full-song lesson with `song.sync` (see
[docs/pattern-format.md](docs/pattern-format.md)) shows **Play with song**. It
embeds the YouTube recording and locks the score and the app's drums to it
(`js/ui/song-sync.js`): the video leads and the transport follows, starting on
the exact tick and picking the video up again after buffering, pausing or
seeking. Tapping the score or a section button while it plays seeks the
recording too, and the drums re-join on the tapped beat. Loop a section and the
recording replays from one bar before it each time. The **Speed** buttons
(100%, 75%, 50%, remembered per lesson) slow the recording down, and the drums
and the shown tempo follow; the tempo − / + and slider step through the same
speeds. **App drums** mutes the app's kit so you hear only the
record, and **Sync** nudges the drums earlier or later in 0.02 s steps (saved
per lesson). A score can set `song.sync.hideVideo` to play only the sound of
the recording (every full score does). The video needs an internet connection.

[docs/song-research.md](docs/song-research.md) describes how the songs were
researched and how to add more.

## My Scores (private)

**My Scores** in the library holds full scores you import for your own
practice: tap **Import score** and pick a pattern `.json` file. Imported
scores are stored only in that browser's localStorage, on that device
(`js/core/my-scores.js`), and are never part of the published app.

## Adding patterns

1. Write `patterns/my-pattern.json` (see [docs/pattern-format.md](docs/pattern-format.md)).
2. Add the filename to a unit in `patterns/index.json`, in the place it belongs in the course.
3. Give it a category in `data/catalog.json` (or, for a new song, a genre).
4. Run `node tools/validate-patterns.mjs`, then `node tools/build-sw.mjs`.

## Replacing or upgrading samples

The app only reads `samples/kit.json`:

```json
"snare": { "channel": "snare", "pan": 0.04, "level": 0.85,
           "layers": [["snare/v1-1.flac", "snare/v1-2.flac"], ["snare/v2-1.flac"], …] }
```

Layers go from soft to loud, and each layer holds round-robin alternatives. Any
format the browser can decode works (FLAC, WAV, M4A). `tools/build-samples.mjs`
rebuilds the bundled kit from source (it needs macOS `afconvert`).

## After changing files

```bash
node tools/validate-patterns.mjs
```

```bash
node tools/build-sw.mjs
```

The second command refreshes the offline asset list and cache version.

## Licenses

- Drum samples: **Big Rusty Drums** by Karoryfer Samples, CC0 1.0. Source:
  https://github.com/sfzinstruments/karoryfer.big-rusty-drums. A subset is
  mixed (close and overhead mics) to mono FLAC.
- VexFlow 4.2.5, MIT (`vendor/vexflow/LICENSE`), including the Bravura music
  font (SIL OFL 1.1).
- Inter typeface, SIL OFL 1.1 (`fonts/LICENSE-Inter.txt`).
- Patterns, code and icons: original to this project.
