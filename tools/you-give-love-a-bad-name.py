#!/usr/bin/env python3.13
"""Full You Give Love a Bad Name score, transcribed from the video's on-screen score.

Score source: https://www.youtube.com/watch?v=xX1Z6K5tlDY (111 bars). The video's
bars 1-3 are rests under the a cappella opening, so our bar 1 is the video's bar 4,
where the drums come in, and our bar n is the video's bar n + 3: 108 bars, to the
final hit. Writes patterns/s65j-you-give-love-a-bad-name-full.json; then run
tools/you-give-love-a-bad-name-lessons.py for the lessons.

Reading of the video's notation: x above the top line = hi-hat, with a 0 above it
= open hi-hat; circled x = crash; filled triangle = ride bell (the drummer plays it
on the bell of the ride); grace note before a snare = flam; 4th line = mid tom,
2nd space = floor tom. Video bar 43 (our bar 40) is a 2/4 bar.

Each bar is given as 16th-note slots (0-15): {slot: "instruments"} for the hands
and a list of slots for the kick.

Sync: tools/score-capture.js timed the score cursor's downbeat for video bars 2-111
(.captures/you-give-love-a-bad-name/downbeats.json). tools/fit-sync.py counts four
beats in every bar, so the line was fitted here with the 2/4 bar counted as two
beats: our bar 1 at 6.363 s, 122.71 BPM, rms 0.050 s, max 0.19 s (one cursor
reading). The tempo is steady, so there are no `points`.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

DUR = {16: '1', 8: '2', 4: '4', 2: '8', 1: '16'}


def voice(onsets, length):
    """Notes last to the next note, up to a quarter; rests fill what is left."""
    out, pos, slots = [], 0, sorted(onsets)
    if not slots:
        return [f'{DUR[length]} r']
    while pos < length:
        tok = onsets.get(pos, 'r')
        end = min([s for s in slots if s > pos] + [length])
        size = next(c for c in (4, 2, 1) if pos % c == 0 and pos + c <= end)
        out.append(f'{DUR[size]} {tok}')
        pos += size
    return out


def bar(hands, kicks=(), length=16, **extra):
    return dict(extra, hands=voice(hands, length), feet=voice({s: 'k' for s in kicks}, length))


TT = 't2 t3'          # mid and floor tom together
ST = 's t3'           # snare and floor tom together

# ---- the riff (intro, choruses, solo): ride bell on every beat ----
def R(one='rb', push=False, s3=False, kicks=(0, 8, 14), four='rb s', last=None):
    """push: crash on the 'and' of 2. s3: snare on 3 as well. last: crash on the 'and' of 4."""
    h = {0: one, 4: 'rb s', 8: 'rb s' if s3 else 'rb', 12: four}
    if push:
        h[6] = 'cr'
    if last:
        h[14] = last
    return bar(h, kicks)

R1 = R('cr', kicks=(0, 6, 14))                  # crash on 1
R1P = R('cr', push=True, kicks=(0, 6, 14))      # crash on 1 and pushed onto the 'and' of 2
R2 = R()                                        # the answer bar
R2K = R(kicks=(0, 10, 14))                      # kick on the 'and' of 3 instead of 3
R2S = R(s3=True, kicks=(0, 10, 14))             # with the snare on 3
R2C = R(s3=True, kicks=(0, 10, 14), last='cr')  # ... and a crash on the 'and' of 4
R2D = R(kicks=(0, 8, 10))                       # kicks on 3 and its 'and'
FLAMS = bar({0: 'rb', 4: 'rb s', 8: 's:fl', 12: 's:fl'}, (0, 10, 14))
FLAMS_C = bar({0: 'rb', 4: 'rb s', 8: 's:fl', 12: 's:fl', 14: 'cr'}, (0, 10, 14))

PICKUP = bar({0: 'hh', 4: 'hh', 8: 'hh', 12: 's:fl'}, (10, 11))
STOP = bar({0: 'cr', 4: 'rb s', 6: 'cr', 12: 'ho s'}, (0, 6))
OPEN_PICKUP = bar({0: 'ho', 4: 'ho s', 8: 'ho', 12: 'ho s', 14: 's'}, (2, 10, 11))

# ---- verses: hi-hat eighths ----
def hats(over=None, skip=()):
    h = {s: 'hh s' if s in (4, 12) else 'hh' for s in range(0, 16, 2) if s not in skip}
    h.update(over or {})
    return h

V1 = bar(hats({0: 'cr'}, skip=(2,)), (0, 8))
V = bar(hats(), (0, 8))
VO = bar(hats({12: 'ho s'}, skip=(14,)), (0, 8, 10))              # open hi-hat on 4
VOO = bar(hats({10: 'ho', 12: 'ho s'}, skip=(14,)), (0, 8, 10))   # ... from the 'and' of 3
TOMS = bar({0: 'hh', 2: 'ho', 4: 's', 8: 's:fl', 12: 't2', 14: 't3'}, (2, 10))
SNARES = bar({0: 'hh', 2: 'hh', 4: 'hh s', 6: 'hh', 8: 'ho', 10: 's', 12: 's', 14: 's'}, (0, 8))
FLAM_HIT = bar({0: 's:fl', 8: 's:fl', 12: 'cr s'}, (2, 4, 10))

# ---- pre-chorus: open hi-hat on every beat ----
def P(one='ho', kicks=(0, 6, 8)):
    return bar({0: one, 4: 'ho s', 8: 'ho', 12: 'ho s'}, kicks)

P1 = P('cr')
P_HITS = bar({0: 'ho', 4: 'ho s', 8: 'ho', 10: 'cr s', 12: 'cr s'}, (0, 8))
P3 = P(kicks=(0, 8, 10))
P3C = P('cr', kicks=(0, 8, 10))
ROLL = bar({0: 's', 1: 's', 2: 's', 3: 's', 4: 's', 6: 's', 8: 's', 10: 's', 12: 's', 14: 's'})

# ---- break after chorus 1: open hi-hat on the 'and', snare + floor tom on the beat ----
BREAK = [
    bar({0: 'cr', 4: 'rb s', 6: 'cr', 10: 'ho', 12: ST}, (0, 6)),
    bar({2: 'ho', 4: ST, 10: 'ho', 12: ST}),
    bar({4: ST}, length=8, timeSignature='2/4'),
]

# ---- hits after chorus 2 ----
HITS = [
    R('cr', push=True, kicks=(0, 6)),
    bar({0: 'rb', 4: 's', 6: 's', 12: ST}, (2, 3, 10, 11)),
]

# ---- guitar solo ending: toms getting louder ----
SOLO_END = [
    R1,
    R2D,
    bar({0: 'cr', 4: 'rb s', 6: 'cr', 8: 'rb', 12: 'rb s', 14: 't3', 15: 't3'}, (0, 6, 10)),
    dict(bar({0: 'cr', **{s: TT for s in range(4, 16, 2)}}, (0, 4, 8, 12)),
         hairpins=[{'type': '<', 'from': 1, 'to': 6, 'voice': 'hands'}]),
    dict(bar({s: TT for s in range(0, 16, 2)}, (0, 4, 8, 12)),
         hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}]),
]

# ---- breakdown chorus: toms on 2 and 4, then open hi-hat and a snare fill ----
TOMS24 = {4: TT, 12: TT}
BREAKDOWN = [
    bar(TOMS24, (0,)),
    bar(TOMS24),
    bar(TOMS24),
    bar({4: TT, 12: 'cr s'}, (10, 11)),
    P('cr', kicks=(0, 10, 14)),
    P(kicks=(0, 10, 14)),
    P(kicks=(0, 10)),
    bar({s: 'cr' if s in (4, 10) else 's' for s in (0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 13, 14, 15)}, (4, 10)),
]

ROLL_16 = bar({0: 'rb', 4: 'rb s', **{s: 's' for s in range(8, 16)}}, (0,))
CR24 = bar({0: 'rb', 4: 'cr s', 8: 'rb', 12: 'cr s'}, (0, 8, 10))
OUTRO = [bar({0: 'cr', 4: 'cr s', 8: 'rb', 12: 'cr s'}, (0, 6, 10, 14)), CR24, CR24, CR24,
         bar({0: 'cr'}, (0,))]

# (first video bar, label, bars, what to play)
SECTIONS = [
    (4,   'Intro',          [PICKUP], 'Pickup: hi-hat quarters, two sixteenth kicks, a flam'),
    (5,   'Intro riff',     [R1P, R2, R1P, FLAMS, R1, R2, STOP, OPEN_PICKUP],
     "Ride bell on every beat, crash pushed onto the 'and' of 2, flams (bar 5), stop (bar 8)"),
    (13,  'Verse 1',        [V1, VO, V, TOMS, V1, VO, V, VO, V, VO, V, SNARES],
     'Hi-hat eighths; open hi-hat on 4 every other bar; tom fill (bar 13)'),
    (25,  'Pre-chorus',     [P1, P_HITS, V1, VO, P1, P(), P(), ROLL],
     'Open hi-hat quarters, crash + snare hits (bar 23), snare fill (bar 29)'),
    (33,  'Chorus',         [R1, R2, R1P, FLAMS, R1, R2, R1P, R2K], 'The riff on the ride bell'),
    (41,  'Break',          BREAK, "Snare + floor tom on the beat, open hi-hat on the 'and'; one 2/4 bar (bar 40)"),
    (44,  'Verse 2',        [V1, VO, V, FLAM_HIT, V1, VO, V, VOO, V, VO, V, SNARES],
     'Hi-hat eighths; flam fill with a crash on 4 (bar 44)'),
    (56,  'Pre-chorus',     [P1, P_HITS, V1, VO, P1, P3, P3C, ROLL], 'Open hi-hat quarters, snare fill (bar 60)'),
    (64,  'Chorus',         [R1, R2, R1P, R2S, R1, R2, R1P, R2K], 'The riff on the ride bell'),
    (72,  'Hits',           HITS, 'Sixteenth kicks, snare eighths, snare + floor tom on 4'),
    (74,  'Guitar solo',    [R1P, R2, R1P, R2C] + SOLO_END, 'The riff; then toms in eighths getting louder (bars 78-79)'),
    (83,  'Breakdown',      BREAKDOWN, 'Toms on 2 and 4, then open hi-hat; sixteenth-note snare fill with crashes (bar 87)'),
    (91,  'Last chorus',    [R1, R2, R1, R2S, R1, R2D, R1P, ROLL_16, R1P, R2S, R1, R2C, R1, R2S, R1, FLAMS_C],
     'The riff; snare sixteenths (bar 95), flams (bar 103)'),
    (107, 'Outro',          OUTRO, 'Crash + snare on 2 and 4, then the last hit'),
]

FIRST = 4                        # the video bar that is our bar 1
START, BPM = 6.363, 122.71


def at(n):
    """Seconds into the video where our bar n starts (bar 40 has two beats)."""
    return round(START + ((n - 1) * 4 - (2 if n > 40 else 0)) * 60 / BPM)


measures, song_map = [], []
for first, label, bars, play in SECTIONS:
    assert first == len(measures) + FIRST, (label, first, len(measures) + FIRST)
    song_map.append({'t': at(len(measures) + 1), 'section': label, 'play': play})
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert measures[39]['timeSignature'] == '2/4'
measures[40]['timeSignature'] = '4/4'
assert len(measures) == 108, len(measures)

score = {
    'format': 1,
    'id': 'you-give-love-a-bad-name-full',
    'title': 'You Give Love a Bad Name · Full Score',
    'difficulty': 5,
    'style': 'Arena Rock',
    'description': ("The whole of You Give Love a Bad Name from where the drums come in: the riff on the ride bell "
                    "with a crash pushed onto the 'and' of 2, hi-hat verses that open on 4, the open hi-hat "
                    "pre-chorus, a break with a 2/4 bar, a tom build that gets louder, the breakdown on the toms and "
                    "the last chorus. Practise the You Give Love a Bad Name lessons before this one."),
    'focus': ['Whole-song form', "Crash pushes on the 'and' of 2", 'Counting a 2/4 bar'],
    'tempo': {'bpm': 123, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'You Give Love a Bad Name', 'artist': 'Bon Jovi', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=xX1Z6K5tlDY',
        'map': song_map,
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's65j-you-give-love-a-bad-name-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
