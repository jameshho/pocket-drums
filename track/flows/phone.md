---
from: docs/onboarding.md#on-a-phone
---
# On a phone

The screens only a phone has: Bonbon's welcome, patterns to swipe through in about ten minutes, a screen for each song, and a simpler practice bar.

```mermaid
flowchart TD
  phonehello[Phone welcome] -->|Let's go| phonetour[Phone tour]
  phonehello -->|Skip the tour| phonechoose[What shall we play?]
  phonetour -->|Got it| phonechoose
  phonechoose -->|Play a pattern| sets[How much of a challenge?]
  phonechoose -->|Play a song| songs[Songs page]
  phonechoose -->|Take a lesson| level[How much have you played?]
  phonechoose -->|Just look around| home[Home]
  home -->|Play a pattern| sets
  sets -->|a level| deck[Swipe patterns]
  deck -.->|after four rounds| feltsheet[How did that feel?]
  feltsheet -->|Nailed it, next one| deck
  songs -->|a song| songscreen[Song screen on a phone]
  songscreen -->|Play with the song, or Just the score| score[Practice screen]
  score -->|the three dots| more[Three dots]
  more -->|Record| recsign[Recording sign]
  score -.->|the song ends| songend[End of a song]
  songend -->|Play it again| score
```

![Swiping through a set of patterns](../pictures/phone-deck.jpg)

## At a glance
| | |
| --- | --- |
| Who | anyone on a phone, upright or on its side |
| You choose | a pattern, a song or a lesson |
| Sets | four levels of six patterns, about ten minutes each |
| It keeps | how far you are in each set |
| Bonbon | asks how it felt; nothing is scored |

## How it goes
1. The first time, Bonbon says hello on a full screen. Let's go shows a tour of three pages you swipe; Skip the tour goes to the choice.
2. Play a pattern asks for a level. Then one pattern fills the screen: swipe left or right, pick Groove or Challenge, and play four rounds.
3. Bonbon asks how it felt: go on, play it again, or slow it down.
4. Play a song opens the Songs page. A song has a screen of its own: Play with the song, Learn it with Bonbon, Drum Hero or Just the score.
5. While you practise, the bar holds play, speed, loop and the views; the three dots open the rest.
6. Record shows a red sign with the time and Stop, and a red edge round the score.
7. At the end of a full song: Play it again, Practise a tricky part or Pick another song.

## When it goes wrong
- With no internet, or a recording that can't be played, Play with the song says so and offers the app's drums.
- A microphone that is blocked, in use or missing is named, and nothing is recorded.

## Good to know
- The view buttons stay at the bottom right, and Record is not on the song screen: your choices of 30 December 2026.
- Tablets and computers keep their own screens; the recording sign is the same everywhere.
- Settings can run the setup and show the tour again.

## From
[First run: On a phone](../../docs/onboarding.md#on-a-phone)
