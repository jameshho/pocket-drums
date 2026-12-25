---
title: Playing, scoring and the coach
kind: part
line: How Pocket hears you, what counts as on time, how points and stars work, and how Bonbon decides.
from: js/input/judge.js, js/input/midi-kit.js, js/ui/calibrate.js, js/ui/play-mode.js, js/ui/kit-panel.js, js/ui/learn-mode.js, js/ui/learn-entries.js, js/core/song-analysis.js, js/core/note-details.js, js/ui/recorder.js, docs/learn-song-coach.md, docs/timing-offset.md
checked: 1a784fd
---
## At a glance
- Heard by: an electronic kit by USB (Chrome or Edge), or the computer keyboard. The microphone only records; it never scores.
- Perfect: within 50 milliseconds. Good: within 100.
- Still counts: from 150 early to 200 late.
- Stars: 1 at 70%, 2 at 85%, 3 at 95%.
- Multiplier: one step up every 10 hits in a row, up to ×4.
- Coach speeds: 50, 75, 90, 100%.

## Who it is for
Players who want to know if they're early or late, and learners who want someone to say what to do next. It is forgiving on purpose, like a rhythm game. Without a kit the coach works too: your own answer decides.

## What it does
- **Score my playing**: each note turns green (on time) or orange with an arrow (early or late); a red cross marks a wrong drum.
- **Drum Hero**: a whole song or lesson with only falling notes, with the Recording, App drums or Click only, at 100, 90, 75 or 50%.
- **Pad check**: hit each drum once, so the app knows your kit.
- **Calibrate timing**: 16 falling snare notes at 80 beats a minute; the app sets your Hit timing.
- **The coach**: on a song, on a course lesson, or on the hard bars after a Drum Hero run.

## Rules
**One hit**

| Word | How far off | Points in Drum Hero | Share for accuracy |
|---|---|---|---|
| Perfect | up to 50 ms | 100 | 1 |
| Good | up to 100 ms | 75 | 0.75 |
| Early | up to 150 ms before | 40 | 0.4 |
| Late | up to 200 ms after | 40 | 0.4 |
| Missed | not played in time | 0 | 0 |
| Wrong hit | a drum nobody asked for | 0 | 0, and it counts as one more note |

- Points are multiplied by ×1 to ×4. A miss or a wrong hit drops it to ×1 and ends the streak. Early and late hits keep the streak.
- Accuracy is the shares added up, divided by all notes and wrong hits.
- Drums your kit doesn't have are not scored. How hard you hit and how open the hi-hat is are not scored either.
- Small extra strokes are forgiven: the soft notes before a flam or drag, the bounces of a buzz roll, a double trigger, and a hi-hat pedal the song never uses.
- Jumping ahead counts the skipped notes as missed. Going back wipes the score from that point.
- The best result is kept for each song. A run at a faster speed replaces one at a slower speed.

**On the practice screen** the score is stricter: only hits within 50 ms count, divided by all notes and wrong hits.

**A coach round**
1. Bonbon suggests bars and a speed, and waits for OK.
2. The bars loop, then stop by themselves: 4 times for 1 or 2 bars, 3 times for 3 or 4 bars, twice for more.
3. "How did that feel?" I'm confident, Still need more practice, or I'm having a tough time.

## How it works
**How the coach splits a song**: she compares all bars, finds the main groove, and rates each bar from 0 to 10 for difficulty. Then for each new part of the song: its groove, its tricky spots (with one bar before), the whole part, and the way in from the part before. Last comes the whole song.

**What makes a bar hard**: many notes, fast hands, two quick kicks, triplets, kicks between the hand notes, several toms, an open hi-hat off the beat.

**What your answer does**
- **Confident**: one notch faster. At 100% the step is done. If the last pass was under 70% she asks for one more, but you may go on.
- **More practice**: the same again with a tip. If the last two passes were 90% or better she offers to speed up. The third time in a row she offers a notch slower.
- **Tough time**: she changes one thing: slower, only the hands or only the feet, a smaller piece, a listen round, a five-minute lesson from the course, or parking the step for later.
- The scores can question your answer. They never overrule it.

**The whole song** counts as learned at 90% at full speed. Below that you can still choose Call it learned.

**The hardest bars** after a run: up to three. A missed note or a wrong hit weighs 1, a hit more than 100 ms off weighs a half.

**Leaning**: a drum is named as early or late when it is off by 12 ms or more on average, over at least 3 hits.

**The keyboard as a kit**: A hi-hat, S crash, D snare, G and H toms, J floor tom, K ride, B kick, C hi-hat pedal.

There is no chance in any of this: the same playing gets the same score, and the same song the same steps.

## Numbers to tune
**Hearing and scoring**

| What | Now | What changing it does |
|---|---|---|
| Perfect | 50 ms either side | Smaller is stricter; also changes the practice score |
| Good | 100 ms either side | Smaller turns more hits into Early or Late |
| Earliest hit that counts | 150 ms before | Smaller gives more wrong hits |
| Latest hit that counts | 200 ms after | Smaller gives more misses |
| Points | 100, 75, 40, 40 | Changes how much timing is worth |
| Shares for accuracy | 1, 0.75, 0.4, 0.4 | Higher makes stars easier |
| Multiplier step | every 10 hits, up to ×4 | Lower climbs faster |
| Stars | 70, 85, 95% | Lower gives stars sooner |
| Hit timing | 5 ms a tap (1 with Shift), 300 either way | Bigger steps are quicker, less exact |
| Hits the timing meter remembers | 16 | More is steadier but slower to react |
| Calibration | 16 notes at 80, at least 10 heard | More notes are more exact |
| Calibration refuses uneven hits | when they spread over 80 ms | Higher accepts shakier playing |
| Double trigger ignored | within 30 ms | Higher hides more real extra hits |

**The coach**

| What | Now | What changing it does |
|---|---|---|
| Speeds | 50, 75, 90, 100% | More steps climb more gently |
| Sounds ready | 90% | Lower moves on sooner |
| Struggling | under 70% | Higher questions "confident" more often |
| Start speed | groove 90%, spot rated 6 or more 75%, 8 or more 50% | Slower starts are easier but longer |
| Course lesson start | 75%, or 50% for hard ones, not under about 50 beats a minute | The same for lessons |
| A tricky spot | rated 6 or more, or 3.5 if it comes once or twice | Lower gives more steps |
| Spots in one part of a song | 3 at most, each up to 2 bars | Higher makes the plan longer |
| Offers a notch slower | after 3 times More practice | Lower helps sooner |
| Offers hands or feet only | 70% of the slips, and at least 3, in one part | Lower suggests it more |
| Suggests a course lesson | at the second Tough time | 1 suggests it at once |
| Brings back a parked spot | after 2 days, then not for 3 days | Shorter reminds more |
| Way back from a course lesson | stays 12 hours | Longer keeps the note on screen |
| New signs explained before a step | 2 at most | More explains more before you play |

## Your decisions
None is recorded in Judgment for scoring or the coach. The documents say the timing windows are forgiving on purpose (16 December 2026).

## Not wanted
- A click that drops out to test your time.
- A loop that speeds up by itself.
- A strip that shows which bars you have down.
- Two sticks that show which hand plays.
- Playing the drums with your fingers on the screen.
- A listening game where you copy Bonbon.

## Open points
- An acoustic kit can't be scored.
- Bluetooth headphones often sound late: calibrate or nudge Hit timing after changing headphones.
- Drum Hero and the practice screen count differently, so the same playing gives two percentages.

## Ideas to build on
- A plain hint such as "you're running 32 ms late" when your last 16 hits lean one way. It would only tell you, never change anything.

## How to ask for changes
- "Make Perfect stricter: 35 milliseconds instead of 50."
- "Give the third star at 92%."
- "Let Bonbon suggest hands only sooner."
- "Add a coach speed of 60% between 50 and 75."
- "Call a song learned at 85% instead of 90%."

## For Claude
- Windows, points and multiplier: top of `js/input/judge.js`. Stars: `starsFor` in `js/ui/play-mode.js`. Coach limits: top of `js/ui/learn-mode.js`; spots: `ANALYSIS` in `js/core/song-analysis.js`.
- `node tools/song-plan.mjs <id>` prints a song's coach plan.
- Speeds are written in three places: `play-mode.js`, `song-pop.js` (`SPEEDS`) and `learn-mode.js` (`NOTCHES`).
- Trap: `ON_TIME` and `GOOD` are also drawn by `js/visual/lanes-view.js`, and the calibration card and docs name numbers in words.
- Trap: changing how bars are rated changes the step names, and saved coach progress hangs on them.
