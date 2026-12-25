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

1. Open the video in the browser pane (`preview_start` with the watch URL).
   Load the tool: `node tools/sc-load.mjs` prints one line; run it with
   `javascript_tool`. If it answers `paste`, paste the whole of
   `tools/score-capture.js` once instead: it saves itself in the page's
   storage, so the short line works after that (a reload, the next song) until
   the file changes. YouTube blocks loading it from the local server. Then run
   `await sc.setup()`. If it reports an ad, `find("Skip")`, click it, and run
   setup again. If setup reports `saved`, an earlier capture of this video was
   kept: `await sc.restore()` brings back its pages and timing, and a job it
   says was cut short carries on with `sc.timeDownbeats({resume: true})`.
   `await sc.forget()` starts again. Captures are saved in the page's storage as
   they go, so a closed tab or pane loses nothing; open the video's watch URL
   again (`sc.load` doesn't change the URL) and load the tool.
2. Time the downbeats: `sc.timeDownbeats(); await sc.wait(40)`, repeating
   `await sc.wait(40)` until it returns (1–4 min). It finds the cursor colour
   itself (`cursorCandidates` lists the best three; if it picked the paper or the
   notes, rerun with `{cursor: {hue, tol}}` from the next one). Check `odd`;
   `flips` and `dropped` list steps it merged into the bar before them (page
   turns, a scrolling strip, a stem taken for a barline), `added` lists
   barlines it found from the timing where the scan missed one (a line with a
   beam or a note against it), and `{fix: false}` does neither. `ended` lists
   steps it cut at the end (after the score went, or far shorter than a bar:
   an outro or end card); look at the last bars if it is not empty. Then copy `downbeats` into `.captures/<slug>/downbeats.json`
   (git-ignored).
3. Check for a count-in before numbering anything: `sc.bars(1)` and a
   screenshot. `countIn` in the timing result names bars that look sparse
   (clicks or rests only). If bar 1 is a count-in, our bar 1 is the next video
   bar: pass that to `--first` below and number every bar from it.
4. Read the score: in one `browser_batch` alternate `sc.bars(n, n + 7)` and a
   screenshot, then `sc.bars(next, next + 7)`, until `next` is null at the last
   bar. Each bar is drawn large with its video bar number in red, so one
   screenshot is readable at the pane's own size. Check one number against a
   number printed on the score and rerun timing with `{bar: N}` if they differ.
   `sc.show(i)` draws whole pages (page `same` = an exact repeat of an earlier
   page) and `sc.zoom(i, {x0, x1, y0, y1})` enlarges part of one, for bars the
   cursor never reached.
5. Fit the sync:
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
  `sync: {start, bpm, hideVideo: true}` (plus `points` if the recording drifts;
  `hideVideo: False` shows the video behind the score, as `tools/all-i-want-for-christmas-is-you.py` does).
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

Then run `python3 tools/song-colors.py`: it picks the song's own colour from the
cover, which stands in for the gold while the song is practised. Look at it in the
app; to choose another from the cover, `python3 tools/song-colors.py "<title>" "#rrggbb"`.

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

In a worktree, serve that worktree on a port of its own, or you test another
checkout: `preview_start` by name always runs the main checkout's
`.claude/launch.json` and reuses a server of that name. Start
`python3 <absolute path to the worktree>/tools/serve.py <port>` with Bash in the
background (pick a free port, not 8173), open
`preview_start` with `url: http://localhost:<port>/#/p/<slug>-full`, and stop
the server when done. Don't add a launch.json entry for it.
