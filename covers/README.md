# Album covers

One square JPEG per song, named after the song's slug (the name of its
`tools/songs/<slug>.json`): `covers/zombie.jpg`, `covers/hai-kuo-tian-kong.jpg`.
Covers are shown at 28–56 px, so save them at 256 × 256, quality 85 (about
10–45 KB each). On a Mac, from a square original:

```bash
sips -s format jpeg -s formatOptions 85 -Z 256 original.png --out covers/<slug>.jpg
```

Crop a non-square image to a square first (`sips -c <side> <side>`).
`python3.13 tools/add-song.py <slug>` adds `"cover": "covers/<slug>.jpg"` to the song's
entry in `data/catalog.json` when the file exists; for a song already added, re-run it.
Songs without a `cover` show a neutral placeholder. Patterns never show a cover.
Run `node tools/build-sw.mjs` afterwards so the artwork works offline.
