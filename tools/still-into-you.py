#!/usr/bin/env python3.13
"""Full Still Into You (Paramore) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=qp8etdQjHPo (about 136 BPM). The drums
come in on the video's first bar with a crash, so our bar 1 is the video's bar
1. The video's last bar is a whole rest; the score ends on the bar before it
(bar 114). Every bar is written out; the video prints section letters (A-D)
but no bar numbers, so the section names are our reading of the form.

Reading of the video's notation: x above the staff = closed hi-hat, circled x
on the ledger line = crash, note in the third space = snare, slashed grace
note = flam, top space = high tom, fourth line = mid tom, second space = floor
tom, bottom space = kick.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, h closed hi-hat, s snare,
f snare flam, t1 high tom, t2 mid tom, t3 floor tom, k kick, '-' rest; join
hits with '+'.

Writes patterns/s43j-still-into-you-full.json; then run
tools/still-into-you-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

CODES = {'c': 'cr', 'h': 'hh', 's': 's', 'f': 's:fl', 't1': 't1', 't2': 't2', 't3': 't3', 'k': 'k'}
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


# ---- verse: hi-hat eighths, snare 2 and 4, kick 1, 'and' of 2, 3 and 'and' of 3 ----
GC = 'c+k h | h+s h+k | h+k h+k | h+s h'
G = 'h+k h | h+s h+k | h+k h+k | h+s h'
V3 = 'h+k h | h+s h+k | h+k h+s | h+s -'          # snare on the 'and' of 3 and on 4, then a gap
V4 = 'h+k h | h+s h+k | h+k h+k | h+s h+k'        # kick on the 'and' of 4
V_FILL = 'h+k h | h+s h+k | h+k f | t1 t2'         # flam on the 'and' of 3, high and mid tom on 4
VERSE = [GC, G, V3, V4, G, G, V3, V4, GC, G, V3, V4, G, G, V3, V_FILL]

# ---- pre-chorus: a crash and three bars' silence (later kick quarters), then a fill ----
STOP = 'c+k | - | - | -'
REST = '- | - | - | -'
PRE_FILL = '- - s s | 16:t1 16:s 8:t1 | 16:s 16:s 8:c+k | s s s s'
KQC = 'c+k | k | k | k'
KQ = 'k | k | k | k'
PRE_FILL2 = '8:k 16:s 16:t1 | 16:s 16:k 8:s | 16:s 16:s 8:c+k | s s s s'

# ---- chorus: hi-hat eighths, kick on every beat, snare 2 and 4 ----
CHC = 'c+k h | h+s+k h | h+k h | h+s+k h'
CH = 'h+k h | h+s+k h | h+k h | h+s+k h'
CH_SN = 'h+k h | h+s+k h | 8:h+k 16:s 16:s | 8:s+k 16:s 16:s'
CH_TT = 'h+k h | h+s+k h | 8:h+k 16:s 16:s | 8:s+k 16:t1 16:t1'
CH_FILL1 = '8:h+k 16:s 16:k | 8:f 16:s 16:s | 8:s 16:s 16:s | t1 t1 t2 t2'
CH_FILL2 = '8:h+k 16:s 16:t1 | 16:t1 16:s 8:k | 16:s 16:s 8:c+k | s s t1 t1'
CH_FILL3 = '8:h+k 16:s 16:s | h+k h+k | s s s s | s t1 t2 t3'

# ---- 'C' section: the same groove on the crash ----
CR = 'c+k c | c+s+k c | c+k c | c+s+k c'
CR_PUSH = 'c+k c | c+s c+k | c+k c+s | c+s k'      # 'Yeah, after all this'
CR_FLAMS = 'c+k c | c+s k | f k | f k'              # 'still into you'
CR_END = 'c+k c | s c+k | s s | c+k -'

# ---- interlude ----
INT_C = 'c+k - | h+s h+k | h+k h+k | h+s h'
INT_FILL = '8:k 16:s 16:t1 | 16:- 8:s 16:t1 | 16:s 8:s 16:k | s t1 t2 t3'

# ---- bridge: hi-hat on the 'ands' only, kick on every beat ----
DC = 'c+k h | s+k h | k h | s+k h'
D2 = 'k h | s+k h | k h | c+s k'
D4 = 'k h | s+k h | 8:k 16:h 16:s | s k'
D6 = 'k h | s+k h | k h | c+s+k -'
D8 = 'k h | s+k h | 8:k 16:h 16:s | s+k -'
TC = 'c+k h | s+k h | k t1 | s+k h'                 # high tom on the 'and' of 3
T = 'k h | s+k h | k t1 | s+k h'
T_FT = 'k h | s+k h | k t1 | s+k t3'               # and floor tom on the 'and' of 4
D_FILL = 'k h+s | k k | 16:s 16:s 8:h+k | 16:s 16:s 8:t3'

# ---- build: kick quarters, snare + floor tom eighths, tom fill ----
BUILD = 's+t3+k s+t3 | s+t3+k s+t3 | s+t3+k s+t3 | s+t3+k s+t3'
TOM_FILL = 's t1 t3 k | 8:s 16:s 16:t1 | t3 k s s | s t1 t2 t3'

# ---- outro ----
O1 = 'c+k - | h+s+k h | h+k h | h+s+k h'
O2 = 'c+k - | h+s+k h | h+k h+k | h+s k'
O3 = 'c+s k | h+s k | h+s k | h+s k'
O4 = 'c+s k | h+s k | h+s k | h+s h+s'

SECTIONS = [
    ('Intro',         [GC, G, V3, V4]),                                            # 1-4
    ('Verse 1',       VERSE[4:]),                                                  # 5-16
    ('Pre-chorus',    [STOP, REST, REST, PRE_FILL]),                               # 17-20
    ('Chorus',        [CHC, CH, CH, CH_SN, CH, CH, CH, CH_FILL1]),                 # 21-28
    ('Post-chorus',   [CR, CR, CR, CR_PUSH, CR, STOP]),                            # 29-34
    ('Interlude',     [INT_C, G, V3, INT_FILL]),                                   # 35-38
    ('Verse 2',       VERSE),                                                      # 39-54
    ('Pre-chorus',    [KQC, KQ, KQ, PRE_FILL2]),                                   # 55-58
    ('Chorus',        [CHC, CH, CH, CH_TT, CH, CH, CH, CH_FILL2]),                 # 59-66
    ('Post-chorus',   [CR, CR, CR, CR_PUSH, CR, CR_FLAMS]),                        # 67-72
    ('Bridge',        [DC, D2, DC, D4, DC, D6, DC, D8,
                       TC, T_FT, T, T_FT, TC, T_FT, T, D_FILL]),                   # 73-88
    ('Build',         [KQC, KQ, KQ, KQ, KQ, KQ, BUILD, TOM_FILL]),                 # 89-96
    ('Chorus',        [CHC, CH, CH, CH_SN, CH, CH, CH, CH_FILL3]),                 # 97-104
    ('Post-chorus',   [CR, CR, CR, CR_PUSH, CR, CR_END]),                          # 105-110
    ('Outro',         [O1, O2, O3, O4]),                                           # 111-114
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 114, len(measures)

# tools/fit-sync.py .captures/still-into-you/downbeats.json --first 1, through 106
# downbeats timed from the score cursor: max residual 0.10 s, so no points.
START, BPM = 11.50, 136.13


def t(n):
    return round(START + (n - 1) * 240 / BPM)


score = {
    'format': 1,
    'id': 'still-into-you-full',
    'title': 'Still Into You · Full Score',
    'difficulty': 4,
    'style': 'Pop',
    'description': ("The whole of Still Into You from where the drums come in: a verse on hi-hat eighths with "
                    "a syncopated kick, pre-choruses that stop dead or drop to kick quarters before a sixteenth "
                    "fill, choruses with the kick on every beat, the same groove on the crash, a bridge with the "
                    "hi-hat on the 'ands' and hits with rests after them, a build on snare and floor tom, and a "
                    "short outro. Practise the Still Into You lessons before this one."),
    'focus': ['Whole-song form', 'Stops and coming back in', 'Sixteenth-note snare and tom fills'],
    'tempo': {'bpm': 136, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Still Into You', 'artist': 'Paramore', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=qp8etdQjHPo',
        'map': [],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

MAP = [
    (1, 'Intro', 'Verse groove with a crash on 1'),
    (5, 'Verse 1', "Hi-hat eighths, kick on 1, the 'and' of 2, 3 and the 'and' of 3; flam and tom fill (bar 16)"),
    (17, 'Pre-chorus', 'Crash, three bars of silence, then a snare and tom fill (bar 20)'),
    (21, 'Chorus', 'Kick on every beat; snare sixteenths (bar 24), flam fill (bar 28)'),
    (29, 'Post-chorus', 'The chorus groove on the crash; a stop (bar 34)'),
    (35, 'Interlude', 'Verse groove; syncopated snare and tom fill (bar 38)'),
    (39, 'Verse 2', 'Verse groove; flam and tom fill (bar 54)'),
    (55, 'Pre-chorus', 'Kick quarters, then a snare and tom fill (bar 58)'),
    (59, 'Chorus', 'Chorus groove; tom fill (bar 66)'),
    (67, 'Post-chorus', 'Crash groove; snare flams (bar 72)'),
    (73, 'Bridge', "Hi-hat on the 'ands', hits with rests; high and floor tom from bar 81"),
    (89, 'Build', 'Kick quarters, snare + floor tom eighths, tom fill (bar 96)'),
    (97, 'Chorus', 'Chorus groove; snare and tom fill (bar 104)'),
    (105, 'Post-chorus', 'Crash groove'),
    (111, 'Outro', 'Crash on 1, then snare on every beat with the kick between'),
]

score['song']['map'] = [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP]
out = ROOT / 'patterns' / 's43j-still-into-you-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
