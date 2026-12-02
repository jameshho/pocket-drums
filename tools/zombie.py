#!/usr/bin/env python3
"""Full Zombie (The Cranberries) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=RGI-Qd88KR4 (the score is marked 76 BPM;
the recording runs at about 82-87). The video opens with three bars' rest; the
drums come in with a hi-hat and snare pickup at the video's bar 4, so the
score starts there: our bar 1 is the video's bar 4, and the video's last bar
(107, the final hit) is our bar 104. The video has no repeat signs; every bar
is written out.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat, circled x and x on the ledger line above = crash, note
in the second space from the top = snare, note on the second line from the
top = cross-stick (the verses; on the camera the stick lies across the
snare), note in the top space = high tom, > = accent. The video prints no
section letters; the section names are our reading of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, h closed hi-hat, o open
hi-hat, s snare, x cross-stick, t1 high tom, k kick, '-' rest; join hits with
'+' and add '>' for an accent.

Writes patterns/s27e-zombie-full.json; then run tools/zombie-lessons.py for
the four lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 4  # video bar of our bar 1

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


# ---- intro: open hi-hat eighths, kick 1, 'and' of 1, 'and' of 2, 3, 'and' of 3, 'and' of 4 ----
PICKUP = 'h | h | o s | s s s s'
I1 = 'c+k o+k | o+s o+k | o+k o+k | o+s o+k'
I2 = 'h+k o | o+s o+k | o+k o+k | o+s c+s'
I3 = 'o+k o+k | o+s o+k | o+k o+k | o+s o+k'
I4 = 'h+k o | o+s o+k | o+k c+s | s s s s'
I7 = 'o+k o+k | o+s o+k | o+k o+k | o+s c+s'
PUSH = 'o+k o+k | o+s c+s | o+k c+s | s s t1 t1'      # crash pushes, then the fill into the next section

# ---- verse: sixteenth hi-hat, cross-stick on 2 and 4 ----
V1C = 'c+k h h+k h | x h h+k h | h+k h h+k h | x h h+k h'
V1 = 'h+k h h+k h | x h h+k h | h+k h h+k h | x h h+k h'
V2 = 'h+k h h h | x h h+k h | h+k h h+k h | x h o o'
V_CR = 'h+k h h h | x h h+k h | h+k h h+k h | x h t1 c'
V_OP = 'h+k h h h | x h h+k h | h+k h h+k h | x h t1 o'
V_TT = 'h+k h h h | x h h+k h | h+k h h+k h | 8:x 16:t1 16:t1'
V_OPEN1 = 'h+k h h+k h | x h h+k h | o+k o o+k o | x o o+k o'
V_FILL1 = 'o+k o o o | x o o+k o | o+k o s o | 8:s 16:s 16:s'
V_OPEN2 = 'h+k h h+k h | x o o+k o | o+k o o+k o | x o o+k o'
V_FILL2 = 'o+k o o+k o | x o o+k o | o+k o s o | s s s s'

# ---- chorus: open hi-hat eighths, snare on 2 and 4, crash pushes ----
C1 = 'c+k o+k | o+s o+k | o+k o+k | c+s o+k'
C2 = 'o+k o | o+s o+k | o+k o+k | c+s c+s'
C3 = 'o+k o+k | o+s o+k | o+k o+k | c+s o+k'
C4 = 'o+k o | o+s o+k | o+k c+s | s s s s'
C7 = 'o+k o+k | o+s c+s | o+k o+k | c+s c+s'
C8 = 'o+k o+k | o+s c+s | o+k c+s | s s s s'
C11 = 'o+k o+k | o+s o+k | o+k o+k | c+s c+s'
C_RUN = 'o+k o+k | s s s s | 8:o+k 16:s 16:s | s s s s'

# ---- instrumental: the riff in sixteenths, crashes on 1 ----
R1 = 'c+k c+k | 8:c+s+k 16:o+k 16:s | 16:o+k 16:s 8:o+k | c+s+k o+k'
R2 = 'c+k c+k | 8:o+s+k 16:o+k 16:s | 16:o+k 16:s 8:o+k | c+s+k c+k'
R3 = 'c+k c+k | 8:o+s+k 16:o+k 16:s | 16:o+k 16:s 8:o+k | 8:c+s+k 16:o+k 16:s'
R4 = '16:o+k 16:s 8:o+k | 8:c+s+k 16:s+k 16:s | s+k s s+k s | s+k s s+k s'
R8 = '16:o+k 16:s 8:o+k | 8:c+s+k 16:o+k 16:s | 16:s+k 16:s 8:o+k | s+k s t1+k t1'

# ---- bridge and outro: sixteenth hi-hat, accents on 2 and 4, no snare ----
Q1C = 'c+k h h+k h | h> h h+k h | h+k h h+k h | h> h h+k h'
Q1 = 'h+k h h+k h | h> h h+k h | h+k h h+k h | h> h h+k h'
Q2 = 'h+k h h h | h> h h+k h | h+k h h+k h | o o o o'
Q4 = 'h+k h h h | h> h h+k h | h+k h h+k h | o o c c'
Q7 = 'h+k h h+k h | h> h h+k h | o+k o o+k o | o o o+k o'
Q8 = 'o+k o o+k o | o+k o o+k o | o+k o s+k s | s+k s s+k s'

# ---- last chorus: kick on every eighth ----
L1 = 'c+k o+k | o+s+k o+k | o+k o+k | c+s+k o+k'
L2 = 'o+k o+k | o+s+k o+k | o+k o+k | c+s+k c+s+k'
L3 = 'o+k o+k | o+s+k o+k | o+k o+k | c+s+k o+k'
LR1 = 'o+k o+k | 8:o+s+k 16:o+k 16:s | 16:o+k 16:s 8:o+k | c+s+k o+k'
LR2 = 'o+k o+k | 8:o+s+k 16:o+k 16:s | 16:o+k 16:s 8:o+k | c+s+k c+s+k'
LR4 = 'o+k o+k | o+s+k o+k | 16:o+k 16:s 8:o+k | c+s+k t1+k'
LQ = 'c+s+k o+k | c+s+k o+k | c+s+k o+k | c+s+k o+k'
L_FILL = 'o+s+k o+s+k | o+s+k o+s+k | o+s+k c+s+k | s+k s t1+k t1'

END1 = 'h+k h h h | h> h h+k h | h+k h s h | s s s s'
FINAL = 'o+k | - | - | -'

SECTIONS = [
    ('Intro',        [PICKUP, I1, I2, I3, I4, I1, I2, I7, PUSH]),                    # video 4-12
    ('Verse 1',      [V1C, V2, V1, V_CR, V1, V2, V1, V_OP, V1, V2, V1, V_TT,
                      V1, V2, V1, V_OP, V1, V2, V_OPEN1, V_FILL1]),                    # 13-32
    ('Chorus',       [C1, C2, C3, C4, C1, C2, C7, C8, C1, C2, C11, PUSH]),           # 33-44
    ('Verse 2',      [V1C, V2, V1, V_CR, V1, V2, V1, V_OP, V1, V2, V1, V_TT,
                      V1, V2, V1, V_OP, V1, V2, V_OPEN2, V_FILL2]),                    # 45-64
    ('Chorus',       [C1, C2, C3, C4, C1, C2, C7, C_RUN]),                           # 65-72
    ('Instrumental', [R1, R2, R3, R4, R1, R2, R3, R8]),                              # 73-80
    ('Bridge',       [Q1C, Q2, Q1, Q4, Q1, Q2, Q7, Q8]),                             # 81-88
    ('Last chorus',  [L1, L2, L3, L2, LR1, LR2, LR1, LR4, LQ, LQ, LQ, L_FILL]),      # 89-100
    ('Outro',        [Q1C, Q2, Q1, Q4, Q1, END1, FINAL]),                            # 101-107
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 107 - FIRST + 1, len(measures)

# Video times of the downbeats at the start of each score line (video bar, seconds),
# timed from the score cursor in the 1080p frames (it jumps to each note as it
# sounds; checked against the camera). The recording speeds up from about 81.5
# to 87 BPM and slows for the last bars, so a straight line through all of them
# is off by up to 2 s at the ends. So the sync also lists `points` (every 4-8
# bars), which the app interpolates between; start and bpm are the overall fit.
DOWNBEATS = [(5, 14.586), (9, 26.433), (13, 38.174), (15, 44.017), (17, 49.85), (19, 55.726),
             (21, 61.565), (23, 67.403), (25, 73.176), (27, 78.883), (29, 84.787), (31, 90.597),
             (33, 96.434), (37, 107.979), (41, 119.488), (45, 131.1), (47, 136.877), (49, 142.68),
             (51, 148.482), (53, 154.261), (55, 159.996), (57, 165.737), (59, 171.441), (61, 177.178),
             (63, 182.886), (65, 188.691), (69, 200.067), (73, 211.546), (77, 222.793), (81, 234.037),
             (83, 239.574), (85, 245.115), (87, 250.621), (89, 256.026), (93, 267.073), (97, 278.014),
             (101, 288.96), (103, 294.397), (105, 300.837)]


def fit(points):
    """Least-squares line through (our bar - 1, time): returns (start, seconds per bar)."""
    xs = [v - FIRST for v, _ in points]
    ys = [t for _, t in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - a * mx, a


_start, _bar = fit(DOWNBEATS)
START = round(_start, 2)     # video time of our bar 1 (the video's bar 4)
BPM = round(240 / _bar, 2)

POINT_BARS = [5, 9, 13, 17, 23, 29, 33, 41, 45, 51, 57, 65, 69, 73, 77, 81, 85, 89, 93, 97, 101, 103, 105]
POINTS = [[v - FIRST + 1, t_] for v, t_ in DOWNBEATS if v in POINT_BARS]
assert len(POINTS) == len(POINT_BARS)


def t(bar):
    """Video time of our bar's downbeat, interpolated through POINTS like the app does."""
    i = 0
    while i < len(POINTS) - 2 and bar >= POINTS[i + 1][0]:
        i += 1
    (b0, t0), (b1, t1) = POINTS[i], POINTS[i + 1]
    return round(t0 + (bar - b0) * (t1 - t0) / (b1 - b0))

score = {
    'format': 1,
    'id': 'zombie-full',
    'title': 'Zombie · Full Score',
    'difficulty': 4,
    'style': 'Rock',
    'description': ("The whole of Zombie from where the drums come in: an intro and chorus on loose open hi-hat "
                    "eighths with crash pushes on the 'and' of 4, verses on sixteenth-note hi-hats with a "
                    "cross-stick on 2 and 4, an instrumental riff with snare and crash in sixteenths, a quiet "
                    "bridge with accented hi-hats, and a last chorus with the kick on every eighth. Practise the "
                    "Zombie lessons before this one."),
    'focus': ['Whole-song form', "Crash pushes on the 'and' of 4", 'Sixteenth-note hi-hat with cross-stick'],
    'tempo': {'bpm': 84, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Zombie', 'artist': 'The Cranberries', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=RGI-Qd88KR4',
        'map': [],
        'sync': {'start': START, 'bpm': BPM, 'points': POINTS, 'hideVideo': True},
    },
    'measures': measures,
}

MAP = [
    (1, 'Intro', 'Hi-hat and snare pickup, then open hi-hat eighths with crash pushes; snare and tom fill (bar 9)'),
    (10, 'Verse 1', 'Sixteenth hi-hats, cross-stick on 2 and 4; small fills every four bars; snare fill (bar 29)'),
    (30, 'Chorus', "Open hi-hat eighths, crash on the 'and' of 4; snare and tom fill (bar 41)"),
    (42, 'Verse 2', 'Verse groove; open hi-hats and snare fill (bars 60-61)'),
    (62, 'Chorus', 'Chorus groove; snare run into the instrumental (bar 69)'),
    (70, 'Instrumental', 'The riff in sixteenths with crashes; snare sixteenths (bar 73)'),
    (78, 'Bridge', 'Sixteenth hi-hats accented on 2 and 4, no snare; snare build (bar 85)'),
    (86, 'Last chorus', 'Kick on every eighth; the riff; crash and snare on every beat (bars 94-96)'),
    (98, 'Outro', 'Bridge groove; snare fill and last hit (bars 103-104)'),
]


score['song']['map'] = [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP]
out = ROOT / 'patterns' / 's27e-zombie-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
