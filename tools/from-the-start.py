#!/usr/bin/env python3.13
"""Full From The Start (Laufey) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=NQYFcebfnTE (the recording runs at
150 BPM). The video's bar 1 is a hi-hat count-in and bars 2-7 are rests; the
drums come in at the video's bar 8, so the score starts there: our bar 1 is
the video's bar 8, and the video's bar 105 (the last crash) is our bar 98.
After bar 105 the video plays the whole score a second time; only the first
pass is used.

Reading of the video's notation: x above the staff = closed hi-hat, x in the
second space from the top = cross-stick, note in that space = snare, note in
the bottom space = kick, circled x above the staff = crash. Coloured notes are
only the video's highlighting. The video prints no section letters; the
section names are our reading of the form.

The groove is a bossa nova: hi-hat eighths, the kick on 1, the 'and' of 2, 3
and the 'and' of 4, and a two-bar cross-stick (in the choruses, snare)
pattern: 2 and the 'and' of 3, then 1, 2 and the 'and' of 4.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, h closed hi-hat, s snare,
x cross-stick, k kick, '-' rest; join hits with '+'.

Writes patterns/s41e-from-the-start-full.json; then run
tools/from-the-start-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 8  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 's': 's', 'x': 'sx', 't1': 't1', 'k': 'k'}
REST_LEN = {16: '1', 12: '2.', 8: '2', 4: '4', 3: '8.', 2: '8', 1: '16'}
NOTE_LEN = {16: '1', 8: '2', 4: '4', 2: '8', 1: '16'}


def rests(start, length):
    """Rest entries covering [start, start+length) sixteenths, kept inside the beat grid."""
    out = []
    while length:
        for d in (16, 12, 8, 4, 3, 2, 1):
            if d > length:
                continue
            if d == 16 and start % 16:
                continue
            if d in (8, 12) and start % 8:
                continue
            if d == 4 and start % 4:
                continue
            if d < 4 and start % 4 + d > 4:
                continue
            out.append(f'{REST_LEN[d]} r')
            start += d
            length -= d
            break
    return out


def bar(text, **extra):
    """Builds a measure from the beat notation described in the module docstring."""
    hands, feet = [], []  # (start, length, tokens)
    pos = 0
    beats = [b.split() for b in text.split('|')]
    assert len(beats) == 4, text
    for beat in beats:
        default = {1: 4, 2: 2, 4: 1}.get(len(beat))
        for entry in beat:
            if ':' in entry:
                dur, entry = entry.split(':')
                n = 16 // int(dur)
            else:
                assert default, text
                n = default
            h, f = [], []
            for tok in entry.split('+'):
                acc = tok.endswith('>')
                tok = tok.rstrip('>')
                if tok == '-':
                    continue
                code = CODES[tok] + ('>' if acc else '')
                (f if tok == 'k' else h).append(code)
            hands.append((pos, n, h))
            feet.append((pos, n, f))
            pos += n
    assert pos == 16, (text, pos)

    def voice(slots):
        out, i = [], 0
        while i < len(slots):
            start, n, toks = slots[i]
            if toks:
                out.append(f"{NOTE_LEN[n]} {' '.join(toks)}")
                i += 1
                continue
            j, length = i, 0
            while j < len(slots) and not slots[j][2]:
                length += slots[j][1]
                j += 1
            out += rests(start, length)
            i = j
        return out

    return dict(hands=voice(hands), feet=voice(feet), **extra)


# ---- verse: bossa nova with the cross-stick ----
A = 'h+k h | x+h h+k | h+k x+h | h h+k'          # cross-stick on 2 and the 'and' of 3
B = 'h+x+k h | x+h h+k | h+k h | h h+x'          # cross-stick on 1, 2 and the 'and' of 4
FILL_X = 'h+k h | x+h h+k | h+k x+h | h s'       # snare push on the 'and' of 4
STOP = 's | - | - | -'                           # the push lands on 1, then the band stops
REST = '- | - | - | -'

# ---- chorus: the same pattern on the snare ----
C = 'h+k h | s+h h+k | h+k s+h | h h+k'
D = 'h+s+k h | s+h h+k | h+k h | h h+s'
FILL_S = 'h+k h | s+h h+k | h+k s+h | h s'

# ---- break: hi-hat alone ----
BRK1 = 'h | h h | - h | - h'
BRK2 = '- h | h | - | -'

END = 'c+k | - | - | -'

SECTIONS = [
    ('Verse 1',     [A, B] * 6 + [FILL_X, STOP, REST, REST]),   # video 8-23
    ('Verse 2',     [A, B] * 6 + [FILL_X, STOP]),               # 24-37
    ('Chorus',      [C, D] * 7 + [FILL_S, STOP]),               # 38-53
    ('Break',       [BRK1, BRK2]),                              # 54-55
    ('Verse 3',     [A, B] * 6 + [FILL_X, STOP]),               # 56-69
    ('Break',       [BRK1, BRK2]),                              # 70-71
    ('Verse 4',     [A, B] * 6 + [FILL_X, STOP]),               # 72-85
    ('Last chorus', [C, D] * 9 + [FILL_S, END]),                # 86-105
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mp'
assert len(measures) == 105 - FIRST + 1, len(measures)

# Timed from the score cursor (.captures/from-the-start/downbeats.json) with
#   python3.13 tools/fit-sync.py .captures/from-the-start/downbeats.json --first 8 --from 9 --to 105
# 97 downbeats, max residual 0.11 s, so no points. (The cursor reached the
# video's bar 8 0.19 s early, so it is left out of the fit.)
START = 11.64   # video time of our bar 1 (the video's bar 8)
BPM = 150.0


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


score = {
    'format': 1,
    'id': 'from-the-start-full',
    'title': 'From The Start · Full Score',
    'difficulty': 3,
    'style': 'Bossa nova',
    'description': ("The whole of From The Start from where the drums come in: a quick bossa nova on hi-hat "
                    "eighths, the kick on 1, the 'and' of 2, 3 and the 'and' of 4, and a two-bar cross-stick "
                    "pattern in the verses that moves to the snare in the choruses. Each section ends with a "
                    "snare push and a stop, and two breaks leave the hi-hat on its own. Practise the From The "
                    "Start lessons before this one."),
    'focus': ['Whole-song form', 'Bossa nova cross-stick pattern', 'Pushes and stops'],
    'tempo': {'bpm': 150, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'From The Start', 'artist': 'Laufey', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=NQYFcebfnTE',
        'map': [],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

MAP = [
    (1, 'Verse 1', 'Bossa nova with the cross-stick; snare push and stop (bars 13-14), two bars rest'),
    (17, 'Verse 2', 'Cross-stick groove; push and stop (bars 29-30)'),
    (31, 'Chorus', 'The pattern moves to the snare; push and stop (bars 45-46)'),
    (47, 'Break', 'Hi-hat alone'),
    (49, 'Verse 3', 'Cross-stick groove; push and stop (bars 61-62)'),
    (63, 'Break', 'Hi-hat alone'),
    (65, 'Verse 4', 'Cross-stick groove; push and stop (bars 77-78)'),
    (79, 'Last chorus', 'Snare groove; push into the last crash (bars 97-98)'),
]

score['song']['map'] = [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP]
out = ROOT / 'patterns' / 's41e-from-the-start-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
