#!/usr/bin/env python3
"""Full Get Lucky score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=t1NiwohhJsw (116 BPM, 118 bars).
The video's score has two repeats: the second interlude (8 bars, played twice)
and the outro (the video fades out early in its second time through). Both
are written out here, so the bar numbers follow the recording.
Writes patterns/s05f-get-lucky-full.json; then run
tools/get-lucky-lessons.py for the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, x on the
ledger line above the staff = ride (the drummer moves to the ride there),
circled x = crash, note above the snare = high tom, note below it = floor tom.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Beats 3-4 of the fill bars; the cymbal + kick on 3 stays, then the fill.
FILLS = {
    'A': ['16 s', '16 s', '8 s', '8 t1'],          # snare 'and', 'a', 4, high tom on the 'and'
    'B': ['16 s', '16 s', '16 s', '16 s', '8 t1'],  # four sixteenths on the snare, high tom
    'C': ['8 s', '8 s', '16 s', '16 s'],            # snare 'and', 4, 'and', 'a' (the drill's pickup)
    'D': ['8 t1', '16 s', '16 s', '8 t3'],          # high tom, two snares, floor tom
}


def G(c='hh', crash=False, fill=None):
    """Main groove: eighth notes on c, kick 1 and 3, snare 2 and 4."""
    first = 'cr' if crash else c
    hands = [f'8 {first}', f'8 {c}', f'8 {c} s', f'8 {c}', f'8 {c}']
    hands += FILLS[fill] if fill else [f'8 {c}', f'8 {c} s', f'8 {c}']
    return dict(hands=hands, feet=['4 k', '4 r', '4 k', '4 r'])


def GC(c='hh', fill=None):
    return G(c, crash=True, fill=fill)


def quiet():     # breakdown: hi-hat on 2 and 4 only
    return dict(hands=['4 r', '4 hh', '4 r', '4 hh'], feet=['1 r'])


def quiet_fill():  # last breakdown bar: snare eighths, two sixteenths, high tom
    return dict(hands=['4 r', '4 hh', '8 s', '8 s', '16 s', '16 s', '8 t1'], feet=['1 r'])


def eight(c='hh', fill='B', crashes=(0,)):
    """Eight-bar phrase: crash on the bars in crashes, fill in bar 8."""
    return [GC(c) if i in crashes else G(c) for i in range(7)] + [G(c, fill=fill)]


INTERLUDE = [GC('rd'), G('rd'), G('rd'), G('rd'), GC('rd'), G('rd'), G('rd'), G('rd', fill='A')]
PRE_CHORUS = eight(fill='C', crashes=(0, 4))

SECTIONS = [
    ('Intro (ride)',      eight('rd', fill='A')),
    ('Verse 1',           eight(fill='B')),
    ('Pre-chorus',        PRE_CHORUS),
    ('Chorus',            [GC(), G(), G(), G(), GC(), G(), G(), G(fill='A'), GC(), G(), G(), G()]),
    ('Interlude',         [GC(), G(), G(), G(fill='D')]),
    ('Verse 2',           eight(fill='B')),
    ('Pre-chorus',        PRE_CHORUS),
    ('Chorus',            [GC(), G(), G(), G()]),
    ('Breakdown',         [quiet()] * 7 + [quiet_fill()]),
    ('Interlude (ride)',  INTERLUDE + INTERLUDE),
    ('Pre-chorus',        PRE_CHORUS),
    ('Chorus',            [GC(), G(), G(), G(), GC(), G(), G(), G(fill='A'),
                           GC(), G(), G(), G(), GC(), G(), G(), G(fill='D')]),
    ('Outro (ride)',      eight('rd', fill='A')),
    ('Outro again (fades out)', [GC('rd'), G('rd')]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 118, len(measures)

BAR = 240 / 116.03
START = 5.77  # video time of bar 1
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'get-lucky-full',
    'title': 'Get Lucky · Full Score',
    'difficulty': 3,
    'style': 'Disco Funk',
    'description': ("The whole of Get Lucky, start to finish: the eighth-note groove on the ride in the intro, "
                    "interlude and outro and on the hi-hat everywhere else, a crash every four bars, a different "
                    "snare and tom pickup at the end of each eight-bar phrase, and a quiet breakdown with the "
                    "hi-hat on 2 and 4. Practise the Get Lucky lessons before this one."),
    'focus': ['Whole-song form', 'Pickups into each phrase', 'Hi-hat to ride and back'],
    'tempo': {'bpm': 116, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Get Lucky', 'artist': 'Daft Punk', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=t1NiwohhJsw',
        'map': [
            {'t': t(1), 'section': 'Intro', 'mark': 'I', 'play': 'Ride groove; snare-tom pickup (bar 8)'},
            {'t': t(9), 'section': 'Verse', 'mark': 'A', 'play': 'Hi-hat groove; four-snare pickup (bar 8)'},
            {'t': t(17), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Crash every 4 bars; snare pickup (bar 8)'},
            {'t': t(25), 'section': 'Chorus', 'mark': 'C', 'play': 'Groove, 12 bars; snare-tom pickup (bar 8)'},
            {'t': t(37), 'section': 'Interlude', 'mark': 'I', 'play': 'Groove; tom pickup (bar 4)'},
            {'t': t(41), 'section': 'Verse 2', 'mark': 'A', 'play': 'Hi-hat groove; four-snare pickup (bar 8)'},
            {'t': t(49), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Crash every 4 bars; snare pickup (bar 8)'},
            {'t': t(57), 'section': 'Chorus', 'mark': 'C', 'play': 'Groove, 4 bars'},
            {'t': t(61), 'section': 'Breakdown', 'mark': 'C', 'play': 'Hi-hat on 2 and 4; fill back in (bar 8)'},
            {'t': t(69), 'section': 'Interlude', 'mark': 'I', 'play': 'Ride groove, 8 bars twice'},
            {'t': t(85), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Crash every 4 bars; snare pickup (bar 8)'},
            {'t': t(93), 'section': 'Last chorus', 'mark': 'C', 'play': 'Groove, 16 bars; tom pickup to end'},
            {'t': t(109), 'section': 'Outro', 'mark': 'O', 'play': 'Ride groove until the fade'},
        ],
        'sync': {'start': START, 'bpm': 116.03, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's05f-get-lucky-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
