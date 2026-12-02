#!/usr/bin/env python3
"""Full Livin' On A Prayer score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=aMqfqDeUo0Q (marked 122 BPM, 110 bars).
Writes patterns/s20f-livin-on-a-prayer-full.json; then run
tools/livin-on-a-prayer-lessons.py for the four lessons.

Reading of the video's notation: x on the top line = hi-hat, circled x on a
ledger line = crash, o above the hi-hat = open hi-hat, <HH open> = loose hi-hat
(written here as half-open), notes on the 4th line and 2nd space = mid tom and
floor tom. The score repeats the verse, pre-chorus and chorus; the second time
it skips the two interlude bars (bars 46-47) and goes on to the hits. Both
passes are written out here.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def feet8(kicks):
    """Kick on the given eighth-note slots (0-7), as quarters where possible."""
    out = []
    for b in range(4):
        a, c = 2 * b in kicks, 2 * b + 1 in kicks
        if not c:
            out.append('4 k' if a else '4 r')
        else:
            out += ['8 k' if a else '8 r', '8 k']
    return out


def G(kicks=(0, 4), snares=(2, 6), crash=False, hat='hh', over=None):
    """Eighth-note groove: hi-hat on every eighth, kick and snare on the given slots."""
    over = over or {}
    hands = []
    for i in range(8):
        h = 'cr' if crash and i == 0 else hat
        hands.append(over.get(i, f'8 {h} s' if i in snares else f'8 {h}'))
    return dict(hands=hands, feet=feet8(set(kicks)))


AND4 = (0, 4, 7)          # kick 1, 3 and the 'and' of 4
AND3 = (0, 4, 5)          # kick 1, 3 and the 'and' of 3
CHORUS = (0, 3, 4)        # kick 1, the 'and' of 2, and 3

# ---- intro ----
def snare_fill():         # bar 1: rests, sixteenths and eighths on the snare
    return dict(hands=['4 r', '4 r', '16 s', '16 s', '16 s', '16 s', '8 s', '8 s'], feet=['1 r'])

def intro_fill():         # bar 13: snare and kick in turns, flam on 4
    return dict(hands=['8 hf s', '8 r', '8 r', '8 hf s', '8 r', '8 r', '4 s:fl'],
                feet=['8 r', '8 k', '8 k', '8 r', '8 k', '8 k', '4 r'])

INTRO_GROOVE = [G(AND4, crash=True, hat='hf'), G(hat='hf'), G(AND4, hat='hf'), G(hat='hf'),
                G(AND4, crash=True, hat='hf'), G(hat='hf'), G(AND4, crash=True, hat='hf'), G(hat='hf'),
                G(AND4, crash=True, hat='hf'), G(hat='hf'), G(crash=True, hat='hf'), intro_fill()]

# ---- verse ----
def open4():              # bar 21: kick on the 'and' of 3, open hi-hat + snare on 4
    return dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '4 ho s'], feet=feet8({0, 4, 5}))

def verse_pickup():       # bar 29: snare on the 'and' of 3, 4 and the 'and' of 4
    return G(snares=(2, 5, 6, 7))

VERSE = [G(crash=True), G(), G(), G(AND3), G(), G(), G(), open4(),
         G(crash=True), G(), G(), G(), G(), G(), G(), verse_pickup()]

# ---- pre-chorus ----
def stop_bar():           # bar 35: groove, kick on 3, snare + floor tom on 4
    return dict(hands=['8 hf', '8 hf', '8 hf s', '8 hf', '4 hf', '4 s t3'], feet=['4 k', '4 r', '4 k', '4 r'])

TRIPLET = {'tuplet': '3:2', 'notes': ['4 t2 t3'] * 3}

def triplet_fill():       # bar 37: quarter-note triplets on mid + floor tom, flam on 4
    return dict(hands=[TRIPLET, '4 t2 t3', '4 s:fl'], feet=['1 r'])

def three_four():         # bar 94: the same triplets in a 3/4 bar
    return dict(timeSignature='3/4', hands=[TRIPLET, '4 t2 t3'], feet=['2. r'])

PRE = [G(crash=True, hat='hf'), G(hat='hf'), G(crash=True, hat='hf'), G(AND3, hat='hf'),
       G(crash=True, hat='hf'), stop_bar(), G(crash=True, hat='hf'), triplet_fill()]

# ---- chorus ----
def C(crash=False, kicks=CHORUS, **kw):
    return G(kicks, crash=crash, hat='hf', **kw)

CHORUS1 = [C(True), C(), C(), C(), C(True), C(), C(True), C(over={7: '8 ho'})]

def int_pickup():         # bar 47: hi-hat on 3, then snare eighths
    return dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 s', '8 s', '8 s'], feet=feet8({0}))

INTERLUDE = [G(AND4, crash=True), int_pickup()]

# ---- hits and guitar solo ----
def hits():               # bar 80: crash hits, push on the 'and' of 2 held through 3
    return dict(hands=['4 cr', '8 s', '4. cr', '4 cr'], feet=['4 k', '8 r', '4. k', '4 k'])

def tom_pickup():         # bar 81: floor tom, high tom, snare
    return dict(hands=['4 r', '4 r', '8 r', '16 t3', '16 t1', '4 s'], feet=['1 r'])

def push(open_end=False): # crash + kick on the 'and' of 2, tied over beat 3
    if open_end:          # bar 88: kick on the 'and' of 3, open hi-hat + snare on 4
        return dict(hands=['8 cr', '8 hf', '8 hf s', '4 cr', '8 r', '4 ho s'],
                    feet=['4 k', '8 r', '4 k', '8 k', '4 r'])
    return dict(hands=['8 cr', '8 hf', '8 hf s', '4 cr', '8 hf', '8 hf s', '8 hf'],
                feet=['4 k', '8 r', '4 k', '8 r', '8 r', '8 k'])

def four_floor():         # bar 89: kick on every beat, snare + floor tom on the 'and' of 4
    return dict(hands=['8 hf'] * 7 + ['8 s t3'], feet=['4 k'] * 4)

def build():              # bar 90: snare + floor tom eighths, louder, flam on 4
    return dict(hands=['8 s t3'] * 6 + ['8 s:fl', '8 r'], feet=['2. r', '8 r', '8 k'],
                hairpins=[{'type': '<', 'from': 0, 'to': 5, 'voice': 'hands'}])

SOLO = [G((0, 3, 7), crash=True, hat='hf'), G(AND3, hat='hf'), push(), G(AND3, hat='hf'), push(),
        G(AND3, hat='hf'), push(open_end=True), four_floor(), build()]

PRE3 = [G(crash=True, hat='hf'), G(hat='hf'), G(crash=True, hat='hf'), three_four()]

# ---- last chorus ----
def ending():             # bar 110: groove, then crash + snare on 3 and 4, kick on the 'ands'
    return dict(hands=['8 hf', '8 hf', '8 hf s', '8 hf', '8 cr s', '8 r', '8 cr s', '8 r'],
                feet=feet8({0, 5, 7}))

last = [C(True), C(), C(True), C(kicks=(0, 3, 4, 7)), C(True), C(kicks=AND4), C(True),
        C(kicks=(0, 3, 5, 7), snares=(2, 4, 6)), C(True), C(), C(True), C(kicks=(0, 3, 4, 7)),
        C(True, kicks=AND4), C(kicks=(0, 4, 5, 7)), C(True, kicks=(0, 3, 4, 7)), ending()]
last[0]['timeSignature'] = '4/4'

SECTIONS = [
    ('Intro (snare fill)', [snare_fill()]),
    ('Intro groove',       INTRO_GROOVE),
    ('Verse 1',            VERSE),
    ('Pre-chorus',         PRE),
    ('Chorus',             CHORUS1),
    ('Interlude',          INTERLUDE),
    ('Verse 2',            VERSE),
    ('Pre-chorus',         PRE),
    ('Chorus',             CHORUS1),
    ('Hits',               [hits(), tom_pickup()]),
    ('Guitar solo',        SOLO),
    ('Pre-chorus (3/4 bar)', PRE3),
    ('Last chorus',        last),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 110, len(measures)

score = {
    'format': 1,
    'id': 'livin-on-a-prayer-full',
    'title': "Livin' On A Prayer · Full Score",
    'difficulty': 5,
    'style': 'Arena Rock',
    'description': ("The whole of Livin' On A Prayer, start to finish: the intro and verse grooves, the loose hi-hat "
                    "pre-chorus with its quarter-note triplet fill on the toms, the chorus with a kick on the 'and' "
                    "of 2, the crash hits and pushes of the guitar solo, a snare and floor tom build, and a 3/4 bar "
                    "of triplets into the last chorus. Practise the Livin' On A Prayer lessons before this one."),
    'focus': ['Whole-song form', 'Quarter-note triplets', 'Crash pushes'],
    'tempo': {'bpm': 122, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': "Livin' On A Prayer", 'artist': 'Bon Jovi', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=aMqfqDeUo0Q',
        'map': [
            {'t': 0, 'section': 'Intro', 'play': 'Rests, then a snare fill (bar 1)'},
            {'t': 10, 'section': 'Intro groove', 'play': "Loose hi-hat; crash every two bars; fill into the verse"},
            {'t': 33, 'section': 'Verse', 'play': 'Closed hi-hat groove; open hi-hat on 4 (bar 8)'},
            {'t': 65, 'section': 'Pre-chorus', 'play': 'Loose hi-hat; triplet fill and flam at the end (bar 8)'},
            {'t': 80, 'section': 'Chorus', 'mark': 'C', 'play': "Kick on the 'and' of 2"},
            {'t': 96, 'section': 'Interlude', 'play': 'Closed hi-hat; snare pickup into verse 2'},
            {'t': 100, 'section': 'Verse 2', 'play': 'Closed hi-hat groove'},
            {'t': 131, 'section': 'Pre-chorus', 'play': 'Triplet fill and flam at the end'},
            {'t': 147, 'section': 'Chorus', 'mark': 'C', 'play': "Kick on the 'and' of 2"},
            {'t': 162, 'section': 'Hits', 'play': 'Crash hits with a push, then a tom pickup'},
            {'t': 166, 'section': 'Guitar solo', 'mark': 'I', 'play': "Crash pushes on the 'and' of 2; build fill at the end"},
            {'t': 184, 'section': 'Pre-chorus', 'play': 'Three bars, then a 3/4 bar of triplets'},
            {'t': 191, 'section': 'Last chorus', 'mark': 'C', 'play': 'Crash every two bars to the end'},
        ],
        'sync': {'start': 8.06, 'bpm': 122.92, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's20f-livin-on-a-prayer-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
