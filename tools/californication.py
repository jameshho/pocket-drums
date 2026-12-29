#!/usr/bin/env python3.13
"""Full Californication (Red Hot Chili Peppers) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=PcpC2ZsRFBI (written at 97 BPM). The
recording drifts from about 95 BPM at the start to about 98 at the end; the
sync is a least-squares fit through 83 downbeats timed from the score cursor
(within 0.3 s for most of the song, up to 0.7 s in the first and last bars). The video opens with three bars' rest; the
drums come in with a snare pickup on the 'a' of 4 in the video's bar 4, so
the score starts there: our bar 1 is the video's bar 4.

The video's score has a repeat (verse, with first and second endings), a
D.S. al Coda and a coda; the score cursor plays them as: verse twice,
interlude, pre-chorus, chorus, D.S. back to the verse (repeat taken again),
interlude and pre-chorus, then the coda (chorus, guitar solo, break, verse 3,
interlude, pre-chorus, last chorus). They are written out here as played.

Writes patterns/s35g-californication-full.json; then run
tools/californication-lessons.py for the six lessons.

Reading of the video's notation: x on the top line = closed hi-hat, o over a
hi-hat = open hi-hat, circled x on the ledger line = crash, note in the
third space from the top = snare, top space = high tom, two heads in the
third and fourth spaces = snare + floor tom together, slashed grace note =
flam. A tie from a crash (and kick) on the 'and' of 4 into beat 1 means the
next bar's beat 1 is not struck again. The video labels sections Intro,
Verse, Interlude, Chorus, G.solo; its "Chorus" is the "Pay your surgeon"
part, which we call the pre-chorus, and the "Dream of Californication" bars
after it (unlabelled in the video) are our chorus.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 4  # video bar of our bar 1


def bar(beats, **extra):
    """beats: four (hands, feet) pairs, one per beat."""
    hands, feet = [], []
    for h, f in beats:
        hands += h
        feet += f
    return dict(hands=hands, feet=feet, **extra)


# ---- beats ----
B1 = (['8 hh', '8 hh'], ['8 k', '8 r'])          # kick on 1
B1C = (['8 cr', '8 hh'], ['8 k', '8 r'])         # crash + kick on 1
REST = ['4 r']
# verse groove: snare 16ths on beat 2, kick on the 'and' of 3, snare on 4 and its 'a'
G2 = (['16 hh s', '16 s', '16 hh', '16 s'], REST)
G3 = (['16 hh', '16 s', '8 hh'], ['8 r', '8 k'])
B2 = (['8 hh s', '16 hh', '16 s'], REST)         # snare on 2 (or 4) and its 'a'
B2K = (['8 hh s', '16 hh', '16 s'], ['8 r', '16 k', '16 r'])  # ... with a kick on the 'and'
B3 = B1

V = bar([B1, G2, G3, B2])                                       # verse groove
V_CR = bar([B1C, G2, G3, B2])                                   # ... with a crash on 1
V_OPEN = bar([B1, G2, G3, (['8. ho s', '16 s'], REST)])         # open hi-hat on 4
V_PUSH = bar([B1, G2, G3, (['8 hh s', '16 hh', '16 cr'], ['8 r', '16 r', '16 k'])])  # crash on the 'a' of 4
V_K4 = bar([B1, G2, G3, B2K])                                   # kick on the 'and' of 4

B = bar([B1, B2, B3, B2])                                       # eighth-note groove
B_CR = bar([B1C, B2, B3, B2])
B_CR13 = bar([B1C, B2, B1C, B2])                                # crash on 1 and 3
B_PUSH = bar([B1, B2, B3, (['8 hh s', '8 cr'], ['8 r', '8 k'])])  # crash + kick on the 'and' of 4
E2 = bar([B1, B2, B3, (['8. hh s', '16 s'], REST)])             # first ending, bar 2

# chorus: crash + kick on 1 and 3, kick on the 'and' of 2
CH = bar([B1C, B2K, B1C, B2])
CH_HH = bar([B1, B2K, B3, B2])
CH_STAB = bar([B1C, (['8 hh s', '16 hh', '16 r'], ['8 r', '16 k', '16 k']),
               (['8 s:fl', '8 cr'], ['8 r', '8 k']), (['8 cr', '8 cr'], ['8 k', '8 k'])])
STOP = dict(hands=['4 r', '4 r', '4 r', '8. r', '16 s'], feet=['1 r'])   # rest, snare on the 'a' of 4
CH_PUSH = bar([B1C, B2, (['8 hh', '8 hh'], ['8 k', '8 k']), (['8 hh s', '8 cr'], ['8 r', '8 k'])])
# the bar after CH_PUSH: crash and kick tied over, so beat 1 is not struck
TIED_A = bar([(['16 r', '16 s', '8 hh'], ['16 r', '16 r', '8 k']), G2,
              (['16 hh', '16 r', '8 hh'], ['16 r', '16 k', '8 k']),
              (['8 hh s', '16 hh', '16 r'], ['8 r', '16 r', '16 k'])])                     # coda
TIED_B = bar([(['8 r', '8 hh'], ['8 r', '8 k']),
              (['8 hh s', '16 hh s', '16 r'], ['8 r', '16 r', '16 k']),
              (['16 hh', '16 s', '16 hh', '16 r'], ['8 r', '16 r', '16 k']),
              (['16 hh s', '16 s', '16 hh', '16 r'], ['8 r', '16 r', '16 k'])])            # last chorus
END = bar([B1C, (['8 hh s', '8 hh'], REST), (['8 s:fl', '8 cr'], ['8 r', '8 k']),
           (['8 cr', '8 cr'], ['8 k', '8 k'])])

# ---- fills ----
X2 = bar([B1, B2, (['8 hh', '16 s', '16 s'], ['8 k', '8 r']), (['8 s', '8 r'], ['8 r', '8 k'])])  # 2nd ending
FILL_SN = bar([(['8 hh', '16 hh', '16 r'], ['8 k', '16 r', '16 k']), B2,
               (['16 hh', '16 s', '16 s', '16 s'], ['16 k', '16 r', '8 r']), (['16 s'] * 4, REST)])
FILL_TOM = bar([B1, B2, (['8 hh', '16 s', '16 s'], ['8 k', '8 r']), (['16 s', '16 s', '16 t1', '16 t1'], REST)],
               hairpins=[{'type': '<', 'from': 5, 'to': 11, 'voice': 'hands'}])
FILL_FT = bar([B1, B2K, (['8 hh', '16 s t3', '16 s t3'], ['8 k', '8 r']), (['16 s t3'] * 4, REST)],
              hairpins=[{'type': '<', 'from': 6, 'to': 11, 'voice': 'hands'}])
SOLO_END = bar([B1C, B2, (['8 hh', '8 t1'], ['8 k', '8 r']), (['8 s t3', '8 r'], ['8 r', '8 k'])])

PICKUP = STOP
HIT = dict(hands=['4 cr', '4 r', '2 r'], feet=['4 k', '4 r', '2 r'])
REST_BAR = dict(hands=['1 r'], feet=['1 r'])

VERSE = [V, V, V, V, V, V, V, V_OPEN]                     # video bars 5-12
INTERLUDE = [V_CR, V, V, V]
PRE = [V_CR, V, V, V_PUSH, V_CR, V, V_K4, FILL_SN]        # the video's "Chorus"

SECTIONS = [
    ('Intro',            [PICKUP]),                                          # 1
    ('Verse 1',          VERSE + [B, E2]),                                   # 2-11
    ('Verse 1, again',   VERSE + [B, X2]),                                   # 12-21
    ('Interlude',        INTERLUDE),                                         # 22-25
    ('Pre-chorus',       PRE),                                               # 26-33
    ('Chorus',           [CH, CH_HH, CH_STAB, STOP]),                        # 34-37
    ('Verse 2',          VERSE + [B, E2]),                                   # 38-47
    ('Verse 2, again',   VERSE + [B, X2]),                                   # 48-57
    ('Interlude',        INTERLUDE),                                         # 58-61
    ('Pre-chorus',       PRE),                                               # 62-69
    ('Chorus',           [CH, CH_HH, CH_PUSH, TIED_A, CH, CH_HH, CH_STAB, STOP]),  # 70-77
    ('Guitar solo',      [V_CR, V, V, V, B, B_PUSH, V_CR, V, V, V, B_CR, B_PUSH,
                          B_CR, B, B_CR13, SOLO_END]),                       # 78-93
    ('Break',            [HIT, REST_BAR, REST_BAR, PICKUP]),                 # 94-97
    ('Verse 3',          [V, V, V, V_OPEN, B, FILL_TOM]),                    # 98-103
    ('Interlude',        INTERLUDE),                                         # 104-107
    ('Pre-chorus',       [V_CR, V, V, V_PUSH, V_CR, V, V_CR, FILL_FT]),      # 108-115
    ('Last chorus',      [CH, CH, CH_PUSH, TIED_B, CH, CH, END]),            # 116-122
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 122, len(measures)

BPM = 96.73
BAR = 240 / BPM
START = 15.95  # video time of our bar 1 (the video's bar 4)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'californication-full',
    'title': 'Californication · Full Score',
    'difficulty': 5,
    'style': 'Rock',
    'description': ("The whole of Californication from the snare pickup to the last hit: a sixteenth-note groove "
                    "with snares on the 'e' and 'a' of 2 and the 'a' of 4, the same groove in eighths in the "
                    "endings and the solo, choruses with crashes on 1 and 3 and kicks on the 'and' of 2, crash "
                    "pushes tied over the bar line, a flam into crash hits, and snare and floor-tom fills. "
                    "Practise the Californication lessons before this one."),
    'focus': ['Whole-song form', "Snare on the 'e' and 'a'", 'Pushes and stops'],
    'tempo': {'bpm': 97, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Californication', 'artist': 'Red Hot Chili Peppers',
        'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=PcpC2ZsRFBI',
        'map': [
            {'t': t(1), 'section': 'Intro', 'mark': 'Intro', 'play': "Snare pickup on the 'a' of 4"},
            {'t': t(2), 'section': 'Verse 1', 'mark': 'Verse', 'play': "Sixteenth-note groove; open hi-hat (bar 9); first ending in eighths"},
            {'t': t(12), 'section': 'Verse 1', 'play': 'Verse again; second ending with snare-kick fill (bar 21)'},
            {'t': t(22), 'section': 'Interlude', 'mark': 'Interlude', 'play': 'Verse groove with a crash'},
            {'t': t(26), 'section': 'Pre-chorus', 'mark': 'Chorus', 'play': "Crash push on the 'a' of 4 (bar 29); snare fill (bar 33)"},
            {'t': t(34), 'section': 'Chorus', 'play': "Crash on 1 and 3, kick on the 'and' of 2; flam and crash hits, stop (bar 37)"},
            {'t': t(38), 'section': 'Verse 2', 'mark': 'Verse', 'play': 'As verse 1, both endings'},
            {'t': t(58), 'section': 'Interlude', 'mark': 'Interlude', 'play': 'Verse groove with a crash'},
            {'t': t(62), 'section': 'Pre-chorus', 'mark': 'Chorus', 'play': 'As before; snare fill (bar 69)'},
            {'t': t(70), 'section': 'Chorus', 'play': 'Double chorus with a tied crash push (bars 72-73); stop (bar 77)'},
            {'t': t(78), 'section': 'Guitar solo', 'mark': 'G.solo', 'play': "Verse groove and eighth groove; pushes on the 'and' of 4; tom fill (bar 93)"},
            {'t': t(94), 'section': 'Break', 'mark': 'Interlude', 'play': 'Crash + kick, then three bars out'},
            {'t': t(98), 'section': 'Verse 3', 'mark': 'Verse', 'play': 'Six bars; snare and high-tom fill (bar 103)'},
            {'t': t(104), 'section': 'Interlude', 'mark': 'Interlude', 'play': 'Verse groove with a crash'},
            {'t': t(108), 'section': 'Pre-chorus', 'mark': 'Chorus', 'play': 'Snare + floor tom fill (bar 115)'},
            {'t': t(116), 'section': 'Last chorus', 'play': 'Tied crash push (bars 118-119); flam and crash hits to end'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's35g-californication-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
