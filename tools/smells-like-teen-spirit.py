#!/usr/bin/env python3
"""Full Smells Like Teen Spirit (Nirvana) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=DEQtno7BEUU (118 BPM written). The video opens
with two bars' rest; the drums come in on the hi-hat at the video's bar 3 (0:05),
then play the flam fill at bar 4. The score starts there: our bar 1 is the video's
bar 3, and the video's last bar (141, the final crash) is our bar 139. The video
has no repeat signs; every bar is written out in it.
Writes patterns/s30e-smells-like-teen-spirit-full.json; then run
tools/smells-like-teen-spirit-lessons.py for the four lessons.

Reading of the video's notation: x on the top line = hi-hat, 0 above it = open
hi-hat, circled x = crash, note in the third space = snare, in the bottom space
= kick, in the second space = floor tom, slashed grace note = flam, a 3 over
three sixteenths = sixteenth-note triplet. The video prints no section letters;
the section names are our reading of the form.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 3  # video bar of our bar 1


def bar(beats, **extra):
    """beats: four (hands, feet) pairs, one per beat."""
    hands, feet = [], []
    for h, f in beats:
        hands += h
        feet += f
    return dict(hands=hands, feet=feet, **extra)


REST = (['4 r'], ['4 r'])

# ---- the main groove: open hi-hat (or crash) eighths, kick 1, the 'a' of 1,
# 3, the 'and' of 3 and its 'a'; snare 2, the 'a' of 2, the 'e' of 3 and 4 ----
def G(first='cr', cym='ho', closed=(), end='ho'):
    """first: cymbal on 1. cym: the cymbal for the other eighths (ho or cr).
    closed: eighth positions (0-7) with a closed hi-hat instead.
    end: the 'and' of 4 (cymbal + kick), or 'k' for the kick alone."""
    c = [first] + [('hh' if i in closed else cym) for i in range(1, 8)]
    last = (['8 r'] if end == 'k' else [f'8 {c[7]}'])
    return bar([
        ([f'8 {c[0]}', f'8 {c[1]}'], ['8 k', '16 r', '16 k']),
        ([f'8 {c[2]} s', f'16 {c[3]}', '16 s'], ['4 r']),
        ([f'16 {c[4]}', '16 s', f'8 {c[5]}'], ['16 k', '16 r', '16 k', '16 k']),
        ([f'8 {c[6]} s'] + last, ['8 r', '8 k']),
    ])

def C(end='k'):
    """Chorus bar: crash + kick on 1 held for a dotted eighth, kick on the 'a'."""
    m = G(end=end)
    m['hands'] = ['8. cr', '16 r'] + m['hands'][2:]
    m['feet'] = ['8. k', '16 k'] + m['feet'][3:]
    return m

# ---- verse: closed hi-hat eighths, kick 1, 'and' of 1, 3, 'and' of 3, snare 2 and 4 ----
def V(open_end=False, quarter_end=False):
    b4 = (['4 ho s'] if quarter_end else ['8 hh s', '8 ho' if open_end else '8 hh'])
    return bar([(['8 hh', '8 hh'], ['8 k', '8 k']), (['8 hh s', '8 hh'], ['4 r']),
                (['8 hh', '8 hh'], ['8 k', '8 k']), (b4, ['4 r'])])

# ---- pre-chorus: open hi-hat eighths ----
def P(crash=True, quarter_end=False):
    """First half: kick 1, 'and' of 1, 3, 'and' of 3; snare 2 and 4."""
    b1 = ['8 cr', '8 r'] if crash else ['8 ho', '8 ho']
    b4 = ['4 ho s'] if quarter_end else ['8 ho s', '8 ho']
    return bar([(b1, ['8 k', '8 k']), (['8 ho s', '8 ho'], ['4 r']),
                (['8 ho', '8 ho'], ['8 k', '8 k']), (b4, ['4 r'])])

def Q(b1, end='ho'):
    """Second half: the kick on every eighth except 2 and 4."""
    return bar([(b1, ['8 k', '8 k']), (['8 ho s', '8 ho'], ['8 r', '8 k']),
                (['8 ho', '8 ho'], ['8 k', '8 k']), (['8 ho s', f'8 {end}'], ['8 r', '8 k'])])

Q1 = Q(['8 cr', '8 r'])
Q2 = Q(['8 ho', '8 ho'], end='hh')
Q3 = Q(['8 cr', '8 ho'])
# snare sixteenths with the kick under them, flam on 4
FILL_PRE = bar([(['16 s'] * 4, ['16 k', '16 r', '16 k', '16 r']),
                (['16 s'] * 4, ['16 k', '16 r', '16 k', '16 r']),
                (['16 s', '16 s', '16 s', '16 r'], ['16 k', '16 r', '16 r', '16 k']),
                (['8 s:fl', '8 r'], ['8 r', '8 k'])])

# ---- intro ----
HH_QUARTERS = dict(hands=['4 ho'] * 4, feet=['1 r'])
FLAM_BEAT = (['16 s:fl', '16 r', '16 ho', '16 r'], ['16 r', '16 k', '16 r', '16 k'])
INTRO_FILL = bar([FLAM_BEAT, FLAM_BEAT, FLAM_BEAT, (['8 s:fl', '8 r'], ['8 r', '8 k'])])

# ---- one-off bars ----
CR_K = (['8 cr', '8 r'], ['8 k', '8 k'])        # crash + kick, kick on the 'and'
G_B1 = (['8 cr', '8 ho'], ['8 k', '16 r', '16 k'])  # groove beat 1
# bars 10/46/82 (video 12/48/84): snare sixteenths on beat 4
FILL_A = bar([G_B1, (['8 ho s', '8 ho'], ['8 r', '8 k']),
              (['8 ho', '16 s', '16 s'], ['8 k', '8 r']), (['16 s'] * 4, ['4 r'])])
FILL_B = bar([CR_K, (['8 ho s', '8 ho'], ['8 r', '8 k']),
              (['8 ho', '16 s', '16 s'], ['8 k', '8 r']), (['16 s'] * 4, ['4 r'])])
# bar 98 (video 100): snare from the 'e' of 3
FILL_C = bar([G_B1, (['8 ho s', '16 ho', '16 s'], ['4 r']),
              (['16 ho', '16 s', '16 s', '16 s'], ['16 k', '16 r', '16 r', '16 r']), (['16 s'] * 4, ['4 r'])])

# crash-ride bar that ends the chorus (video 44/80): kick on the 'a' of 2 and of 3
CR_END = bar([(['8 cr', '8 cr'], ['8 k', '16 r', '16 k']), (['8 cr s', '8 cr'], ['8 r', '16 r', '16 k']),
              (['8 cr s', '8 cr'], ['8 r', '16 r', '16 k']), (['8 cr s', '8 cr'], ['8 r', '8 k'])])

# break (video 45-48, 81-84): sixteenth-note triplet kick, kick, floor tom
TRIP = {'tuplet': '3:2', 'notes': ['16 r', '16 r', '16 t3']}
TRIP_K = {'tuplet': '3:2', 'notes': ['16 k', '16 k', '16 r']}
BREAK1 = bar([CR_K, (['8 ho s', TRIP], ['8 r', TRIP_K]), (['8 s', '8 ho'], ['8 r', '8 k']), REST])
def BREAK2(and_of_4=True):
    b4 = ['16 ho t3', '16 r', '16 ho' if and_of_4 else '16 r', '16 r']
    return bar([CR_K, (['8 ho s', '16 ho', '16 r'], ['8 r', '16 r', '16 k']),
                (['16 ho s', '16 r', '16 ho', '16 r'], ['16 r', '16 k', '16 r', '16 k']),
                (b4, ['16 r', '16 k', '16 r', '16 k'])])

# outro (video 133-140): crash eighths, kick on every 'a', snare on 2, 3 and 4
OUT_B = lambda: (['16 cr s', '16 r', '8 cr'], ['16 r', '16 k', '16 r', '16 k'])
def O(last=False):
    b4 = (['8 s:fl', '8 r'], ['8 r', '8 k']) if last else (['8 cr s', '8 cr'], ['8 r', '8 k'])
    return bar([(['8 cr', '8 cr'], ['8 k', '16 r', '16 k']), (['8 cr s', '8 cr'], ['8 r', '16 r', '16 k']),
                OUT_B(), b4])

FINAL = dict(hands=['4 cr', '2. r'], feet=['4 k', '2. r'])

VERSE = [V(), V(True), V(), V(True), V(), V(True), V(), V(True),
         V(), V(True), V(), V(quarter_end=True)]
PRE = [P(), P(False, True), P(), P(False, True), Q1, Q2, Q3, FILL_PRE]
ALL_G = [G() for _ in range(4)]

SECTIONS = [
    ('Intro',        [HH_QUARTERS, INTRO_FILL]),                                   # video 3-4
    ('Intro groove', [C('ho'), G(), G(), G(), G(), G(), G(), FILL_A]),             # 5-12
    ('Verse 1',      VERSE),                                                       # 13-24
    ('Pre-chorus',   [P(), P(False), P(), P(False, True), Q1, Q2, Q3, FILL_PRE]),  # 25-32
    ('Chorus',       [C() for _ in range(8)]),                                     # 33-40
    ('Crash ride',   [G(cym='cr'), G(cym='cr'), G(cym='cr'), CR_END]),             # 41-44
    ('Break',        [BREAK1, BREAK2(), BREAK1, FILL_B]),                          # 45-48
    ('Verse 2',      VERSE),                                                       # 49-60
    ('Pre-chorus',   PRE),                                                         # 61-68
    ('Chorus',       [C('ho'), G(), G(), G(), G(closed={6}), G(), G(), G(closed={7})]),  # 69-76
    ('Crash ride',   [G(cym='cr'), G(cym='cr'), G(cym='cr'), CR_END]),             # 77-80
    ('Break',        [BREAK1, BREAK2(False), BREAK1, FILL_B]),                     # 81-84
    ('Guitar solo',  [C('ho'), G(), G(), G(), *ALL_G,
                      G(), G(), G(), G('hh'), G(), G(), G(), FILL_C]),             # 85-100
    ('Verse 3',      VERSE),                                                       # 101-112
    ('Pre-chorus',   PRE),                                                         # 113-120
    ('Chorus',       [C('ho'), G(), G(), G(), *ALL_G]),                            # 121-128
    ('Crash ride',   [G(cym='cr') for _ in range(4)]),                             # 129-132
    ('Outro',        [O(), O(), O(), O(), O(), O(), O(), O(last=True)]),           # 133-140
    ('End',          [FINAL]),                                                     # 141
]

# loud intro and choruses, quiet verses
DYNAMIC = {'Intro': 'mf', 'Intro groove': 'f', 'Verse 1': 'mp', 'Verse 2': 'mp', 'Verse 3': 'mp',
           'Pre-chorus': 'mf', 'Chorus': 'f'}

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
            if label in DYNAMIC:
                b['dynamic'] = DYNAMIC[label]
        measures.append(b)
assert len(measures) == 141 - FIRST + 1, len(measures)

# Fitted through 35 downbeats where the score cursor jumps to a new line
# (video bars 5, 9, ... 137, 140); the recording speeds up from about 117 to
# 118.3 BPM, so the fit is within 0.4 s everywhere.
BPM = 117.56
BAR = 240 / BPM
START = 5.18  # video time of our bar 1 (the video's bar 3)
t = lambda bar: round(START + (bar - 1) * BAR)
v = lambda video_bar: video_bar - FIRST + 1  # our bar number of a video bar

score = {
    'format': 1,
    'id': 'smells-like-teen-spirit-full',
    'title': 'Smells Like Teen Spirit · Full Score',
    'difficulty': 5,
    'style': 'Grunge',
    'description': ("The whole of Smells Like Teen Spirit from where the drums come in: the flam fill, then a "
                    "loose open hi-hat groove with the kick and snare on sixteenth notes (kick on the 'a' of 1, "
                    "snare on the 'a' of 2 and the 'e' of 3), quiet closed hi-hat verses, a \"hello, hello\" "
                    "pre-chorus that builds to a snare roll with a flam, choruses that move to the crash, a "
                    "break with a sixteenth-note triplet on the kick and floor tom, and an outro on the crash. "
                    "Practise the Smells Like Teen Spirit lessons before this one."),
    'focus': ['Whole-song form', 'Sixteenth-note kick and snare under open hi-hats', 'Loud and quiet sections'],
    'tempo': {'bpm': 118, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Smells Like Teen Spirit', 'artist': 'Nirvana', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=DEQtno7BEUU',
        'map': [
            {'t': t(v(3)), 'section': 'Intro', 'play': 'Open hi-hat quarters, then the flam fill (bar 2)'},
            {'t': t(v(5)), 'section': 'Intro groove', 'play': "Open hi-hat groove, crash every bar; snare fill (bar 10)"},
            {'t': t(v(13)), 'section': 'Verse 1', 'play': "Closed hi-hat, kick 1, 'and' of 1, 3, 'and' of 3; open on the 'and' of 4 every other bar"},
            {'t': t(v(25)), 'section': 'Pre-chorus', 'play': 'Open hi-hat eighths, then kicks on every eighth; snare and kick fill (bar 30)'},
            {'t': t(v(33)), 'section': 'Chorus', 'play': 'Groove with a held crash on every 1'},
            {'t': t(v(41)), 'section': 'Crash ride', 'play': 'The groove on the crash'},
            {'t': t(v(45)), 'section': 'Break', 'play': 'Sixteenth-note triplet kick and floor tom, rest on 4; snare fill (bar 46)'},
            {'t': t(v(49)), 'section': 'Verse 2', 'play': 'Verse groove'},
            {'t': t(v(61)), 'section': 'Pre-chorus', 'play': 'As before; fill (bar 66)'},
            {'t': t(v(69)), 'section': 'Chorus', 'play': 'Open hi-hat groove, crash every bar'},
            {'t': t(v(77)), 'section': 'Crash ride', 'play': 'The groove on the crash'},
            {'t': t(v(81)), 'section': 'Break', 'play': 'Triplet kicks and floor tom; snare fill (bar 82)'},
            {'t': t(v(85)), 'section': 'Guitar solo', 'play': 'Open hi-hat groove; snare fill (bar 98)'},
            {'t': t(v(101)), 'section': 'Verse 3', 'play': 'Verse groove'},
            {'t': t(v(113)), 'section': 'Pre-chorus', 'play': 'As before; fill (bar 118)'},
            {'t': t(v(121)), 'section': 'Chorus', 'play': 'Open hi-hat groove, then the crash (bar 127)'},
            {'t': t(v(133)), 'section': 'Outro', 'play': "Crash eighths, kick on every 'a'; flam (bar 138)"},
            {'t': t(v(141)), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's30e-smells-like-teen-spirit-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
