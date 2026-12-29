#!/usr/bin/env python3.13
"""Generates the song chapters (patterns/s01-*.json … s20-*.json).

Each song gets a "prep" pattern that teaches the hard part on its own, then a
short drill of that part as it appears in the song (with a `song` block that
links the play-along video). See docs/song-research.md for how the songs were researched.

    python3.13 tools/song-path.py && node tools/validate-patterns.mjs
"""
import importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('bp', os.path.join(HERE, 'beginner-path.py'))
bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
bp.P.clear()
feet, kick8, kick16, hats8, hats16, bar, pattern, OFF = bp.feet, bp.kick8, bp.kick16, bp.hats8, bp.hats16, bp.bar, bp.pattern, bp.OFF

SONGS = {}

def song(title, artist, part, vid, sections=()):
    """Attach a song block to the pattern just defined.

    sections: the song map, as (seconds into the video, section name, the video's
    section letter or '', what to play). Times are approximate (a few seconds),
    read from the video's own section markers.
    """
    s = {'title': title, 'artist': artist, 'part': part,
         'video': f'https://www.youtube.com/watch?v={vid}'}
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
  "Three bars of groove, then a bar of eighth notes on the snare that starts quiet and gets louder, landing on the crash. Pop songs use this to build into a chorus.",
  ['Crescendo on the snare', 'Alternating sticking', 'Landing on the crash'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK), {'copy': 1},
   bar([f'8 s@{x} ' + 'RL'[i % 2] for i, x in enumerate(v)], kick8(0, 4), label='Build',
       hairpins=[{'type': '<', 'from': 0, 'to': 7}])])

# 2 — Levitating (the pre-chorus, section B)
v = rise(4, 0.45, 0.85)
pattern('levitating-build-up', 'Levitating · Build-Up', 2, 'Disco Pop', 103,
  "From Levitating: the pre-chorus. The groove has a crash on bars 1 and 3 and an extra snare on the 'and' of 3 in bar 2. Bar 4 is the build into the chorus: snare and floor tom together, getting louder, ending with crash and snare on the 'and' of 3 and on 4. Play along with the video once you're comfortable.",
  ['Song groove', 'Snare + floor-tom build', 'Crash hits on the "and" of 3 and on 4'],
  [bar(hats8(crash=True), ROCK, dynamic='mf', label='Pre-chorus'),
   bar(['8 hh', '8 hh@0.5', '8 hh s', '8 hh@0.5', '8 hh', '8 hh@0.5 s', '8 hh s', '8 hh@0.5'], ROCK),
   bar(hats8(crash=True), ROCK),
   bar(['8 cr'] + [f'8 s@{x} t3@{x}' for x in v] + ['8 cr> s>', '4 cr> s>'],
       kick8(0), label='Build', hairpins=[{'type': '<', 'from': 0, 'to': 5}])])
song('Levitating', 'Dua Lipa', 'The pre-chorus and the build into the chorus', 'KvWTOEVOeno', [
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
  "The classic hip-hop beat: a heavy kick on 1 and the 'and' of 3, a fat snare on 2 and 4, and a second kick on the 'and' of 2 in bars 2 and 4. Play it laid back, slightly behind the click.",
  ['Hip-hop kick pattern', 'Laid-back feel', 'Two-bar phrase'],
  [bar(hats8(crash=True), kick8(0, 5), dynamic='mf'), bar(hats8(), kick8(0, 3, 5)),
   bar(hats8(), kick8(0, 5)), bar(hats8(opens=(7,)), kick8(0, 3, 5))])

# 4 — 8th + two 16ths pickup
pick = hats8()[:5] + ['8 s L', '8 s R', '16 s L', '16 s R']
pattern('pickup', 'Pickup', 2, 'Rock', 104,
  "A small fill that leads into the next phrase: snare on the 'and' of 3, then on beat 4 an eighth note and two sixteenths, landing on the crash. Count \"3 and 4 and a\" out loud.",
  ['Snare on the "and" of 3', 'Eighth + two sixteenths', 'Short pickup fills'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK), {'copy': 1},
   bar(pick, ROCK, label='Pickup')])

# 5 — Get Lucky (bars 17–24 of the full score, the pre-chorus)
HH = lambda **kw: hats8(soft_off=False, **kw)   # the full scores play every hi-hat at one level
lucky = HH()[:5] + ['8 s L', '8 s R', '16 s L', '16 s R']
pattern('get-lucky-pickup', 'Get Lucky · Phrase Pickup', 2, 'Disco Funk', 116,
  "From Get Lucky: the pre-chorus. A steady eighth-note groove with a crash every four bars, and the pickup fill that closes the eight-bar phrase. It's the same fill as Pickup, but faster. Keep the groove relaxed and even, and count the eight bars so the pickup lands at the end of the phrase.",
  ['Song groove at 116 BPM', 'Phrase pickup fill', 'Eight-bar phrases'],
  [bar(HH(crash=True), ROCK, dynamic='mf', label='Pre-chorus'), bar(HH(), ROCK), {'copy': 1}, {'copy': 1},
   bar(HH(crash=True), ROCK), {'copy': 1}, {'copy': 1},
   bar(lucky, ROCK, label='Pickup')])
song('Get Lucky', 'Daft Punk', 'Pre-chorus groove and the pickup that ends the phrase', 't1NiwohhJsw', [
  (6, 'Intro', 'I', 'Ride groove; snare-tom pickup at the end'),
  (22, 'Verse', 'A', 'Hi-hat groove; four-snare pickup at the end'),
  (39, 'Pre-chorus', 'B', 'This drill: crash every 4 bars, pickup in bar 8'),
  (55, 'Chorus', 'C', 'Groove, 12 bars; snare-tom pickup in bar 8'),
  (80, 'Interlude', 'I', 'Groove; tom pickup in bar 4'),
  (89, 'Verse 2', 'A', 'Hi-hat groove; four-snare pickup at the end'),
  (105, 'Pre-chorus', 'B', 'This drill: crash every 4 bars, pickup in bar 8'),
  (122, 'Chorus', 'C', 'Groove, 4 bars'),
  (130, 'Breakdown', 'C', 'Hi-hat on 2 and 4; fill back in'),
  (146, 'Interlude', 'I', 'Ride groove, 8 bars twice'),
  (180, 'Pre-chorus', 'B', 'This drill: crash every 4 bars, pickup in bar 8'),
  (196, 'Last chorus', 'C', 'Groove, 16 bars; tom pickup to end'),
  (229, 'Outro', 'O', 'Ride groove until the fade'),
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
  "Band hits: in bar 3 the crash plays on 1, 2 and 3, with the kick on 1 and 3 and the snare on 2, then the hi-hat comes back with the snare on 4. Bar 4 is a fill of eighth notes on the snare and floor tom together. Let the crashes ring.",
  ['Crash hits with the band', 'Snare + floor-tom eighths', 'Reading hits'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK),
   bar(['4 cr', '4 cr s', '4 cr', '8 hh s', '8 hh'], ['4 k', '4 r', '4 k', '4 r'], label='Hits'),
   bar(hats8()[:4] + ['8 s t3 R', '8 s t3 L', '8 s t3 R', '8 s t3 L'], ROCK)])

# 8 — Thriller (bars 35–38 of the full score: the end of the pre-chorus into the chorus)
pattern('thriller-chorus-hits', 'Thriller · Chorus Hits', 3, 'Funk Pop', 118,
  "From Thriller: the end of the pre-chorus into the chorus. After a bar of groove comes the build fill: hi-hat and kick on 1, five eighth notes on the snare and floor tom together, then four sixteenths on the snare. The chorus starts on the crash, and its second bar is the chorus hits: crash on 1, 2 and 3 with the kick on 1 and 3 and the snare on 2, then hi-hat and snare on 4.",
  ['Snare + floor-tom build', 'Sixteenths into the chorus', 'Chorus hits'],
  [bar(HH(), ROCK, dynamic='mf', label='Pre-chorus'),
   bar(['8 hh'] + ['8 s t3 ' + 'LRLRL'[i] for i in range(5)] + [f'16 s {h}' for h in 'RLRL'], ['4 k', '2. r'], label='Build fill'),
   bar(HH(crash=True), ROCK, label='Chorus'),
   bar(['4 cr', '4 cr s', '4 cr', '8 hh s', '8 hh'], ['4 k', '4 r', '4 k', '4 r'], label='Hits')])
song('Thriller', 'Michael Jackson', 'The build fill and the chorus hits', 'SPAd-4dzFu0', [
  (17, 'Intro', 'I', 'Pickup, hi-hat quarters, then hi-hat and kick'),
  (37, 'Band hits', 'I', 'Crash stabs, a snare fill, then the groove'),
  (49, 'Interlude', 'I', 'Groove; snare-tom fill'),
  (57, 'Verse', 'A', 'Groove; snare fill'),
  (74, 'Pre-chorus', 'B', 'Groove, then the build fill (bars 1–2)'),
  (90, 'Chorus', 'C', 'Crash, then the chorus hits (bars 3–4), twice'),
  (106, 'Interlude', 'I', 'Groove; snare-tom fill'),
  (114, 'Verse 2', 'A', 'Groove; snare fill'),
  (130, 'Pre-chorus', 'B', 'Build fill at the end'),
  (147, 'Chorus', 'C', 'Chorus hits, then a tom fill'),
  (165, 'Bridge', 'D', 'Crash eighths; build fill at the end'),
  (185, 'Verse 3', 'A', 'Groove; snare fill'),
  (201, 'Pre-chorus', 'B', 'Build fill at the end'),
  (217, 'Chorus', 'C', 'Chorus hits'),
  (232, 'Coda', '', 'Hits, tom fill and build'),
  (238, 'Last chorus', 'C', 'Groove; hits and a stop'),
  (262, 'Outro', 'O', '3 bars of groove + 1 bar of fill, repeated'),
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
  "A soft cross-stick groove (lay the stick across the snare and click the rim), then a stop: one crash on beat 1, six beats of silence, and two snare eighths on beat 4 of the last bar. Keep counting through the rests so you come back in on time.",
  ['Cross-stick', 'Counting through rests', 'Coming back in on time'],
  [bar(sx, kick8(0, 3, 4), dynamic='mp'), bar(sx, kick8(0, 3, 4)),
   bar(['4 cr', '4 r', '4 r', '4 r'], ['1 r'], label='Stop', dynamic='f'),
   bar(['4 r', '4 r', '4 r', '8 s R', '8 s L'], ['4 r', '4 r', '4 r', '4 r'], dynamic='mp')])

# 11 — Dance Monkey (full score: verse 1 bars 6–7, chorus bars 17 and 24)
four = kick8(0, 2, 4, 6)
xs = HH(snare=())
xs[2] += ' sx'; xs[6] += ' sx'
pattern('dance-monkey-stops', 'Dance Monkey · Stops & Chorus', 3, 'Pop', 98,
  "From Dance Monkey: the end of verse 1 is hi-hat eighths with a cross-stick on 2 and 4 and no kick, then a stop where the crash plays beat 1 and the band drops out. The chorus has four kicks per bar and no snare. It ends with a tom fill: hi-hat and kick through beat 3, then high, mid and floor tom on the 'and' of 3, 4 and the 'and' of 4.",
  ['Cross-stick verse', 'Stop and re-entry', 'Four-on-the-floor chorus', 'Tom fill'],
  [bar(xs, ['1 r'], dynamic='mp', label='Verse'),
   bar(['4 cr', '4 r', '4 r', '4 r'], ['1 r'], label='Stop', dynamic='mf'),
   bar(HH(snare=(), crash=True), four, label='Chorus'),
   bar(HH(snare=())[:5] + ['8 t1 R', '8 t2 L', '8 t3 R'], kick8(0, 2, 4), label='Tom fill')])
song('Dance Monkey', 'Tones And I', 'Verse, stop, and the chorus with its tom fill', 'EAmgEaQ3fCk', [
  (0, 'Intro', 'I', 'Rest (4 bars)'),
  (14, 'Verse', 'A', "Hi-hat on 1, the 'and' of 2 and 4; then cross-stick (bar 1) and two stops (bar 2)"),
  (33, 'Pre-chorus', 'A', 'Rock groove; silent last bar'),
  (53, 'Chorus', 'B', 'Four on the floor (bar 3); tom fill at the end (bar 4)'),
  (72, 'Verse 2', 'A', "Kick on 1 and the 'and' of 2, snare on 4; two stops"),
  (92, 'Pre-chorus', 'A', 'Rock groove; silent last bar'),
  (112, 'Chorus', 'B', 'Four on the floor, then the rock groove (16 bars) with tom fills'),
  (151, 'Bridge', 'I', 'Hi-hat on 2 and 4, then quarter-note kick and snare; silent last bar'),
  (170, 'Last chorus', 'B', 'Crash eighths with the backbeat; snare + floor tom hits to end'),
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
  "A new idea and a familiar one. The stab: crash and kick together with a rest after, so stop the cymbal with your hand to make it short. Here they come in pairs a dotted eighth apart, on the beat and on its 'a' (count \"1 e and a\"). The flam: a quiet grace note just before the main stroke, which sounds thicker than a single hit.",
  ['Short crash stabs', 'Stabs a dotted eighth apart', 'Flams', 'Sixteenth-to-tom fill'],
  [bar(['8 cr>', '16 r', '16 cr>', '4 r', '8 cr>', '16 r', '16 cr>', '4 r'],
       ['8 k', '16 r', '16 k', '4 r', '8 k', '16 r', '16 k', '4 r'], label='Stabs', dynamic='f'),
   bar(hats8(), four, dynamic='mf'), bar(hats8(), four),
   bar(['16 s R', '16 s L', '16 s R', '16 s L', '8 t1 R', '8 t2 L', '4 s>:fl R', '4 r'],
       ['4 k', '4 r', '4 k', '4 r'], label='Fill')])

# 15 — Eye of the Tiger (full score: intro bars 1–2, chorus bars 41–42)
stab34 = (['8 cr>', '16 r', '16 cr>', '8 r', '8 cr>'], ['8 k', '16 r', '16 k', '8 r', '8 k'])
pattern('eye-of-the-tiger-stabs', 'Eye of the Tiger · Stabs & Fill', 4, 'Rock', 109,
  "From Eye of the Tiger: the famous intro stabs (crash and kick on 1, then on 3, the 'a' of 3 and the 'and' of 4, each a dotted eighth apart, with short cymbals), the four-on-the-floor groove, and the fill that ends the chorus: snare, snare, rest, snare on beat 1, snare, high tom and mid tom on beat 2 into a flam on beat 3, then silence on beat 4.",
  ['Syncopated stabs', 'Four-on-the-floor groove', 'Flam ending'],
  [bar(['8 cr>', '8 r', '4 r'] + stab34[0], ['8 k', '8 r', '4 r'] + stab34[1], label='Intro', dynamic='f'),
   bar(['2 r'] + stab34[0], ['2 r'] + stab34[1]),
   bar(HH(), four, label='Chorus', dynamic='mf'),
   bar(['16 s R', '16 s L', '16 r', '16 s L', '16 s R', '16 t1 L', '8 t2 R', '4 s:fl R', '4 r'],
       ['4 k', '4 k', '4 k', '4 r'], label='Fill')])
song('Eye of the Tiger', 'Survivor', 'Intro stabs, the groove and the chorus-end fill', 'gpYDVEsuXio', [
  (10, 'Intro', 'I', 'Stabs: choked crash + kick (bars 1–2)'),
  (27, 'Intro groove', 'I', 'Four on the floor; two short fills'),
  (49, 'Verse', 'A', 'Groove (bar 3); snare-tom fill with open hi-hat'),
  (67, 'Pre-chorus', 'B', 'Groove; flam on 4'),
  (85, 'Chorus', 'C', 'Groove, ending with the fill and flam (bar 4)'),
  (102, 'Break', 'C', 'Kick and snare quarter notes'),
  (107, 'Verse 2', 'B', 'Groove; flam on 4'),
  (124, 'Chorus', 'C', 'Groove, fill and flam (bar 4)'),
  (142, 'Break', 'C', 'Kick and snare quarters, then groove'),
  (151, 'Verse 3', 'A', 'Groove; flam on 4'),
  (169, 'Last chorus', 'C', 'Groove; the fill without kick'),
  (193, 'Outro', 'O', 'Groove; kick-flam-kick figure, fade'),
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
  "Quarter-note triplets: three even notes across two beats. They feel like they're pulling against the beat. Count \"1 trip-let 2 trip-let\" and play on 1, \"let\", and the \"trip\" of 2. Keep the kick steady underneath. In bar 4 the triplets move to the mid and floor tom, hit together.",
  ['Quarter-note triplets', 'Three over two', 'Triplets on two toms at once'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK),
   bar([qt('s', 's', 's')] + hats8()[4:], ROCK, label='Triplets'),
   bar([qt('t2 t3', 't2 t3', 't2 t3'), '4 t2 t3 R', '4 s L'], ['4 k', '4 r', '4 k', '4 r'], label='Fill')])

# 19 — pushes
pattern('push-and-pull', 'Push & Pull', 4, 'Rock', 116,
  "A push: the crash comes an eighth note early on the 'and' of 4 and rings into the next bar, so beat 1 is left empty. It makes the band sound like it's leaning forward into the chorus.",
  ['Crash on the "and" of 4', 'Empty beat 1', 'Anticipation'],
  [bar(hats8(crash=True), ROCK, dynamic='mf'), bar(hats8(), ROCK),
   bar(hats8(over={7: '8 cr>'}), kick8(0, 4, 7), label='Push'),
   bar(['8 r'] + hats8()[1:], kick8(4))])

# 20 — Livin' On A Prayer (full score: verse bars 14 and 21, pre-chorus bar 37, chorus bar 38)
pattern('livin-on-a-prayer-triplets', "Livin' On A Prayer · Triplet Fill & Chorus", 4, 'Arena Rock', 122,
  "From Livin' On A Prayer: the verse groove and the bar that ends its phrase (kick on the 'and' of 3, a quarter-note open hi-hat with the snare on 4), the quarter-note triplet fill on the mid and floor tom together at the end of the pre-chorus with a flam on 4, and the chorus groove on a loose hi-hat with the kick on 1, the 'and' of 2 and 3.",
  ['Quarter-note triplet fill', 'Flam into the chorus', "Chorus kick on the 'and' of 2"],
  [bar(HH(crash=True), ROCK, dynamic='mf', label='Verse'),
   bar(HH()[:6] + ['4 ho s'], kick8(0, 4, 5)),
   bar([qt('t2 t3', 't2 t3', 't2 t3'), '4 t2 t3 L', '4 s:fl R'], ['1 r'], label='Pre-chorus fill'),
   bar(HH(cym='hf', crash=True), kick8(0, 3, 4), label='Chorus', dynamic='f')])
song("Livin' On A Prayer", 'Bon Jovi', 'Verse, pre-chorus triplet fill and flam, chorus groove', 'aMqfqDeUo0Q', [
  (0, 'Intro', '', 'Rests, then a snare fill'),
  (10, 'Intro groove', '', 'Loose hi-hat; crash every two bars; fill into the verse'),
  (33, 'Verse', '', 'Closed hi-hat groove (bar 1); open hi-hat on 4 to end the phrase (bar 2)'),
  (65, 'Pre-chorus', '', 'Loose hi-hat; triplet fill and flam at the end (bar 3)'),
  (80, 'Chorus', 'C', "Kick on the 'and' of 2 (bar 4)"),
  (96, 'Interlude', '', 'Closed hi-hat; snare pickup into verse 2'),
  (100, 'Verse 2', '', 'Closed hi-hat groove'),
  (131, 'Pre-chorus', '', 'Triplet fill and flam at the end'),
  (147, 'Chorus', 'C', "Kick on the 'and' of 2"),
  (162, 'Hits', '', 'Crash hits with a push, then a tom pickup'),
  (166, 'Guitar solo', 'I', "Crash pushes on the 'and' of 2; build fill at the end"),
  (184, 'Pre-chorus', '', 'Three bars, then a 3/4 bar of triplets'),
  (191, 'Last chorus', 'C', 'Crash every two bars to the end'),
])

# The songs' drills are now written by the songs' lessons scripts as real passages
# of their full scores (tools/<slug>-lessons.py), and the Eye of the Tiger drill was
# dropped for its lessons; this script keeps their definitions only so the other
# patterns keep their numbers.
SONG_LESSONS = {'levitating-build-up', 'get-lucky-pickup', 'thriller-chorus-hits', 'dance-monkey-stops',
                'eye-of-the-tiger-stabs', 'livin-on-a-prayer-triplets'}

if __name__ == '__main__':
    for i, p in enumerate(bp.P, 1):
        if p['slug'] in SONG_LESSONS: continue
        name = f's{i:02d}-{p["slug"]}.json'
        with open(os.path.join(bp.ROOT, 'patterns', name), 'w') as f: f.write(bp.dump(p['json']))
        print(name)
