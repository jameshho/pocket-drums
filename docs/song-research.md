# Song research: how the song chapters are made

This explains how the song chapters were researched from drum-cover videos on
YouTube, so the process can be repeated for more songs.

## Ground rules

- **Link the exact video.** Every song drill carries a `song.video` link to the
  specific video it was taken from.
- **Beginner first.** Use the level in the video title
  (`[Lv.01]`…`[Lv.20]`) where the channel gives one. Lv.01–Lv.04 suits our beginner and novice
  chapters.

## Step 1: list the channel's videos

In the in-app browser, open the channel's `/videos` page, then run this in the page console. It
scrolls to load everything, then prints `id | title` for every video:

```js
for (let i = 0; i < 12; i++) { scrollTo(0, document.documentElement.scrollHeight); await new Promise(r => setTimeout(r, 1500)); }
[...document.querySelectorAll('ytd-rich-item-renderer')].map(it => {
  const id = (it.querySelector('a[href*="watch?v="]')?.href.match(/v=([\w-]{11})/) || [])[1];
  const t = (it.querySelector('#video-title, h3, .yt-lockup-metadata-view-model__title')?.textContent || '').trim();
  return id + ' | ' + t;
}).join('\n');
```

Filter the output for `[Lv.01]` to `[Lv.04]`.

## Step 2: read the score in a video

The videos used show a scrolling drum score along the bottom of the frame.
The embed player is blocked (error 153), so use the normal watch page:

1. Set the browser viewport to **1200 × 420**.
2. Open `https://www.youtube.com/watch?v=<id>`.
3. Run this script. It skips the ad, hides captions, forces 1080p, pauses,
   and enlarges the video so only the score strip is on screen:

```js
const sleep = ms => new Promise(r => setTimeout(r, ms));
for (let i = 0; i < 60; i++) {
  const p = document.getElementById('movie_player'), v0 = document.querySelector('video');
  if (p && !p.classList.contains('ad-showing') && v0?.duration > 60) break;
  document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button-modern, .ytp-ad-skip-button')?.click();
  if (v0) v0.muted = true;
  await sleep(500);
}
const st = document.createElement('style');
st.textContent = '.ytp-caption-window-container,.ytp-chrome-bottom,.ytp-gradient-bottom,.ytp-chrome-top{display:none!important}';
document.head.appendChild(st);
const v = document.querySelector('video');
try { document.getElementById('movie_player').setPlaybackQualityRange('hd1080', 'hd1080'); } catch {}
v.muted = true; v.currentTime = 30; await sleep(1800); v.pause(); await sleep(800);
document.body.appendChild(v); // escape the player's stacking context
Object.assign(v.style, { position: 'fixed', zIndex: 2147483647, width: '1200px', height: '675px', left: '0px', top: '-490px' });
const bd = document.createElement('div');
Object.assign(bd.style, { position: 'fixed', inset: 0, background: '#fff', zIndex: 2147483646 });
document.body.appendChild(bd);
window.__at = async t => { v.currentTime = t; await sleep(1500); return t; };
```

4. Jump with `await __at(seconds)`, then screenshot the top 130 px. Each
   capture shows about 5–6 bars. Sample the intro, verse, pre-chorus, chorus
   and the bars before each chorus, since that is where the fills are.

### Reading the video's score

| Symbol | Meaning |
|---|---|
| x on the top line | hi-hat (closed) |
| ⊗ above the staff | crash |
| `o` above a hi-hat note | open hi-hat |
| `+` above a hi-hat note | closed hi-hat (after an open one) |
| note in the 3rd space | snare |
| note in the bottom space | kick |
| `<HH open>` | play the hi-hat loose and washy |
| boxed letters (A, B, C, I …) | song sections (intro, verse, chorus …) |
| `~` tie on a crash | a "push": crash on the "and", held into the next bar |

## Step 3: write the drill

Pick the **hardest bars** (usually the fill into the chorus, or the chorus
groove), rewrite them in our pattern format (see
[pattern-format.md](pattern-format.md)), and add a `song` block:

```json
"song": {
  "title": "Livin' On A Prayer",
  "artist": "Bon Jovi",
  "part": "Pre-chorus triplet fill into the chorus",
  "video": "https://www.youtube.com/watch?v=aMqfqDeUo0Q"
}
```

Then run `node tools/validate-patterns.mjs` and `node tools/build-sw.mjs`.

## Findings so far

| Song | Video | Level | Tempo | Main groove | Hardest part (drill) |
|---|---|---|---|---|---|
| Levitating – Dua Lipa | [KvWTOEVOeno](https://www.youtube.com/watch?v=KvWTOEVOeno) | Lv.01 | ~103 | 8th hi-hat, kick 1 & 3, snare 2 & 4, crash every 2 bars; later sections (E) the same with a tom walk-down at the end | One-bar **build-up** at the end of the pre-chorus: 8th notes on snare + floor tom with a crescendo, ending in crash + snare on the "and" of 3 and on 4 |
| Get Lucky – Daft Punk | [t1NiwohhJsw](https://www.youtube.com/watch?v=t1NiwohhJsw) | Lv.02 | ~116 | 8th hi-hat, kick 1 & 3, snare 2 & 4, crash at each 4-bar phrase | The **pickup fill** at the end of each 4-bar phrase: snare on the "and" of 3, then 8th + two 16ths on beat 4, back to the crash |
| Thriller – Michael Jackson | [SPAd-4dzFu0](https://www.youtube.com/watch?v=SPAd-4dzFu0) | Lv.02 | ~118 | Basic 8th rock groove | **Chorus hits**: crash with kick on 1 and 3, crash with snare on 2, snare on 4. **Build fill**: 8ths on snare + high tom for beats 1–3, then 16ths on the snare |
| Dance Monkey – Tones And I | [EAmgEaQ3fCk](https://www.youtube.com/watch?v=EAmgEaQ3fCk) | Lv.03 | ~98 | Verse: 8th hi-hat with cross-stick on 2 & 4. Chorus: four-on-the-floor kick, 8th hi-hat, no snare. Bridge: quarter-note kick and snare | **Stops** (choked crash on 1, then a silent bar) and the chorus-end **tom fill** (high tom → mid tom on beats 3–4) |
| Eye of the Tiger – Survivor | [gpYDVEsuXio](https://www.youtube.com/watch?v=gpYDVEsuXio) (tutorial: [m7jDlmqbTIQ](https://www.youtube.com/watch?v=m7jDlmqbTIQ)) | Lv.04 | ~109 | Four-on-the-floor kick, snare 2 & 4, open hi-hat on the 'and' of 4 at phrase ends | **Intro stabs**: choked crash + kick on 1, 3, the 'and' of 3 and the 'and' of 4. **Chorus-end fill**: 16ths on snare, snare-tom, then a flam on 3 and silence on 4 |
| Livin' On A Prayer – Bon Jovi | [aMqfqDeUo0Q](https://www.youtube.com/watch?v=aMqfqDeUo0Q) | Lv.04 | ~123 | 8th hi-hat (loose in the pre-chorus), kick 1 & 3, snare 2 & 4; chorus adds extra kicks and crash on 1 | **Quarter-note triplet** fill on snare and toms, a flam into the chorus, and the chorus crash **push** tied over the bar line |
| Dani California – Red Hot Chili Peppers | [lQZswHBsaN8](https://www.youtube.com/watch?v=lQZswHBsaN8) | — | 96 | 8th hi-hat; kick 1, 'and' of 1, 'a' of 2, 3, 'and' of 3; snare 2, 4 and the 'a' of 4; open hi-hats at phrase ends. Chorus: crash eighths with a linear crash-snare-crash/kick figure on 3 | Full score (113 bars) and four lessons: verse groove, pre-chorus **snare run**, chorus, **sextuplet** snare-tom fill and outro fills. The video shows a full-page score, one bar per line: circled x = open hi-hat, diamond on the hi-hat line read as half-open hi-hat |
| 海闊天空 – Beyond | [O6_NyhVGsQA](https://www.youtube.com/watch?v=O6_NyhVGsQA) | ★★ | ~77 | Verse: half time, 8th hi-hat, kick 1, cross-stick 3. Pre-chorus: kick 1, 'and' of 2, 3, backbeat on 4. Chorus: 16th hi-hat, snare 2 & 4 | Full score (68 bars, from where the drums enter at the video's bar 33) and four lessons: verse to pre-chorus, pre-chorus **build**, chorus and open hi-hats, and the last-chorus **fills** (linear, tom + kick, 16th-note triplets). The video shows one line of score that turns pages; the score cursor moves per note, so the sync was measured from where it lands on two downbeats |

## Step 4: map the whole song

The song map (`song.map`) records the song's sections and what the drums do
in each. The app doesn't show it; it guides the full score's section labels.

1. Keep the capture setup from Step 2, and move the video so the line above
   the score strip is visible too (`v.style.top = '-465px'`). The video prints
   the current section letter (I, A, B, C, D, O …) in a box there.
2. Step through the video one score line at a time. A line is usually 4–5
   bars, about 9–10 seconds at 100–120 BPM:

```js
await __at(30); // then zoom-screenshot region [0, 0, 800, 110] at scale 0.55
```

3. For each new section, note the time, the letter, and what the drums do
   (groove, stop, drums out, which fill). Use the drill's bar numbers where
   they match ("build fill (bar 3)").
4. Ads: if a skippable ad sticks, `find` the "Skip" button and click it with
   a real click (a JS `.click()` is ignored); otherwise wait it out.
5. Add the rows as the last argument of `song(...)` in `tools/song-path.py`:
   `(seconds, 'Section', 'letter or empty', 'what to play')`. Times are
   rounded; the app links 2 seconds early.

## Step 5: put it in the path

Every song gets two patterns in `tools/song-path.py`:

1. A **prep pattern** that teaches the new skill without the song (for
   example *Pickup* before *Get Lucky · Phrase Pickup*).
2. The **song drill** itself, followed by a `song(...)` call that adds the
   `song` block.

Then add both files to a chapter in `patterns/index.json`, at the right
difficulty point, and re-run:

```sh
python3 tools/song-path.py && node tools/validate-patterns.mjs && node tools/build-sw.mjs
```

### Song maps

All six song drills have a full map. Times are approximate (a few seconds),
and the section names (verse, pre-chorus…) are our reading of the video's
section letters.

### Current song chapters

| Chapter | Path (prep → song) |
|---|---|
| 6 First Songs | Build-Up → **Levitating** → four Levitating lessons → **Levitating · Full Score** · Boom Bap · Pickup → **Get Lucky** · Power Ballad · Stop Hits → **Thriller** |
| 7 Rock & Pop Songs | Train Beat · Count the Silence → **Dance Monkey** · One Drop · House Party · Stabs & Flams → **Eye of the Tiger** · Jungle Toms → four 海闊天空 lessons → **海闊天空 · Full Score** |
| 9 Pushes & Triplets | Punk Skank · Triplet Steps · Push & Pull → **Livin' On A Prayer** → four Dani California lessons → **Dani California · Full Score** |

### Ideas for the next batch

Good next candidates: songs with a
half-time chorus, a shuffle, or a 16th-note hi-hat groove. These would bridge
into the Ghost Notes & Funk chapter.
