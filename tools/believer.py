#!/usr/bin/env python3.13
"""Builds patterns/s40h-believer-full.json, Believer by Imagine Dragons, from the score video.

Each bar is written as four beats. A beat is one string:
  "hh k"         a quarter note (all the hits on the beat)
  "hh k|k"       two eighth notes
  "hh|t3|t3"     an eighth-note triplet
  "r"            a quarter rest
Kick goes to the feet voice and everything else to the hands.

    python3.13 tools/believer.py && node tools/validate-patterns.mjs
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FEET = {'k', 'hp'}


def split(note):
    toks = note.split()
    hands = [t for t in toks if t.split(':')[0].rstrip('>') not in FEET and t != 'r']
    feet = [t for t in toks if t.split(':')[0].rstrip('>') in FEET]
    return ' '.join(hands) or 'r', ' '.join(feet) or 'r'


def beat(b):
    parts = b.split('|')
    hands, feet = zip(*(split(p) for p in parts))
    out = []
    for voice in (hands, feet):
        if all(v == 'r' for v in voice):
            out.append(['4 r'])
        elif len(parts) == 1:
            out.append([f'4 {voice[0]}'])
        elif len(parts) == 2:
            out.append([f'8 {v}' for v in voice])
        else:
            out.append([{'tuplet': '3:2', 'notes': [f'8 {v}' for v in voice]}])
    return out


def bar(*beats):
    assert len(beats) == 4, beats
    m = {'hands': [], 'feet': []}
    for b in beats:
        h, f = beat(b)
        m['hands'] += h
        m['feet'] += f
    return m


REST = {'hands': ['1 r'], 'feet': ['1 r']}

# Intro and verse 1: kick + floor tom on 1, snare on 3, floor-tom triplet on 4.
INTRO_1 = bar('k t3 s', 'r', 's', 't3|t3|t3')
INTRO = bar('k t3', 'r', 's', 't3|t3|t3')
INTRO_END = bar('k t3', 'r', 's', 'r')
FOUR = [INTRO_1, INTRO, INTRO, INTRO_END]

# Pre-chorus: crash on 2 and on the triplet of 4, snare on 3.
PC_1 = bar('ho k', 'cr', 's', 'cr t3|t3|t3')
PC = bar('k', 'cr', 's', 'cr t3|t3|t3')
PC_END = bar('k', 'cr', 's', 'r')

# Chorus: "Pain!" bar, then hi-hat quarters, snare on 3, hi-hat + floor-tom triplet on 4.
PAIN = bar('k', 'r', 's ho', 'hh|t3|t3')
PAIN_HIT = bar('k t3 s', 'hh', 's ho', 'hh|t3|t3')
CH = bar('hh k', 'hh', 'hh s', 'hh|t3|t3')
CH_END = bar('hh k', 'hh', 'hh s', 'hh')
CH_FILL = bar('hh k', 'hh', 'hh s|r|t1', 't1|t2|t2')

# Second half of the chorus: crash (or hi-hat, or open hi-hat) with kicks on the 'ands'.
def ride(c, open_first=False, snare_and=None, first_and=True):
    one = f'{"ho" if open_first else c} k' + ('|k' if first_and else '')
    three = f'{c} s' + (f'|{snare_and}' if snare_and else '')
    return bar(one, f'{c}|k' if first_and else c, three, f'{c}|t3|t3')

CR_1 = ride('cr', open_first=True)
CR_2 = bar('cr k', 'cr', 'cr s|k', 'cr|t3|t3')
CR_3 = ride('cr')
CR_FILL = bar('cr k', 'cr|k|k', 's:fl|k|t1:fl', 'k|t3|t3')
HH_2 = bar('hh k', 'hh', 'hh s|k', 'hh|t3|t3')
HH_3 = ride('hh')
HH_END = bar('hh k', 'hh', 's:fl|k', 'ho')

# Verse 2: hi-hat triplets around kick on 1, snare on 3 and a floor-tom triplet on 4.
V2 = bar('k|hh|hh', 'r|hh|hh', 's|hh|hh', 't3|t3|t3')
V2_END = bar('k|hh|hh', 'r|hh|hh', 's|hh|hh', 'r|hh|hh')
PC2_1 = bar('ho k|hh|hh', 'hh|hh|hh', 's|hh|hh', 't3|t3|t3')
PC2 = bar('k|hh|hh', 'hh|hh|hh', 's|hh|hh', 't3|t3|t3')
PC2_HH = bar('k|hh|hh', 'hh|hh|hh', 's|hh|hh', 'hh|hh|hh')
RAINED = bar('k|t3|t3', 't1|t1|t2', 's', 'r')

# Last chorus: open hi-hat instead of the crash.
OH_1 = bar('ho k', 'ho|k', 'ho s|k', 'ho|t3|t3')
OH_2 = bar('ho k|k', 'ho|k', 'ho s|k', 'ho|t3|t3')

HH_TRIP = bar('hh|hh|hh', 'hh|hh|hh', 'hh|hh|hh', 'hh|hh|hh')

ROLL = {'hands': ['32 t3'] * 16 + ['4 ho', '8 ho', '8 r'],
        'feet': ['2 r', '4 k', '8 r', '8 k'],
        'hairpins': [{'type': '<', 'from': 0, 'to': 15, 'voice': 'hands'}]}

SECTIONS = [
    ('Intro', FOUR),
    ('Verse', FOUR * 4),
    ('Pre-chorus', [PC_1, PC, PC, PC_END] * 2),
    ('Chorus', [PAIN, CH, CH, CH_END, PAIN_HIT, CH, CH, CH_FILL,
                CR_1, CR_2, CR_3, CR_FILL, PAIN, HH_2, HH_3, HH_END]),
    ('Verse 2', [V2, V2, V2, V2_END] * 2),
    ('Pre-chorus 2', [PC2_1, PC2, PC2, PC2_HH, PC2_1, PC2, PC2, RAINED]),
    ('Chorus 2', [PAIN, CH, CH, CH_END, PAIN_HIT, CH, CH,
                  bar('hh k', 'hh|k', 's|s|s', 't1|t2|t3'),
                  bar('ho k|k', 'cr|k', 'cr s|t1', 'cr|t3|t3'), CR_2,
                  bar('cr k|k', 'cr|k', 'cr s|t1', 'cr|t3|t3'),
                  bar('cr k|t2|t2', 'cr k|t1|k', 's:fl|k|t1', 't1|t2|t3'),
                  PAIN, HH_2, bar('hh k|k', 'hh|k', 'hh s|s', 'hh|t3|t3'),
                  bar('hh k', 'hh|k', 's:fl|k', 'ho s|k')]),
    ('Bridge', [bar('ho k', 'r', 'r', 'r')] + [REST] * 7 + [HH_TRIP] * 3
     + [bar('hh|hh|hh', 'hh|hh|hh', 'r', 'r')]),
    ('Last chorus', [ROLL, OH_1, OH_2, bar('ho k', 'ho|k', 'ho s|k|t1', 't1|t2|t3'),
                     OH_2, OH_1, OH_2, bar('ho k', 'ho|k', 'ho s|k', 's|s|s'),
                     OH_2, OH_1, OH_2, bar('ho k|t2|t2', 'k|t1|t1', 's|k|s', 's|s|s'),
                     bar('k', 'r', 'ho s', 'ho|t3|t3'), OH_1,
                     bar('ho k|k', 'ho|k', 'ho s|k|s', 's|t1|t3'), bar('k', 'r', 'r', 'r')]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
measures[28]['dynamic'] = 'f'      # first chorus
measures[44]['dynamic'] = 'mf'     # verse 2
measures[76]['dynamic'] = 'mf'     # bridge
measures[88]['dynamic'] = 'f'      # last chorus
assert len(measures) == 104, len(measures)

START, BPM = 3.40, 125.02
BAR = 240 / BPM
def at(n):
    return round(START + (n - 1) * BAR)

score = {
    'format': 1,
    'id': 'believer-full',
    'title': 'Believer · Full Score',
    'difficulty': 5,
    'style': 'Pop',
    'description': ("The whole of Believer from the first beat: kick and floor tom on 1, snare on 3 and a "
                    "floor-tom triplet on 4 under the verses, crashes in the pre-chorus, hi-hat quarters and "
                    "triplet pickups in the chorus with kicks on the 'ands' in its second half, a verse of "
                    "hi-hat triplets, triplet tom fills with flams, a long stop in the bridge and a floor-tom "
                    "roll into the last chorus on open hi-hats. Practise the Believer lessons before this one."),
    'focus': ['Half-time feel with the snare on 3', 'Eighth-note triplet pickups and fills', 'Whole-song form'],
    'tempo': {'bpm': 125, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Believer', 'artist': 'Imagine Dragons', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=nNkWuiILCaw',
        'map': [
            {'t': at(1), 'section': 'Intro', 'play': 'Kick + floor tom on 1, snare on 3, floor-tom triplet on 4'},
            {'t': at(5), 'section': 'Verse', 'mark': 'A', 'play': 'As the intro; no triplet in every 4th bar'},
            {'t': at(21), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Crash on 2 and on the triplet of 4, snare on 3'},
            {'t': at(29), 'section': 'Chorus', 'mark': 'C', 'play': "Hi-hat quarters, snare on 3; crash and kicks on the 'ands' (bar 9); flam fills (bars 8 and 12)"},
            {'t': at(45), 'section': 'Verse 2', 'mark': 'A', 'play': 'Hi-hat triplets, kick 1, snare 3, floor-tom triplet on 4'},
            {'t': at(53), 'section': 'Pre-chorus 2', 'mark': 'B', 'play': 'Hi-hat triplets on every beat; tom fill (bar 8)'},
            {'t': at(61), 'section': 'Chorus 2', 'mark': 'C', 'play': 'As chorus 1, with triplet tom fills (bars 8 and 12)'},
            {'t': at(77), 'section': 'Bridge', 'play': 'One hit, seven bars out, then hi-hat triplets'},
            {'t': at(89), 'section': 'Last chorus', 'mark': 'C', 'play': "Floor-tom roll, then open hi-hat with kicks on the 'ands'"},
            {'t': at(104), 'section': 'End', 'play': 'Last kick'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's40h-believer-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
