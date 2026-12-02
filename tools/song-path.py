#!/usr/bin/env python3
"""Generates the song chapters (patterns/s01-*.json … s20-*.json).

Each song gets a "prep" pattern that teaches the hard part on its own, then a
short drill of that part as it appears in the song (with a `song` block that
links the Drummate video). Only short excerpts, never the whole score; see
docs/song-research.md for how the songs were researched.

    python3 tools/song-path.py && node tools/validate-patterns.mjs
"""
import importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('bp', os.path.join(HERE, 'beginner-path.py'))
bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
bp.P.clear()
feet, kick8, kick16, hats8, hats16, bar, pattern, OFF = bp.feet, bp.kick8, bp.kick16, bp.hats8, bp.hats16, bp.bar, bp.pattern, bp.OFF

SONGS = {}

def song(title, artist, part, vid, level, sections=()):
    """Attach a song block to the pattern just defined.

    sections: the song map, as (seconds into the video, section name, Drummate's
    section letter or '', what to play). Times are approximate (a few seconds),
    read from the video's own section markers.
    """
    s = {'title': title, 'artist': artist, 'part': part,
         'video': f'https://www.youtube.com/watch?v={vid}', 'source': 'Drummate', 'level': level}
    if sections:
        s['map'] = [dict(t=t, section=name, **({'mark': mark} if mark else {}), play=play)
                    for t, name, mark, play in sections]
    bp.P[-1]['json']['song'] = s

def rise(n, lo=0.35, hi=1.0):
    return [round(lo + (hi - lo) * i / (n - 1), 2) for i in range(n)]

ROCK = kick8(0, 4)

# ============================================================ Chapter: First Songs

# 1 — 8th-note snare build with a crescendo
v = rise(8)
pattern('build-up', 'Build-Up', 2, 'Pop', 96,
  "Three bars of groove, then a bar of eighth notes on the snare that starts quiet and gets louder, landing on the crash. Pop songs use this to build into a chorus. Next up: the same idea in a real song.",
  ['Crescendo on the snare', 'Alternating sticking', 'Landing on the crash'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK), {'copy': 1},
   bar([f'8 s@{x} ' + 'RL'[i % 2] for i, x in enumerate(v)], kick8(0, 4), label='Build',
       hairpins=[{'type': '<', 'from': 0, 'to': 7}])])

# 2 — Levitating (the pre-chorus, section B)
v = rise(4, 0.45, 0.85)
pattern('levitating-build-up', 'Levitating · Build-Up', 2, 'Disco Pop', 103,
  "From Levitating: the pre-chorus. The groove has a crash every two bars and an extra snare on the 'and' of 3 in bar 2. Bar 4 is the build into the chorus: snare and floor tom together, getting louder, ending with crash and snare on the 'and' of 3 and on 4. Play along with the video once you're comfortable.",
  ['Song groove', 'Snare + floor-tom build', 'Crash hits on the "and" of 3 and on 4'],
  [bar(hats8(crash=True), ROCK, dynamic='mf', label='Pre-chorus'),
   bar(['8 hh', '8 hh@0.5', '8 hh s', '8 hh@0.5', '8 hh', '8 hh@0.5 s', '8 hh s', '8 hh@0.5'], ROCK),
   bar(hats8(crash=True), ROCK),
   bar(['8 cr'] + [f'8 s@{x} t3@{x}' for x in v] + ['8 cr> s>', '4 cr> s>'],
       kick8(0), label='Build', hairpins=[{'type': '<', 'from': 0, 'to': 5}])])
song('Levitating', 'Dua Lipa', 'The pre-chorus and the build into the chorus', 'KvWTOEVOeno', 'Lv.01', [
  (0, 'Intro', '', 'Rest, then the snare + floor-tom pickup'),
  (10, 'Verse', 'A', "Groove; extra snare on the 'and' of 3 in every other bar"),
  (28, 'Pre-chorus', 'B', 'Groove, then the build (bar 4)'),
  (38, 'Chorus', 'C', 'Groove; snare + floor-tom hits to end'),
  (56, 'Verse 2', 'A', 'Rest 3 bars, pickup, then the groove; stop at the end'),
  (94, 'Pre-chorus', 'B', 'Groove, then the build (bar 4)'),
  (103, 'Chorus', 'C', 'Groove; snare + floor-tom hits to end'),
  (122, 'Post-chorus', 'D', 'Ride groove; tom fill, then a snare + floor-tom build'),
  (140, 'Bridge', 'E', 'Groove; tom fill, then a long build'),
  (159, 'Pre-chorus', 'B', 'Half-time: snare on 3'),
  (168, 'Chorus, drums out', 'C', 'Rest 4 bars'),
  (178, 'Post-chorus', 'D', 'Ride groove, then the build (bar 8)'),
  (196, 'Last chorus', 'C', 'Ride groove, then the ending hits'),
])

# 3 — boom bap (common groove)
pattern('boom-bap', 'Boom Bap', 2, 'Hip-Hop', 88,
  "The classic hip-hop beat: a heavy kick on 1 and the 'and' of 3, a fat snare on 2 and 4, and a second kick on the 'and' of 2 in bar 2. Play it laid back, slightly behind the click.",
  ['Hip-hop kick pattern', 'Laid-back feel', 'Two-bar phrase'],
  [bar(hats8(crash=True), kick8(0, 5), dynamic='mf'), bar(hats8(), kick8(0, 3, 5)),
   bar(hats8(), kick8(0, 5)), bar(hats8(opens=(7,)), kick8(0, 3, 5))])

# 4 — 8th + two 16ths pickup
pick = hats8()[:5] + ['8 s L', '8 s R', '16 s L', '16 s R']
pattern('pickup', 'Pickup', 2, 'Rock', 104,
  "A small fill that leads into the next phrase: snare on the 'and' of 3, then on beat 4 an eighth note and two sixteenths, landing on the crash. Count \"3 and 4 e and\" out loud.",
  ['Snare on the "and" of 3', 'Eighth + two sixteenths', 'Short pickup fills'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK), {'copy': 1},
   bar(pick, ROCK, label='Pickup')])

# 5 — Get Lucky
pattern('get-lucky-pickup', 'Get Lucky · Phrase Pickup', 2, 'Disco Funk', 116,
  "From Get Lucky: a steady eighth-note groove with a crash at the start of each four-bar phrase, and the pickup fill that closes every phrase. It's the same fill as Pickup, but faster. Keep the groove relaxed and even.",
  ['Song groove at 116 BPM', 'Phrase pickup fill', 'Four-bar phrases'],
  [bar(hats8(crash=True), ROCK, dynamic='mf', label='Groove'), bar(hats8(), ROCK), {'copy': 1},
   bar(pick, ROCK, label='Pickup')])
song('Get Lucky', 'Daft Punk', 'Groove and the pickup at the end of each phrase', 't1NiwohhJsw', 'Lv.02', [
  (6, 'Intro', 'I', 'Groove; pickup every 4 bars'),
  (22, 'Verse', 'A', 'Groove + pickup'),
  (39, 'Pre-chorus', 'B', 'Groove + pickup'),
  (55, 'Chorus', 'C', 'Groove + pickup (12 bars)'),
  (80, 'Interlude', 'I', 'Groove'),
  (89, 'Verse 2', 'A', 'Groove + pickup'),
  (105, 'Pre-chorus', 'B', 'Groove + pickup'),
  (122, 'Chorus', 'C', 'Groove; stop at the end'),
  (130, 'Breakdown', '', 'Light hi-hat only, then a fill back in'),
  (147, 'Interlude', 'I', 'Groove (16 bars)'),
  (180, 'Pre-chorus', 'B', 'Groove + pickup'),
  (196, 'Chorus', 'C', 'Groove + pickup'),
  (229, 'Outro', 'O', 'Groove to the end'),
])

# 6 — power ballad with a 16th tom fill
pattern('power-ballad', 'Power Ballad', 2, 'Rock Ballad', 70,
  "A slow, big rock ballad. The hi-hat opens a little on the 'and' of 4, and the last bar ends with sixteenth notes down the toms. At this tempo the sixteenths aren't fast, so make them even.",
  ['Slow, big backbeat', 'Open hi-hat lift', 'Sixteenth tom fill'],
  [bar(hats8(crash=True), kick8(0, 5), dynamic='mf'), bar(hats8(opens=(7,)), kick8(0, 4, 5)),
   bar(hats8(), kick8(0, 5)),
   bar(hats8()[:4] + ['16 s R', '16 s L', '16 t1 R', '16 t1 L', '16 t2 R', '16 t2 L', '16 t3 R', '16 t3 L'],
       kick8(0, 4), label='Fill')])

# 7 — quarter-note crash hits
pattern('stop-hits', 'Stop Hits', 2, 'Pop Rock', 108,
  "Band hits: in bar 3 every beat is a hit, with crash and kick on 1 and 3 and crash and snare on 2, then a plain snare on 4. Bar 4 is a fill of eighth notes on snare and tom. Let the crashes ring.",
  ['Crash hits with the band', 'Snare-and-tom eighths', 'Reading hits'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK),
   bar(['4 cr>', '4 cr> s', '4 cr>', '4 s'], ['4 k', '4 r', '4 k', '4 r'], label='Hits'),
   bar(hats8()[:4] + ['8 s t1 R', '8 s t1 L', '8 s t1 R', '8 s t1 L'], ROCK)])

# 8 — Thriller
v = rise(4, 0.6, 1.0)
pattern('thriller-chorus-hits', 'Thriller · Chorus Hits', 3, 'Funk Pop', 118,
  "From Thriller: the groove, the chorus hits (crash with kick and snare on every beat), and the fill that builds into them. Six eighth notes on snare and tom, then four sixteenths on the snare that get louder.",
  ['Chorus hits', 'Snare-and-tom eighths', 'Sixteenth build'],
  [bar(hats8(crash=True), ROCK, dynamic='mf', label='Groove'), bar(hats8(), ROCK),
   bar(['8 s t1 R', '8 s t1 L'] * 3 + [f'16 s@{x} ' + 'RLRL'[i] for i, x in enumerate(v)], kick8(0, 4), label='Fill',
       hairpins=[{'type': '<', 'from': 6, 'to': 9}]),
   bar(['4 cr>', '4 cr> s', '4 cr>', '4 s'], ['4 k', '4 r', '4 k', '4 r'], label='Hits', dynamic='f')])
song('Thriller', 'Michael Jackson', 'The build fill and the chorus hits', 'SPAd-4dzFu0', 'Lv.02', [
  (0, 'Intro', 'I', 'Hi-hat count-in, then the groove'),
  (38, 'Band hits', 'I', 'Crash hits, then the groove again'),
  (57, 'Verse', 'A', 'Groove (bars 1–2)'),
  (72, 'Pre-chorus', 'B', 'Groove, ending with the build fill (bar 3)'),
  (90, 'Chorus', 'C', 'Chorus hits (bar 4)'),
  (111, 'Interlude', 'I', 'Groove'),
  (121, 'Verse 2', 'A', 'Groove'),
  (130, 'Pre-chorus', 'B', 'Build fill at the end'),
  (146, 'Chorus', 'C', 'Chorus hits'),
  (166, 'Bridge', 'D', 'Groove; sixteenth fill at the end'),
  (186, 'Verse 3', 'A', 'Groove'),
  (197, 'Pre-chorus', 'B', 'Build fill at the end'),
  (215, 'Chorus', 'C', 'Chorus hits'),
  (232, 'Coda', 'C', 'Fill bars, a last chorus, then a stop'),
  (258, 'Outro', 'O', '3 bars of groove + 1 bar of your own fill, repeated'),
])

# ============================================================ Chapter: Rock & Pop Songs

# 9 — train beat
train = [f'16 s{">" if i in (4, 12) else "@0.4"} ' + 'RL'[i % 2] for i in range(16)]
pattern('train-beat', 'Train Beat', 3, 'Country', 100,
  "A country train beat: steady sixteenth notes on the snare with accents on 2 and 4, while the kick plays 1 and 3. The quiet notes stay low; only the accents come out.",
  ['Accents in a sixteenth stream', 'Quiet vs. loud strokes', 'Country feel'],
  [bar(train, ROCK, dynamic='mf'), {'copy': 0}, {'copy': 0},
   bar(train[:8] + ['8 s> R', '8 s L', '8 t1 R', '8 t3 L'], ROCK)])

# 10 — cross-stick and stops
sx = hats8(snare=())
sx[2] += ' sx'; sx[6] += ' sx'
pattern('count-the-silence', 'Count the Silence', 3, 'Pop', 96,
  "A soft cross-stick groove (lay the stick across the snare and click the rim), then a stop: one crash and kick on beat 1 and a whole bar of silence. Keep counting through the rests so you come back in on time.",
  ['Cross-stick', 'Counting through rests', 'Coming back in on time'],
  [bar(sx, kick8(0, 3, 4), dynamic='mp'), bar(sx, kick8(0, 3, 4)),
   bar(['4 cr>', '4 r', '4 r', '4 r'], ['4 k', '4 r', '4 r', '4 r'], label='Stop', dynamic='f'),
   bar(['4 r', '4 r', '4 r', '8 s R', '8 s L'], ['4 r', '4 r', '4 r', '4 r'], dynamic='mp')])

# 11 — Dance Monkey
four = kick8(0, 2, 4, 6)
pattern('dance-monkey-stops', 'Dance Monkey · Stops & Chorus', 3, 'Pop', 98,
  "From Dance Monkey: the cross-stick verse, a stop where the band hits beat 1 and drops out, and the chorus with four kicks per bar and no snare. The chorus ends with a fill from the high tom to the mid tom.",
  ['Cross-stick verse', 'Stop and re-entry', 'Four-on-the-floor chorus', 'Tom fill'],
  [bar(sx, kick8(0, 3), dynamic='mp', label='Verse'),
   bar(['4 cr>', '4 r', '4 r', '4 r'], ['4 k', '4 r', '4 r', '4 r'], label='Stop', dynamic='f'),
   bar(hats8(snare=(), crash=True), four, label='Chorus'),
   bar(hats8(snare=())[:4] + ['8 t1 R', '8 t1 L', '8 t2 R', '8 t2 L'], four)])
song('Dance Monkey', 'Tones And I', 'Verse, stop, and the chorus with its tom fill', 'EAmgEaQ3fCk', 'Lv.03', [
  (0, 'Intro', 'I', 'Rest'),
  (13, 'Verse', 'A', 'Hi-hat and kick, then the stops (bar 2)'),
  (33, 'Verse', 'A', 'Groove with backbeat (bar 1); silent last bar'),
  (53, 'Chorus', 'B', 'Four on the floor (bar 3); tom fill at the end (bar 4)'),
  (72, 'Verse 2', 'A', 'Groove with the stops'),
  (92, 'Verse 2', 'A', 'Groove; silent last bar'),
  (111, 'Chorus', 'B', 'Four on the floor (16 bars) with tom fills'),
  (150, 'Bridge', 'I', 'Quarter-note kick and snare, no hi-hat; silent last bar'),
  (169, 'Last chorus', 'B', 'Four on the floor; stop at the end'),
])

# 12 — one drop
od = hats8(snare=())
od[4] += ' sx>'
pattern('one-drop', 'One Drop', 3, 'Reggae', 76,
  "The reggae one drop: nothing on beat 1, then kick and cross-stick together on beat 3. It feels strange at first because the band's \"one\" is empty. Think of beat 3 as home.",
  ['Kick and cross-stick on beat 3', 'Empty beat 1', 'Reggae feel'],
  [bar(od, kick8(4), dynamic='mf'), {'copy': 0}, {'copy': 0},
   bar(od[:6] + ['8 s R', '8 s L'], kick8(4))])

# 13 — house
house = []
for i in range(8):
    t = ('ho' if i % 2 else 'hh@0.5') + (' s' if i in (2, 6) else '')
    house.append('8 ' + t)
pattern('house-party', 'House Party', 3, 'Dance', 122,
  "Dance music's main groove: kick on every beat, snare (or clap) on 2 and 4, and the hi-hat opening on every 'and'. The open hi-hat between the kicks makes the bounce.",
  ['Four on the floor', 'Open hi-hat on the "and"', 'Steady at 122 BPM'],
  [bar(['8 cr'] + house[1:], four, dynamic='mf'), bar(house, four), {'copy': 1},
   bar(house[:6] + ['16 s R', '16 s L', '16 s R', '16 s L'], four)])

# 14 — stabs and flams
pattern('stabs-and-flams', 'Stabs & Flams', 3, 'Rock', 100,
  "Two new ideas. The stab: crash and kick together with a rest after, so stop the cymbal with your hand to make it short. The flam: a quiet grace note just before the main stroke, which sounds thicker than a single hit.",
  ['Short crash stabs', 'Flams', 'Sixteenth-to-tom fill'],
  [bar(['8 cr>', '8 r', '4 r', '8 cr>', '8 r', '4 r'], ['8 k', '8 r', '4 r', '8 k', '8 r', '4 r'], label='Stabs', dynamic='f'),
   bar(hats8(), four, dynamic='mf'), bar(hats8(), four),
   bar(['16 s R', '16 s L', '16 s R', '16 s L', '8 t1 R', '8 t2 L', '4 s>:fl R', '4 r'],
       ['4 k', '4 r', '4 k', '4 r'], label='Fill')])

# 15 — Eye of the Tiger
pattern('eye-of-the-tiger-stabs', 'Eye of the Tiger · Stabs & Fill', 4, 'Rock', 109,
  "From Eye of the Tiger: the famous intro stabs (crash and kick on 1, 3, the 'and' of 3 and the 'and' of 4, with short cymbals), the four-on-the-floor verse, and the fill that ends the chorus with a flam on beat 3 and silence on beat 4.",
  ['Syncopated stabs', 'Four-on-the-floor verse', 'Flam ending'],
  [bar(['8 cr>', '8 r', '4 r', '8 cr>', '16 cr>', '16 r', '8 r', '8 cr>'],
       ['8 k', '8 r', '4 r', '8 k', '16 k', '16 r', '8 r', '8 k'], label='Intro', dynamic='f'),
   bar(['4 r', '4 r', '8 cr>', '16 cr>', '16 r', '8 r', '8 cr>'],
       ['4 r', '4 r', '8 k', '16 k', '16 r', '8 r', '8 k']),
   bar(hats8(opens=(7,)), four, label='Verse', dynamic='mf'),
   bar(['16 s R', '16 s L', '16 s R', '16 s L', '16 s R', '16 t1 L', '8 t1 R', '4 s>:fl R', '4 r'],
       ['4 k', '4 r', '4 k', '4 r'], label='Fill')])
song('Eye of the Tiger', 'Survivor', 'Intro stabs, verse groove and the chorus-end fill', 'gpYDVEsuXio', 'Lv.04', [
  (13, 'Intro', 'I', 'Stabs (bars 1–2)'),
  (36, 'Intro groove', 'I', 'Four on the floor'),
  (57, 'Verse', 'A', 'Verse groove (bar 3)'),
  (84, 'Pre-chorus', 'B', 'Groove'),
  (93, 'Chorus', 'B', 'Groove, ending with the fill and flam (bar 4)'),
  (116, 'Verse 2', 'A', 'Groove'),
  (125, 'Pre-chorus', 'B', 'Groove'),
  (134, 'Chorus', 'C', 'Groove, fill and flam'),
  (151, 'Verse 3', 'A', 'Groove'),
  (170, 'Pre-chorus', 'B', 'Groove'),
  (179, 'Chorus', 'B', 'Groove; fill, then a stop'),
  (200, 'Outro', 'O', 'Groove until the fade'),
])

# 16 — floor-tom groove
jungle = []
for i in range(8):
    jungle.append('8 ' + ('s> ' if i in (2, 6) else 't3' + ('@0.6 ' if i % 2 else ' ')) + 'RL'[i % 2])
pattern('jungle-toms', 'Jungle Toms', 3, 'Tribal Rock', 108,
  "Swap the hi-hat for the floor tom and the beat turns deep and tribal. Alternate hands on the floor tom, and the right hand moves to the snare on 2 and 4. Bar 4 rolls sixteenths around the toms.",
  ['Floor-tom groove', 'Hand-to-hand movement', 'Tom sixteenths'],
  [bar(jungle, kick8(0, 3, 4), dynamic='mf'), {'copy': 0}, {'copy': 0},
   bar(['16 s R', '16 s L', '16 t1 R', '16 t1 L', '16 t2 R', '16 t2 L', '16 t3 R', '16 t3 L', '8 t3 R', '8 t3 L', '8 s> R', '8 r'],
       kick8(0, 3, 4, 6), label='Fill')])

# ============================================================ Chapter: Pushes & Triplets

# 17 — punk skank
pattern('punk-skank', 'Punk Skank', 4, 'Punk', 160,
  "Fast punk: kick on every beat and snare on every 'and', with the hi-hat on every eighth. It is just two notes taking turns, but at 160 BPM, so keep your shoulders loose.",
  ['Kick and snare taking turns', 'Speed with relaxed hands', '160 BPM'],
  [bar(hats8(snare=(1, 3, 5, 7), crash=True, soft_off=False), four, dynamic='f'),
   bar(hats8(snare=(1, 3, 5, 7), soft_off=False), four), {'copy': 1},
   bar(hats8(snare=(1, 3), soft_off=False)[:4] + ['8 s R', '8 s L', '8 s R', '8 s L'], four)])

# 18 — quarter-note triplets
qt = lambda a, b, c: {'tuplet': '3:2', 'notes': [f'4 {a} R', f'4 {b} L', f'4 {c} R']}
pattern('triplet-steps', 'Triplet Steps', 4, 'Rock', 88,
  "Quarter-note triplets: three even notes across two beats. They feel like they're pulling against the beat. Count \"1 trip-let 2 trip-let\" and play on 1, \"let\", and the \"trip\" of 2. Keep the kick steady underneath.",
  ['Quarter-note triplets', 'Three over two', 'Triplet fill on the toms'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK),
   bar([qt('s', 's', 's')] + hats8()[4:], ROCK, label='Triplets'),
   bar([qt('s', 't1', 't2'), qt('t2', 't3', 't3')], ['4 k', '4 r', '4 k', '4 r'], label='Fill')])

# 19 — pushes
pattern('push-and-pull', 'Push & Pull', 4, 'Rock', 116,
  "A push: the crash comes an eighth note early on the 'and' of 4 and rings into the next bar, so beat 1 is left empty. It makes the band sound like it's leaning forward into the chorus.",
  ['Crash on the "and" of 4', 'Empty beat 1', 'Anticipation'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK),
   bar(hats8(over={7: '8 cr>'}), kick8(0, 4, 7), label='Push'),
   bar(['8 r'] + hats8()[1:], kick8(4))])

# 20 — Livin' On A Prayer
pattern('livin-on-a-prayer-triplets', "Livin' On A Prayer · Triplet Fill & Push", 4, 'Arena Rock', 123,
  "From Livin' On A Prayer: the verse groove with its bar-four kick variation, the quarter-note triplet fill on snare and toms at the end of the pre-chorus, a flam into the chorus, and the chorus crash pushed onto the 'and' of 4.",
  ['Quarter-note triplet fill', 'Flam into the chorus', 'Crash push'],
  [bar(hats8(crash=True), ROCK, dynamic='mf', label='Verse'),
   bar(hats8(over={6: '8 ho s'}), kick8(0, 4, 5)),
   bar([qt('s t1', 's t1', 's t1'), '4 s R', '4 s>:fl R'], ['4 k', '4 r', '4 k', '4 r'], label='Pre-chorus fill'),
   bar(hats8(crash=True, over={7: '8 cr>'}), kick8(0, 3, 4, 7), label='Chorus', dynamic='f')])
song("Livin' On A Prayer", 'Bon Jovi', 'Pre-chorus triplet fill, flam and chorus push', 'aMqfqDeUo0Q', 'Lv.04', [
  (0, 'Intro', '', 'Rest, then a snare fill'),
  (15, 'Intro groove', '', 'Groove with a loose hi-hat'),
  (33, 'Verse', '', 'Closed hi-hat groove (bars 1–2)'),
  (64, 'Pre-chorus', '', 'Loose hi-hat; triplet fill and flam at the end (bar 3)'),
  (81, 'Chorus', 'C', 'Chorus groove with the push (bar 4)'),
  (98, 'Verse 2', '', 'Closed hi-hat groove'),
  (132, 'Pre-chorus', '', 'Triplet fill and flam at the end'),
  (147, 'Chorus', 'C', 'Chorus groove'),
  (167, 'Guitar solo', 'I', 'Groove; sixteenth snare fill at the end'),
  (184, 'Pre-chorus', '', 'Has one 3/4 bar, then the triplet fill'),
  (192, 'Last chorus', 'C', 'Chorus groove to the end'),
])


if __name__ == '__main__':
    for i, p in enumerate(bp.P, 1):
        name = f's{i:02d}-{p["slug"]}.json'
        with open(os.path.join(bp.ROOT, 'patterns', name), 'w') as f: f.write(bp.dump(p['json']))
        print(name)
