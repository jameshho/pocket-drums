#!/usr/bin/env python3.13
"""Full Basket Case (Green Day) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=w8wansKtBzo (the score says 170 BPM;
the recording speeds up from about 168 to 180). The first verse is guitar and
voice only (the video's bars 1-15 are rests); the drums come in with an open
hi-hat on the 'and' of 4 in the video's bar 16, keep time on the hi-hat pedal
through the first half of the first chorus and enter with the full kit at the
video's bar 27. Our bar 1 is the video's bar 16; the video's last bar (123)
is our bar 108.
Writes patterns/s32g-basket-case-full.json; then run
tools/basket-case-lessons.py for the six lessons.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat, triangle on the hi-hat line = half-open hi-hat (the
second half of each chorus and the outro: the drummer's foot is off the
pedal), x below the staff = hi-hat pedal, circled x = crash, note in the top
space = high tom, on the second line = mid tom, in the third space from the
top = floor tom, slashed grace note = flam. The video prints no section
letters; the section names follow the lyrics shown in the video.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 16  # video bar of our bar 1


def groove(*slots):
    """Eight eighth-note slots, e.g. 'cr k', 'hh s', 'hh', '-' (nothing).

    'k' goes to the feet, everything else to the hands. A note on the beat with
    nothing on its 'and' is written as a quarter note; an empty beat as a
    quarter rest."""
    assert len(slots) == 8, slots
    hands, feet = [], []
    for voice, pick in ((hands, lambda t: [x for x in t if x != 'k']),
                        (feet, lambda t: [x for x in t if x == 'k'])):
        for beat in range(4):
            a, b = (pick(s.split()) if s != '-' else [] for s in slots[2 * beat:2 * beat + 2])
            if not b:
                voice.append('4 ' + (' '.join(a) if a else 'r'))
            else:
                voice += ['8 ' + (' '.join(a) if a else 'r'), '8 ' + ' '.join(b)]
    return dict(hands=hands, feet=feet)


def hats(h, *slots):
    """Same as groove(), with 'H' standing for the hi-hat sound h (hh, hf)."""
    return groove(*(s.replace('H', h) for s in slots))


# ---- the main grooves (H = closed or half-open hi-hat) ----
def A(h='hh'):   # crash on 1; kick 1, 3, 'and' of 3, 'and' of 4
    return hats(h, 'cr k', '-', 'H s', 'H', 'H k', 'H k', 'H s', 'H k')

def B(h='hh'):   # kick 'and' of 1, 3, 'and' of 3
    return hats(h, 'H', 'H k', 'H s', 'H', 'H k', 'H k', 'H s', 'H')

def B2(h='hh'):  # kick 'and' of 1, 'and' of 2, 'and' of 3
    return hats(h, 'H', 'H k', 'H s', 'H k', 'H', 'H k', 'H s', 'H')

def PUSH(h='hh', first='cr k', second='-'):
    """Snare on 4 and a crash + kick on the 'and' of 4, pushed into the next bar."""
    return hats(h, first, second, 'H s', 'H', 'H k', 'H k', 's', 'cr k')

def PUSH2(h='hh'):  # push bar with the kick on the 'and' of 2 instead of 3
    return hats(h, 'cr k', '-', 'H s', 'H k', 'H', 'H k', 's', 'cr k')

def AFTER(h='hh', last='H'):
    """After a push: rest on 1, kick + hi-hat on its 'and'."""
    return hats(h, '-', 'H k', 'H s', 'H', 'H k', 'H k', 'H s', last)

def AFTER2(h='hh'):  # after a push, kick on the 'and' of 2 and of 3
    return hats(h, '-', 'H k', 'H s', 'H k', 'H', 'H k', 'H s', 'H')


# ---- the opening: hi-hat pedal ----
PICKUP = dict(hands=['2. r', '8 r', '8 ho'], feet=['1 r'])                    # video 16
PEDAL = dict(hands=['1 r'], feet=['4 hp'] * 4)                                 # video 17-23, 25-26
PEDAL_OPEN = dict(hands=['2. r', '8 r', '8 ho'], feet=['4 hp'] * 4)            # video 24

# ---- the chorus entrance fill (video 27-28, again at 61-62 and 103-104) ----
ENTRY1 = dict(hands=['8 cr', '16 s', '16 s', '16 s', '16 s', '16 s', '16 s', '8 cr', '8 ho', '8 s', '8 cr'],
              feet=['8 k', '8 r', '4 r', '8 k', '8 k', '8 r', '8 k'])
ENTRY2 = dict(hands=['8 r', '8 ho'] + ['16 s'] * 4 + ['16 t1', '16 s', '16 s', '16 s'] * 2,
              feet=['8 r', '8 k', '2. r'])

# ---- the stop at the end of the first chorus (video 31-34) ----
STOP1 = dict(hands=['4 cr', '2. r'], feet=['4 k', '4 hp', '4 r', '4 hp'])
STOP = dict(hands=['1 r'], feet=['4 r', '4 hp', '4 r', '4 hp'])
FILL34 = dict(hands=['8 s t3', '16 t3', '16 s', '8 t3', '8 s t3', '16 t3', '16 s', '8 t3', '8 s t3', '8 r'],
              feet=['4 k', '4 r', '4 k', '8 r', '8 k'])

# ---- fills at the ends of phrases ----
F50 = dict(hands=['8 r', '8 ho'] + ['16 s'] * 4 + ['16 t2'] * 4 + ['16 t3'] * 4, feet=['8 r', '8 k', '2. r'])
NO_CRASH53 = hats('hf', 'H k', 'H k', 'H s', 'H', 'H k', 'H k', 's', 'cr k')
TOM_HATS = hats('hf', '-', 'H k', 'H s', 'H s', 'H k', 'H k', 'H t1', 'H t1')  # video 54, 96

# ---- "Am I just paranoid": open hi-hat on every beat (video 65-72) ----
OPEN1 = dict(hands=['4 cr', '8 ho s', '8 r', '4 ho', '8 ho s', '8 r'], feet=['4 k', '8 r', '8 k', '4 k', '8 r', '8 k'])
OPEN2 = dict(hands=['4 ho', '8 ho s', '8 r', '4 ho', '8 ho s', '8 r'], feet=['4 k', '8 r', '8 k', '4 k', '8 r', '8 k'])
OPEN68 = dict(hands=['4 ho', '8 ho s', '8 r', '8. ho', '16 r', '8 s:fl', '8 r'],
              feet=['4 k', '8 r', '8 k', '8. k', '16 k', '8 r', '8 k'])
OPEN72 = dict(hands=['4 ho', '8 ho s', '8 r', '8 ho', '16 s', '16 s', '16 s', '16 s', '16 s', '16 s'],
              feet=['4 k', '8 r', '8 k', '8 k', '8 r', '4 r'])

# ---- bridge, "Grasping to control" (video 73-76) ----
BR73 = groove('cr k', '-', 'hh s', 'hh k', 'hh k', 'hh k', 'hh s', 'hh k')
BR74 = groove('hh', 'hh k', 'hh s', 'hh k', 'hh k', 'hh k', 'hh s', 'hh k')
FLAMS = dict(hands=['8 s:fl', '8 hh'] * 4, feet=['8 r', '8 k'] * 4)
BR76 = dict(hands=['4 s:fl', '4 r', '4 r', '8 s:fl', '8 r'], feet=['2 r', '8 r', '8 k', '8 r', '8 k'])

# ---- guitar solo endings (video 84, 90-92) ----
SOLO84 = dict(hands=['8 r', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '4 cr s'], feet=['8 r', '8 k', '4 r', '8 k', '8 k', '4 r'])
SOLO90 = groove('-', 'hh k', 's', 'cr k', '-', 'hh k', 'hh s', 'hh')
def CRASH2(h='hh'):  # crashes on 1 and 2 (video 91, 99)
    return hats(h, 'cr k', '-', 'cr s', '-', 'H k', 'H k', 's', 'cr k')
F92 = dict(hands=['8 r', '8 ho'] + ['16 s'] * 4 + ['16 t1'] * 4 + ['16 s'] * 4, feet=['8 r', '8 k', '2. r'])

# ---- last chorus ----
F100 = dict(hands=['8 r', '8 hf', '8 hf s', '8 hf s', '8 hf', '8 hf'] + ['16 t3'] * 4,
            feet=['8 r', '8 k', '4 r', '8 k', '8 k', '4 r'])
OPEN105 = dict(hands=['4 cr', '8 ho s', '8 ho', '8 hh', '8 ho', '8 s', '8 cr'],
               feet=['4 k', '8 r', '8 k', '8 r', '8 k', '8 r', '8 k'])
F106 = dict(hands=['8 r', '8 ho', '8 ho s', '8 ho'] + ['16 s'] * 8, feet=['8 r', '8 k', '2. r'])

# ---- outro ----
OUT1 = hats('hf', 'cr k', '-', 'H s', 'H k', 'H', 'H k', 'H s', 'H')
OUT2 = dict(hands=['8 cr', '8 r', '8 hf s', '8 hf', '8 hf', '8 hf', '8 hf s', '8 hf'],
            feet=['8 k', '8 k', '8 r', '8 k', '8 r', '8 k', '4 r'])
OUT_CRASH3 = hats('hf', 'cr k', '-', 'H s', 'H', 'cr k', 'H k', 's', 'cr k')
def OUT_FLAMS(first='hf'):
    return dict(hands=['8 r', '8 ' + first if first else '8 r'] + ['8 s:fl', '8 hf'] * 3, feet=['8 r', '8 k'] * 4)
F114 = dict(hands=['4 r', '8 s', '16 t1', '16 t1', '8 t1', '8 t1', '16 t2', '16 t2', '16 t3', '16 t3'],
            feet=['8 r', '8 k', '2. r'])
END121 = dict(hands=['4 cr', '4 s', '4 cr', '8 s', '8 cr'], feet=['4 k', '4 r', '4 k', '8 r', '8 k'])
END122 = dict(hands=['4 r', '4 ho', '4 ho', '4 ho'], feet=['1 r'])
END123 = dict(hands=['4 cr', '4 s:fl', '4 cr', '8 r', '8 cr'], feet=['4 k', '4 r', '4 k', '8 r', '8 k'])

SECTIONS = [
    ('Pickup',         [PICKUP]),                                                         # 16
    ('Chorus 1',       [PEDAL] * 7 + [PEDAL_OPEN, PEDAL, PEDAL]),                         # 17-26
    ('Band in',        [ENTRY1, ENTRY2, PUSH2(), AFTER(last='hh k')]),           # 27-30
    ('Stop',           [STOP1, STOP, STOP, FILL34]),                                      # 31-34
    ('Verse 2',        [A(), B(), A(), B(), A(), B2(), PUSH(), AFTER(),
                        A(), B(), A(), B(), A(), B2(), PUSH(), F50]),                     # 35-50
    ('Chorus 2',       [A('hf'), B2('hf'), NO_CRASH53, TOM_HATS,
                        PUSH('hf'), AFTER2('hf'), PUSH('hf'), AFTER('hf'),
                        PUSH('hf'), AFTER('hf'), ENTRY1, ENTRY2,
                        PUSH2(), AFTER(last='hh k')]),                                    # 51-64
    ('Open hi-hat',    [OPEN1, OPEN2, OPEN1, OPEN68, OPEN1, OPEN2, OPEN1, OPEN72]),       # 65-72
    ('Bridge',         [BR73, BR74, FLAMS, BR76, PUSH(), AFTER(), PUSH(), AFTER()]),      # 73-80
    ('Guitar solo',    [PUSH(), AFTER2(), PUSH(), SOLO84,
                        PUSH(), AFTER(), PUSH(first='cr k', second='hh'), AFTER(),
                        PUSH(), SOLO90, CRASH2(), F92]),                                  # 81-92
    ('Chorus 3',       [hats('hf', 'cr k', '-', 'H s', 'H', 'H k', 'H k', 'H s', 'H k'),
                        hats('hf', 'H', 'H k', 'H s', 'H k', 'H', 'H k', 'H s', 'H k'),
                        PUSH('hf', 'cr k', 'H'), TOM_HATS,
                        PUSH('hf'), AFTER2('hf'), CRASH2('hf'), F100,
                        PUSH('hf'), AFTER('hf'), ENTRY1, ENTRY2,
                        OPEN105, F106]),                                                  # 93-106
    ('Outro',          [OUT1, OUT2, PUSH('hf'), OUT_FLAMS(),
                        hats('hf', 'cr k', '-', 'H s', 'H', 'H k', 'H k', 'H s', 'H'),
                        OUT1, OUT_CRASH3, F114,
                        OUT1, OUT2, OUT_CRASH3, OUT_FLAMS(None)]),                        # 107-118
    ('Ending',         [PUSH('hf'), AFTER2('hf'), END121, END122, END123]),               # 119-123
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
measures[11]['dynamic'] = 'f'  # band in
assert len(measures) == 123 - FIRST + 1, len(measures)

# Sync: the score cursor's page turns (bar downbeats) were timed from video
# frames at 27 bars from the video's bar 17 to 119. The recording speeds up
# (about 168 BPM at bar 27, 180 at bar 110), so this is the straight line that
# keeps the worst error smallest over the drummed part (video bars 27-119):
# within ±0.35 s there; the hi-hat pedal bars at the start are up to 0.8 s off.
BPM = 175.71
BAR = 240 / BPM
START = 22.03  # video time of our bar 1 (the video's bar 16)
# The recording speeds up (~168 to ~180 BPM), so the sync also lists `points`:
# downbeats timed from the score cursor's page turns, as (video bar, seconds).
# Our bar = video bar - 15.
DOWNBEATS = [(17, 22.589), (21, 28.396), (27, 36.703), (31, 42.443), (35, 48.115), (39, 53.720),
             (43, 59.193), (47, 64.699), (51, 70.070), (55, 75.609), (59, 81.048), (63, 86.386),
             (65, 89.255), (69, 94.628), (73, 100.134), (77, 105.605), (81, 111.044), (85, 116.517),
             (89, 122.089), (93, 127.460), (97, 132.933), (101, 138.238), (105, 143.578), (107, 146.246),
             (111, 151.685), (115, 157.023), (119, 162.363)]
POINTS = [[v - 15, t_] for v, t_ in DOWNBEATS]
t = lambda bar: round(START + (bar - 1) * BAR)
v = lambda video_bar: video_bar - FIRST + 1  # our bar number of a video bar

score = {
    'format': 1,
    'id': 'basket-case-full',
    'title': 'Basket Case · Full Score',
    'difficulty': 4,
    'style': 'Punk Rock',
    'description': ("The whole of Basket Case from where the drums come in: a fast eighth-note groove with the "
                    "snare on 2 and 4 and the kick on the 'and's, crashes pushed onto the 'and' of 4 every other "
                    "bar, a half-open hi-hat in the second half of each chorus, an open hi-hat on every beat for "
                    "\"Am I just paranoid\", flammed snares in the bridge and sixteenth-note snare and tom fills. "
                    "The first chorus is kept on the hi-hat pedal until the band comes in. Practise the Basket "
                    "Case lessons before this one."),
    'focus': ['Whole-song form', "Crash pushes on the 'and' of 4", 'Fast snare and tom fills'],
    'tempo': {'bpm': 175, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Basket Case', 'artist': 'Green Day', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=w8wansKtBzo',
        'map': [
            {'t': t(v(16)), 'section': 'Chorus 1', 'play': 'Open hi-hat pickup, then the hi-hat pedal on every beat'},
            {'t': t(v(27)), 'section': 'Chorus 1', 'play': f'Band in: snare fill and push (bars {v(27)}-{v(30)})'},
            {'t': t(v(31)), 'section': 'Stop', 'play': f'Crash, hi-hat pedal on 2 and 4; snare + floor tom fill (bar {v(34)})'},
            {'t': t(v(35)), 'section': 'Verse 2', 'play': "Eighth hi-hats, kick on the 'and's, crash push every four bars"},
            {'t': t(v(51)), 'section': 'Chorus 2', 'play': 'Half-open hi-hat, pushes every other bar'},
            {'t': t(v(61)), 'section': 'Chorus 2', 'play': f'Snare fill (bars {v(61)}-{v(62)})'},
            {'t': t(v(65)), 'section': 'Open hi-hat', 'play': "Open hi-hat on every beat, kick on the 'and' of 2 and 4"},
            {'t': t(v(73)), 'section': 'Bridge', 'play': f'Flammed snare eighths and a stop (bars {v(75)}-{v(76)})'},
            {'t': t(v(81)), 'section': 'Guitar solo', 'play': f'Pushes; snare + high tom fill (bar {v(92)})'},
            {'t': t(v(93)), 'section': 'Chorus 3', 'play': f'Half-open hi-hat; floor-tom fill (bar {v(100)}), snare fill (bars {v(103)}-{v(104)})'},
            {'t': t(v(107)), 'section': 'Outro', 'play': f'Flams on 2, 3 and 4; tom run (bar {v(114)})'},
            {'t': t(v(119)), 'section': 'Ending', 'play': 'Crash hits, open hi-hats, final push'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'points': POINTS, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's32g-basket-case-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
