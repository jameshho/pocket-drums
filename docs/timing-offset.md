# Timing offset: a ± nudge to line your hits up with the score

The control is built (December 2026). The hint under "Small extras" is not built yet.

When you play along and the scoring calls hits "late" that felt right, the app and
your ears disagree about when the beat is. You get a simple **±** control to shift
your hits until they line up. There is no calibration routine to run.

## Why hits come out off

- Your hit reaches the app a little late. A kit over USB adds a few ms; Bluetooth adds
  more.
- You hear the app a little late. Speakers add 10–40 ms. Bluetooth headphones add
  150–300 ms, and browsers often under-report that.

You play to what you hear, so either way your hits land a steady amount off the score.
One number fixes it: how far to shift your hits before grading them.

## The control

- **Where:** a small `− +34 ms +` beside the timing meter at the top of the falling
  notes (the meter that says "54 ms early"), shown whenever you're being scored. It is
  also in Settings → Audio as **Hit timing**; click the value to reset it.
- **Step:** 5 ms per tap, or 1 ms with Shift.
  - 0.1 ms would be finer than anyone can hear or play.
  - Steady hits still vary by about ±10 ms.
  - Browser key and MIDI timestamps themselves wobble by 1–4 ms.
- **Range:** −300 to +300 ms, which covers Bluetooth headphones.
- **Direction:** `+` means "my hits register late; count them earlier". The buttons'
  tooltips say this in words.
- **Takes effect at once,** on the next hit, so you can nudge it mid-song until Perfects
  start landing.
- **Applies to everything you play on:** kit and computer keyboard, everywhere you're
  scored.
- **Saved on this device.**

## What it doesn't touch

- **The falling notes and the score cursor.** They already follow the audio you hear.
- **The app's drum sound and tempo.**
- **Play with song's Earlier / Later.** That lines up the app's drums with the
  recording. This one lines up *your hits* with both.

## Small extras (optional)

- **A hint.** When your last 16 hits average 15 ms or more off, the meter shows
  "you're running 32 ms late" next to the ±. The judge already computes this. You
  decide whether to nudge; the app never changes it by itself.
- **The kit tap test** in the kit panel stays as it is for anyone who wants it. The ±
  starts from its result, if one was saved.

## How it's built

- `midi-kit.js`: the ± is the existing `latency` in ms (`shiftMs` / `setShiftMs`, saved
  as `kitLatency`, so a tap-test result carries over). It now applies to keyboard hits
  in `_key()` too, not just MIDI.
- `index.html`: `#hitNudge`, an HTML overlay in `.lanes-wrap` beside the canvas timing
  meter, and the **Hit timing** row in Settings → Audio. Both use `data-nudge`.
- `kit-panel.js`: wires every `[data-nudge]` button, shows the value in every
  `[data-nudge-v]`, and shows `#hitNudge` only while scoring. The buttons don't take
  focus, so Space still pauses.
