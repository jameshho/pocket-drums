#!/usr/bin/env python3.13
"""Full The Reason (Hoobastank) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=HKqHlIwaO6c (one line of score that turns pages, with a
cursor that moves along the bar). The video's bar 1 is a bar of quarter rests before the drums,
so our bar 1 is the video's bar 2 and our bar numbers are the video's minus one. The score is
77 video bars with no repeats, so the full score is the video's bars 2-77 as they are played.

Reading of the video's notation: x above the staff = closed hi-hat, o over a hi-hat = open
hi-hat, triangle on the top line = ride, circled x = crash, note in the third space = snare,
top space = high tom, middle line = mid tom, second space = floor tom, bottom space = kick,
slashed grace note before a snare = flam. The video marks its sections with double barlines
only; the section names are our reading of the song's lyrics.

Each bar is written as four beats separated by '|'. In a beat, two entries are eighths, four
are sixteenths, one is a quarter; an entry can have its length in front ('8.:', '8:', '16:')
and the others in the beat share what is left. Instruments: c crash, h closed hi-hat, o open
hi-hat, r ride, s snare, f flammed snare, t1 high tom, t2 mid tom, t3 floor tom, k kick,
p hi-hat foot, '-' rest; join hits with '+'.

Sync: tools/score-capture.js timed the cursor's downbeat for video bars 2-77
(.captures/the-reason/downbeats.json) and tools/fit-sync.py fitted them (--first 2): bar 1 at
2.87 s, 82.98 BPM, rms 0.034 s, max 0.093 s, so no points.

Writes patterns/s49h-the-reason-full.json; then run tools/the-reason-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2  # video bar of our bar 1 (video bar 1 is a bar of rests)

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 'r': 'rd', 's': 's', 'f': 's:fl', 't1': 't1', 't2': 't2', 't3': 't3',
         'k': 'k', 'p': 'hp'}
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


# ---- hi-hat grooves (intro, verses, pre-choruses, first chorus) ----
G = 'h+k h | h+s h | h+k h | h+s h'                              # eighth hi-hats, kick 1 and 3, snare 2 and 4
CRASH = 'c+k h | h+s h | h+k h | h+s h'
OPEN4 = 'h+k h | h+s h | h+k h | o+s o'                          # open hi-hat on beat 4 and its 'and'
OPEN_IN = 'h+k h | o+s o | o+k o | o+s o'                        # open hi-hat from beat 2
OPEN_FILL = 'h+k h | o+s o | 8:o+k 16:o 16:k | o+s o'            # open from beat 2, kick on the 'a' of 3
ALL_OPEN = 'o+k o | o+s o | 8:o+k 16:o 16:k | o+s o'             # open the whole bar, kick on the 'a' of 3

# ---- ride choruses ----
RIDE_C = 'c+k r | r+s r | r+k r | r+s r'                         # crash on 1, ride eighths
RIDE_K = 'r+k r | r+s r | r+k r | r+s r+k'                       # kick on the 'and' of 4
BUSY_C = 'c+k r | r+s r+k | r+k r | r+s r+k'                     # kicks on the 'and' of 2 and of 4
BUSY_SNARES = 'r+k r | r+s r+k | 8:r+k 16:r 16:k | 8:c+s 16:s 16:s'   # crash + snare on 4, two snare sixteenths
BUSY_CRASH4 = 'r+k r | r+s r+k | 8:r+k 16:r 16:k | c+s r+k'      # crash + snare on 4
BUSY_CRASHES = 'r+k r | r+s r+k | 8:r+k 16:r 16:k | c+s c+k'     # crashes on 4 and its 'and'
FILL = '8:c+k 16:r 16:k | 8:o+s 16:o 16:k | f t1 | 8:t2 16:t3 16:t3'  # flam, high tom, mid tom, two floor toms
END = 'r+k r | r+s r+k | 8:r+k 16:r 16:k | o+s'                  # open hi-hat + snare on 4, held
STOP = 'c+k | - | - | -'
REST = 'rest'

SECTIONS = [
    ('Intro',       [G, G, OPEN_IN]),                                                         # 1-3
    ('Verse 1',     [CRASH, G, G, G, G, G, G, G]),                                            # 4-11
    ('Pre-chorus',  [G, G, G, OPEN_FILL]),                                                    # 12-15
    ('Chorus',      [CRASH, OPEN4] * 4),                                                      # 16-23
    ('Verse 2',     [CRASH, G, G, G, G, G, G, OPEN4]),                                        # 24-31
    ('Pre-chorus',  [CRASH, G, G, ALL_OPEN]),                                                 # 32-35
    ('Chorus',      [RIDE_C, RIDE_K] * 4
                    + [BUSY_C, BUSY_SNARES, BUSY_C, BUSY_CRASH4, BUSY_C, BUSY_CRASHES, BUSY_C, FILL]),  # 36-51
    ('Break',       [STOP, REST, REST, REST]),                                                # 52-55
    ('Build',       [G, G, G, ALL_OPEN]),                                                     # 56-59
    ('Last chorus', [RIDE_C, RIDE_K, RIDE_C, RIDE_K, RIDE_C, RIDE_K, RIDE_C, BUSY_CRASH4,
                     RIDE_C, RIDE_K, RIDE_C, RIDE_K, RIDE_C, RIDE_K, RIDE_C, END]),           # 60-75
    ('Ending',      [STOP]),                                                                  # 76
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = {'hands': ['1 r'], 'feet': ['1 r']} if text == REST else bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 76, len(measures)

START, BPM = 2.87, 82.98


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', 'Eighth hi-hats, kick 1 and 3, snare 2 and 4; open hi-hat from beat 2 (bar 3)'),
    (4, 'Verse 1', 'The same groove with a crash on 1'),
    (12, 'Pre-chorus', 'Groove; open hi-hat lead-in with a kick on the "a" of 3 (bar 15)'),
    (16, 'Chorus', 'Crash every other bar, open hi-hat on beat 4 in between'),
    (24, 'Verse 2', 'Groove; open hi-hat on beat 4 (bar 31)'),
    (32, 'Pre-chorus', 'Groove; a whole bar of open hi-hat (bar 35)'),
    (36, 'Chorus', 'Ride; kick on the "and" of 4; more kicks and crashes from bar 44; tom fill (bar 51)'),
    (52, 'Break', 'Crash, then three bars of rest'),
    (56, 'Build', 'Hi-hat groove; a whole bar of open hi-hat (bar 59)'),
    (60, 'Last chorus', 'Ride chorus; held open hi-hat and snare on 4 (bar 75)'),
    (76, 'Ending', 'Last crash'),
]

score = {
    'format': 1,
    'id': 'the-reason-full',
    'title': 'The Reason · Full Score',
    'difficulty': 3,
    'style': 'Rock',
    'description': ("The whole of The Reason from the drums' first bar: an eighth-note hi-hat groove that "
                    "opens up before each chorus, a first chorus of crashes and open hi-hats, then ride "
                    "choruses with a kick on the 'and' of 4, sixteenth kicks on the 'a' of 3, crash and "
                    "snare hits, a flam and tom fill, a stop with three bars of rest and a held last note. "
                    "Practise The Reason lessons before this one."),
    'focus': ['Whole-song form', 'Open hi-hat and ride choruses', "Sixteenth kicks on the 'a' of 3"],
    'tempo': {'bpm': 83, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'The Reason', 'artist': 'Hoobastank', 'part': "Full song, from the drums' first bar",
        'video': 'https://www.youtube.com/watch?v=HKqHlIwaO6c',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's49h-the-reason-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
