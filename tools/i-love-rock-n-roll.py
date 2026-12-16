#!/usr/bin/env python3
"""Builds patterns/s60g-i-love-rock-n-roll-full.json, I Love Rock 'N Roll by Joan Jett &
the Blackhearts, from the score video.

Source: https://www.youtube.com/watch?v=jhzMWzBaeYw (73 video bars once the repeats
are played out, a drum cover over the recording with a scrolling score strip and a
cursor). The drums come in on the video's bar 1 with two beats of snare sixteenths,
so our bar = video bar. The video writes the verse-chorus once between repeat signs
(bars 8-24) and the last chorus once more (bars 57-64); the cursor plays them out,
and so does this score.

The song drops beats with the band: the intro's bar 5, every chorus's bar 4 and the
last chorus's bar 8 are 3/4, and the 6th bar of every verse is 2/4. The last bar is a
3/4 bar with one hit.

Reading of the video's notation: x on the top line = closed hi-hat, x with an "o"
above = open hi-hat, x with a line through it above the staff = crash, a small note
before a snare = flam.

The band drifts between about 90 and 98 BPM (the breakdown is the slowest), so the
sync lists `points`, downbeats timed from the score cursor about every four bars.
tools/fit-sync.py fits bars of four beats, so the straight line here was fitted over
beats instead (the 3/4 and 2/4 bars counted as 3 and 2): max residual 0.62 s. The app
interpolates between the points by ticks, so the short bars come out right: every timed
downbeat is within 0.28 s (rms 0.08 s), except video bar 52, which the cursor reached
1.3 s late at a page turn and which is left out.

    python3 tools/i-love-rock-n-roll.py && node tools/validate-patterns.mjs
"""
import bisect, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bar(hands, feet, **kw):
    return {'hands': hands, 'feet': feet, **kw}


K = ['8 k', '8 k', '4 r', '8 k', '8 k', '4 r']        # kick on 1, its 'and', 3 and its 'and'
K3 = ['8 k', '8 k', '4 r', '8 k', '8 k']               # the same in 3/4
K2 = ['8 k', '8 k', '4 r']                             # the same in 2/4

# Intro: two beats of snare sixteenths, then the groove with no hi-hat.
PICKUP = bar(['2 r'] + ['16 s'] * 8, ['1 r'])
NOHAT = bar(['4 r', '4 s', '4 r', '4 s'], K)
NOHAT3 = bar(['4 r', '4 s', '4 r'], K3, timeSignature='3/4')

# The groove: hi-hat quarters, kick on 1, 3 and their 'and', snare on 2 and 4.
G = bar(['4 hh', '4 hh s', '4 hh', '4 hh s'], K)
G4 = bar(['4 hh', '4 hh s', '4 hh', '4 hh s'], K, timeSignature='4/4')   # after a short bar
G3 = bar(['4 hh', '4 hh s', '4 hh'], K3, timeSignature='3/4')
G2 = bar(['4 hh', '4 hh s'], K2, timeSignature='2/4')
CH = bar(['4 cr', '4 hh s', '4 hh', '4 hh s'], K)                         # chorus: crash on 1

# The fill into each chorus: snare on 1 and 2, eighths on 3, two sixteenths and an
# eighth on 4, over kicks on every eighth to beat 4.
FILL = bar(['4 s', '4 s', '8 s', '8 s', '16 s', '16 s', '8 s'], ['8 k'] * 6 + ['4 r'])

# The end of verse 3: open hi-hat with the snare on 4.
OPEN = bar(['4 hh', '4 hh s', '8 hh', '8 hh', '4 ho s'], K)

# Breakdown (the hand-clap section): no cymbals, flams on 2 and 4 over the kicks; the
# last bar ends with two sixteenths and an eighth on the snare.
FLAMS = bar(['4 r', '4 s:fl', '4 r', '4 s:fl'], K)
FLAMS_FILL = bar(['4 r', '4 s:fl', '4 r', '16 s', '16 s', '8 s'], K)

END = bar(['4 cr', '4 r', '4 r'], ['4 k', '2 r'], timeSignature='3/4')    # one hit

CH4 = {**CH, 'timeSignature': '4/4'}                                      # after a 3/4 bar
CHORUS = [CH, G, G, G3, G4, G]                 # bar 4 is 3/4
CHORUS_LAST = [CH, G, G, G3, G4, G, G, G3]     # bars 4 and 8 are 3/4


def verse(n):
    """n bars of groove; the 6th is 2/4."""
    return [G, G, G, G, G, G2, G4, G, G, G][:n]


SECTIONS = [
    ('Intro', [PICKUP, NOHAT, NOHAT, NOHAT, NOHAT3, G4, G]),
    ('Verse 1', verse(10)),
    ('Fill', [FILL]),
    ('Chorus 1', CHORUS),
    ('Verse 2', verse(10)),
    ('Fill', [FILL]),
    ('Chorus 2', CHORUS),
    ('Guitar solo', [G] * 4),
    ('Verse 3', [G, G2, G4, G, G, G, OPEN]),
    ('Breakdown', [FLAMS, FLAMS, FLAMS, FLAMS_FILL]),
    ('Chorus 3', CHORUS_LAST),
    ('Last chorus', [CH4, *CHORUS_LAST[1:]]),
    ('Ending', [END]),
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
measures[0]['dynamic'] = 'f'
assert len(measures) == 73, len(measures)
# the short bars, as the video writes them
short = {n + 1: m['timeSignature'] for n, m in enumerate(measures) if m.get('timeSignature') in ('3/4', '2/4')}
assert short == {5: '3/4', 13: '2/4', 22: '3/4', 30: '2/4', 39: '3/4', 47: '2/4', 60: '3/4',
                 64: '3/4', 68: '3/4', 72: '3/4', 73: '3/4'}, short

# Straight line over beats (see the docstring) and the cursor downbeats every four bars
# (.captures/i-love-rock-n-roll/downbeats.json).
START, BPM = 18.744, 94.48
POINTS = [[2, 21.834], [9, 38.4], [13, 48.403], [17, 57.3], [21, 67.538], [25, 76.8],
          [29, 86.934], [33, 96.038], [37, 106.5], [41, 116.072], [45, 126.206], [49, 134.803],
          [53, 145.275], [57, 155.906], [61, 165.075], [65, 174.272], [69, 183.872], [73, 192.938]]


def at(n):
    """Time of bar n, interpolated between the points (by bar, close enough for the map)."""
    xs = [b for b, _ in POINTS]
    i = max(1, min(len(POINTS) - 1, bisect.bisect_right(xs, n)))
    (b0, t0), (b1, t1) = POINTS[i - 1], POINTS[i]
    return round(t0 + (n - b0) * (t1 - t0) / (b1 - b0))


MAP = [
    (1, 'Intro', 'Snare sixteenths on 3 and 4, then kicks and snare with no hi-hat; a 3/4 bar (bar 5); hi-hat quarters from bar 6'),
    (8, 'Verse 1', 'Hi-hat quarters, kick on 1, 3 and their \'and\', snare on 2 and 4; a 2/4 bar (bar 13)'),
    (18, 'Fill', 'Snare quarters, eighths and sixteenths over kick eighths'),
    (19, 'Chorus 1', 'Crash on 1, the groove; a 3/4 bar (bar 22)'),
    (25, 'Verse 2', 'As verse 1; a 2/4 bar (bar 30)'),
    (35, 'Fill', 'As before'),
    (36, 'Chorus 2', 'Crash on 1, the groove; a 3/4 bar (bar 39)'),
    (42, 'Guitar solo', 'The groove'),
    (46, 'Verse 3', 'A 2/4 bar (bar 47); open hi-hat on 4 (bar 52)'),
    (53, 'Breakdown', 'No cymbals: flams on 2 and 4 over the kicks; snare sixteenths on 4 (bar 56)'),
    (57, 'Chorus 3', 'Crash on 1; 3/4 bars (bars 60 and 64)'),
    (65, 'Last chorus', 'As chorus 3; 3/4 bars (bars 68 and 72)'),
    (73, 'Ending', 'Crash and kick on 1'),
]

score = {
    'format': 1,
    'id': 'i-love-rock-n-roll-full',
    'title': "I Love Rock 'N Roll · Full Score",
    'difficulty': 2,
    'style': 'Rock',
    'description': ("The whole of I Love Rock 'N Roll, from the snare pickup to the last crash: a quarter-note "
                    "hi-hat over two kicks on 1 and two on 3, snare on 2 and 4, at about 95. The band drops "
                    "beats, so a 2/4 bar turns up in every verse and a 3/4 bar in every chorus; count them. "
                    "A snare fill leads into each chorus, and the breakdown leaves out the cymbals for flams on "
                    "2 and 4. Practise the I Love Rock 'N Roll lessons before this one."),
    'focus': ['Two kicks on 1 and 3', 'Counting the 2/4 and 3/4 bars', 'Whole-song form'],
    'tempo': {'bpm': 95, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': "I Love Rock 'N Roll", 'artist': 'Joan Jett & the Blackhearts', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=jhzMWzBaeYw',
        'map': [{'t': at(n), 'section': s, 'play': p} for n, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'points': POINTS, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's60g-i-love-rock-n-roll-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars', starts)
