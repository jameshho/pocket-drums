# Pocket — notes for Claude

## Adding a song

Follow [docs/adding-a-song.md](docs/adding-a-song.md) for every new song: a full
score plus four 4-bar lessons, audio-only Play with song. Use the tools it
names: `tools/score-capture.js` to read the video, `tools/fit-sync.py` to time the
sync, and `python3 tools/add-song.py <slug>` (with `tools/songs/<slug>.json`)
to add it to the app. Don't hand-edit `patterns/index.json`, `data/catalog.json`,
the README song table or `docs/song-research.md` for a song; add-song.py does it.

Before transcribing, check the video allows embedding:
`https://www.youtube.com/oembed?url=<video url>&format=json` must return 200.
Never put YouTube channel names in files.
