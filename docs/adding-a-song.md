# Adding a song

Every song in the app has the same shape: a **full score** of the whole
song with **Play with song** (the recording plays, audio only, and the score
follows it), and before it **4-bar lessons** on its hardest parts. How many
is a judgement call for each song: as many as it has parts worth learning on
their own, fewer for a simple song, more for a long or varied one. Each
lesson is a real passage of the song: four bars **in a row** from the full score,
in song order, so the lessons build towards the full score and each one can play
with the recording too. This is the short checklist; the details of the pattern
format are in [pattern-format.md](pattern-format.md), and the history of each
song is in [song-research.md](song-research.md).

## 1. Read the score and time the recording

First check the video allows embedding:
`https://www.youtube.com/oembed?url=<video url>&format=json` must return 200,
or Play with song can't play it. Then read the score video with
`tools/score-capture.js`:

1. Open the video in the browser pane (`preview_start` with the watch URL),
   paste the whole of `tools/score-capture.js` with `javascript_tool`, then run
   `await sc.setup()`. If it reports an ad, `find("Skip")`, click it, and run
   setup again.
2. Time the downbeats: `sc.timeDownbeats(); await sc.wait(40)`, repeating
   `await sc.wait(40)` until it returns (1–4 min). Check `odd` and `dropped`,
   then copy `downbeats` into `.captures/<slug>/downbeats.json` (git-ignored).
3. Read the score: `resize_window` to 1600x1000, then in one `browser_batch`
   alternate `sc.show(next)` and a screenshot until `next` is null. Red numbers
   are video bars; check one against a number printed on the score and rerun
   with `{bar: N}` if they differ. Reset the viewport (preset "desktop") after.
4. Fit the sync:
   `python3 tools/fit-sync.py .captures/<slug>/downbeats.json --first <video bar of our bar 1>`.
   Use `--from`/`--to` to leave out count-ins or bars after the drums stop.
   Paste the printed `sync`; if the max residual is over 0.15 s it also prints
   `points`: paste those too.

Only page images go through screenshots; never read video frames one at a time.
For odd layouts, `sc.findScore({box})` sets the score area,
`sc.timeDownbeats({cursor: {hue, tol}})` the cursor colour, and `sc._` holds the
internals to replace. The header of `score-capture.js` lists every call.

## 2. Write the song's two scripts

Number the song after the last `patterns/sNN…` and pick a slug (kebab-case,
ASCII; pinyin for Chinese titles).

- `tools/<slug>.py` writes `patterns/sNNe-<slug>-full.json`: id `<slug>-full`,
  title `<Song> · Full Score`, every bar from where the drums come in, with
  section labels; `song` with `title`, `artist`, `part`, `video`, `map`, and
  `sync: {start, bpm, hideVideo: true}` (plus `points` if the recording drifts).
- `tools/<slug>-lessons.py` writes `sNNa-<slug>-<part>.json`, `sNNb-…` and so on: four
  consecutive bars each from the full score (e.g. bars 41–44, never 5, 6, 10,
  16), labelled `"<label> (bar N)"`, titled `<Song> · <Part>`, ordered by where
  they come in the song. The app times Play with song for a lesson from the full
  score's `sync`, so lessons carry no `sync` of their own. If an idea (say, the
  song's fills) needs bars from more than one place, make it two lessons, each
  a real passage. Don't pad a song with near-repeats to reach a number, or
  squeeze a hard part out to stay under one. The full score keeps the last
  letter. `add-song.py` checks the bars are in a row. Copy the builder
  from any existing lessons script.

Recent examples: `tools/zombie.py` (with `points`), `tools/everlong.py`.

## 3. Add it to the app

Write `tools/songs/<slug>.json` (`chapter`: the id of the chapter the song closes, or a Songbook chapter; the genre, a one-line
lesson summary and the research-doc cells; see the top of
`tools/add-song.py`), then run:

```sh
python3 tools/add-song.py <slug>
```

It adds the song as a section (lessons, then the full score) at the end of that
chapter in `patterns/index.json`, sets the genre in `data/catalog.json`, adds the rows to
the README and `docs/song-research.md`, updates the lesson count, runs the
validator, rebuilds `sw.js` and checks every song against the shared rules.
Running it again changes nothing. Update the chapter's intro and note by hand if
they name its songs.

Then write the teaching notes, as [course-notes.md](course-notes.md) describes:
`brief` and `note` for the song's section in `patterns/index.json`, and an entry
for each of its patterns in `data/lesson-notes.json`. Run
`python3 tools/course-notes.py --check` to see what is missing, then
`python3 tools/course-notes.py` and `node tools/build-sw.mjs`. Use `--dry-run` to see what it would change.

Album artwork is optional: save it as `covers/<slug>.jpg`, 256 × 256, before
running add-song.py, which then adds `"cover"` to the song's entry in
`data/catalog.json` (see `covers/README.md`). Without it the song shows a
neutral placeholder.

add-song.py also writes the song's share link (`share/<slug>.html` and a
1200 × 630 picture, `share/<slug>.jpg`) with `node tools/share-cards.mjs <slug>`,
which needs Google Chrome. That is the page the app's Share button sends: it gives
Messenger and other apps a "Practice <title> with me on Pocket" preview and opens
the song. Re-run it after adding or changing a cover.

## 4. Check it in the app

`python3 tools/serve.py`, open `#/p/<slug>-full`, turn on Play with song and
check it lands on the right bar early and late, then open the lessons and
check Play with song starts each one at its bars.
No console errors.
