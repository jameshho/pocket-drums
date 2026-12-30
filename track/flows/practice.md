---
from: README.md#practice
---
# Practice

One lesson or song on screen: press play, watch the gold line, loop the hard part, slow it down.

```mermaid
flowchart TD
  Score[Practice screen] -->|Play| Gold[Gold line animation]
  Score -->|Kit| Kitview[Practice, score and kit]
  Kitview -->|Play| Pads[Kit pads animation]
  Score -->|Falling notes| Lanes[Practice, falling notes]
  Lanes -->|Play| Falling[Falling notes animation]
  Score -->|a part, such as Chorus| Part[Practice, one part looped]
  Score -->|Play with song| Song[Play with song, no internet]
  Score -->|Focus mode| Focus[Focus mode]
  Score -->|Lesson info| Info[Lesson info]
  Score -->|the sliders| Settings[Settings sheet]
  Score -->|the three dots, on a phone| more[Three dots]
  Score -->|Rec| recsign[Recording sign]
  more -->|Record| recsign
  Score -.->|a song ends, on a phone| songend[End of a song]
  Score -->|Coach| Coach[Learn with the coach]
  Score -->|the kit button| Kit[Electronic kit]
```

![The practice screen](../pictures/practice.jpg)

## At a glance
| | |
| --- | --- |
| On screen | the header, a strip of parts, the score, and the toolbar at the bottom |
| Views | Score, Kit and Falling notes, on together (V); on a phone the two newest |
| Toolbar | play, restart, loop, Rec, metronome, the kit button, tempo, views, Focus mode |
| Keys | Space play, R restart, L loop, M metronome, U app drums, + and − tempo, V view, F focus |
| Kept | view, notation, metronome, count-in, mixer and loop, for every lesson |

## How it goes
1. Play starts after a count-in; the gold line follows the notes and the score scrolls itself.
2. Kit adds the kit seen from the drummer's seat; its pads light up as each drum plays.
3. Falling notes adds lanes: notes fall to a gold line, one lane per drum.
4. A part in the strip (Intro, Verse, Chorus…) loops just that part. While stopped, tapping a first and last bar does the same.
5. Play with song plays the real recording from YouTube, and the score and the app's drums follow it. Without the internet it says the recording needs a connection.
6. Focus mode hides the sidebar and header and keeps the line playing at the top.
7. Lesson info shows the teaching note for this lesson.
8. The sliders open the Settings sheet; Coach opens the coach; the kit button opens the electronic kit panel.
9. While you record, a red sign with the time, the sound level and Stop takes the place of the title, and the score gets a red edge.
10. On a phone the bar holds play, speed, loop and the views; the three dots open the rest. When a full song ends, Bonbon offers to play it again, practise a part or pick another.

## When it goes wrong
- Without the internet, Play with song can't load the recording and says so; everything else works offline.
- Rec records your real kit through the microphone; when the microphone is blocked, in use or missing, it says which.

## Good to know
- Songs play the recording as sound only, with no video behind the score (25 December 2026).
- The kit is seen from the drummer's seat, each drum in its own colour (23 December 2026). You said no to a kit drawn to look real.
- Practice time counts only on this screen, with the page in front, while you're active.
- Focus mode is for wide screens only.

## From
[README: Practice](../../README.md#practice) · [Play with song](../../README.md#play-with-song)
