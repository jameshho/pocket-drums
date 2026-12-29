#!/usr/bin/env python3.13
"""Full You Belong With Me score, transcribed from the video's scrolling score.

Score source: https://www.youtube.com/watch?v=DPZ2kn-ipgU (written 130 BPM).
The video's bar 1 is a bar of rests (the count-in), so our bar 1 is the
video's bar 2, and our bar n is the video's bar n + 1: 120 bars, to the
final hit. Writes patterns/s44k-you-belong-with-me-full.json; then run
tools/you-belong-with-me-lessons.py for the lessons.

Reading of the video's notation: x above the top line = hi-hat, circled x =
crash, filled triangle = cowbell. Pocket has no cowbell, so the cowbell is
played on the ride bell (`rb`), which sits in the same place in the groove.
Grace note before a snare = flam. The bridge's tom groove uses the high tom
(4th space), the mid tom (4th line) and the floor tom (2nd space).

Each bar is given as 16th-note slots (0-15): {slot: "instruments"} for the
hands and for the feet.

Sync: tools/score-capture.js timed the score cursor's downbeat for video
bars 2-121 (.captures/you-belong-with-me/downbeats.json) and
tools/fit-sync.py fitted them (--first 2): bar 1 at 2.20 s, 130.01 BPM,
rms 0.045 s, max 0.27 s (one cursor reading at video bar 27). `points` are
the measured downbeats every 4 bars, as fit-sync printed them.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

DUR = {16: '1', 12: '2.', 8: '2', 6: '4.', 4: '4', 3: '8.', 2: '8', 1: '16'}


def piece(start, end):
    """Longest written value from slot `start` that fits before `end` and reads cleanly."""
    for c in (16, 12, 8, 6, 4, 3, 2, 1):
        if start + c > end:
            continue
        if c >= 6 and start % 8:
            continue
        if c == 4 and start % 4:
            continue
        if c < 4 and start % 4 + c > 4:
            continue
        return c
    return 1


def voice(onsets):
    out, slots = [], sorted(onsets)
    bounds = ([0] if not slots or slots[0] else []) + slots + [16]
    for a, b in zip(bounds, bounds[1:]):
        tok = onsets.get(a, 'r')
        pos = a
        while pos < b:
            c = piece(pos, b)
            out.append(f'{DUR[c]} {tok}')
            pos += c
            tok = 'r'
    return out


def bar(hands, feet):
    return dict(hands=voice(hands), feet=voice(feet))


def kicks(*slots):
    return {s: 'k' for s in slots}


FOUR = (0, 4, 8, 12)


def hats(first='hh', cym='hh', skip=()):
    """Eighth notes on `cym` with the snare on 2 and 4; `first` on beat 1."""
    h = {s: cym for s in range(0, 16, 2) if s not in skip}
    h[0] = first
    for s in (4, 12):
        h[s] = f'{cym} s' if s in h else 's'
    return h


# ---- groove A (intro, verse 1, choruses): hi-hat eighths, kick on every beat ----
def A(first='hh', extra=(), cym='hh'):
    return bar(hats(first, cym), kicks(*FOUR, *extra))

def Ap(first='hh'):            # A with a kick on the 'and' of 4
    return A(first, (14,))

STOP_V1 = bar({0: 'hh', 2: 'hh'}, kicks(0, 2))                      # video bar 13

# ---- pre-chorus: no hi-hat on the 'and' of 2 and of 4 ----
def pre(extra=()):
    return bar({0: 'hh', 2: 'hh', 4: 'hh s', 8: 'hh', 10: 'hh', 12: 'hh s'}, kicks(*FOUR, *extra))

BREAK = [
    bar({0: 'cr', 4: 'rb', 8: 'rb', 12: 'rb'}, kicks(0, 6, 8)),
    bar({0: 'rb', 4: 'rb', 8: 's:fl', 12: 'cr s'}, kicks(0, 6, 8, 10)),
]

# ---- chorus 1 ending: tom fill, stop, hi-hat + snare pickup ----
TOM_FILL = bar({0: 'hh', 2: 'hh', 4: 'hh s', 6: 'hh', 8: 'hh', 10: 't1', 11: 't1', 12: 't2'}, kicks(0, 4, 8, 14))
HIT = bar({0: 'cr'}, kicks(0))
PICKUP = bar({8: 'hh', 12: 's'}, {})
REST = dict(hands=['1 r'], feet=['1 r'])
TAG = bar({0: 'hh', 2: 'hh', 4: 'hh s', 6: 'hh', 8: 'hh', 12: 'hh s'}, kicks(0, 4, 8, 10, 14))

# ---- groove B (verse 2): kick on 1 and 3 only ----
def B(extra=()):
    return bar(hats(), kicks(0, 8, *extra))

B_BREAK = bar({0: 'hh', 2: 'hh', 4: 'hh s', 6: 'hh s', 10: 'hh s'}, kicks(0, 2, 8, 12))   # video bar 55

# ---- pre-chorus 2: no hi-hat on the 'and' of 3 ----
def pre2(first='hh', k=(0, 8), skip=(10,)):
    h = hats(first, skip=skip)
    return bar(h, kicks(*k))

BREAK2 = bar({0: 'cr', 4: 'rb', 8: 'rb', 12: 'rb', 14: 'hh s'}, kicks(*FOUR))
SNARE_FILL = bar({2: 'hh s', 5: 's', 6: 's', 7: 's', 8: 's', 10: 's', 12: 's', 13: 's', 14: 's', 15: 's'},
                 kicks(0, 4, 8, 12))                                                     # video bar 63
HITS = bar({0: 'hh', 2: 'hh', 4: 'hh s', 6: 'hh', 8: 'hh', 10: 'cr s', 12: 'cr s'}, kicks(0, 4, 6, 8, 12))
SYNC_A = bar(hats(), kicks(0, 6, 10, 12))                                                # video bar 78
FILL_79 = bar({0: 'hh s', 2: 'hh', 4: 'hh', 6: 'hh s', 8: 'hh', 10: 's', 11: 's', 12: 's', 14: 's', 15: 's'},
              kicks(2, 4, 8, 12))

# ---- chorus, second half: cowbell (ride bell) eighths ----
def bell(first='rb', extra=()):
    return A(first, extra, cym='rb')

INTO_BRIDGE = bar({0: 'cr', 4: 'cr s', 8: 't3', 10: 't3', 12: 'cr s'}, kicks(0, 8))      # video bar 87

# ---- bridge: flam on 2, high-tom sixteenths, mid tom, floor tom ----
def bridge(crash=False, end=None):
    h = {0: 'cr'} if crash else {}
    h |= {4: 's:fl', 6: 't1', 7: 't1', 8: 't2', 10: 't3', 12: 's', 14: 't3'}
    f = kicks(0, 4, 8, 12)
    if end == 'hits':      # crash + snare on the 'and' of 3 and on 4
        h |= {10: 'cr s', 12: 'cr s'}
        h.pop(14)
    elif end == 'push':    # snare, snare, floor tom, crash on the 'and' of 4
        h |= {8: 's', 10: 's', 12: 't3', 14: 'cr'}
        f = kicks(0, 4, 14)
    return bar(h, f)

BUILD = [
    bell('cr'),
    bar({0: 'rb', 2: 'rb', 4: 'rb s', 6: 'rb', 8: 'rb', 9: 's', 10: 's', 11: 's',
         12: 's', 13: 's', 14: 's', 15: 's'}, kicks(0, 4, 8, 12)),
]
FILL_112 = bar({0: 'hh s', 2: 'hh', 4: 'hh', 6: 'hh s', 8: 'cr', 10: 's', 11: 's', 12: 'cr', 14: 's', 15: 's'},
               kicks(2, 4, 8, 12))
PUSH_119 = bar(hats(cym='rb') | {4: 'rb s', 10: 'rb s', 12: 'rb'}, kicks(0, 6, 12))
ENDING = [
    bar({0: 'cr s', 10: 'cr s'}, kicks(4, 8, 12)),
    bar({0: 's t3', 2: 's t3', 4: 'cr'}, kicks(4)),
]

SECTIONS = [
    ('Intro', [Ap(), A(), Ap(), A()]),
    ('Verse 1', [A(), Ap(), A(), Ap(), A(), Ap(), A(), STOP_V1]),
    ('Verse 1 (second half)', [A(), Ap(), A(), Ap(), A(), Ap(), A(), Ap()]),
    ('Pre-chorus', [pre(), pre((14,)), pre(), pre((10, 14)), pre((14,)), pre((14,))]),
    ('Break', BREAK),
    ('Chorus 1', [A('cr'), A(), A(), A(), A(), TOM_FILL, HIT, PICKUP, Ap(),
                  bar({0: 'hh', 2: 'hh', 4: 'hh s', 6: 'hh', 8: 'hh', 12: 'hh s'}, kicks(0, 4, 8, 10, 14))]),
    ('Verse 2', [B(), B(), B(), B((14,)), B(), B(), B(), B((14,)), B(), B(), B(), B((14,)),
                 B(), B(), B(), B_BREAK]),
    ('Pre-chorus 2', [pre2('cr'), pre2(k=(0, 6, 8)), pre2(), pre2(k=(0, 2, 8)), pre2(), pre2(k=(0, 6, 8), skip=(14,)),
                      BREAK2, SNARE_FILL]),
    ('Chorus 2', [A('cr'), A(), A(), A(), A(), A(), A(), HITS, A('cr'), A(), A(), A(), A(), A(), SYNC_A, FILL_79]),
    ('Chorus 2 (cowbell)', [bell('cr'), bell(extra=(14,)), bell(), bell(extra=(14,)),
                            bell(), bell(extra=(10,)), bell(), INTO_BRIDGE]),
    ('Bridge', [bridge(True), bridge(), bridge(), bridge(end='hits'), bridge(True), bridge(), bridge(end='push')]),
    ('Stop', [HIT, REST]),
    ('Bridge (groove)', [A(), Ap(), A(), A()]),
    ('Stop', [HIT, REST]),
    ('Build', BUILD),
    ('Last chorus', [A('cr'), A(), A(), A(), A('cr'), A(), bar(hats(), kicks(0, 4, 6, 10, 12)), FILL_112]),
    ('Last chorus (cowbell)', [bell('cr'), bell(), bell(), bell(extra=(10,)), bell('cr'), bell(), PUSH_119]),
    ('Ending', ENDING),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
measures[28]['dynamic'] = 'f'
assert len(measures) == 120, len(measures)

START, BPM = 2.20, 130.01
POINTS = [[1, 2.138], [5, 9.544], [9, 17.025], [13, 24.3], [17, 31.772], [21, 39.178], [25, 46.519],
          [29, 53.887], [33, 61.369], [37, 68.709], [41, 75.984], [45, 83.419], [49, 90.825], [53, 98.166],
          [57, 105.581], [61, 112.922], [65, 120.356], [69, 127.697], [73, 135.103], [77, 142.509],
          [81, 149.887], [85, 157.228], [89, 164.634], [93, 172.041], [97, 179.447], [101, 186.825],
          [105, 194.166], [109, 201.572], [113, 208.978], [117, 216.291], [120, 221.709]]


def at(n):
    return round(START + (n - 1) * 240 / BPM)


PLAY = {
    'Intro': "Hi-hat eighths, kick on every beat, snare 2 & 4; kick on the 'and' of 4 every other bar",
    'Verse 1': 'As the intro; bar 8 stops after the kick on 1 and its \'and\'',
    'Verse 1 (second half)': 'As the intro',
    'Pre-chorus': "Hi-hat leaves out the 'and' of 2 and of 4; kick pushes on the 'and' of 4",
    'Break': 'Crash, cowbell (ride bell) quarters, flam on 3, crash + snare on 4',
    'Chorus 1': "Crash on 1, groove A; high-tom fill, crash stop, hi-hat + snare pickup",
    'Verse 2': "Kick on 1 and 3 only; kick on the 'and' of 4 every 4th bar",
    'Pre-chorus 2': "No hi-hat on the 'and' of 3; cowbell break, snare sixteenth fill",
    'Chorus 2': 'Groove A; crash + snare hits (bar 8), snare fill (bar 16)',
    'Chorus 2 (cowbell)': 'Cowbell (ride bell) eighths over groove A; crash + floor tom into the bridge',
    'Bridge': 'Flam on 2, two high-tom sixteenths, mid tom, floor tom; crash + snare hits',
    'Stop': 'Crash + kick on 1, then a bar and three beats of rest',
    'Bridge (groove)': 'Groove A',
    'Build': 'Cowbell eighths, then snare sixteenths into the last chorus',
    'Last chorus': 'Groove A; snare and crash fill (bar 8)',
    'Last chorus (cowbell)': 'Cowbell eighths over groove A; syncopated push into the ending',
    'Ending': 'Crash + snare hits, then the last crash',
}
song_map, n = [], 1
for label, bars in SECTIONS:
    song_map.append({'t': at(n), 'section': label, 'play': PLAY[label]})
    n += len(bars)

score = {
    'format': 1,
    'id': 'you-belong-with-me-full',
    'title': 'You Belong With Me · Full Score',
    'difficulty': 4,
    'style': 'Pop',
    'description': ("The whole of You Belong With Me, start to finish: the bright hi-hat groove with a kick on "
                    "every beat, the pre-chorus that drops hi-hats, the cowbell breaks, the verse 2 groove with "
                    "the kick on 1 and 3, crash stops and a hi-hat pickup, snare fills into each chorus, the "
                    "flam-and-tom bridge, two full-band stops and the cowbell last chorus. The cowbell is "
                    "played on the ride bell. Practise the You Belong With Me lessons before this one."),
    'focus': ['Whole-song form', 'Stops and pickups', 'Flam and tom bridge groove'],
    'tempo': {'bpm': 130, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'You Belong With Me', 'artist': 'Taylor Swift', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=DPZ2kn-ipgU',
        'map': song_map,
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True, 'points': POINTS},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's44k-you-belong-with-me-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
