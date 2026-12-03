# Pocket — drum practice

An offline-first drum practice PWA, designed for a phone held upright first and
scaling up to iPads and desktops. It works as an interactive reference book: 219
patterns organised into 17 chapters, each split into named sections, with engraved
drum notation and synced highlighting, a sampled acoustic kit, tempo from 30 to
240 BPM, bar looping, count-in, a metronome and a mixer. There is no completion
tracking or progress display.

## Library

The sidebar (collapsible on desktop, a drawer on phones) has five sections:

- **Home**: Continue (the last pattern played and the one after it),
  **Favorites** and **Recently practiced** (a pattern counts once playback starts).
- **Patterns**: every pattern without a song, in five categories: Fundamentals,
  Grooves, Fills, Rudiments, and Coordination & Techniques.
- **Songs**: one card per song, with a square album cover (a neutral placeholder
  until artwork is added; see `covers/README.md`), grouped by genre, artist,
  difficulty or tempo.
- **Course**: the 17 chapters in four parts, each listing its sections. A chapter
  opens its **chapter overview** (`#/c/<chapter id>`): the teacher's note, the
  goal and its "Ready when" test, the words it introduces, then every section (numbered "3.2") with its
  note and its patterns ("3.2a"), each with its own note.
- **My Scores**: scores you import (see below).

Each page has search (press `/`), filters (category, genre, level) and a sort or
group-by menu. Categories, genres and album covers live in `data/catalog.json`.
The ▶ on each card plays the first two bars.

Difficulty is 1–10, shown everywhere as five stars in half stars (level 3 = 1½
stars); the level and its tier name (Beginner … Expert) are in the tooltip.

## Practice

The practice screen keeps its header and playback controls fixed; only the
score scrolls.

The header holds back (to the pattern's section in the chapter overview), the
pattern's number and section, stars and title (with a small album cover for
songs), previous / next pattern and the settings button. On a chapter's last
pattern, Next becomes
**Next chapter** and opens that chapter's overview. ← / → do the same.

**Settings** (the sliders icon) is one overlay — a bottom sheet on phones — that
floats over the practice screen, so the layout, playback and scroll position do
not change. It holds the pattern's teaching note, Favorite, song links (full score, video), counting,
sticking, color-coded notes, notation size, count-in and the mixer. Display and
audio preferences (view, notation options, size, metronome, count-in, mixer,
loop) are saved on the device and apply to every pattern and chapter.

A slim strip under the header appears only for songs and patterns with named
parts: Full song, each part (Intro, Verse…) and **Play with song**.

The toolbar keeps play / pause, restart, loop and metronome, the tempo in large
numbers (type a value or use − / +; the written or original tempo underneath
resets it) and the three view tabs. A thin bar along its top shows the position
and loop range; tap or drag it to move. In the score a gold line marks the note
playing and bars outside the loop range fade.

While playing, tap anywhere in the score to jump to the nearest beat. While
stopped, tap a first and last bar, or drag across bars, to choose what to loop;
the × on the Loop button goes back to all bars.

The score scrolls itself: when playback reaches the second-to-last line fully on
screen, that line moves to the top so the next lines are visible ahead of time.

**Focus mode** (wide screens only: the corners button, or `F`; `Esc` leaves)
hides the sidebar and header and keeps the line playing at the top. The screen
is kept awake while playing.

Every control has a touch target of at least 44 × 44 px.

Three ways to read a pattern (the view tabs in the toolbar, or press `V`):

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
data/lesson-notes.json  the teaching note for each pattern, with the lines it was written from
patterns/*.json         pattern data (single source of truth), listed in patterns/index.json
samples/kit.json        sample map: instruments → velocity layers → round-robin files
js/core/pattern.js      compiler: pattern JSON → shared timing model (measures, notes, events, beats)
js/core/repo.js         loads drum map, catalog + patterns; builds categories, songs and chapters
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
writes each groove on a beat grid. The course now spreads them over its chapters
(see below); the list is the order they were written in:

1. One extra kick on the 'and' of 3.
2. A kick right after the snare.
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

The course is one route from the first count to the final pieces, set in
`patterns/index.json`: four parts, 17 chapters. Each chapter is split into
**sections**. A section is a named topic holding one to three patterns
("2.2 Kick variations": 2.2a Back Porch, 2.2b Lean Forward, 2.2c Heartland) or
one song with its short lessons and full score. Teaching chapters end with a
song that uses what they taught, and three **Songbook** chapters hold the other
songs, easiest first.

Every chapter, section and pattern has a **teaching note**: a short message in
a teacher's voice saying what the student already knows, what is new, what
will feel hard and what to aim for. Chapter and section notes are in
`patterns/index.json`; pattern notes are in `data/lesson-notes.json`. Each note
sits beside the labelled lines (`brief`) it was written from.
[docs/course-notes.md](docs/course-notes.md) lists them all and says how to
change one; `python3 tools/course-notes.py` regenerates it.

The order follows the sequence that graded syllabi and method books share
(RSL Rockschool and Trinity Rock & Pop grades, Alfred's Drum Method, Reed's
*Syncopation*, Stone's *Stick Control*, the Drumeo Method, the Vic Firth / PAS
rudiment tiers): pulse and counting, the eighth-note beat and kick variations,
groove–fill–groove phrases, sixteenths, the first rudiments and their use on
the kit, dynamics and accents, triplet feels, the hi-hat foot and
independence, ghost notes, then odd meters.

| Part | Chapter | Sections | Songs |
|---|---|---|---|
| 1 · Foundations | 1 Pulse & Counting | quarter notes and rests, eighth notes, your first beat | |
| | 2 First Grooves | the eighth-note beat, kick variations, quarter-note hi-hat and four on the floor, putting the kicks together | |
| | 3 First Fills | a fill in quarter notes, eighth-note fills, the ride and a change of section, your own fill | Circles |
| | 4 Hi-Hat Sounds & Feel | open hi-hat, half time, moving the snare | Yellow, Levitating |
| 2 · Building Blocks | 5 Sixteenth Notes | counting sixteenths, sixteenth hi-hats, sixteenth fills, kicks between the hats, putting it together, your own sixteenth fills | Get Lucky |
| | 6 Sticking & Rudiments | singles and doubles, the paradiddle, flams and drags (with flam taps and drag taps), rudiments as fills, five-stroke and buzz rolls | 红色高跟鞋 |
| | 7 Dynamics & Accents | loud and soft, accents and taps, the train beat | 海闊天空, Zombie |
| | 8 Stops, Hits & Pushes | hits and stops, stabs and pushes | Dance Monkey, Thriller, Don't Stop Believin' |
| | 9 Songbook I | | Boulevard of Broken Dreams, Eye of the Tiger |
| 3 · Styles & Coordination | 10 A Tour of Styles | hip-hop and a waltz, house and reggae, toms and punk | Uptown Funk, Basket Case |
| | 11 Triplets & Shuffle | counting triplets, the shuffle, twelve-eight, six-eight, quarter-note triplets, the flam accent | Perfect, Livin' On A Prayer |
| | 12 Four-Limb Independence | the hi-hat foot, a free snare, swing and bossa nova, four limbs in a song | Fly Me to the Moon |
| | 13 Songbook II | | Viva la Vida, Mr. Brightside, Smells Like Teen Spirit |
| 4 · Intermediate & Beyond | 14 Ghost Notes & Funk | ghost notes, ghost notes in a shuffle, funk stickings, both feet in a dance groove | Californication |
| | 15 Songbook III | | Dani California, Everlong, Hysteria |
| | 16 Odd Meters & Polyrhythm | first odd meters, melody and touch, seven with ghost notes, three against four | |
| | 17 Masterclass Pieces | the half-time shuffle, drags and fast runs, five-four fusion, the final piece | |

Difficulty rises by about one level per chapter, from level 1 in chapters 1 to
4 up to levels 9 and 10 in chapter 17. Which chapter a song closes is set by
`chapter` in its `tools/songs/<slug>.json`.

`patterns/c01-…` to `c34-…` are the core-skill lessons written for the course
(counting, subdivisions, rudiments, accents, independence, triplets, swing,
bossa nova, ghost-note control, first odd meters, a half-time shuffle frame),
generated by `tools/course.py`. `c27-…` to `c34-…` add skills from the graded
syllabi: two fill-your-own patterns (bars labelled "Your fill"), flam taps, drag
taps, the five-stroke and buzz rolls, a 6/8 groove and the flam accent.

## Songs

The song lessons (`patterns/s01-…` to `s20-…`, generated by
`tools/song-path.py`) teach real songs. The prep patterns now sit in the chapters
that teach their skill, and each song is one section of a chapter:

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
| BIRDS OF A FEATHER | 90 bars | main groove & verse ending, chorus & tom pickup, pickups out of the chorus, breakdown & outro |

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

[docs/adding-a-song.md](docs/adding-a-song.md) is the checklist for adding a
song, and `tools/add-song.py` does the shared edits in one step.
[docs/song-research.md](docs/song-research.md) describes how the songs were
researched, song by song.

## My Scores (private)

**My Scores** in the library holds full scores you import for your own
practice: tap **Import score** and pick a pattern `.json` file. Imported
scores are stored only in that browser's localStorage, on that device
(`js/core/my-scores.js`), and are never part of the published app.

## Adding patterns

1. Write `patterns/my-pattern.json` (see [docs/pattern-format.md](docs/pattern-format.md)).
2. Add the filename to a section of a chapter in `patterns/index.json`, in the place it belongs in the course, and give it a note in `data/lesson-notes.json` (see [docs/course-notes.md](docs/course-notes.md)).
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
