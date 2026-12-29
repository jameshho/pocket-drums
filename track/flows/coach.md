---
from: docs/learn-song-coach.md
---
# Learn with the coach

Bonbon splits a song into small steps and works each one in short rounds; how it felt decides what comes next.

```mermaid
flowchart TD
  Plan[Coach plan] -->|Start| Offer[Coach, a round offered]
  Offer -->|OK, let's go| Round[Coach round animation]
  Offer -->|I know this| Offer
  Round -.->|the last pass| Feel[Coach, how did that feel?]
  Feel -->|I'm confident| Offer
  Feel -->|Still need more practice| Round
  Feel -->|I'm having a tough time| Easier[Coach, making it easier]
  Easier -->|OK| Round
  Offer -->|Plan| Plan
  Lessoncoach[Lesson coach] -->|Start| Offer
```

![A round offered](../pictures/coach-offer.jpg)

## At a glance
| | |
| --- | --- |
| Opens from | Learn with the coach on a song, Learn it with the coach in Drum Hero, Coach on a lesson |
| Steps | the grooves, the tricky spots, each section, the joins, then the whole song |
| A round | a few passes of the step's bars at a set speed: 50, 75, 90 or 100% |
| You play | Both, Hands or Feet; the app drums play the rest |
| Without a kit | you say how it felt; with a kit the scores can question it |
| Learned | 90% at full speed on the whole song |
| Kept | each song's progress, on this device |

## How it goes
1. The plan lists every step; Start begins at the first one not done.
2. Each step is offered with its bars, speed and passes; Listen first plays it, I know this skips it.
3. OK, let's go loops the bars; the dots fill pass by pass.
4. After the last pass: How did that feel?
5. I'm confident goes up a notch, or on to the next step at full speed.
6. Still need more practice plays the same round again.
7. I'm having a tough time makes it easier: slower, fewer bars, or hands or feet alone.
8. Plan shows the whole plan again.
9. On a course lesson the coach has one step: listen, then play it slowly and speed up a notch at a time.

## When it goes wrong
- A spot that stays tough can be parked for later; a few days on, the coach suggests Another go.
- On the second tough time, if a course lesson teaches that technique, the coach can suggest it and keep your place.

## Good to know
- Bonbon can read her lines aloud: off until you turn it on, and quiet while anything plays.
- From Drum Hero's results, Practise with the coach takes just the hardest bars, then back to Drum Hero.
- Leaving the coach goes back to where you came from.

## From
[Learn this song: the coach](../../docs/learn-song-coach.md)
