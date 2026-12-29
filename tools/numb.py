#!/usr/bin/env python3.13
"""Full Numb (Linkin Park) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=TtJm8EwepzA (110 BPM, as the score marks
it). The video's bar 1 is a bar of rests; the drums come in at its bar 2 with
four open hi-hats, so our bar 1 is the video's bar 2. The last drum bar is the
video's bar 77 (our bar 76); the video's bar 78 is rests to the end. The bar
numbers printed on the score match the cursor's count.

Reading of the video's notation: x above the staff = closed hi-hat, o over it =
open hi-hat (the choruses mark every hi-hat note open), circled x = crash, note
in the third space = snare, x in the third space = cross-stick (verse 1 only),
note in the top space = high tom, in the second space = floor tom, in the bottom
space = kick. The section names are our reading of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8.:', '8:', '16:'). Instruments: c crash, h closed hi-hat, o
open hi-hat, s snare, x cross-stick, t1 high tom, t3 floor tom, k kick, '-'
rest; join hits with '+'.

Writes patterns/s59i-numb-full.json; then run tools/numb-lessons.py for the
lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 's': 's', 'x': 'sx', 't1': 't1', 't3': 't3', 'k': 'k'}
REST_LEN = {16: '1', 12: '2.', 8: '2', 4: '4', 3: '8.', 2: '8', 1: '16'}
NOTE_LEN = {16: '1', 8: '2', 4: '4', 3: '8.', 2: '8', 1: '16'}
DUR = {'4': 4, '8.': 3, '8': 2, '16': 1}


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
                n = DUR[dur]
            else:
                assert default, text
                n = default
            h, f = [], []
            for tok in entry.split('+'):
                if tok == '-':
                    continue
                (f if tok == 'k' else h).append(CODES[tok])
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


# ---- the song's groove: kick 1, the 'and' of 2 and the 'and' of 3; snare on the 'a' of 1 and on 4 ----
# Chorus: every hi-hat note open
CA_C = '8:c+k 16:o 16:s | o o+k | o o+k | o+s o'
CB = '8:o+k 16:o 16:s | o o+k | o o+k | 16:o+s 16:k 8:o'       # kick on the 'e' of 4
CB_C = '8:c+k 16:o 16:s | o o+k | o o+k | 16:o+s 16:k 8:o'
C_HIT = '8:o+k 16:o 16:s | o o+k | o o+k | c+s'                   # crash and snare on 4
C_FILL = '8:o+k 16:o 16:s | o o+k | o o+k | s s s s'              # four snare sixteenths
C_FILL2 = '8:c+k 16:h 16:s | h h+k | h t1 | 16:s 16:s 8:t1'       # high tom on the 'and' of 3 and of 4
C_TOMS = '8:o+k 16:o 16:s | o o+k | o o+k | s s t1 t1'            # snare, snare, high tom, high tom
C_IN = '8.:c+k 16:s | o o+k | o o+k | o+s o'                      # no hi-hat on the 'and' of 1

# Verse 1: closed hi-hat, cross-stick
XA = '8:h+k 16:h 16:x | h h+k | h h+k | h+x h'
XA_C = '8:c+k 16:h 16:x | h h+k | h h+k | h+x h'
XB = '8:h+k 16:h 16:x | h h+k | 16:h 16:k 8:h+k | h+x h'          # kick on the 'e' and the 'and' of 3

# Verse 2: closed hi-hat, snare
VA = '8:h+k 16:h 16:s | h h+k | h h+k | h+s h'
VA_C = '8:c+k 16:h 16:s | h h+k | h h+k | h+s h'
VB = '8:h+k 16:h 16:s | h h+k | 16:h 16:k 8:h+k | h+s h'
VB_FILL = '8:h+k 16:h 16:s | h h+k | 16:h 16:k 8:h+k | 8:h+s 16:s 16:s'
VB_OPEN = '8:h+k 16:h 16:s | h h+k | 16:h 16:k 8:h+k | 8:o+s 16:s 16:s'

# Bridge: crash eighths, a snare on 2 as well
BR_IN = '8.:c+k 16:s | c+s c+k | c c+k | c+s c'
BA = '8:c+k 16:c 16:s | c+s c+k | c c+k | c+s c'
BB = '8:c+k 16:c 16:s | c+s c+k | c c+k | 16:c+s 16:k 8:c'
BR_FILL = '8:c+k 16:c 16:s | c+s c+k | 16:c+s 16:c+s 8:c | s t1 t3 t3'

# Outro: the chorus groove on the crash
OUT_IN = '8.:c+k 16:s | c c+k | c c+k | c+s c'
OA = '8:c+k 16:c 16:s | c c+k | c c+k | c+s c'
OB = '8:c+k 16:c 16:s | c c+k | c c+k | 16:c+s 16:k 8:c'
O_HIT = '8:c+k 16:c 16:s | c c+k | c c+k | c+s'
O_END = '8:c+k 16:c 16:s | c c+k | c c+k | c+s c+s'

INTRO = 'o | o | o | o'

SECTIONS = [
    ('Intro',        [INTRO]),                                                  # 1
    ('Intro groove', [CA_C, CB, CB_C, C_HIT]),                                  # 2-5
    ('Verse 1',      [XA_C, XB, XA, XB, XA, XB, XA, XB,                         # 6-13
                      XA_C, XB, XA, XB, XA, XB]),                               # 14-19
    ('Chorus 1',     [CA_C, CB, CA_C, CB, CA_C, CB, CB_C, C_FILL]),             # 20-27
    ('Verse 2',      [VA_C, VB, VA, VB, VA, VB, VB, VB_FILL,                    # 28-35
                      VA_C, VB, VA, VB, VA, VB, VA, VB_OPEN]),                  # 36-43
    ('Chorus 2',     [CA_C, CB, CA_C, CB, CA_C, CB, CB, C_FILL2]),              # 44-51
    ('Bridge',       [BR_IN, BB, BA, BB, BA, BB, BB, BB, BR_FILL]),             # 52-60
    ('Last chorus',  [C_IN, CB, CA_C, CB, CA_C, CB, CB_C, C_TOMS]),             # 61-68
    ('Outro',        [OUT_IN, OB, OA, O_HIT, OA, OB, OB, O_END]),               # 69-76
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
assert len(measures) == 76, len(measures)
measures[0]['dynamic'] = 'mf'

# tools/fit-sync.py --first 2 --to 77 through 76 downbeats timed from the score cursor
# (.captures/numb/downbeats.json, video bars 2-77):
# max residual 0.111 s, so the straight line is enough and there are no points.
START = 7.83
BPM = 110.05


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', "Four open hi-hats"),
    (2, 'Intro groove', "Open hi-hat eighths, kick 1, the 'and' of 2 and the 'and' of 3, snare on the 'a' of 1 "
                        "and on 4; crash and snare on 4 (bar 5)"),
    (6, 'Verse 1', "Closed hi-hat, cross-stick on the 'a' of 1 and on 4; every other bar adds a kick on the 'e' of 3"),
    (20, 'Chorus 1', "The groove on open hi-hats, a kick on the 'e' of 4 every other bar; snare sixteenths (bar 27)"),
    (28, 'Verse 2', "Closed hi-hat, the snare instead of the cross-stick; snare fills on 4 (bars 35 and 43)"),
    (44, 'Chorus 2', "As chorus 1; snare and high-tom fill (bar 51)"),
    (52, 'Bridge', "Crash eighths with a snare on 2 as well; a fill down the toms (bar 60)"),
    (61, 'Last chorus', "Open hi-hats; snare and high-tom sixteenths (bar 68)"),
    (69, 'Outro', "The chorus groove on the crash; crash and snare on 4 (bar 72), two on 4 to end (bar 76)"),
]

score = {
    'format': 1,
    'id': 'numb-full',
    'title': 'Numb · Full Score',
    'difficulty': 3,
    'style': 'Rock',
    'description': ("Numb from the first hi-hat to the last snare: one groove with the kick on 1, the 'and' of 2 "
                    "and the 'and' of 3 and the snare a sixteenth early, on the 'a' of 1, and on 4. Cross-stick "
                    "in verse 1, open hi-hats in the choruses, crash eighths in the bridge and outro, and "
                    "sixteenth fills on the snare and toms. Practise the Numb lessons before this one."),
    'focus': ['Whole-song form', "Snare on the 'a' of 1", "Kick on the 'e' of 4"],
    'tempo': {'bpm': 110, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Numb', 'artist': 'Linkin Park', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=TtJm8EwepzA',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's59i-numb-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
