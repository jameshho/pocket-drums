# Album covers

Square artwork for songs (any size; shown at 24–56 px, so 256 × 256 is plenty).
Add the file here and point the song at it in `data/catalog.json`:

```json
"Levitating": { "genre": "Pop", "cover": "covers/levitating.jpg" }
```

Songs without a `cover` show a neutral placeholder. Patterns never show a cover.
Run `node tools/build-sw.mjs` afterwards so the artwork works offline.
