#!/usr/bin/env python3
"""Full Mr. Brightside (The Killers) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=NcHlfMHVSaM (148 BPM). The video's score
opens with two bars' rest and a two-bar stick count-in (bars 3-4); the drums
come in at the video's bar 5 (0:11), so the score starts there: our bar 1 is
the video's bar 5, and the video's last drum bar (132, the final crashes) is
our bar 128. The video's bar 133 is a rest.
Writes patterns/s28e-mr-brightside-full.json; then run
tools/mr-brightside-lessons.py for the four lessons.

Reading of the video's notation (one bar per line): x above the staff =
closed hi-hat, circled x above the staff = open hi-hat, x on a ledger line =
crash, note in the third space = snare, top space = high tom, second space =
floor tom, bottom space = kick, slashed grace note = flam. The video prints no
section letters; the section names are our reading of the form.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 5  # video bar of our bar 1


def bar(beats, feet, **extra):
    """beats: four lists of hand entries, one per beat."""
    hands = []
    for b in beats:
        hands += b
    return dict(hands=hands, feet=feet, **extra)


# ---- kick patterns ----
K_13 = ['4 k', '4 r', '4 k', '4 r']              # 1, 3
K_13A4 = ['4 k', '4 r', '4 k', '8 r', '8 k']     # 1, 3, 'and' of 4
K_ALL = ['4 k'] * 4                              # every beat


# ---- verse: sixteenth-note hi-hat; the snare takes the hi-hat's place on 2 and 4 ----
def H1(first='hh', hat='hh'):
    return [f'16 {first}'] + [f'16 {hat}'] * 3

HH4 = ['16 hh'] * 4
SN_HH = ['16 s', '16 hh', '16 hh', '16 hh']      # snare, then hi-hat on the 'e', 'and', 'a'

def A(first='hh'):
    """Open hi-hat on the 'a' of 3 and the 'a' of 4."""
    return bar([H1(first), SN_HH, ['16 hh', '16 hh', '16 hh', '16 ho'], ['8 s', '16 hh', '16 ho']], K_13)

def B(first='hh', feet=K_13):
    """Straight sixteenths, snare 2 and 4."""
    return bar([H1(first), SN_HH, HH4, SN_HH], feet)

def Bk(first='hh'):
    """B with the kick on the 'and' of 4."""
    return B(first, K_13A4)

BRK = dict(hands=H1() + SN_HH + ['8 r', '8 ho s', '8 ho s', '8 r'],        # video bars 12 and 20
           feet=['4 k', '4 r', '8 k', '8 r', '8 r', '8 k'])


# ---- second half of the verse: open hi-hat eighths ----
def O(first='ho', crash4=False):
    four = '8 cr s' if crash4 else '8 ho s'
    return dict(hands=[f'8 {first}', '8 ho', '8 ho s', '8 ho', '8 ho', '8 ho', four, '8 ho'], feet=K_13A4)

OX84 = dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 ho s', '8 ho s', '8 ho'],
            feet=['8 k', '8 r', '8 r', '8 k', '8 k', '8 r', '8 r', '8 k'])    # video bar 84
OX88 = dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 cr s', '8 cr s', '8 ho'],
            feet=['8 k', '8 r', '8 r', '8 k', '8 k', '8 r', '8 r', '8 k'])    # video bar 88


# ---- pre-chorus: floor-tom eighths ----
def T(first='t3'):
    return dict(hands=[f'8 {first}', '8 t3', '8 s t3', '8 s t3', '8 t3', '8 t3', '8 s t3', '8 t3'], feet=K_13A4)

F36 = dict(hands=['8 r', '8 cr s', '4 r', '8 cr s', '8 cr s', '4 r'],
           feet=['8 k', '8 r', '8 k', '8 k', '4 r', '4 k'])                    # video bar 36
BUILD92 = dict(hands=['8 r', '8 s t3', '8 s t3', '8 s t3', '8 s t3', '8 s t3', '4 s t3'],
               feet=['8 k', '8 r', '2. r'],
               hairpins=[{'type': '<', 'from': 1, 'to': 6, 'voice': 'hands'}])  # video bar 92


# ---- chorus: sixteenth-note open hi-hat ----
def C(first='ho'):
    OH4 = ['16 ho'] * 4
    SN_OH = ['16 s', '16 ho', '16 ho', '16 ho']
    return bar([[f'16 {first}', '16 ho', '16 ho', '16 ho'], SN_OH, OH4, SN_OH], K_13A4)

F52 = dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 cr s', '8 cr s', '8 r'],
           feet=['8 k', '8 k', '8 r', '8 k', '8 k', '8 r', '8 r', '8 k'])      # video bar 52
F108 = dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 ho s', '8 ho s', '8 ho'],
            feet=['8 k', '8 k', '8 r', '8 k', '8 k', '8 r', '8 r', '8 k'])     # video bar 108


# ---- interlude and outro: crash quarters ----
Q = dict(hands=['4 cr', '4 cr s', '4 cr', '8 cr s', '8 r'], feet=K_13A4)
F60 = dict(hands=['4 cr', '8 cr s', '8 r', '8 r', '8 s t3', '8 s t3', '8 r'],
           feet=['4 k', '8 r', '8 k', '8 k', '8 r', '8 r', '8 k'])             # video bar 60
F124 = dict(hands=['4 cr', '8 cr s', '8 r', '8 r', '8 ho s', '8 ho s', '8 r'],
            feet=['4 k', '8 r', '8 k', '8 k', '8 r', '8 r', '8 k'])            # video bar 124
F128 = dict(hands=['4 cr', '4 cr s', '8 cr', '8 r', '8 cr s', '8 r'],
            feet=['4 k', '4 r', '8 k', '8 k', '8 r', '8 k'])                   # video bar 128


# ---- verse 2: stop and fills ----
STOP67 = dict(hands=['4 ho', '4 r', '2 r'], feet=['4 k', '2. r'])
F68 = dict(hands=['8 r', '8 cr s', '4 r', '8 ho s', '8 ho s', '4 r'],
           feet=['8 r', '8 r', '8 k', '8 k', '4 r', '4 k'])
_S13 = ['16 s', '16 t1', '16 t3', '16 t1', '16 t3', '16 t1']
TOMS76 = dict(hands=_S13 + _S13 + ['16 s', '16 t1', '16 t3', '16 t3'], feet=['1 r'])  # 6 + 6 + 4


# ---- bridge ----
def H8(first='hh'):
    return dict(hands=[f'8 {first}'] + ['8 hh'] * 7, feet=K_ALL)

def SN(dyn):
    return dict(dynamic=dyn, hands=['16 s'] * 16, feet=K_ALL,
                hairpins=[{'type': '<', 'from': 0, 'to': 15, 'voice': 'hands'}])

F116 = bar([['16 s', '16 s', '16 s', '16 t1'], ['16 t3', '16 s', '16 s', '16 s'],
            ['16 s', '16 s', '16 t1', '16 t1'], ['16 s', '16 s', '16 s', '16 s']], K_ALL)


# ---- ending ----
HIT = dict(hands=['8 cr s', '8 r', '8 r', '8 cr s', '8 r', '8 r', '8 cr s', '8 r'],
           feet=['8 r', '8 k', '8 k', '8 r', '8 k', '8 k', '8 r', '8 k'])      # video bars 129-130
HIT131 = dict(hands=['8 cr s', '8 r', '8 r', '8 cr s', '8 r', '8 s:fl', '8 s:fl', '8 r'],
              feet=['8 r', '8 k', '8 k', '8 r', '8 k', '8 r', '8 r', '8 k'])
END = dict(hands=['4 cr', '4 cr', '2 cr'], feet=['4 k', '4 k', '2 k'])

SECTIONS = [
    ('Verse 1',     [A(), A(), A(), B(), A(), A(), A(), BRK,
                     Bk('cr'), A(), Bk(), A(), Bk(), A(), Bk(), BRK]),                  # video 5-20
    ('Open hi-hat', [O('cr'), O(), O(), O(crash4=True), O('cr'), O(), O(), O(),
                     O('cr'), O(), O(), O(crash4=True)]),                               # 21-32
    ('Pre-chorus',  [T('cr'), T(), T(), F36]),                                          # 33-36
    ('Chorus',      [C('cr'), C(), C(), C(), C('cr'), C(), C(), C(),
                     C('cr'), C(), C(), C(), C('cr'), C(), C(), F52]),                  # 37-52
    ('Interlude',   [Q] * 7 + [F60]),                                                   # 53-60
    ('Verse 2',     [A('cr'), A(), A(), B(), A(), B(), STOP67, F68,
                     Bk('cr'), A(), Bk(), A(), Bk(), A(), Bk(), TOMS76]),               # 61-76
    ('Open hi-hat', [O('cr'), O(), O(), O(crash4=True), O('cr'), O(), O(), OX84,
                     O('cr'), O(), O(), OX88]),                                         # 77-88
    ('Pre-chorus',  [T('cr'), T(), T(), BUILD92]),                                      # 89-92
    ('Chorus',      [C('cr'), C(), C(), C(), C('cr'), C(), C(), C(),
                     C('cr'), C(), C(), C(), C('cr'), C(), C(), F108]),                 # 93-108
    ('Bridge',      [H8('cr'), H8(), H8(), H8(), SN('mp'), SN('mf'), SN('f'), F116]),   # 109-116
    ('Outro',       [dict(Q, dynamic='mf')] + [Q] * 6 + [F124, Q, Q, Q, F128]),         # 117-128
    ('Ending',      [HIT, HIT, HIT131, END]),                                           # 129-132
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 132 - FIRST + 1, len(measures)

BPM = 148.0
BAR = 240 / BPM
START = 11.09  # video time of our bar 1 (the video's bar 5)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'mr-brightside-full',
    'title': 'Mr. Brightside · Full Score',
    'difficulty': 5,
    'style': 'Rock',
    'description': ("The whole of Mr. Brightside from where the drums come in: a fast sixteenth-note hi-hat verse "
                    "with open hi-hats on the 'a' of 3 and 4, open hi-hat eighths, a floor-tom pre-chorus, a chorus "
                    "on washy sixteenth-note open hi-hats, crash-quarter interludes, a linear snare-tom fill, and a "
                    "bridge that builds on snare sixteenths into the outro hits. Practise the Mr. Brightside lessons "
                    "before this one."),
    'focus': ['Whole-song form', 'Sixteenth-note hi-hat at 148', 'Fills into each section'],
    'tempo': {'bpm': 148, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Mr. Brightside', 'artist': 'The Killers', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=NcHlfMHVSaM',
        'map': [
            {'t': t(1), 'section': 'Verse', 'play': "Sixteenth hi-hats, open on the 'a' of 3 and 4; break bars 8 and 16"},
            {'t': t(17), 'section': 'Verse, second half', 'play': "Open hi-hat eighths, kick 1, 3 and the 'and' of 4"},
            {'t': t(29), 'section': 'Pre-chorus', 'play': 'Floor-tom eighths; crash and kick fill (bar 32)'},
            {'t': t(33), 'section': 'Chorus', 'play': 'Sixteenth-note open hi-hat; crash every four bars; fill (bar 48)'},
            {'t': t(49), 'section': 'Interlude', 'play': 'Crash quarters; snare and floor-tom fill (bar 56)'},
            {'t': t(57), 'section': 'Verse 2', 'play': 'Verse groove; stop (bar 63); snare-tom fill (bar 72)'},
            {'t': t(73), 'section': 'Verse 2, second half', 'play': 'Open hi-hat eighths with snare and crash fills'},
            {'t': t(85), 'section': 'Pre-chorus', 'play': 'Floor-tom eighths; snare + floor-tom crescendo (bar 88)'},
            {'t': t(89), 'section': 'Chorus', 'play': 'Sixteenth-note open hi-hat; fill (bar 104)'},
            {'t': t(105), 'section': 'Bridge', 'play': 'Hi-hat eighths over four-on-the-floor; snare sixteenths build'},
            {'t': t(113), 'section': 'Outro', 'play': 'Crash quarters; fills (bars 120 and 124)'},
            {'t': t(125), 'section': 'Ending', 'play': 'Crash + snare hits, flams, three final crashes'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's28e-mr-brightside-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
