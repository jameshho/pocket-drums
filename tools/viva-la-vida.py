#!/usr/bin/env python3
"""Full Viva la Vida score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=cZod6H42XIk (138 BPM). The video's
score opens with 8 bars of strings intro (no drums), so our bar 1 is the
video's bar 9, where the kick comes in. The score has a D.S. al Coda: after
the second interlude it goes back to the verse ("2nd: rimshot -> snare"),
through the chorus, then to the Coda. This file writes it out as played
(117 bars), with the second verse on the snare.
Writes patterns/s23e-viva-la-vida-full.json; then run
tools/viva-la-vida-lessons.py for the four lessons.

Reading of the video's notation: x on the top line = ride, x above it =
hi-hat, x in the snare space = cross-stick ("rimshot" in the video), circled x
on a ledger line = crash, o = open hi-hat, a circle with a line through it
over the hi-hat = half-open hi-hat, heads on the E5 space / D5 line / A4 space
= high, mid, floor tom.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bar(hands, kicks, **extra):
    """hands: hand entries; kicks: the eighth notes (0-7) with a kick."""
    feet = []
    for b in range(4):
        down, up = 2 * b in kicks, 2 * b + 1 in kicks
        feet += (['8 k', '8 k'] if down and up else ['4 k'] if down else
                 ['8 r', '8 k'] if up else ['4 r'])
    return dict(hands=hands, feet=feet, **extra)

def eighths(slots):
    """Eight hand slots ('' = nothing); a beat with nothing on its 'and' becomes a quarter."""
    out = []
    for b in range(4):
        down, up = slots[2 * b], slots[2 * b + 1]
        out += [f'4 {down or "r"}'] if not up else [f'8 {down or "r"}', f'8 {up}']
    return out

BEATS = {0, 2, 4, 6}
KICK_AND4 = {0, 2, 4, 6, 7}
REST = dict(hands=['1 r'], feet=['1 r'])

# ---- verse 1: kick on every beat ----
KICKS = bar(['1 r'], BEATS)
KICKS_OPEN = bar(['2. r', '4 ho sx'], BEATS)            # open hi-hat + cross-stick on 4

# ---- interlude 1: ride eighths, cross-stick + kick on every beat ----
RIDE_X = bar(eighths(['rd sx', 'rd'] * 4), BEATS)
RIDE_X_END = bar(eighths(['rd sx', 'rd', 'rd sx', 'rd', 'rd sx', 'rd', 't3', '']), {0, 2, 4, 7})

# ---- verses 2 and 3: hi-hat eighths, kick on every beat; x = cross-stick (or snare after the D.S.) ----
def va(x, crash=False):    # cross-stick on 3 and the 'and' of 4
    return bar(eighths(['cr' if crash else 'hh', 'hh', 'hh', 'hh', f'hh {x}', 'hh', 'hh', f'hh {x}']), BEATS)

def vb(x):                 # cross-stick on the 'and' of 1, 3 and 4
    return bar(eighths(['hh', f'hh {x}', 'hh', 'hh', f'hh {x}', 'hh', f'hh {x}', 'hh']), BEATS)

def vb_open(x):            # ... ending with an open hi-hat on 4
    return bar(['8 hh', f'8 hh {x}', '8 hh', '8 hh', f'8 hh {x}', '8 hh', f'4 ho {x}'], BEATS)

def verse(x):
    return ([va(x, crash=True), vb(x), va(x), vb(x), va(x), vb(x), va(x), vb_open(x)] +
            [va(x, crash=True), vb(x), va(x), vb(x), va(x), vb_open(x)])

# ---- build: snare + floor tom on the offbeats ----
BUILD = [bar(['4 s:fl', '8 r', '8 s t3', '4 r', '4 s t3'], BEATS),
         bar(['8 r', '8 s t3', '4 r', '4 s t3', '8 r', '16 t3', '16 t3'], BEATS)]

# ---- chorus: kick on every beat, floor-tom eighths with the high and mid tom on top ----
def c1(crash=False):
    one = ['4 cr'] if crash else ['8 t3', '8 t3']
    return bar(one + ['8 t2 t3', '8 t3', '8 t2 t3', '8 t3', '8 t3', '8 s t3'], BEATS)

C2_HEAD = ['8 t3', '8 t1 t3', '8 t3', '8 t2 t3']
C2 = bar(C2_HEAD + ['8 t3', '8 t3', '8 t3', '16 t3', '16 t3'], BEATS)
C2_RUN = bar(C2_HEAD + ['8 t3', '16 t3', '16 t3', '16 t3', '16 t3', '16 t3', '16 t3'], BEATS,
             hairpins=[{'type': '<', 'from': 4, 'to': 10, 'voice': 'hands'}])
C2_FLAM = bar(C2_HEAD + ['8 t3', '8 t3', '8 t3:fl', '8 r'], KICK_AND4)

CHORUS = [c1(True), C2, c1(), C2, c1(), C2, c1(), C2_RUN, c1(True), C2, c1(), C2_FLAM]

# ---- post-chorus: crash + snare hits ----
PC1 = bar(['4 cr s', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh', '8 hh'], {2, 4, 6})
PC2 = bar(['8 hh'] * 7 + ['8 r'], KICK_AND4)

def pc3(c):                # c + snare on 1, the 'and' of 2 and 4, kicks in between
    return bar([f'4 {c} s', '8 r', f'8 {c} s', '4 r', f'4 {c} s'], {1, 2, 4, 5, 7})

PC4 = bar(['8 r', '8 cr s', '8 r', '8 cr s', '8 r', '16 s', '16 s', '16 s', '16 s', '16 s', '16 s'], {0, 2, 4},
          hairpins=[{'type': '<', 'from': 4, 'to': 10, 'voice': 'hands'}])
CODA_FILL = bar(['8 r', '8 hf s', '4 r', '8 t1:fl', '8 t2', '4 t3'], {0, 3, 7})

# ---- ride groove: kick on every beat, snare on 2 and 4 ----
def g(crash=False, kick_and4=False):
    slots = ['rd', 'rd', 'rd s', 'rd', 'rd', 'rd', 'rd s', 'rd']
    if crash:
        slots[0:2] = ['cr', '']
    return bar(eighths(slots), KICK_AND4 if kick_and4 else BEATS)

G_FILL = bar(eighths(['rd', 'rd t1', 'rd', 'rd t2', 'rd', 't3', 't3', '']), {0, 2, 4, 7})

def ride_phrase(last):     # crash every four bars, kick on the 'and' of 4 before it
    return [g(True), g(), g(), g(kick_and4=True), g(True), g(), g(), last]

# ---- break and bridge ----
HIT = bar(['4 cr', '4 r', '2 r'], {0})
PICKUP = dict(hands=['2 r', '8 r', '16 t1', '16 t1', '16 t2', '16 t2', '16 t3', '16 r'],
              feet=['2. r', '8. r', '16 k'],
              hairpins=[{'type': '<', 'from': 2, 'to': 6, 'voice': 'hands'}])
BRIDGE_HITS = bar(['8 s', '8 cr', '8 r', '8 s', '4 cr', '8 s', '8 cr'], {1, 4, 7})
BRIDGE_RUN = bar(['8 r', '8 r', '8 hf s', '8 r', '8 hf s', '16 s', '16 s', '16 s', '16 s', '16 s', '16 s'], {1, 3},
                 hairpins=[{'type': '<', 'from': 4, 'to': 10, 'voice': 'hands'}])
BRIDGE_FILL = dict(hands=['8 rd', '8 cr s', '8 r', '8 cr s', '8 r', '16 s', '16 s', '16 s', '16 s', '16 s', '16 s'],
                   feet=['4 k', '4 k', '4 k', '16 k', '8. r'],
                   hairpins=[{'type': '<', 'from': 4, 'to': 10, 'voice': 'hands'}])

SECTIONS = [
    ('Verse 1 (kick only)',              [KICKS] * 7 + [KICKS_OPEN]),
    ('Interlude (ride + cross-stick)',   [RIDE_X] * 7 + [RIDE_X_END]),
    ('Verse 2 (cross-stick)',            verse('sx')),
    ('Build',                            BUILD),
    ('Chorus (toms)',                    CHORUS),
    ('Post-chorus',                      [PC1, PC2, pc3('cr'), PC4]),
    ('Interlude (ride)',                 ride_phrase(G_FILL)),
    ('Verse 3 (snare)',                  verse('s')),
    ('Build',                            BUILD),
    ('Chorus (toms)',                    CHORUS),
    ('Post-chorus',                      [PC1, PC2, pc3('hf'), CODA_FILL]),
    ('Break (drums out)',                [HIT, REST, REST, REST, REST, PICKUP]),
    ('Bridge',                           [BRIDGE_HITS, BRIDGE_RUN] + ride_phrase(BRIDGE_FILL)),
    ('Last chorus (ride)',               ride_phrase(g(kick_and4=True)) + [g(True), g(), g(), G_FILL]),
    ('End',                              [HIT]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 117, len(measures)

BAR = 240 / 138
START = 13.99  # video time of our bar 1 (the video's bar 9)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'viva-la-vida-full',
    'title': 'Viva la Vida · Full Score',
    'difficulty': 4,
    'style': 'Pop Rock',
    'description': ("The whole of Viva la Vida from where the kick comes in: a kick-only verse, a ride and "
                    "cross-stick interlude, a hi-hat verse with syncopated cross-sticks (snare the second time), "
                    "a chorus played on the toms over four-on-the-floor kicks, crash hits, a ride groove, a break "
                    "with the drums out and a bridge full of fills. Practise the Viva la Vida lessons before this one."),
    'focus': ['Whole-song form', 'Four-on-the-floor kick', 'Tom melody in the chorus'],
    'tempo': {'bpm': 138, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Viva la Vida', 'artist': 'Coldplay', 'part': 'Full song, from where the kick comes in',
        'video': 'https://www.youtube.com/watch?v=cZod6H42XIk',
        'map': [
            {'t': 0, 'section': 'Intro', 'play': 'Drums out for 8 bars (strings)'},
            {'t': t(1), 'section': 'Verse 1', 'play': 'Kick on every beat; open hi-hat on 4 of bar 8'},
            {'t': t(9), 'section': 'Interlude', 'play': 'Ride eighths, cross-stick + kick on every beat'},
            {'t': t(17), 'section': 'Verse 2', 'play': "Hi-hat eighths, cross-stick on 3 and the 'and' of 4 / the 'and' of 1, 3, 4"},
            {'t': t(31), 'section': 'Build', 'play': 'Snare + floor tom on the offbeats, flam on 1'},
            {'t': t(33), 'section': 'Chorus', 'play': 'Floor-tom eighths with high and mid tom on top; tom run (bar 8)'},
            {'t': t(45), 'section': 'Post-chorus', 'play': "Crash + snare on 1, the 'and' of 2 and 4; snare run (bar 4)"},
            {'t': t(49), 'section': 'Interlude', 'play': 'Ride groove, crash every four bars; tom fill (bar 8)'},
            {'t': t(57), 'section': 'Verse 3', 'mark': 'D.S.', 'play': 'Verse 2 again with the snare instead of the cross-stick'},
            {'t': t(71), 'section': 'Build', 'play': 'Snare + floor tom on the offbeats'},
            {'t': t(73), 'section': 'Chorus', 'play': 'Toms over four-on-the-floor kicks'},
            {'t': t(85), 'section': 'Post-chorus', 'mark': 'Coda', 'play': 'Half-open hi-hat hits, tom fill (bar 4)'},
            {'t': t(89), 'section': 'Break', 'play': 'Crash, then 4 bars out; tom pickup (bar 6)'},
            {'t': t(95), 'section': 'Bridge', 'play': 'Crash hits, snare run, then the ride groove'},
            {'t': t(105), 'section': 'Last chorus', 'play': 'Ride groove, crash every four bars; tom fill (bar 12)'},
            {'t': t(117), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': 138, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's23e-viva-la-vida-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
