#!/usr/bin/env python3
"""Full Dance Monkey score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=EAmgEaQ3fCk (98 BPM). The video's
first four bars are rests, so the score starts where the drums come in: our
bar 1 is the video's bar 5 (0:13.6). The video's last two bars are rests after
the final hits, so our last bar (78) is the video's bar 82.
Writes patterns/s11f-dance-monkey-full.json; then run
tools/dance-monkey-lessons.py for the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, x in the
snare space = cross-stick, x or circled x on the ledger line above = crash,
stacked snare + floor-tom heads = snare and floor tom together.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def eighths(cym='hh', first=None, snares=(), kicks=(), extra=None):
    """Eight cymbal eighths. snares / kicks = eighth indexes with a snare / kick;
    extra maps an eighth index to a replacement hand entry (fills)."""
    extra = extra or {}
    hands, feet = [], []
    for i in range(8):
        if i in extra:
            hands.append(f'8 {extra[i]}')
        else:
            c = first if (i == 0 and first) else cym
            hands.append(f'8 {c}' + (' s' if i in snares else ''))
        feet.append('8 k' if i in kicks else '8 r')
    return dict(hands=hands, feet=feet)


REST = lambda: dict(hands=['1 r'], feet=['1 r'])

# ---- verse 1 ----
def v1_sparse():   # hi-hat on 1, the 'and' of 2 and 4, nothing else
    return dict(hands=['4. hh', '8 hh', '4 r', '4 hh'], feet=['1 r'])

def v1_xstick():   # hi-hat eighths, cross-stick on 2 and 4
    return dict(hands=[f'8 hh{" sx" if i in (2, 6) else ""}' for i in range(8)], feet=['1 r'])

def stop(kick=False):  # crash on 1, then the band stops
    return dict(hands=['4 cr', '4 r', '4 r', '4 r'], feet=['4 k', '2. r'] if kick else ['1 r'])

# ---- grooves ----
ROCK_K, ROCK_S = (0, 4), (2, 6)
def rock(crash=False, cym='hh'):   # kick 1 and 3, snare 2 and 4
    return eighths(cym, 'cr' if crash else None, ROCK_S, ROCK_K)

def four(crash=False):             # chorus: four on the floor, no snare
    return eighths('hh', 'cr' if crash else None, (), (0, 2, 4, 6))

def v2(crash=False, backbeat=False):  # verse 2: kick 1 and the 'and' of 2, snare on 4 (and 2)
    return eighths('hh', 'cr' if crash else None, (2, 6) if backbeat else (6,), (0, 3))

# ---- fills ----
def tom_fill():      # chorus end: hi-hat + kick on 3, high tom, mid tom, floor tom
    return eighths('hh', None, (), (0, 2, 4), {5: 't1', 6: 't2', 7: 't3'})

def tom_fill_snare():  # bar 56: rock groove, then high tom, snare + mid tom, floor tom
    return eighths('hh', None, (2,), (0, 4), {5: 't1', 6: 's t2', 7: 't3'})

def crash_fill():    # bar 72: crash eighths, then high tom, mid tom, floor tom
    return eighths('cr', None, (2,), (0, 4), {5: 't1', 6: 't2', 7: 't3'})

def ending():        # bar 78: crash groove, snare + floor tom on 4 and the 'and' of 4
    return eighths('cr', None, (2,), (0, 4), {6: 's t3', 7: 's t3'})

# ---- bridge ----
def bridge_hh(crash=False):  # hi-hat on 2 and 4 (crash + kick on 1 in the first bar)
    if crash:
        return dict(hands=['4 cr', '4 hh', '4 r', '4 hh'], feet=['4 k', '2. r'])
    return dict(hands=['4 r', '4 hh', '4 r', '4 hh'], feet=['1 r'])

def bridge_ks():     # quarter notes: kick 1 and 3, snare 2 and 4
    return dict(hands=['4 r', '4 s', '4 r', '4 s'], feet=['4 k', '4 r', '4 k', '4 r'])


def pre_chorus():
    return [rock(True), rock(), rock(), rock(), rock(), rock(), rock(), REST()]

SECTIONS = [
    ('Verse 1',     [v1_sparse(), v1_sparse(), v1_sparse(), v1_sparse(),
                     v1_xstick(), v1_xstick(), stop(), stop()], 'mp'),
    ('Pre-chorus',  pre_chorus(), 'mf'),
    ('Chorus',      [four(True), four(), four(), four(), four(), four(), four(), tom_fill()], None),
    ('Verse 2',     [v2(True), v2(), v2(), v2(), v2(backbeat=True), v2(backbeat=True),
                     stop(kick=True), stop()], None),
    ('Pre-chorus',  pre_chorus(), None),
    ('Chorus',      [four(True), four(), four(), four(), four(), four(), four(), tom_fill(),
                     rock(True), rock(), rock(), rock(), rock(True), rock(), rock(), tom_fill_snare()], None),
    ('Bridge',      [bridge_hh(True), bridge_hh(), bridge_hh(), bridge_hh(),
                     bridge_ks(), bridge_ks(), bridge_ks(), REST()], None),
    ('Last chorus', [rock(True, 'cr'), rock(cym='cr'), rock(cym='cr'), rock(cym='cr'),
                     rock(cym='cr'), rock(cym='cr'), rock(cym='cr'), crash_fill(),
                     rock(True, 'cr'), rock(cym='cr'), rock(cym='cr'), rock(cym='cr'),
                     rock(True, 'cr'), ending()], 'f'),
]

measures = []
for label, bars, dyn in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
            if dyn:
                b['dynamic'] = dyn
        measures.append(b)
assert len(measures) == 78, len(measures)

START, BPM = 13.62, 97.97  # cursor on the downbeats of video bars 5 and 77
bar_t = lambda n: round(START + (n - 1) * 240 / BPM)

score = {
    'format': 1,
    'id': 'dance-monkey-full',
    'title': 'Dance Monkey · Full Score',
    'difficulty': 3,
    'style': 'Pop',
    'description': ("The whole of Dance Monkey, start to finish: a sparse hi-hat verse with cross-stick and two "
                    "stops, a rock-groove pre-chorus with a silent bar, the four-on-the-floor chorus with its "
                    "tom fill, a hi-hat and quarter-note bridge, and a last chorus on the crash. Practise the "
                    "Dance Monkey lessons before this one."),
    'focus': ['Whole-song form', 'Counting stops and silent bars', 'Tom fills into each section'],
    'tempo': {'bpm': 98, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Dance Monkey', 'artist': 'Tones And I', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=EAmgEaQ3fCk',
        'map': [
            {'t': 0, 'section': 'Intro', 'mark': 'I', 'play': 'Rest (4 bars)'},
            {'t': bar_t(1), 'section': 'Verse', 'mark': 'A',
             'play': "Hi-hat on 1, the 'and' of 2 and 4; then cross-stick and two stops (bars 7–8)"},
            {'t': bar_t(9), 'section': 'Pre-chorus', 'mark': 'A', 'play': 'Rock groove; silent last bar'},
            {'t': bar_t(17), 'section': 'Chorus', 'mark': 'B', 'play': 'Four on the floor; tom fill at the end'},
            {'t': bar_t(25), 'section': 'Verse 2', 'mark': 'A',
             'play': "Kick on 1 and the 'and' of 2, snare on 4; two stops"},
            {'t': bar_t(33), 'section': 'Pre-chorus', 'mark': 'A', 'play': 'Rock groove; silent last bar'},
            {'t': bar_t(41), 'section': 'Chorus', 'mark': 'B',
             'play': 'Four on the floor, then the rock groove (16 bars) with tom fills'},
            {'t': bar_t(57), 'section': 'Bridge', 'mark': 'I',
             'play': 'Hi-hat on 2 and 4, then quarter-note kick and snare; silent last bar'},
            {'t': bar_t(65), 'section': 'Last chorus', 'mark': 'B',
             'play': 'Crash eighths with the backbeat; snare + floor tom hits to end'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's11f-dance-monkey-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
