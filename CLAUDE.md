# Pocket — notes for Claude

## Adding a song

Follow [docs/adding-a-song.md](docs/adding-a-song.md) for every new song: a full
score plus 4-bar lessons (as many as the song needs, each four bars in a row
from the score), audio-only Play with song. Use the tools it
names: `tools/score-capture.js` to read the video, `tools/fit-sync.py` to time the
sync, and `python3.13 tools/add-song.py <slug>` (with `tools/songs/<slug>.json`)
to add it to the app. Don't hand-edit `patterns/index.json`, `data/catalog.json`,
the README song table or `docs/song-research.md` for a song; add-song.py does it.

Before transcribing, check the video allows embedding:
`https://www.youtube.com/oembed?url=<video url>&format=json` must return 200.
Never put YouTube channel names in files.

After add-song.py, write the song's teaching notes by hand: `brief` and `note`
on its section in `patterns/index.json` (the one hand-edit of that file a song
needs) and an entry per pattern in `data/lesson-notes.json`.

## Course notes

Every chapter, section and pattern has a teaching note written from short
labelled lines (`brief`). [docs/course-notes.md](docs/course-notes.md) explains
the voice and the limits and is generated: after changing a note or a brief, run
`python3.13 tools/course-notes.py`, then `node tools/build-sw.mjs`. Change the
brief and the note together so they keep saying the same thing.
