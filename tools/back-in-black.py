#!/usr/bin/env python3.13
"""Builds patterns/s53h-back-in-black-full.json, Back in Black by AC/DC, from the
score video.

Source: https://www.youtube.com/watch?v=G1itO-tQOco (95 bars, a drum cover played
over the recording with a scrolling score strip and a cursor under the drummer).
The video's bar 1 is a bar of silence before the recording starts, so our bar 1
is the video's bar 2, the four hi-hat clicks that open the song: our bar =
video bar - 1. The score ends with the video's bar 95.

Reading of the video's notation: x on the top line = closed hi-hat, x with an "o"
above = open hi-hat, circled x = crash, a small slashed note before a snare =
flam, notes in the second space = floor tom.

The band plays without a click and drifts between 92 and 97 BPM, so the sync
lists `points`, the downbeats timed from the score cursor every four bars.

    python3.13 tools/back-in-black.py && node tools/validate-patterns.mjs
"""
import bisect, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bar(hands, feet):
    return {'hands': hands, 'feet': feet}


def hats(first='hh'):
    return [f'8 {first}', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh']


K13 = ['4 k', '4 r', '4 k', '4 r']
K_PUSH = ['4 k', '8 r', '8 k', '4 k', '8 r', '8 k']   # 1, the 'and' of 2, 3, the 'and' of 4

COUNT = bar(['4 hh', '4 hh', '4 hh', '4 hh'], ['1 r'])      # the four hi-hat clicks
G = bar(hats(), K13)                                       # 8th hi-hat, kick 1 & 3, snare 2 & 4
CR = bar(hats('cr'), K13)                                  # the same with a crash on 1

# The riff's answer at the end of each four bars: snare on 2, the band's stabs on the
# 'e' of 2, on 3 and on the 'a' of 3 (hi-hat or crash with the kick), snares in between,
# then two or three snares on beat 4.
RIFF_FEET = ['4 k', '16 r', '8. k', '8. k', '16 k', '4 r']
RIFF_O = bar(['8 hh', '8 hh', '16 s', '8 ho', '16 s', '8 ho', '16 s', '16 ho', '16 r', '16 s', '8 s'],
             RIFF_FEET)
RIFF_CR = bar(['8 hh', '8 hh', '16 s', '8 cr', '16 s', '8 cr', '16 s', '16 cr', '16 r', '16 s', '16 s', '16 s'],
              RIFF_FEET)

# End of each verse: an extra kick on the 'and' of 3 and 4, then the stab bar: crash and
# kick on 1, the 'a' of 1 and the 'and' of 2, open hi-hat on 3, flam on 4.
CR_KICK = bar(hats('cr'), ['4 k', '4 r', '8 k', '8 k', '8 r', '8 k'])
STAB = bar(['8. cr', '16 cr', '8 r', '8 cr', '4 ho', '4 s:fl'], ['8. k', '16 k', '8 r', '8 k', '2 r'])

# Chorus: every fourth bar pushes with the band, crashes on the 'and' of 2, 3 and the 'and' of 4.
PUSH = bar(['8 hh', '8 hh', '8 hh s', '8 cr', '8 cr', '8 hh', '8 hh s', '8 cr'], K_PUSH)
G_K4 = bar(hats(), ['4 k', '4 r', '4 k', '8 r', '8 k'])
CR13 = bar(['8 cr', '8 hh', '8 hh s', '8 hh', '8 cr', '8 hh', '8 hh s', '8 hh'], K_PUSH)

# Break at the end of the chorus: two bars of stabs with the band.
BREAK1 = bar(['8 cr', '8 hh', '8 hh s', '8 hh', '8. cr', '16 cr', '8 r', '8 cr'],
             ['4 k', '8 r', '8 k', '8. k', '16 k', '8 r', '8 k'])
BREAK2 = bar(['8 s:fl', '8 cr', '16 r', '8. cr', '8 cr', '8 hh', '8 hh s', '8 hh'],
             ['8 r', '8 k', '16 r', '8. k', '4 k', '4 r'])

# Verse 3 ends with two flams on 4 and the 'and' of 4.
FLAM_FILL = bar(['8 cr', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 s:fl', '8 s:fl'],
                ['4 k', '4 r', '8 k', '8 k', '4 r'])

# Before the solo: a stop (crash, then quarter-note hi-hats and a flam on the 'and' of 4),
# then the riff's answer with crashes.
STOP = bar(['4 cr', '4 hh', '4 hh', '8 hh', '8 s:fl'], ['4 k', '2. r'])
RIFF_CR2 = bar(['4 cr', '8. hh', '16 s', '8 cr', '16 s', '16 cr', '16 r', '16 s', '8 cr'],
               ['4 k', '4 r', '8. k', '16 k', '8 r', '8 k'])

# Solo: kick on every beat and the 'and' of 4, crashes on 1, 2, 3 and the 'and' of 4.
SOLO = bar(['8 cr', '8 hh', '8 cr s', '8 hh', '8 cr', '8 hh', '8 hh s', '8 cr'],
           ['4 k', '4 k', '4 k', '8 k', '8 k'])
SOLO_FILL = bar(['8 cr', '8 hh', '8 hh s', '8 hh', '8 hh s', '16 s', '16 s', '16 s', '16 s', '16 t3', '16 t3'],
                ['4 k', '4 k', '4 k', '4 r'])

# After the solo: snares on 4 and its 'and', the stab bar with two flams, a stop and a flam fill.
CR_SNARES = bar(['8 cr', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh s'],
                ['4 k', '4 r', '8 k', '8 k', '4 r'])
STAB_FLAMS = bar(['8. cr', '16 cr', '8 r', '8 cr', '4 s:fl', '4 s:fl'], ['8. k', '16 k', '8 r', '8 k', '2 r'])
STOP2 = bar(['4 cr', '4 hh', '4 hh', '4 hh'], ['4 k', '2. r'])
FILL84 = bar(['4 hh', '4 hh', '8. s:fl', '16 s', '4 s'], ['2. r', '8 r', '8 k'])

SECTIONS = [
    ('Hi-hat count', [COUNT]),
    ('Intro', [CR, G, G, RIFF_O] * 3 + [CR, G, G, RIFF_CR]),
    ('Verse 1', [CR] * 6 + [CR_KICK, STAB]),
    ('Riff', [CR, G, G, RIFF_O, CR, G, G, RIFF_CR]),
    ('Verse 2', [CR] * 6 + [CR_KICK, STAB]),
    ('Chorus', [CR, G, CR, PUSH] * 3 + [CR, G_K4, CR13]),
    ('Break', [BREAK1, BREAK2]),
    ('Verse 3', [G, CR, CR, CR, CR, FLAM_FILL, STAB]),
    ('Stop', [STOP, RIFF_CR2]),
    ('Solo', [SOLO] * 5 + [SOLO_FILL]),
    ('After the solo', [CR] * 6 + [CR_SNARES, STAB_FLAMS, STOP2, FILL84]),
    ('Last chorus', [CR, G, CR, PUSH] * 2 + [CR, G, CR]),
]

measures = []
starts = {}
for label, bars in SECTIONS:
    starts[label] = len(measures) + 1
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
measures[1]['dynamic'] = 'f'
assert len(measures) == 94, len(measures)

# Our bar 1 = video bar 2. Straight fit (tools/fit-sync.py --first 2) and the
# downbeats it printed every four bars.
START, BPM = 5.14, 94.13
POINTS = [[1, 3.909], [5, 14.456], [9, 25.031], [13, 35.644], [17, 46.116], [21, 56.325],
          [25, 66.441], [29, 76.65], [33, 87.094], [37, 97.434], [41, 107.475], [45, 117.591],
          [49, 127.903], [53, 138.244], [57, 148.491], [61, 158.494], [65, 168.506], [69, 178.584],
          [73, 188.597], [77, 198.441], [81, 208.481], [85, 218.719], [89, 229.097], [93, 239.578],
          [94, 242.184]]


def at(n):
    """Time of our bar n, interpolated between the points."""
    xs = [b for b, _ in POINTS]
    i = max(1, min(len(POINTS) - 1, bisect.bisect_right(xs, n)))
    (b0, t0), (b1, t1) = POINTS[i - 1], POINTS[i]
    return round(t0 + (n - b0) * (t1 - t0) / (b1 - b0))


S = starts
score = {
    'format': 1,
    'id': 'back-in-black-full',
    'title': 'Back in Black · Full Score',
    'difficulty': 4,
    'style': 'Rock',
    'description': ("The whole of Back in Black, from the four hi-hat clicks to the last chorus: an "
                    "eighth-note rock groove with the kick on 1 and 3, a crash at the top of every bar "
                    "in the verses, and the riff's answer every four bars, where the drums play the "
                    "band's stabs on the 'e' of 2, on 3 and on the 'a' of 3. The chorus pushes with "
                    "crashes on the 'and' of 2 and 4, and there are stops, flams and a solo with the "
                    "kick on every beat. Practise the Back in Black lessons before this one."),
    'focus': ['Playing the band\'s stabs', 'Pushed crashes', 'Whole-song form'],
    'tempo': {'bpm': 94, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Back in Black', 'artist': 'AC/DC', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=G1itO-tQOco',
        'map': [
            {'t': at(S['Hi-hat count']), 'section': 'Intro', 'play': 'Four hi-hat clicks'},
            {'t': at(S['Intro']), 'section': 'Intro', 'play': 'Groove with the riff; its answer every four bars (open hi-hats, then crashes)'},
            {'t': at(S['Verse 1']), 'section': 'Verse 1', 'mark': 'A', 'play': 'Crash on every bar; stab bar with a flam (bar 25)'},
            {'t': at(S['Riff']), 'section': 'Riff', 'play': 'The riff and its answer twice'},
            {'t': at(S['Verse 2']), 'section': 'Verse 2', 'mark': 'A', 'play': 'Crash on every bar; stab bar (bar 41)'},
            {'t': at(S['Chorus']), 'section': 'Chorus', 'mark': 'C', 'play': 'Pushed crashes on the \'and\' of 2 and 4 every fourth bar'},
            {'t': at(S['Break']), 'section': 'Break', 'play': 'Two bars of stabs with the band'},
            {'t': at(S['Verse 3']), 'section': 'Verse 3', 'mark': 'A', 'play': 'Crashes, two flams on 4, stab bar'},
            {'t': at(S['Stop']), 'section': 'Stop', 'play': 'Crash and quarter-note hi-hats, then the riff\'s answer'},
            {'t': at(S['Solo']), 'section': 'Solo', 'mark': 'S', 'play': 'Kick on every beat, crashes on 1, 2, 3 and the \'and\' of 4; snare and floor tom fill'},
            {'t': at(S['After the solo']), 'section': 'After the solo', 'mark': 'A', 'play': 'Crash on every bar, stabs with flams, a stop and a flam fill'},
            {'t': at(S['Last chorus']), 'section': 'Last chorus', 'mark': 'C', 'play': 'Pushed crashes every fourth bar to the end'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'points': POINTS, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's53h-back-in-black-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars', {k: v for k, v in starts.items()})
