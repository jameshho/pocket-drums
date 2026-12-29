#!/usr/bin/env python3.13
"""Full How To Save A Life (The Fray) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=CsJ2ARyUQYE (about 122 BPM). The video
starts at its printed bar 11; bars 11-12 are rests, so our bar 1 is the video's
bar 13, where the drums come in. The score ends at the video's bar 132 (our
bar 120) on a final barline.

Reading of the video's notation: x above the staff = closed hi-hat, circled x
= open hi-hat, x with a line through it = crash, note in the third space =
snare, note in brackets = ghost snare, note below the staff = kick, x below the
staff = hi-hat foot. The section names are our reading of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8.:', '8:', '16:'). Instruments: c crash, h closed hi-hat,
o open hi-hat, s snare, g ghost snare, k kick, p hi-hat foot, '-' rest; join
hits with '+'.

Writes patterns/s50h-how-to-save-a-life-full.json; then run
tools/how-to-save-a-life-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 13  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 's': 's', 'g': '(s)', 'k': 'k', 'p': 'hp'}
FEET = {'k', 'p'}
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
                (f if tok in FEET else h).append(CODES[tok])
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


# ---- verse: eighth hi-hats, kick on 1, the 'a' of 2 and the 'and' of 3, snare on 2 and 4 ----
A = "8:h+k 8:h | 8:s+h 16:h 16:k | 8:h 8:h+k | 8:s+h 8:h"
A_F = "8:h+k 8:h | 8:s+h 16:h 16:k | 8:h 8:h+k | 8:s+h 16:s 16:s"
# the plainer verse bars that answer it: kick on 1 and the 'and' of 3 (C), or on 1 alone (D)
C = "8:h+k 8:h | 8:s+h 8:h | 8:h 8:h+k | 8:s+h 8:h"
C_O = "8:h+k 8:h | 8:s+h 8:h | 8:h 8:o+k | 8:s+h 8:h"
D = "8:h+k 8:h | 8:s+h 8:h | h h | 8:s+h 8:h"
D_F = "8:h+k 8:h | 8:s+h 8:h | h h | 8:s+h 16:s 16:s"

# ---- chorus: the verse groove with the hi-hat open on the 'and' of 3, crash every four bars ----
B = "8:h+k 8:h | 8:s+h 16:h 16:k | 8:h 8:o+k | 8:s+h 8:h"
B_CR = "8:c+k 8:h | 8:s+h 16:h 16:k | 8:h 8:o+k | 8:s+h 8:h"
B_F = "8:h+k 8:h | 8:s+h 16:h 16:k | 8:h 8:o+k | 8:s+h 16:s 16:s"

STOP = 'c+k | - | - | -'
REST = '- | - | - | -'

# ---- one-off bars, by video bar ----
P28 = 'h | - | - | -'
P32 = '- | - | - | 8:s 16:s 16:s'
P48 = '8:h+k 8:h | 8:s+h 8:h | 16:h 16:s 8:h | 8:s+h 16:s 16:s'
P60 = '8:h+k 8:h | 8:s+h 16:h 16:k | 8:h 8:h+k | 16:s 16:s 8:o'
P68 = '8:h+k 8:h | 8:s+h 8:h | h h | 16:s 16:s 8:o'
P76 = '8:h+k 8:h | 8:s+h 8:h | 16:s 16:s 8:h | 8:o+s 16:s 16:s'
P92 = '8:h+k 8:h+s | 16:h 16:s 8:h | 8:h+k 8:h | 16:h 16:g 16:s 16:s'
P108 = '8:h+k 8:h | 8:s+h 8:h+k | 16:s 16:s 16:o 16:k | 8:s+h 16:s 16:s'
P120 = '8:h+k 8:h | 8:s+h 16:h 16:k | 8:h 8:h+k | 8.:o+s 16:g'
P132 = '8:h+k 8:h | 8:s+h 8:h | 16:s 16:s 8:h | 8:o 16:s+p 16:s'

SECTIONS = [
    ('Verse 1',  [A] * 7 + [A_F]),                                          # 1-8    (video 13-20)
    ('Chorus 1', [B_CR, B, B, B, B_CR, B, B, P28]),                         # 9-16   (video 21-28)
    ('Break',    [REST, REST, REST, P32]),                                  # 17-20  (video 29-32)
    ('Verse 2',  [A, D, A, C, A, C, A, D_F, A, D, A, C_O, A, C, A, P48]),   # 21-36  (video 33-48)
    ('Chorus 2', [B_CR, B, B, B, B_CR, B, B, STOP]),                        # 37-44  (video 49-56)
    ('Verse 3',  [B_CR, A, A, P60, A, C, A, D, A, C, A, P68,
                  A, D, A, C_O, A, C, A, P76]),                             # 45-64  (video 57-76)
    ('Chorus 3', [B_CR, B, B, B, B_CR, B, B, B_F,
                  B_CR, B, B, B, B_CR, B, B, P92, STOP]),                   # 65-81  (video 77-93)
    ('Bridge',   [REST] * 7),                                               # 82-88  (video 94-100)
    ('Chorus 4', [B_CR, B, B, B, B_CR, B, B, P108,
                  B_CR, B, B, B_F, B_CR, B, B, STOP]),                      # 89-104 (video 101-116)
    ('Outro',    [A, A, A, P120, A, A, A, A_F, A, A, A, A, A, A, A, P132]), # 105-120 (video 117-132)
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 120, len(measures)

# tools/fit-sync.py --first 13 through the downbeats timed from the score cursor
# (.captures/how-to-save-a-life/downbeats.json, video bars 12-132). The tempo is
# steady; the misses are single bars where the cursor jumped early (mostly in the
# rest bars, 29-32 and 94-102). Leaving out bars 12-13, 94-102 and the bars more
# than 0.15 s off the line, 101 downbeats fit within 0.142 s (rms 0.031 s), so the
# straight line is enough and there are no points.
START = 8.99
BPM = 121.99


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Verse 1', "Eighth hi-hats; kick on 1, the 'a' of 2 and the 'and' of 3; snare on 2 and 4; snare pickup (bar 8)"),
    (9, 'Chorus 1', "As the verse with the hi-hat open on the 'and' of 3; crash every four bars"),
    (17, 'Break', 'Drums out for three bars; snare pickup on 4 of bar 20'),
    (21, 'Verse 2', "Verse groove every other bar; between, the kick on 1 and the 'and' of 3, or on 1 alone"),
    (37, 'Chorus 2', 'Chorus groove, ending on a crash and a stop (bar 44)'),
    (45, 'Verse 3', 'As verse 2, with snare and open hi-hat pickups (bars 48, 56, 64)'),
    (65, 'Chorus 3', 'Chorus groove twice; fill with a ghost note (bar 80), then a stop'),
    (82, 'Bridge', 'Drums out for seven bars'),
    (89, 'Chorus 4', 'Chorus groove twice, with a sixteenth fill (bar 96) and a stop to end'),
    (105, 'Outro', 'Verse groove to the end'),
]

score = {
    'format': 1,
    'id': 'how-to-save-a-life-full',
    'title': 'How To Save A Life · Full Score',
    'difficulty': 4,
    'style': 'Rock',
    'description': ("How To Save A Life from where the drums come in: a verse groove of eighth hi-hats with the "
                    "kick on 1, the 'a' of 2 and the 'and' of 3, a chorus that opens the hi-hat on the 'and' of 3, "
                    "two stretches where the drums drop out, crash stops and short snare pickups. Practise the "
                    "How To Save A Life lessons before this one."),
    'focus': ['Whole-song form', "Kick on the 'a' of 2", 'Open hi-hat with the kick'],
    'tempo': {'bpm': 122, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'How To Save A Life', 'artist': 'The Fray', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=CsJ2ARyUQYE',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's50h-how-to-save-a-life-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
