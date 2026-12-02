#!/usr/bin/env python3
"""Full 海闊天空 (Beyond) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=O6_NyhVGsQA (76.9 BPM). The drums come
in at the video's bar 33 (1:43), so the score starts there: our bar 1 is the
video's bar 33, and the video's bar 100 is our last bar (68).
Writes patterns/s22e-hai-kuo-tian-kong-full.json; then run
tools/hai-kuo-tian-kong-lessons.py for the four lessons.

Reading of the video's notation: x in the snare space = cross-stick, x with a
slash = crash, o over a hi-hat = open hi-hat, stacked snare + floor-tom heads
= snare and floor tom together.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 33  # video bar of our bar 1


def h8(snares=None, first='hh', opens=()):
    """Eight hi-hat eighths; snares maps eighth index -> extra code; opens = indexes played open."""
    snares = snares or {}
    out = []
    for i in range(8):
        c = first if i == 0 else ('ho' if i in opens else 'hh')
        out.append(f'8 {c}' + (f' {snares[i]}' if i in snares else ''))
    return out

def h16(crash=False, snares=(4, 12), open_end=False):
    out = []
    for i in range(16):
        out.append('16 hh' + (' s' if i in snares else ''))
    if crash:
        out[0:2] = ['8 cr']
    if open_end:
        out[-2:] = ['8 ho']
    return out

K13 = ['4 k', '4 r', '4 k', '4 r']
K1_AND3 = ['4 k', '4 r', '8 k', '8 k', '4 r']      # kick 1, 3 and the 'and' of 3
K1_AND2_3 = ['4 k', '8 r', '8 k', '4 k', '4 r']    # kick 1, the 'and' of 2 and 3

# ---- C: verse, cross-stick on 3 (half-time feel) ----
def verse(kick_and4=False, end=None):
    hands = h8({4: 'sx'}, opens=(7,) if end == 'open' else ())
    if end == 'fill':
        hands = hands[:6] + ['16 hh', '16 hh', '8 ho']
    feet = ['4 k', '4 r', '4 r', '8 r', '8 k'] if kick_and4 else ['4 k', '4 r', '2 r']
    return dict(hands=hands, feet=feet)

PICKUP = dict(hands=['2 r', '4 r', '8 hh', '8 hh'], feet=['1 r'])

# ---- D: pre-chorus, kick 1, 'and' of 2, 3; cross-stick or snare on 4 ----
def pre(on4='sx', crash=False):
    return dict(hands=h8({6: on4}, first='cr' if crash else 'hh'), feet=K1_AND2_3)

PRE_KICKS = dict(hands=h8({6: 's'}), feet=['4 k', '8 r', '8 k', '8. k', '16 k', '4 r'])
PRE_STABS = dict(hands=['8 cr', '8 hh', '8 hh s', '8 cr', '8 hh', '8 s t3', '4 s t3'],
                 feet=['4 k', '8 r', '8 k', '2 r'])
PRE_INTO = dict(hands=['8 cr', '8 hh', '8 hh s', '8 cr', '8 hh', '8 r', '8 s', '8 ho'],
                feet=['4 k', '8 r', '8 k', '8 r', '16 k', '16 k', '4 r'])

# ---- E / G: chorus with sixteenth hi-hats ----
def chorus(feet=K13, crash=False, open_end=False):
    return dict(hands=h16(crash, open_end=open_end), feet=feet)

OPEN_FILL = dict(hands=['16 hh'] * 4 + ['8 ho s', '8 ho', '8 ho', '8 ho', '16 s', '16 s', '8 t1'],
                 feet=K1_AND3)
CHORUS_END = dict(hands=['16 hh'] * 4 + ['16 hh s', '16 hh', '16 hh', '16 hh', '4 hh', '8 s', '8 r'],
                  feet=['4 k', '8 r', '8 k', '8. k', '16 k', '8 r', '8 k'])
STOP = dict(hands=['4 cr', '4 r', '2 r'], feet=['4 k', '4 r', '2 r'])
REST = dict(hands=['1 r'], feet=['1 r'])
BREAK_FILL = dict(hands=['8 r', '8 s t3', '8 s t3', '8 s t3', '4 s', '8 s', '8 s'], feet=['1 r'],
                  hairpins=[{'type': '<', 'from': 1, 'to': 6, 'voice': 'hands'}])

# ---- F: backbeat, open hi-hat with the snare on 4 ----
def bridge(kick_and4=False):
    return dict(hands=h8({2: 's', 6: 's'}, opens=(6,)),
                feet=['4 k', '4 r', '4 k', '8 r', '8 k'] if kick_and4 else K13)

BRIDGE_FILL = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 ho s', '16 s', '16 s', '16 s', '16 s'],
                   feet=['4 k', '4 r', '8 k', '8 r', '4 r'])

# ---- H / I: eighth hi-hats, snare 2 and 4 ----
def groove(feet=K13, crash=False, opens=()):
    return dict(hands=h8({2: 's', 6: 's'}, first='cr' if crash else 'hh', opens=opens), feet=feet)

CRASH_QUARTERS = dict(hands=['4 cr', '4 cr', '8 cr', '8 hh', '8 hh s', '8 hh'], feet=['4 k', '4 k', '4 k', '4 r'])
SOLO_FILL = dict(hands=['8 cr', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '16 s', '16 s', '8 t1'], feet=K1_AND3)
LINEAR_FILL = dict(hands=['16 hh', '16 s', '8 hh', '8 hh s', '16 hh', '16 s', '8 hh', '8 hh s', '16 s', '16 s', '16 s', '16 s'],
                   feet=['4 k', '4 r', '8 k', '8 r', '4 r'])
TOM_KICK_FILL = dict(hands=['16 s', '8. r', '16 t1', '8. r', '16 t3', '8. r', '8 s t3', '8 s t3'],
                     feet=['16 r', '8 k', '16 k'] * 3 + ['4 r'])
TRIPLET_FILL = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh']
                    + [{'tuplet': '3:2', 'notes': n} for n in (['16 s'] * 3, ['16 s'] * 3, ['16 s'] * 3, ['16 s', '16 t1', '16 t1'])],
                    feet=['4 k', '4 r', '2 r'],
                    hairpins=[{'type': '<', 'from': 4, 'to': 15, 'voice': 'hands'}])

I = lambda **kw: groove(**kw)
IB = lambda: groove(K1_AND3)

SECTIONS = [
    ('Verse · C (cross-stick)', [PICKUP, verse(), verse(), verse(), verse(end='open'),
                                 verse(), verse(kick_and4=True), verse(), verse(end='fill')]),
    ('Pre-chorus · D', [pre('sx'), pre('s'), pre('sx'), pre('s'), pre('sx', crash=True), pre('s'),
                        PRE_KICKS, PRE_STABS, PRE_INTO]),
    ('Chorus · E (16th hi-hat)', [chorus(crash=True), chorus(K1_AND3), chorus(), chorus(K1_AND3, open_end=True),
                                  chorus(), chorus(K1_AND3), chorus(), chorus(K1_AND3),
                                  chorus(crash=True), OPEN_FILL]),
    ('Bridge · F', [bridge(), bridge(kick_and4=True), bridge(), BRIDGE_FILL]),
    ('Chorus · G', [chorus(K1_AND2_3, crash=True), chorus(K1_AND2_3), chorus(K1_AND2_3), chorus(K1_AND2_3),
                    chorus(K1_AND2_3, crash=True), chorus(K1_AND2_3), CHORUS_END, STOP]),
    ('Break (drums out)', [REST, REST, REST, BREAK_FILL]),
    ('Solo · H', [groove(K1_AND2_3, crash=True), groove(K1_AND2_3), groove(K1_AND2_3), groove(K1_AND2_3, opens=(7,)),
                  groove(K1_AND2_3, crash=True), CRASH_QUARTERS, SOLO_FILL]),
    ('Last chorus · I', [I(crash=True), IB(), I(), LINEAR_FILL,
                         I(crash=True), IB(), I(), TOM_KICK_FILL,
                         I(crash=True), IB(), I(), TRIPLET_FILL,
                         I(crash=True), IB(), I(), LINEAR_FILL, STOP]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 100 - FIRST + 1, len(measures)

BAR = 240 / 76.91
START = 103.45  # video time of our bar 1 (the video's bar 33)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'hai-kuo-tian-kong-full',
    'title': '海闊天空 · Full Score',
    'difficulty': 3,
    'style': 'Cantopop Rock',
    'description': ("The whole of 海闊天空 from where the drums come in: a half-time cross-stick verse, a pre-chorus "
                    "with kicks on the 'and' of 2, sixteenth-note hi-hat choruses, a break with the drums out, and a "
                    "last chorus with a different fill every four bars. Practise the 海闊天空 lessons before this one."),
    'focus': ['Whole-song form', 'Cross-stick to backbeat', 'Fills every four bars'],
    'tempo': {'bpm': 77, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': '海闊天空', 'artist': 'Beyond', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=O6_NyhVGsQA',
        'map': [
            {'t': t(1), 'section': 'Verse', 'mark': 'C', 'play': "Half time: kick on 1, cross-stick on 3"},
            {'t': t(10), 'section': 'Pre-chorus', 'mark': 'D', 'play': "Kick 1, 'and' of 2, 3; cross-stick / snare on 4; build (bars 16–18)"},
            {'t': t(19), 'section': 'Chorus', 'mark': 'E', 'play': 'Sixteenth hi-hats, snare 2 and 4; open hi-hat fill (bar 28)'},
            {'t': t(29), 'section': 'Bridge', 'mark': 'F', 'play': 'Eighth hi-hats, open on 4; snare sixteenths (bar 32)'},
            {'t': t(33), 'section': 'Chorus', 'mark': 'G', 'play': "Sixteenth hi-hats, kick on the 'and' of 2; stop (bar 40)"},
            {'t': t(41), 'section': 'Break', 'play': 'Rest 3 bars, then the snare + floor-tom fill'},
            {'t': t(45), 'section': 'Solo', 'mark': 'H', 'play': 'Eighth hi-hats; crash quarters and a fill (bars 50–51)'},
            {'t': t(52), 'section': 'Last chorus', 'mark': 'I', 'play': 'Groove with a fill every fourth bar'},
            {'t': t(68), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': 76.91, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's22e-hai-kuo-tian-kong-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
