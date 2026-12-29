#!/usr/bin/env python3.13
"""Full Blank Space (Taylor Swift) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=JpWt3ydGxX8 (the score is marked 80 BPM;
the recording runs at 96). The drums start at the video's bar 1, with the snare
on 2 and 4 under the intro, so our bar numbers are the video's. The video
writes verse 2, pre-chorus 2 and chorus 2 as a D.S. back to the verse; here
they are written out (bars 37-68 are bars 3-34 again), and the last chorus
(bars 77-91) is the first chorus again with a different last bar. The video's
closing whole-rest bar is left out.

Reading of the video's notation: x above the staff = closed hi-hat, circled
x = crash, note in the third space = snare, small grace note before it = flam,
note in the top space = high tom, on the fourth line = mid tom, in the second
space = floor tom, in the bottom space = kick. The section names are our
reading of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8.:', '8:', '16:'). Instruments: c crash, h closed hi-hat,
s snare, f flammed snare, t1 high tom, t2 mid tom, t3 floor tom, k kick,
'-' rest; join hits with '+'.

Writes patterns/s45h-blank-space-full.json; then run tools/blank-space-lessons.py
for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 1  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 's': 's', 'f': 's:fl', 't1': 't1', 't2': 't2', 't3': 't3', 'k': 'k'}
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


# ---- intro and verse: snare on 2 and 4, kick on 1, the 'a' of 1 and the 'and' of 2 ----
INTRO = '- | s | - | s'
A = '8.:k 16:k | s k | - | s'
B = '8.:k 16:k | s k | - k | s'
V_FILL = '8.:k 16:k | s k | - k+h | 8:s 16:t1 16:t1'

# ---- pre-chorus and chorus: eighth hi-hats, kick on 1, the 'a' of 1, the 'and' of 2 (and of 3) ----
P1 = 'c+k - h k | s+h k+h | h h | s+h h'
P2 = 'k+h - h k | s+h k+h | h k+h | s+h h'
P3 = 'k+h - h k | s+h k+h | h h | s+h h'
P_FILL = '8.:k 16:k | - f | 8:k 16:t1 16:k | 16:s 16:t1 8:t3'

C1 = 'c+k - h k | s+h k+h | h k+h | s+h h'
C_F = 'k+h - h k | s+h k+h | h s k+h - | s+h k s s'
C_FILL = 'k+h - h k | s+h k+h | 16:s 16:s 8:k+h | s t1 t3 t3'
C_LAST = 'c+k - h k | s+h k+h | h s k+h - | s+h k s s'
C_STOP = '8:k 16:t1 16:t1 | 16:t3 16:k 8:f | - | -'

# ---- interlude ----
I1 = '8.:c+k 16:k | s k | - | s'
I2 = '8.:k 16:k | s k | - k | f'

# ---- bridge: flams on 2 and 4, then the groove on the floor tom ----
Q1 = '8.:c+k 16:k | f | - k | f'
Q2 = '8.:k 16:k | f | - k | f k t3 t3'
Q5 = 'c+k - t3 k | s+t3 k+t3 | t3 k+t3 | s+t3 t3'
Q6 = 'k+t3 - t3 k | s+t3 k+t3 | 16:t3 16:t1 8:k+t3 | s+t3 k t3 t3'
Q7 = '8.:c+k 16:k | f k | 16:t3 8:t1 16:k | f k t3 t1'
Q8 = '- k f k | 16:t3 8:t1 16:k | f k s t1 | t2 t2 t3 t3'

END = '8:c+k 16:t1 16:t1 | 16:t3 16:k 8:s+h | - | -'

VERSE = [A, B, A, B, A, B, A, V_FILL]                            # 8 bars
PRE = [P1, P2, P3, P2, P3, P2, P3, P_FILL]                       # 8 bars
CHORUS = [C1, P2, P2, C_F, C1, P2, C1, C_FILL,
          C1, P2, P2, C_F, C1, P2, C_LAST, C_STOP]               # 16 bars

SECTIONS = [
    ('Intro',       [INTRO, INTRO]),                 # 1-2
    ('Verse 1',     VERSE),                          # 3-10
    ('Pre-chorus',  PRE),                            # 11-18
    ('Chorus',      CHORUS),                         # 19-34
    ('Interlude',   [I1, I2]),                       # 35-36
    ('Verse 2',     VERSE),                          # 37-44
    ('Pre-chorus',  PRE),                            # 45-52
    ('Chorus',      CHORUS),                         # 53-68
    ('Bridge',      [Q1, Q2, Q1, Q2, Q5, Q6, Q7, Q8]),  # 69-76
    ('Last chorus', CHORUS[:-1] + [END]),            # 77-92
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 92, len(measures)

# tools/fit-sync.py through 71 downbeats timed from the score cursor
# (.captures/blank-space/downbeats.json, video bars 2-92): max residual 0.025 s,
# so the straight line is enough and there are no points.
START = 2.37
BPM = 96.02


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', 'Snare on 2 and 4 alone'),
    (3, 'Verse 1', "No hi-hat: kick on 1, the 'a' of 1 and the 'and' of 2, snare on 2 and 4; tom fill (bar 10)"),
    (11, 'Pre-chorus', "Eighth hi-hats join; kick on the 'and' of 3 every other bar; flam and tom fill (bar 18)"),
    (19, 'Chorus', 'Crash every few bars, snare pickups on the last beat; stops dead after bar 34'),
    (35, 'Interlude', 'Verse groove with a crash, flam on 4'),
    (37, 'Verse 2', 'As verse 1'),
    (45, 'Pre-chorus', 'As before'),
    (53, 'Chorus', 'As before'),
    (69, 'Bridge', 'Flams on 2 and 4, then the groove moves to the floor tom; tom fills (bars 75-76)'),
    (77, 'Last chorus', 'Chorus again; last hit (bar 92)'),
]

score = {
    'format': 1,
    'id': 'blank-space-full',
    'title': 'Blank Space · Full Score',
    'difficulty': 3,
    'style': 'Pop',
    'description': ("The whole of Blank Space: verses with no hi-hat, just a kick on 1, the 'a' of 1 and the 'and' "
                    "of 2 under the snare on 2 and 4; pre-choruses and choruses with eighth hi-hats over the same "
                    "kick, sixteenth snare pickups and short tom fills; a bridge with flams and a floor-tom groove. "
                    "Practise the Blank Space lessons before this one."),
    'focus': ['Whole-song form', "Kick on the 'a' of 1", 'Sixteenth snare and tom fills'],
    'tempo': {'bpm': 96, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Blank Space', 'artist': 'Taylor Swift', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=JpWt3ydGxX8',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's45h-blank-space-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
