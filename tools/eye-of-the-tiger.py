#!/usr/bin/env python3
"""Full Eye of the Tiger score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=gpYDVEsuXio (108.7 BPM, 99 bars).
Writes patterns/s15f-eye-of-the-tiger-full.json; then run
tools/eye-of-the-tiger-lessons.py for the four lessons.

The video's score uses repeat signs (the pre-chorus and chorus are played
twice, with a first and a second ending, and the outro twice); the score
cursor plays them out in order, and so does this score. The video cuts out
one second into a third pass of the outro, so the score ends with the last
full bar (99).

Reading of the video's notation: M over a crash = choke it (stop it with the
hand right after the hit), o over a hi-hat = open hi-hat, a stem with no
notehead inside a beam = a rest.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

FEET4 = ['4 k', '4 k', '4 k', '4 k']                  # four on the floor
HALF1 = ['8 hh', '8 hh', '8 hh s', '8 hh']            # beats 1-2 of the groove


# ---- intro stabs: choked crash + kick, spaced a dotted eighth apart ----
STAB34 = (['8 cr>', '16 r', '16 cr>', '8 r', '8 cr>'],  # 3, the 'a' of 3, the 'and' of 4
          ['8 k', '16 r', '16 k', '8 r', '8 k'])

def stab(on1=True):
    head = (['8 cr>', '8 r', '4 r'], ['8 k', '8 r', '4 r']) if on1 else (['2 r'], ['2 r'])
    return dict(hands=head[0] + STAB34[0], feet=head[1] + STAB34[1])

STAB_AND3 = dict(hands=['2 r', '8 r', '8 cr>', '16 r', '16 cr>', '8 r'],  # the 'and' of 3, the 'e' of 4
                 feet=['2 r', '8 r', '8 k', '16 r', '16 k', '8 r'])
HOLD = dict(hands=['1 r'], feet=['1 r'])  # the last stab is held over the bar line


# ---- groove: 8th hi-hat, kick on every beat, snare 2 & 4 ----
def G(crash=False, end='n'):
    first = '8 cr' if crash else '8 hh'
    last = '8 ho' if end == 'o' else '8 hh'   # open hi-hat on the 'and' of 4
    return dict(hands=[first] + HALF1[1:] + ['8 hh', '8 hh', '8 hh s', last], feet=FEET4)

def GC():
    return G(crash=True)

def groove(n, crash=True):
    """n bars of groove, crash on the first."""
    return [G(crash=crash)] + [G() for _ in range(n - 1)]


# ---- fills ----
CRASH_ON_4 = dict(hands=HALF1 + ['8 hh', '16 s', '16 s', '4 cr'], feet=FEET4)          # bar 16
SNARE_TOM = dict(hands=HALF1 + ['8 hh', '8 hh', '16 s', '16 s', '8 t1'], feet=FEET4)    # bar 18
SNARE_TOM_OPEN = dict(hands=HALF1 + ['8 hh', '8 ho', '16 s', '16 s', '8 t1'], feet=FEET4)  # bar 83
VERSE_FILL = dict(hands=HALF1 + ['8 s', '8 t1', '16 s', '16 s', '8 ho'],               # bar 26
                  feet=['4 k', '4 k', '4 k', '8 r', '8 k'])
FLAM4 = dict(hands=HALF1 + ['8 hh', '8 hh', '4 s:fl'], feet=FEET4)                     # bar 34
FLAM4_HAT = dict(hands=HALF1 + ['8 hh', '8 hh', '8 s:fl', '8 hh'], feet=FEET4)         # bar 72

def chorus_fill(kick=True):  # bars 42, 60 (with kick), 81 (snare and toms only)
    return dict(hands=['16 s', '16 s', '16 r', '16 s', '16 s', '16 t1', '8 t2', '4 s:fl', '4 r'],
                feet=['4 k', '4 k', '4 k', '4 r'] if kick else ['1 r'])

QUARTERS = dict(hands=['4 r', '4 s', '4 r', '4 s'], feet=FEET4)          # kick and snare only
QUARTERS_OPEN = dict(hands=['4 r', '4 s', '4 r', '8 s', '8 ho'], feet=FEET4)
OUTRO_FIG = dict(hands=HALF1 + ['8 hh', '8 r', '8 s:fl', '8 r'],          # bars 91 and 99
                 feet=['4 k', '4 k', '8 k', '8 k', '8 r', '8 k'])


def pre_chorus():   # 8 bars: also the music of verse 2
    return groove(7) + [FLAM4]

def chorus():       # 8 bars
    return [GC(), G(), G(), G(end='o'), G(), G(), G(), chorus_fill()]

def outro():        # 8 bars, played twice
    return [GC(), G(), G(), G(), GC(), G(), G(), OUTRO_FIG]


SECTIONS = [
    ('Intro (stabs)',  [stab(), stab(False), stab(False), HOLD, stab(), STAB_AND3, stab(), HOLD]),
    ('Intro groove',   groove(7) + [CRASH_ON_4, GC(), SNARE_TOM]),
    ('Verse 1',        groove(4) + [G(), G(), G(), VERSE_FILL]),
    ('Pre-chorus',     pre_chorus()),
    ('Chorus',         chorus()),
    ('Break',          [QUARTERS, QUARTERS_OPEN]),
    ('Verse 2',        pre_chorus()),
    ('Chorus',         chorus()),
    ('Break',          [QUARTERS, QUARTERS, G(), G(end='o')]),
    ('Verse 3',        groove(7) + [FLAM4_HAT]),
    ('Last chorus',    [GC(), G(), G(), G(end='o'), G(), G(), G(), G(), chorus_fill(kick=False),
                        GC(), SNARE_TOM_OPEN]),
    ('Outro (fade)',   outro() + outro()),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'f'
measures[8]['dynamic'] = 'mf'
assert len(measures) == 99, len(measures)

score = {
    'format': 1,
    'id': 'eye-of-the-tiger-full',
    'title': 'Eye of the Tiger · Full Score',
    'difficulty': 4,
    'style': 'Rock',
    'description': ("The whole of Eye of the Tiger, start to finish: the choked crash and kick stabs of the intro, "
                    "then a four-on-the-floor groove with the snare on 2 and 4 through the verses, pre-choruses and "
                    "choruses. Each section ends in a short fill: sixteenths on the snare and toms, flams on beat 3 "
                    "or 4, open hi-hats on the 'and' of 4. The outro repeats and fades. Practise the Eye of the "
                    "Tiger lessons before this one."),
    'focus': ['Whole-song form', 'Choked crash stabs', 'Fills into each section'],
    'tempo': {'bpm': 109, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Eye of the Tiger', 'artist': 'Survivor', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=gpYDVEsuXio',
        'map': [
            {'t': 10, 'section': 'Intro', 'mark': 'I', 'play': 'Stabs: choked crash + kick (bars 1–8)'},
            {'t': 27, 'section': 'Intro groove', 'mark': 'I', 'play': 'Four on the floor; fills in bars 16 and 18'},
            {'t': 49, 'section': 'Verse', 'mark': 'A', 'play': 'Groove; snare-tom fill with open hi-hat (bar 26)'},
            {'t': 67, 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Groove; flam on 4 (bar 34)'},
            {'t': 85, 'section': 'Chorus', 'mark': 'C', 'play': 'Groove; snare-tom fill and flam (bar 42)'},
            {'t': 102, 'section': 'Break', 'mark': 'C', 'play': 'Kick and snare quarter notes'},
            {'t': 107, 'section': 'Verse 2', 'mark': 'B', 'play': 'Groove; flam on 4 (bar 52)'},
            {'t': 124, 'section': 'Chorus', 'mark': 'C', 'play': 'Groove; snare-tom fill and flam (bar 60)'},
            {'t': 142, 'section': 'Break', 'mark': 'C', 'play': 'Kick and snare quarters, then groove'},
            {'t': 151, 'section': 'Verse 3', 'mark': 'A', 'play': 'Groove; flam on 4 (bar 72)'},
            {'t': 169, 'section': 'Last chorus', 'mark': 'C', 'play': 'Groove; snare-tom fill without kick (bar 81)'},
            {'t': 193, 'section': 'Outro', 'mark': 'O', 'play': 'Groove; kick-flam-kick figure (bars 91 and 99), fade'},
        ],
        'sync': {'start': 9.61, 'bpm': 108.72, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's15f-eye-of-the-tiger-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
