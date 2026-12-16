# Learn this song: the coach (design)

A third choice next to **Sound** on a full song: **Learn this song**. Instead of
picking tricky segments by hand, looping them and stitching them together, a coach
walks you through it in short dialogue steps: the tricky spots first, then the
sections, then the whole song with the recording.

It should feel personal, but stay a small state machine with scripted lines, so it
is easy to build, test and change.

## What it builds on

All of this exists already:

| Piece | Where |
| --- | --- |
| Named segments (Intro, Verse 1, Hook 1…) and the segment picker | `ui/song-sync.js`, song data |
| Loop a bar range, with a count-in | `audio/transport.js` (`setLoop`, `countInBars`) |
| Speed steps 100 / 90 / 75 / 50 % | Drum Hero setup and pause cards |
| Scoring from a kit or the keyboard: per-note Perfect/Good/Early/Late/Miss, wrong drums | `input/judge.js` |
| "Hardest bars" weighting (misses and wrong hits 1, off-beat hits 0.5) | `ui/play-mode.js` `_results()` |
| Sound: recording, app drums, click only | `ui/play-mode.js` `_applySound()` |

The coach is mostly a new screen (`ui/learn-mode.js`) driving these, plus a song
analysis step (`core/song-analysis.js`).

## 1. Analyse the song (once, when the coach opens)

1. **Fingerprint every bar.** Use its notes as (lane, tick within the bar), sorted, and
   hashed. Bars with the same hash are the same pattern.
2. **Group the patterns:**
   - **Grooves** repeat 4 or more times (the main beat of a section).
   - **One-offs** appear once or twice: fills, stops, hits and pickups.
3. **Rate each pattern from 0 to 10.** Points come from:
   - notes per beat
   - the shortest gap between two notes on the same limb (sixteenths at speed,
     32nds)
   - kick doubles (two kicks a sixteenth or less apart)
   - triplets and other tuplets
   - hands and feet moving against each other: kick or pedal notes that fall
     between hand notes
   - moving around the kit (three or more toms in a bar)
   - the song's tempo at that bar

   The weights live in one table, tuned by ear against songs we know.
4. **Pick the tricky spots:** the one-offs and grooves rated 6 or more, plus any bar
   the player scored badly in earlier Drum Hero runs (stored "hardest bars"). Each spot
   gets:
   - **Where it is:** a bar range, widened to whole bars, with one bar before it for a
     run-up.
   - **A short "why":** "the fast double kick", "the triplet fill into the chorus",
     "the open hi-hat on the &".
   - **A count:** how many times it comes back in the song, because that is what makes it
     worth practising.
5. **Plan the path.** Taking the song's segments in order:
   - each segment's groove
   - then its tricky spots
   - then the whole segment
   - then that segment joined to the one before it
   - then the full song

   The very hard spots (8 or more) can move ahead of the groove, if the player wants.

The result is a list of **steps**:
`{ kind: groove | spot | segment | join | full, bars, why, rating }`.

## 2. How each step is checked

There are two signals, and the coach uses whichever it has.

- **Scored (kit or keyboard on).** Each pass of the loop gets an accuracy from the
  judge. A step counts as passed at **90 % or more on two passes in a row**, and as
  struggling at **under 70 % on two passes**. Between those it keeps going. The
  thresholds are one setting each.
- **Self-report (no kit).** After a few loops the coach asks:
  - **Nailed it.**
  - **Getting there.**
  - **Struggling.**

  The answer feeds the same branches. Self-report also stays available with a kit,
  because "I scored 92 % but it felt shaky" is worth trusting.

## 3. The decision tree

```mermaid
flowchart TD
  A[Open Learn this song] --> R{Been here before?}
  R -- yes --> W[Welcome back: last time you got to X at Y%.<br/>Pick up there / start over]
  R -- no --> I[Intro: what this song asks of you,<br/>the N tricky spots, about how long it takes]
  W --> S
  I --> K{Kit or keyboard on?}
  K -- no --> K2[Offer: connect kit / use keys / just tell me how it felt]
  K -- yes --> S
  K2 --> S

  S[Next step: say what it is and why] --> L[Listen first?<br/>App drums play it once, slowly]
  L --> P[Play it: loop at the step's start speed, count-in]
  P --> C{How did it go?}

  C -- Passed --> U{Already at 100%?}
  U -- no --> UP[Nice. Same again a notch faster] --> P
  U -- yes --> D[Done: tick it off] --> N{More steps?}

  C -- Getting there --> G[Keep looping, a tip for the spot] --> P

  C -- Struggling --> T{Already tried easier?}
  T -- no --> E[Make it easier: one notch slower,<br/>or the hardest bar alone] --> P
  T -- yes --> Z[Park it: we'll come back after the next part] --> N

  C -- Skip / I know this --> Q[Quick check: once at full speed] --> C

  N -- yes, a parked spot is due --> S
  N -- yes --> S
  N -- no --> F[Full song with the recording]
  F --> FR{Score / feeling}
  FR -- good --> END[Song learned. Show what improved.<br/>Suggest Drum Hero for a score]
  FR -- a part fell apart --> BACK[Back to that part's steps] --> S
```

### The branches in words

- **First visit.** The intro names the song's real tricky spots, from the analysis:
  > Glad you're learning *24K Magic*. Most of it sits on one groove, but there are
  > three spots worth practising first: the sixteenth hi-hat run in the
  > pre-chorus, the snare pickup into each hook, and the stop in bar 54.

  If the player has a kit or keyboard on, the coach scores each pass. If not, it asks
  how each pass felt.
- **Returning.** Progress is saved per song: steps done, the speed of each step, and
  parked spots. The coach offers to pick up where you left off, and first runs a short
  warm-up at the last step's speed.
- **Start speed.** A groove starts at 90 %. A spot rated 6–7 starts at 75 %, and one
  rated 8 or more at 50 %. A player who passes the first two steps at once gets
  bumped: the coach starts the rest one notch faster.
- **Passed.** The coach praises and moves one notch faster (50 → 75 → 90 → 100 %). A
  step is done at 100 %. It never jumps more than one notch.
- **Getting there.** The loop keeps going without a stop, and the coach shows a tip
  for that spot (see the lines below). After 6 more passes with no change, it treats
  this as struggling.
- **Struggling.** First it makes the step easier, one way at a time:
  1. One notch slower.
  2. Only the hardest bar of the spot, chosen from the judge's per-bar misses.
  3. Listen once with the app drums at 50 %, then play.

  If it's still hard after those, it **parks** the spot ("we'll come back to it after
  the next part") so the player never gets stuck. Parked spots come back after the
  next step is done, and again before the full song.
- **Skip.** "I know this one" gets one check at full speed. If it passes, the step is
  done. If not, it goes back into the tree at the step's start speed. Nobody feels
  talked down to.
- **Joining.** Once two neighbouring segments are done, the coach loops them together,
  so the change between them gets practised. Most songs fall apart at the joins.
- **Full song.** The last step plays the full song with the recording, scored like
  Drum Hero.
  - A good run ends the course, showing the starting speed and accuracy next to the
    final ones.
  - If one part falls apart, the coach sends the player back to that part's steps
    only.

## 4. Coach lines

Lines are scripted templates with slots, about two per situation, picked at random so
the coach doesn't repeat itself:

| When | Example |
| --- | --- |
| Step intro (spot) | "Next: {why}, bars {a}–{b}. It comes back {count} times, so it's worth getting right." |
| Listen first | "Here it is slowly. Just listen to where the kick lands." |
| Passed, speed up | "Clean. Let's try {speed}." |
| Done | "That's {why} at full speed. Ticked off." |
| Getting there | "Closer. {tip}" |
| Struggling, easier | "Let's slow it down to {speed}. No rush." / "Just bar {n} for now, the rest is fine." |
| Parked | "Let's leave this one and come back to it after the {next}. It often clicks the second time." |
| Join | "{A} and {B} are both done. Now the switch between them." |
| Final | "From {startAcc}% at {startSpeed} to {acc}% at full speed." |

Tips come from what the judge saw on the spot:

- **Mostly early:** "You're rushing it. Lean back a little."
- **Mostly late:** "Get ready for it a beat earlier."
- **Misses on one lane:** "The {lane} is what's slipping. Count it out loud."
- **Wrong drums:** "Watch the {lane}: it moves to the {other} there."

**Course links.** A spot whose "why" matches a skill the course teaches gets one more
line when the player is struggling: "This is a triplet fill. *Triplets & Shuffle*
has a five-minute lesson on it. Want to try that and come back?"

- Yes: the coach parks the spot and opens that lesson. Coming back resumes the coach.
- The tag-to-chapter table is in [onboarding.md](onboarding.md#how-it-joins-the-course).

Text first. Voice (speech synthesis) can come later and use the same lines.

## 5. Keeping it manageable

- **One state machine:** `intro → step → (listen) → play → check → next | easier |
  park → … → full → end`. Every branch above is an edge in it; there is no free-form
  dialogue.
- **Saved progress:** the coach stores
  `{ songId, step, steps: [{ id, speed, done, parked, bestAcc }] }` in `store`,
  per song.
- **Tunables in one table:** the start speeds, pass and struggle thresholds, the
  6-pass rule and the rating weights all sit in one table at the top of
  `learn-mode.js`.
- **Analysis can be checked offline:** a `tools/` script can print each song's spots
  and ratings, so the "why" texts can be checked without playing.

## First version vs later

**First version:**
- the analysis
- the tree above, with scored and self-report checks
- text lines
- saved progress
- full songs only

**Later:**
- spoken coach lines
- "hands only / feet only", by muting lanes in the app drums
- weekly review of parked spots
- applying the coach to course lessons
- a "practise this spot" link from Drum Hero results into the coach

## What was built (first version)

- **Where it lives:** in two places. Under Songs, **Learn with the coach** in the
  strip under the header of any page of a song (its full score or a lesson); leaving
  the coach comes back to that page. In Drum Hero, **Learn it with the coach** under
  Play on a full song's popup; leaving comes back to the song list. The onboarding's
  "Learn a song I pick" opens the Songs page.
- **Its own mode:** the coach has its own address, `#/learn/<song id>`, and its own
  screen: the score beside the falling notes (stacked on a phone), with the bars
  of the step shaded on the score and the rest dimmed. Its cards sit over the
  falling notes. A reload or a shared link starts it again; leaving a link-started
  coach goes to that song's page.
- **The pass bar:** 90 % on two passes in a row moves a step up a notch
  (50 → 75 → 90 → 100 %). Under 70 % twice makes it easier, in this order: a notch
  slower, the hardest focus bar alone, listening, then parking it.
- **Count-in:** the coach uses Drum Hero's own count-in for loops and doesn't
  change the player's setting.
- **Code:** `js/core/song-analysis.js` (sections, ratings, spots and steps;
  `node tools/song-plan.mjs <id>` prints a song's plan) and `js/ui/learn-mode.js`
  (a guide over Drum Hero's play mode: the plan card, the step card, the checks
  and the lines). Progress is kept per song in settings under `learn`.
- **Whole song:** the results show the bars that cost the most as loop chips
  and "Again at X %". The song counts as learned at 90 % at full speed.
