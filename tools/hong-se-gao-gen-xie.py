#!/usr/bin/env python3
"""Full 红色高跟鞋 (蔡健雅) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=Jthqi1P7UUo (88 BPM). The video opens
with three bars' rest; the drums come in with a fill at the video's bar 4
(0:08), so the score starts there: our bar 1 is the video's bar 4, and the
video's last bar (74, the final crash) is our bar 71.
Writes patterns/s26e-hong-se-gao-gen-xie-full.json; then run
tools/hong-se-gao-gen-xie-lessons.py for the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat (closed again on the next one), circled x = crash, note
in the top space = high tom, on the second line = mid tom, in the third space
from the top = floor tom, slashed grace note = flam, two small notes = drag.
The video prints no section letters; the section names are our reading of the
form from the drum part.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 4  # video bar of our bar 1


def bar(beats, feet, **extra):
    """beats: four lists of hand entries, one per beat."""
    hands = []
    for b in beats:
        hands += b
    return dict(hands=hands, feet=feet, **extra)


# ---- kick patterns ----
K_13A = ['4 k', '4 r', '8 k', '8 k', '4 r']          # 1, 3, 'and' of 3
K_13 = ['4 k', '4 r', '4 k', '4 r']                  # 1, 3
K_1A3 = ['8 k', '8 k', '4 r', '4 k', '4 r']          # 1, 'and' of 1, 3
K_1A3A = ['8 k', '8 k', '4 r', '8 k', '8 k', '4 r']  # 1, 'and' of 1, 3, 'and' of 3


# ---- hand beats (eighth-note hi-hat grooves) ----
def b1(first='hh', open_and=False):
    """Beat 1: first note (hh or cr), then the 'and' (open if open_and)."""
    return [f'8 {first}', '8 ho' if open_and else '8 hh']

B2 = ['8 hh s', '8 hh']              # snare on 2
B2A = ['8 hh s', '16 hh', '16 s']    # snare on 2 and on the 'a' of 2
B3 = ['8 hh', '8 hh']
B3A = ['16 hh', '16 s', '8 hh']      # snare on the 'e' of 3
B4 = ['8 hh s', '8 hh']
B34S = ['8 hh', '8 hh s', '8 hh s', '8 hh s']  # snare on the 'and' of 3, 4 and the 'and' of 4


def A(first='hh', open_and=False):
    """Verse groove: snare 2 and 4, kick 1, 3 and the 'and' of 3."""
    return bar([b1(first, open_and), B2, B3, B4], K_13A)

def B(first='hh', open_and=False, feet=K_13):
    """Snare on 2, then on the 'and' of 3, 4 and the 'and' of 4; kick 1 and 3."""
    return bar([b1(first, open_and), B2, B34S], feet)

def C(first='hh', open_and=False):
    """Like B, with the snare on the 'a' of 2."""
    return bar([b1(first, open_and), B2A, B34S], K_13)

def D(first='hh', open_and=False, feet=K_13A):
    """Like A, with the snare on the 'a' of 2."""
    return bar([b1(first, open_and), B2A, B3, B4], feet)

def E(first='hh', open_and=False, feet=K_13A):
    """Like D, with the snare on the 'e' of 3 as well."""
    return bar([b1(first, open_and), B2A, B3A, B4], feet)


# ---- fills and one-off bars ----
PICKUP = dict(hands=['2 r', '8 s', '16 s', '16 t1', '16 t2', '16 t2', '8 t3'], feet=['1 r'])

F16 = bar([b1(), B2, ['16 hh', '16 s', '8 ho'], ['16 s', '16 t1', '8 t2']],   # video bar 16
          ['4 k', '8 r', '8 k', '8 k', '8 k', '4 r'])
F24 = dict(hands=['8 hh', '8 t2', '16 s', '16 t1', '16 t2', '16 t3', '4 s:fl', '16 s:dr', '16 s', '8 t2'],
           feet=['1 r'])                                                     # video bar 24
V30 = bar([b1(), B2, B3A, ['8 hh s', '16 hh', '16 s']], ['4 k', '4 r', '8 k', '8 k', '8 r', '8 k'])
V32 = bar([b1(), B2A, ['16 hh', '16 s', '8 hh s'], ['8 hh s', '8 hh s']], K_13)
F36 = bar([b1(), B2A, ['8 hh s', '16 t1', '16 t1'], ['16 t2', '16 t2', '8 t3']], ['8 k', '8 k', '4 r', '2 r'])
F44 = bar([b1(open_and=True), B2, ['8 cr s', '8 t1'], ['8 t1 t2', '8 t2 t3']], ['8 k', '8 k', '4 r', '2 r'])
BREAK2 = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '16 s', '16 s', '16 s', '16 s', '4 r'],
              feet=['8. k', '16 k', '8 r', '8 k', '2 r'])                    # video bar 46
F50 = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '16 s', '16 s', '16 s', '16 s', '16 s', '16 s', '16 t1', '16 t2'],
           feet=['8 k', '8 k', '8 r', '8 k', '2 r'])
V54 = bar([b1(open_and=True), B2, B3A, ['8 hh s', '8 hh s']], K_13A)
F58 = dict(hands=['8 hh', '8 ho', '8 hh s', '8 ho', '8 t1', '8 t2', '16 s', '16 s', '16 s', '16 s'],
           feet=['8 k', '8 k', '2. r'])

# ---- last chorus: sixteenth-note hi-hat ----
H4 = ['16 hh'] * 4
CH_B2 = ['16 hh s', '16 hh', '16 hh', '16 s']   # snare on 2 and on the 'a' of 2 (no hi-hat on the 'a')

def CH1(crash=False):
    first = ['8 cr', '16 hh', '16 hh'] if crash else H4
    return bar([first, CH_B2, H4, ['16 hh s', '16 hh', '16 hh', '16 hh']], K_13A)

CH2 = bar([H4, CH_B2, ['16 hh', '16 hh', '16 hh s', '16 hh'], ['16 hh s', '16 hh', '16 hh s', '16 hh']], K_13)
CH65 = bar([['8 cr', '16 hh', '16 hh'], CH_B2, ['16 hh', '16 s', '16 hh', '16 hh'],
            ['16 hh s', '16 hh', '16 hh', '16 hh']], K_13A)
STOP66 = dict(hands=['8 cr', '16 hh', '16 hh', '16 hh s', '16 hh', '16 hh s', '16 hh', '16 ho s', '16 hh', '8 hh', '4 r'],
              feet=['8 k', '16 k', '16 k', '4 r', '2 r'])

F73 = bar([b1(open_and=True), B2A, ['8 ho', '8 hh'], ['16 s', '16 t1', '8 t2']], ['4 k', '4 r', '8 r', '8 k', '4 r'])
FINAL = dict(hands=['4 cr', '2. r'], feet=['4 k', '2. r'])

SECTIONS = [
    ('Pickup',      [PICKUP]),                                                       # video 4
    ('Verse 1',     [A('cr'), B(open_and=True), A(open_and=True), B(),
                     A('cr'), C(), A(), C()]),                                       # 5-12
    ('Pre-chorus',  [D(), B(), D(), F16]),                                           # 13-16
    ('Chorus',      [A('cr'), C(), D(open_and=True), C(),
                     D(open_and=True), C(), D('cr'), F24]),                          # 17-24
    ('Verse 2',     [A('cr'), B(), A(open_and=True), B(),
                     A('cr'), V30, D(), V32]),                                       # 25-32
    ('Pre-chorus',  [D('cr', feet=K_13), B(feet=K_1A3), D(), F36]),                  # 33-36
    ('Chorus',      [A('cr'), B(), A('cr'), B(), A('cr'), B(), E('cr'), F44]),       # 37-44
    ('Break',       [E('cr', feet=K_1A3A), BREAK2]),                                 # 45-46
    ('Bridge',      [E('cr'), E(open_and=True, feet=K_1A3A), E(open_and=True, feet=K_1A3A), F50,
                     A('cr'), D(), A(open_and=True), V54,
                     E('cr'), D(), E(), F58]),                                       # 47-58
    ('Last chorus', [CH1(True), CH2, CH1(), CH2, CH1(True), CH2, CH65, STOP66]),     # 59-66
    ('Outro',       [D('cr'), C(), D(open_and=True), C(), D('cr'), C(open_and=True), F73]),  # 67-73
    ('End',         [FINAL]),                                                        # 74
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 74 - FIRST + 1, len(measures)

BPM = 87.99
BAR = 240 / BPM
START = 8.35  # video time of our bar 1 (the video's bar 4)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'hong-se-gao-gen-xie-full',
    'title': '红色高跟鞋 · Full Score',
    'difficulty': 3,
    'style': 'Mandopop',
    'description': ("The whole of 红色高跟鞋 from where the drums come in: an eighth-note hi-hat groove that moves "
                    "the snare around (the 'a' of 2, the 'and' of 3 and of 4), crashes every two or four bars, a "
                    "flam and drag fill into the second verse, a bridge with kicks on the 'and' of 1, and a last "
                    "chorus on sixteenth-note hi-hats that stops dead. Practise the 红色高跟鞋 lessons before this one."),
    'focus': ['Whole-song form', "Snare on the 'a' of 2", 'Fills into each section'],
    'tempo': {'bpm': 88, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': '红色高跟鞋', 'artist': '蔡健雅', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=Jthqi1P7UUo',
        'map': [
            {'t': t(1), 'section': 'Intro', 'play': 'Snare and tom pickup into the verse'},
            {'t': t(2), 'section': 'Verse', 'play': "Eighth hi-hats, kick 1, 3 and the 'and' of 3; crash every four bars"},
            {'t': t(10), 'section': 'Pre-chorus', 'play': "Snare on the 'a' of 2; snare-tom fill (bar 13)"},
            {'t': t(14), 'section': 'Chorus', 'play': "Open hi-hat on the 'and' of 1; flam and drag fill (bar 21)"},
            {'t': t(22), 'section': 'Verse 2', 'play': 'Verse groove with more snare variations'},
            {'t': t(30), 'section': 'Pre-chorus', 'play': 'Snare and tom fill (bar 33)'},
            {'t': t(34), 'section': 'Chorus', 'play': 'Crash every two bars; crash and double-tom fill (bar 41)'},
            {'t': t(42), 'section': 'Break', 'play': 'Two bars; four snare sixteenths, then rest'},
            {'t': t(44), 'section': 'Bridge', 'play': "Kick on the 'and' of 1; snare fills (bars 47 and 55)"},
            {'t': t(56), 'section': 'Last chorus', 'play': "Sixteenth hi-hats, snare on the 'a' of 2; stop (bar 63)"},
            {'t': t(64), 'section': 'Outro', 'play': 'Eighth-note groove; snare-tom fill (bar 70)'},
            {'t': t(71), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's26e-hong-se-gao-gen-xie-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
