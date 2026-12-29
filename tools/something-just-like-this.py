#!/usr/bin/env python3.13
"""Builds patterns/s62h-something-just-like-this-full.json, Something Just Like This by
The Chainsmokers & Coldplay, from the score video.

Source: https://www.youtube.com/watch?v=Y_wgzG-qYZ4 (98 video bars, a drum cover over
the recording with the score a page at a time and a cursor). Video bars 1-2 are rests
before the drums come in, so our bar = video bar - 2 (96 bars). The video writes
repeat signs around two four-bar groups near the end, but its cursor plays straight
through (one downbeat every 2.33 s), so this score writes them out the same way.

Reading of the video's notation: x above the staff = closed hi-hat, an "HH open" bar =
open hi-hat eighths, x with a line through it on a ledger line = crash, x in the snare
space = cross-stick, a small note before a snare = flam. Where the video writes an x and
a crossed x side by side on one beat, both play: hi-hat and crash together.

The cursor keeps a steady 103 BPM (max residual 0.14 s), so the sync has no points.

    python3.13 tools/something-just-like-this.py && node tools/validate-patterns.mjs
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bar(hands, feet, **kw):
    return {'hands': hands, 'feet': feet, **kw}


K13 = ['4 k', '4 r', '4 k', '4 r']                           # kick on 1 and 3
K4 = ['4 k'] * 4                                             # four on the floor
K123_4A = ['4 k', '4 k', '4 k', '8 r', '8 k']                # 1, 2, 3 and the 'and' of 4
KDROP = ['4 k', '8 r', '8 k', '4 k', '8 r', '8 k']           # 1, the 'and' of 2, 3, the 'and' of 4
KDROP_HALF = ['4 k', '8 r', '8 k', '2 r']                    # the first half of it
KSTAB = ['4 k', '8 r', '8 k', '8 r', '8 k', '8 r', '8 k']    # 1 and every 'and' from 2
K1 = ['4 k', '2. r']                                         # one kick on 1
NOK = ['1 r']

# Verse 1: hi-hat eighths over kick on 1 and 3, then cross-stick on 2& and 4 with a
# sixteenth cross-stick on the 'a' of 1.
HATS = bar(['8 hh'] * 8, K13)
CS_HANDS = ['8 hh', '16 hh', '16 sx', '8 hh', '8 hh sx', '8 hh', '8 hh', '8 hh sx', '8 hh']
CS = bar(CS_HANDS, ['4 k', '4 r', '8 r', '8 k', '4 r'])
CS_OPEN = bar(CS_HANDS[:-1] + ['8 ho'], CS['feet'])

# Four on the floor with snare on the 'a' of 1, the 'and' of 2 and on 4.
FOUR_HANDS = ['8 hh', '16 hh', '16 s', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh s', '8 hh']
FOUR = bar(FOUR_HANDS, K4)
FOUR_CR = bar(['8 cr'] + FOUR_HANDS[1:], K4)
FOUR_4A = bar(FOUR_HANDS[:-1] + ['8 hh s'], K4)
FOUR_FLAMS = bar(FOUR_HANDS[:5] + ['8 hh', '8 s:fl', '8 s:fl', '8 r'], K123_4A)

# Chorus 1: toms down the kit over four on the floor, in two-bar pairs.
TOMS_A = bar(['8 cr', '8 hh', '8 hh', '16 t1', '16 t1', '8 t1', '16 t2', '16 t2', '8 t2', '8 hh'], K4)
TOMS_B = bar(['8 hh', '8 hh', '8 hh', '16 t1', '16 t1', '8 t2', '8 t3', '8 s', '8 r'], K123_4A)
TOMS_FILL = bar(['8 hh', '8 hh', '8 hh', '16 s', '16 s', '8 r', '16 t1', '16 t1', '16 t2', '16 t2',
                 '16 t3', '16 t3'], ['4 k', '4 k', '4 k', '4 r'])

# The drop: open hi-hat eighths, snare on 2 and 4, kick on 1, the 'and' of 2, 3, the 'and' of 4.
DROP_HANDS = ['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 ho', '8 ho s', '8 ho']
DROP = bar(DROP_HANDS, KDROP)
DROP_CR = bar(['8 cr'] + DROP_HANDS[1:], KDROP)
DROP_CR2 = bar(['8 cr'] + DROP_HANDS[1:-1] + ['8 cr'], KDROP)    # crash on 1 and on the 'and' of 4
DROP_SNARE_FILL = bar(DROP_HANDS[:4] + ['8 hh', '16 s', '16 s', '8 s', '16 t1', '16 t1'], KDROP_HALF)
DROP_SNARE_FILL_CR = bar(['8 cr'] + DROP_SNARE_FILL['hands'][1:], KDROP_HALF)
DROP_TOM_FILL = bar(DROP_HANDS[:4] + ['8 hh', '16 t1', '16 t1', '16 t2', '16 t2', '16 t3', '16 t3'], KDROP_HALF)

# Verse 2: hi-hat eighths over four on the floor, the hi-hat opening on the 'and' of 3
# (and of 4 in every second bar).
V2 = ['8 hh', '8 hh', '8 hh', '8 hh', '8 hh', '8 ho', '8 hh', '8 hh']
V2_CR = bar(['8 cr'] + V2[1:], K4)
V2_A = bar(V2, K4)
V2_B = bar(V2[:-1] + ['8 ho'], K4)
V2_END = bar(['8 hh'] * 5 + ['8 s t3', '8 s t3', '8 r'], K123_4A)

# Floor-tom eighths in place of the hi-hat.
FT = ['8 t3', '8 t3', '8 t3', '8 t3', '8 t3', '8 t3 t2', '8 t3', '8 t3']
FT_CR = bar(['8 cr'] + FT[1:], K4)
FT_A = bar(FT, K4)
FT_SIX = bar(FT[:-1] + ['16 t3', '16 t3'], K4)
FT_BUILD = bar(['8 cr s t3'] + ['8 s t3'] * 5 + ['8 s:fl', '8 r'], K123_4A,
               hairpins=[{'type': '<', 'from': 0, 'to': 6, 'voice': 'hands'}])
CRASH_EIGHTHS = bar(['8 cr', '8 cr s', '8 cr s', '8 cr s', '8 cr s', '16 t1', '16 t1', '16 t2', '16 t2',
                     '16 t3', '16 t3'], ['8 k'] * 5 + ['8 r', '4 r'])

# Breakdown: crash stabs, then a bar's rest.
STABS_1 = bar(['4 cr', '8 r', '16 cr', '16 cr', '8 cr', '16 hh', '16 hh', '4 ho'], K1)
STABS_2 = bar(['4 r', '8 r', '16 cr', '16 cr', '8 cr', '8 cr', '4 r'], NOK)
STABS_3 = bar(['4 r', '8 r', '16 cr', '16 cr', '8 cr', '16 cr', '16 cr', '4 cr'], NOK)
REST = bar(['1 r'], NOK)

# Verse 3 builds back in: hi-hat with sixteenths, then crashes, then a snare and
# floor-tom crescendo.
HATS16_CR = bar(['8 cr', '8 hh', '8 hh', '16 hh', '16 hh', '8 hh', '16 hh', '16 hh', '8 hh', '8 hh'], K1)
HATS16 = bar(['8 hh', '8 hh', '8 hh', '16 hh', '16 hh', '8 hh', '8 hh', '8 hh', '8 hh'], NOK)
CRASH16 = bar(['8 cr', '8 hh', '8 hh', '16 cr', '16 cr', '8 cr', '16 cr', '16 cr', '4 cr'], K1)
SNARE_BUILD = bar(['8 s t3'] * 6 + ['4 s:fl'], NOK,
                  hairpins=[{'type': '<', 'from': 0, 'to': 5, 'voice': 'hands'}])

# Pre-chorus: four on the floor, snare on the 'and' of 3.
PRE = ['8 hh', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh', '8 hh']
PRE_CR = bar(['8 cr'] + PRE[1:], K4)
PRE_A = bar(PRE, K4)
PRE_FT = bar(PRE[:-1] + ['8 hh t3'], K4)
PRE_BUILD = bar(['8 cr'] + ['8 s t3'] * 7, K4,
                hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}])
PRE_FLAM = bar(['8 cr s', '8 s t3', '8 s t3', '8 s t3', '8 s t3', '8 s t3', '8 s:fl', '8 r'],
               ['4 k', '4 k', '4 k', '8 k', '8 k'])

# Interlude: hi-hat eighths with crashes on the synth hits, no kick after bar 1.
IL_1 = bar(['8 cr', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh cr', '8 hh', '8 hh'], K1)
IL_2 = bar(['8 hh cr', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh cr', '8 hh cr'], NOK)
IL_3 = bar(['8 hh cr', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh cr', '8 hh', '8 hh'], NOK)
IL_4 = bar(['8 hh', '8 hh cr', '8 hh', '8 hh cr', '8 hh', '8 hh cr', '8 hh', '8 hh'], NOK)
IL_6 = bar(['8 hh', '8 hh cr', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh cr', '8 hh cr'], NOK)
IL_BUILD = bar(['8 cr'] + ['8 cr s'] * 7, ['8 k'] * 8,
               hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}])
IL_SNARES = bar(['8 cr s'] * 5 + ['16 s'] * 6, ['8 k'] * 5 + ['8 r', '4 r'])

# Last drops: the drop groove with a crash on the 'and' of 4, then a bar of stabs.
STAB = bar(['8 cr', '8 ho', '8 ho s', '8 cr', '8 r', '8 cr', '8 s', '8 cr'], KSTAB)
STAB16 = bar(['8 cr', '8 ho', '8 ho s', '8 cr', '16 s', '16 s', '8 cr', '16 s', '16 s', '8 cr'], KSTAB)
STAB_FILL = bar(['8 cr', '8 ho', '8 ho s', '8 cr', '16 s', '16 s', '8 cr', '16 s', '16 t1', '16 t2', '16 t3'],
                ['4 k', '8 r', '8 k', '8 r', '8 k', '4 r'])
LAST = bar(['8 cr', '16 s', '16 s', '16 cr', '16 s', '16 s', '16 s', '16 s', '16 s', '16 t1', '16 t1',
            '16 t1', '16 t1', '16 t3', '16 t3'], ['4 k', '4 k', '2 r'])

SECTIONS = [
    ('Verse 1', [HATS] * 4),                                                   # video bar 3
    ('Cross-stick', [CS, CS, CS, CS_OPEN]),                                    # 7
    ('Four on the floor', [FOUR_CR, FOUR, FOUR, FOUR_4A, FOUR_CR, FOUR, FOUR, FOUR_FLAMS]),  # 11
    ('Chorus 1', [TOMS_A, TOMS_B, TOMS_A, TOMS_B, TOMS_A, TOMS_B, TOMS_A, TOMS_FILL]),         # 19
    ('Drop 1', [DROP_CR, DROP, DROP, DROP_SNARE_FILL, DROP_CR, DROP, DROP, DROP_TOM_FILL]),     # 27
    ('Verse 2', [V2_CR, V2_B, V2_A, V2_B, V2_CR, V2_B, V2_A, V2_END]),                         # 35
    ('Floor toms', [FT_CR, FT_A, FT_A, FT_SIX, FT_CR, FT_A, FT_A, FT_BUILD]),                  # 43
    ('Drop 2', [DROP_CR2, DROP_CR2, DROP_CR2, DROP_SNARE_FILL_CR,
                DROP_CR2, DROP_CR2, DROP_CR2, CRASH_EIGHTHS]),                                 # 51
    ('Breakdown', [STABS_1, STABS_2, STABS_3, REST]),                                          # 59
    ('Verse 3', [HATS16_CR, HATS16, CRASH16, SNARE_BUILD]),                                    # 63
    ('Pre-chorus', [PRE_CR, PRE_A, PRE_A, PRE_FT, PRE_CR, PRE_FT, PRE_BUILD, PRE_FLAM]),       # 67
    ('Interlude', [IL_1, IL_2, IL_3, IL_4, IL_3, IL_6, IL_BUILD, IL_SNARES]),                   # 75
    ('Drop 3', [DROP_CR2, STAB, DROP_CR2, STAB16, DROP_CR2, STAB, DROP_CR2, STAB_FILL]),       # 83
    ('Last drop', [DROP_CR2, STAB, DROP_CR2, STAB16, DROP_CR2, STAB, DROP_CR2, LAST]),         # 91
]

measures = []
starts = {}
for label, bars in SECTIONS:
    starts.setdefault(label, len(measures) + 1)
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 96, len(measures)

# python3.13 tools/fit-sync.py .captures/something-just-like-this/downbeats.json --first 3 --from 3
START, BPM = 9.60, 103.05


def at(n):
    return round(START + (n - 1) * 4 * 60 / BPM)


MAP = [
    (1, 'Verse 1', 'Hi-hat eighths, kick on 1 and 3'),
    (5, 'Cross-stick', 'Cross-stick on the \'a\' of 1, the \'and\' of 2 and on 4; kick on 1 and the \'and\' of 3'),
    (9, 'Four on the floor', 'Kick on every beat, snare on the \'a\' of 1, the \'and\' of 2 and on 4; flams (bar 16)'),
    (17, 'Chorus 1', 'Sixteenths down the toms over four on the floor; a tom fill (bar 24)'),
    (25, 'Drop 1', 'Open hi-hat eighths, snare on 2 and 4, kick on 1, the \'and\' of 2, 3 and the \'and\' of 4'),
    (33, 'Verse 2', 'Hi-hat eighths over four on the floor, opening on the \'and\' of 3'),
    (41, 'Floor toms', 'Floor-tom eighths over four on the floor; a snare and floor-tom crescendo (bar 48)'),
    (49, 'Drop 2', 'The drop with a crash on 1 and the \'and\' of 4'),
    (57, 'Breakdown', 'Crash stabs, then a bar\'s rest'),
    (61, 'Verse 3', 'Hi-hat with sixteenths, crashes, then a snare crescendo'),
    (65, 'Pre-chorus', 'Four on the floor, snare on the \'and\' of 3; a crescendo into the drop'),
    (73, 'Interlude', 'Hi-hat eighths with crashes and no kick; a crescendo (bars 79-80)'),
    (81, 'Drop 3', 'The drop, then a bar of crash stabs, in pairs'),
    (89, 'Last drop', 'As drop 3; a fill to end (bar 96)'),
]

score = {
    'format': 1,
    'id': 'something-just-like-this-full',
    'title': 'Something Just Like This · Full Score',
    'difficulty': 2,
    'style': 'Pop',
    'description': ("The whole of Something Just Like This, at about 103: hi-hat eighths and cross-stick in "
                    "verse 1, then four on the floor, a chorus that runs sixteenths down the toms, and the "
                    "drop, open hi-hat eighths with the kick on 1, the 'and' of 2, 3 and the 'and' of 4. "
                    "Verse 2 adds floor-tom eighths and crescendos, the breakdown is crash stabs and a bar's "
                    "rest, and the last drops answer every groove bar with a bar of crash stabs. Practise the "
                    "Something Just Like This lessons before this one."),
    'focus': ['Four on the floor', 'The open hi-hat drop', 'Crash stabs and crescendos'],
    'tempo': {'bpm': 103, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Something Just Like This', 'artist': 'The Chainsmokers & Coldplay', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=Y_wgzG-qYZ4',
        'map': [{'t': at(n), 'section': s, 'play': p} for n, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
assert [n for n, *_ in MAP] == [starts[s] for _, s, _ in MAP], (starts, MAP)
out = ROOT / 'patterns' / 's62h-something-just-like-this-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars', starts)
