#!/usr/bin/env python3.13
"""Full Yellow (Coldplay) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=Ssz69tFTS7Y (86.8 BPM). The video
opens with four bars' rest; the drums come in at the video's bar 5 (0:12), so
the score starts there: our bar 1 is the video's bar 5, and the video's last
bar (the final crash) is our bar 87. The video writes the second verse and
chorus as repeats; they are written out here (verse 2 takes the second
ending, bars 57-58).

Reading of the video's notation: x above the staff = hi-hat, <HH open> /
<HH closed> = play the hi-hat loose (open) or closed until the next marking,
o / + over a note = open / closed hi-hat, circled x and x on the ledger line
= crash, note in the top space = high tom, note on the second line = mid tom.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 5  # video bar of our bar 1


def bar(beats, **extra):
    """beats: four (hands, feet) pairs, one per beat."""
    hands, feet = [], []
    for h, f in beats:
        hands += h
        feet += f
    return dict(hands=hands, feet=feet, **extra)


REST4 = ['4 r']

# ---- intro: loose hi-hat, kick 1, 3 and the 'and' of 3, snare 2 and 4 ----
def I(crash=False, kick_and=False, hat='ho', b4=None):
    """kick_and adds the kick on the 'and' of 1 (outro bars without a crash)."""
    first = 'cr' if crash else hat
    beat1 = ([f'8 {first}', f'8 {hat}'], ['8 k', '8 k'] if kick_and else ['4 k'])
    beat2 = ([f'8 {hat} s', f'8 {hat}'], REST4)
    beat3 = ([f'8 {hat}', f'8 {hat}'], ['8 k', '8 k'])
    return bar([beat1, beat2, beat3, b4 or ([f'8 {hat} s', f'8 {hat}'], REST4)])

# beat-4 fills
F_SST = (['16 s', '16 s', '8 t1'], REST4)           # snare, snare, high tom
F_SSSS = (['16 s', '16 s', '16 s', '16 s'], REST4)  # four sixteenths on the snare

def f_hss(hat='hh'):  # snare with the hi-hat, then two sixteenths on the snare
    return ([f'8 {hat} s', '16 s', '16 s'], REST4)

# ---- verse: closed hi-hat, kick 1, 'and' of 1, 3, 'and' of 3 ----
def V(crash=False, open4=False, hat='hh', b4=None):
    """open4 = open hi-hat on the 'and' of 4 (closed again on the next 1)."""
    first = 'cr' if crash else hat
    beat4 = b4 or ([f'8 {hat} s', '8 ho' if open4 else f'8 {hat}'], REST4)
    return bar([([f'8 {first}', f'8 {hat}'], ['8 k', '8 k']),
                ([f'8 {hat} s', f'8 {hat}'], REST4),
                ([f'8 {hat}', f'8 {hat}'], ['8 k', '8 k']),
                beat4])

def V_tom_fill():  # bars 28 and 58: high tom on the 'and' of 3, snare-tom-tom on 4
    return dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 ho', '8 t1', '16 s', '16 t1', '8 t2'],
                feet=['8 k', '8 k', '4 r', '8 k', '8 r', '4 r'])

def verse12():
    """Twelve bars: open hi-hat on the 'and' of 4 every other bar, then a snare fill."""
    return [V(crash=True)] + [V(open4=True), V()] * 5 + [V(b4=f_hss())]

# ---- chorus: crash eighths, kick 1, 'and' of 2, 'and' of 3 ----
def C(b4=None):
    return bar([(['8 cr', '8 cr'], ['4 k']),
                (['8 cr s', '8 cr'], ['8 r', '8 k']),
                (['8 cr', '8 cr'], ['8 r', '8 k']),
                b4 or (['8 cr s', '8 cr'], REST4)])

STOP = dict(hands=['4 cr', '2. r'], feet=['4 k', '2. r'])   # crash + kick, then rest
REST = dict(hands=['1 r'], feet=['1 r'])

def chorus():  # six bars, then a crash stop and a bar's rest
    return [C(), C(), C(), C(), C(), C(b4=F_SST), STOP, REST]

def intro8(last=F_SST):  # crash every other bar, fill on beat 4 of bar 8
    return [I(True), I(), I(True), I(), I(True), I(), I(True), I(b4=last)]

def outro12():  # crash bars as the intro; the bars between add the kick on the 'and' of 1
    bars = []
    for i in range(6):
        bars += [I(True), I(kick_and=True, b4=f_hss('ho') if i == 2 else None)]
    return bars

SECTIONS = [
    ('Intro', intro8()),
    ('Verse 1', verse12() + [V(crash=True), V(open4=True), V(), V(open4=True),
                             V(), V(open4=True), V(hat='ho'), V_tom_fill()]),
    ('Chorus', chorus()),
    ('Intro', intro8()),
    ('Verse 2', verse12() + [V(hat='ho'), V_tom_fill()]),
    ('Chorus', chorus()),
    ('Interlude', intro8(F_SSSS)),
    ('Outro', outro12()),
    ('End', [STOP]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 87, len(measures)

BAR = 240 / 86.78
START = 11.44  # video time of our bar 1 (the video's bar 5)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'yellow-full',
    'title': 'Yellow · Full Score',
    'difficulty': 3,
    'style': 'Rock',
    'description': ("The whole of Yellow from where the drums come in: a loose open hi-hat intro with a crash every "
                    "other bar, a closed hi-hat verse with the kick on the 'and' of 1 and open hi-hats on the 'and' "
                    "of 4, crash-ridden choruses that stop dead, and an outro with a short fill every four bars. "
                    "Practise the Yellow lessons before this one."),
    'focus': ['Whole-song form', 'Open and closed hi-hat', 'Fills into each section'],
    'tempo': {'bpm': 87, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Yellow', 'artist': 'Coldplay', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=Ssz69tFTS7Y',
        'map': [
            {'t': t(1), 'section': 'Intro', 'mark': 'I', 'play': "Loose hi-hat, crash every other bar; snare-tom fill (bar 8)"},
            {'t': t(9), 'section': 'Verse', 'mark': 'A', 'play': "Closed hi-hat, kick on the 'and' of 1; open hi-hat on the 'and' of 4"},
            {'t': t(29), 'section': 'Chorus', 'mark': 'B', 'play': "Crash eighths, kick on the 'and' of 2 and 3; stop (bar 35)"},
            {'t': t(37), 'section': 'Intro', 'mark': 'I', 'play': 'Loose hi-hat, crash every other bar'},
            {'t': t(45), 'section': 'Verse 2', 'mark': 'A', 'play': 'Verse groove; snare-tom fill (bar 58)'},
            {'t': t(59), 'section': 'Chorus', 'mark': 'B', 'play': "Crash eighths, kick on the 'and' of 2 and 3; stop (bar 65)"},
            {'t': t(67), 'section': 'Interlude', 'mark': 'I', 'play': 'Intro groove; four snare sixteenths (bar 74)'},
            {'t': t(75), 'section': 'Outro', 'mark': 'C', 'play': "Intro groove, kick on the 'and' of 1 between the crashes"},
            {'t': t(87), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': 86.78, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's25f-yellow-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
