#!/usr/bin/env python3.13
"""Full Thriller score, transcribed from the video's score.

Source: https://www.youtube.com/watch?v=SPAd-4dzFu0 (118.4 BPM, 161 bars).
The drums come in at 0:16.8 with a pickup figure; the score runs from there.
The video repeats verse 1 to chorus 1 (bars 17-44, second time 45-71) and
jumps to a coda after the third chorus; both are written out here.
The video fades out at the start of the 11th outro pass, so the score
stops after the 10th (bar 161).
Writes patterns/s08f-thriller-full.json; then run tools/thriller-lessons.py
for the lessons. The chorus-hits lesson (s08, the old drill) is written there too.

Reading of the video's notation: x above the staff = closed hi-hat, x on the
ledger line = crash (circled x = crash on a new phrase), stacked snare and
floor-tom heads = both together. The outro's "Fills" bars (slashes, play your
own fill) are filled in here with fills from the song itself.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FEET = ['4 k', '4 r', '4 k', '4 r']  # kick on 1 and 3


def groove(first='hh', cym='hh', snare=True):
    """Eighth notes on the cymbal, kick 1 and 3, snare 2 and 4 (none in the intro)."""
    s = ' s' if snare else ''
    hands = [f'8 {first}', f'8 {cym}', f'8 {cym}{s}', f'8 {cym}',
             f'8 {cym}', f'8 {cym}', f'8 {cym}{s}', f'8 {cym}']
    return dict(hands=hands, feet=list(FEET))

G = lambda: groove()
GC = lambda: groove('cr')                   # crash on 1
D = lambda first='cr': groove(first, 'cr')  # bridge: crash eighths
HALF = ['8 hh', '8 hh', '8 hh s', '8 hh']   # beats 1-2 of the groove


def fill(beats34):
    return dict(hands=HALF + beats34, feet=list(FEET))

# ---- intro ----
PICKUP = dict(hands=['16 s t3', '8 r', '16 r', '4 hh', '4 hh', '4 hh'],      # snare + floor tom, kick 'e' and 'a'
              feet=['16 r', '8 k', '16 k', '4 r', '4 k', '4 r'])
HH_QUARTERS = dict(hands=['4 hh'] * 4, feet=list(FEET))
INTRO = lambda: groove(snare=False)
STAB = dict(hands=['8. cr', '16 cr', '4 r', '2 r'], feet=['8. k', '16 k', '4 r', '2 r'])
STAB_FILL = dict(hands=['4 cr', '4 cr', '8 cr', '16 s', '16 s', '8 s', '16 s', '16 s'],
                 feet=['4 k', '4 k', '8 k', '8 r', '4 r'])

# ---- fills ----
FILL_A = fill(['8 hh', '16 s', '16 s', '8 s', '8 t1'])   # snare 16ths on 3, high tom on the 'and' of 4
FILL_B = fill(['8 hh', '8 s', '16 s', '16 s', '8 t1'])   # snare on the 'and' of 3, 16ths on 4, high tom
FILL_C = fill(['8 hh', '8 t1', '16 s', '16 s', '8 t3'])  # high tom, two snares, floor tom

def build(first='hh'):  # five snare + floor-tom eighths, then four snare sixteenths
    return dict(hands=[f'8 {first}'] + ['8 s t3'] * 5 + ['16 s'] * 4, feet=['4 k', '2. r'])

HITS = dict(hands=['4 cr', '4 cr s', '4 cr', '8 hh s', '8 hh'], feet=list(FEET))
TOM_FILL = dict(hands=['8 s', '8 t1', '8 t2', '8 s', '8 t2', '8 t3', '4 s'], feet=['1 r'])
PUSH = dict(hands=['8 cr', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '4 cr s'], feet=list(FEET))
D_BUILD = dict(hands=['8 cr'] + ['8 s t3'] * 5 + ['16 s', '8 s', '16 s'], feet=['4 k', '2. r'])
CODA_HITS = dict(hands=['4 cr', '8 s', '8 cr', '4 r', '4 s t3'], feet=['4 k', '8 r', '8 k', '4 r', '4 r'])

OUTRO_FILLS = [FILL_A, FILL_B, FILL_C, build(), TOM_FILL]


def outro():
    bars = []
    for i in range(10):
        f = dict(OUTRO_FILLS[i % len(OUTRO_FILLS)])
        f['label'] = 'Your fill'
        bars += [G(), G(), G(), f]
    return bars


VERSE_TO_CHORUS = [
    ('Verse · A',      [GC(), G(), G(), G(), G(), G(), G(), FILL_B]),
    ('Pre-chorus · B', [GC(), G(), G(), G(), GC(), G(), G(), build()]),
]

SECTIONS = [
    ('Intro',          [PICKUP, HH_QUARTERS]),
    ('Intro · I',      [INTRO() for _ in range(8)]),
    ('Band hits',      [STAB, STAB_FILL]),
    ('Groove',         [GC(), G(), G(), G()]),
    ('Interlude',      [G(), G(), G(), FILL_A]),
    *VERSE_TO_CHORUS,
    ('Chorus · C',     [GC(), HITS, G(), G(), GC(), HITS, G(), FILL_C]),
    ('Interlude',      [G(), G(), G(), FILL_A]),
    *VERSE_TO_CHORUS,
    ('Chorus · C',     [GC(), HITS, G(), G(), GC(), HITS, G(), TOM_FILL, PUSH]),
    ('Bridge · D',     [D(), D(), D(), D(), D(), D(), D(), D(), D(), D_BUILD]),
    *VERSE_TO_CHORUS,
    ('Chorus · C',     [GC(), HITS, G(), G(), GC(), HITS, G()]),
    ('Coda',           [CODA_HITS, TOM_FILL, build('cr')]),
    ('Last chorus · C', [GC(), G(), G(), G(), GC(), G(), G(), CODA_HITS, GC(), G(), G(), G()]),
    ('Outro · O',      outro()),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 161, len(measures)

BPM = 118.41
START = 16.80  # video time of bar 1 (bar 3 lands at 20.85, bar 159 at 337.03)
t = lambda bar: round(START + (bar - 1) * 240 / BPM)

score = {
    'format': 1,
    'id': 'thriller-full',
    'title': 'Thriller · Full Score',
    'difficulty': 4,
    'style': 'Funk Pop',
    'description': ("The whole of Thriller, start to finish: the pickup and hi-hat intro, crash stabs, the eighth-note "
                    "groove with a different fill at the end of each verse, the build fill and crash hits of every "
                    "chorus, a bridge on the crash, the coda and an outro with a fill every fourth bar. Practise the "
                    "Thriller lessons before this one."),
    'focus': ['Whole-song form', 'Fills at phrase ends', 'Chorus hits'],
    'tempo': {'bpm': 118, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Thriller', 'artist': 'Michael Jackson', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=SPAd-4dzFu0',
        'map': [
            {'t': t(1), 'section': 'Intro', 'mark': 'I', 'play': 'Pickup, hi-hat quarters, then hi-hat and kick'},
            {'t': t(11), 'section': 'Band hits', 'mark': 'I', 'play': 'Crash stabs, a snare fill, then the groove'},
            {'t': t(17), 'section': 'Interlude', 'mark': 'I', 'play': 'Groove; snare-tom fill (bar 20)'},
            {'t': t(21), 'section': 'Verse', 'mark': 'A', 'play': 'Groove; snare fill (bar 28)'},
            {'t': t(29), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Groove, then the build fill (bar 36)'},
            {'t': t(37), 'section': 'Chorus', 'mark': 'C', 'play': 'Chorus hits (bars 38 and 42)'},
            {'t': t(45), 'section': 'Interlude', 'mark': 'I', 'play': 'Groove; snare-tom fill'},
            {'t': t(49), 'section': 'Verse 2', 'mark': 'A', 'play': 'Groove; snare fill'},
            {'t': t(57), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Build fill at the end'},
            {'t': t(65), 'section': 'Chorus', 'mark': 'C', 'play': 'Chorus hits, then the tom fill (bar 72)'},
            {'t': t(74), 'section': 'Bridge', 'mark': 'D', 'play': 'Crash eighths; build fill (bar 83)'},
            {'t': t(84), 'section': 'Verse 3', 'mark': 'A', 'play': 'Groove; snare fill'},
            {'t': t(92), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Build fill at the end'},
            {'t': t(100), 'section': 'Chorus', 'mark': 'C', 'play': 'Chorus hits'},
            {'t': t(107), 'section': 'Coda', 'play': 'Hits, tom fill and build (bars 107–109)'},
            {'t': t(110), 'section': 'Last chorus', 'mark': 'C', 'play': 'Groove; hits and a stop (bar 117)'},
            {'t': t(122), 'section': 'Outro', 'mark': 'O', 'play': '3 bars of groove + 1 bar of fill, repeated'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's08f-thriller-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
