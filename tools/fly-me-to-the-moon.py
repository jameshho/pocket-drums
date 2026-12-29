#!/usr/bin/env python3.13
"""Full Fly Me to the Moon (Frank Sinatra) score, transcribed from the video's score.

Source: https://www.youtube.com/watch?v=yqEGaqdqbhI (about 119 BPM; the
recording drifts between about 118 and 120). The drums play from the video's bar 1 (0:02) to its
last bar (72), so our bar numbers are the video's.
Writes patterns/s34g-fly-me-to-the-moon-full.json; then run
tools/fly-me-to-the-moon-lessons.py for the six lessons.

Swing: the video writes straight eighths under a "two eighths = triplet
quarter + eighth" marking. The pattern format has no swing flag, so every
swung pair is written out as a 3:2 eighth-note triplet: a quarter on the beat
and an eighth on the last third of it (helper `T`), the way the shuffle
lessons do. A note the video writes as two sixteenths (or an eighth with one
tremolo slash) after a triplet quarter becomes two triplet sixteenths.

Reading of the video's notation: x above the staff = hi-hat (o over it = open,
played with the stick; there is no foot in the hi-hat sections), x on a ledger
line above the staff = ride, x in the snare space = cross-stick, x in the
bottom space = hi-hat foot, circled x = crash, note in the second space =
snare, third space = floor tom, bottom space = kick. The recording is played
with sticks in the video (no brushes). Section names are our reading of the
lyrics printed under the score.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def T(*notes):
    """One swung beat: a 3:2 eighth-note triplet (e.g. T('4 rd', '8 rd'))."""
    return {'tuplet': '3:2', 'notes': list(notes)}


def bar(hands, feet=None, **extra):
    return dict(hands=hands, feet=feet or ['1 r'], **extra)


SWING = T('4 hh', '8 hh')        # closed hi-hat on the beat and the swung 'and'
TRIP = T('8 s t3', '8 s t3', '8 s t3')   # snare + floor tom triplet
HP24 = ['4 r', '4 hp', '4 r', '4 hp']    # hi-hat foot on 2 and 4

# ---- hi-hat swing (intro, first verse) ----
HH = bar(['4 ho', SWING, '4 ho', SWING])
HH_PUSH = bar([T('4 hh', '8 ho'), T('4 r', '8 hh'), '4 ho', SWING])          # bar 4
HH_END = bar(['4 ho', SWING, '4 ho', '4 hh sx'])                             # bar 20
CS = bar(['4 ho', T('4 hh sx', '8 hh'), '4 ho', T('4 hh sx', '8 hh')])        # cross-stick on 2 and 4
CS_END = bar(['4 ho', T('4 hh sx', '8 hh'), '4 ho', '4 hh sx'])               # bar 28

# ---- ride quarters, cross-stick + hi-hat foot on 2 and 4 ----
RIDE = bar(['4 rd', '4 rd sx', '4 rd', '4 rd sx'], HP24)
BUILD1 = bar(['4 rd', '4 rd sx', '4 rd', TRIP], ['4 r', '4 hp', '2 r'],
             hairpins=[{'type': '<', 'from': 3, 'to': 5}])                     # bar 34
BUILD2 = bar([TRIP] * 4, hairpins=[{'type': '<', 'from': 0, 'to': 11}])       # bar 35
BUILD3 = bar([TRIP] * 3 + [T('4 s t3', '8 cr')], ['2. r', T('4 r', '8 k')], dynamic='f')  # bar 36

# ---- instrumental: ride with the snare on 2 and 4 ----
I37 = bar(['4 r', '4 rd s', '4 rd', '4 rd s'], ['4 r', T('4 hp', '8 k'), '4 k', '4 hp'])
I38 = bar([T('4 rd', '16 s', '16 s'), '4 s', '4 rd', '4 rd s'], ['4 r', '4 hp', '4 k', '4 hp'])
I39 = bar(['4 rd', '4 rd s', '4 rd', T('4 rd s', '8 rd')], HP24)
I40 = bar(['4 rd', T('4 rd s', '8 rd'), '4 rd', T('4 rd s', '8 rd')], ['4 r', '4 hp', '4 r', T('4 hp', '8 k')])
RS = ['4 rd', '4 rd s', '4 rd', '4 rd s']
I41 = bar(RS, ['4 k', '4 hp', '4 r', '4 hp'])
I42 = bar(RS, HP24)
I44 = bar(['4 rd', T('4 rd sx', '8 rd'), '4 rd', '4 rd sx'], HP24)
I51 = bar(['4 rd', '4 rd sx', TRIP, TRIP], ['4 r', '4 hp', '2 r'])
I52 = bar([T('4 s t3', '8 cr'), '4 r', '4 r', T('4 s', '8 r')],
          [T('4 r', '8 k'), '4 r', '4 r', T('4 r', '8 k')])

# ---- last verse ----
V53 = bar(['4 rd', '4 rd', '4 rd', '4 rd sx'], ['4 k', '4 hp', '4 r', '4 hp'], dynamic='mf')
RIDE_K = bar(['4 rd', '4 rd sx', '4 rd', '4 rd sx'], ['4 r', '4 hp', '4 r', T('4 hp', '8 k')])
V61 = bar([T('4 rd', '16 s', '16 s'), T('4 s', '8 rd'), T('4 rd', '8 s'), T('4 rd s', '8 rd')],
          ['4 k', T('4 hp', '8 k'), '4 k', T('4 hp', '8 k')])
V62 = bar(['4 rd', T('4 rd s', '8 rd'), T('4 rd', '16 s', '16 s'), T('8 s', '8 s', '8 s')],
          ['4 k', T('4 hp', '8 k'), '4 k', '4 hp'])
QT = {'tuplet': '3:2', 'notes': ['4 cr s', '4 cr s', '4 cr s']}   # quarter-note triplet
V63 = bar([QT, QT], dynamic='f')
KK = ['4 k', T('4 hp', '8 k'), '4 k', T('4 hp', '8 k')]
V65 = bar(['4 rd', T('4 rd s', '8 rd'), '4 rd', T('4 rd s', '8 rd')], KK)
V66 = bar([T('4 rd', '8 s t3')] + [T('8 s t3', '8 r', '8 s t3')] * 3,
          ['4 k'] + [T('8 r', '8 k', '8 r')] * 3)
V67 = bar(['4 cr s', T('4 rd s', '8 rd'), '4 rd', T('4 rd s', '8 rd')], ['4 r', T('4 hp', '8 k'), '4 k', T('4 hp', '8 k')])

# ---- ending ----
E69 = bar(['4 rd', '4 rd sx', '4 rd', '4 rd sx'], KK, dynamic='mf')
E70 = bar(['4 rd', '4 rd sx', '4 rd', '4 rd sx'], ['4 k', T('4 hp', '8 k'), '4 k', '4 hp'])
E71 = bar(['1 r'], ['4 k', '2. r'])
E72 = bar(['1 r'], ['2. r', '4 k'])

SECTIONS = [
    ('Intro',          [HH, HH, HH, HH_PUSH]),                                   # 1-4
    ('Verse 1',        [HH] * 8),                                                 # 5-12  "Fly me to the moon"
    ('In other words', [HH] * 7 + [HH_END]),                                      # 13-20
    ('Verse 2',        [CS] * 7 + [CS_END]),                                      # 21-28 "Fill my heart with song"
    ('In other words', [RIDE] * 5 + [BUILD1, BUILD2, BUILD3]),                    # 29-36
    ('Instrumental',   [I37, I38, I39, I40, I41, I42, I42, I44,
                        RIDE, RIDE, RIDE, RIDE, RIDE, RIDE, I51, I52]),           # 37-52
    ('Verse 3',        [V53, RIDE, RIDE, RIDE, RIDE_K, RIDE_K, RIDE_K, RIDE_K]),  # 53-60
    ('In other words', [V61, V62, V63, V63, V65, V66, V67, V65]),                 # 61-68
    ('Ending',         [E69, E70, E71, E72]),                                     # 69-72
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 72, len(measures)

# Least-squares fit through 69 downbeats timed from the score cursor (the page
# turns and the cursor's jump over each barline, bisected to 0.01 s on video
# frames): max residual 0.22 s, since the band has no click.
BPM = 119.36
BAR = 240 / BPM
START = 1.72  # video time of bar 1
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'fly-me-to-the-moon-full',
    'title': 'Fly Me to the Moon · Full Score',
    'difficulty': 5,
    'style': 'Swing',
    'description': ("The whole of Fly Me to the Moon, a swing tune: every pair of eighth notes is swung, so it is "
                    "written as triplets (a quarter on the beat and an eighth on the last third of it). The first "
                    "verse rides the hi-hat with the stick, open on 1 and 3; the second adds a cross-stick on 2 and "
                    "4. Then the ride takes over in quarter notes with the hi-hat foot on 2 and 4, a snare and "
                    "floor-tom triplet build leads into the band's instrumental, and the last verse fills in kicks, "
                    "snare doubles and crash triplets. Practise the Fly Me to the Moon lessons before this one."),
    'focus': ['Swing feel', 'Ride with the hi-hat foot on 2 and 4', 'Triplet builds and fills'],
    'tempo': {'bpm': 119, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Fly Me to the Moon', 'artist': 'Frank Sinatra', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=yqEGaqdqbhI',
        'map': [
            {'t': t(1), 'section': 'Intro', 'play': "Hi-hat swing, open on 1 and 3; a push on the 'and' of 1 (bar 4)"},
            {'t': t(5), 'section': 'Verse 1', 'play': 'Hi-hat swing'},
            {'t': t(13), 'section': 'In other words', 'play': 'Hi-hat swing; cross-stick on the last beat (bar 20)'},
            {'t': t(21), 'section': 'Verse 2', 'play': 'Hi-hat swing with cross-stick on 2 and 4'},
            {'t': t(29), 'section': 'In other words', 'play': 'Ride quarters, cross-stick and hi-hat foot on 2 and 4; snare and floor-tom triplet build (bars 34-36)'},
            {'t': t(37), 'section': 'Instrumental', 'play': 'Ride with the snare on 2 and 4, kick pushes; cross-stick again from bar 44; triplets and crash hits (bars 51-52)'},
            {'t': t(53), 'section': 'Verse 3', 'play': "Ride and cross-stick; kick on the swung 'and' of 4 (bars 57-60)"},
            {'t': t(61), 'section': 'In other words', 'play': 'Snare doubles, crash quarter-note triplets (bars 63-64), triplet fill (bar 66)'},
            {'t': t(69), 'section': 'Ending', 'play': 'Ride and kicks, then single kicks'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's34g-fly-me-to-the-moon-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
