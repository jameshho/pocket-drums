#!/usr/bin/env python3.13
"""Full Circles (Post Malone) score, transcribed from the video's score.

Source: https://www.youtube.com/watch?v=P69ooyukIKs (120 BPM). The video opens
with eight bars' rest; the drums come in at the video's bar 9 (0:19.8), so the
score starts there: our bar 1 is the video's bar 9, and the video's last bar
(97, the final crash) is our bar 89.
Writes patterns/s37g-circles-full.json; then run tools/circles-lessons.py for
the six lessons.

Reading of the video's notation: x above the staff = closed hi-hat, circled x
= crash, note in the third space = snare, in the top space = high tom, in the
second space = floor tom, in the bottom space = kick. The video shows one line
of four bars per page (five on the last) with the section letters I, A, B and
C (C carries a coda sign); the cursor plays the form straight through.

Sync: the cursor sits on the first note of a page at the moment the page
turns. The 22 page turns (our bars 1, 5, 9 ... 85) were bisected from video
frames to 0.005 s and fitted with a straight line: 1.99935 s a bar, bar 1 at
19.762 s, largest residual 0.06 s (one video frame), so no drift.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 9  # video bar of our bar 1


def bar(beats, feet, **extra):
    """beats: four lists of hand entries, one per beat."""
    hands = []
    for b in beats:
        hands += b
    return dict(hands=hands, feet=feet, **extra)


K13 = ['4 k', '4 r', '4 k', '4 r']        # kick 1 and 3
HH = ['8 hh', '8 hh']
SN = ['8 hh s', '8 hh']


def G(crash=False):
    """Groove: eighth hi-hat, kick 1 and 3, snare 2 and 4."""
    return bar([['8 cr', '8 hh'] if crash else HH, SN, HH, SN], K13)


def FILL(last='s', both=False):
    """Groove to beat 3, then three eighths on the 'and' of 3, 4 and the 'and' of 4."""
    if both:
        tail = ['8 s t3'] * 3                 # snare + floor tom together
    else:
        tail = ['8 s', '8 s', f'8 {last}']   # snare, snare, snare or high tom
    return bar([HH, SN, ['8 hh'] + tail[:1], tail[1:]], K13)


KICKS = dict(hands=['1 r'], feet=['4 k'] * 4)                        # verse 1: kick on every beat
KICKS_CR = dict(hands=['4 cr', '2. r'], feet=['4 k'] * 4)
BACK_CR = dict(hands=['4 cr', '4 r', '4 r', '4 s'], feet=['4 k', '4 k', '4 k', '4 r'])  # video bar 49
BACK = dict(hands=['4 r', '4 s', '4 r', '4 s'], feet=['4 k', '4 r', '4 k', '4 r'])
BACK_END = dict(hands=['4 r', '4 s', '2 r'], feet=['4 k', '4 r', '4 k', '4 r'])
F56 = dict(hands=['2 r', '8 s', '8 t1', '8 s t3', '8 s t3'], feet=['4 k', '2. r'])  # video bar 64
REST = dict(hands=['1 r'], feet=['1 r'])
HH24 = dict(hands=['4 r', '4 hh', '4 r', '4 hh'], feet=['1 r'])     # bridge: hi-hat on 2 and 4
PICKUP = dict(hands=['4 r', '4 r', '8 r', '8 s', '8 s', '8 s'], feet=['1 r'])
FINAL = dict(hands=['4 cr', '2. r'], feet=['4 k', '2. r'])

SECTIONS = [
    ('Intro',       [G(True), G(), G(), G(), G(), G(), G(), FILL()]),                 # video 9-16
    ('Verse 1',     [KICKS_CR] + [KICKS] * 7
                    + [G(), G(), G(), G(), G(), G(), G(), FILL()]),                    # 17-32
    ('Chorus',      [G(True), G(), G(), G(), G(), G(), G(), FILL('t1'),
                     G(True), G(), G(), G(), G(), G(), G(), FILL(both=True)]),         # 33-48
    ('Verse 2',     [BACK_CR, BACK, BACK, BACK_END, G(), G(), G(), G(),
                     G(), G(), G(), G(), G(), G(), G(), F56]),                         # 49-64
    ('Chorus',      [G(True), G(), G(), G(), G(), G(), G(), FILL('t1'),
                     G(True), G(), G(), G(), G(), G(), G(), FILL(both=True)]),         # 65-80
    ('Bridge',      [REST] * 4 + [HH24] * 3 + [PICKUP]),                               # 81-88
    ('Last chorus', [G(True), G(), G(), G(), G(), G(), G(), FILL(both=True)]),         # 89-96
    ('End',         [FINAL]),                                                          # 97
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 97 - FIRST + 1, len(measures)

BPM = 120.04
BAR = 240 / BPM
START = 19.76  # video time of our bar 1 (the video's bar 9)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'circles-full',
    'title': 'Circles · Full Score',
    'difficulty': 2,
    'style': 'Pop',
    'description': ("The whole of Circles from where the drums come in: an eighth-note hi-hat groove with the kick "
                    "on 1 and 3 and the snare on 2 and 4, a first verse on kick alone, a second verse that adds "
                    "the snare on 2 and 4, three-note fills on the 'and' of 3, 4 and the 'and' of 4 at the end "
                    "of every eight bars, and a bridge where the drums drop out and come back with the hi-hat on "
                    "2 and 4. Practise the Circles lessons before this one."),
    'focus': ['Whole-song form', 'Eight-bar phrases', 'Three-note fills'],
    'tempo': {'bpm': 120, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Circles', 'artist': 'Post Malone', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=P69ooyukIKs',
        'map': [
            {'t': t(1), 'section': 'Intro', 'mark': 'I', 'play': 'Groove, crash on bar 1; three-snare fill (bar 8)'},
            {'t': t(9), 'section': 'Verse 1', 'mark': 'A', 'play': 'Kick on every beat for eight bars, then the groove; fill (bar 24)'},
            {'t': t(25), 'section': 'Chorus', 'mark': 'B', 'play': 'Groove, crash every eight bars; snare-tom fill (bar 32), snare + floor tom fill (bar 40)'},
            {'t': t(41), 'section': 'Verse 2', 'mark': 'A', 'play': 'Kick 1 and 3, snare 2 and 4 in quarters, then the groove; fill after a rest (bar 56)'},
            {'t': t(57), 'section': 'Chorus', 'mark': 'B', 'play': 'As the first chorus'},
            {'t': t(73), 'section': 'Bridge', 'mark': 'C', 'play': 'Drums out four bars, hi-hat on 2 and 4, snare pickup (bar 80)'},
            {'t': t(81), 'section': 'Last chorus', 'mark': 'B', 'play': 'Groove; snare + floor tom fill (bar 88)'},
            {'t': t(89), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's37g-circles-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
