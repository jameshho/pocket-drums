#!/usr/bin/env python3
"""Full Boulevard of Broken Dreams (Green Day) score, transcribed from the video's paged score.

Source: https://www.youtube.com/watch?v=78Rnh_yKE3I (DRUMMATE [Lv.04], 83.5 BPM). The
first six bars of the video are guitar only; the drums come in at the video's bar 7 on
"known", so the score starts there: our bar 1 is the video's bar 7, and the video's
bar 90 is our last bar (84). The outro's repeat is written out.
Writes patterns/s24e-boulevard-of-broken-dreams-full.json; then run
tools/boulevard-of-broken-dreams-lessons.py for the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, o over a hi-hat =
open hi-hat, circled x = crash, x on the ledger line = ride (the camera shows the right
hand on the ride in the chorus), "M" after a crash = choke it, small notes before a
snare = flam (one) or drag (two). Chords in the bridge stabs were measured from the
video's pixels: mid tom + floor tom + kick; the build at the end is snare + floor tom + kick.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 7  # video bar of our bar 1

# ---- A: verse, kick 1, 3 and the 'and' of 3; snare 2 and 4 ----
VERSE_FEET = ['4 k', '4 r', '8 k', '8 k', '4 r']

def verse(crash=False):
    return dict(hands=['8 cr' if crash else '8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh'],
                feet=VERSE_FEET)

VERSE_FILL = dict(hands=['8 hh', '8 hh', '4 ho s', '8 cr', '8 cr', '16 s', '16 s', '16 s', '16 s'],
                  feet=VERSE_FEET)  # open hi-hat + snare on 2, crashes on 3, sixteenths on 4

# ---- B: chorus on the ride, kick 1, 'and' of 1, 3, 'and' of 3 ----
def chorus(crash=False, a2=False, k4=False, a4=False):
    """a2 / a4: snare on the 'a' of 2 / of 4; k4: kick on the 'and' of 4."""
    beat2 = ['8 rd s', '16 rd', '16 s'] if a2 else ['8 rd s', '8 rd']
    beat4 = ['8 rd s', '16 rd', '16 s'] if a4 else ['8 rd s', '8 rd']
    return dict(hands=['8 cr' if crash else '8 rd', '8 rd'] + beat2 + ['8 rd', '8 rd'] + beat4,
                feet=['8 k', '8 k', '4 r', '8 k', '8 k'] + (['8 r', '8 k'] if k4 else ['4 r']))

CHORUS_FILL = dict(hands=['8 cr s', '8 cr s', '8 cr s', '8 cr s', '4 cr s', '16 s:dr', '16 t1', '8 t2'],
                   feet=['8 k', '8 k', '8 k', '8 k', '4 k', '4 r'],
                   hairpins=[{'type': '<', 'from': 0, 'to': 4, 'voice': 'hands'}])
CHORUS_STOP = dict(hands=['8 cr', '8 cr s', '8 cr s', '8 cr s', '8 cr s', '8 r', '4 r'],  # choke on 3
                   feet=['8 k', '8 k', '8 k', '8 k', '8 k', '8 r', '4 r'],
                   hairpins=[{'type': '<', 'from': 0, 'to': 4, 'voice': 'hands'}])

# ---- I: bridge on the ride, flams and stabs ----
FLAM_BAR = dict(hands=['8 rd', '8 rd', '8 rd s', '8 rd', '8 rd', '8 rd', '8 s:fl', '8 r'],
                feet=['8 k', '8 k', '4 r', '8 k', '8 k', '8 r', '8 k'])
FLAM_BAR_2 = dict(hands=['8 cr', '8 rd', '8 rd s', '16 rd', '16 s', '8 rd', '8 rd', '8 s:fl', '8 r'],
                  feet=['8 k', '8 k', '4 r', '8 k', '8 k', '8 r', '8 k'])
STABS = dict(hands=['8 t2 t3', '8 t2 t3', '4 r', '8 t2 t3', '8 t2 t3', '4 r'],
             feet=['8 k', '8 k', '4 r', '8 k', '8 k', '4 r'])
STABS_CRASH = dict(hands=['8 t2 t3', '8 t2 t3', '4 r', '8 t2 t3', '8 t2 t3', '8 r', '8 cr s'],
                   feet=['8 k', '8 k', '4 r', '8 k', '8 k', '4 r'])
CRASH8 = dict(hands=['8 cr', '8 cr', '8 cr s', '8 cr', '8 cr', '8 cr', '8 cr s', '8 cr'],
              feet=['8 k', '8 k', '8 r', '8 k', '8 k', '8 k', '8 r', '8 k'])
CRASH_BUILD = dict(hands=['8 cr s', '8 cr s', '8 cr s', '8 cr s', '8 cr s', '8 r', '4 r'],  # choke on 3
                   feet=['8 k', '8 k', '8 k', '8 k', '8 k', '8 r', '4 r'],
                   hairpins=[{'type': '<', 'from': 0, 'to': 4, 'voice': 'hands'}])
REST = dict(hands=['1 r'], feet=['1 r'])
PICKUP = dict(hands=['2 r', '8 r', '8 t1 t3', '8 t2 t3', '8 t2 t3'],
              feet=['2 r', '8 r', '8 r', '8 k', '8 k'])
STAB_BUILD = dict(hands=['8 s t3'] * 8, feet=['8 k'] * 8,
                  hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}])
FINAL = dict(hands=['8 s t3', '8 s t3', '8 s:fl', '8 s:fl', '2 r'],
             feet=['8 k', '8 k', '8 k', '8 k', '2 r'])

SECTIONS = [
    ('Verse 1 (drums in)', [verse(crash=True)] + [verse()] * 10 + [VERSE_FILL]),
    ('Chorus',          [chorus(crash=True), chorus(), chorus(), chorus(a2=True, k4=True),
                         chorus(crash=True), chorus(a2=True, k4=True), chorus(crash=True, k4=True), CHORUS_FILL]),
    ('Interlude',       [verse(crash=True), verse(), verse(), verse()]),
    ('Verse 2',         [verse()] * 13 + [VERSE_FILL]),
    ('Chorus',          [chorus(crash=True), chorus(), chorus(), chorus(a2=True, k4=True),
                         chorus(crash=True), chorus(a2=True, k4=True), chorus(crash=True, k4=True), CHORUS_STOP]),
    ('Interlude',       [verse(crash=True), verse(), verse(), VERSE_FILL]),
    ('Bridge (ride)',   [chorus(crash=True), chorus(k4=True), chorus(a4=True), FLAM_BAR]),
    ('Bridge stabs',    [STABS, FLAM_BAR_2, STABS_CRASH, CRASH8]),
    ('Build and break', [CRASH_BUILD, REST, REST, REST, PICKUP]),
    ('Last chorus',     [chorus(crash=True), chorus(a2=True, k4=True), chorus(crash=True), chorus(a2=True, k4=True),
                         chorus(crash=True), chorus(a2=True, k4=True), chorus(crash=True, k4=True),
                         STAB_BUILD, STAB_BUILD]),
    ('Outro',           [CRASH8] * 11 + [FINAL]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 90 - FIRST + 1, len(measures)

BPM = 83.51
BAR = 240 / BPM
START = 17.33  # video time of our bar 1 (the video's bar 7)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'boulevard-of-broken-dreams-full',
    'title': 'Boulevard of Broken Dreams · Full Score',
    'difficulty': 3,
    'style': 'Rock',
    'description': ("The whole of Boulevard of Broken Dreams from where the drums come in: the hi-hat verse groove "
                    "with an open hi-hat fill, choruses on the ride with extra kicks and a snare on the 'a', a "
                    "bridge of stabs and flams, a break with the drums out, and an outro of crash eighths. "
                    "Practise the Boulevard of Broken Dreams lessons before this one."),
    'focus': ['Whole-song form', 'Ride chorus with extra kicks', 'Stabs, flams and builds'],
    'tempo': {'bpm': 84, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Boulevard of Broken Dreams', 'artist': 'Green Day', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=78Rnh_yKE3I',
        'map': [
            {'t': t(1), 'section': 'Verse', 'mark': 'A', 'play': "Crash on 'known', then the hi-hat groove; open hi-hat fill (bar 12)"},
            {'t': t(13), 'section': 'Chorus', 'mark': 'B', 'play': "Ride, kick on 1 and the 'and' of 1; drag fill (bar 20)"},
            {'t': t(21), 'section': 'Interlude', 'mark': 'I', 'play': 'Verse groove with a crash'},
            {'t': t(25), 'section': 'Verse 2', 'mark': 'A', 'play': 'Verse groove; open hi-hat fill (bar 38)'},
            {'t': t(39), 'section': 'Chorus', 'mark': 'B', 'play': 'Ride chorus; choked crash stop (bar 46)'},
            {'t': t(47), 'section': 'Interlude', 'mark': 'I', 'play': 'Verse groove; open hi-hat fill (bar 50)'},
            {'t': t(51), 'section': 'Bridge', 'mark': 'I', 'play': 'Ride with flams, then tom stabs (bars 55–58)'},
            {'t': t(59), 'section': 'Break', 'mark': 'A', 'play': 'Crash build, three bars out, tom pickup (bar 63)'},
            {'t': t(64), 'section': 'Last chorus', 'mark': 'B', 'play': 'Ride chorus; two-bar snare + floor tom build (bars 71–72)'},
            {'t': t(73), 'section': 'Outro', 'mark': 'O', 'play': 'Crash eighths'},
            {'t': t(84), 'section': 'End', 'play': 'Stabs and two flams'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's24e-boulevard-of-broken-dreams-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
