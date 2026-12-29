#!/usr/bin/env python3.13
"""Full 24K Magic (Bruno Mars) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=alwsITVslys (about 107 BPM). The drums
start at the video's bar 1, a pickup bar of sixteenth hi-hats, so our bars are
the video's bars; the last bar (89, the stops with a final barline) ends the
score. The video has no repeat signs; every bar is written out.

Reading of the video's notation: x on the top line = closed hi-hat, o over a
hi-hat = open hi-hat, + over a note or rest = hi-hat closed with the foot,
circled x = crash, x on the ledger line above = ride, note in the third space
= snare, top space = high tom, fourth line = middle tom, second space = floor
tom, first space = kick. The video's letters (C, A, B, D) mark the sections;
the names are our reading of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, r ride, h closed hi-hat,
o open hi-hat, s snare, t1 t2 t3 high, middle and floor tom, k kick, p hi-hat
foot, '-' rest; join hits with '+'.

Writes patterns/s42h-24k-magic-full.json; then run tools/24k-magic-lessons.py
for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 1  # video bar of our bar 1

CODES = {'c': 'cr', 'r': 'rd', 'h': 'hh', 'o': 'ho', 's': 's', 't1': 't1', 't2': 't2', 't3': 't3',
         'k': 'k', 'p': 'hp'}
FEET = {'k', 'p'}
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
                (f if tok in FEET else h).append(code)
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


# ---- the groove: sixteenth hi-hats, snare on 2 and 4, kicks between the hats ----
PICKUP = 'h+k h h h | h+k h h h | h+k h h h | s'
CRASH = '8:c+k 16:h 16:h | s h h+k h | h+k h+k h h | s h h h'      # kick 1, 'and' of 2, 3, 'e' of 3
GROOVE = 'h+k h h h | s h h h+k | h+k h h h | s h h h'             # kick 1, 'a' of 2, 3
OPEN = 'o+k | s+p h h+k h | h+k h+k h h | s h h h'                 # open on 1, foot closes it on 2
SNARES = 'h+k h h h | s h h h+k | h+k h h s | 8:s 16:h 16:h'       # snare on the 'a' of 3 and on 4
STOPS = '8:o+k 8:p | - | 8:o+k 8:p | 8:o+k 8:p'                    # open hi-hat + kick, closed on the 'and'
FILL = 's s k k | t1 t1 k k | t2 t2 t3 k | c+s'                     # hands, hands, kick, kick down the toms
FILL2 = 's t1 k k | s t1 k k | s t1 t3 k | c+s'

# ---- second verse: the band drops out ----
RIDE = 'r | h | - | h'
DROP = '- | h | - | s'
GROOVE_4 = 'h+k h h h | s h h h+k | h+k h h h | s'
NO_ONE = '- | s h h+k h | h+k h+k h h | s h h h'

# ---- bridge: hi-hat sixteenths, snare on 3 ----
B1 = '- | - | s h h+k h | h+k h h h'
B2 = 'h h h h | h+k h h h | h+s h h+k h | h h h h'
B3 = 'h h h h | h h h h | h+s h h+k h | h+k h h h'
B4 = 'h h h h | h+k h h h | h+s h h+k h | 16:h 16:h 8:o'
B5 = 'p | s h h h | s h h+k h | h+k h h h'
B6 = 'h h h+k h | h+k s h h | 8:s 16:t1 16:t1 | 8:- 16:t3 16:t3'
B7 = 'c+k h h h | h h h h | s h h h | h h h h'

HOOK = [CRASH, GROOVE, OPEN, SNARES, OPEN, GROOVE, OPEN, STOPS]
SECTIONS = [
    ('Pickup',     [PICKUP]),                                                    # 1
    ('Hook',       HOOK),                                                        # 2-9
    ('Verse 1',    HOOK),                                                        # 10-17
    ('Pre-chorus', [CRASH, GROOVE, OPEN, SNARES, OPEN, GROOVE, OPEN, FILL]),     # 18-25
    ('Hook',       HOOK),                                                        # 26-33
    ('Verse 2',    [RIDE, DROP, OPEN, SNARES, OPEN, GROOVE_4, NO_ONE, STOPS]),   # 34-41
    ('Pre-chorus', [CRASH, GROOVE, OPEN, SNARES, OPEN, GROOVE, OPEN, FILL]),     # 42-49
    ('Hook',       HOOK),                                                        # 50-57
    ('Verse 3',    HOOK),                                                        # 58-65
    ('Bridge',     [B1, B2, B3, B4, B5, B6, B7, FILL2]),                         # 66-73
    ('Last hook',  [CRASH, GROOVE, OPEN, SNARES, OPEN, GROOVE, OPEN, FILL2,
                    CRASH, GROOVE, OPEN, SNARES, OPEN, GROOVE, OPEN, STOPS]),     # 74-89
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 89, len(measures)

# Fitted by tools/fit-sync.py through 88 cursor downbeats (video bars 2-89):
# residuals max 0.08 s, so no points.
START, BPM = 25.84, 107.01


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


score = {
    'format': 1,
    'id': '24k-magic-full',
    'title': '24K Magic · Full Score',
    'difficulty': 4,
    'style': 'Funk',
    'description': ("The whole of 24K Magic from the drums' pickup: sixteenth-note hi-hats with the snare on 2 "
                    "and 4 and kicks between the hats, an open hi-hat on 1 closed by the foot on 2, stops on "
                    "open hi-hat + kick at the end of each hook, two sixteenth-note fills down the toms, a "
                    "second verse where the band drops out, and a bridge with the snare on 3. Practise the "
                    "24K Magic lessons before this one."),
    'focus': ['Whole-song form', 'Kicks between sixteenth hi-hats', 'Open hi-hat closed with the foot'],
    'tempo': {'bpm': 107, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': '24K Magic', 'artist': 'Bruno Mars', 'part': "Full song, from the drums' pickup",
        'video': 'https://www.youtube.com/watch?v=alwsITVslys',
        'map': [],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

MAP = [
    (1, 'Pickup', 'Sixteenth hi-hats with the kick on 1, 2 and 3, snare on 4'),
    (2, 'Hook', 'Crash, sixteenth hi-hat groove, open hi-hat on 1; stops (bar 9)'),
    (10, 'Verse 1', 'Hook groove; stops (bar 17)'),
    (18, 'Pre-chorus', 'Hook groove; fill down the toms (bar 25)'),
    (26, 'Hook', 'Hook groove; stops (bar 33)'),
    (34, 'Verse 2', 'Ride and hi-hat only, then the groove; no beat 1 (bar 40); stops (bar 41)'),
    (42, 'Pre-chorus', 'Hook groove; fill down the toms (bar 49)'),
    (50, 'Hook', 'Hook groove; stops (bar 57)'),
    (58, 'Verse 3', 'Hook groove; stops (bar 65)'),
    (66, 'Bridge', 'Sixteenth hi-hats, snare on 3; snare and tom fill (bars 71 and 73)'),
    (74, 'Last hook', 'Hook groove; fill (bar 81); last stops (bar 89)'),
]

score['song']['map'] = [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP]
out = ROOT / 'patterns' / 's42h-24k-magic-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
