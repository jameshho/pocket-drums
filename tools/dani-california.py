#!/usr/bin/env python3
"""Full Dani California score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=lQZswHBsaN8 (96 BPM, 113 bars).
Writes patterns/s21e-dani-california-full.json; then run
tools/dani-california-lessons.py for the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, circled x
= open hi-hat, x on the ledger line = crash, diamond on the hi-hat line =
half-open hi-hat (our best reading), "1 2 3" above fills = high, mid, floor tom.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bar(beats, **extra):
    """beats: four (hands, feet) pairs, one per beat."""
    hands, feet = [], []
    for h, f in beats:
        hands += h
        feet += f
    return dict(hands=hands, feet=feet, **extra)


# ---- verse: kick 1 & + 'a' of 2, 3 &; snare 2, 4 and the 'a' of 4 ----
def b1(c='hh', amp='hh'):
    return [f'8 {c}', f'8 {amp}'], ['8 k', '8 k']

def b2(amp='hh'):
    return ['8 hh s', f'16 {amp}', '16 r'], ['8 r', '16 r', '16 k']

B3 = (['8 hh', '8 hh'], ['8 k', '8 k'])
REST4 = ['4 r']
B4 = {
    'n':   ['8 hh s', '16 hh', '16 s'],    # snare on 4 and on the 'a'
    'o':   ['8 hh s', '16 ho', '16 s'],    # open hi-hat on the 'and'
    'oo':  ['8 ho s', '16 ho', '16 s'],    # open hi-hat on 4 and the 'and'
    'dot': ['8. ho s', '16 s'],            # open hi-hat held from 4
    'end': ['8 ho s', '8 ho'],             # open 4 and 'and', no 'a'
    'ss1': ['16 s', '16 s', '8 t1'],       # snare, snare, high tom
}

def V(end='n', crash=False, amp1='hh'):
    return bar([b1('cr' if crash else 'hh', amp1), (b2()[0], b2()[1]), B3, (B4[end], REST4)])

def stop_bar():  # bar 64: groove, flam on 3, rest on 4
    return bar([b1(), b2('ho'), (['4 s:fl'], ['4 r']), (['4 r'], ['4 r'])])

# ---- pre-chorus: open hi-hat eighths ----
def pre_a():     # crash + kick on 1, kick on the 'and' of 3
    return dict(hands=['4 cr', '8 ho s', '8 ho', '8 ho', '8 ho', '8 ho s', '8 ho'],
                feet=['4 k', '4 r', '8 r', '8 k', '4 r'])

def pre_b():     # open hats, kicks on 1 and the 'and' of 3
    return dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 ho', '8 ho s', '8 ho'],
                feet=['8 k', '8 r', '4 r', '8 r', '8 k', '4 r'])

def pre_c():     # like pre_a with snare on the 'a' of 2 and 4
    return dict(hands=['4 cr', '8 ho s', '16 ho', '16 s', '8 ho', '8 ho', '8 ho s', '16 ho', '16 s'],
                feet=['4 k', '4 r', '8 r', '8 k', '4 r'])

def pre_run():   # open hats, then six sixteenths on the snare into the chorus
    return dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho'] + ['16 s'] * 6,
                feet=['8 k', '8 r', '4 r', '8 k', '8 r', '4 r'],
                hairpins=[{'type': '<', 'from': 5, 'to': 10, 'voice': 'hands'}])

# ---- chorus: crash eighths, linear figure on 3 ----
CB3 = (['16 cr', '16 s', '8 cr'], ['16 r', '16 r', '8 k'])

def C(a2='k', end='n'):
    beat2 = (['8 cr s', '16 cr', '16 s' if a2 == 's' else '16 r'],
             ['8 r', '16 r', '16 k' if a2 == 'k' else '16 r'])
    beat4 = {'n': (['8 cr s', '8 cr'], REST4),
             'ss': (['8 cr s', '16 s', '16 s'], REST4),
             'k': (['8 cr s', '16 cr', '16 r'], ['8 r', '16 r', '16 k'])}[end]
    return bar([(['8 cr', '8 cr'], ['8 k', '8 k']), beat2, CB3, beat4])

def C_turn():    # last chorus bar: linear figure on 1 and on 3
    return bar([CB3, (['8 cr s', '16 cr', '16 r'], ['8 r', '16 r', '16 k']), CB3, (['8 cr s', '8 cr'], REST4)])

def chorus8():
    return [C('k'), C('s'), C('k'), C('s', 'ss'), C('k'), C('s'), C('k'), C('k', 'k')]

def sextuplet_fill():  # bar 93
    return dict(hands=['16 cr', '16 s', '8 cr', '8 cr s', '8 cr',
                       {'tuplet': '6:4', 'notes': ['16 s'] * 6},
                       {'tuplet': '6:4', 'notes': ['16 t1', '16 t1', '16 t2', '16 t2', '16 t3', '16 t3']}],
                feet=['16 r', '16 r', '8 k', '4 r', '2 r'],
                hairpins=[{'type': '<', 'from': 5, 'to': 16, 'voice': 'hands'}])

# ---- outro ----
OB2 = (['8 hh s', '16 hh', '16 s'], REST4)

def O(c='cr', b3='hf'):
    return bar([b1(c), OB2, ([f'16 {b3}', '16 s', '8 hh'], ['16 r', '16 r', '8 k']), (['8 hh s', '8 hh'], REST4)])

def O_kick():    # bar 97: kick on the 'a' of 2 and the 'e' of 4
    return bar([b1(), b2(), (['16 hh', '16 s', '8 hh'], ['16 r', '16 r', '8 k']),
                (['16 hh s', '16 r', '8 hh'], ['16 r', '16 k', '8 r'])])

def O_push():    # bar 101: crash + kick on the 'a' of 2 and of 4
    push = (['8 hh s', '16 hh', '16 cr'], ['8 r', '16 r', '16 k'])
    return bar([b1(), push, (['16 r', '16 s', '8 hh'], ['16 r', '16 r', '8 k']), push])

def O_fill(last='t3', b1_hats=False):  # bars 102 and 106: snare, high tom, floor tom, floor tom / crash
    if b1_hats:  # bar 106
        beat1 = (['16 hh', '16 s', '16 hh', '16 r'], ['16 k', '16 r', '16 k', '16 k'])
        beat3 = (['16 hf', '16 s', '8 hh'], ['8 r', '8 k'])
    else:        # bar 102
        beat1 = (['16 r', '16 s', '16 hh', '16 r'], ['8 r', '16 k', '16 k'])
        beat3 = (['8 hh', '8 hh s'], ['8 k', '8 r'])
    return bar([beat1, OB2, beat3, (['16 s', '16 t1', '16 t3', f'16 {last}'], REST4)])

def ending():    # bar 112: groove, snare-high-mid tom triplet, floor tom on 4
    return dict(hands=['8 cr', '8 hh', '8 hh s', '16 hh', '16 s',
                       {'tuplet': '3:2', 'notes': ['8 s', '8 t1', '8 t2']}, '4 t3'],
                feet=['8 k', '8 k', '4 r', '2 r'])

FINAL = dict(hands=['4 cr>', '2. r'], feet=['4 k', '2. r'])

INTRO = [dict(hands=['4 hh', '4 r', '4 hh', '4 r'], feet=['1 r']),
         # count-in; the snare drag into bar 3 sits at the end of bar 2
         dict(hands=['4 hh', '4 hh', '4 hh', '8. hh', '32 (s)', '32 (s)'], feet=['1 r'])]

SECTIONS = [
    ('Intro (hi-hat count-in)', INTRO),
    ('Verse 1',      [V(), V('dot'), V(crash=True), V('oo'), V(), V(), V(crash=True), V('o'),
                      V(), V(), V(), V('oo'), V(), V('end'), V(crash=True), V('oo'),
                      V(), V(), V(), V('oo'), V()]),
    ('Pre-chorus',   [pre_a(), pre_run()]),
    ('Chorus',       chorus8() + [C_turn()]),
    ('Verse 2',      [V(crash=True), V('o'), V(), V('ss1'), V(crash=True), V('o'), V(), V(), V(), V('o'), V()]),
    ('Pre-chorus',   [pre_a(), pre_run()]),
    ('Chorus',       chorus8() + [C_turn()]),
    ('Verse 3',      [V(crash=True), V('o'), V(), V(), V(amp1='ho'), V(), V(), stop_bar(),
                      V(crash=True), V('o'), V(), V(), V(), V('o'), V()]),
    ('Pre-chorus (long)', [pre_a(), pre_b(), pre_c(), pre_run()]),
    ('Chorus',       chorus8() + [C_turn()] + chorus8() + [sextuplet_fill()]),
    ('Outro',        [O(), O('hh'), O(), O_kick(), O(), O('hh'), O(), O_push(), O_fill(),
                      O(), O('hh'), O(), O_fill('cr', b1_hats=True), O(), O('hh'),
                      O(b3='hh'), O(b3='hh'), O(b3='hh'), ending(), FINAL]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 113, len(measures)

score = {
    'format': 1,
    'id': 'dani-california-full',
    'title': 'Dani California · Full Score',
    'difficulty': 5,
    'style': 'Rock',
    'description': ("The whole of Dani California, start to finish: the sixteenth-note kick and snare verse groove "
                    "with open hi-hats, open hi-hat pre-choruses with a snare run, the crash-ridden chorus with its "
                    "linear figure on 3, a sextuplet fill around the toms and the outro fills. Practise the Dani "
                    "California lessons before this one."),
    'focus': ['Whole-song form', 'Sixteenth-note kicks', 'Fills into each section'],
    'tempo': {'bpm': 96, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Dani California', 'artist': 'Red Hot Chili Peppers', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=lQZswHBsaN8',
        'map': [
            {'t': 0, 'section': 'Intro', 'play': 'Hi-hat count-in, snare drag into the verse'},
            {'t': 8, 'section': 'Verse', 'play': "Verse groove; open hi-hats at phrase ends"},
            {'t': 60, 'section': 'Pre-chorus', 'play': 'Open hi-hat eighths, snare run (bar 2)'},
            {'t': 65, 'section': 'Chorus', 'play': 'Crash eighths with the linear figure on 3'},
            {'t': 88, 'section': 'Verse 2', 'play': 'Verse groove; snare-snare-tom fill (bar 4)'},
            {'t': 115, 'section': 'Pre-chorus', 'play': 'Open hi-hat eighths, snare run (bar 2)'},
            {'t': 120, 'section': 'Chorus', 'play': 'Crash eighths with the linear figure on 3'},
            {'t': 143, 'section': 'Verse 3', 'play': 'Verse groove; flam and stop (bar 8)'},
            {'t': 180, 'section': 'Pre-chorus', 'play': 'Four bars of open hi-hats, snare run (bar 4)'},
            {'t': 190, 'section': 'Last chorus', 'play': 'Double chorus, sextuplet fill at the end'},
            {'t': 235, 'section': 'Outro', 'play': 'Half-open hi-hat on 3; snare-tom fills'},
            {'t': 283, 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': 3.01, 'bpm': 96, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's21e-dani-california-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
