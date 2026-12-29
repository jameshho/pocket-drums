#!/usr/bin/env python3.13
"""Full Love Story (Taylor Swift) score, transcribed from the video's page-by-page score.

Source: https://www.youtube.com/watch?v=xNPv5ESnmgg (119 BPM). The video's bar 1
is a count-in of four clicks, so our bar 1 is the video's bar 2. The score is
written with repeat signs; the cursor plays them out in time order, and the
bars here follow the cursor, so every repeat is written out. The video ends on
a single crash (our bar 115).

Reading of the video's notation: x above the staff = closed hi-hat, x with a
line through it = crash, note in the third space = snare, note in the top
space = high tom, in the second space = floor tom, in the bottom space = kick.
The build bars are snare and floor tom together on every eighth. The section
names follow the labels printed on the score where they fit, and our reading of
the form where they don't.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8.:', '8:', '16:'). Instruments: c crash, h closed hi-hat,
s snare, t1 high tom, t3 floor tom, k kick, '-' rest; join hits with '+'.

Writes patterns/s48g-love-story-full.json; then run tools/love-story-lessons.py
for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2  # video bar of our bar 1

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


# ---- intro and first half of the verse: hi-hat alone on 2 and 4 ----
H = '- | h | - | h'
# ---- second half of the verse: the kick joins on 1 ----
HK = 'k | h | - | h'

# ---- pre-chorus: kick on 1, the 'and' of 2 and 3, then a high tom (or a snare) on 4 ----
PT = 'k | - k | k | t1'
PS = 'k | - k | k | s'
# ---- the build: snare and floor tom together on every eighth ----
B = ' | '.join(['s+t3 s+t3'] * 4)

# ---- chorus groove: eighth hi-hats, kick on 1, 3 and the 'and' of 3, snare on 2 and 4 ----
G = 'h+k h | h+s h | h+k h+k | h+s h'
G_CR = 'c+k h | h+s h | h+k h+k | h+s h'

# ---- the break after chorus 1, and the last hit ----
HIT = 'h+k | - | - | -'
END = 'c+k | - | - | -'

SECTIONS = [
    ('Intro',        [H] * 8),                                     # 1-8
    ('Verse 1',      [H] * 8 + [HK] * 8),                          # 9-24
    ('Pre-chorus',   [PT, PS, PT, PT, PS, PT, PT, B]),             # 25-32
    ('Chorus 1',     [G_CR, G, G, G, G_CR, G, G, G]),              # 33-40
    ('Break',        [HIT, H]),                                    # 41-42
    ('Verse 2',      [G] * 8),                                     # 43-50
    ('Pre-chorus 2', [G] * 7 + [B]),                               # 51-58
    ('Chorus 2',     [G_CR, G, G, G_CR, G, G, G, B]),              # 59-66
    ('Chorus 3',     [G_CR, G, G, G_CR, G, G, G, B]),              # 67-74
    ('Post-chorus',  [G_CR, G, G, G, G_CR, G, G, G]),              # 75-82
    ('Bridge',       [H] * 12 + [B] * 4),                          # 83-98
    ('Last chorus',  [G_CR, G, G, G, G_CR, G, G, G]),              # 99-106
    ('Outro',        [G_CR, G, G, G, G_CR, G, G, G, END]),         # 107-115
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 115, len(measures)

# tools/fit-sync.py --first 2 through 115 downbeats timed from the score cursor
# (.captures/love-story/downbeats.json, video bars 2-116): max residual 0.052 s,
# so the straight line is enough and there are no points.
START = 2.61
BPM = 119.0


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', 'Hi-hat alone on 2 and 4'),
    (9, 'Verse 1', 'Hi-hat on 2 and 4; the kick joins on 1 at bar 17'),
    (25, 'Pre-chorus', "Kick on 1, the 'and' of 2 and 3, high tom or snare on 4; snare and floor-tom build (bar 32)"),
    (33, 'Chorus 1', "Eighth hi-hats, kick on 1, 3 and the 'and' of 3, snare on 2 and 4"),
    (41, 'Break', 'One hit, then the hi-hat on 2 and 4'),
    (43, 'Verse 2', 'The chorus groove'),
    (51, 'Pre-chorus 2', 'The chorus groove; build (bar 58)'),
    (59, 'Chorus 2', 'Crash every three bars; build (bar 66)'),
    (67, 'Chorus 3', 'As chorus 2; build (bar 74)'),
    (75, 'Post-chorus', 'The chorus groove'),
    (83, 'Bridge', 'Hi-hat on 2 and 4, then four bars of build (bars 95-98)'),
    (99, 'Last chorus', 'The chorus groove'),
    (107, 'Outro', 'The chorus groove; last crash (bar 115)'),
]

score = {
    'format': 1,
    'id': 'love-story-full',
    'title': 'Love Story · Full Score',
    'difficulty': 2,
    'style': 'Pop',
    'description': ("Love Story from the first bar to the last crash: a verse with the hi-hat alone on 2 and 4, "
                    "a pre-chorus of kicks with a high tom or snare on 4, and a chorus on eighth hi-hats with the "
                    "kick on 1, 3 and the 'and' of 3. Each section ends on a build of snare and floor tom "
                    "together on every eighth, and the bridge drops back to the hi-hat before four bars of build. "
                    "Practise the Love Story lessons before this one."),
    'focus': ['Whole-song form', 'Counting long sections', 'Snare and floor-tom build'],
    'tempo': {'bpm': 119, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Love Story', 'artist': 'Taylor Swift', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=xNPv5ESnmgg',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's48g-love-story-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
