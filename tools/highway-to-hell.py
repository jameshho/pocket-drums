#!/usr/bin/env python3.13
"""Builds patterns/s58h-highway-to-hell-full.json, Highway to Hell by AC/DC, from the
score video.

Source: https://www.youtube.com/watch?v=AJQuqSujhB0 (88 video bars, a drum cover
played over the recording with a scrolling score strip and a cursor). The video's
bar 1 is the title card; its bars 2-5 are rests while the guitar plays the riff
alone, so our bar 1 is the video's bar 6, where the drums come in (the score
prints 5 there): our bar = video bar - 5. The video's bar 88 is a bar of rest
after the last hits and is left out, so the score ends with the video's bar 87.

Reading of the video's notation: x on the top line = closed hi-hat, x with an "o"
above = open hi-hat, circled x = crash, a small slashed note before a snare =
flam, a note in the top space = high tom.

The fit drifts up to 0.31 s from a straight line, so the sync lists `points`,
the downbeats timed from the score cursor every four bars.

    python3.13 tools/highway-to-hell.py && node tools/validate-patterns.mjs
"""
import bisect, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bar(hands, feet, **kw):
    return {'hands': hands, 'feet': feet, **kw}


HATS = ['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh']
K13 = ['4 k', '4 r', '4 k', '4 r']
K13_4 = ['4 k', '4 r', '4 k', '8 r', '8 k']        # 1, 3 and the 'and' of 4

G = bar(HATS, K13)            # eighth hi-hat, kick 1 and 3, snare 2 and 4
GK = bar(HATS, K13_4)         # the same with a kick on the 'and' of 4

# The build into the chorus: snare and kick together on every eighth, getting louder,
# crash on 1 of the first bar, a flam on 4 of the second.
BUILD1 = bar(['4 cr s', '8 s', '8 s', '8 s', '8 s', '8 s', '8 s'],
             ['4 k', '8 k', '8 k', '8 k', '8 k', '8 k', '8 k'],
             hairpins=[{'type': '<', 'from': 0, 'to': 6, 'voice': 'hands'}])
BUILD2 = bar(['8 s', '8 s', '8 s', '8 s', '8 s', '8 s', '4 s:fl'],
             ['8 k', '8 k', '8 k', '8 k', '8 k', '8 k', '4 r'],
             hairpins=[{'type': '<', 'from': 0, 'to': 6, 'voice': 'hands'}])

# Chorus, two bars at a time: crash on 1 and open hi-hat eighths, then the "highway to
# hell" hits: open hi-hat for two beats, crash and kick on 3, crash and snare on 4.
CH1 = bar(['4 cr', '8 ho s', '8 ho', '8 ho', '8 ho', '8 ho s', '8 ho'], K13)
CH2 = bar(['8 ho', '8 ho', '8 ho s', '8 ho', '4 cr', '4 cr s'], ['4 k', '4 r', '4 k', '4 r'])
# The last bar before a stop pushes: crash and kick on the 'and' of 4.
PUSH = bar(['4 cr', '8 ho s', '8 ho', '8 ho', '8 ho', '8 hh s', '8 cr'], K13_4)
PUSH_O = bar(['4 cr', '8 ho s', '8 ho', '8 ho', '8 ho', '8 ho s', '8 cr'], K13_4)

# Stops: the pushed crash rings over beat 1, then hi-hat quarters on 2, 3 and 4.
STOP = bar(['4 r', '4 hh', '4 hh', '4 hh'], ['1 r'])
# The fill out of the first stop: hi-hat quarters, a flam on the 'and' of 3, high tom on 4,
# and another push on the 'and' of 4.
STOP_FILL = bar(['4 hh', '4 hh', '8 hh', '8 s:fl', '8 t1', '8 cr'], ['2. r', '8 r', '8 k'])
# The bar after that push: rest on 1, then the groove.
IN = bar(['4 r', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh'], ['2 r', '4 k', '8 r', '8 k'])

# Bridge: hits with the band, crash and snare together, kicks between.
HITS1 = bar(['8 cr s', '8 r', '8 r', '8 cr s', '4 r', '4 cr s'],
            ['8 r', '8 k', '8 k', '8 r', '8 k', '8 k', '4 r'])
HITS2 = bar(['8 cr s', '8 r', '8 r', '8 cr s', '4 r', '8 cr s', '8 r'],
            ['8 r', '8 k', '8 k', '8 r', '8 k', '8 k', '8 r', '8 k'])
HITS3 = bar(['8 r', '8 cr s', '4 r', '8 s:fl', '8 r', '4 s:fl'],
            ['8 k', '8 r', '8 k', '8 k', '8 r', '8 k', '4 r'])

# Last chorus: a flam on the 'and' of 4, then a break with crash and kick on 3 and 4 only.
CH_FLAM = bar(['4 cr', '8 ho s', '8 ho', '8 ho', '8 ho', '8 ho s', '8 s:fl'], K13)
BREAK = bar(['2 r', '4 cr', '4 cr'], ['2 r', '4 k', '4 k'])
# Ending: crash on 1, a flam on 3, crash and kick on 4 and its 'and'.
END = bar(['4 cr', '8 ho s', '8 ho', '4 s:fl', '8 cr', '8 cr'], ['4 k', '4 r', '4 r', '8 k', '8 k'])

SECTIONS = [
    ('Intro', [G, G, GK, GK]),
    ('Verse 1', [GK] * 14 + [G]),
    ('Build', [BUILD1, BUILD2]),
    ('Chorus', [CH1, CH2, CH1, CH2, CH1, CH2, PUSH]),
    ('Stop', [STOP, STOP_FILL]),
    ('Verse 2', [IN] + [GK] * 13 + [G]),
    ('Build 2', [BUILD1, BUILD2]),
    ('Chorus 2', [CH1, CH2, CH1, CH2, CH1, CH2, PUSH_O]),
    ('Stop 2', [STOP]),
    ('Bridge', [HITS1, STOP, HITS2, HITS3]),
    ('Solo', [CH1, CH2] * 4),
    ('Last chorus', [CH1, CH2, CH1, CH2, CH1, CH2, CH_FLAM]),
    ('Break', [BREAK]),
    ('Outro', [CH1, CH2, CH1, CH2, CH1, CH2, END]),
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
measures[0]['dynamic'] = 'f'
assert len(measures) == 82, len(measures)

# Our bar 1 = video bar 6. Straight fit (tools/fit-sync.py --first 6 --to 87) and the
# downbeats it printed every four bars.
START, BPM = 19.05, 115.99
POINTS = [[1, 18.759], [5, 27.262], [9, 35.541], [13, 43.912], [17, 52.256], [21, 60.497],
          [25, 68.709], [29, 76.847], [33, 85.322], [37, 93.628], [41, 101.972], [45, 110.213],
          [49, 118.491], [53, 126.769], [57, 135.009], [61, 143.278], [65, 151.491], [69, 159.731],
          [73, 167.944], [77, 176.109], [81, 184.359], [82, 186.422]]


def at(n):
    """Time of our bar n, interpolated between the points."""
    xs = [b for b, _ in POINTS]
    i = max(1, min(len(POINTS) - 1, bisect.bisect_right(xs, n)))
    (b0, t0), (b1, t1) = POINTS[i - 1], POINTS[i]
    return round(t0 + (n - b0) * (t1 - t0) / (b1 - b0))


S = starts
MAP = [
    ('Intro', 'Intro', 'Groove under the riff; kick on the \'and\' of 4 from bar 3'),
    ('Verse 1', 'Verse 1', 'Groove with the kick on 1, 3 and the \'and\' of 4'),
    ('Build', 'Build', 'Snare and kick on every eighth, getting louder; flam on 4'),
    ('Chorus', 'Chorus', 'Open hi-hats; crash hits on 3 and 4 every second bar; push on the \'and\' of 4 (bar 28)'),
    ('Stop', 'Stop', 'Hi-hat quarters, then a flam, a tom and another push'),
    ('Verse 2', 'Verse 2', 'Rest on 1, then the verse groove'),
    ('Build 2', 'Build', 'Snare and kick on every eighth; flam on 4'),
    ('Chorus 2', 'Chorus 2', 'Crash hits on 3 and 4; push on the \'and\' of 4 (bar 54)'),
    ('Stop 2', 'Stop', 'Hi-hat quarters'),
    ('Bridge', 'Bridge', 'Crash and snare hits with kicks between, a stop, flams'),
    ('Solo', 'Solo', 'The chorus groove under the guitar solo'),
    ('Last chorus', 'Last chorus', 'Crash hits on 3 and 4; flam on the \'and\' of 4 (bar 74)'),
    ('Break', 'Break', 'Rest for two beats, crash and kick on 3 and 4'),
    ('Outro', 'Outro', 'Chorus groove to the end: flam on 3, crash and kick on 4 and its \'and\''),
]

score = {
    'format': 1,
    'id': 'highway-to-hell-full',
    'title': 'Highway to Hell · Full Score',
    'difficulty': 3,
    'style': 'Rock',
    'description': ("The whole of Highway to Hell, from where the drums come in under the riff to the last "
                    "hits: an eighth-note rock groove with the kick on 1, 3 and the 'and' of 4 in the verses, "
                    "a build of snare and kick on every eighth, and a chorus on open hi-hats where every "
                    "second bar hits crashes on 3 and 4 with the band. Pushed crashes on the 'and' of 4 lead "
                    "into stops, and the bridge is all hits. Practise the Highway to Hell lessons before this one."),
    'focus': ['Crash hits with the band', 'Pushes into stops', 'Whole-song form'],
    'tempo': {'bpm': 116, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Highway to Hell', 'artist': 'AC/DC', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=AJQuqSujhB0',
        'map': [{'t': at(S[k]), 'section': s, 'play': p} for k, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'points': POINTS, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's58h-highway-to-hell-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars', {k: v for k, v in starts.items()})
