#!/usr/bin/env python3
"""Full Hysteria score, transcribed from the video's scrolling score.

Score source: https://www.youtube.com/watch?v=Ngpri-GPGOI (written 93.3 BPM, 83 bars:
the drums play from the video's first bar to its "Fine").
Writes patterns/s38e-hysteria-full.json; then run tools/hysteria-lessons.py
for the four lessons.

Reading of the video's notation: x on the top line = ride, x just above it =
hi-hat (circled "o" above = open), slashed x above the staff = crash, x below
the staff = hi-hat pedal, grace note slurred to a snare = flam. The chorus
pairs the ride with an open hi-hat on the offbeats. Two bars are written in
the video as one-bar repeat signs (bars 26 and 66 here); they are written out.

Each bar is given as 16th-note slots (0-15): {slot: "instruments"} for the
hands and for the feet. The rhythm of every bar was checked against the
video's score cursor, which steps to each note in time.

Sync: the score video can't be embedded, so Play with song uses the official
music video (https://www.youtube.com/watch?v=3dm_5qWWDV8, the same studio
recording). In the score video, the cursor's jump to the first note of each
page (bars 1, 5, ... 81, 21 downbeats, timed from video frames by bisection)
fits a straight line: bar 1 at 10.558 s, 2.57438 s a bar (93.226 BPM), largest
residual 0.045 s. The two videos' audio was then lined up by cross-correlating
their bass and cymbal onset envelopes in three 20 s windows (score video at
20, 100 and 190 s): the official video is 2.34, 2.39 and 2.43 s later, a
steady 0.05% speed difference. Mapping the score video's fit through that line
gives bar 1 at 12.888 s and 2.57574 s a bar (93.177 BPM) in the official video.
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


def kicks(*slots, tok='k'):
    return {s: tok for s in slots}


FOUR = kicks(0, 4, 8, 12)
VERSE_K = kicks(0, 2, 5, 8, 10, 13)     # 1, 'and' of 1, 'e' of 2, 3, 'and' of 3, 'e' of 4
CHORUS_K = kicks(0, 3, 7, 11, 13)       # 1, 'a' of 1, 'a' of 2, 'a' of 3, 'e' of 4
FILL_K = kicks(1, 2, 4, 5, 7, 8, 10, 11, 13)

# ---- intro: mid + floor tom + kick on 1, flams on 2 and 4, hi-hat pedal eighths ----
PEDAL = {s: 'hp' for s in range(0, 16, 2)} | {0: 'k hp'}

def intro(roll=False):
    hands = {0: 't2 t3', 4: 's:fl'} | ({12: 's', 13: 's', 14: 's', 15: 's'} if roll else {12: 's:fl'})
    return bar(hands, PEDAL)

# ---- riff groove: ride eighths, open hi-hat on every 'and', snare 2 & 4, kick on every beat ----
def riff(first='rd', end=None):
    hands = {0: first, 2: 'rd ho', 4: 'rd s', 6: 'rd ho', 8: 'rd', 10: 'rd ho', 12: 'rd s', 14: 'rd ho'}
    feet = dict(FOUR)
    if end == 'roll':      # four sixteenths on the snare on beat 4
        hands.update({12: 's', 13: 's', 14: 's', 15: 's'})
    elif end == 'flam':    # bar 32: snare on the 'and' and 'a' of 3 and on 4, flam on the 'and' of 4
        hands = {0: 'rd', 2: 'rd ho', 4: 'rd s', 6: 'rd ho', 8: 'rd', 10: 's', 11: 's', 12: 's', 14: 's:fl'}
        feet = kicks(0, 4, 8, 13)
    return bar(hands, feet)

# ---- verse (A): hi-hat, closed on the beats and open on the 'ands' ----
def verse(first='hh', hat_on_snare=False, roll=False):
    s = 'hh s' if hat_on_snare else 's'
    hands = {0: first, 2: 'ho', 4: s, 6: 'ho', 8: 'hh', 10: 'ho', 12: s, 14: 'ho'}
    feet = dict(VERSE_K)
    if roll:               # bar 16: four sixteenths on the snare on beat 4, no kick there
        hands = {k: v for k, v in hands.items() if k < 12} | {12: 's', 13: 's', 14: 's', 15: 's'}
        del feet[13]
    return bar(hands, feet)

VERSE_FILL = bar({0: 's:fl', 3: 't1 t3', 6: 's:fl', 9: 't1 t3', 12: 's:fl', 14: 't1 t3'}, FILL_K)

# ---- chorus (B): crash on 1, ride, open hi-hat on the 'a' of 2, snare 2, 'e' of 3 and 4 ----
def chorus(end=None, feet=CHORUS_K):
    hands = {0: 'cr', 2: 'rd', 4: 'rd s', 6: 'rd', 7: 'ho', 9: 's', 10: 'rd', 12: 'rd s', 14: 'rd'}
    if end == 'toms':      # high + floor tom on 4, crash + snare on the 'and'
        hands.update({12: 't1 t3', 14: 'cr s'})
    return bar(hands, feet)

CHORUS_LINEAR = bar({0: 'cr s', 2: 'cr', 3: 's', 4: 'cr', 6: 'cr s', 8: 'cr', 9: 's', 10: 'cr',
                     12: 's:fl', 14: 's:fl'}, FILL_K)                       # bar 28

def chorus_build(start='snare'):
    """Bars 48 and 76 (start='snare') and bar 68 (start='crash'): snare sixteenths into the next part."""
    run = {6: 's', 7: 's', 8: 's', 9: 's', 10: 's'}
    if start == 'snare':
        return bar({0: 's', 1: 'cr', 4: 'cr s'} | run | {12: 'cr s'}, kicks(1, 3, 11))
    return bar({0: 'cr', 2: 'rd', 4: 'cr s'} | run | {12: 't1 t3', 14: 'cr s'}, kicks(0, 3, 11, 13))

# ---- interlude and outro: crash eighths, snare 2 & 4 ----
CRASH8 = {s: 'cr' for s in range(0, 16, 2)} | {4: 'cr s', 12: 'cr s'}

def crash_bar(feet=FOUR, extra=None):
    return bar(CRASH8 | (extra or {}), feet)

INTERLUDE_FILL = bar({0: 'cr', 2: 'cr', 4: 'cr s', 6: 'cr', 8: 's:fl', 11: 't1 t3', 14: 's:fl'},
                     kicks(0, 2, 5, 9, 10, 12, 13))                         # bar 52
SOLO_FILL = bar({0: 's:fl', 3: 's:fl', 6: 's:fl', 9: 's:fl', 12: 't1 t3', 14: 's:fl'}, FILL_K)  # bar 60

ENDING = [
    bar(CRASH8, kicks(*range(0, 16, 2))),                                   # kick on every eighth
    bar({s: 's t3' for s in (1, 2, 4, 5, 7, 9, 10, 12, 13, 15)}, kicks(0, 3, 6, 8, 11, 14)),
    dict(hands=['4 cr', '4 r', '2 r'], feet=['4 k', '4 r', '2 r']),
]

def chorus8(b4='toms', b8=None):
    """Eight chorus bars: three, the tom ending, three more, then bar 8 (given)."""
    return [chorus(), chorus(), chorus(), chorus('toms'), chorus(), chorus(), b4, b8]

SECTIONS = [
    ('Intro', [intro(), intro(), intro(), intro(roll=True)]),
    ('Intro riff', [riff('cr'), riff(), riff(), riff(end='roll'), riff('cr'), riff(), riff(), riff(end='roll')]),
    ('Verse 1', [verse('cr'), verse(), verse(), verse(roll=True),
                 verse('cr', True), verse(hat_on_snare=True), verse(hat_on_snare=True), VERSE_FILL]),
    ('Chorus', chorus8(chorus(feet=kicks(0, 3, 7, 11, 14, 15)), CHORUS_LINEAR)),
    ('Interlude', [riff('cr'), riff(), riff(), riff(end='flam')]),
    ('Verse 2', [verse('cr'), verse(), verse(), verse(roll=True),
                 verse('cr', True), verse(hat_on_snare=True), verse(hat_on_snare=True), VERSE_FILL]),
    ('Chorus', chorus8(chorus(feet=kicks(0, 3, 7, 11, 15)), chorus_build())),
    ('Interlude', [crash_bar(), crash_bar(), crash_bar(VERSE_K), INTERLUDE_FILL]),
    ('Guitar solo', [riff('cr'), riff(), riff(), riff(end='roll'), riff('cr'), riff(), riff(), SOLO_FILL]),
    ('Solo (chorus riff)', chorus8(chorus(), chorus_build('crash'))),
    ('Last chorus', chorus8(chorus(), chorus_build())),
    ('Outro', [crash_bar(), crash_bar(), crash_bar(VERSE_K), crash_bar(VERSE_K, {14: 'cr', 15: 's'})]),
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
measures[4]['dynamic'] = 'f'
assert len(measures) == 83, len(measures)

START, BAR = 12.888, 2.57574
def at(n):
    return round(START + (n - 1) * BAR)

score = {
    'format': 1,
    'id': 'hysteria-full',
    'title': 'Hysteria · Full Score',
    'difficulty': 6,
    'style': 'Rock',
    'description': ("The whole of Hysteria, start to finish: the tom and flam intro over a hi-hat pedal, the riff "
                    "groove with the ride and an open hi-hat on every 'and', the verse's kick pattern under "
                    "open hi-hats, the syncopated chorus that follows the bass riff, crash-eighth interludes, "
                    "flam fills and snare builds, and the three-over-two ending. Practise the Hysteria lessons "
                    "before this one."),
    'focus': ['Whole-song form', 'Syncopated kick patterns', 'Flam fills and snare builds'],
    'tempo': {'bpm': 93, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Hysteria', 'artist': 'Muse', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=3dm_5qWWDV8',
        'map': [
            {'t': at(1), 'section': 'Intro', 'play': 'Mid + floor tom on 1, snare flams on 2 and 4, hi-hat pedal eighths'},
            {'t': at(5), 'section': 'Intro riff', 'play': "Ride with open hi-hat on every 'and', kick on every beat; snare sixteenths every 4th bar"},
            {'t': at(13), 'section': 'Verse 1', 'mark': 'A', 'play': "Open hi-hat on the 'ands', kick 1, 'and' of 1, 'e' of 2; flam fill (bar 8)"},
            {'t': at(21), 'section': 'Chorus', 'mark': 'B', 'play': "Crash on 1, kick on the 'a' of each beat; linear crash-snare fill (bar 8)"},
            {'t': at(29), 'section': 'Interlude', 'mark': 'I', 'play': 'Riff groove; snare and flam fill (bar 4)'},
            {'t': at(33), 'section': 'Verse 2', 'mark': 'A', 'play': 'As verse 1'},
            {'t': at(41), 'section': 'Chorus', 'mark': 'B', 'play': 'As chorus 1; snare build (bar 8)'},
            {'t': at(49), 'section': 'Interlude', 'mark': 'I', 'play': 'Crash eighths, snare 2 & 4; flam and tom fill (bar 4)'},
            {'t': at(53), 'section': 'Guitar solo', 'play': 'Riff groove; flam fill (bar 8)'},
            {'t': at(61), 'section': 'Solo (chorus riff)', 'mark': 'I', 'play': 'Chorus groove; snare build with toms (bar 8)'},
            {'t': at(69), 'section': 'Last chorus', 'mark': 'B', 'play': 'Chorus groove; snare build (bar 8)'},
            {'t': at(77), 'section': 'Outro', 'mark': 'E', 'play': 'Crash eighths, snare 2 & 4'},
            {'t': at(81), 'section': 'Ending', 'play': 'Kick on every eighth, then snare + floor tom against the kick; crash'},
        ],
        'sync': {'start': START, 'bpm': 93.18, 'hideVideo': True},
    },
    'measures': measures,
}
score['song']['sync']['start'] = round(START, 2)
out = ROOT / 'patterns' / 's38e-hysteria-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
