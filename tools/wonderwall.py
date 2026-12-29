#!/usr/bin/env python3.13
"""Full Wonderwall (Oasis) score, transcribed from the video's paged score.

Source: https://www.youtube.com/watch?v=gdJzQ0hhOSU (about 87 BPM), a drum
score over the original recording, one line of four bars at a time with a
cursor and printed bar numbers. Bars 1-16 (intro and verse 1) are rests, so our
bar 1 is the video's bar 17: three beats of rest and the snare pickup into
verse 2. Our bar = video bar - 16. Video bar 40 (our bar 24) is a single 2/4
bar at the end of the chorus; video bars 41-42 are a crash and a bar of rest.
The drums stop on beat 2 of video bar 90 (our bar 74), and the score here stops
with them; video bars 91-94 are rests.

Reading of the video's notation: x on the top line = closed hi-hat, x with a
ledger line = crash, note in the third space = snare, in brackets = ghost
note, note in the top space = high tom, low on the staff = floor tom, bottom
space = kick. A single slash through a sixteenth's stem is two thirty-seconds
(a double), written here with '/' after the hit.

Each bar is written as beats separated by '|' (four, or two in the 2/4 bar).
In a beat, two entries are eighths, four are sixteenths, one is a quarter;
otherwise each entry has its length in front ('8:', '16:'). Instruments: c
crash, h closed hi-hat, s snare, g ghost snare, f flammed snare, t1 high tom,
t3 floor tom, k kick, '-' rest; join hits with '+'. A '/' after a hit plays it
twice as two thirty-seconds.

Writes patterns/s54h-wonderwall-full.json; then run tools/wonderwall-lessons.py
for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 17  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 's': 's', 'g': '(s)', 'f': 's:fl', 't1': 't1', 't3': 't3', 'k': 'k'}
# lengths in thirty-seconds
LEN = {32: '1', 24: '2.', 16: '2', 12: '4.', 8: '4', 6: '8.', 4: '8', 3: '16.', 2: '16', 1: '32'}
DUR = {'4': 8, '8.': 6, '8': 4, '16': 2, '32': 1}


def rests(start, length):
    """Rest entries covering [start, start+length) thirty-seconds, kept inside the beat grid."""
    out = []
    while length:
        for d in (32, 24, 16, 8, 4, 2, 1):
            if d > length:
                continue
            if d >= 8 and start % (16 if d == 24 else d):
                continue
            if d < 8 and (start % d or start % 8 + d > 8):
                continue
            out.append(f'{LEN[d]} r')
            start += d
            length -= d
            break
    return out


def bar(text, **extra):
    """Builds a measure from the beat notation described in the module docstring."""
    hands, feet = [], []  # (start, length, tokens)
    pos = 0
    beats = [b.split() for b in text.split('|')]
    assert len(beats) in (2, 4), text
    for beat in beats:
        default = {1: 8, 2: 4, 4: 2}.get(len(beat))
        for entry in beat:
            if ':' in entry and entry.split(':')[0] in DUR:
                dur, entry = entry.split(':', 1)
                n = DUR[dur]
            else:
                assert default, text
                n = default
            h, f, h2 = [], [], []
            for tok in entry.split('+'):
                if tok == '-':
                    continue
                double = tok.endswith('/')
                tok = tok.rstrip('/')
                (f if tok == 'k' else h).append(CODES[tok])
                if double:
                    assert tok != 'k', text
                    h2.append(CODES[tok])
            if h2:  # a double: the hit and its repeat as two thirty-seconds
                half = n // 2
                hands += [(pos, half, h), (pos + half, half, h2)]
                feet += [(pos, half, f), (pos + half, half, [])]
            else:
                hands.append((pos, n, h))
                feet.append((pos, n, f))
            pos += n
    assert pos == 8 * len(beats), (text, pos)

    def voice(slots):
        out, i = [], 0
        while i < len(slots):
            start, n, toks = slots[i]
            if toks:
                out.append(f"{LEN[n]} {' '.join(toks)}")
                i += 1
                continue
            j, length = i, 0
            while j < len(slots) and not slots[j][2]:
                length += slots[j][1]
                j += 1
            out += rests(start, length)
            i = j
        return out

    m = dict(hands=voice(hands), feet=voice(feet))
    m.update(extra)
    return m


# ---- the groove: eighth hi-hats; kick on 1 and its 'and' and on 3 and its 'and';
# snare on 2 and 4, the 'a' of 2, the 'e' of 3; a ghost on the 'e' of 1 and the 'a' of 4 ----
G1 = '16:h+k 16:g 8:h+k'          # beat 1 with the ghost
N1 = '16:h+k 16:s 8:h+k'          # beat 1, full snare (from the chorus on)
K1 = '16:h+k 16:k 8:h+k'          # beat 1, three kicks
CK1 = '16:c+k 16:k 8:h+k'         # the same under a crash
CS1 = '16:c+k 16:s 8:h+k'
CR1 = '8:c+k 8:h+k'               # crash with the kick on 1 and its 'and'
B2 = '8:h+s 16:h 16:s'
B2S = '8:h+s 16:h+s 16:s'
C2 = '8:c+s 16:h 16:s'
B3 = '16:h+k 16:s 8:h+k'
B3a = '16:h 16:s 8:h+k'           # kick on the 'and' only
B3b = '16:h+k 16:s 8:h'           # kick on 3 only
K3 = '16:h+k 16:k 8:h+k'
K3S = '16:h+k 16:s 16:h+k 16:k'
B4 = '8:h+s 16:h 16:s'
B4g = '8:h+s 16:h 16:g'
B4gd = '8:h+s 16:h 16:g/'         # the ghost doubled into the next bar
B4sd = '8:h+s 16:h 16:s/'
F3 = '16:h 16:s 16:h+k 16:s/'     # fill: beat 3
S4 = 's s s s'                    # fill: four snare sixteenths
S4d = 's s/ s s/'


def b(*beats, **extra):
    return bar(' | '.join(beats), **extra)


SCORE = [
    # video bar 17-24: verse 2
    ('Verse 2', [
        b('-', '-', '-', '8:f 16:s 16:s'),
        b('8:c+k 16:h 16:k', B2, B3a, B4gd),
        b(G1, B2, B3, B4g),
        b(G1, B2, B3a, B4gd),
        b(CR1, B2, B3, B4),
        b(G1, B2, B3, B4gd),
        b(G1, B2, B3, B4g),
        b(N1, B2, F3, S4),
    ]),
    # 25-32: pre-chorus
    ('Pre-chorus', [
        b(CR1, B2, B3, B4gd),
        b(G1, B2S, B3a, B4gd),
        b(G1, B2, B3, B4g),
        b(G1, B2S, F3, S4),
        b(CR1, B2, B3, B4),
        b('8:c+k 16:h 16:s', '8:c+k 16:h 16:g', '8:c+k 16:h 16:g', '16:c+k 16:g/ 8:s'),
        b(G1, B2, B3a, '16:h 16:k 8:h+s'),
        b(F3, '8:s 16:h+k 16:s', F3, S4),
    ]),
    # 33-42: chorus, the 2/4 bar, a crash and a bar of rest
    ('Chorus', [
        b('8:c+k 16:h+g 16:k', B2, B3, B4),
        b(N1, B2, B3a, B4),
        b(CS1, '8:h+s 16:h 16:g/', B3, '8:h+s 16:h+k 16:s'),
        b(N1, B2, '16:h+k 16:s 16:h+k 16:s/', S4),
        b('8:c+k 16:k 16:h+k', B2, B3, B4),
        b(N1, B2S, B3a, B4),
        b(CK1, B2, B3, B4gd),
        b(K1, B2, timeSignature='2/4'),
        b('c+k', '-', '-', '-', timeSignature='4/4'),
        b('-', '-', '-', '-'),
    ]),
    # 43-50: verse 3
    ('Verse 3', [
        b(CR1, B2, B3, B4),
        b(N1, B2S, B3a, B4),
        b(N1, B2, B3b, B4gd),
        b(N1, B2, B3a, B4),
        b(CR1, B2, B3, B4),
        b(N1, B2, B3b, B4),
        b(N1, B2, B3, B4gd),
        b(N1, B2S, F3, S4),
    ]),
    # 51-58: pre-chorus
    ('Pre-chorus', [
        b(CR1, B2, B3, B4),
        b(N1, B2S, F3, 's s/ s/ s/'),
        b(N1, B2, B3, B4),
        b(N1, S4, F3, S4),
        b(CR1, B2, B3, B4),
        b(CR1, '8:c+k 16:h 16:s', '8:c+k 16:h 16:s', 'k s/ s s/'),
        b(CS1, B2S, B3, '8:s 8:s'),
        b('16:h+k 16:s 16:h+s 16:k', '8:h+s 16:h+s 16:t1', F3, S4d),
    ]),
    # 59-66: chorus
    ('Chorus', [
        b(CR1, C2, B3a, B4),
        b(N1, B2, B3, B4gd),
        b(CS1, C2, '16:h 16:s 16:h+k 16:k', '16:h 16:k 8:h+s'),
        b('16:h 16:s 16:h+k 16:k', B2, '16:h+k 16:s 16:h+k 16:s', 't1 t1 t3 t3'),
        b(CK1, B2, K3, B4sd),
        b(K1, B2S, B3a, B4),
        b(K1, B2, '16:h 16:s 16:h+k 16:k', '16:h+k 16:k 8:h+s'),
        b(N1, B2, '16:h 16:s 16:s 16:s', S4),
    ]),
    # 67-74: chorus again
    ('Chorus', [
        b(CK1, B2, K3, B4),
        b(N1, '8:h+s 16:h 16:s/', B3, '16:h+s 16:s 16:h 16:s'),
        b(CK1, C2, K3S, '16:h+s 16:s 16:h 16:s'),
        b(K1, B2S, F3, S4d),
        b(CK1, '8:h+s 8:h', '16:h 16:s 16:h+k 16:g', '16:h 16:k 8:h+s'),
        b(N1, B2, B3a, B4),
        b(CK1, B2, B3, B4gd),
        b(N1, B2, '16:h 16:s 16:h 16:s/', S4),
    ]),
    # 75-82: chorus, last time
    ('Chorus', [
        b(CK1, B2, B3, B4gd),
        b(N1, B2, B3, B4),
        b(CK1, B2, B3, B4sd),
        b(N1, B2S, F3, '16:h+s 16:k 8:k'),
        b(CK1, B2, K3S, B4sd),
        b(N1, B2S, F3, S4d),
        b(CS1, C2, K3S, B4g),
        b(K3S, '8:h+s 16:h 16:k', '16:h 16:s 16:h+k 16:g/', S4),
    ]),
    # 83-90: outro
    ('Outro', [
        b(CK1, B2, K3S, B4gd),
        b(K1, '16:h+k 16:k 8:h+s', '16:h 16:s 16:h 16:k', '16:h+k 16:s/ 16:s 16:s'),
        b(K1, '8:h+s 8:h', K3, B4),
        b(K1, '16:h 16:k 8:h+s', '16:h+k 16:s 16:h 16:k', '16:h+k 16:s/ 16:s 16:s'),
        b(K1, B2, K3, B4),
        b(K1, '8:h+k 8:h+s', B3, B4sd),
        b(K1, B2, K3, B4),
        b('16:h+k 16:s 16:s 16:s', '16:h 16:s 8:c+k', '-', '-'),
    ]),
]

measures = []
for label, bars in SCORE:
    bars[0]['label'] = label
    measures += bars
measures[0]['dynamic'] = 'mf'
assert len(measures) == 74, len(measures)

# tools/fit-sync.py over 73 downbeats timed from the score cursor
# (.captures/wonderwall/downbeats.json, video bars 18-89). The 2/4 bar was folded
# in by counting the downbeats in half bars (--beats 2): max residual 0.20 s,
# rms 0.06 s. The furthest-off bars are single line changes (video bars 21, 43,
# 44, 47), cursor jitter rather than drift, so the straight line is kept and
# there are no points.
START = 44.39
BPM = 87.06


def t(bar):
    """Seconds into the video of our bar `bar` (bars after the 2/4 bar are half a bar earlier)."""
    beats = (bar - 1) * 4 - (2 if bar > 24 else 0)
    return round(START + beats * 60 / BPM)


MAP = [
    (1, 'Verse 2', "Snare pickup on 4, then eighth hi-hats with the kick on 1, 3 and their 'and', snare on 2, 4, the 'a' of 2 and the 'e' of 3, ghosts between"),
    (9, 'Pre-chorus', 'The same groove; quarter-note crashes (bar 14) and sixteenth snare fills (bars 12 and 16)'),
    (17, 'Chorus', 'Full snare on the e of 1; a 2/4 bar (bar 24), a crash and a bar of rest'),
    (27, 'Verse 3', 'The groove, with the snare on the e of 1 full'),
    (35, 'Pre-chorus', 'Snare fills with doubles; a high tom pickup (bar 42)'),
    (43, 'Chorus', 'More kicks on the e of 1 and 3; tom fill (bar 46)'),
    (51, 'Chorus', 'As before, with sixteenth snare fills'),
    (59, 'Chorus', 'As before'),
    (67, 'Outro', 'Kicks on the e of 1 and 3, snare fills; ends on a crash on the and of 2 (bar 74)'),
]

score = {
    'format': 1,
    'id': 'wonderwall-full',
    'title': 'Wonderwall · Full Score',
    'difficulty': 4,
    'style': 'Rock',
    'description': ("Wonderwall from the start of the drums to the end: eighth hi-hats over a sixteenth-note kick "
                    "and snare pattern, with ghost notes on the 'e' of 1 and the 'a' of 4, doubled snare notes "
                    "in the fills, a single 2/4 bar after the first chorus and a bar of rest before verse 3. "
                    "Practise the Wonderwall lessons before this one."),
    'focus': ['Whole-song form', 'Ghost notes in a sixteenth groove', 'Snare doubles in fills'],
    'tempo': {'bpm': 87, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Wonderwall', 'artist': 'Oasis', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=gdJzQ0hhOSU',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's54h-wonderwall-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
