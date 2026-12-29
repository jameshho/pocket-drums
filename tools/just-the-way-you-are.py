#!/usr/bin/env python3.13
"""Full Just The Way You Are (Bruno Mars) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=um4x8GmCGUc (about 109 BPM). The video
opens with four bars of rest, so our bar 1 is the video's bar 5, where the kick
comes in on the quarter notes. The video stops at its bar 80 (our bar 76), the
fill out of the bridge, and the score here stops with it. Verse 2 and chorus 2
repeat verse 1 and chorus 1 bar for bar.

Reading of the video's notation: x above the staff = closed hi-hat, circled
x = crash, note in the third space = snare, note in the top space = high tom,
on the fourth line = mid tom, in the second space = floor tom, in the bottom
space = kick. The beams in this engraving often merge, so the sixteenths were
checked against the score cursor's timing. The section names are our reading
of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8.:', '8:', '16:'). Instruments: c crash, h closed hi-hat,
s snare, t1 high tom, t2 mid tom, t3 floor tom, k kick, '-' rest; join hits
with '+'.

Writes patterns/s47f-just-the-way-you-are-full.json; then run
tools/just-the-way-you-are-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 5  # video bar of our bar 1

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



# ---- intro: kick on the quarter notes, then a short fill ----
K = 'k | k | k | k'
IF = 'k | k | k t1 | 8:s 16:s 16:s'

# ---- verse: eighth hi-hats, kick on 1, the 'a' of 1 and the 'and' of 3; snare on 2 and 4, their 'a' and the 'e' of 3 ----
V = "8:h+k 16:h 16:k | 8:s+h 16:h 16:s | 16:h 16:s 8:h+k | 8:s+h 16:h 16:s"
V_CR = "8:c+k 16:h 16:k | 8:s+h 16:h 16:s | 16:h 16:s 8:h+k | 8:s+h 16:h 16:s"
V_END = "8:h+k 16:h 16:k | 8:s+h 16:h 16:s | 16:h 16:s 8:h+k | 8:s+h 16:s 16:s"
V_FILL = "8:h+k 16:h 16:k | 8:s+h 16:h 16:s | 16:s 16:s 8:t1 | t2 t2 t3 t3"

# ---- chorus, first half: no snare, kick on every beat under an eighth and two sixteenth hi-hats ----
CA = ' | '.join(['8:h+k 16:h 16:h'] * 4)
CA_CR = ' | '.join(['8:c+k 16:h 16:h'] + ['8:h+k 16:h 16:h'] * 3)
CA16 = '8:h+k 16:h 16:h | 8:h+k 16:h 16:h | h+k h h h | 8:h+k 16:h 16:h'
CA_FILL = '8:h+k 16:h 16:h | 8:h+k 16:h 16:h | h+k h h h | 8:s+k 16:t1 16:t1'

# ---- chorus, second half: the same hi-hat with the snare on 2 and 4 ----
CB = '8:h+k 16:h 16:h | 8:s+k 16:h 16:h | 8:h+k 16:h 16:h | 8:s+k 16:h 16:h'
CB_CR = '8:c+k 16:h 16:h | 8:s+k 16:h 16:h | 8:h+k 16:h 16:h | 8:s+k 16:h 16:h'
CB16 = '8:h+k 16:h 16:h | 8:s+k 16:h 16:h | h+k h h h | 8:s+k 16:h 16:h'
CB_END = '8:h+k 16:h 16:h | 8:s+k 16:h 16:h | h+k h h h | s+k h'
CB_FILL = '8:h+k 16:h 16:h | 8:s+k 16:h 16:h | 8:h+k 16:t1 16:t1 | 16:t2+k 16:t2 8:t3'

# ---- the fill out of the bridge, where the video stops ----
END = '8:h+k 16:s 16:s | 8:s+k 16:t1 16:t1 | 8:t1+k 16:t2 16:t2 | t3+k t3 c c'

VERSE = [V_CR, V, V, V, V, V, V, V_END, V_CR, V, V, V, V, V, V, V_FILL]   # 16 bars
CHORUS_A = [CA_CR, CA16, CA, CA16, CA, CA16, CA, CA_FILL]               # 8 bars
X = [CB_CR, CB16, CB, CB_END]
Y = [CB, CB16, CB, CB_FILL]

SECTIONS = [
    ('Intro',          [K, K, K, IF]),                 # 1-4
    ('Verse 1',        VERSE),                         # 5-20
    ('Chorus',         CHORUS_A),                      # 21-28
    ('Chorus, part 2', X + Y),                         # 29-36
    ('Verse 2',        VERSE),                         # 37-52
    ('Chorus',         CHORUS_A),                      # 53-60
    ('Chorus, part 2', X),                             # 61-64
    ('Bridge',         Y + X + [CB, CB16, CB, END]),   # 65-76
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 76, len(measures)

# tools/fit-sync.py --first 5 --to 80 through 79 downbeats timed from the score cursor
# (.captures/just-the-way-you-are/downbeats.json, video bars 2-80; 81-82 are the outro card): max residual
# 0.087 s, so the straight line is enough and there are no points.
START = 11.64
BPM = 109.05


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', 'Kick on the quarter notes, then a short snare and tom fill (bar 4)'),
    (5, 'Verse 1', "Eighth hi-hats; kick on 1, its 'a' and the 'and' of 3; snare on 2 and 4, their 'a' and the 'e' of 3; tom fill (bar 20)"),
    (21, 'Chorus', 'No snare: kick on every beat under an eighth and two sixteenth hi-hats'),
    (29, 'Chorus, part 2', 'Snare back on 2 and 4; tom fill (bar 36)'),
    (37, 'Verse 2', 'As verse 1'),
    (53, 'Chorus', 'As before'),
    (61, 'Chorus, part 2', 'As before'),
    (65, 'Bridge', 'Chorus part 2 groove; long tom fill (bar 76), where the video ends'),
]

score = {
    'format': 1,
    'id': 'just-the-way-you-are-full',
    'title': 'Just The Way You Are · Full Score',
    'difficulty': 4,
    'style': 'Pop',
    'description': ("Just The Way You Are as far as the video goes: verses on eighth hi-hats with sixteenth kicks and "
                    "snares between them, on the 'a' of 1, the 'e' of 3 and the 'a' of 2 and 4; choruses with the kick on every beat under an eighth "
                    "and two sixteenth hi-hats, first with no snare and then with the snare on 2 and 4; sixteenth "
                    "tom fills between the sections. Practise the Just The Way You Are lessons before this one."),
    'focus': ['Whole-song form', "Kick and snare on the 'a'", 'Sixteenth tom fills'],
    'tempo': {'bpm': 109, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Just The Way You Are', 'artist': 'Bruno Mars', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=um4x8GmCGUc',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's47f-just-the-way-you-are-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
