---
from: README.md#drum-hero
---
# Drum Hero

Play a whole song or lesson with only the falling notes, and see how well you did.

```mermaid
flowchart TD
  Herolist[Drum Hero song list] -->|a song or lesson| Card[Song card]
  Herolist -->|Connect kit| Kit[Electronic kit]
  Card -->|Play| Run[Drum Hero run animation]
  Card -->|Learn it with the coach| Coach[Learn with the coach]
  Run -->|Pause or Space| Paused[Drum Hero, paused]
  Paused -->|Resume| Run
  Run -.->|the last note| Results[Results card]
  Results -->|Practise these bars| Bars[Practise these bars panel]
  Results -->|Practise with the coach| Coach
  Results -->|Play again| Run
  Results -->|Choose another| Herolist
```

![The song card](../pictures/hero-card.jpg)

## At a glance
| | |
| --- | --- |
| Pick | Songs or Lessons; Play again, Recommended and All songs |
| Speed | 100, 90, 75 or 50%; with the recording, the speeds its player offers |
| Sound | the Recording (you are the drummer), App drums, or Click only |
| Lanes | hi-hat, crash, snare, tom 1, tom 2, floor tom, ride, hi-hat pedal, left to right |
| Grades | Perfect within 50 ms, Good within 100 ms, else Early or Late |
| Stars | one, two or three at 70, 85 and 95% accuracy |
| Kept | the best result per song or lesson |

## How it goes
1. Pick a song or a lesson: its card shows the cover, your high score, the speed and the sound. Connect kit, at the top of the list, opens the kit panel.
2. Play: a countdown, then the notes fall and each hit is graded at the line.
3. Pause (or Space) stops it, with Resume, Back 15 s, Change sound and a restart at another speed.
4. After the last note, the results card: stars, accuracy, the count of each grade, the best combo and up to three hardest bars.
5. Practise these bars loops them in a small panel over the game, then Play again or back to the results.
6. Practise with the coach works just those bars, slower first, then back to Drum Hero.
7. Play again starts the run again; Choose another goes back to the list.
8. Learn it with the coach on a full song opens the coach.

## When it goes wrong
- Without a kit (or in Safari and Firefox) you can still play along, but nothing is scored.
- Skipping ahead on the bar at the top counts the skipped notes as missed; going back wipes the score from there.

## Good to know
- A run at a faster speed replaces a best at a slower one.
- Quit (Esc) leaves at any time; Back 15 s is also ←.

## From
[README: Drum Hero](../../README.md#drum-hero)
