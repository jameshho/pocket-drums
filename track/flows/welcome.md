---
from: docs/onboarding.md
---
# First start

The first time Pocket opens, Bonbon says hello, shows what's inside and asks what you want to do.

```mermaid
flowchart TD
  %% phonehello, phonetour and phonechoose: only on a phone
  phonehello[Phone welcome] -->|Let's go| phonetour[Phone tour]
  phonehello -->|Skip the tour| phonechoose[What shall we play?]
  phonetour -->|Got it| phonechoose
  phonechoose -->|Play a pattern| sets[How much of a challenge?]
  phonechoose -->|Play a song| Songs
  phonechoose -->|Take a lesson| Level
  phonechoose -->|Just look around| Home
  Hello[Welcome card] -->|Show me| Cards[Overview cards]
  Hello -->|Skip setup| Home[Home]
  Cards -->|Got it| Choose[What do you want to do?]
  Choose -->|Look around| Home
  Choose -->|Try it| Guided[Guided Drum Hero animation]
  Guided -->|Yes, let's go| Level[How much have you played?]
  Choose -->|Learn drums| Level
  Level -->|your level| Input[What will you play on?]
  Input -->|Computer keyboard| Keys[Keyboard try-out]
  Keys -->|Done or Skip this| Start[Where do you want to start?]
  Input -->|Acoustic kit or nothing| Start
  Start -->|Follow the course| Chapter[Chapter overview]
  Start -->|Learn a song I pick| Songs[Songs page]
  Start -->|Just have fun| Herolist[Drum Hero song list]
```

![What do you want to do?](../pictures/first-choose.jpg)

## At a glance
| | |
| --- | --- |
| Who | Bonbon, in a speech bubble over the app |
| You choose | Look around, Try it, or Learn drums |
| It asks | your level, what you play on, where to start |
| It keeps | your level, what you play on, your goal, and that the overview was seen |
| Takes | about two minutes; every card can be skipped |
| On a phone | a welcome, a tour you swipe and one choice |
| Ends at | Home, a chapter, the Songs page or Drum Hero |

## How it goes
1. The welcome card: Show me opens the overview cards; Skip setup goes straight to Home.
2. Overview cards, one per feature: Course, Songs, Drum Hero, Play with song and Scoring. Got it asks what you want to do.
3. Look around goes to Home.
4. Try it: guided Drum Hero, Bonbon calls out each drum as it falls, then asks if you want to learn properly. Yes goes on to your level.
5. Learn drums: how much have you played? Never played, A little, I play songs, or Not sure.
6. What will you play on? Electronic kit (only in Chrome or Edge), Computer keyboard, or Acoustic kit, practice pad or nothing yet.
7. The keyboard try-out: hit D for the snare. Done or Skip this goes on.
8. Where do you want to start? Follow the course opens a chapter, Learn a song I pick opens Songs, Just have fun opens Drum Hero.

9. On a phone it is shorter: Bonbon on a full screen, a tour of three pages you swipe, then Play a pattern, Play a song or Take a lesson. Take a lesson asks your level and opens the chapter for it.

## When it goes wrong
- No kit found: Bonbon says to check it's plugged in and switched on, with Look again, Use the keyboard and Back.
- Without a kit or keys in Try it, each called note waits a moment, then plays itself and moves on.

## Good to know
- Not sure starts at Beginner; a short check is planned but not built.
- Settings has Run setup again and Show the tour again.
- Players from before the first start never see it: having practised anything counts as done.

## From
[First run: onboarding](../../docs/onboarding.md)
