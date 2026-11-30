# Pocket — drum practice

An offline-first drum practice PWA for phones and iPads. It has 20 original
patterns from difficulty 1 to 10, engraved drum notation with synced
highlighting, a sampled acoustic kit, tempo from 30 to 240 BPM, bar looping,
count-in, a metronome and a mixer.

Three ways to read a pattern (header switcher, or press `V`):

- **Score**: notation only.
- **Score + Kit**: notation above a top-down kit whose pads light up per hit
  (head, rim, bell, open/half-open hi-hat, pedals) with a ring before the next hit.
- **Lanes + Kit**: notes fall toward a gold hit line, one lane per drum, with the
  kick as a full-width bar. Accents are gold, ghosts are small and faded, and
  open/half hi-hat, cross-stick and bell are marked inside the note.

Plain HTML, CSS and JavaScript (ES modules), with no build step. The only runtime
dependency is VexFlow, bundled locally.

## Run

```bash
python3 tools/serve.py        # http://localhost:8173 (no-cache dev server)
```

Any static file server works. On `localhost` the service worker is skipped so
edits show up immediately. Add `?sw` to the URL to test offline mode locally.

## Architecture

```
data/drum-map.json      instrument codes → kit sound + staff position/notehead, velocity rules
patterns/*.json         pattern data (single source of truth), listed in patterns/index.json
samples/kit.json        sample map: instruments → velocity layers → round-robin files
js/core/pattern.js      compiler: pattern JSON → shared timing model (measures, notes, events, beats)
js/core/repo.js         loads drum map + patterns
js/audio/engine.js      Web Audio engine: layered/round-robin samples, hi-hat choke, mixer, room
js/audio/transport.js   look-ahead scheduler: tempo, looping, count-in, metronome, position
js/notation/renderer.js VexFlow engraving + counting/sticking/dynamics + highlight/loop display
js/visual/kit-view.js   top-down kit with per-zone hit glows
js/visual/lanes-view.js falling-note lanes (canvas)
js/ui/*.js, js/app.js   interface: library, sidebar, practice screen, mixer, settings
sw.js                   precaches everything for offline use
```

The audio engine and the notation renderer both read the same compiled model.
Each note has one id, and the transport reports the audible pattern position
(output-latency compensated), which the renderer maps to note elements.

Tempo changes only change event times. Every hit is an individual sample, so
pitch never changes.

## Adding patterns

1. Write `patterns/my-pattern.json` (see [docs/pattern-format.md](docs/pattern-format.md)).
2. Add the filename to `patterns/index.json`.
3. Run `node tools/validate-patterns.mjs`, then `node tools/build-sw.mjs`.

## Replacing or upgrading samples

The app only reads `samples/kit.json`:

```json
"snare": { "channel": "snare", "pan": 0.04, "level": 0.85,
           "layers": [["snare/v1-1.flac", "snare/v1-2.flac"], ["snare/v2-1.flac"], …] }
```

Layers go from soft to loud, and each layer holds round-robin alternatives. Any
format the browser can decode works (FLAC, WAV, M4A). `tools/build-samples.mjs`
rebuilds the bundled kit from source (it needs macOS `afconvert`).

## After changing files

```bash
node tools/validate-patterns.mjs
```

```bash
node tools/build-sw.mjs
```

The second command refreshes the offline asset list and cache version.

## Licenses

- Drum samples: **Big Rusty Drums** by Karoryfer Samples, CC0 1.0. Source:
  https://github.com/sfzinstruments/karoryfer.big-rusty-drums. A subset is
  mixed (close and overhead mics) to mono FLAC.
- VexFlow 4.2.5, MIT (`vendor/vexflow/LICENSE`), including the Bravura music
  font (SIL OFL 1.1).
- Inter typeface, SIL OFL 1.1 (`fonts/LICENSE-Inter.txt`).
- Patterns, code and icons: original to this project.
