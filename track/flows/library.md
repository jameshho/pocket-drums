---
from: README.md#library
---
# Library

Where you find something to play: Home picks up where you were, and Patterns, Songs and the Course hold every lesson.

```mermaid
flowchart LR
  Side[Library sidebar] -->|Home| Home[Home]
  Side -->|Patterns| Patterns[Patterns page]
  Side -->|Songs| Songs[Songs page]
  Side -->|Course| Course[Course page]
  Side -->|My Scores| Mine[My Scores]
  Side -->|Drum Hero| Hero[Drum Hero]
  Tabs[Bottom tab bar] -->|on a phone| Home
  Course -->|a chapter| Chapter[Chapter overview]
  Home -->|Carry on| Practice[Practice screen]
  Patterns -->|a card| Practice
  Songs -->|a card| Practice
  Songs -->|a song, on a phone| songscreen[Song screen on a phone]
  songscreen -->|Play with the song| Practice
  Home -->|Play a pattern, on a phone| sets[How much of a challenge?]
  sets -->|a level| deck[Swipe patterns]
  Patterns -->|a set, on a phone| deck
  deck -.->|after four rounds| feltsheet[How did that feel?]
  feltsheet -->|Nailed it| deck
  Chapter -->|a pattern| Practice
  Mine -->|an imported score| Practice
```

![Home](../pictures/home.jpg)

## At a glance
| | |
| --- | --- |
| Pages | Home, Patterns, Songs, Drum Hero, Course, My Scores |
| On a phone | a bar at the bottom; My Scores is a tile on Home |
| Find | search (press /), filters and a sort or group-by menu on each page |
| Listen first | the ▶ on a card plays its first two bars |
| Difficulty | 1 to 10, shown as five stars in half stars |

## How it goes
1. The sidebar opens Home, Patterns, Songs, Course, My Scores and Drum Hero. On an upright phone the bottom tab bar does the same.
2. A chapter on the Course page opens its chapter overview.
3. Carry on on Home, a card on Patterns or Songs, a pattern in a chapter, or an imported score opens the practice screen.
4. On a phone, Home and the Patterns page also lead to four sets of six patterns: pick a level, swipe, play four rounds, and tell Bonbon how it felt.
5. On a phone a song opens a screen of its own first: Play with the song, Learn it with Bonbon, Drum Hero or Just the score.

## When it goes wrong
- A file that isn't a Pocket score, or that the app can't play, is refused with a message. So is any score when the device's storage is full or blocked, as in a private window.

## Good to know
- Home lines up behind one clear Carry on card (24 December 2026). No practice calendar on Home, and Songs are not a wall of album covers: you said no to both.
- The sidebar folds away on a computer and is a drawer on a phone turned on its side. The tab bar is gone while you practise.
- A set you leave halfway is kept, and Carry on on Home goes back to it.
- Imported scores stay in that browser on that device.

## From
[README: Library](../../README.md#library) · [The App Book](../../book/reference/app.md)
