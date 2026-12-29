---
title: Pocket
kind: app
line: Learn the drums with a course, real songs, falling notes and a coach called Bonbon.
from: README.md, index.html, js/app.js, js/ui/store.js, js/ui/views.js, js/ui/onboarding.js, js/ui/bonbon.js, js/ui/voice.js, js/ui/song-sync.js, js/ui/recorder.js, js/core/practice-log.js, js/audio/engine.js, js/visual/kit-view.js, js/visual/lanes-view.js, css/app.css, data/catalog.json, docs/onboarding.md, docs/practice-log.md, docs/song-research.md, samples/CREDITS.txt
checked: 1a784fd
---
## At a glance
- What it is: a drum practice app that runs in a browser, on phone, tablet and computer. It can be put on the home screen.
- Contents: 458 lessons and scores: a course of 17 chapters and 51 real songs.
- Language: English. Two songs have Chinese titles: 海闊天空 (Cantopop) and 红色高跟鞋 (Mandopop).
- Internet: works offline. Only Play with song needs a connection, for the recording on YouTube.
- Scoring: with an electronic kit or the computer keyboard. Chrome or Edge is needed for a kit.
- Cost: nothing. No account.
- State: made to be used as a web page online. The five newest changes (23 and 24 December) are only on this Mac.

## Who it is for
- Someone learning drums, from never having held sticks up to expert pieces. The first questions sort you into Beginner, Elementary or Intermediate+.
- Someone who wants to play real songs, not only exercises.
- A friend who just wants to try it: a two-minute demo without questions.
- With an electronic kit you get scores. With an acoustic kit or nothing you play along and say yourself how it went.

## What it does
- **Course**: one route from the first count to the final pieces.
- **Songs**: each song has short four-bar lessons on its hardest parts, then the whole song.
- **Patterns**: 88 lessons without a song, in five groups: Fundamentals, Grooves, Fills, Rudiments, Coordination & Techniques.
- **Drum Hero**: notes fall, you hit them, you get points and stars.
- **Learn with the coach**: Bonbon splits a song into small steps and asks how each felt.
- **Play with song**: the real recording plays and the score follows it.
- **Record takes**: record your own drums, play them back with the song, save them.
- **My Scores**: scores you import yourself, kept on that device.
- **Favorites**, a mixer, a metronome, looping, count-in and tempo from 30 to 240.

Two more pages go deeper: **Course and songs**, and **Playing, scoring and the coach**.

## Roles and characters
**Bonbon**, the coach: a round pink pig with drumsticks. She leads the first start, coaches songs and points things out once. She has no mouth: eyes, brows, arms and a small sign show her mood.

| Mood | When you see it |
|---|---|
| Waving hello | The plan, first words, notes outside the coach |
| One stick up, ready | She suggests what to play next |
| Listening, with a music note | While you play |
| Thinking | "How did that feel?" |
| Cheering | You're confident, a step or the song is done |
| Worried, with a sweat drop | You had a tough time |
| Asleep, "Zz" | A step is parked for later |

![Bonbon](images/coach/bonbon.svg)

## How it works
- **Every drum sound is a real recording**, played louder or softer from different samples. Slowing down never changes the pitch.
- **The picture follows the sound**: score, kit and falling notes all follow what you hear.
- **Play with song** lets the recording lead and moves the score and the app's drums along with it. The app's drums start off, so you hear only the record.
- **Practice time** counts only on a practice screen, with the page in front, while you're active.
- **Carry on** on Home goes back to the last thing you practised, at the bar where you stopped on longer scores.
- **Settings are kept on each device.** A phone and a computer don't share them.

## Screens
| Screen | What you see |
|---|---|
| Home | The big Carry on card, your practice (today, this week, streak, last 7 days), Favorites, Recently practiced |
| Patterns, Songs, Course | Cards or lists with search, filters and sorting |
| Practice | The score, and views to add the kit or the falling notes; play, loop, metronome, tempo |
| Drum Hero | Song choice, the falling notes, results |
| The coach | The score beside the falling notes, with Bonbon's card |
| Settings | Notation, audio, electronic kit, Bonbon's voice, run setup again, show the tour again |

On an upright phone Home, Patterns, Songs, Drum Hero and Course are a bar at the bottom. It goes away while you practise.

## Numbers to tune
Scoring and coach numbers are on the page Playing, scoring and the coach.

| What | Now | What changing it does |
|---|---|---|
| Tempo range | 30 to 240 beats a minute | Wider allows slower or faster practice |
| Tempo buttons | 1 step a tap, 2 while held | Bigger is quicker, less exact |
| Count-in | 1 bar | 0 starts at once, more gives time |
| Speeds with the recording | 100, 75, 50% | Depends on what YouTube offers |
| Sync buttons for a song | 0.02 seconds a tap | Finer or coarser |
| Falling notes: how far ahead you see | 2.2 seconds | Longer shows more, notes fall slower |
| A lit drum stays lit | 0.24 seconds | Longer glows more |
| Ring before the next hit on the kit | 0.45 seconds ahead | Longer warns earlier |
| Short lessons grow to fill the screen | up to 1.5 times, for 1 or 2 lines | Higher makes notes bigger |
| Notation size | 0.7 to 1.6 times | Wider range for small or large screens |
| The score follows again after you scroll | 2.5 seconds | Longer leaves you alone longer |
| Loudness of the drums and the click | 80% and 70% | Starting values in the mixer |
| Practice for a streak day | 2 minutes | Higher makes a streak harder |
| A start counts as a play | after 30 seconds | Lower counts short tries |
| Idle time still counted | 1 minute, 6 minutes while something plays | Longer counts breaks as practice |
| Reopens at your bar | scores of 9 bars or more | Lower does it for short lessons too |
| Bonbon offers to carry on | after 30 minutes away | Shorter asks more often |
| Preview on a card | 2 bars | Longer plays more |

## Look and art
- Black and white, with gold for what is active or playing. It is dark unless you turn off Dark mode in Settings.
- **One colour for each drum**, the same on the kit, in the falling notes and in coloured notes: hi-hat light cyan, crash blue, ride lavender, snare red, tom 1 yellow, tom 2 orange, floor tom pink, kick green. Chosen so they stay apart for red-green colour blindness.
- **Songs**: one flat colour from the cover replaces the gold while you practise. 12 songs stay gold.
- **The kit** is drawn from the drummer's seat, in code, not a picture file.
- **Sheet music on paper**: black notes on cream, a switch in Settings.
- Covers are small square album covers. Four songs have none and show a plain placeholder.
- Bonbon was traced into one picture; her moods are drawn on top by the app.

![The app icon: Peeking out of the pocket](icons/icon-512.png)
![Drum Hero, from the first-start tour; the lanes now start with the hi-hat](images/onboarding/drum-hero.png)
![Drum Hero's results](images/onboarding/scoring.png)
![The Songs page, from the tour](images/onboarding/songs.png)
![Play with song, from the tour](images/onboarding/play-with-song.png)

## Sound and voice
- The kit is Big Rusty Drums, a free recorded acoustic kit (free to use without conditions).
- An open hi-hat is cut off when you close it, as on a real kit.
- Bonbon can read her lines aloud with the device's own English voice. Off until you turn it on. She is quiet while anything plays.

## Data and privacy
- Favorites, bests, practice time, imported scores and recordings stay in that browser on that device. Nothing is uploaded.
- Clearing the browser's data removes them.
- Play with song loads YouTube.
- The app is meant to be online for anyone, so nothing private belongs in its files.

## Your decisions
- 24 December 2026: Home lines up with one clear Carry on (built, waiting for your look).
- 23 December 2026: the new kit seen from the drummer's seat, "make sure each is color coded".
- 23 December 2026: each song in its own flat colour, without the glow.
- 23 December 2026: sheet music on paper, a bar at the bottom on phones, and short lessons that fill the screen.
- 23 December 2026: the icon "Peeking out of the pocket".

## Not wanted
- Songs as a wall of album covers.
- A practice calendar on Home.
- A kit that looks like real drums, and the same kit "beautifully drawn" with sparkle and a rug. You said the current colours are clearer.
- A soft glow in the song's colours behind the practice screen: "what you showed me doesn't look that good".
- A click that drops out to test your time.
- A loop that speeds up by itself.
- A five-minute warm-up made for today.
- Songs you are ready for.
- A strip that shows which bars you have down.
- Two sticks that show which hand plays.
- Making your own beat by tapping squares.
- Playing the drums with your fingers on the screen.
- A listening game where you copy Bonbon.
- Words of a chapter shown and played; signs in a score explained in a line above it.
- A daily backup made while the app stays open.

## Open points
- The newest looks are not online yet. Putting them online needs your yes.
- An electronic kit doesn't work in Safari or Firefox.
- The first-start pictures show the lanes in an older order (crash first) and an older look.
- Four songs have no cover: I Don't Want to Miss a Thing, Sugar, Something Just Like This, You Give Love a Bad Name.
- "Not sure" in the first questions simply starts at Beginner; the planned short check isn't built.

## Ideas to build on
Written down as not built yet:
- A quick check with two short grooves for people who don't know their level.
- A "Your level" row in Settings, and the level moving up by itself after three Drum Hero results of 90% or more on harder songs.
- Song lists ordered for your level.
- Next songs: with a half-time chorus, a shuffle or a sixteenth-note hi-hat, as a bridge into Ghost Notes & Funk.
- Under the timing meter, a plain hint such as "you're running 32 ms late".

## How to ask for changes
- "Add the song … to Pocket, with its lessons." (Name the song and artist.)
- "In Drum Hero, show the notes 3 seconds ahead instead of 2.2."
- "Make the pictures of the first start again, with the new lanes."
- "Add covers for Sugar and Something Just Like This."
- "Put the newest Pocket online."

## For Claude
- Plain HTML, CSS and JavaScript, no build step. `python3.13 tools/serve.py` (port 8173).
- After any change: `node tools/validate-patterns.mjs`, then `node tools/build-sw.mjs` (offline list).
- Adding a song: follow `docs/adding-a-song.md`; `tools/add-song.py` does the shared edits. Never put YouTube channel names in files.
- Colours: top of `css/app.css`; a song's colour: `tools/song-colors.py`, saved in `data/catalog.json`. First-start pictures: `tools/tour-shots.mjs`.
- `data/` here is the app's own content and in git. The user's data is only in the browser's storage (`pocket.*` keys).
- Trap: `README.md` is partly behind the code (course table, "no progress display").
- Trap: don't add a new saved key to `PREFS` in `js/ui/store.js` unless "Reset to defaults" may clear it.
