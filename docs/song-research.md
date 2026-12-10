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
| Get Lucky – Daft Punk | [t1NiwohhJsw](https://www.youtube.com/watch?v=t1NiwohhJsw) | Lv.02 | 116 | 8th notes on the hi-hat (ride in the intro, second interlude and outro), kick 1 & 3, snare 2 & 4, crash every 4 bars | Full score (118 bars, both repeats written out) and five lessons, each four bars in a row: ride intro pickup, verse **snare run** (four 16ths + high tom), the pre-chorus pickup, the interlude tom pickup, and the **breakdown** (hi-hat on 2 and 4, fill back in). Each 8-bar phrase ends in one of four pickups. x on the ledger line = ride. The screenshot frame shows only ~1020 px of the page, so the video was enlarged to 2000 px and captured in halves to see the last bar of each line. Sync measured by reading the score cursor from video frames |
| Thriller – Michael Jackson | [SPAd-4dzFu0](https://www.youtube.com/watch?v=SPAd-4dzFu0) | Lv.02 | 118 | 8th hi-hat, kick 1 & 3, snare 2 & 4 (intro: no snare); bridge rides the crash | Full score (161 bars, from the drums' pickup at 0:16.8; the video's repeat and coda written out, ends where the video fades in the outro) and six lessons, each four bars in a row: the drums coming in, the intro **crash stabs**, the interlude **groove fill**, the chorus build and hits, the bridge and its build, and the **coda** hits and tom fill. Chorus: crash hits on 1–3 with hi-hat + snare on 4; build fill: snare + floor tom eighths, then snare sixteenths. The outro's "Fills" bars are free; the score fills them with the song's own fills |
| Dance Monkey – Tones And I | [EAmgEaQ3fCk](https://www.youtube.com/watch?v=EAmgEaQ3fCk) | Lv.03 | 98 | Verse 1: hi-hat on 1, the 'and' of 2 and 4, then hi-hat eighths with cross-stick on 2 & 4. Verse 2: kick 1 and the 'and' of 2, snare on 4. Pre-chorus: rock groove. Chorus: four-on-the-floor kick, 8th hi-hat, no snare, then the rock groove. Last chorus: crash eighths | Full score (78 bars, from where the drums enter at the video's bar 5) and six lessons, each four bars in a row: verse 1 groove, verse 2 and its **stops**, into the chorus (silent bar), the chorus **tom fill**, the bridge into the last chorus (silent bar), and the last chorus and ending. The video shows one line of four bars at a time; the score cursor moves continuously, so the sync was measured from when it jumps to a new line |
| Eye of the Tiger – Survivor | [gpYDVEsuXio](https://www.youtube.com/watch?v=gpYDVEsuXio) (tutorial: [m7jDlmqbTIQ](https://www.youtube.com/watch?v=m7jDlmqbTIQ)) | Lv.04 | ~109 | Four-on-the-floor kick, 8th hi-hat, snare 2 & 4, crash at each 4-bar phrase, open hi-hat on the 'and' of 4 at phrase ends | Full score (99 bars) and six lessons, each four bars in a row: intro **stabs** (choked crash + kick a dotted eighth apart: 3, the 'a' of 3, the 'and' of 4), intro fills, the verse fill (open hi-hat with kick), the pre-chorus flam on 4, the last-chorus **snare-tom fill** with a flam on 3, and the outro's kick-flam-kick figure. The video's score has repeat signs; the cursor plays them out on the same line, and the score writes them out. The sync was fitted through the cursor's bar highlight on all 100 downbeats |
| Livin' On A Prayer – Bon Jovi | [aMqfqDeUo0Q](https://www.youtube.com/watch?v=aMqfqDeUo0Q) | Lv.04 | 122 (recording drifts to ~124.7) | 8th hi-hat (loose in the intro, pre-chorus and chorus), kick 1 & 3, snare 2 & 4; chorus adds a kick on the 'and' of 2 | Full score (110 bars) and seven lessons, each four bars in a row: intro fill and verse, the pickup into the pre-chorus, the pre-chorus **triplet fill** into the chorus, chorus and interlude, the **hits** and tom pickup, the solo **crash push** and snare + floor tom **build**, and the **3/4 bar of quarter-note triplets** into the last chorus. The video's repeat skips bars 46–47 on the second pass (no ending bracket shown; the cursor jumps from bar 45 to 48); the triplets are written on the mid and floor tom. The tempo drifts, so the sync is a least-squares fit through eight downbeats timed from the score cursor (±0.2 s) |
| Dani California – Red Hot Chili Peppers | [lQZswHBsaN8](https://www.youtube.com/watch?v=lQZswHBsaN8) | — | 96 | 8th hi-hat; kick 1, 'and' of 1, 'a' of 2, 3, 'and' of 3; snare 2, 4 and the 'a' of 4; open hi-hats at phrase ends. Chorus: crash eighths with a linear crash-snare-crash/kick figure on 3 | Full score (113 bars) and five lessons, each four bars in a row: verse groove, chorus, pre-chorus **snare run**, the **sextuplet** snare-tom fill, and the outro's crash pushes and fill. The video shows a full-page score, one bar per line: circled x = open hi-hat, diamond on the hi-hat line read as half-open hi-hat |
| 海闊天空 – Beyond | [O6_NyhVGsQA](https://www.youtube.com/watch?v=O6_NyhVGsQA) | ★★ | ~77 | Verse: half time, 8th hi-hat, kick 1, cross-stick 3. Pre-chorus: kick 1, 'and' of 2, 3, backbeat on 4. Chorus: 16th hi-hat, snare 2 & 4 | Full score (68 bars, from where the drums enter at the video's bar 33) and six lessons, each four bars in a row: verse to pre-chorus, pre-chorus **build**, chorus and open hi-hat fill, the bridge, and two last-chorus phrases with their **fills** (tom + kick, then 16th-note triplets). The video shows one line of score that turns pages; the score cursor moves per note, so the sync was measured from where it lands on two downbeats |
| 红色高跟鞋 – 蔡健雅 | [Jthqi1P7UUo](https://www.youtube.com/watch?v=Jthqi1P7UUo) | — | 88 | 8th hi-hat, kick 1, 3 and the 'and' of 3, snare 2 & 4; every other bar moves the snare to the 'and' of 3, 4 and the 'and' of 4 or adds the 'a' of 2. Last chorus: 16th hi-hat, snare on the 'a' of 2 without the hi-hat | Full score (71 bars, from the drums' pickup at the video's bar 4) and five lessons, each four bars in a row: verse grooves, the pre-chorus with its **'a'-of-2 snare** and open hi-hat fill, the **flam and drag** tom fill out of the first chorus, the double-tom fill out of the second, and the 16th-note **last chorus** and its stop. The video shows a full-page score, 4 bars a line, with no section letters (sections are our reading); the cursor steps by note, so the sync is a fit through 18 line-start downbeats timed from video frames |
| Yellow – Coldplay | [Ssz69tFTS7Y](https://www.youtube.com/watch?v=Ssz69tFTS7Y) | Lv.04 | 87 | Intro and outro: loose open hi-hat eighths, kick 1, 3 and the 'and' of 3, crash every other bar. Verse: closed hi-hat, kick 1, 'and' of 1, 3, 'and' of 3, open hi-hat on the 'and' of 4 every other bar. Chorus: crash eighths, kick 1, 'and' of 2, 'and' of 3 | Full score (87 bars, from where the drums enter at the video's bar 5) and five lessons, each four bars in a row: intro, verse groove, the **snare-tom fill** into the chorus, chorus with its **stop**, and the outro's kick switch. The video writes verse 2 and chorus 2 as repeats (verse 2 takes a 2-bar second ending); the score cursor highlights the whole bar, so the sync was fitted through every bar change |
| Boulevard of Broken Dreams – Green Day | [78Rnh_yKE3I](https://www.youtube.com/watch?v=78Rnh_yKE3I) | Lv.04 | ~84 | Verse: 8th hi-hat, kick 1, 3 and the 'and' of 3, snare 2 & 4. Chorus: ride, kick 1, 'and' of 1, 3, 'and' of 3, snare on the 'a' of 2 every other bar | Full score (84 bars, from where the drums enter at the video's bar 7) and five lessons, each four bars in a row: verse groove and open hi-hat fill, chorus, the two chorus endings (crescendo into a **drag** fill; a **choked** crash stop), and bridge **stabs** (mid tom + floor tom + kick) with flams. The video shows one line of score that turns pages, with a cursor that steps by bar; the sync was measured from where it lands on five downbeats |
| Viva la Vida – Coldplay | [cZod6H42XIk](https://www.youtube.com/watch?v=cZod6H42XIk) | Lv.09 | 138 | Kick on every beat throughout. Verse: 8th hi-hat with cross-stick on 3 and the 'and' of 4, then the 'and' of 1, 3 and 4 (snare in verse 3). Interludes and last chorus: ride eighths, snare 2 & 4 | Full score (117 bars, from where the kick enters at the video's bar 9, D.S. al Coda written out) and four lessons, each four bars in a row: the end of verse 2 (cross-stick groove), the **build** into the chorus, the chorus **tom part** (floor-tom eighths with high and mid tom on top) and its run, and the bridge **fills**. The video shows one line of score that turns pages, x on the top line = ride, x above it = hi-hat; sync measured from the score cursor on two downbeats |
| Zombie – The Cranberries | [RGI-Qd88KR4](https://www.youtube.com/watch?v=RGI-Qd88KR4) | — | ~84 (speeds up 81.5 → 87) | Intro and chorus: open hi-hat eighths, kick 1, 'and' of 1, 'and' of 2, 3, 'and' of 3, 'and' of 4, snare 2 & 4, crash pushes on the 'and' of 4. Verse: sixteenth hi-hats, cross-stick on 2 & 4. Last chorus: kick on every eighth | Full score (104 bars, from the drums' pickup at the video's bar 4) and five lessons: the end of the intro with its **crash pushes** and fill, the sixteenth-note **cross-stick verse**, the **instrumental riff** (snare between hi-hat and kick in sixteenths), the last chorus's riff over a **kick on every eighth**, and its crash beats and fill. The video shows one line of 2–4 bars, with no section letters; the recording speeds up, so the straight-line sync (fitted through 39 cursor downbeats) is up to 2 s off at the ends |
| Mr. Brightside – The Killers | [NcHlfMHVSaM](https://www.youtube.com/watch?v=NcHlfMHVSaM) | — | 148 | Verse: 16th hi-hat, snare in place of the hi-hat on 2 & 4, kick 1 & 3, open hi-hat on the 'a' of 3 and 4. Second half of the verse: open hi-hat eighths, kick 1, 3 and the 'and' of 4. Chorus: 16th open hi-hat. Interlude and outro: crash quarters | Full score (128 bars, from where the drums enter at the video's bar 5, after a stick count-in) and five lessons: verse groove and break, the **floor-tom pre-chorus** into the chorus, the verse-2 stop and pickup, the **6 + 6 + 4 snare-tom fill**, and the bridge's **snare sixteenths** crescendo and fill. The video shows a full-page score, one bar per line, with a yellow highlight on the current bar; circled x = open hi-hat. The sync is a fit through 127 bar changes timed from video frames |
| Uptown Funk – Mark Ronson ft. Bruno Mars | [SSQg-jrD3yA](https://www.youtube.com/watch?v=SSQg-jrD3yA) | Lv.04 | 115 | Four-on-the-floor kick, 8th hi-hat, snare 2 & 4, open hi-hat on the 'and' of 4 every other bar; chorus on a loose hi-hat; outro on the ride | Full score (128 bars, from the video's bar 1, both verse repeats written out) and six lessons: verse groove and its **snare-tom ending**, the pre-chorus **build** (snare + floor tom eighths, snare sixteenths), the chorus with its **snare sixteenths**, the "hey, hey, hey" **flams**, the outro on the ride with its flam fill, and the ending. The video shows one line of four bars with a pink bar highlight; the sync was fitted through 119 bar changes |
| Smells Like Teen Spirit – Nirvana | [DEQtno7BEUU](https://www.youtube.com/watch?v=DEQtno7BEUU) | — | 118 (recording ~117–118.3) | Intro and chorus: open hi-hat eighths, kick 1, the 'a' of 1, 3, the 'and' and 'a' of 3; snare 2, the 'a' of 2, the 'e' of 3 and 4. Verse: closed hi-hat, kick 1, 'and' of 1, 3, 'and' of 3, snare 2 & 4. Pre-chorus: open hi-hat, then the kick on every eighth but 2 and 4. Outro: crash eighths | Full score (139 bars, from the drums' entry at the video's bar 3) and four lessons: the intro **flam fill** and main groove, verse into the pre-chorus, the pre-chorus **snare and kick fill** into the chorus, and the break with a **sixteenth-note triplet** on the kick and floor tom. The video shows one line of four bars with a blue note cursor, no section letters; the sync is a fit through 35 line-change downbeats (±0.4 s, the recording speeds up) |
| Don't Stop Believin' – Journey | [dar0A6JQcSY](https://www.youtube.com/watch?v=dar0A6JQcSY) | — | 121 | Kick on every beat, 8th hi-hat with one hand; snare on 2 and mid tom on 4, every other bar high tom on the 'and' of 3 and floor tom on the 'and' of 4. Verse 3 and the chorus add the ride bell with the other hand | Full score (88 bars, from where the drums enter at the video's bar 6) and four lessons: the pre-chorus groove with its **tom notes**, the **crash hits** at the end of the pre-chorus, the **ride-bell groove** with the open hi-hat and the snare + floor tom build, and the chorus phrase with its **high tom, snare, floor tom** turn. The video shows one line of four bars that turns pages, triangle on the top line read as ride bell; the sync is a fit through 20 page-turn downbeats |
| Basket Case – Green Day | [w8wansKtBzo](https://www.youtube.com/watch?v=w8wansKtBzo) | — | 170 written (recording ~168→180) | 8th hi-hat, snare 2 & 4, kick 1, 3 and the 'and's; a crash pushed onto the 'and' of 4 every other bar; half-open hi-hat in the second half of each chorus; open hi-hat on every beat for "Am I just paranoid" | Full score (108 bars, from the open hi-hat pickup at the video's bar 16; the first chorus is on the hi-hat pedal until the band comes in at bar 27) and six lessons, each four bars in a row: the band-entrance **snare fill** (also before choruses 2 and 3), the stop and its **snare + floor tom fill**, verse groove and **crash push**, the **open hi-hat** part, the bridge **flams**, and the outro **tom run**. The video shows one line of score that turns pages every 4 bars, with a cursor that steps by note; triangle on the hi-hat line read as half-open hi-hat. The recording speeds up, so the sync is the best straight line through 27 page-turn downbeats (±0.35 s over the drummed part) |
| Perfect – Ed Sheeran | [heFkdb974DI](https://www.youtube.com/watch?v=heFkdb974DI) | Lv.11 | 63 (dotted quarter, 12/8) | 12/8: hi-hat eighths, kick on 1, the last eighth of 2 and on 3, cross-stick on 2 & 4; from verse 2 the snare, and the last third on the ride | Full score (55 bars, from where the drums enter at the video's bar 9, to the last crash before the video ends) and five lessons, each four bars in a row: the **12/8 groove** and its stop, the chorus **tom fill** and ride interlude, the **flam fills** from the second pre-chorus and the second chorus (with sixteenths inside), and the **ride** last chorus with its final fill. The video shows one line of four bars with a note-by-note cursor; the sync is a fit through all 55 downbeats timed from video frames |
| Fly Me to the Moon – Frank Sinatra | [yqEGaqdqbhI](https://www.youtube.com/watch?v=yqEGaqdqbhI) | — | ~119 | Swing, written as triplets. Verse: hi-hat with the stick, open on 1 and 3, cross-stick on 2 & 4 in verse 2. Then ride quarters with cross-stick and hi-hat foot on 2 & 4; instrumental: snare on 2 & 4 with kick pushes | Full score (72 bars, the video's bars 1–72) and six lessons, each four bars in a row: the intro hi-hat swing, verse 2 with the cross-stick, the snare + floor-tom **triplet build** into a crash push, the instrumental's kicks and snare double, the last chorus's **snare doubles** (triplet sixteenths) and crash **quarter-note triplets**, and the **triplet fill** with the kick inside. The video writes straight eighths under a swing marking; the score writes them as 3:2 triplets. The cursor jumps over each barline on the downbeat, so the sync is a fit through 69 downbeats (the band drifts, max residual 0.22 s) |
| Californication – Red Hot Chili Peppers | [PcpC2ZsRFBI](https://www.youtube.com/watch?v=PcpC2ZsRFBI) | Lv.14 | 97 (recording drifts ~95–98) | Verse: 8th hi-hat with snare 16ths on 2, its 'e' and 'a', the 'e' of 3 and the 'a' of 4; kick 1 and the 'and' of 3. Endings and solo: the same in eighths. Chorus: crash + kick on 1 and 3, kick on the 'and' of 2 | Full score (122 bars, from the snare pickup at the video's bar 4; the verse repeat and D.S. al Coda written out) and six lessons, each four bars in a row: the verse groove and first ending, the pre-chorus and its snare fill, the chorus with its flam into crash hits and **stop**, the chorus **push tied over the bar line**, the solo's tom fill, and the **snare + floor-tom** fill into the last chorus. The video shows one line of 3–4 bars per page with a cursor; the sync is a fit through 83 downbeats timed from the cursor crossing each barline |
| Everlong – Foo Fighters | [4AggxesLc1k](https://www.youtube.com/watch?v=4AggxesLc1k) | — | 158 | Verse: two-handed 16th hi-hat, snare 2 & 4 in the hi-hat's place, kick 3 and the 'and' of 3, moving between 1 + the 'and' of 4 and the 'and' of 1. Interludes: kick on every beat. Chorus: eighth notes, open hi-hat + kick, crash + snare every three eighths, then crash stabs on 2, 3, 4 with a push on the 'and' of 4 | Full score (151 bars, from where the hi-hat comes in at the video's bar 8; the quiet bridge written as rests) and five lessons, each four bars in a row: the verse groove and its fill, the chorus **crash + snare every three eighths** with its stabs and first snare run, the chorus **stabs and pushes** with their sixteenth fill, the **snare build** into the last chorus, and the floor-tom outro with flams. The video shows one scrolling line of two bars per page, faded at the edges; circled x = open hi-hat. The sync is a fit through 13 downbeats timed from the score cursor |
| Circles – Post Malone | [P69ooyukIKs](https://www.youtube.com/watch?v=P69ooyukIKs) | Lv.01 | 120 | 8th hi-hat, kick 1 & 3, snare 2 & 4, crash every 8 bars; verse 1 kick on every beat, verse 2 kick 1 & 3 with snare 2 & 4 in quarters | Full score (89 bars, from where the drums enter at the video's bar 9) and six lessons, each four bars in a row: the groove and its **three-snare fill**, the end of the kick-only first verse, the chorus's **snare + floor tom** fill, the opening of the second **verse**, the fill after a rest into the second chorus, and the bridge's **snare pickup**. The video shows one line of four bars per page; the sync is a fit through 22 page turns timed from video frames |
| Hysteria – Muse | [3dm_5qWWDV8](https://www.youtube.com/watch?v=3dm_5qWWDV8) (score: [Ngpri-GPGOI](https://www.youtube.com/watch?v=Ngpri-GPGOI)) | — | 93 | Riff groove: ride eighths with an open hi-hat on every 'and', kick on every beat, snare 2 & 4. Verse: open hi-hat on the 'ands', kick 1, 'and' of 1, 'e' of 2, 3, 'and' of 3, 'e' of 4. Chorus: crash on 1, ride, kick on 1 and the 'a' of 1, 2 and 3 and the 'e' of 4, snare 2, 4 and the 'e' of 3 | Full score (83 bars, the whole score video; two one-bar repeats written out) and five lessons, each four bars in a row: the tom-and-flam intro into the riff groove, the verse groove and its **flam fill**, the **syncopated chorus** and its linear crash fill, the **snare build** out of the second chorus, and the 3-3-2 ending. The score video shows one line of 4 bars per page with a cursor that colors each note as it plays; every bar's rhythm was checked against it, and the sync is a fit through 21 downbeats. The score video can't be embedded, so Play with song uses Muse's official music video, lined up by cross-correlating the two videos' audio |
| From The Start – Laufey | [NQYFcebfnTE](https://www.youtube.com/watch?v=NQYFcebfnTE) | — | ~150 | Bossa nova: hi-hat eighths, kick on 1, 'and' of 2, 3, 'and' of 4; a two-bar cross-stick pattern (2 and the 'and' of 3, then 1, 2 and the 'and' of 4), on the snare in the choruses. Each section ends with a snare push on the 'and' of 4 and a stop | Full score (98 bars, from the drums' entry at the video's bar 8) and four lessons, each four bars in a row: the **bossa nova verse** with its two-bar cross-stick pattern, the chorus's snare groove with its **push and stop**, the **hi-hat break** back into the verse, and the ending. The video plays the score twice; only the first pass is used. The sync is a fit through 97 cursor downbeats (max residual 0.11 s) |
| BIRDS OF A FEATHER – Billie Eilish | [V9PVRfjEBTI](https://www.youtube.com/watch?v=V9PVRfjEBTI) (score: [7M81R1MEEC0](https://www.youtube.com/watch?v=7M81R1MEEC0)) | — | 105 | Hi-hat sixteenths, left out under the snare on 2 & 4; kick 1, 'a' of 1, 'and' of 2 and 3. Outro: hi-hat eighths plus the 'e' of 3, no snare | Full score (90 bars, the whole score video less its hi-hat count-in; one-bar repeats and repeated pages written out) and six lessons, each four bars in a row: the verse groove and the snare pair that ends the verse, the chorus and its **tom pickup**, the **snare and tom pickups** out of the chorus, the **breakdown** where the hi-hat plays the kick's rhythm and then almost stops, the breakdown's **fill** into the last chorus, and the move into the snareless outro. The score video shows one line of 4 bars per page with a cursor; every bar's rhythm was checked against it, and the sync is a fit through 91 downbeats. The score video can't be embedded, so Play with song uses the official music video, lined up by cross-correlating the two videos' audio |
| Believer – Imagine Dragons | [nNkWuiILCaw](https://www.youtube.com/watch?v=nNkWuiILCaw) | Lv.18 | 125 | Half-time feel: kick + floor tom on 1, snare on 3, an eighth-note triplet on the floor tom on 4. Chorus: hi-hat quarters, snare on 3 with an open hi-hat, hi-hat + floor-tom triplet on 4; second half on the crash with kicks on the 'ands'. Verse 2: hi-hat triplets on every beat | Full score (104 bars, the whole score video; the repeats written out) and seven lessons, each four bars in a row: the intro groove, the pre-chorus, the chorus, the crash chorus and its **triplet flam fill**, the **hi-hat triplet verse**, the second pre-chorus into its tom fill, and the last chorus with its **thirty-second floor-tom roll**. The score video shows one line of 4 bars per page with a cursor; the sync is a fit through 98 downbeats |
| You Belong With Me – Taylor Swift | [DPZ2kn-ipgU](https://www.youtube.com/watch?v=DPZ2kn-ipgU) | — | 130 | 8th hi-hat, kick on every beat, snare 2 & 4 with the kick, kick on the 'and' of 4 every other bar. Verse 2: kick on 1 & 3. Second half of each chorus: cowbell (ride bell) eighths. Bridge: snare flam on 2, high-tom sixteenths, mid and floor tom, kick on every beat | Full score (120 bars, from where the drums enter at the video's bar 2) and ten lessons, each four bars in a row: the intro groove, the pre-chorus into the **cowbell break**, chorus 1's **tom fill, stop and pickup**, verse 2, pre-chorus 2's **snare sixteenth fill**, the fill into the cowbell chorus, the **flam and tom bridge** and its push into a stop, the stop and build into the last chorus, and the ending. The video shows one line of four bars at a time; the cowbell is played on the ride bell |
| 24K Magic – Bruno Mars | [alwsITVslys](https://www.youtube.com/watch?v=alwsITVslys) | Lv.15 | ~107 | Sixteenth hi-hats, snare 2 & 4, kick 1, 'a' of 2, 3 (or 1, 'and' of 2, 3, 'e' of 3); open hi-hat + kick on 1 closed by the foot on 2; stops on open hi-hat + kick at the end of each hook. Bridge: snare on 3 | Full score (89 bars, from the drums' pickup at the video's bar 1) and seven lessons, each four bars in a row: the **hook groove** (kicks between sixteenth hats, open hi-hat closed by the foot), the **stops**, the pre-chorus **fill down the toms** (two hand notes then two kicks per beat), the second verse's **drop-out** and its stops, the **bridge** with the snare on 3, and the bridge's two fills. Straight-line sync through 88 cursor downbeats, max 0.08 s off |
| Still Into You – Paramore | [qp8etdQjHPo](https://www.youtube.com/watch?v=qp8etdQjHPo) | Lv.08 | 136 | Verse: 8th hi-hat, snare 2 & 4, kick 1, 'and' of 2, 3, 'and' of 3. Chorus: 8th hi-hat (or crash), kick on every beat, snare 2 & 4. Bridge: hi-hat on the 'ands' only, kick on every beat | Full score (114 bars, from the drums' first bar; the video's last bar, a whole rest, is left out) and nine lessons, each four bars in a row: the verse and its **flam and tom fill**, the pre-chorus **stop** (three bars' silence) and fill, the chorus and its flam fill, the **syncopated interlude fill**, the crash groove with pushes and flams, the bridge **hits with rests**, the bridge toms and snare fill, and the build into a **sixteenth tom fill**. The video shows one line of 2-4 bars per page with a cursor; the sync is a fit through 106 downbeats timed from it (max residual 0.10 s) |
| Blank Space – Taylor Swift | [JpWt3ydGxX8](https://www.youtube.com/watch?v=JpWt3ydGxX8) | — | 96 | Kick on 1, the 'a' of 1 and the 'and' of 2 (and of 3), snare 2 & 4; verse with no hi-hat, pre-chorus and chorus on eighth hi-hats; bridge flams on 2 & 4, then the groove on the floor tom | Full score (92 bars, verse 2 to chorus 2 written out from the video's D.S.) and seven lessons: the **verse with no hi-hat** and its dotted-eighth kick, the pre-chorus, the **flam and tom fill** into the chorus, the chorus fill, the chorus's **snare pickups and two-beat stop**, the **bridge flams** and the **floor-tom groove** with its sixteenth tom fill. Steady tempo: the straight-line sync is within 0.03 s |
| I Just Might – Bruno Mars | [zVvh5rkeiDI](https://www.youtube.com/watch?v=zVvh5rkeiDI) | Lv.12+ | 103 | Sixteenth hi-hats accented on every 'and', kick on every beat, snare in place of the hi-hat on 2 & 4; chorus: open hi-hat on every 'and' closed by the foot on 2 & 4; crash hits and stops | Full score (89 bars, from the drums' first bar; the video's D.S., coda and repeat already written out) and seven lessons, each four bars in a row: the **accented verse groove** and its pickup, the **open hi-hats and stop** into the chorus, the **disco chorus** (open hi-hat closed by the foot), the chorus's **crash hits and fills**, the second verse's **break**, the **bridge with no snare** and the chorus's **sixteenth snare fill and stop**. Sync through 88 cursor downbeats: rms 0.05 s, max 0.23 s, so it lists points every 4 bars |
| Just The Way You Are – Bruno Mars | [um4x8GmCGUc](https://www.youtube.com/watch?v=um4x8GmCGUc) | Lv.14 | 109 | Verse: eighth hi-hats, kick on 1, the 'a' of 1 and the 'and' of 3, snare on 2 & 4, their 'a' and the 'e' of 3; chorus: kick on every beat under an eighth and two sixteenth hi-hats, no snare and then snare 2 & 4 | Full score (76 bars, to where the video stops) and five lessons: the intro into the **verse's sixteenth kicks and snares**, the **tom fill into the chorus**, the chorus's **eighth-and-two-sixteenths hi-hat** and pickup, the **chorus tom fill** and the long **bridge fill**. Steady tempo: the straight-line sync is within 0.09 s |
| Love Story – Taylor Swift | [xNPv5ESnmgg](https://www.youtube.com/watch?v=xNPv5ESnmgg) | — | 119 | Verse: hi-hat alone on 2 & 4, then kick on 1; pre-chorus: kick on 1, the 'and' of 2 and 3, high tom or snare on 4; chorus: eighth hi-hats, kick on 1, 3 and the 'and' of 3, snare 2 & 4; builds of snare and floor tom on every eighth | Full score (115 bars, every repeat written out) and six lessons, each four bars in a row: the verse into the **pre-chorus kicks**, the **snare and floor-tom build** into the chorus, chorus 1's **one-hit break** into verse 2, the build inside chorus 2, the **long bridge build** and the ending. Steady tempo: the straight-line sync is within 0.06 s |
| The Reason – Hoobastank | [HKqHlIwaO6c](https://www.youtube.com/watch?v=HKqHlIwaO6c) | — | 83 | Verse: 8th hi-hat, kick 1 & 3, snare 2 & 4, the hi-hat opening before each chorus with a kick on the 'a' of 3. Choruses: ride, kick on the 'and' of 4 every other bar; later kicks on the 'and' of 2 & 4 and crash + snare on 4 | Full score (76 bars, from where the drums enter at the video's bar 2) and seven lessons, each four bars in a row: the pre-chorus's **open hi-hat** lead-in, the first chorus, the **ride** chorus, its **sixteenth kicks** and hits on 4, the **flam and tom fill** into a stop with three bars of rest, the build into the last chorus and the ending. The video shows one line of score that turns pages, with a cursor that moves along the bar; the sync is a fit through 76 cursor downbeats (max 0.09 s off) |
| How To Save A Life – The Fray | [CsJ2ARyUQYE](https://www.youtube.com/watch?v=CsJ2ARyUQYE) | — | 122 | Verse: 8th hi-hat, kick 1, the 'a' of 2 and the 'and' of 3, snare 2 & 4 (verse 2 and 3 swap in bars with the kick on 1 and the 'and' of 3, or 1 alone); chorus: the same with the hi-hat open on the 'and' of 3 and a crash every four bars | Full score (120 bars, from where the drums enter at the video's bar 13) and seven lessons, each four bars in a row: the verse's **kick on the 'a' of 2** into the chorus's **open hi-hat**, the break, verse 2's pickup, the **chorus stop**, the **ghost-note fill** before the bridge, the **sixteenth fill** in chorus 4 and the ending. Steady tempo: the straight-line sync is within 0.15 s on 101 cursor-timed bars |
| All I Want For Christmas Is You – Mariah Carey | [H05WVvkZQvk](https://www.youtube.com/watch?v=H05WVvkZQvk) | — | 150 | Four on the floor: kick and hi-hat on every beat (the hi-hat covers the sleigh-bell part), snare on 2 & 4; eighth-note triplet fills on snare and toms | Full score (113 bars, from the first drum fill; the video's free-tempo intro is left out) and eight lessons, each four bars in a row: the intro **tom triplets and snare shuffle**, the verse fill, the chorus half-bar fill, a **whole bar of shuffle**, a fill from beat 2, the **two-bar fill** into chorus 3, the **break and snare build** with mid + floor tom together, and the ending. The score video shows a scrolling line with a cursor; the sync is a straight fit through 112 downbeats timed from it (steady 150 BPM) |
| Sunflower – Post Malone & Swae Lee | [vjX4Ve8yXgc](https://www.youtube.com/watch?v=vjX4Ve8yXgc) | Lv.12 | 90 | Sixteenth hi-hats with one hand, kick on 1 and the 'and' of 2, snare in place of the hi-hat on 2 & 4; open hi-hat on the 'and' of 4; pre-chorus of hi-hats alone accented on 2 & 4 | Full score (54 bars, from the drums' first bar to the final barline) and seven lessons, each four bars in a row: the **intro** and its pickup, the **snare on the 'e' of 3**, the verse's **tom fill** into a crash on the 'a' of 4, the pre-chorus's **hi-hats alone**, the **rests and snare on 4** back into the chorus, the chorus **break** and the **ending fill** down the toms. Steady tempo: the straight-line sync through 53 cursor downbeats is within 0.06 s |
| Back in Black – AC/DC | [G1itO-tQOco](https://www.youtube.com/watch?v=G1itO-tQOco) | — | ~94 | 8th hi-hat, kick 1 & 3, snare 2 & 4, crash on every bar in the verses; every fourth bar plays the riff's stabs on the 'e' of 2, 3 and the 'a' of 3; chorus pushes on the 'and' of 2 and 4 | Full score (94 bars, from the four hi-hat clicks; the video's silent first bar is left out) and seven lessons, each four bars in a row: the intro groove and the **riff's answer** (open hi-hats and kick on the 'e' of 2, 3 and the 'a' of 3, sixteenth snares between), the verse ending and **stab bar**, the chorus **pushes**, the two-bar break, the flams and **stop** before the solo, the solo groove (kick on every beat) and its fill, and the stabs, stop and flam fill into the last chorus. The video is a drum cover played over the recording with a scrolling score strip and a cursor; the band drifts between 92 and 97 BPM, so the sync uses points every four bars |
| Wonderwall – Oasis | [gdJzQ0hhOSU](https://www.youtube.com/watch?v=gdJzQ0hhOSU) | — | 87 | 8th hi-hat; kick on 1, 3 and their 'and'; snare on 2 & 4, the 'a' of 2 and the 'e' of 3; ghost notes on the 'e' of 1 and the 'a' of 4 (full snare on the 'e' of 1 from the chorus on); snare doubles (two 32nds) in the fills | Full score (74 bars, from the snare pickup into verse 2 at the video's bar 17; the drums rest through the intro and verse 1) and seven lessons, each four bars in a row: the **flam pickup** and verse groove with **ghost notes**, the verse fill, the pre-chorus **crash on every beat** and its fill, the **single 2/4 bar** and the bar of rest, the second pre-chorus fill with **snare doubles**, the chorus tom fill and the last hit. The video shows one line of four bars per page with a cursor; the straight-line sync is within 0.2 s over 73 downbeats |
| The Scientist – Coldplay | [9wgOzA90qs4](https://www.youtube.com/watch?v=9wgOzA90qs4) | Lv.04 | 73 | Verse: eighth hi-hats, kick 1, 3 and the 'and' of 3, snare 2 & 4, open hi-hat on the 'and' of 4; chorus adds the kick on the 'and' of 1 every other bar; outro: crash eighths, kick 1, 'and' of 1, 3, 'and' of 3 | Full score (47 bars, from where the drums enter at the video's bar 7, after 42 bars of piano) and eight lessons, each four bars in a row: verse, the **snare-tom fill**, the chorus's two grooves, the **crash stop**, the outro on the crash, its **tom fill** and **sixteenth fill**, and the ending with a **tom flam**. The video writes verses 2 and 3 and the outro as repeats; the straight-line sync is within 0.12 s |
| What I've Done – Linkin Park | [ENfT6wm0d8A](https://www.youtube.com/watch?v=ENfT6wm0d8A) | Lv.05 | 120 | 8th hi-hat, kick 1, the 'and' of 2, 3 and the 'and' of 4, snare 2 and the 'and' of 3; open hi-hat on 1 every other bar; choruses on the crash or a loose hi-hat; bridge with the snare on 3 only | Full score (94 bars, from the first hi-hat; the video's bar of rest before it is left out) and eight lessons, each four bars in a row: the intro groove, the **crash stop** and **flam pickup**, the chorus on the crash and its stop, the **tom fill**, the **flam stop**, the end of the bridge, the **build** of snare and kick getting louder, and the ending. The song stops four times, once for three whole bars. The video writes the bridge and outro as repeats; the straight-line sync is within 0.15 s |
| Last Christmas – Wham! | [QAyuZnTLRjI](https://www.youtube.com/watch?v=QAyuZnTLRjI) | — | 107 | Eighth hi-hats, kick on 1 & 3, snare on 2 & 4, a crash every four bars; an extra snare on the 'and' of 3; verses and outro on the ride bell; fills of a snare eighth and two sixteenths | Full score (113 bars, from the drums' first bar to the final crash) and seven lessons, each four bars in a row: the intro's **snare sixteenths on 4**, the **bar-long snare fill**, the chorus's **extra snare on the 'and' of 3** and snare-tom fill, the chorus fill on beat 4, the verse on the **ride bell**, its snare-tom fill, and the ending. The eight-bar intro comes back twice as an interlude. Steady tempo: the straight-line sync through 111 cursor downbeats is within 0.08 s |
| Highway to Hell – AC/DC | [AJQuqSujhB0](https://www.youtube.com/watch?v=AJQuqSujhB0) | — | ~116 | 8th hi-hat, kick 1, 3 & the 'and' of 4, snare 2 & 4 in the verses; chorus on open hi-hats with crash hits on 3 and 4 every second bar | Full score (82 bars, from where the drums come in under the riff; the video's four bars of rest before it and its last bar of rest are left out) and seven lessons, each four bars in a row: the intro groove, the **build** (snare and kick on every eighth, getting louder), the chorus **hits** on 3 and 4, the **push**, stop and flam-and-tom fill after chorus 1, the bridge hits, the flam and **break** in the last chorus, and the ending. The video is a drum cover played over the recording with a scrolling score strip and a cursor; the fit drifts up to 0.31 s, so the sync uses points every four bars |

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

New songs now follow [adding-a-song.md](adding-a-song.md): a full score and
lessons of four bars in a row from it. What follows is how the first songs
(s01–s20) were added. Their song drills have since become real passages of
their full scores, written by each song's `tools/<slug>-lessons.py` (Eye of
the Tiger's drill was dropped for its lessons), so `tools/song-path.py` now
writes only the prep patterns.

Every song got two patterns in `tools/song-path.py`:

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

Every full score has a map. The full scores' maps are worked out from the
sync, so they are more accurate than maps read by eye. When a song has a full
score, its lessons use the same times and sections, and their bars are
copied from the full score, four in a row. Section names (verse, pre-chorus…) are our reading of the video's
section letters.

### Where the songs sit

Each song is one section of a chapter in `patterns/index.json`: its four
lessons, then its full score. A song closes the chapter that teaches its main
skill; the rest are in the three Songbook chapters. The README's course table
lists every chapter's songs, and `chapter` in `tools/songs/<slug>.json` names the
chapter.

### Ideas for the next batch

Good next candidates: songs with a
half-time chorus, a shuffle, or a 16th-note hi-hat groove. These would bridge
into the Ghost Notes & Funk chapter.
