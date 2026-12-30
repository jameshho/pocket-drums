# Pocket — drum practice

An offline-first drum practice PWA, designed for a phone held upright first and
scaling up to iPads and desktops. It works as an interactive reference book: 467
patterns organised into 17 chapters, each split into named sections, with engraved
drum notation and synced highlighting, a sampled acoustic kit, tempo from 30 to
240 BPM, bar looping, count-in, a metronome and a mixer. There is no completion
tracking or progress display.

## Library

The sidebar (collapsible on desktop, a drawer on phones) has five sections:

- **Home**: Continue (a big card for the last thing practised, whose button goes back to
  the bar or the coach where you stopped, and the pattern after it),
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
- **Play**: every song and lesson to play on an electronic kit with falling
  notes (see [Play](#play) below), each with its best result.
- **My Scores**: scores you import (see below).

On an upright phone the first five are a bar at the bottom of the library (`renderTabs` in `js/ui/views.js`),
My Scores is a tile on Home, and the bar is gone while you practise. On its side a phone keeps the menu button.

A phone also has screens of its own (`js/ui/phone.js`, `css/phone.css`): the welcome, four sets of six patterns to
swipe through (`#/sets`, chosen in `js/core/sets.js`), a screen per song (`#/song/<id>`) and the end of a song.

Each page has search (press `/`), filters (category, genre, level) and a sort or
group-by menu. Categories, genres and album covers live in `data/catalog.json`.
The ▶ on each card plays the first two bars. Pattern cards draw their rhythm: one bar with
cymbals on top, drums in the middle and feet at the bottom (`beatHTML` in `js/ui/views.js`).

Difficulty is 1–10, shown everywhere as five stars in half stars (level 3 = 1½
stars); the level and its tier name (Beginner … Expert) are in the tooltip.

## Practice

The practice screen keeps its header and playback controls fixed; only the
score scrolls.

The header holds back (to the tab the pattern was opened from, such as Patterns,
Songs or Home, or else to the pattern's section in the chapter overview), the
pattern's number and section, stars and title (with a small album cover for
songs), previous / next pattern and the settings button. On a chapter's last
pattern, Next becomes
**Next chapter** and opens that chapter's overview. ← / → do the same.

**Settings** (the sliders icon) is one overlay — a bottom sheet on phones — that
floats over the practice screen, so the layout, playback and scroll position do
not change. It holds the pattern's teaching note, Favorite, song links (full score, video), counting,
sticking, color-coded notes, sheet music on paper (the score in black on cream), notation size, count-in and the mixer. Display and
audio preferences (view, notation options, size, metronome, count-in, mixer,
loop) are saved on the device and apply to every pattern and chapter.

On a phone the bar at the bottom keeps play, speed, loop and the views; the three dots open a sheet with the rest.

A lesson of one or two lines grows to fill the screen, up to one and a half times, and sits in the middle
(`_draw` in `js/notation/renderer.js`); longer scores, the coach's score and a notation size of your own are left alone.

A slim strip under the header always has **App drums on / off**. Songs and
patterns with named parts also get Full song, each part (Intro, Verse…) and
**Play with song** there.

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
- **Score + Kit**: notation beside or above the kit, seen from the drummer's seat, whose pads light up
  per hit (head, rim, bell, open/half-open hi-hat, pedals) with a ring before
  the next hit.
- **Lanes + Kit**: notes fall toward a gold hit line, one lane per drum, each
  lane tinted in its drum's color (the same colors as color-coded notes). Drums
  fall as bars and cymbals as glowing orbs; the kick is a full-width glowing bar
  and the hi-hat foot an outlined bar. Accents have a white outline, ghosts are
  small and faded. An open hi-hat is a hollow ring in ice white and a half-open
  one a half-filled orb; cross-stick and bell are marked inside the note.

Keys: Space play / pause, R restart, L loop, M metronome, U app drums on / off, + / − tempo, ← / →
previous / next, V view, F focus mode.

### Electronic kit (Chrome and Edge)

Plug an electronic kit into the computer by USB and press the kit button next to
the metronome. The browser asks once for MIDI access; after that the kit
reconnects by itself. The button is hidden in browsers without Web MIDI (Safari,
Firefox).

- **Pad check** (once): hit each drum when asked, so the app knows which pad is
  which. Skip any drum the kit doesn't have.
- **Timing calibration** (once): sixteen snare notes fall in Drum Hero's lanes
  at 80 BPM; hit each one as it reaches the line. The app takes how early or
  late you were on average (the median, so a stray hit doesn't count) and
  shifts your hits by that before scoring. It works with the kit or the keyboard,
  from the kit panel or Drum Hero's setup card.
- **Hit timing**: if on-time hits keep scoring early or late (Bluetooth
  headphones often do this), the `− +` beside the timing meter, or Settings →
  Audio → Hit timing, shifts your hits 5 ms a tap (1 ms with Shift) before
  they're scored. `+` counts them earlier. It works for the kit and the keyboard.
- **Score my playing**: while a pattern plays, each note turns green (on time,
  within 50 ms) or orange with an arrow (early or late); a missed note keeps
  its usual colour. A red
  cross marks a hit on a drum that wasn't asked for. The lanes view shows the
  same colours at the hit line: a hit note bursts in its drum's color with a
  word over it (Perfect within 50 ms, in gold with a slash; Good within 100 ms;
  else Early in red or Late in blue, with how many ms off), a missed note turns grey
  and a wrong drum flashes its lane red. The windows are forgiving on purpose,
  like a rhythm game: a hit counts from 150 ms early to 200 ms late. At the
  sides, the score, the multiplier (one step up every 10 hits in a row, to ×4),
  the streak (notes in a row without a miss or a wrong hit) and the accuracy;
  banners mark streak milestones, and a long streak's end says so; at the top, a timing
  meter with the last 16 hits and how early or late they run on average.
- **Computer keyboard as a kit**, for trying all this without a kit: while a
  lesson or song plays, the home row runs left to right like the lanes: A hi-hat,
  S crash, D snare, G tom 1, H tom 2, J floor tom and K ride; B is the kick and
  C the hi-hat pedal. Each key plays its drum and shows in a keycap under its
  lane. None of them is a shortcut, so F, V and the rest keep working. Space still starts and pauses, and when nothing
  plays the letters do their usual jobs. Drum Hero's setup card offers it too.
- Turn **App drums** off (over the score, or U) to hear only the kit and the click.
- After each pass (or when you stop) a line sums it up: the share on time, any
  drum that leans early or late, misses, extras and the hardest bar. The best
  full pass per lesson is kept.

With Play with song on, hits are scored against the recording as it is heard.
Dynamics and hi-hat openness are not scored.

### Drum Hero

Drum Hero (`#/play`, a game at `#/play/<id>`) is for playing a whole song or
lesson on the kit with only the falling notes on show. Pick a song (or switch to
Lessons), choose the speed (100, 90, 75 or 50%; with the recording, the speeds
its player offers) and the sound: the **Recording** (the app's drums stay
silent: you are the drummer), **App drums**, or **Click only**. A bar at the top
shows the progress, with Back 15 s (←), Restart, a Pause button (or Space)
and Quit (Esc). Click the bar to jump: skipping ahead counts the skipped notes
as missed, going back (or Back 15 s) wipes the score from that point and counts
again. Pause also offers Back 15 s and a restart at another speed.

The lanes always run in the same order, left to right: hi-hat, crash, snare,
tom 1, tom 2, floor tom, ride and the hi-hat pedal. The first three always show;
the others only when the song uses them.

**Learn it with the coach** (on a song's full score under Songs, or on a full song's popup in Drum Hero) opens its own screen, the score beside the falling notes, and splits the song into
small steps. First the main groove, then the tricky spots (each with a bar of
run-up), then each new section and the joins between sections, and last the
whole song with the recording. Each step goes in rounds: the coach suggests
what to play and at what speed, you press OK, the bars loop a few times and
stop, then it asks how that felt. "I'm confident" moves it a notch faster (and
then on to the next step), "Still need more practice" plays it again with a tip,
and "I'm having a tough time" makes it easier: slower, or broken down into a
smaller piece that goes back in once it's solid, or the hands or the feet on
their own while the app drums play the other part, or a listen round, or parked
for later. When a spot uses a technique the course teaches (triplets, ghost
notes, a double kick…), the coach can send you to that five-minute lesson and
keep your place, with a "Back to the coach" note to return. Parked spots are
listed on the plan and on the Songs page, and a few days later the coach
suggests another go. You can also pick Hands or Feet yourself on any round.
With a kit, the scores can question an answer but never overrule it. A bar across the top shows every step: done, parked and the one you're on.
Progress is kept per song. After the whole song, the
bars that cost the most can be looped from the results.
The coach is Bonbon, a pink pig with drumsticks. She shows a face to fit the
moment (ready to go, listening, thinking, cheering, worried, asleep for a parked
step), and can read her lines aloud with your device's voice: tap the speaker
on her card, or turn on **Bonbon reads her lines aloud** in Settings. She stays
quiet while anything plays.

The coach also works on single course lessons (**Learn with the coach** on any
chapter pattern or song lesson): listen, then slow, then a notch faster up to
full speed, four bars at a time on a longer lesson, and on to the next lesson
when it's learned. And after a Drum Hero run, **Practise with the coach** under
the hardest bars takes you through just those bars, from a little under the
speed you played, then back to Drum Hero.

A countdown shows until the drums come in (with the recording, while the intro
plays), and the first notes fall from the top. On a wide screen the lanes widen
and the accuracy and streak are larger; the hit line sits a little above the
bottom, and each good hit lights its lane in the grade's colour.

At the end: one to three stars (70, 85 and 95% accuracy), the accuracy, the
counts of Perfect, Good, Early, Late, missed and wrong hits, the best combo, any
drum that leans early or late, and up to three hardest bars, each with
**Practise these bars**, which opens a small panel over the game and loops
them: the score for each time through, the speed, whether to hear the app's
drums, then **Play again** or back to the results. The best result
per song or lesson is kept; a run at a faster speed replaces one at a slower
speed. Without a kit (or in Safari and Firefox) you can still play along, but
nothing is scored.

Plain HTML, CSS and JavaScript (ES modules), with no build step. The only runtime
dependency is VexFlow, bundled locally.

## Run

```bash
python3.13 tools/serve.py        # http://localhost:8173 (no-cache dev server)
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
js/visual/kit-view.js   the kit from the drummer's seat, each part in its own colour, with per-zone hits
js/visual/lanes-view.js falling-note lanes (canvas)
js/ui/views.js          library pages, cards, rows and the difficulty indicator
js/ui/*.js, js/app.js   interface: routing, practice screen, toolbar, focus mode, mixer, settings
js/ui/song-sync.js      Play with song: YouTube recording drives the transport
js/ui/recorder.js       Record take: the mic while you play, and the list of takes (the red sign is showRecording in app.js)
js/ui/phone.js          the phone's own screens: welcome, tour, swiping patterns, song screen, sheets
js/core/sets.js         the four sets of six patterns, their speeds, and how far you are in each
js/ui/take-player.js    a take's playback screen: balance with the music, line up, save
js/audio/take-mix.js    what backs a take, rebuilt from its marks: playing it and the WAV mix
js/audio/rec-lag.js     measures how late this browser's recordings are, to line takes up
js/core/takes.js, song-files.js  takes and your own song files, on this device only (IndexedDB)
js/input/midi-kit.js    electronic kit over Web MIDI: pad map, timing calibration
js/input/judge.js       scores kit hits against the notes (grades, accuracy, combo)
js/ui/kit-panel.js      the kit button's panel: pad check, calibration, scoring
js/ui/play-mode.js      Drum Hero's game screen: setup, run, results
js/ui/learn-mode.js     the song coach: a guide over Drum Hero (plan, steps, rounds)
js/ui/learn-entries.js  the coach on a lesson, and on the hard bars from a Drum Hero run
js/core/song-analysis.js splits a full song into sections, tricky spots and steps
js/ui/calibrate.js      timing calibration by playing falling notes
sw.js                   precaches everything for offline use
```

A take's **Open** button shows its playback screen. It plays the recording with
the song, the app's drums, a click or alone, with a volume for each side and a
**Line up** nudge for microphone delay. Save gives the recording itself
(**Drums only**) or a WAV mix at the current volumes. The mix is made with the
app's drums, the click, or your own audio file of the song (kept on this device,
with its own start adjustment, full-speed takes only); the video's sound can't
be saved.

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
change one; `python3.13 tools/course-notes.py` regenerates it.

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

Prep patterns (`patterns/s01-…` to `s20-…`, generated by
`tools/song-path.py`) teach the hard part of a song on its own and sit in the
chapters that teach their skill. Each song is one section of a chapter.

Every song works this way: 4-bar lessons on its hardest parts, as many as
the song needs, then **<Song> · Full Score**, the whole song from where the
drums come in. Each lesson is four bars in a row from the full score, in song
order, so the lessons build towards the full score and each one plays with the
recording too. Each full score is written by its own script,
`tools/<song>.py`, and its lessons by
`tools/<song>-lessons.py`, which takes bars from the full score; the bar
numbers in a lesson's labels are the full score's.

| Song | Full score | Lessons |
|---|---|---|
| Levitating | 86 bars | build-up, rests and pickup, ride and tom walk-down, bridge build, half time |
| Get Lucky | 118 bars | ride intro, verse snare run, phrase pickup, interlude tom pickup, breakdown |
| Thriller | 161 bars | drums in, intro stabs, interlude fill, chorus hits, bridge, coda |
| Yellow | 87 bars | open hi-hat intro, verse groove, tom fill into the chorus, chorus and its stop, outro |
| Dance Monkey | 78 bars | verse 1 groove, verse 2 and stops, into the chorus, chorus tom fill, bridge, last chorus |
| Eye of the Tiger | 99 bars | intro stabs, intro fills, verse fill, pre-chorus flam, last-chorus fills, outro figure |
| 海闊天空 | 68 bars | verse to pre-chorus, build, chorus and open hi-hats, bridge, last-chorus tom fill, triplet fill |
| 红色高跟鞋 | 71 bars | verse grooves, pre-chorus 'a'-of-2 snare, flam/drag fill, double-tom fill, last-chorus 16th hi-hat and stop |
| Boulevard of Broken Dreams | 84 bars | verse groove and fill, chorus, drag-fill chorus ending, choked chorus ending, bridge stabs |
| Viva la Vida | 117 bars | end of verse 2 (cross-stick), build, chorus toms and run, bridge fills |
| Livin' On A Prayer | 110 bars | intro fill and verse, into the pre-chorus, triplet fill into the chorus, chorus and interlude, hits and tom pickup, solo push and build, 3/4 bar into the last chorus |
| Dani California | 113 bars | verse groove, chorus, pre-chorus run, sextuplet fill, outro pushes |
| Zombie | 104 bars | intro crash pushes & fill, cross-stick verse, instrumental riff, last-chorus riff, last-chorus crashes & fill |
| Mr. Brightside | 128 bars | verse groove & break, pre-chorus toms into the chorus, stop & pickup, snare-tom fill, bridge build |
| Uptown Funk | 128 bars | verse groove and ending, pre-chorus build, chorus, hey-hey-hey flams, outro ride and flams, ending |
| Smells Like Teen Spirit | 139 bars | intro flam fill and groove, verse and pre-chorus, fill into the chorus, triplet break |
| Don't Stop Believin' | 88 bars | pre-chorus groove and toms, stop hits, ride-bell groove and build, chorus |
| Basket Case | 108 bars | band-entrance snare fill, stop and floor-tom fill, verse groove and crash push, open hi-hat, bridge flams, outro tom run |
| Perfect | 55 bars | 12/8 groove and stop, chorus fill and interlude, pre-chorus flam fill, chorus flam fill, ride last chorus |
| Fly Me to the Moon | 72 bars | intro hi-hat swing, verse 2 cross-stick, ride and triplet build, instrumental kicks, snare doubles and crash triplets, triplet fill |
| Californication | 122 bars | verse groove, pre-chorus & snare fill, chorus & stop, chorus push, solo groove & tom fill, snare + floor-tom fill |
| Everlong | 151 bars | verse groove & fill, chorus crashes every three eighths, stabs & pushes, snare build, outro |
| Circles | 89 bars | groove & snare fill, verse 1, chorus fill, verse 2, fill after a rest, bridge & pickup |
| Hysteria | 83 bars | intro & riff groove, verse groove & flam fill, syncopated chorus, snare build, ending |
| From The Start | 98 bars | bossa nova verse with cross-stick, chorus push & stop, hi-hat break, ending |
| BIRDS OF A FEATHER | 90 bars | verse groove, chorus & tom pickup, chorus pickups, breakdown, breakdown fill, into the outro |
| Believer | 104 bars | intro groove, pre-chorus, chorus, crash chorus & flam fill, triplet verse, second pre-chorus, last chorus |
| You Belong With Me | 120 bars | intro groove, pre-chorus & cowbell break, tom fill & stop, verse 2 groove, cowbell break & snare fill, fill into the cowbell, bridge groove, bridge push & stop, stop & build, ending |
| 24K Magic | 89 bars | hook groove, hook stops, pre-chorus tom fill, second-verse drop-out, second-verse stops, bridge, bridge fills |
| Still Into You | 114 bars | verse & flam fill, stop & fill, chorus & flam fill, interlude fill, crash groove & flams, bridge hits, bridge toms & fill, build & tom fill, outro |
| Blank Space | 92 bars | verse with no hi-hat, pre-chorus, flam fill into the chorus, chorus fill, chorus pickups & stop, bridge flams, bridge floor-tom groove & fill |
| I Just Might | 89 bars | intro groove with accents, open hi-hats & stop into the chorus, disco chorus, chorus hits & fills, verse-2 break, bridge with no snare, chorus snare fill & stop |
| Just The Way You Are | 76 bars | intro into the verse, fill into the chorus, chorus hi-hats & pickup, chorus tom fill, bridge fill |
| Love Story | 115 bars | into the pre-chorus, build into the chorus, break into verse 2, chorus build, bridge build, ending |
| The Reason | 76 bars | pre-chorus open hi-hat lead-in, first chorus crashes & open hi-hats, ride chorus, chorus kicks & hits on 4, flam-and-tom fill & stop, build into the last chorus, ending |
| How To Save A Life | 120 bars | verse into the chorus, the break, verse 2 pickup, chorus stop, ghost-note fill and stop, sixteenth fill, ending |
| All I Want For Christmas Is You | 126 bars | intro fills and groove, verse fill, chorus half-bar fill, shuffle fill, three-beat fill, two-bar fill, break and build, ending |
| Sunflower | 54 bars | intro, snare on the 'e' of 3, verse tom fill, pre-chorus hi-hats, back into the chorus, chorus break, ending fill |
| Back in Black | 94 bars | intro riff, verse ending, chorus pushes, chorus end and break, flams and stop, solo groove and fill, stabs, stop and flam fill |
| Wonderwall | 74 bars | drums in & verse groove, verse fill, pre-chorus crashes & fill, 2/4 bar & break, second pre-chorus fill, chorus tom fill, outro & last hit |
| The Scientist | 47 bars | verse, verse fill, chorus, chorus stop, outro, outro tom fill, outro sixteenth fill, ending |
| What I've Done | 94 bars | intro groove, break, chorus, tom fill, flam stop, bridge, build, ending |
| Last Christmas | 113 bars | intro, intro fill, chorus, chorus fill, verse on the ride bell, verse fill, ending |
| Highway to Hell | 82 bars | intro groove, build, chorus hits, push, stop and fill, bridge hits, flam and break, ending |
| Numb | 76 bars | intro groove, cross-stick verse, chorus fill, verse fill, high-tom fill, bridge, bridge fill, ending |
| I Love Rock 'N Roll | 73 bars | intro, verse & a 2/4 bar, fill into the chorus, chorus & a 3/4 bar, breakdown flams, ending |
| I Don't Want to Miss a Thing | 57 bars | intro fill and chorus, open hi-hat fill into chorus 2, the 2/4 bar, bridge kick-and-floor-tom eighths and fill, outro crash pushes |
| Sugar | 112 bars | verse & open hi-hat, flam fill into the chorus, chorus sixteenths, high tom & flam, tom fill into the bridge, bridge stop, open hi-hats, ride chorus flams, ending |
| Something Just Like This | 96 bars | hi-hat to cross-stick, four on the floor, chorus toms, the drop, floor-tom crescendo, breakdown stabs, stabs & ending |
| Christmas Came Early | 107 bars | opening, verse groove, verse fill, shuffle groove, snare push, chorus fill |
| You Give Love a Bad Name | 108 bars | intro riff, stop and verse, verse tom fill, into the pre-chorus, snare fill into the chorus, break and 2/4 bar, hits into the solo, solo tom build, snare run into the last chorus |
| All I Want For Christmas Is You (Music Only) | 126 bars | none of its own: use All I Want For Christmas Is You's |
| 給你一瓶魔法藥水 | 106 bars | intro, verse floor-tom groove, chorus fill & stop, interlude fill, bridge, last-chorus tom fill, ending |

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
speeds. The app's drums start off with it, so you hear only the record; turn
**App drums** on to hear both, and it stays that way next time. **Sync** nudges the drums earlier or later in 0.02 s steps (saved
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
