#!/usr/bin/env python3.13
"""Full BIRDS OF A FEATHER score, transcribed from the video's scrolling score.

Score source: https://www.youtube.com/watch?v=7M81R1MEEC0 (written 105 BPM, 92 bars).
The video's bar 1 is a count-in on the hi-hat that isn't in the record and its
bar 92 is the empty "Fine" bar; both are left out, so bar N here is the video's
bar N + 1 (90 bars).
Writes patterns/s39g-birds-of-a-feather-full.json; then run
tools/birds-of-a-feather-lessons.py for the four lessons.

Reading of the video's notation: x above the staff = hi-hat, slashed x =
crash, snare on the middle space, toms above it, kick in the bottom space. The
score shows one line of 4 bars per page with a cursor; several pages are
played more than once (the verse page 3 times) and some bars are written as
one-bar repeat signs. Repeats are written out here.

Each bar is given as 16th-note slots (0-15): {slot: "instruments"} for the
hands and for the feet. The rhythm of every bar was checked against the
video's score cursor.

Sync: the score video can't be embedded, so Play with song uses the official
music video (https://www.youtube.com/watch?v=V9PVRfjEBTI, the same studio
recording). In the score video, tools/score-capture.js timed 91 downbeats
(video bars 2-92) from the cursor; tools/fit-sync.py --first 2 fits our bar 1
at 8.413 s and 2.28581 s a bar (105.00 BPM), largest residual 0.065 s. The two
videos' audio was then lined up by cross-correlating their onset envelopes
(recorded in the browser through Web Audio, smoothed over 0.1 s) in ten 20 s
windows from 10 to 185 s: the official video is 8.139 s earlier in every
window (spread 0.002 s), with no speed difference. That gives bar 1 at 0.274 s
in the official video. (The official lyric video, d5gf9dXbPi0, is 0.34 s later
than the music video, if it is ever needed instead.)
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


KICK = kicks(0, 3, 6, 10)        # 1, the 'a' of 1, the 'and' of 2, the 'and' of 3
# Main groove: hi-hat sixteenths, left out under the snare on 2 and 4
HATS = {s: 'hh' for s in range(16) if s not in (4, 12)} | {4: 's', 12: 's'}


def groove(crash=False):
    return bar(HATS | ({0: 'cr'} if crash else {}), KICK)


def groove_snares():
    """Snare on 4 and its 'e', hi-hat on the 'and' (bar 18)."""
    return bar({k: v for k, v in HATS.items() if k < 12} | {12: 's', 13: 's', 14: 'hh'}, KICK)


QUARTERS = bar({0: 'hh', 4: 'hh', 8: 'hh', 12: 'hh'}, {})
CHORUS_TOMS = bar({12: 't1', 13: 't1', 14: 't3', 15: 't3'}, {})                       # bar 26
PUSH = bar({k: v for k, v in HATS.items() if k <= 12} | {13: 'hh', 14: 'hh'},
           kicks(0, 3, 6, 10, 15))                                                  # bar 33
BUILD = bar({0: 'hh s', 2: 'hh', 4: 'hh s', 6: 'hh', 8: 'hh s', 10: 'hh', 12: 's', 13: 's', 14: 't1'},
            kicks(2, 6, 10))                                                         # bar 34
CHORUS2_END = bar({0: 'hh', 1: 'hh', 2: 'hh', 3: 'hh', 4: 's', 5: 'hh', 6: 'hh', 8: 'hh', 9: 'hh',
                   10: 'hh', 12: 's', 13: 's', 14: 't1'}, KICK)                       # bar 74

# Breakdown: the hi-hat plays the kick's rhythm, then quarters, then a fill
BREAKDOWN = [
    bar({0: 'cr'}, {0: 'k'}),
    bar({0: 'hh', 3: 'hh', 6: 'hh', 10: 'hh', 12: 'hh'}, {}),
    bar({1: 'hh'}, {}),
    bar({14: 'hh', 15: 'hh'}, {}),
    QUARTERS, QUARTERS, QUARTERS,
    bar({0: 's', 1: 's', 6: 's', 7: 's', 10: 'hh', 12: 's', 13: 't1', 14: 't3'}, kicks(4, 10)),
]

# Outro: hi-hat eighths plus the 'e' of 3, no snare
OUTRO = bar({0: 'hh', 2: 'hh', 4: 'hh', 6: 'hh', 8: 'hh', 9: 'hh', 10: 'hh', 12: 'hh', 14: 'hh'}, KICK)

G = groove()
POST = [groove(True), G, G, G, groove(True), G, G, G]

SECTIONS = [
    ('Intro', [G, G]),
    ('Verse 1', [G] * 15 + [groove_snares()]),
    ('Chorus', [groove(True)] + [G] * 6 + [CHORUS_TOMS]),
    ('Chorus, second half', [groove(True)] + [G] * 5 + [PUSH, BUILD]),
    ('Post-chorus', POST),
    ('Verse 2', [G] * 8 + [groove(True)] + [G] * 7),
    ('Breakdown', BREAKDOWN),
    ('Last chorus', [groove(True)] + [G] * 6 + [CHORUS2_END]),
    ('Post-chorus', POST),
    ('Outro', [OUTRO] * 8),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 90, len(measures)

START, BAR = 0.274, 2.28581     # official video: bar 1 and seconds a bar
BPM = round(240 / BAR, 2)


def at(n):
    return round(START + (n - 1) * BAR)


score = {
    'format': 1,
    'id': 'birds-of-a-feather-full',
    'title': 'BIRDS OF A FEATHER · Full Score',
    'difficulty': 4,
    'style': 'Pop',
    'description': ("The whole of BIRDS OF A FEATHER, start to finish: one sixteenth-note hi-hat groove with the "
                    "kick on 1, the 'a' of 1 and the 'and' of 2 and 3, held for most of the song, a crash at "
                    "the top of each chorus, tom and snare pickups into the next part, a breakdown where the "
                    "hi-hat plays the kick's rhythm, and an outro without snare. Practise the BIRDS OF A "
                    "FEATHER lessons before this one."),
    'focus': ['Steady sixteenth hi-hats', "Kick on the 'a' of 1", 'Pickups into the next part'],
    'tempo': {'bpm': 105, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'BIRDS OF A FEATHER', 'artist': 'Billie Eilish', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=V9PVRfjEBTI',
        'map': [
            {'t': at(1), 'section': 'Intro', 'play': "The groove: hi-hat sixteenths, snare 2 & 4, kick 1, 'a' of 1, 'and' of 2 and 3"},
            {'t': at(3), 'section': 'Verse 1', 'mark': 'A', 'play': "Groove for 16 bars; snare on 4 and its 'e' (bar 16)"},
            {'t': at(19), 'section': 'Chorus', 'mark': 'B', 'play': 'Crash on 1, groove; high and floor tom on 4 (bar 8)'},
            {'t': at(27), 'section': 'Chorus, second half', 'mark': 'B', 'play': 'Crash on 1, groove; extra kick (bar 7), snare and tom pickup (bar 8)'},
            {'t': at(35), 'section': 'Post-chorus', 'mark': 'C', 'play': 'Groove with a crash every 4 bars'},
            {'t': at(43), 'section': 'Verse 2', 'mark': 'A', 'play': 'Groove for 16 bars; crash at bar 9'},
            {'t': at(59), 'section': 'Breakdown', 'mark': 'D', 'play': "Crash + kick, hi-hat on the kick's rhythm, hi-hat quarters, snare and tom fill (bar 8)"},
            {'t': at(67), 'section': 'Last chorus', 'mark': 'B', 'play': 'Crash on 1, groove; snare and tom pickup (bar 8)'},
            {'t': at(75), 'section': 'Post-chorus', 'mark': 'C', 'play': 'Groove with a crash every 4 bars'},
            {'t': at(83), 'section': 'Outro', 'mark': 'E', 'play': "Hi-hat eighths and the 'e' of 3, kick as before, no snare"},
        ],
        'sync': {'start': round(START, 2), 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's39g-birds-of-a-feather-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars, start {START}, {BPM} BPM')
