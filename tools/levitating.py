#!/usr/bin/env python3
"""Full Levitating score, transcribed from the video's score.

Source: https://www.youtube.com/watch?v=KvWTOEVOeno (103 BPM, 86 bars).
Writes patterns/s02f-levitating-full.json; then run
tools/levitating-lessons.py for the four lessons.
"""
import json, pathlib

def cym(c):  # 8 eighth-note cymbal hits, the first one may be a crash
    return c

def groove(cymbal='hh', crash=False, extra=False):
    """Main groove: kick 1 and 3, snare 2 and 4. extra = also snare on the 'and' of 3."""
    first = 'cr' if crash else cymbal
    hands = [f'8 {first}', f'8 {cymbal}', f'8 {cymbal} s', f'8 {cymbal}',
             f'8 {cymbal}', f'8 {cymbal} s' if extra else f'8 {cymbal}', f'8 {cymbal} s', f'8 {cymbal}']
    return dict(hands=hands, feet=['4 k', '4 r', '4 k', '4 r'])

G  = lambda c='hh': groove(c)
GC = lambda c='hh': groove(c, crash=True)
V  = lambda c='hh': groove(c, extra=True)
REST = lambda: dict(hands=['1 r'], feet=['1 r'])

def stab_pickup():   # rests, then snare + floor tom on the 'and' of 3 and on 4
    return dict(hands=['4 r', '4 r', '8 r', '8 s t3', '4 s t3'], feet=['1 r'])

def build_fill():    # crash + kick, snare/floor-tom build, crash + snare on the 'and' of 3 and 4
    return dict(hands=['8 cr', '8 s t3', '8 s t3', '8 s t3', '8 s t3', '8 cr> s', '4 cr> s'],
                feet=['4 k', '4 r', '2 r'],
                hairpins=[{'type': '<', 'from': 0, 'to': 5, 'voice': 'hands'}])

def chorus_end(c='hh'):  # groove, then snare + floor tom on the 'and' of 3 and 4
    return dict(hands=[f'8 {c}', f'8 {c}', f'8 {c} s', f'8 {c}', f'8 {c}', '8 s t3', '4 s t3'],
                feet=['4 k', '4 r', '4 k', '4 r'])

def stop_bar():      # kick + hat on 1, then rests, snare on 4
    return dict(hands=['8 hh', '8 hh', '4 r', '4 r', '4 s'], feet=['4 k', '4 r', '2 r'])

def tom_fill(c='rd'):  # groove, then high tom, mid tom, floor tom
    return dict(hands=[f'8 {c}', f'8 {c}', f'8 {c} s', f'8 {c}', f'8 {c}', '8 t1', '8 t2', '8 t3'],
                feet=['4 k', '4 r', '4 k', '4 r'])

def snare_tom_build(c='rd'):  # groove, then three snare + floor tom hits getting louder
    return dict(hands=[f'8 {c}', f'8 {c}', f'8 {c} s', f'8 {c}', f'8 {c}', '8 s t3', '8 s t3', '8 s t3'],
                feet=['4 k', '4 r', '4 k', '4 r'],
                hairpins=[{'type': '<', 'from': 4, 'to': 7, 'voice': 'hands'}])

def fill_s_t1_t2():   # groove, then snare, high tom, mid tom
    return dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 s', '8 t1', '8 t2'],
                feet=['4 k', '4 r', '4 k', '4 r'])

def long_build():     # kick on 1, then seven snare + floor tom eighths, getting louder
    return dict(hands=['8 hh'] + ['8 s t3'] * 7, feet=['4 k', '4 r', '2 r'],
                hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}])

def half(crash=False):  # half-time: kick on 1, snare on 3
    return dict(hands=[f'8 {"cr" if crash else "hh"}', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh'],
                feet=['2 k', '2 r'])

def half_end():
    return dict(hands=['8 hh', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh', '4 hh s'], feet=['2 k', '2 r'])

def ending():         # ride + kick, three snare + floor tom hits, crash + kick on 3, rest
    return dict(hands=['8 rd', '8 s t3', '8 s t3', '8 s t3', '4 cr>', '4 r'], feet=['4 k', '4 r', '4 k', '4 r'])

R = 'rd'
SECTIONS = [
    ('Intro',              [REST(), stab_pickup()]),
    ('Verse 1 · A',        [GC(), V(), G(), V()]),
    (None,                 [GC(), V(), G(), V()]),
    ('Pre-chorus · B',     [GC(), V(), GC(), build_fill()]),
    ('Chorus · C',         [GC(), V(), G(), V()]),
    (None,                 [GC(), V(), G(), chorus_end()]),
    ('Verse 2 · A',        [REST(), REST(), REST(), stab_pickup()]),
    (None,                 [GC(), V(), G(), V()]),
    (None,                 [GC(), V(), G(), V()]),
    (None,                 [GC(), V(), G(), stop_bar()]),
    ('Pre-chorus · B',     [GC(), V(), GC(), build_fill()]),
    ('Chorus · C',         [GC(), V(), G(), V()]),
    (None,                 [GC(), V(), G(), chorus_end()]),
    ('Post-chorus · D (ride)', [GC(R), V(R), GC(R), tom_fill()]),
    (None,                 [GC(R), V(R), GC(R), snare_tom_build()]),
    ('Bridge · E',         [GC(), G(), G(), fill_s_t1_t2()]),
    (None,                 [GC(), G(), G(), long_build()]),
    ('Pre-chorus · B (half-time)', [half(True), half(), half(), half_end()]),
    ('Chorus · C (drums out)', [REST(), REST(), REST(), REST()]),
    ('Post-chorus · D (ride)', [GC(R), G(R), GC(R), V(R)]),
    (None,                 [GC(R), G(R), GC(R), build_fill()]),
    ('Outro chorus · C',   [GC(R), V(R), GC(R), ending()]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0 and label:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'

ROOT = pathlib.Path(__file__).resolve().parent.parent

score = {
    'format': 1,
    'id': 'levitating-full',
    'title': 'Levitating · Full Score',
    'difficulty': 3,
    'style': 'Disco Pop',
    'description': "The whole of Levitating, start to finish: main groove with the extra snare on the 'and' of 3, snare + floor-tom builds into each chorus, ride in the post-chorus, a half-time pre-chorus and a drums-out chorus. Practise the Levitating lessons before this one.",
    'focus': ['Whole-song form', 'Build fills', 'Counting rests'],
    'tempo': {'bpm': 103, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Levitating', 'artist': 'Dua Lipa', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=KvWTOEVOeno',
        'map': [
            {'t': 0, 'section': 'Intro', 'play': 'Rest, then the snare + floor-tom pickup'},
            {'t': 10, 'section': 'Verse', 'mark': 'A', 'play': "Groove; extra snare on the 'and' of 3 in every other bar"},
            {'t': 28, 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Groove, then the build (bar 4)'},
            {'t': 38, 'section': 'Chorus', 'mark': 'C', 'play': 'Groove; snare + floor-tom hits to end'},
            {'t': 56, 'section': 'Verse 2', 'mark': 'A', 'play': 'Rest 3 bars, pickup, then the groove; stop at the end'},
            {'t': 94, 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Groove, then the build (bar 4)'},
            {'t': 103, 'section': 'Chorus', 'mark': 'C', 'play': 'Groove; snare + floor-tom hits to end'},
            {'t': 122, 'section': 'Post-chorus', 'mark': 'D', 'play': 'Ride groove; tom fill, then a snare + floor-tom build'},
            {'t': 140, 'section': 'Bridge', 'mark': 'E', 'play': 'Groove; tom fill, then a long build'},
            {'t': 159, 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Half-time: snare on 3'},
            {'t': 168, 'section': 'Chorus, drums out', 'mark': 'C', 'play': 'Rest 4 bars'},
            {'t': 178, 'section': 'Post-chorus', 'mark': 'D', 'play': 'Ride groove, then the build (bar 8)'},
            {'t': 196, 'section': 'Last chorus', 'mark': 'C', 'play': 'Ride groove, then the ending hits'},
        ],
        'sync': {'start': 4.43, 'bpm': 103.08, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's02f-levitating-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
