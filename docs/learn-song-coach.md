# Learn this song: the coach (design)

A third choice next to **Sound** on a full song: **Learn this song**. Instead of
picking tricky segments by hand, looping them and stitching them together, a coach
walks you through it in short dialogue steps: the tricky spots first, then the
sections, then the whole song with the recording.

It should feel personal, but stay a small state machine with scripted lines, so it
is easy to build, test and change.

## What the coach does

A quick tour for a player, or anyone new to the app. Each item links to the full
detail further down.

- **The song coach.** On a full song, **Learn with the coach** (in the strip under
  the header of the song's pages under Songs) or **Learn it with the coach** (on a
  full song's popup in Drum Hero) splits the song into small steps: the grooves,
  the tricky spots, each section, the joins, then the whole song. Every step is
  worked in short rounds: the coach suggests what to play and how fast, the bars
  loop a few times, and then you say how it felt. Your answer decides what comes
  next. [The decision tree](#3-the-decision-tree)
- **Bonbon.** The coach is Bonbon, a pink pig with drumsticks. Her eyes, brows,
  arms and a little sign beside her show the moment: waving hello, a stick up
  ready to go, listening, thinking, cheering, worried, or asleep when a step is
  parked. [Bonbon](#bonbon)
- **Spoken lines.** Bonbon can read her lines aloud. Tap the speaker button on her
  card, or turn on **Bonbon reads her lines aloud** in Settings. It's off until you
  turn it on, and she stays quiet while anything plays. [Spoken lines](#spoken-lines)
- **Hands only, feet only.** When the slips are mostly in one part, the coach can
  suggest playing just the hands or just the feet while the app drums play the
  rest. You can also pick it yourself any time: **You play: Both · Hands · Feet**
  sits above OK on every suggestion. [Hands or feet](#the-branches-in-words)
- **Course lessons.** On the second tough time with a groove or tricky spot, if a
  five-minute lesson in the course teaches that technique, the coach can suggest
  it and keep your place. While you're on the lesson, a **Back to the coach** note
  takes you straight back to that spot. [A course lesson](#the-branches-in-words)
- **Parked spots.** A spot you park is listed on the plan under **Parked for
  later**, and in the **Parked with the coach** group at the top of the Songs page.
  A few days later the coach suggests **Another go**, on the plan or on the song's
  page. [Parked steps, later](#the-branches-in-words)
- **Practise with the coach, from Drum Hero.** After a run, the results list the
  hardest bars and end with **Practise with the coach**: the coach takes you through
  just those bars, a little slower first, then back to Drum Hero.
  [Two more ways in](#two-more-ways-in)
- **Learn with the coach, on a course lesson.** Every chapter pattern and song
  lesson has **Learn with the coach** in the strip under its header: listen first,
  then play it slowly and speed up a notch at a time, then on to the next lesson.
  [Two more ways in](#two-more-ways-in)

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

The player always says how a round felt; that is what moves the coach on. A kit
(or the keyboard) adds a second opinion.

- **What the player says.** After every round: **I'm confident**, **Still need
  more practice** or **I'm having a tough time**. This works with no kit at all,
  and it is trusted, because "I scored 92 % but it felt shaky" is worth listening to.
- **What the kit says.** Each pass of the loop gets an accuracy from the judge. The
  coach uses it to question an answer, never to overrule it: a pass under **70 %**
  after "confident" asks for one more round; two passes at **90 %** or more after
  "more practice" offers to speed up; misses bunched in one bar after "tough time"
  break it down to that bar. In a check round ("I know this"), a pass at 90 % ticks
  the step off by itself. The thresholds are one setting each.

## 3. The decision tree

Every step is worked in **rounds**. A round is always the same three beats, so the
player knows where they are:

1. **Ask.** The coach says what it wants to play next and why, and waits:
   "How about the groove first, bars 1–2, at 75 %? Four times round." Nothing plays
   until the player taps **OK, let's go** (or presses Enter or Play). The ask can
   also offer an alternative ("Listen first", "Slow it down instead", "I know this").
2. **Play.** The bars loop a set number of times with a count-in, then stop by
   themselves on the bar line. The card counts the passes ("Pass 2 of 4") and,
   with a kit, shows each pass's score. **Stop** ends the round early.
3. **Check in.** "How did that feel?"
   - **I'm confident**
   - **Still need more practice**
   - **I'm having a tough time**

   With a kit the round's scores sit above the three answers, and the coach weighs
   them against what the player says (below).

The answer picks the next ask. A round's length depends on the bars: 1–2 bars go
round 4 times, 3–4 bars 3 times, longer stretches twice.

```mermaid
flowchart TD
  P[Plan: N steps, ticked off as you go] --> A
  P -->|a step parked 2+ days ago| RV[Plan: you parked bars 9–12 on Monday.<br/>Another go? / Not now] -->|Another go| A
  CL[Course lesson, opened by the coach] -->|Back to the coach| WB[Welcome back: the parked step again] --> A
  A[Ask: here's the next round. OK?] -->|OK| R[Play the round: K passes, then stop]
  A -->|I know this| Q[Check round: full speed]
  A -->|Listen first| LI[Listen round: just watch, air-drum] --> A
  R --> C{How did that feel?}

  C -->|Confident| CS{Scores agree?}
  CS -->|last pass under 70%| A1[Ask: one more here to be sure<br/>or speed up anyway] --> A
  CS -->|yes, or no kit| UP{At the target speed?}
  UP -->|no| A2[Ask: one notch faster] --> A
  UP -->|yes, a broken-down piece| A3[Ask: put it back in,<br/>the bigger range at its speed] --> A
  UP -->|yes, hands or feet only| A8[Ask: now the other part alone,<br/>then put them together] --> A
  UP -->|yes, the whole step| D[Step done ✓<br/>Next step / again / plan] --> A

  C -->|More practice| M{Scores say ready?}
  M -->|last two 90%+| A4[Ask: sounds ready to me. Speed up?<br/>or one more here] --> A
  M -->|3rd time in a row| A5[Ask: a notch slower to lock it in?<br/>or keep at it] --> A
  M -->|otherwise| A6[Ask: same again, with a tip.<br/>kit, slips mostly in one part: or just that part] --> A

  C -->|Tough time| T{What helps most?}
  T -->|2nd tough time, a course lesson fits| CO[Offer the lesson:<br/>try it and come back?]
  CO -->|Try the lesson| CL
  CO -->|Stay here| T
  T -->|kit: slips mostly in hands or feet| H[Hands only / feet only:<br/>the app plays the other part] --> A
  T -->|kit: misses bunched in one bar| B[Break it down:<br/>half the range, or one bar] --> A
  T -->|still fast, 90–100%| S[Slow it down: 75%, then 50%] --> A
  T -->|no kit, already slow, once per step| H
  T -->|already slow, bars left to isolate| B
  T -->|can still go slower| S
  T -->|not listened yet| LI
  T -->|nothing left| PK[Park it, move on.<br/>It comes back before the whole song] --> A

  Q --> QC{kit: a pass at 90%+?}
  QC -->|yes| D
  QC -->|no| A7[Ask: learn it properly from the start speed] --> A
  Q -.no kit.-> C
```

### The branches in words

- **First ask of a step.** The coach introduces it ("This is most of the verse, it
  comes round 6 times. Loop it at 90 %…"). Alternatives: **Listen first** (a round
  where the drums play and the player only watches) and **I know this** (a check
  round). Returning players start at the speed they reached.
- **Start speed.** A groove starts at 90 %. A spot rated 6–7 starts at 75 %, one
  rated 8 or more at 50 %. The whole song starts at 100 % with the recording.
- **I'm confident.**
  - With a kit, if the last pass was under 70 %, the coach says so kindly and asks
    for one more round at the same speed ("Speed up anyway" is the alternative).
  - Otherwise it moves **one notch** faster (50 → 75 → 90 → 100 %), never more.
  - At the target speed of a broken-down piece, the piece goes back into the range
    it came from, at that range's speed: "Bar 6 is solid. Now put it back in:
    bars 4–7 at 75 %."
  - A hands-only or feet-only round counts as a piece too. At its target speed the
    coach asks for the other part on its own ("The hands are solid. Now the feet on
    their own…", with **Skip to both together** as the alternative), then both:
    "Now put them together".
  - At 100 % on the step's own bars, the step is done.
- **Still need more practice.**
  - With a kit, if the last two passes were 90 % or more, the coach says it sounds
    ready and offers to speed up ("One more at this speed" is the alternative).
  - The third "more practice" in a row at the same setting offers a notch slower to
    lock it in, with "Keep at it" as the alternative.
  - Otherwise the same round again, with one tip: from the judge when there is a
    kit (rushing, dragging, extra hits, misses, the bar to watch), or a general one
    for that kind of step when there isn't.
  - With a kit, when most of the round's slips were in the hands or in the feet,
    **Just the hands** (or feet) is an alternative on that ask.
- **I'm having a tough time.** The coach picks one change and says why. The other
  changes stay on the card as alternatives, plus **Park it**:
  0. On the second tough time in a groove or tricky spot, if a course lesson
     teaches its technique (section 4), the coach offers that lesson instead (**Try the lesson**, **Stay
     here**, **Park it for now**). Before that, the lesson is the second alternative
     on the card. It is offered once per step.
  1. With a kit, if most of the slips (70 %, and at least 3) were in the hands or
     in the feet, **hands only / feet only** for that part.
  2. With a kit, if most misses fell in one bar, **break it down** to that bar (or
     the half of the range it sits in).
  3. If it's still at 90 % or 100 %, **slow it down** to 75 %.
  4. Without a kit, once per step, **hands only / feet only**: the feet first when
     the bars have a double kick or a kick between the hand notes, else the hands.
  5. If it's already slow and the range has more than one bar, **break it down**:
     a range of 4 or more bars splits in halves, a shorter one into single bars.
     It takes the hardest piece not yet practised, by the analysis's ratings.
     A piece can be broken down again (bars 1–8 → bars 5–8 → bar 6).
  6. If it can still go slower, **slow it down** to 50 %.
  7. If the player hasn't listened yet at this point, a **listen round**: the drums
     play twice while the player watches and air-drums. Then it asks them to play.
  8. Otherwise **park it**: the step is marked for later and the next step starts.
     Parked steps come back after the others, before the whole song.

  Hands only and feet only need at least 4 notes for each part in the bars. In such
  a round the app drums play the other part, the player's lanes stay bright and
  the others dim, and with a kit only the chosen part is scored. **Hear your hands
  too** (or feet) on the play card adds the player's own part to the app drums.
  Breaking a hands-only round down keeps it hands only.
- **Hands or feet, by choice.** Every ask shows **You play: Both · Hands · Feet**
  above OK, so the player can pick a part themselves at any point. The first time
  the coach suggests a part, it says so: "You can pick Hands or Feet above OK any
  time."
- **A course lesson.** **Try the lesson** parks the step (noting the lesson) and
  opens it. While the player is away, a note at the bottom of every page but Drum
  Hero says the coach is keeping their place, with **Back to the coach** (× drops
  it; it goes by itself after 12 hours). Back in the coach, it starts straight on
  the parked step: "Welcome back from One Trip Let. Let's see if it helped: bars
  39–40 at 75 %." The first offer says the way back is there: "I'll keep your
  place, and a 'Back to the coach' button will be waiting on the lesson."
- **Parked steps, later.** Parked steps are listed on the plan under **Parked for
  later** (bars, the day, "went to a lesson", **Try again**). Once a step has been
  parked 2 days, the coach suggests it once, in one of two places, then not again
  for 3 days:
  - the plan card opens with "You parked bars 9–12 (the fill) on Monday. Want
    another go?" (**Another go** / **Not now**);
  - or the song's own page shows the same line in a note, whose **Another go**
    opens the coach on that step.

  The Songs page lists up to 3 parked spots across songs under **Parked with the
  coach**, oldest first, each opening that song's coach. The group shows when no
  search or filter is set. The first park says where
  it went: "It's on the plan under 'Parked for later', and I'll suggest it again
  in a few days."
- **I know this.** A check round at 100 %. With a kit, a pass at 90 % or more
  ticks the step off; otherwise the coach starts it properly from its start speed.
  Without a kit, the check-in decides: confident ticks it off.
- **The whole song.** The ask offers 100 % with the recording, or slower with the
  app drums. After it, the results show the bars that cost the most. Then the same
  check-in:
  - confident (and, with a kit, 90 % or more at full speed): the song is learned;
  - more practice: again at the same speed;
  - tough time: loop the bars that cost the most, as an extra step, then the
    whole song again. With no bars to point at, a notch slower.

### What the player sees

- **The step bar:** a segment per step across the top of every card, filled when
  done, hatched when parked, gold for the one being worked on. Under it, "Step 3 of
  9 · Tricky spot · bars 12–13".
- **The way in:** when a piece is broken down, a trail shows where it came from:
  "Bars 4–7 › bars 6–7 › bar 6".
- **The speed ladder:** 50 · 75 · 90 · 100 %, filled up to the speed of the round,
  with the target marked. In an ask, tapping a notch changes the round's speed.
- **Passes:** dots for the passes of a round, filled as they go, coloured by score
  with a kit.

### The small details

Some notes need explaining before they can be played: an open hi-hat and when to
shut it, a beat split in three, three uneven notes in a beat, a flam. The coach
finds them in the score and teaches each one once, inside the step where it first
matters.

- **What she explains:** triplets (even, long-short, with a gap, over two beats,
  sixteenth triplets, sixes), sixteenths and the uneven threes ("1 &a", "1e&",
  "1e a"), dotted pairs, off-beat sixteenths, open, half-open and foot hi-hats,
  early crashes, flams, drags, ghost notes, double kicks, cross-sticks, rimshots,
  the ride bell, accents, buzzes, thirty-seconds and a bar of another length.
- **The card:** the sign on the score, what it means, the beat as a small picture
  (what to count, where the hands and feet land, when the pedal goes up and down)
  and how to play it. **Try it slowly** loops the easiest bar that has it at 50 %,
  then goes up like any other piece; **Hear it** plays it first; **Got it, carry on**
  moves on.
- **When:** before the step's first round, two at most. The plan lists them under
  each step as "You'll learn: …". Each detail belongs to the first step with room
  for it (`placeDetails`), so no step is a lecture.
- **Later:** the steps that use a detail show it under "In here". Tapping it opens
  the card again and comes back to the same round. When a piece on a detail is a
  struggle, the tip is about that detail.

### Where the coach sits

She never covers the music. On a phone she has a row of her own under the score and
the falling notes; on a computer, a row across the bottom; on a phone held sideways,
a column on the right. While playing she shrinks to a strip. While she talks, the
bars she means are at the top of the score.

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
- When is in section 3 (a tough time, item 0). The match goes by the step's "why"
  first (a step called "the triplet fill" gets the triplet lesson, said as "…has a
  five-minute lesson on just this"), then by the features of its bars, first
  match wins. The table is `COURSE` in `learn-mode.js`:

| Feature in the bars | Line | Lesson | Chapter |
| --- | --- | --- | --- |
| tuplet | "This is a triplet rhythm." | One Trip Let | Triplets & Shuffle |
| ghost (2+ quiet snare notes in a bar) | "There are ghost notes in here." | Whisper & Crack | Ghost Notes & Funk |
| kick-double, independence | "This is a double kick." / "This is a kick between the hand notes." | In Between | Sixteenth Notes |
| open-hh | "This is an open hi-hat off the beat." | Breathing Room | Hi-Hat Sounds & Feel |
| hits | "This is a stop with hits." | Stop Hits | Stops, Hits & Pushes |
| snare-run, fast-hands | "This is fast single strokes." | Singles | Sticking & Rudiments |
| toms | "This is a fill around the toms." | Downstairs | First Fills |

The same lines can be read aloud: see [Spoken lines](#spoken-lines) below.

## 5. Keeping it manageable

- **One state machine:** each step goes `ask → play → check in → ask …` until it is
  `done` or parked; the plan sits around it. Every branch above is an edge in it;
  there is no free-form dialogue.
- **Saved progress:** the coach stores, per song, under `learn` in `store`:
  `{ [songId]: { step, at, title, hard, steps: { [stepId]: { speed, done, parked, … best } } } }`
  (the full list is under [Code notes](#code-notes)).
- **Tunables in one place:** the speed notches, the pass and struggle thresholds,
  the passes per round and the plateau rule sit together at the top of
  `learn-mode.js`; the rating weights sit in `core/song-analysis.js`.
- **Analysis can be checked offline:** `node tools/song-plan.mjs <id>` prints a
  song's spots, ratings and steps, so the "why" texts can be checked without playing.

## First version vs later

**First version:**
- the analysis
- the tree above, with scored and self-report checks
- text lines
- saved progress
- full songs only

**Built since** (all three were on the "later" list):
- spoken coach lines: [Spoken lines](#spoken-lines)
- the coach on course lessons: [Two more ways in](#two-more-ways-in)
- a "practise this spot" link from Drum Hero results into the coach:
  [Two more ways in](#two-more-ways-in)

Hands only / feet only, the course-lesson detours and the review of parked steps
were added along the way; they are part of the tree in section 3.

## What was built (first version)

- **Where it lives:** in two places. Under Songs, **Learn with the coach** in the
  strip under the header of a song's full score; leaving the coach comes back to
  that page. (On a song's 4-bar lessons the same button now opens the coach on
  that lesson: see [Two more ways in](#two-more-ways-in).) In Drum Hero, **Learn it
  with the coach** under Play on a full song's popup; leaving comes back to the
  song list. The onboarding's "Learn a song I pick" opens the Songs page.
- **Its own mode:** the coach has its own address, `#/learn/<song id>`, and its own
  screen: the score beside the falling notes (stacked on a phone), with the bars
  of the step shaded on the score and the rest dimmed. Its cards have their own
  place beside or under them ([Where the coach sits](#where-the-coach-sits)). A reload or a shared link starts it again; leaving a link-started
  coach goes to that song's page.
- **Rounds:** every step is worked as ask → play a set number of passes → "How did
  that feel?", following the tree in section 3. The player's answer decides; with
  a kit, the scores can question it ("the last pass was 64 %, one more?").
- **Count-in:** the coach uses Drum Hero's own count-in for loops and doesn't
  change the player's setting.
- **Whole song:** the results show the bars that cost the most as loop chips
  and "Again at X %". The song counts as learned at 90 % at full speed; below
  that, "confident" asks for once more, with **Call it learned** as the
  alternative.

## Bonbon

The coach is Bonbon, a pink pig with drumsticks, the same character as the
onboarding's. She has no mouth: her eyes, brows, arms and a small sign beside her
carry the mood.

| Mood | Looks | When |
| --- | --- | --- |
| hello | waving | the plan card, onboarding lines, the coach's note outside the coach |
| lets-try | one stick up, ready | an ask: what to play next |
| listening | eyes up, a music note | while a round plays |
| think | eyes up to the side, dots | "How did that feel?" |
| cheer | happy eyes, sticks raised, sparkles | "I'm confident", a step or the song done |
| tough | worried brows, a sweat drop | "I'm having a tough time" |
| sleepy | eyes closed, "Zz" | a step parked |

A reaction to an answer lasts until the line changes. She bobs gently, blinks, and
hops on cheer; the movement stops under `prefers-reduced-motion`. On the coach
cards she is 56 px (48 px beside a line); her signs are drawn larger so they still
read at that size. The first time she appears, in onboarding or the coach, she says
who she is ("Hi, I'm Bonbon, your drum coach!") once.

## Spoken lines

Bonbon can read her lines aloud with the browser's speech synthesis. It is off by
default.

- **Turning it on:** the speaker button on her card (the plan card, the step card,
  the onboarding bubble) or **Bonbon reads her lines aloud** in Settings. Both stay
  in step. The first few times the speaker shows after her introduction, a tip points
  at it: "I can read my lines aloud!"
- **What she reads:** the bubble's line only, never button labels. A new card stops
  the line before it; a line is read once, not again on a redraw.
- **Never over the music:** nothing is read while the song, a pass or Drum Hero plays,
  and starting playback cuts a line short.
- **Voice:** a friendly English voice where the device has one (Samantha, Ava,
  Google US English, Microsoft Aria or Jenny…), slightly brighter than normal.
- **No speech:** where the browser has none, the speaker and the Settings switch are
  hidden and nothing else changes.

## Two more ways in

- **Practise this spot, from Drum Hero:** the results card ends its "Hardest bars"
  list with **Practise with the coach**. It opens the coach on those bars, worst
  first, with no plan card: each is a step of its own (a bar of run-up, then the
  hard part). It starts one notch under the speed of the run (two if fewer than
  half the notes were good, never under 50 %) and works back up to that speed.
  The same rounds and check-ins follow. When a spot is done, the card offers the
  next spot, **Play it again** or **Back to Drum Hero**; after the last, **Play the
  song again** (Drum Hero starts at once), **Back to Drum Hero** (the same results
  come back) and **Learn the rest of the song** (the normal plan). After a run of a
  lesson rather than a full song, these say "lesson" instead ("Play the lesson
  again", "Learn the whole lesson"). The spots are added to the song's hard bars,
  so its own plan picks them as tricky spots; they keep no steps of their own.
- **The coach on course lessons:** every chapter pattern and 4-bar song lesson
  has **Learn with the coach** in the strip under the header, and it opens the
  coach on that lesson. A lesson of up to four bars is one step: listen twice
  (**Skip listening** goes straight to playing), then play it slowly (50 % for
  hard or high-level lessons, 75 % otherwise, never under about 50 BPM) and go up
  a notch at a time to full speed. A lesson longer than four bars is learned four
  bars at a time, then all together from 75 % (or the fastest start of its parts).
  When it's learned, the card offers **Next lesson**: the next pattern in the
  chapter, or the first of the next chapter. The plan card of a song lesson also
  offers **Learn the whole song**.
- **Finding them:** each has a one-time hint from the coach. On the first results
  with hard bars, she points at Practise with the coach ("Show me" opens it). On
  the first course lesson opened after the loop hint, she points at Learn with the
  coach.
- **Coming back:** leaving the coach goes back in history to where the player
  came from: the lesson page, or Drum Hero's results (kept as they were).
  Next lesson replaces the coach's own entry, so leaving it lands on the new
  lesson's page.

## Code notes

### The coach

- `js/core/song-analysis.js`: sections, ratings, spots and steps;
  `node tools/song-plan.mjs <id>` prints a song's plan.
- `js/ui/learn-mode.js`: `LearnSong`, a guide over Drum Hero's play mode (the plan
  card, the step card, the checks and the lines), plus `dueParked`, `parkedSpots`
  and `coachNote`.
- `js/core/note-details.js`: finds the small details and holds their words and
  pictures (`detailsOf`), and picks the step that teaches each (`placeDetails`).
  Plain data, no page code; `song-plan.mjs` prints them too. `DETAILS_MAX` in
  `learn-mode.js` is how many come before a step.
- Store keys:
  - `learnDetails` → the details already explained, across songs; each song's
    progress also keeps its own in `seen`. **Start over** forgets the song's.
  - `learn` → `{ [songId]: { step, at, title, hard: [bars], steps: { [stepId]: { speed, done, parked, parkedAt, bars, why, reviewAt, lesson, best, skipped } } } }`.
    Course lessons are kept the same way, under the lesson's id, with `learned`
    (a time) set when the last step is done.
  - `learnDetour` → `{ song, title, step, lesson, name, at }`: the way back from a
    course lesson.
  - `learnAgain` → `{ song, step }`: "Another go" on a song's page, for the plan to
    open on.
  - `learnHints` → `{ part, course, parked }`: first-time lines already said.

### Hands, feet, lessons and parked steps

- **Hands only / feet only:** the transport has a `quiet` hook (a note is skipped
  but still reaches the judge's schedule) and a `part` for the lanes view, which
  dims the lanes outside it. The judge takes a `part` (the lanes it scores) and its
  summary counts notes and slips per lane, so the coach can tell hands from feet.
  The feet are the drum map's foot lanes (kick, hi-hat pedal); every other lane is
  hands. It works with a kit, the keyboard, or no kit at all.
- **Course lessons:** `COURSE` and `WHY_FEAT` in `learn-mode.js`. Only groove and
  spot steps are matched, and only until the step has been to a lesson. The
  analysis gives bars a `ghost` feature (two or more snare notes at ghost
  velocity). The way out is kept under `learnDetour`.
- **Parked spots:** each parked step stores `parkedAt`, `bars`, `why`, `lesson` and
  `reviewAt` (when it was last suggested). `dueParked` and `parkedSpots` read them;
  `coachNote` draws the note outside the coach (called on every route change).
  "Another go" from a song's page goes through `learnAgain`.
- **Tunables:** `LIMB_SHARE`, `LIMB_SLIPS`, `LIMB_NOTES`, `COURSE_AT`,
  `REVIEW_AFTER`, `REVIEW_GAP`, `DETOUR_HOURS` sit with the others (`NOTCHES`,
  `PASS`, `STRUGGLE`, `PLATEAU`, `passesFor`) at the top of `learn-mode.js`.

### Bonbon and her voice

- **Picture:** one traced SVG, `images/coach/bonbon.svg` (a `body` group and an
  `eyes` group). `js/ui/bonbon.js` (`bonbonSVG(mood)`) draws her moods on top of it
  in the trace's brown strokes and pinks: new arms and sticks, eyes and brows, and
  a small sign. Older mood names (smile, encourage…) map onto the seven. The
  animation is the "Bonbon" block in `css/app.css`.
- **Voice:** `js/ui/voice.js` (`line`, `cancel`, `setVoice`, `voiceButton`); the app
  tells it when something plays with `setBusy`.
- Store keys: `coachMet` (she has said who she is), `coachVoice` (the voice is on),
  `voiceHint` (how many times the speaker tip has shown).

### The two more ways in

- `js/ui/learn-entries.js`: `LearnSpot` and `LearnLesson`, both subclasses of
  `LearnSong`, and `lessonSteps`, the lesson plan. Play mode works out the hard
  spots in its results and hands them on with `d.learnSpot(p, spots, run)`;
  `app.js` picks the right coach (`coachFor`). A spot run adds its bars to the
  song's `hard` list (the last 12 are kept).
- The one-time hints are remembered under `coachSpotHintSeen` (`play-mode.js`) and
  `coachLessonHintSeen` (`app.js`).
