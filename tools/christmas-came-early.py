#!/usr/bin/env python3
"""Builds patterns/s64f-christmas-came-early-full.json, Christmas Came Early by LISA,
from a one-page drum score (24 bars, quarter = 156, ending on a double barline).

The score is a shuffle written in 4/4: quarter-note hi-hat with the kick on 1 and 3
and the snare on 2 and 4, and swung beats written as an eighth-note triplet with
the middle partial left out (the hi-hat on the first and last partials, the snare
or kick on the first). An open-hi-hat circle marks the last partial of beat 2 in
the "A" bars. x with a ledger line = crash.

Each bar is written as four beats. A beat is one string:
  "hh k"          a quarter note (all the hits on the beat)
  "hh s|r|ho"     an eighth-note triplet ("r" for a rest inside it)
Kick goes to the feet voice and everything else to the hands.

The recording is the song's official visualizer, with no score on screen; the
sync was found from the audio (kick and snare onsets). The score is the first 24
bars of the song, from where the drums come in.

    python3 tools/christmas-came-early.py && node tools/validate-patterns.mjs
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FEET = {'k', 'hp'}


def split(note):
    toks = note.split()
    hands = [t for t in toks if t.split(':')[0].rstrip('>') not in FEET and t != 'r']
    feet = [t for t in toks if t.split(':')[0].rstrip('>') in FEET]
    return ' '.join(hands) or 'r', ' '.join(feet) or 'r'


def beat(b):
    parts = b.split('|')
    hands, feet = zip(*(split(p) for p in parts))
    out = []
    for voice in (hands, feet):
        if all(v == 'r' for v in voice):
            out.append(['4 r'])
        elif len(parts) == 1:
            out.append([f'4 {voice[0]}'])
        else:
            if voice[0] != 'r' and all(v == 'r' for v in voice[1:]):
                out.append([f'4 {voice[0]}'])        # one note under a triplet: a quarter
            else:
                out.append([{'tuplet': '3:2', 'notes': [f'8 {v}' for v in voice]}])
    return out


def bar(*beats):
    assert len(beats) == 4, beats
    m = {'hands': [], 'feet': []}
    for b in beats:
        h, f = beat(b)
        m['hands'] += h
        m['feet'] += f
    return m


# Straight quarters: hi-hat on every beat, kick on 1 and 3, snare on 2 and 4.
Q = bar('hh k', 'hh s', 'hh k', 'hh s')
Q_CR = bar('cr k', 'hh s', 'hh k', 'hh s')
# Bars 2 and 4: a swung open hi-hat on 2 and a second kick on the swung 3.
SWING_KICK = bar('hh k', 'hh s|r|ho', 'hh k|r|hh k', 'hh s')
# Bar 6: the open hi-hat on 2, then a kick on the last partial of 4.
SWING_PICKUP = bar('hh k', 'hh s|r|ho', 'hh k', 'hh s|r|hh k')
# Bar 8: snare triplets from the swung 2 to the end of the bar.
FILL = bar('hh k', 'hh s|r|s', 's|s|s', 's|s|s')

# The shuffle groove: swung hi-hat on 2 and 4, an open hi-hat on 2 in the B bar.
A = bar('cr k', 'hh s|r|hh', 'hh k', 'hh s|r|hh')
B = bar('hh k', 'hh s|r|ho', 'hh k', 'hh s|r|hh')
A_PLAIN = bar('hh k', 'hh s|r|hh', 'hh k', 'hh s|r|hh')
# Bar 16: snare on the swung 3 and a snare alone on 4, into the crash.
PUSH = bar('hh k', 'hh s|r|hh', 'hh k|r|hh s', 's')
# Bar 20: an extra snare on the swung 4.
B_SNARE = bar('hh k', 'hh s|r|ho', 'hh k', 'hh s|r|hh s')
# Bar 24: two beats of shuffle, then snare triplets on 3 and 4.
END = bar('hh k', 'hh s|r|hh', 's|s|s', 's|s|s')

SECTIONS = [
    ('Intro', [Q_CR, SWING_KICK, Q, SWING_KICK, Q, SWING_PICKUP, Q, FILL]),
    ('Shuffle groove', [A, B, A, B, A, B, A, PUSH]),
    ('Shuffle groove', [A, B, A, B_SNARE, A, B, A_PLAIN, END]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 24, len(measures)

# From the audio: kick and snare onsets folded on the beat give a steady 155.95 BPM,
# the snare on 2 and 4 places the downbeat, and the drums come in on bar 1 at 2.74 s.
START, BPM = 2.74, 155.95
BAR = 240 / BPM
def at(n):
    return round(START + (n - 1) * BAR)

score = {
    'format': 1,
    'id': 'christmas-came-early-full',
    'title': 'Christmas Came Early · Full Score',
    'difficulty': 3,
    'style': 'Pop',
    'description': ("The whole score of Christmas Came Early: a shuffle at 156 with the hi-hat on "
                    "every beat, the kick on 1 and 3 and the snare on 2 and 4, where beats 2 and 4 "
                    "swing with a second hi-hat on the last triplet partial. Eight bars of intro mix "
                    "straight quarters with swung bars and end on a snare-triplet fill; then sixteen "
                    "bars of shuffle groove with a crash every other bar, an open hi-hat, a snare push "
                    "into bar 17 and a snare-triplet ending. Practise the Christmas Came Early lessons "
                    "before this one."),
    'focus': ['Shuffle hi-hat at 156', 'Kick and snare on the swung partial', 'Snare-triplet fills'],
    'tempo': {'bpm': 156, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Christmas Came Early', 'artist': 'LISA', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=DJ4v8fUcTvA',
        'map': [
            {'t': at(1), 'section': 'Intro', 'play': 'Quarters with swung bars; snare-triplet fill (bar 8)'},
            {'t': at(9), 'section': 'Shuffle groove', 'mark': 'A', 'play': 'Crash every other bar, open hi-hat on 2; snare push (bar 16)'},
            {'t': at(17), 'section': 'Shuffle groove', 'mark': 'A', 'play': 'Extra snare (bar 20); snare-triplet ending (bar 24)'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's64f-christmas-came-early-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
