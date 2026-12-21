# Practice log

Pocket keeps a small record of your practice on this device only. It is saved under the
`pocket.practice.v1` key in localStorage, apart from the settings. The code is in
`js/core/practice-log.js`.

## What it records

- **Time per day** and **time per lesson or song**. Days older than 400 days are dropped.
- **Plays.** A start counts as one play once it has gone on for 30 seconds of counted practice.
- **Streak.** This is the number of days in a row with at least 2 minutes of practice. Today
  doesn't break the streak until it is over, so a streak that reached yesterday still shows.
- **Where you left off.** This is the last lesson or song you practised, and the mode you used:
  the score, the coach or Drum Hero. For a score of 9 bars or more, it also keeps the bar you
  stopped on.

## What counts as practice time

Every 5 seconds the app adds 5 seconds when all of these are true:

1. You are on a practice screen: a lesson, a song, the coach or Drum Hero. Browsing the
   library never counts.
2. The page is on screen. A hidden tab, a locked phone or another app in front never counts.
3. You are active. That means a tap, key, scroll or kit hit in the last minute. While
   something plays, the last one can be up to 6 minutes ago. A loop left running on its own
   stops counting after 6 minutes.

A tick never adds more than 5 seconds. A phone that slept or a slowed background tab adds
nothing extra.

Only practice sets where you left off. Opening a song and leaving without playing or tapping
anything doesn't change it.

## Where it shows

- **Home:** "Your practice" shows today, this week, the streak and the last 7 days.
- **Welcome back:** on opening the app, or coming back after 30 minutes away, the coach
  offers to carry on where you left off. It does this only on Home and never during the
  first-run welcome. "Carry on" opens the coach, or the score at the saved bar.
- **Scores:** a long song opens at the bar where you stopped and shows a short note.
  Restart goes back to the top. Playing to the end clears the saved bar.
- **Song cards:** these show "Played N× · time" once a song has been played.
- **Songs page:** with no search or filter, it shows **Continue** first (songs you've played,
  latest first), then **Try next**. You can also group the page by **Played or not**.

## Try next rules

These are simple fixed rules. Difficulty is the song's level from 1 to 10.

- A song is **comfortable** once it has 3 plays, 15 minutes of practice or 2 stars in Drum Hero.
- The **base level** is the hardest comfortable song. Without one, it is the easiest song
  you've played.
- The picks, from songs not played yet:
  - **A step up:** up to 2 levels above the base.
  - **At your level:** the base or one level below, nearest the base first.
  - **Easy win:** easier than that.
- Ties go to the genre you practise most.
- With nothing played, it suggests the easiest songs as **Good first song**.
