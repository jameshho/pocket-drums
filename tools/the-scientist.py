#!/usr/bin/env python3.13
"""Full The Scientist (Coldplay) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=9wgOzA90qs4 (about 73 BPM). The first
verse and chorus are piano and voice only: the video writes them as
multi-measure rests (its bars 1-6 hold 42 bars of rest). The drums come in at
the video's bar 7 (2:18) with "I was just guessin'", so the score starts there:
our bar 1 is the video's bar 7, and the final crash after the video's bar 52 is
our bar 47. The video writes verses 2 and 3 as a repeat with two endings and the
outro as repeats; they are written out here.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
note = open hi-hat (+ = closed again), circled x and x on the ledger line =
crash (the outro rides the crash), note in the third space = snare, in the top
space = high tom, on the fourth line = mid tom, in the second space = floor tom,
in the bottom space = kick. The section names are our reading of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, h closed hi-hat, o open
hi-hat, s snare, t1 high tom, ft1 flam on the high tom, t2 mid tom, t3 floor
tom, k kick, '-' rest; join hits with '+'.

Writes patterns/s55i-the-scientist-full.json; then run
tools/the-scientist-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 7  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 's': 's', 't1': 't1', 'ft1': 't1:fl', 't2': 't2', 't3': 't3', 'k': 'k'}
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


# ---- verses: eighth hi-hats, kick on 1, 3 and the 'and' of 3, snare on 2 and 4 ----
V = 'h+k h | h+s h | h+k h+k | h+s h'
V_CR = 'c+k h | h+s h | h+k h+k | h+s h'
V_OPEN = 'h+k h | h+s h | h+k h+k | h+s o'
# open hi-hat on the 'and' of 3, then snare, snare, high tom on 4
V_FILL = 'h+k h | h+s h | h+k o+k | 16:s 16:s 8:t1'
# a kick on the 'and' of 2, then snare, high tom, mid tom on 4
V_FILL2 = 'h+k h | h+s h+k | h+k o+k | 16:s 16:t1 8:t2'

# ---- chorus: every other bar adds the kick on the 'and' of 1 ----
C = 'h+k h+k | h+s h | h+k h+k | h+s h'
C_OPEN = 'h+k h+k | h+s h | h+k h+k | h+s o'
STOP = 'c+k | - | - | -'

# ---- outro: crash eighths, kick on 1, the 'and' of 1, 3 and the 'and' of 3 ----
O = 'c+k c+k | c+s c | c+k c+k | c+s c'
O_SS = 'c+k c+k | c+s c | c+k c+k | 8:c+s 16:s 16:s'
O_TOM = 'c+k c+k | c+s c | c+k t1 | 16:s 16:t1 8:t2'
O_16 = 'c+k c+k | c+s c | c+k c+k | s s t1 t1'
O_END = 'c+k c+k | c+s c | c+k ft1 | 16:t2 16:t2 8:t3'

VERSE = [V_CR, V, V, V_OPEN, V, V, V]

SECTIONS = [
    ('Verse 2', VERSE + [V_FILL]),                                         # 1-8
    ('Verse 3', VERSE + [V_FILL2]),                                        # 9-16
    ('Chorus',  [V_CR, C, V, C_OPEN, V, C, V, C_OPEN, V_FILL, STOP]),      # 17-26
    ('Outro',   [O, O, O, O_SS, O, O, O, O_TOM, O, O, O, O_SS,
                 O, O, O, O_16, O, O, O, O_END, STOP]),                    # 27-47
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 47, len(measures)

# tools/fit-sync.py --first 7 --from 7 through 46 downbeats timed from the score cursor
# (.captures/the-scientist/downbeats.json, video bars 7-52; bars 2-6 are the multi-measure rests):
# max residual 0.117 s, so the straight line is enough and there are no points.
START = 137.74
BPM = 73.29


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Verse 2', "Drums come in with a crash: eighth hi-hats, kick on 1, 3 and the 'and' of 3, snare on 2 and 4; "
                   "open hi-hat on the 'and' of 4 (bar 4); snare and tom fill (bar 8)"),
    (9, 'Verse 3', "As verse 2; the fill adds a kick on the 'and' of 2 (bar 16)"),
    (17, 'Chorus', "Kick on the 'and' of 1 every other bar; fill (bar 25), crash stop (bar 26)"),
    (27, 'Outro', "Crash eighths, kick on 1, its 'and', 3 and its 'and'; a fill every fourth bar; final crash (bar 47)"),
]

score = {
    'format': 1,
    'id': 'the-scientist-full',
    'title': 'The Scientist · Full Score',
    'difficulty': 2,
    'style': 'Pop',
    'description': ("The Scientist from where the drums come in: slow eighth hi-hats with the kick on 1, 3 and the "
                    "'and' of 3 and the snare on 2 and 4; an open hi-hat on the 'and' of 4 and short snare and tom "
                    "fills; a chorus that adds the kick on the 'and' of 1 every other bar and ends on a crash stop; "
                    "an outro played on the crash. Practise the The Scientist lessons before this one."),
    'focus': ['Whole-song form', 'Open hi-hat on the off-beat', 'Short fills at a slow tempo'],
    'tempo': {'bpm': 73, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'The Scientist', 'artist': 'Coldplay', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=9wgOzA90qs4',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's55i-the-scientist-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
