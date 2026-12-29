#!/usr/bin/env python3.13
"""Full I Just Might (Bruno Mars) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=zVvh5rkeiDI (the score is marked 103 BPM).
After a four-click count-in (left out), the drums start at the video's bar 1, a
bar of sixteenth hi-hats over four kicks, so our bar numbers are the video's.
The video already writes out its D.S., coda and repeat (89 bars in a row), so
the score is the video's bars as they are played.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat, + over a note or a beat = hi-hat closed with the foot,
circled x = crash, > = accent, note in the third space = snare, top space =
high tom, bottom space = kick. The video's section names (Intro, Verse, Chorus,
Interlude, Bridge, Outro) are kept; the pre-chorus is our reading of the lyrics.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; an entry can have its length
in front ('8.:', '8:', '16:') and the others in the beat share what is left. Instruments: c crash, h closed hi-hat,
o open hi-hat, s snare, t1 high tom, k kick, p hi-hat foot, '-' rest; join hits
with '+'; '>' after an instrument accents it.

Sync: tools/score-capture.js timed the cursor's downbeat for video bars 2-89
(.captures/i-just-might/downbeats.json) and tools/fit-sync.py fitted them
(--first 1): bar 1 at 4.67 s, 102.99 BPM, rms 0.046 s, max 0.23 s (cursor
readings at bars 51 and 75). `points` are the measured downbeats every 4 bars,
as fit-sync printed them.

Writes patterns/s46h-i-just-might-full.json; then run tools/i-just-might-lessons.py
for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 1  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 's': 's', 't1': 't1', 'k': 'k', 'p': 'hp'}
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
        fixed = sum(DUR[e.split(':')[0]] for e in beat if ':' in e)
        loose = sum(':' not in e for e in beat)
        default = (4 - fixed) // loose if loose and (4 - fixed) % loose == 0 else None
        for entry in beat:
            if ':' in entry:
                dur, entry = entry.split(':')
                n = DUR[dur]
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


# ---- verse groove: sixteenth hi-hats accented on every 'and', kick on every beat,
#      the snare in place of the hi-hat on 2 and 4 ----
LEAD = 'h+k h h> h | h+k h h> h | h+k h h> h | h+k h h> h'           # no snare: four on the floor
GROOVE = 'h+k h h> h | s+k h h> h | h+k h h> h | s+k h h> h'
CRASH = '8:c+k 16:h> 16:h | s+k h h> h | h+k h h> h | s+k h h> h'
OPEN4 = 'h+k h h> h | s+k h h> h | h+k h h> h | 8:s+k 8:o'           # open hi-hat on the 'and' of 4
PICKUP = 'h+k h> h> h | s+k h h> h | h+k h h> s | 8:s+k 8:o'         # snare on the 'a' of 3, open on the 'and' of 4
SNARES = 'h+k h> h> h | s+k h h> h | h+k h s s | 8:s+k 8:o'          # two snares on the 'and' and 'a' of 3

# ---- chorus: open hi-hat on every 'and', closed by the foot with the snare on 2 and 4 ----
OPEN = 'h+k h 8:o | s+k+p h 8:o | h+k h 8:o | s+k+p h 8:o'
OPEN_CRASH = '8:c+k 8:o | s+k+p h 8:o | h+k h 8:o | s+k+p h 8:o'
OPEN_SNARE = 'h+k h 8:o | s+k+p h 8:o | h+k h 8:o | s+k+p h o s'     # snare on the 'a' of 4
HITS = 'h+k h 8:o | 16:s+k+p 16:s 8:o | 8:c+k 8:o | 8:c+k 8:o'       # crashes on 3 and 4
TOM_FILL = '8:c+k 8:o | s+k+p h 8:o | h+k h 8:o | s+k s t1 t1'
SNARE_FILL = '8:c+k 8:o | s+k+p h 8:o | h+k h s s | s+k s s s'
STOP = 'h+k h s h | s+k h h s | 8:s 8:c+k | 16:- 8.:c+k'              # crash + kick on the 'and' of 3 and the 'e' of 4

# ---- single bars ----
BREAK1 = 'p+k | h | - | h'                                            # verse 2: the band drops out
BREAK2 = '- | h | 16:- 16:s 8:k+o | s+p k h s'
FILL57 = '8:c+k 8:o | s+k+p h 8:o | h+k s s s | s+k s s s'
BRIDGE_CRASH = '8:c+k 16:h> 16:h | h+k h h> h | h+k h h> h | h+k h h> h'
BRIDGE_PICKUP = 'h+k h h> h | h+k h h> h | h+k h h> s | 8:s+k 8:o'
HITS67 = 'h+k h h> h | 16:s+k+p 16:s 8:o | 8:c+k 8:o | 8:c+k 8:o'
STOP77 = '8:c+k 16:s 16:s | s s s s | 8:s 8:c+k | 16:- 8.:c+k'
FILL85 = '8:c+k 8:o | s+k+p h 8:o | 8:h+k 16:s 16:s | s+k s s s'
END = 'h+k h> h> h | s+k h h> h | h+k h s s | s+k'

SECTIONS = [
    ('Intro',       [LEAD, CRASH, GROOVE, GROOVE, PICKUP]),                                   # 1-5
    ('Verse 1',     [GROOVE, GROOVE, GROOVE, OPEN4, GROOVE, GROOVE, GROOVE]),                 # 6-12
    ('Pre-chorus',  [PICKUP, GROOVE, GROOVE, GROOVE, OPEN4, GROOVE, GROOVE, OPEN, STOP]),     # 13-21
    ('Chorus',      [OPEN_CRASH, OPEN, OPEN, OPEN_SNARE, OPEN, HITS, TOM_FILL, SNARE_FILL]),  # 22-29
    ('Interlude',   [CRASH, GROOVE, GROOVE, SNARES]),                                         # 30-33
    ('Verse 2',     [BREAK1, BREAK2, CRASH, OPEN4, GROOVE, GROOVE, GROOVE]),                  # 34-40
    ('Pre-chorus',  [PICKUP, GROOVE, GROOVE, GROOVE, OPEN4, GROOVE, GROOVE, OPEN, STOP]),     # 41-49
    ('Chorus',      [OPEN_CRASH, OPEN, OPEN, OPEN_SNARE, OPEN, HITS, OPEN_CRASH, FILL57]),    # 50-57
    ('Bridge',      [BRIDGE_CRASH, LEAD, LEAD, BRIDGE_PICKUP, CRASH, GROOVE, GROOVE, GROOVE,
                     GROOVE, HITS67, OPEN_CRASH, STOP]),                                      # 58-69
    ('Chorus',      [OPEN_CRASH, OPEN, OPEN, OPEN_SNARE, OPEN, HITS, OPEN_CRASH, STOP77]),    # 70-77
    ('Last chorus', [OPEN_CRASH, OPEN, OPEN, OPEN_SNARE, OPEN, HITS, TOM_FILL, FILL85]),      # 78-85
    ('Outro',       [CRASH, GROOVE, GROOVE, END]),                                            # 86-89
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

START, BPM = 4.67, 102.99
POINTS = [[2, 6.984], [6, 16.313], [10, 25.584], [14, 34.922], [18, 44.288], [22, 53.625],
          [26, 62.934], [30, 72.272], [34, 81.553], [38, 91.022], [42, 100.2], [46, 109.519],
          [50, 118.875], [54, 128.311], [58, 137.541], [62, 146.822], [66, 156.141],
          [70, 165.375], [74, 174.788], [78, 184.209], [82, 193.397], [86, 202.734], [89, 209.737]]


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', 'Sixteenth hi-hats accented on the "and", kick on every beat; snare on 2 and 4 from bar 3'),
    (6, 'Verse 1', 'Verse groove; open hi-hat on the "and" of 4 (bar 9)'),
    (13, 'Pre-chorus', 'Verse groove; open hi-hats on the "and" (bar 20); stop (bar 21)'),
    (22, 'Chorus', 'Open hi-hat on every "and", closed by the foot; hits (bar 27); fills (bars 28-29)'),
    (30, 'Interlude', 'Verse groove with a crash; snare pickup (bar 33)'),
    (34, 'Verse 2', 'Band drops out (bars 34-35), then the verse groove'),
    (41, 'Pre-chorus', 'Verse groove; open hi-hats (bar 48); stop (bar 49)'),
    (50, 'Chorus', 'Open hi-hat groove; hits (bar 55); snare fill (bar 57)'),
    (58, 'Bridge', 'Hi-hats and four on the floor, no snare; verse groove from bar 62; stop (bar 69)'),
    (70, 'Chorus', 'Open hi-hat groove; hits (bar 75); snare fill and stop (bar 77)'),
    (78, 'Last chorus', 'Open hi-hat groove; hits (bar 83); fills (bars 84-85)'),
    (86, 'Outro', 'Verse groove; last snare on 1 (bar 89)'),
]

score = {
    'format': 1,
    'id': 'i-just-might-full',
    'title': 'I Just Might · Full Score',
    'difficulty': 3,
    'style': 'Funk & Disco',
    'description': ("The whole of I Just Might from the drums' first bar: sixteenth hi-hats accented on every "
                    "'and' over a kick on every beat, with the snare in place of the hi-hat on 2 and 4; a "
                    "disco chorus with the open hi-hat on every 'and', closed by the foot; crash hits and "
                    "stops, sixteenth snare fills, a second verse where the band drops out and a bridge with "
                    "no snare. Practise the I Just Might lessons before this one."),
    'focus': ['Whole-song form', 'Accents on the "and"', 'Open hi-hat closed with the foot'],
    'tempo': {'bpm': 103, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'I Just Might', 'artist': 'Bruno Mars', 'part': "Full song, from the drums' first bar",
        'video': 'https://www.youtube.com/watch?v=zVvh5rkeiDI',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True, 'points': POINTS},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's46h-i-just-might-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
