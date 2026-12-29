#!/usr/bin/env python3.13
"""Full I Don't Want to Miss a Thing (Aerosmith) score, transcribed from the video's score.

Source: https://www.youtube.com/watch?v=pLOGfxfeazg (about 60.5 BPM). The video's
bars 1-14 are the piano and strings with the drums resting; the drums come in on
two open hi-hats at the video's bar 15, then a snare fill into the first chorus.
The score starts there: our bar 1 is the video's bar 15, and the video's last bar
(71, under "Fade out") is our bar 57. The video's bar 39 (our 25) is a 2/4 bar.
The video's last six bars carry a repeat sign for the fade; the recording fades
before the repeat, so it is played once here.
Writes patterns/s61f-i-dont-want-to-miss-a-thing-full.json; then run
tools/i-dont-want-to-miss-a-thing-lessons.py for the lessons.

Reading of the video's notation: x above the top line = hi-hat, "o" over it =
open hi-hat (and the bridge is marked "HH open"), circled x on a ledger line =
crash, third space = snare, bottom space = kick, top space = high tom, fourth
line = mid tom, second space = floor tom. The section names come from the lyrics
the video prints under the staff.

    python3.13 tools/i-dont-want-to-miss-a-thing.py && node tools/validate-patterns.mjs
"""
import bisect, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 15  # video bar of our bar 1

K2 = {0, 4}            # kick on 1 and 3
K3 = {0, 3, 4}         # 1, the 'and' of 2, 3
K4 = {0, 3, 4, 7}      # 1, the 'and' of 2, 3, the 'and' of 4
KX = {0, 4, 5, 7}      # 1, 3, the 'and' of 3, the 'and' of 4


def G(kicks=K3, c1='hh', cym='hh', crash=(), **extra):
    """Eighth-note groove, snare on 2 and 4. c1: cymbal on 1; cym: the other
    eighths; crash: eighth positions (0-7) with a crash instead."""
    c = [c1] + [cym] * 7
    for i in crash:
        c[i] = 'cr'
    hands = [f'8 {c[i]}' + (' s' if i in (2, 6) else '') for i in range(8)]
    feet = []
    for beat in range(4):
        pair = [('8 k' if 2 * beat + j in kicks else '8 r') for j in (0, 1)]
        feet += ['4 r'] if pair == ['8 r', '8 r'] else pair
    return dict(hands=hands, feet=feet, **extra)


# our bar 1: two open hi-hats over the end of the verse
PICKUP = dict(hands=['4 r', '4 ho', '4 r', '4 ho'], feet=['1 r'])
# snare and kick eighths, then snare eighths and sixteenths into the chorus
FILL_IN = dict(hands=['8 s', '8 r', '8 s', '8 r', '8 s', '8 s', '16 s', '16 s', '16 s', '16 s'],
               feet=['8 r', '8 k', '8 r', '8 k', '2 r'])
# the end of chorus 1: crash + kick, then three beats' rest
STOP = dict(hands=['4 cr', '4 r', '2 r'], feet=['4 k', '4 r', '2 r'])
# end of the pre-chorus: the hi-hat opens on 2, sixteenths on 4 with one high tom
FILL_PRE = dict(hands=['8 hh', '8 hh', '8 ho s', '8 ho', '8 ho', '8 ho s', '16 s', '16 s', '16 t1', '16 s'],
                feet=['8 k', '8 r', '8 r', '8 k', '8 k', '8 r', '4 r'])
# the 2/4 bar: crash + kick, two snares, then down the toms
TWO_FOUR = dict(hands=['8 cr', '16 s', '16 s', '16 t1', '16 t1', '16 t2', '16 t2'],
                feet=['8 k', '8 r', '4 r'], timeSignature='2/4')
# end of the bridge's first half: snare eighths on 3, sixteenths down the toms on 4
FILL_BRIDGE = dict(hands=['8 ho', '8 ho', '8 ho s', '8 ho', '8 s', '8 s', '16 s', '16 t1', '8 t2'],
                   feet=['8 k', '8 r', '4 r', '2 r'])
# every eighth: kick + floor tom, with the high tom (snare on 2 and 4) on top
UNISON = dict(hands=[('8 s t3' if i in (2, 6) else '8 t1 t3') for i in range(8)], feet=['8 k'] * 8)
# into the last chorus: snare sixteenths, down the toms, then snare + floor tom against the kick
FILL_LAST = dict(hands=['16 s'] * 4 + ['16 s', '16 t1', '16 t2', '16 r']
                 + ['16 s t3', '16 r', '16 r', '16 s t3'] + ['16 r', '16 r', '16 s t3', '16 r'],
                 feet=['4 r', '8. r', '16 k', '16 r', '16 k', '16 k', '16 r', '16 k', '16 k', '16 r', '16 k'])
# outro: crash + snare on 2, sixteenth snare and crash + kick on 4, then a rest
PUSH = dict(hands=['8 hh', '8 hh', '8 cr s', '8 hh', '8 hh', '8 hh', '16 s', '16 cr', '8 r'],
            feet=['8 k', '8 r', '8 r', '8 k', '8 k', '8 r', '16 r', '16 k', '8 r'])

SECTIONS = [
    ('Intro', [PICKUP, FILL_IN]),                                            # video 15-16
    ('Chorus 1', [G(c1='cr'), G(c1='cr'), G(K4, c1='cr'), G(c1='cr'),
                  G(), G(K4, c1='cr'), G(), STOP]),                          # 17-24
    ('Verse 2', [G(c1='cr'), G(), G(), G()]),                                # 25-28
    ('Pre-chorus', [G(), G(), G(), FILL_PRE]),                               # 29-32
    ('Chorus 2', [G(c1='cr'), G(), G(c1='cr'), G(), G(K2), G(K2), TWO_FOUR]),  # 33-39
    ('Bridge', [G(c1='cr', cym='ho', timeSignature='4/4'), G(c1='ho', cym='ho'),
                G(c1='cr', cym='ho'), FILL_BRIDGE,
                G(K2, c1='cr'), G(K2), G(K2), UNISON]),                      # 40-47
    ('Fill', [FILL_LAST]),                                                   # 48
    ('Chorus 3', [G(c1='cr'), G(), G(c1='cr'), G(c1='cr', crash=(4,)),
                  G(), G(KX, c1='cr', crash=(6, 7))]),                       # 49-54
    ('Outro', [G(c1='cr', crash=(2, 6)), G(crash=(2, 6)), PUSH,
               G(c1='cr', crash=(2, 6)), G(K4, crash=(2, 6)), G(crash=(2, 6)),
               G(crash=(2, 6)), G(), G(),
               G(c1='cr', crash=(4,)), G(), G(KX, c1='cr', crash=(6, 7)),
               G(c1='cr', crash=(2, 6)), G(crash=(2, 6)), PUSH,
               G(c1='cr', crash=(4,)), G()]),                                # 55-71
]
DYNAMIC = {'Intro': 'mp', 'Chorus 1': 'f', 'Verse 2': 'mf', 'Pre-chorus': 'mf', 'Chorus 2': 'f',
           'Bridge': 'mf', 'Fill': 'f', 'Chorus 3': 'f', 'Outro': 'f'}

measures, starts = [], []
for label, bars in SECTIONS:
    starts.append((len(measures) + 1, label))
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
            b['dynamic'] = DYNAMIC[label]
        measures.append(b)
assert len(measures) == 57, len(measures)
short = {n + 1 for n, m in enumerate(measures) if m.get('timeSignature') == '2/4'}
assert short == {25}, short

# Downbeats timed from the video's score cursor (tools/score-capture.js, sc.timeDownbeats();
# .captures/i-dont-want-to-miss-a-thing/downbeats.json, git-ignored), by video bar. A
# straight line fits each side of the 2/4 bar to 0.15 s (60.5 BPM both sides), so the
# points are one every four bars plus both ends of the 2/4 bar.
DOWNBEATS = {15: 63.525, 19: 79.322, 23: 95.222, 27: 111.122, 31: 126.956, 35: 142.791,
             39: 158.691, 40: 160.688, 44: 176.625, 48: 192.422, 52: 208.322, 56: 224.325,
             60: 239.991, 64: 255.853, 68: 271.819, 69: 275.719}
POINTS = [[v - FIRST + 1, t] for v, t in sorted(DOWNBEATS.items())]
START, BPM = 63.51, 60.5


def at(n):
    """Time of our bar n, interpolated between the points (by bar, close enough for the map)."""
    xs = [b for b, _ in POINTS]
    i = max(1, min(len(POINTS) - 1, bisect.bisect_right(xs, n)))
    (b0, t0), (b1, t1) = POINTS[i - 1], POINTS[i]
    return round(t0 + (n - b0) * (t1 - t0) / (b1 - b0))


PLAY = {
    'Intro': 'Open hi-hat on 2 and 4, then a snare and kick fill',
    'Chorus 1': "Crash on 1, hi-hat eighths, kick 1, the 'and' of 2 and 3, snare 2 & 4; stop on bar 10",
    'Verse 2': 'The same groove, a little quieter',
    'Pre-chorus': 'The groove; the hi-hat opens and a sixteenth fill on 4 (bar 18)',
    'Chorus 2': 'Crash on 1; kick on 1 and 3 only from bar 23; a 2/4 bar of snare and toms (bar 25)',
    'Bridge': 'Open hi-hat eighths, a fill (bar 29); kick on 1 and 3; kick and floor tom on every eighth (bar 33)',
    'Fill': 'Snare sixteenths down the toms, then snare + floor tom against the kick',
    'Chorus 3': "Crash on 1; crashes on 4 and its 'and' (bar 40)",
    'Outro': 'Crash with the snare on 2 and 4; a crash + kick push on the \'e\' of 4 (bars 43 and 55); fades out',
}

score = {
    'format': 1,
    'id': 'i-dont-want-to-miss-a-thing-full',
    'title': "I Don't Want to Miss a Thing · Full Score",
    'difficulty': 3,
    'style': 'Rock',
    'description': ("The whole of I Don't Want to Miss a Thing, from the drums' entry to the fade: a slow "
                    "rock ballad at about 60, hi-hat eighths with the kick on 1, the 'and' of 2 and 3 and "
                    "the snare on 2 and 4. At this tempo every eighth is long, so keep them even. The fills "
                    "use sixteenths around the toms, chorus 2 ends with a 2/4 bar, the bridge plays kick and "
                    "floor tom together on every eighth, and the outro moves the crash onto the snare on 2 "
                    "and 4. Practise the I Don't Want to Miss a Thing lessons before this one."),
    'focus': ['Even eighths at a slow tempo', 'Sixteenth fills around the toms', 'The 2/4 bar', 'Whole-song form'],
    'tempo': {'bpm': 60, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': "I Don't Want to Miss a Thing", 'artist': 'Aerosmith', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=pLOGfxfeazg',
        'map': [{'t': at(n), 'section': s, 'play': PLAY[s]} for n, s in starts],
        'sync': {'start': START, 'bpm': BPM, 'points': POINTS, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's61f-i-dont-want-to-miss-a-thing-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print('wrote', out.relative_to(ROOT), len(measures), 'bars')
