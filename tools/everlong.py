#!/usr/bin/env python3
"""Full Everlong (Foo Fighters) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=4AggxesLc1k (158 BPM). The video's
score opens with seven bars' rest under the guitar; the drums come in on the
hi-hat at the video's bar 8 (0:11), so the score starts there: our bar 1 is
the video's bar 8, and the video's last bar (158, the final crash) is our
bar 151. The quiet bridge (the video's bars 122-128) is written as rests.
Writes patterns/s36e-everlong-full.json; then run tools/everlong-lessons.py
for the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, circled x
above the staff = open hi-hat, x on a ledger line = crash, note in the third
space = snare, top space = high tom, second line from the top = mid tom,
second space = floor tom, bottom space = kick, x below the staff = hi-hat
pedal, slashed grace note = flam. A filled note on the ledger line above the
staff (the video's bars 77 and 158) is read as a crash. The video prints no
section letters; the section names are our reading of the form.

Each bar is written on a sixteenth-note grid: G({slot: 'hands'}, {slot: 'feet'})
with slots 0-15; a note lasts until the next one in the same voice.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 8  # video bar of our bar 1

DUR = {1: '16', 2: '8', 3: '8.', 4: '4', 6: '4.', 8: '2', 12: '2.', 16: '1'}


def _voice(events):
    """{slot: tokens} -> entries; each note lasts until the next one, rests fill the gaps."""
    out, slots = [], sorted(events)
    if not slots or slots[0] > 0:
        out += _rest(slots[0] if slots else 16)
    for i, s in enumerate(slots):
        n = (slots[i + 1] if i + 1 < len(slots) else 16) - s
        first = max(d for d in DUR if d <= n)
        out.append(f'{DUR[first]} {events[s]}')
        out += _rest(n - first)
    return out


def _rest(n):
    out = []
    while n:
        d = max(d for d in DUR if d <= n)
        out.append(f'{DUR[d]} r')
        n -= d
    return out


def G(hands, feet, **extra):
    return dict(hands=_voice(hands), feet=_voice(feet), **extra)


# ---- intro: sixteenth-note hi-hat, accents ----
def HH(acc=(4, 12), kick=(), open_from=16, last_quarter=False):
    h = {i: ('ho' if i >= open_from else 'hh') + ('>' if i in acc else '') for i in range(16)}
    if last_quarter:  # the video's bar 132: open hi-hat held from beat 4
        for i in (13, 14, 15):
            del h[i]
    return G(h, {i: 'k' for i in kick})

def HHS():  # the video's bar 14: snare on the 'and' and 'a' of 4
    h = {i: 'hh' + ('>' if i in (4, 12) else '') for i in range(14)}
    h.update({14: 's', 15: 's'})
    return G(h, {4: 'k', 12: 'k'})


# ---- verse: two-handed sixteenth hi-hat, the snare takes the hi-hat's place on 2 and 4 ----
K_A = (0, 8)                # 1, 3
K_B = (0, 8, 10)            # 1, 3, 'and' of 3
K_C = (2, 8, 10)            # 'and' of 1, 3, 'and' of 3
K_D = (0, 8, 10, 14)        # 1, 3, 'and' of 3, 'and' of 4
K_G = (0, 2, 8, 10)         # 1, 'and' of 1, 3, 'and' of 3
K_E = (0, 4, 8, 12)         # every beat
K_F = (0, 4, 8, 10, 12)     # every beat and the 'and' of 3


def V(kick, crash=False, fill=False, open_from=16):
    """Snare 2 and 4; crash on 1; fill = snare on the 'and' and 'a' of 4."""
    snare = (4, 12, 14, 15) if fill else (4, 12)
    h = {}
    for i in range(16):
        if i in snare:
            h[i] = 's'
        elif i == 0 and crash:
            h[i] = 'cr'
        else:
            h[i] = 'ho' if i >= open_from else 'hh'
    return G(h, {i: 'k' for i in kick})


def V98():  # the video's bar 98: open hi-hat on the last three sixteenths
    m = V(K_G)
    m['hands'] = m['hands'][:13] + ['16 ho'] * 3
    return m


# into the chorus: open hi-hat, snare run (the video's bars 56 and 99)
BR = G({0: 'ho', 1: 'ho', 2: 'ho', 3: 'ho', 4: 's', 5: 'ho', 6: 'ho', 7: 'ho', 8: 'ho', 9: 'ho',
        10: 's', 11: 's', 12: 's', 13: 's', 14: 's'},
       {0: 'k', 2: 'k', 6: 'k', 8: 'k', 15: 'k'})


# ---- chorus: eighth notes, crash + snare every three eighths ----
def E8(*hits):
    """Eight eighth notes: (hands, feet) pairs, '' for none."""
    h, f = {}, {}
    for i, (a, b) in enumerate(hits):
        if a:
            h[2 * i] = a
        if b:
            f[2 * i] = b
    return G(h, f)

CS, OK = ('cr s', ''), ('ho', 'k')
X1 = E8(CS, OK, OK, CS, OK, OK, CS, OK)                            # crash 1, 'and' of 2, 4
X2 = E8(OK, CS, OK, OK, CS, OK, ('s:fl', ''), ('cr', 'k'))         # crash 'and' of 1, 3; flam on 4
X3 = G({0: 'ho', 2: 'cr s', 4: 'ho', 6: 'ho', 8: 'cr s', 10: 'ho', 12: 's', 13: 's'},
       {0: 'k', 4: 'k', 6: 'k', 10: 'k', 14: 'k', 15: 'k'})        # last chorus: snare, snare, kick, kick
X4 = E8(OK, CS, OK, OK, CS, OK, CS, ('', 'k'))
Y1 = E8(CS, OK, ('ho s', ''), OK, ('ho s', ''), OK, ('ho s', ''), OK)          # snare on the beat
Y2 = E8(('ho s', ''), OK, ('ho s', ''), OK, ('s t3', ''), ('s t3', ''), ('s t3', ''), ('cr', 'k'))


# stabs: crash + snare on 2 and 4, crash + kick on 3 (P adds the crash push on the 'and' of 4)
def STAB(one='', push=True, end=None):
    h = {4: 'cr s', 8: 'cr', 12: 'cr s'}
    f = {2: 'k', 8: 'k', 10: 'k', 14: 'k'}
    if one:
        h[0] = one
    if push:
        h[14] = 'cr'
    if end == 'ss':  # the video's bars 76, 119, 153: snare on the 'and' and 'a' of 4
        h.update({14: 's', 15: 's'})
        del f[14]
    return G(h, f)

P = STAB()
Q = STAB(push=False)
P1 = STAB(one='cr')         # crash on 1 as well
P2 = STAB(end='ss')


# snare runs (the video's bars 60 and 61)
R1 = G({0: 'ho', 2: 's', 3: 's', 4: 's', 5: 's', 6: 'ho', 8: 's', 9: 's', 10: 's', 11: 's', 12: 'ho', 14: 's', 15: 's'},
       {0: 'k', 6: 'k', 12: 'k'})
R2 = G({0: 's', 1: 's', 2: 'ho', 4: 's', 5: 's', 6: 's', 7: 's', 8: 's', 9: 's', 10: 't1', 11: 't1',
        12: 't3', 13: 't3', 14: 'cr'},
       {2: 'k', 14: 'k'})


# second half of the chorus
def Z1(one=''):
    """Rest (or crash) on 1, kick 'and' of 1, crash + snare 2, kick 'and' of 2, crash + kick 3,
    snare on the 'and' and 'a' of 3, kick 4, open hi-hat + kick on the 'and' of 4."""
    h = {4: 'cr s', 8: 'cr', 10: 's', 11: 's', 14: 'ho'}
    if one:
        h[0] = one
    return G(h, {2: 'k', 6: 'k', 8: 'k', 10: 'k', 12: 'k', 14: 'k'})


def Z2(beat3):
    """Snare + kick, snare, kick; open hi-hat, snare; beat 3 given; floor tom (or snare) and crash."""
    b3h, b3f = beat3
    h = {0: 's', 1: 's', 4: 'ho', 6: 's', 7: 's', **b3h}
    f = {0: 'k', 2: 'k', 4: 'k', 6: 'k', 8: 'k', **b3f, 12: 'k', 14: 'k'}
    return h, f

def ZT():   # beat 3: snare, snare, high tom, high tom; beat 4: floor tom, floor tom, crash
    h, f = Z2(({8: 's', 9: 's', 10: 't1', 11: 't1'}, {10: 'k'}))
    h.update({12: 't3', 13: 't3', 14: 'cr'})
    return G(h, f)

def ZS():   # beat 3: snare sixteenths; beat 4: snare, snare, crash
    h, f = Z2(({8: 's', 9: 's', 10: 's', 11: 's'}, {10: 'k'}))
    h.update({12: 's', 13: 's', 14: 'cr'})
    return G(h, f)


# tom groove: floor tom + kick, snare + floor tom on 2, high tom pickup
def TOMS(one, four):
    h = {0: one, 2: 't3', 4: 's t3', 6: 't3', 7: 't1', 8: 't3', 10: 't3', **four}
    f = {0: 'k', 2: 'k', 8: 'k', 10: 'k'}
    return G(h, f)

T1 = TOMS('cr', {12: 't3', 14: 's t3'})
T2 = TOMS('t3', {12: 'cr s', 14: 's', 15: 's'})
T3 = TOMS('cr', {12: 's t3', 14: 't3', 15: 't1'})
T4 = TOMS('cr', {12: 'cr s'})
T5 = TOMS('t3', {12: 'cr s'})
T6 = G({0: 't3', 2: 't3', 4: 's t3', 6: 't3', 8: 't3', 10: 's:fl', 12: 's:fl'},
       {0: 'k', 2: 'k', 8: 'k', 14: 'k'})

W = G({0: 't3', 2: 't3', 4: 's t3', 6: 't3', 8: 't3', 10: 's', 11: 's', 12: 's', 13: 's', 14: 's', 15: 's'},
      {0: 'k', 2: 'k', 6: 'k', 8: 'k'})                            # into the quiet bridge

REST = dict(hands=['1 r'], feet=['1 r'])


# ---- bridge build: snare sixteenths ----
def ROLL(hp=False):
    return G({i: 's>' if i % 4 == 0 else 's' for i in range(16)},
             {0: 'k hp' if hp else 'k', 4: 'k', 8: 'k', 12: 'k'})

ROLL_TOMS = G({**{i: 's>' if i % 4 == 0 else 's' for i in range(10)}, 10: 't1', 11: 't1', 12: 't2', 13: 't2', 14: 't3'},
              {0: 'k', 4: 'k', 8: 'k', 12: 'k', 15: 'k'})
ROLL_CRASH = G({**{i: 's>' if i in (0, 4, 8) else 's' for i in range(14)}, 14: 'cr'},
               {0: 'k', 4: 'k', 8: 'k', 12: 'k', 14: 'k'})

FINAL = dict(hands=['4 cr', '2. r'], feet=['4 k', '2. r'])


SECTIONS = [
    ('Intro',        [HH(), HH(), HH(), HH(), HH(kick=(4, 12)), HH(kick=(4, 12)), HHS()]),          # video 8-14
    ('Verse 1',      [V(K_A, crash=True), V(K_B), V(K_A), V(K_B), V(K_A), V(K_B), V(K_A, fill=True),
                      V(K_D, crash=True), V(K_C), V(K_D), V(K_C), V(K_D), V(K_C), V(K_G, fill=True),
                      V(K_D, crash=True), V(K_C), V(K_D), V(K_C), V(K_D), V(K_C), V(K_G, fill=True)]),  # 15-35
    ('Interlude',    [V(K_E, crash=True), V(K_F), V(K_E), V(K_F), V(K_E), V(K_F), V(K_E, fill=True)]),  # 36-42
    ('Verse 2',      [V(K_D, crash=True), V(K_C), V(K_D), V(K_C), V(K_D), V(K_C), V(K_G, fill=True),
                      V(K_D, crash=True), V(K_C), V(K_D), V(K_C), V(K_G)]),                          # 43-54
    ('Pre-chorus',   [V(K_G, open_from=8), BR]),                                                     # 55-56
    ('Chorus',       [X1, X2, Q, R1, R2, Q, Y1, Y2,
                      P, Q, Z1('cr'), ZT(), P, P, Z1(), ZS(), P, P, P, P2, T1, T2]),                 # 57-78
    ('Interlude',    [V(K_E, crash=True), V(K_F), V(K_E), V(K_F), V(K_E), V(K_F), V(K_E, fill=True)]),  # 79-85
    ('Verse 3',      [V(K_D, crash=True), V(K_C), V(K_D), V(K_C), V(K_D), V(K_C), V(K_G, fill=True),
                      V(K_D, crash=True), V(K_C), V(K_D), V(K_C), V(K_G)]),                          # 86-97
    ('Pre-chorus',   [V98(), BR]),                                                                   # 98-99
    ('Chorus 2',     [X1, X2, Q, R1, R2, Q, Y1, Y2,
                      P1, P, Z1(), ZT(), P, P, Z1(), ZS(), P, P, P, P2, T3, W]),                     # 100-121
    ('Drums out',    [REST] * 7),                                                                    # 122-128
    ('Bridge',       [HH(acc=(0, 4, 8, 12)), HH(acc=(0, 4, 8, 12)), HH(acc=(0, 4, 8, 12), open_from=8),
                      HH(acc=(0, 4, 8, 12), open_from=0, last_quarter=True)]),                       # 129-132
    ('Build',        [ROLL(hp=True), ROLL(), ROLL_TOMS]),                                            # 133-135
    ('Last chorus',  [X1, X3, X1, X4, ROLL(), ROLL_CRASH,
                      P, P, Z1(), ZS(), P, P, Z1(), ZT(), P, P, P, P2]),                             # 136-153
    ('Outro',        [T4, T5, T5, T6]),                                                              # 154-157
    ('End',          [FINAL]),                                                                       # 158
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 158 - FIRST + 1, len(measures)

BPM = 158
BAR = 240 / BPM
START = 11.43  # video time of our bar 1 (the video's bar 8)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'everlong-full',
    'title': 'Everlong · Full Score',
    'difficulty': 6,
    'style': 'Rock',
    'description': ("The whole of Everlong from where the drums come in, at 158 BPM: a sixteenth-note hi-hat "
                    "played with both hands, the snare taking the hi-hat's place on 2 and 4 and the kick "
                    "moving to the 'and' of 4 and of 1. The chorus switches to eighth notes with crash + snare "
                    "every three eighths, snare runs, crash pushes on the 'and' of 4 and a floor-tom groove. "
                    "A quiet bridge with the drums out builds back up on the hi-hat and snare sixteenths. "
                    "Practise the Everlong lessons before this one."),
    'focus': ['Whole-song form', 'Two-handed sixteenth hi-hat', 'Crash + snare every three eighths'],
    'tempo': {'bpm': BPM, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Everlong', 'artist': 'Foo Fighters', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=4AggxesLc1k',
        'map': [
            {'t': t(1), 'section': 'Intro', 'play': 'Sixteenth hi-hats, accents on 2 and 4; kick on 2 and 4 from bar 5'},
            {'t': t(8), 'section': 'Verse', 'play': "Two-handed sixteenth hi-hat, snare 2 and 4; kick on the 'and' of 4 and of 1 from bar 15"},
            {'t': t(29), 'section': 'Interlude', 'play': 'Kick on every beat; snare fill on the end of bar 35'},
            {'t': t(36), 'section': 'Verse 2', 'play': "Verse groove; open hi-hat and snare run into the chorus (bars 48-49)"},
            {'t': t(50), 'section': 'Chorus', 'play': 'Eighth notes, crash + snare every three eighths; snare runs; crash stabs and pushes; floor-tom groove (bars 70-71)'},
            {'t': t(72), 'section': 'Interlude', 'play': 'Kick on every beat'},
            {'t': t(79), 'section': 'Verse 3', 'play': 'Verse groove; into the chorus (bars 91-92)'},
            {'t': t(93), 'section': 'Chorus 2', 'play': 'As the first chorus; floor-tom fill into the bridge (bar 114)'},
            {'t': t(115), 'section': 'Bridge', 'play': 'Drums out for seven bars'},
            {'t': t(122), 'section': 'Bridge', 'play': 'Sixteenth hi-hats, opening up; snare sixteenths build (bars 126-128)'},
            {'t': t(129), 'section': 'Last chorus', 'play': 'Crash + snare every three eighths; snare build; stabs and pushes'},
            {'t': t(147), 'section': 'Outro', 'play': 'Floor-tom groove, flams on the snare (bar 150)'},
            {'t': t(151), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's36e-everlong-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
