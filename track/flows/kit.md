---
from: README.md#electronic-kit-chrome-and-edge
---
# Electronic kit

Plug in an electronic kit and Pocket scores every hit as you play; the computer keyboard can stand in for one.

```mermaid
flowchart LR
  Panel[Electronic kit panel] -->|Pad check| Padcheck[Pad check]
  Panel -->|Timing calibration| Calib[Timing calibration]
  Panel -->|Computer keyboard as a kit| Keyboard[Keyboard as a kit]
  Padcheck -->|Done| Panel
  Calib -.->|the sixteenth note| Panel
  Panel -->|Play, with Score my playing on| Scored[Scored notes animation]
  Keyboard -->|Play| Scored
```

![The kit panel](../pictures/kit-panel.jpg)

## At a glance
| | |
| --- | --- |
| Works in | Chrome and Edge, over USB MIDI; the kit button is hidden in Safari and Firefox |
| Asks | once for MIDI access; after that the kit reconnects by itself |
| Grades | on time within 50 ms (green), else early or late (orange); red for a drum not asked for |
| Counts | from 150 ms early to 200 ms late |
| Keyboard | A hi-hat, S crash, D snare, G tom 1, H tom 2, J floor tom, K ride, B kick, C hi-hat pedal |
| Kept | the pad map, the calibration and the best pass per lesson |

## How it goes
1. The kit button beside the metronome opens the kit panel: its status, Connect, and the switches.
2. Pad check: hit each drum when asked, so the app knows which pad is which.
3. Timing calibration: sixteen snare notes fall at 80 BPM; the app shifts your hits by how early or late you were.
4. Computer keyboard as a kit plays the drums on the home row while a lesson or song plays.
5. With Score my playing on, each note turns green, orange or red as you hit it, and a line sums up each pass.

## When it goes wrong
- No kit found: the panel says so, and Connect looks again.
- On-time hits that keep scoring early or late (Bluetooth headphones often do): the − + beside the timing meter shifts them 5 ms a tap.

## Good to know
- Skip any drum in the pad check that the kit doesn't have.
- Turn App drums off (U) to hear only the kit and the click.

## From
[README: Electronic kit](../../README.md#electronic-kit-chrome-and-edge)
