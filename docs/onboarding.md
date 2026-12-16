# First run: onboarding (design)

What a newcomer sees the first time they open Pocket. Today the app has no first-run
flow: Home shows a "Start practicing" card with the course's first lesson, and a
one-time overlay labels the transport bar. This adds a short welcome that:
- finds out how good they are,
- sets up their kit, keyboard or nothing,
- drops them into the right first thing to play.

A **coach character** leads it, talking to you in speech bubbles the way a coaching
app's tutor does, and gives a short tour of every feature with a picture of each, so
the player knows what's there whichever door they pick.

Like the [song coach](learn-song-coach.md), it is a small state machine with scripted
lines. It takes about two minutes, every screen can be skipped, and every answer can
be changed later in Settings.

## The decision tree

```mermaid
flowchart TD
  A[First open] --> W[Welcome to Pocket:<br/>learn drums with real songs]
  W --> L{How much have you played?}
  L -- Never --> L1[Beginner]
  L -- A little: basic beats --> L2[Elementary]
  L -- I play in songs / a band --> L3[Intermediate+]
  L -- Not sure --> CHK[Quick check: two short grooves,<br/>tell me which felt easy]
  CHK --> L1 & L2 & L3

  L1 & L2 & L3 --> K{What will you play on?}
  K -- Electronic kit --> MIDI[Connect it: plug in USB / Bluetooth MIDI]
  MIDI --> MOK{Found it?}
  MOK -- yes --> PAD[Hit each drum once: check the pads]
  MOK -- no --> MHELP[Tips: cable, browser support.<br/>Try again / use the keyboard / skip] --> K
  K -- Computer keyboard --> KEYS[Show the keys: A S D G H J K, B kick.<br/>Try: hit the snare D]
  K -- Acoustic kit / pads / nothing --> NONE[That's fine: you'll play along and<br/>tell the app how it went]
  PAD & KEYS & NONE --> TOUR[Coach tour: one card per feature<br/>Course · Songs · Drum Hero · Play with song · Scoring]
  TOUR --> G{What do you want to do first?}

  G -- Learn from scratch --> C[Course: lesson 1, or the chapter for their level]
  G -- Play a song --> S[Songs filtered to their level,<br/>easiest first; offer Learn this song]
  G -- Just play / have fun --> H[Drum Hero, songs at their level]
  C & S & H --> T[First play: a short tour of the controls<br/>the existing overlay, only what's on screen]
  T --> END[Done. Home now leads with Continue]
```

## The coach

One character carries onboarding, the [song coach](learn-song-coach.md) and the
course's tips, so the app has one voice.

- **Look: placeholder for now.** The character art will be supplied later. Until
  then the avatar is a plain circle with a drumstick icon, about 56 px, in
  `images/coach/placeholder.svg`. The code asks for a mood (smile, think, cheer,
  encourage) and loads `images/coach/<mood>.svg`, falling back to the placeholder, so
  the real character drops in by adding files, with no code changes.
- **Name:** "Coach" until the character comes with its own name.
- **Speech bubble:** the avatar sits bottom-left with a bubble beside it. Lines type in
  quickly (or appear at once with reduced motion), one or two sentences each, with
  **Next** and, where it fits, a second choice button. **Skip tour** is always there.
- **Two ways to show a feature:**
  - **Picture card:** the bubble holds a screenshot or a short looping clip (a few
    seconds, muted) of the feature. Used in the onboarding tour, before you've opened
    anything.
  - **Spotlight:** later, on a real screen, the rest of the page dims and the coach
    points at one control, e.g. the Learn this song button. This replaces today's
    one-time overlay that labels the transport bar.
- **Mock-up:**

  ```text
  ┌───────────────────────────────────────────────┐
  │   ┌─────────────────────────────────────────┐ │
  │   │ [ screenshot: falling notes, Drum Hero ]│ │
  │   └─────────────────────────────────────────┘ │
  │   Drum Hero: notes fall to the line, you hit │
  │   them as they land. Perfect, Good, Miss.    │
  │                          ● ● ○ ○ ○   [Next ▸] │
  └──┬────────────────────────────────────────────┘
   (◕‿◕)  Coach                       Skip tour
  ```

## Each step

### 1. Welcome
One screen with the app's name, a sentence on what it does, and two buttons:
**Let's go** and **Skip setup**.

Skip goes straight to Home with the defaults: Beginner, no kit.

### 2. How much have you played?
Four answers, each with a one-line description so people place themselves honestly:

| Answer | Sets the level to | Means |
| --- | --- | --- |
| **Never played** | Beginner (1–2) | Course from lesson 1, songs rated 1–2 first, the count-in on, starting at 75 % speed |
| **A little** ("I know a basic rock beat") | Elementary (3–4) | Course from the first chapter at that level |
| **I play songs** ("in a band, or along with music") | Intermediate+ (5+) | Songs and Drum Hero first, the course offered as a refresher |
| **Not sure** | — | A quick check: play two 4-bar grooves (a basic 8th rock beat, then one with 16th hi-hats and a kick pickup). "Which felt comfortable?" With a kit or keys on, the score decides. |

The level is a starting point, not a gate. It changes:
- the order of lists (their level first),
- the start speed,
- which songs Home recommends.

Nothing is hidden or locked.

### 3. What will you play on?

- **Electronic kit.** Connect over USB or Bluetooth MIDI, then:
  - **Pad check:** this exists already. Hit each drum once, and remap any pad the app
    heard wrongly.
  - No timing calibration. If hits ever feel off, the **±** on the timing meter
    shifts them (see [timing-offset.md](timing-offset.md)).

  If nothing is found, the coach gives tips (check the cable, Safari has no Web MIDI,
  use Chrome or Edge) and offers the keyboard or skipping.
- **Computer keyboard.** Show the kit layout with the keys, then ask for one hit:
  "Hit D for the snare." Hearing it confirms it works.
- **Acoustic kit, practice pad, or nothing yet.** "That's fine. You'll play along, and
  after each run you tell the app how it went." Scoring stays off, and the song coach
  uses its "how did it feel?" check.

### 4. The tour
Whatever they'll pick next, the coach shows every feature once: one picture card each,
five cards, about 10 seconds a card. Dots show how far along they are, and Skip tour
jumps to the next step.

| Card | Picture | Coach says |
| --- | --- | --- |
| **Course** | The course map with chapters, and a lesson's score | "The course goes from your first beat to full songs, a few minutes a lesson. I'll keep track of where you are." |
| **Songs** | The song list with stars, and a full score | "Real songs, written out bar by bar. Each one is split into 4-bar lessons, and I can take you through the whole thing." |
| **Drum Hero** | Falling notes with the hit line and the streak | "Notes fall, you hit them as they land. Perfect, Good or Miss, and a streak to chase." |
| **Play with song** | The score beside the playing recording | "Play along with the real recording. Slow it down, loop a part, and the score follows." |
| **Scoring** (only with a kit or keys) | Green and orange notes, and the timing meter | "I'll tell you if you're early or late on every note. If it ever feels off, nudge it with the ±." |

With no kit, the last card instead says: "No kit? After each run you tell me how it
went, and I'll pick what's next."

Pictures are real screenshots of the app at the player's theme (light or dark), kept
in `images/onboarding/`. The Drum Hero and Play with song cards can be 3-second clips.

### 5. What do you want to do first?

| Answer | Goes to |
| --- | --- |
| **Learn from scratch** | The course, at the first lesson for their level |
| **Play a song** | Songs at their level, easiest first, with **Learn this song** offered on each |
| **Just have fun** | Drum Hero at their level |

### 6. First play
The first time a screen with controls opens, the coach spotlights only what is on that
screen, one control at a time (the play button, speed, loop), in place of today's
overlay. After that, Home leads with **Continue** (the last
lesson or song) instead of "Start practicing".

## How it joins the course

The course is already a path: chapters of technique sections with songs placed
inside them, for example:
- Pulse & Counting
- First Grooves
- First Fills
- Hi-Hat Sounds & Feel
- Sixteenth Notes, …
- the Songbooks

Onboarding doesn't add a second path. It **finds the player's place on this
one**, and everything after it hands back to the course.

| Answer | Starts at |
| --- | --- |
| Never played | Pulse & Counting, lesson 1 |
| A little | First Fills. First, one check from the end of First Grooves; if it's shaky, the coach starts First Grooves instead |
| I play songs | The first chapter whose check they don't pass. The checks are the last lesson of First Grooves, Sixteenth Notes, Triplets & Shuffle and Ghost Notes & Funk, in that order. With no kit, the player says how each one felt |

- **Placement checks:** these are existing course lessons, not new content. Each one
  passed marks its chapter as done (they can still open it). The player lands on the
  next chapter, so the course map shows them where they are.
- **Songs inside the course:** a song section in a chapter (Yellow in Hi-Hat Sounds &
  Feel, 24K Magic in A Tour of Styles…) gets **Learn this song**. That opens the song
  coach for the full song, so the course goes from "the 4-bar lessons" to "the whole
  song" in one step.
- **Feeding back:** when the song coach finds a spot that leans on a skill the course
  teaches, it links to that skill. The skill comes from the spot's "why" tag:
  - triplets → Triplets & Shuffle
  - ghost notes → Ghost Notes & Funk
  - kick doubles → Sixteenth Notes, "Kicks between the hats"

  Struggling on a song can then send the player to a five-minute lesson and back.
- **Home:** after onboarding, Home leads with **Continue**, the next course step. The
  next song at their level, and Drum Hero, sit beside it, so course, songs and game
  feel like one flow.

## Coach lines

| When | Line |
| --- | --- |
| Welcome | "Welcome to Pocket. Learn to play drums along with real songs, one groove at a time." |
| Level | "How much have you played? This just picks where to start; you can go anywhere." |
| Kit found | "Found your {kit}. Let's check the pads: hit each drum once." |
| Kit not found | "No kit yet. Check it's plugged in, or use the keyboard for now." |
| Keyboard | "Your home row is the kit. Try it: hit D for the snare." |
| No kit | "No kit needed. Play along, and tell the app how it went after each run." |
| Tour start | "Before we start, here's what's in Pocket. Five quick cards." |
| Tour end | "That's everything. Where do you want to start?" |
| Finish (beginner) | "Start with lesson 1: one beat, slow, with a count-in. Five minutes." |
| Finish (player) | "Here are songs at your level, easiest first. Pick one, or let the coach take you through it." |

## Kept and changed later

- **What's stored:** `onboarded: true`, `level`, `input` (kit / keys / none),
  `goal` and `toured`, all in `store`.
- **Changing it in Settings:**
  - a "Your level" row,
  - the existing Electronic kit row,
  - **Run setup again**,
  - **Show the tour again**.
- **Getting better:** the level moves up by itself after three Drum Hero results of 90 %
  or more on songs above the current level. A one-line note says so, and offers to
  undo it.

## Open questions

- Should the "Not sure" check always run, so the level comes from a score when there's
  a kit, or stay optional?
- Is a goal question needed at all, or should Home just show all three doors (course,
  songs, Drum Hero) at their level?
- The tour comes before "what do you want to do first?", so the choice is informed.
  Or should it come after, ending on the feature they picked?
- Picture cards (simple, done once) or spotlights on the live screens (always up to
  date, more work)? The design uses cards in onboarding and spotlights later.
