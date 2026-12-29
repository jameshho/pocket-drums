#!/usr/bin/env python3.13
"""Builds patterns/s64g-christmas-came-early-full.json, Christmas Came Early by LISA:
107 bars, from the snare pickup where the drums come in to the last bar with drums.

The song is a shuffle at 156 written in 4/4: quarter-note hi-hat with the kick on 1
and 3 and the snare on 2 and 4, and swung beats written as an eighth-note triplet
with the middle partial left out (the hi-hat on the first and last partials, the
snare or kick on the first). An open-hi-hat circle marks the last partial of beat 2
in the "B" bars. x with a ledger line = crash.

Where the bars come from:
  1-17    the free preview of the published score, checked against the recording
  18-41   a one-page drum score (24 bars, quarter = 156)
  42-107  BY EAR from the recording, not from a published score. Where a section
          repeats an earlier one (checked bar by bar), its bars are reused.
The recording has a kick on all four beats through the grooves. The one-page score
writes it on 1 and 3, and the whole song keeps that, so it plays the same throughout.

Each bar is written as four beats. A beat is one string:
  "hh k"          a quarter note (all the hits on the beat)
  "hh s|r|ho"     an eighth-note triplet ("r" for a rest inside it)
Kick goes to the feet voice and everything else to the hands.

The recording is the song's official visualizer, with no score on screen; the sync is
fitted to downbeats measured from bar 2 to bar 107.

    python3.13 tools/christmas-came-early.py && node tools/validate-patterns.mjs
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


REST = {'hands': ['1 r'], 'feet': ['1 r']}

# The pickup: snare triplets on 3 and 4, into the crash.
PICKUP = bar('r', 'r', 's|s|s', 's|s|s')
# Straight quarters: hi-hat on every beat, kick on 1 and 3, snare on 2 and 4.
Q = bar('hh k', 'hh s', 'hh k', 'hh s')
Q_CR = bar('cr k', 'hh s', 'hh k', 'hh s')
# The swung verse bar: an open hi-hat on 2 and a second kick on the swung 3.
SWING_KICK = bar('hh k', 'hh s|r|ho', 'hh k|r|hh k', 'hh s')
# The open hi-hat on 2, then a kick on the last partial of 4.
SWING_PICKUP = bar('hh k', 'hh s|r|ho', 'hh k', 'hh s|r|hh k')
# Snare triplets from the swung 2 to the end of the bar.
FILL = bar('hh k', 'hh s|r|s', 's|s|s', 's|s|s')

# The shuffle groove: swung hi-hat on 2 and 4, an open hi-hat on 2 in the B bar.
A = bar('cr k', 'hh s|r|hh', 'hh k', 'hh s|r|hh')
B = bar('hh k', 'hh s|r|ho', 'hh k', 'hh s|r|hh')
A_PLAIN = bar('hh k', 'hh s|r|hh', 'hh k', 'hh s|r|hh')
# Snare on the swung 3 and a snare alone on 4, into the crash.
PUSH = bar('hh k', 'hh s|r|hh', 'hh k|r|hh s', 's')
# An extra snare on the swung 4.
B_SNARE = bar('hh k', 'hh s|r|ho', 'hh k', 'hh s|r|hh s')
# Two beats of shuffle, then snare triplets on 3 and 4.
END = bar('hh k', 'hh s|r|hh', 's|s|s', 's|s|s')

# By ear only: the two-bar break with no kick, and the breakdown.
HATS = bar('hh', 'hh', 'hh', 'hh')
HATS_FILL = bar('hh', 'hh', 's|s|s', 's|s|s')
HIT = bar('cr k', 'r', 'r', 'r')
KICK_IN = bar('hh k', 'hh', 'hh k', 'hh')
KICK_FILL = bar('hh k', 'hh', 's|s|s', 's|s|s')
LAST = bar('hh k', 'hh s|r|hh', 'hh k', 'hh s')

BUILD = [Q_CR, SWING_KICK, Q, SWING_KICK, Q, SWING_PICKUP, Q, FILL]
CHORUS_1 = [A, B, A, B, A, B, A, PUSH]
CHORUS_2 = [A, B, A, B_SNARE, A, B, A_PLAIN, END]

SECTIONS = [
    # From the published preview.
    ('Pickup', [PICKUP]),
    ('Verse 1', [Q_CR] + [Q] * 15),
    # From the one-page score.
    ('Verse 1', BUILD),
    ('Chorus 1', CHORUS_1),
    ('Chorus 1', CHORUS_2),
    # By ear from here to the end.
    ('Break', [HATS, HATS_FILL]),
    ('Verse 2', [Q] * 8),                       # as bars 10-17
    ('Verse 2', BUILD),                         # as bars 18-25
    ('Chorus 2', CHORUS_1),                     # as bars 26-33
    ('Chorus 2', CHORUS_2),                     # as bars 34-41
    ('Groove', [A, B, A_PLAIN, B, A_PLAIN, B, A_PLAIN, A_PLAIN]),
    ('Breakdown', [HIT, REST, REST, REST, REST, REST, KICK_IN, KICK_FILL]),
    ('Last chorus', CHORUS_2),                  # as bars 34-41
    ('Outro', [A, B, A_PLAIN, B, A_PLAIN, B, A_PLAIN, LAST]),
]

measures, starts = [], []
for label, bars in SECTIONS:
    starts.append(len(measures) + 1)
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 107, len(measures)
assert starts == [1, 2, 18, 26, 34, 42, 44, 52, 60, 68, 76, 84, 92, 100], starts

# Downbeats measured early, in the middle and late fit one steady tempo to 0.02 s.
START, BPM = 1.96, 156.01
BAR = 240 / BPM
def at(n):
    return round(START + (n - 1) * BAR)

score = {
    'format': 1,
    'id': 'christmas-came-early-full',
    'title': 'Christmas Came Early · Full Score',
    'difficulty': 3,
    'style': 'Pop',
    'description': ("The whole song, 107 bars: a shuffle at 156 with the hi-hat on every beat, the "
                    "kick on 1 and 3 and the snare on 2 and 4. The verses are mostly straight "
                    "quarters, with a few swung beats before each fill; in the choruses beats 2 and 4 "
                    "swing with a second hi-hat on the last triplet partial. Snare triplets lead into "
                    "the new sections, and a breakdown leaves the drums out for over five bars. Bars 1 to 41 "
                    "follow a written score. Bars 42 to 107 were worked out by ear from the recording, "
                    "so their fills, crashes and open hi-hats are a best guess. Practise the Christmas "
                    "Came Early lessons before this one."),
    'focus': ['Shuffle hi-hat at 156', 'Moving between straight and swung bars', 'Snare-triplet fills'],
    'tempo': {'bpm': 156, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Christmas Came Early', 'artist': 'LISA', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=DJ4v8fUcTvA',
        'map': [
            {'t': at(1), 'section': 'Verse 1', 'play': 'Snare-triplet pickup, then straight quarters'},
            {'t': at(18), 'section': 'Verse 1', 'play': 'Quarters with swung bars; snare-triplet fill (bar 25)'},
            {'t': at(26), 'section': 'Chorus 1', 'mark': 'A', 'play': 'Shuffle with open hi-hat on 2; snare push (bar 33), triplets (bar 41)'},
            {'t': at(42), 'section': 'Break', 'play': 'Hi-hat alone, then snare triplets (bar 43)'},
            {'t': at(44), 'section': 'Verse 2', 'play': 'Straight quarters, swung bars from bar 53; fill (bar 59)'},
            {'t': at(60), 'section': 'Chorus 2', 'mark': 'A', 'play': 'The same shuffle as chorus 1'},
            {'t': at(76), 'section': 'Groove', 'play': 'Eight more bars of shuffle'},
            {'t': at(84), 'section': 'Breakdown', 'play': 'One hit, then rest; kick back in bar 90, fill in bar 91'},
            {'t': at(92), 'section': 'Last chorus', 'mark': 'A', 'play': 'Shuffle; snare triplets (bar 99)'},
            {'t': at(100), 'section': 'Outro', 'play': 'Shuffle to the last bar, ending on 4'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's64g-christmas-came-early-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
