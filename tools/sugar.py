#!/usr/bin/env python3.13
"""Builds patterns/s63j-sugar-full.json, Sugar by Maroon 5, from the score video.

Source: https://www.youtube.com/watch?v=Jzbxy40hO-Q (a drum cover over the recording
with a scrolling score strip and a cursor, 120 BPM). The video's bars 1-2 are rests
(bar 2 is four bars long), so our bar 1 is the video's bar 3, where the drums come in
with the first verse. The video writes the bridge's long rest as one six-bar rest (its
bar 68); this score writes the six bars out, so from the video's bar 69 on, our bar =
video bar + 3. The video's repeat signs and first endings are written out in the
video itself; the cursor plays straight through, and so does this score. 112 bars.

Reading of the video's notation: x above the top line = closed hi-hat, "o" over a
hi-hat = open hi-hat, "+" over a note or rest = hi-hat closed with the foot, circled x
= crash, x with a line through it (the ledger line above the staff, last chorus) =
ride, note in the third space = snare, top space = high tom, second space = floor tom,
first space = kick, a small note before a snare = flam.

Each bar is written as eight eighth-note slots. A slot holds the hits on that eighth,
'r' for a rest, '-' to hold the slot before it (a quarter note), or two sixteenths
joined with ','. Kick and hi-hat foot go to the feet; everything else to the hands.

    python3.13 tools/sugar.py && node tools/validate-patterns.mjs
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FEET = {'k', 'hp'}
LEN = {1: '8', 2: '4', 3: '4.', 4: '2', 6: '2.', 8: '1'}


def voice(slots, feet):
    """Entries for one voice from eight slots."""
    picks = []                      # (eighths, [sixteenth parts] or tokens)
    for s in slots:
        if s == '-':
            n, toks = picks[-1]
            picks[-1] = (n + 1, toks)
            continue
        parts = []
        for p in s.split(','):
            toks = [t for t in p.split() if t != 'r' and (t.split(':')[0] in FEET) == feet]
            parts.append(' '.join(toks))
        if len(parts) > 1 and any(parts[1:]):
            picks.append((1, parts))
        else:
            picks.append((1, parts[0]))
    out = []
    pos = 0
    for n, toks in picks:
        if isinstance(toks, list):
            out += [f'16 {t or "r"}' for t in toks]
        elif toks:
            out.append(f'{LEN[n]} {toks}')
        else:
            # a rest: join it to a rest before it in the same beat (or the same half bar)
            if out and out[-1] in ('8 r', '4 r', '2 r') and rest_joins(out, pos, n):
                prev = {'8 r': 1, '4 r': 2, '2 r': 4}[out.pop()]
                out.append(f'{LEN[prev + n]} r')
            else:
                out.append(f'{LEN[n]} r')
        pos += n
    if all(e.endswith(' r') for e in out):
        return ['1 r']
    return out


def rest_joins(out, pos, n):
    prev = {'8 r': 1, '4 r': 2, '2 r': 4}[out[-1]]
    start = pos - prev
    total = prev + n
    return total in (2, 4) and start % total == 0


def bar(*slots, **kw):
    assert len(slots) == 8, slots
    return {'hands': voice(slots, False), 'feet': voice(slots, True), **kw}


def groove(c='hh', first=None):
    """Kick on 1 and the 'and' of 2, snare on 2 and 4, eighths on the cymbal."""
    return bar(first or f'{c} k', c, f'{c} s', f'{c} k', c, c, f'{c} s', c)


A = groove()
CR = groove(first='cr k')                                   # crash on 1
PLUS = groove(first='hh k hp')                              # hi-hat foot on 1
# Kick on 1, its 'and' and the 'and' of 2; open hi-hat on the 'and' of 3
B_OPEN = bar('hh k', 'hh k', 'hh s', 'hh k', 'hh', 'ho', 'hh s hp', 'hh')     # closed by the foot on 4
B_O = bar('hh k', 'hh k', 'hh s', 'hh k', 'hh', 'ho', 'hh s', 'hh')
# The fills, each after the first half of the B bar
FILL_FLAM = bar('hh k', 'hh k', 'hh s', 'hh k', 's:fl', 'k', 's,s', 't1')     # flam on 3, two sixteenths and a high tom on 4
FILL_16 = bar('hh k', 'hh k', 'hh s', 'hh k', 'hh', 'hh', 'hh s', 's,s')      # two sixteenths on the 'and' of 4
FILL_CR4 = bar('hh k', 'hh k', 'hh s', 'hh k', 'hh', 'hh', 'cr s', '-')       # crash and snare on 4
FILL_TOM = bar('hh k', 'hh k', 'hh s', 'hh k', 'hh', 't1', 's:fl', 'k')       # high tom, then a flam on 4
FILL_BRIDGE = bar('hh k', 'hh k', 'hh s', 'hh k', 't1', 't1', 's', 't3')      # into the bridge
FILL_OPEN = bar('hh k', 'hh k', 'hh s', 'ho k', 'hh s hp', 'ho k', 'hh s hp', 's,s')  # open and close on every half beat
# The bridge
HIT = bar('cr k', '-', 'r', 'r', 'r', 'r', 'r', 'r')
REST = bar('r', 'r', 'r', 'r', 'r', 'r', 'r', 'r')
PICKUP = bar('r', 'r', 'r', 'r', 'r', 'r', 's', '-')
STOP = bar('hh k', 'hh k', 's:fl', 'ho k', 'hp', '-', 'r', 'r')             # foot closes the hi-hat on 3, then silence
# Last chorus, on the ride
R = groove('rd')
RCR = groove('rd', first='cr k')
R_CR4 = bar('rd k', 'rd k', 'rd s', 'rd k', 'rd', 'rd', 'cr s', '-')
R_FLAMS = bar('rd k', 'rd k', 'rd s', 'rd k', 's:fl', 'k', 's:fl', 'k')      # flams on 3 and 4
R_LAST = bar('rd k', 'rd k', 'rd s', 'rd k', 's', 't1', 's', 'k')            # snare, high tom, snare, kick
# Outro: no cymbals
OUT = bar('k', '-', 's', 'k', 'r', '-', 's', '-')
END = bar('k', 'k', 's', 'k', 'r', '-', 's', '-')

VERSE = [CR, A, A, B_OPEN, PLUS, A, A, B_OPEN, CR, A, A, B_O, A, A, A, FILL_FLAM]
CHORUS = [CR, A, A, B_O, CR, A, A, FILL_16, CR, A, A, FILL_CR4, CR, A, A]

SECTIONS = [
    ('Verse 1', VERSE),
    ('Chorus 1', CHORUS + [FILL_TOM]),
    ('Verse 2', VERSE),
    ('Chorus 2', CHORUS + [FILL_BRIDGE]),
    ('Bridge', [HIT] + [REST] * 6 + [PICKUP, CR, A, A, STOP]),
    ('Chorus 3', [CR, A, A, B_O, CR, A, A, FILL_OPEN, CR, A, A, FILL_CR4, CR, A, A, FILL_16]),
    ('Last chorus', [RCR, R, R, R_CR4, RCR, R, R, R_FLAMS, RCR, R, R, R_CR4, RCR, R, R, R_LAST]),
    ('Outro', [OUT, OUT, OUT, END]),
]

measures = []
starts = {}
for label, bars in SECTIONS:
    starts[label] = len(measures) + 1
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'f'
assert len(measures) == 112, len(measures)

# From the score cursor's downbeats (.captures/sugar/downbeats.json, git-ignored), with the
# six-bar rest counted out: tools/fit-sync.py --first 3, max residual 0.12 s.
START, BPM = 8.27, 120.0


def at(n):
    return round(START + (n - 1) * 240 / BPM)


MAP = [
    (1, 'Verse 1', "Eighths on the hi-hat, kick on 1 and the 'and' of 2, snare on 2 and 4; an extra kick and an open hi-hat every fourth bar; a flam fill (bar 16)"),
    (17, 'Chorus 1', 'Crash every fourth bar; fills on 4 (bars 24 and 28), a high tom and a flam (bar 32)'),
    (33, 'Verse 2', 'As verse 1'),
    (49, 'Chorus 2', 'As chorus 1, then a tom fill into the bridge (bar 64)'),
    (65, 'Bridge', 'One crash, six bars of rest, a snare on 4, then the groove and a stop (bar 76)'),
    (77, 'Chorus 3', 'Open and closed hi-hats in bar 84'),
    (93, 'Last chorus', 'On the ride; flams on 3 and 4 (bar 100)'),
    (109, 'Outro', 'No cymbals: kick and snare'),
]

score = {
    'format': 1,
    'id': 'sugar-full',
    'title': 'Sugar · Full Score',
    'difficulty': 2,
    'style': 'Pop',
    'description': ("The whole of Sugar, from the first verse to the last snare: eighth notes on the hi-hat, "
                    "kick on 1 and the 'and' of 2, snare on 2 and 4, at 120. Every fourth bar adds a kick on "
                    "the 'and' of 1, and the fills sit on beats 3 and 4 of that bar. The bridge rests for six "
                    "bars, and the last chorus moves to the ride. Practise the Sugar lessons before this one."),
    'focus': ["Kick on the 'and' of 2", 'Short fills on 3 and 4', 'Counting six bars of rest'],
    'tempo': {'bpm': 120, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Sugar', 'artist': 'Maroon 5', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=Jzbxy40hO-Q',
        'map': [{'t': at(n), 'section': s, 'play': p} for n, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's63j-sugar-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars', starts)
