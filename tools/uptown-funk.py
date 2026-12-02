#!/usr/bin/env python3
"""Full Uptown Funk (Mark Ronson ft. Bruno Mars) score, transcribed from the video's score.

Source: https://www.youtube.com/watch?v=SSQg-jrD3yA (115 BPM, 128 bars). The
drums play from the video's bar 1: seven bars of hi-hat on 2 and 4, then a
flam pickup. Writes patterns/s29e-uptown-funk-full.json; then run
tools/uptown-funk-lessons.py for the four lessons.

The video shows one line of four bars at a time and writes the verses with a
repeat and first/second endings; both verses are written out as played (the
second verse starts with a stop bar and then takes the same repeat).

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat (+ = closed again; over a rest, closed with the foot),
<HH open> = loose hi-hat, x on the ledger line = ride (the outro; the camera
shows the ride), circled x = crash, note in the top space = high tom, in the
second space from the bottom = floor tom, slashed grace note = flam.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

K4 = ['4 k', '4 k', '4 k', '4 k']   # kick on every beat


def G(first=None, hat='hh', open4=False):
    """Main groove: eighth notes on the hi-hat (or ride), snare 2 and 4, kick on every beat."""
    first = first or hat
    last = 'ho' if open4 else hat
    return dict(hands=[f'8 {first}', f'8 {hat}', f'8 {hat} s', f'8 {hat}',
                       f'8 {hat}', f'8 {hat}', f'8 {hat} s', f'8 {last}'], feet=list(K4))


# ---- intro ----
INTRO = dict(hands=['4 r', '4 hh', '4 r', '4 hh'], feet=['1 r'])
PICKUP = dict(hands=['4 r', '4 hh', '4 r', '16 s:fl', '16 r', '8 r'], feet=['2. r', '16 r', '16 k', '8 r'])

# ---- verse endings ----
END1 = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 ho', '8 s', '16 s', '16 s', '8 t1'], feet=list(K4))
END2 = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 ho', '16 s', '16 s', '8 t1'], feet=list(K4))
STOP = dict(hands=['8 ho', '8 r', '4 r', '4 r', '4 s:fl'], feet=['8 k', '8 hp', '2. r'])

# ---- pre-chorus: kick alone, then snare + floor tom eighths and snare sixteenths ----
PRE_CRASH = dict(hands=['4 cr', '2. r'], feet=list(K4))
PRE_KICK = dict(hands=['1 r'], feet=list(K4))
BUILD8 = dict(hands=['8 s t3'] * 8, feet=list(K4),
              hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}])
BUILD16 = dict(hands=['16 s'] * 16, feet=list(K4),
               hairpins=[{'type': '<', 'from': 0, 'to': 15, 'voice': 'hands'}])
PRE_END = dict(hands=['4 s', '4 r', '4 r', '16 s:fl', '16 r', '8 r'], feet=['4 k', '2 r', '16 r', '16 k', '8 r'])


# ---- chorus ("Don't believe me just watch") ----
def CF(hat):
    """Groove on 1 and 2, then hi-hat + kick on 3 and snare sixteenths from the 'and' of 3."""
    return dict(hands=[f'8 {hat}', f'8 {hat}', f'8 {hat} s', f'8 {hat}', f'8 {hat}',
                       '16 s', '16 s', '16 s', '16 s', '16 s', '16 s'], feet=list(K4))

HEY_FEET = ['8 r', '8 k', '8 r', '8 k', '8 r', '8 k', '16 r', '16 k', '8 r']
HEY1 = dict(hands=['8 s', '8 r', '8 s:fl', '8 r', '8 s:fl', '8 r', '16 s:fl', '16 r', '8 r'], feet=list(HEY_FEET))
HEY2 = dict(hands=['8 s:fl', '8 r', '8 s:fl', '8 r', '8 s:fl', '8 r', '16 s:fl', '16 r', '8 r'], feet=list(HEY_FEET))
HEY3 = dict(hands=['8 s', '8 r', '8 ho s', '8 r', '8 ho s', '8 r', '16 s:fl', '16 r', '8 r'], feet=list(HEY_FEET))

CHORUS_OPEN = [G('cr', 'hf'), G(hat='hf'), G('cr', 'hf'), CF('hf')] * 2
CHORUS_CLOSED = [CF('hh')] * 3

# ---- break ("Before we leave…") ----
BRK1 = dict(hands=['8 ho', '8 r', '4 s', '4 r', '4 s'], feet=['8 k', '8 hp', '4 r', '4 k', '4 r'])
BRK2 = dict(hands=['4 r', '4 s', '4 r', '4 s'], feet=['4 k', '4 r', '4 k', '4 r'])
BRK4 = dict(hands=['4 r', '4 s', '4 r', '8 s', '8 ho'], feet=['4 k', '4 r', '4 k', '4 r'])

# ---- bridge ("Uptown Funk you up") ----
BR_FLAM = dict(hands=['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '16 s:fl', '16 r', '8 r'],
               feet=['4 k', '4 k', '4 k', '16 r', '16 k', '8 r'])

# ---- outro: ride ----
OUT_RUN = ['16 s', '16 s', '16 s', '16 s', '16 r', '16 s', '16 s', '16 s']   # beat 3, then the 'e' of 4
OUT1 = dict(hands=['8 rd', '8 rd', '8 rd s', '8 rd'] + OUT_RUN, feet=['4 k', '4 k', '2 r'])
OUT2 = dict(hands=['8 cr', '8 s', '8 s', '8 s', '8 s:fl', '8 r', '16 s:fl', '16 r', '8 r'],
            feet=['8 k', '8 r', '4 r', '8 r', '8 k', '16 r', '16 k', '8 r'])
OUT3 = dict(hands=['8 cr', '8 s', '8 s', '8 s'] + OUT_RUN, feet=['4 k', '2. r'])
FINAL = dict(hands=['16 s', '16 s', '16 s', '16 s', '16 r', '16 s', '16 r', '16 s', '16 s', '16 s', '8 r', '4 cr s'],
             feet=['2. r', '4 k'])


def verse(first, end):
    """Eight bars: open hi-hat on the 'and' of 4 every other bar."""
    return [first, G(open4=True), G(), G(open4=True), G(), G(open4=True), G(), end]

PRE = [PRE_CRASH, PRE_KICK, PRE_KICK, PRE_KICK, BUILD8, BUILD8, BUILD16, PRE_END]
RIDE = [G('cr', 'rd'), G(hat='rd'), G(hat='rd')]

SECTIONS = [
    ('Intro',       [INTRO] * 7 + [PICKUP]),                                   # 1-8
    ('Verse 1',     verse(G('cr'), END1) + verse(G('cr'), END2)),             # 9-24
    ('Pre-chorus',  PRE),                                                      # 25-32
    ('Chorus',      CHORUS_OPEN + CHORUS_CLOSED + [HEY1]),                     # 33-44
    ('Verse 2',     verse(STOP, END1) + verse(G('cr'), END2)),                # 45-60
    ('Pre-chorus',  PRE),                                                      # 61-68
    ('Chorus',      CHORUS_OPEN + CHORUS_CLOSED + [HEY1]),                     # 69-80
    ('Break',       [BRK1, BRK2, BRK2, BRK4]),                                 # 81-84
    ('Bridge',      verse(G(), BR_FLAM) + verse(G('cr'), HEY2)),              # 85-100
    ('Chorus',      CHORUS_OPEN + CHORUS_CLOSED + [HEY3]),                     # 101-112
    ('Outro',       RIDE + [OUT1] + RIDE + [OUT2] + RIDE + [OUT3] + RIDE + [FINAL]),  # 113-128
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 128, len(measures)

# Sync: least-squares fit through 119 bar changes of the video's bar highlight
# (bars 9-128, one outlier at a page turn dropped); max residual 0.11 s.
BPM = 114.98
BAR = 240 / BPM
START = 0.33  # video time of bar 1
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'uptown-funk-full',
    'title': 'Uptown Funk · Full Score',
    'difficulty': 4,
    'style': 'Funk',
    'description': ("The whole of Uptown Funk: an intro of hi-hat on 2 and 4, then a four-on-the-floor kick under "
                    "eighth-note hi-hats with the snare on 2 and 4 and an open hi-hat at the end of every other bar. "
                    "The pre-chorus builds from kick alone to snare and floor tom eighths and snare sixteenths, the "
                    "chorus runs snare sixteenths off the 'and' of 3 and ends in flams, and the outro moves to the "
                    "ride. Practise the Uptown Funk lessons before this one."),
    'focus': ['Whole-song form', 'Four-on-the-floor kick', 'Snare sixteenths and flams'],
    'tempo': {'bpm': 115, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Uptown Funk', 'artist': 'Mark Ronson ft. Bruno Mars', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=SSQg-jrD3yA',
        'map': [
            {'t': t(1), 'section': 'Intro', 'mark': 'I', 'play': 'Hi-hat on 2 and 4; flam pickup (bar 8)'},
            {'t': t(9), 'section': 'Verse', 'mark': 'A', 'play': "Four-on-the-floor groove, open hi-hat on the 'and' of 4 every other bar; snare-tom endings (bars 16 and 24)"},
            {'t': t(25), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Kick alone, then snare + floor tom eighths and snare sixteenths, getting louder'},
            {'t': t(33), 'section': 'Chorus', 'mark': 'I', 'play': "Loose hi-hat, snare sixteenths from the 'and' of 3; flams on 2, 3 and 4 (bar 44)"},
            {'t': t(45), 'section': 'Verse 2', 'mark': 'A', 'play': 'Stop bar, then the verse groove'},
            {'t': t(61), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Same build as the first'},
            {'t': t(69), 'section': 'Chorus', 'mark': 'I', 'play': 'Same as the first chorus'},
            {'t': t(81), 'section': 'Break', 'mark': 'I', 'play': 'Kick 1 and 3, snare 2 and 4'},
            {'t': t(85), 'section': 'Bridge', 'mark': 'C', 'play': 'Verse groove; flam fills (bars 92 and 100)'},
            {'t': t(101), 'section': 'Chorus', 'mark': 'I', 'play': 'Open hi-hats on the snare in the last bar'},
            {'t': t(113), 'section': 'Outro', 'mark': 'O', 'play': 'Ride groove; snare runs every fourth bar, ends on a crash'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's29e-uptown-funk-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
