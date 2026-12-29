#!/usr/bin/env python3.13
"""Full What I've Done (Linkin Park) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=ENfT6wm0d8A (about 120 BPM). The video's
first bar is a bar of rest before the drums; the hi-hat comes in at its bar 2,
so our bar 1 is the video's bar 2 and the final crash at the video's bar 95 is
our bar 94. The video writes the bridge and the outro as repeats with two
endings; they are written out here in the order the cursor plays them.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
note = open hi-hat on that note; between "<HH open>" and "<HH closed>" the
hi-hat is played loose and is written here as half-open. Circled x and x on the
ledger line = crash. Note in the third space = snare (a small note before it =
flam), in the top space = high tom, on the fourth line = mid tom, in the second
space = floor tom, in the bottom space = kick. The section names are our reading
of the form.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, h closed hi-hat, f
half-open (loose) hi-hat, o open hi-hat, s snare, fs flam on the snare, t1 high
tom, t2 mid tom, t3 floor tom, k kick, '-' rest; join hits with '+'.

Writes patterns/s56i-what-ive-done-full.json; then run
tools/what-ive-done-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'f': 'hf', 'o': 'ho', 's': 's', 'fs': 's:fl',
         't1': 't1', 't2': 't2', 't3': 't3', 'k': 'k'}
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


# ---- main groove: eighth hi-hats, kick 1, the 'and' of 2, 3 and the 'and' of 4, snare 2 and the 'and' of 3 ----
G = 'h+k h | h+s h+k | h+k h+s | h h+k'
G_O = 'o+k h | h+s h+k | h+k h+s | h h+k'       # open hi-hat on 1
CR = 'c+k h | h+s h+k | h+k h+s | h h+k'
G_REST = 'h+k h | h+s h+k | h+k h+s | -'        # stops on 4
INTRO = 'h h | h h | h h | h h'

# ---- the same groove on a loose (half-open) hi-hat ----
F = 'f+k f | f+s f+k | f+k f+s | f f+k'
F_CR = 'c+k f | f+s f+k | f+k f+s | f f+k'
F_SS = 'f+k f | f+s f+k | f+k f+s | 8:f+s 16:s 16:s'     # snare eighth and two sixteenths on 4
F_TOM = 'f+k f | f+s f+k | f+s t1 | 8:t2 16:t3 16:t3'    # high tom, mid tom, two floor toms
F_FLAM = 'f+k f | f+s k | fs k | s+t1 k'                 # flam on 3, snare and high tom on 4
F_16 = 'f+k f | f+s k | f+s k | s s s s'                 # four snare sixteenths on 4
F_END1 = 'f+k f | f+s k | c+s k | 8:c+s 16:s 16:s'       # first ending of the outro

# ---- stops and breaks ----
STOP = 'c+k | - | - | -'
BREAK = '- | - | - fs | - k'                             # flam on the 'and' of 3, kick on the 'and' of 4
FLAM_STOP = 'c+k | - | fs k | fs k'                      # flams on 3 and 4, kicks on their 'and's
REST = '- | - | - | -'

# ---- choruses on the crash ----
CH = 'c+k c | c+s c+k | c+k c+s | c c+k'
CH_N = 'c+k c | c+s c+k | c+k c+s | c c'                 # without the kick on the 'and' of 4

# ---- bridge: crash eighths, kick 1, 2, the 'and' of 2, snare on 3 only ----
B1 = 'c+k c | c+k c+k | c+s c+k | c+k c'
B2 = 'c+k c | c+k c+k | c+s c | c+k c'
B_SNARE = 'c+k c | c+k c+k | c+s c+k | c+s c+k'
B_FILL = 'c+k c | c+k c+k | c+s k | s+t1 k'

# ---- build: snare and kick together on every eighth, getting louder ----
SK = 's+k s+k | s+k s+k | s+k s+k | s+k s+k'
SK_FLAM = 's+k s+k | s+k s+k | s+k s+k | fs'

OUT_END = 'c+s k | c+s k | c+s k | c+s k'               # crash and snare on every beat

SECTIONS = [
    ('Intro',           [INTRO] * 4),                                               # 1-4
    ('Intro groove',    [G_O, G, G_O, G_REST]),                                     # 5-8
    ('Loose hi-hat',    [F_CR, F, F, F, F_CR, F, F, F]),                            # 9-16
    ('Break',           [STOP, BREAK]),                                             # 17-18
    ('Verse 1',         [CR, G, G_O, G, G_O, G, G_O, G]),                           # 19-26
    ('Chorus 1',        [CH_N, CH_N, CH, STOP,                                      # 27-30
                         F_CR, F, F, F_SS, F_CR, F, F, F_TOM]),                     # 31-38
    ('Verse 2',         [CR, G, G_O, G, G_O, G, G_O, G]),                           # 39-46
    ('Chorus 2',        [CH, CH, CH, FLAM_STOP,                                     # 47-50
                         F_CR, F, F, F_SS, F_CR, F, F, F, F_FLAM]),                 # 51-59
    ('Bridge',          [B1, B2, B1, B2, B1, B2, B1, B_SNARE, B_FILL, STOP]),       # 60-69
    ('Silence',         [REST] * 3),                                                # 70-72
    ('Build',           [SK, SK, SK, SK, SK_FLAM]),                                 # 73-77
    ('Last chorus',     [F_CR, F, F, F_SS, F_CR, F, F, F_16]),                      # 78-85
    ('Outro',           [F_CR, F, F, F_END1, F_CR, F, F, OUT_END, STOP]),           # 86-94
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
assert len(measures) == 94, len(measures)
measures[0]['dynamic'] = 'mf'
measures[72]['dynamic'] = 'mp'   # the build (the video marks it cresc.)
measures[74]['dynamic'] = 'mf'
measures[76]['dynamic'] = 'f'

# tools/fit-sync.py --first 2 through 94 downbeats timed from the score cursor
# (.captures/what-ive-done/downbeats.json, video bars 2-95):
# max residual 0.150 s, so the straight line is enough and there are no points.
START = 7.39
BPM = 120.12


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', "Closed hi-hat eighths alone"),
    (5, 'Intro groove', "Eighth hi-hats, kick 1, the 'and' of 2, 3 and the 'and' of 4, snare 2 and the 'and' of 3; "
                        "open hi-hat on 1 every other bar; stop on 4 (bar 8)"),
    (9, 'Loose hi-hat', "The groove on a loose hi-hat, a crash every four bars"),
    (17, 'Break', "Crash stop, then a flam on the 'and' of 3 and a kick on the 'and' of 4"),
    (19, 'Verse 1', "Closed hi-hat again, open on 1 every other bar"),
    (27, 'Chorus 1', "Crash eighths, crash stop (bar 30), loose hi-hat; snare sixteenths (bar 34), tom fill (bar 38)"),
    (39, 'Verse 2', "As verse 1"),
    (47, 'Chorus 2', "Crash eighths, flam stop (bar 50), loose hi-hat; flam fill (bar 59)"),
    (60, 'Bridge', "Crash eighths, kick 1, 2 and the 'and' of 2, snare on 3 only; crash stop (bar 69)"),
    (70, 'Silence', "Three bars of rest"),
    (73, 'Build', "Snare and kick on every eighth, getting louder; flam on 4 (bar 77)"),
    (78, 'Last chorus', "Loose hi-hat groove; snare sixteenths (bars 81 and 85)"),
    (86, 'Outro', "Loose hi-hat groove, crash and snare on every beat (bar 93), final crash (bar 94)"),
]

score = {
    'format': 1,
    'id': 'what-ive-done-full',
    'title': "What I've Done · Full Score",
    'difficulty': 2,
    'style': 'Rock',
    'description': ("What I've Done from the first hi-hat to the last crash: eighth hi-hats with the kick on 1, the "
                    "'and' of 2, 3 and the 'and' of 4 and the snare on 2 and the 'and' of 3; sections on a loose "
                    "hi-hat and on the crash; crash stops, flams, a three-bar silence and a build of snare and kick "
                    "on every eighth. Practise the What I've Done lessons before this one."),
    'focus': ['Whole-song form', 'Stops and silences', "Snare on the 'and' of 3"],
    'tempo': {'bpm': 120, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': "What I've Done", 'artist': 'Linkin Park', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=ENfT6wm0d8A',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's56i-what-ive-done-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
