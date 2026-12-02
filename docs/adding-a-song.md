# Adding a song

Every song in the app is the same five lessons: a **full score** of the whole
song with **Play with song** (the recording plays, audio only, and the score
follows it), and before it **four 4-bar lessons** on its hardest parts, taken
from the full score. This is the short checklist; the details of the pattern
format are in [pattern-format.md](pattern-format.md), and the history of each
song is in [song-research.md](song-research.md).

## 1. Read the score and time the recording

<!-- capture-and-timing -->

## 2. Write the song's two scripts

Number the song after the last `patterns/sNN…` and pick a slug (kebab-case,
ASCII; pinyin for Chinese titles).

- `tools/<slug>.py` writes `patterns/sNNe-<slug>-full.json`: id `<slug>-full`,
  title `<Song> · Full Score`, every bar from where the drums come in, with
  section labels; `song` with `title`, `artist`, `part`, `video`, `map`, and
  `sync: {start, bpm, hideVideo: true}` (plus `points` if the recording drifts).
- `tools/<slug>-lessons.py` writes `sNNa…sNNd-<slug>-<part>.json`: four bars
  each from the full score, labelled `"<label> (bar N)"`, titled
  `<Song> · <Part>`. Copy the builder from any existing lessons script.

Recent examples: `tools/zombie.py` (with `points`), `tools/everlong.py`.

## 3. Add it to the app

Write `tools/songs/<slug>.json` (the Repertoire unit, the genre, a one-line
lesson summary and the research-doc cells; see the top of
`tools/add-song.py`), then run:

```sh
python3 tools/add-song.py <slug>
```

It places the lessons and full score at the end of the unit in
`patterns/index.json`, sets the genre in `data/catalog.json`, adds the rows to
the README and `docs/song-research.md`, updates the lesson count, runs the
validator, rebuilds `sw.js` and checks every song against the shared rules.
Running it again changes nothing. Update the unit's intro by hand if it names
its songs. Use `--dry-run` to see what it would change.

Album artwork is optional: put a square image in `covers/` and add
`"cover": "covers/<file>.jpg"` to the song's entry in `data/catalog.json`
(see `covers/README.md`). Without it the song shows a neutral placeholder.

## 4. Check it in the app

`python3 tools/serve.py`, open `#/p/<slug>-full`, turn on Play with song and
check it lands on the right bar early and late, then open the four lessons.
No console errors.
