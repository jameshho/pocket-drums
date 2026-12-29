#!/usr/bin/env python3.13
"""Full Last Christmas (Wham!) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=QAyuZnTLRjI (107 BPM, as the score marks
it). The video's bar 1 is a bar of rests before the drums, so the score starts
at the video's bar 2: our bar 1 is the video's bar 2, and the final crash in the
video's bar 114 is our bar 113. The video numbers its bars, and the numbers
printed on the score match the cursor's count.

Reading of the video's notation: x above the staff = closed hi-hat, circled x =
crash, triangle above the staff = ride bell (the verses and the outro), note in
the third space = snare, in the top space = high tom, in the bottom space = kick.
The section names are our reading of the form: the eight-bar intro comes back
twice as an interlude, and the ride-bell verses come in eight-bar halves.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; otherwise each entry has its
length in front ('8:', '16:'). Instruments: c crash, h closed hi-hat, b ride
bell, s snare, t1 high tom, k kick, '-' rest; join hits with '+'.

Writes patterns/s57h-last-christmas-full.json; then run
tools/last-christmas-lessons.py for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'b': 'rb', 's': 's', 't1': 't1', 'k': 'k'}
REST_LEN = {16: '1', 12: '2.', 8: '2', 4: '4', 3: '8.', 2: '8', 1: '16'}
NOTE_LEN = {16: '1', 8: '2', 4: '4', 3: '8.', 2: '8', 1: '16'}
DUR = {'4': 4, '8.': 3, '8': 2, '16': 1}


def rests(start, length):
    """Rest entries covering [start, start+length) sixteenths, kept inside the beat grid."""
    out = []
    while length:
        for d in (16, 12, 8, 4, 3, 2, 1):
            if d > length:
                continue
            if d == 16 and start % 16:
                continue
            if d in (8, 12) and start % 8:
                continue
            if d == 4 and start % 4:
                continue
            if d < 4 and start % 4 + d > 4:
                continue
            out.append(f'{REST_LEN[d]} r')
            start += d
            length -= d
            break
    return out


def bar(text, **extra):
    """Builds a measure from the beat notation described in the module docstring."""
    hands, feet = [], []  # (start, length, tokens)
    pos = 0
    beats = [b.split() for b in text.split('|')]
    assert len(beats) == 4, text
    for beat in beats:
        default = {1: 4, 2: 2, 4: 1}.get(len(beat))
        for entry in beat:
            if ':' in entry:
                dur, entry = entry.split(':')
                n = DUR[dur]
            else:
                assert default, text
                n = default
            h, f = [], []
            for tok in entry.split('+'):
                if tok == '-':
                    continue
                (f if tok == 'k' else h).append(CODES[tok])
            hands.append((pos, n, h))
            feet.append((pos, n, f))
            pos += n
    assert pos == 16, (text, pos)

    def voice(slots):
        out, i = [], 0
        while i < len(slots):
            start, n, toks = slots[i]
            if toks:
                out.append(f"{NOTE_LEN[n]} {' '.join(toks)}")
                i += 1
                continue
            j, length = i, 0
            while j < len(slots) and not slots[j][2]:
                length += slots[j][1]
                j += 1
            out += rests(start, length)
            i = j
        return out

    return dict(hands=voice(hands), feet=voice(feet), **extra)


def grooves(x):
    """The song's bars with the right hand on x ('h' hi-hat or 'b' ride bell)."""
    return dict(
        # crash on 1, then the groove: kick 1 and 3, snare 2 and 4
        CR=f'c+k {x} | {x}+s {x} | {x}+k {x} | {x}+s {x}',
        B=f'{x}+k {x} | {x}+s {x} | {x}+k {x} | {x}+s {x}',
        # an extra snare with the hand on the 'and' of 3
        S3=f'{x}+k {x} | {x}+s {x} | {x}+k {x}+s | {x}+s {x}',
        # snare alone on the 'and' of 3, then two snare sixteenths and a high tom on 4
        FT=f'{x}+k {x} | {x}+s {x} | {x}+k s | 16:s 16:s 8:t1',
        # snare alone on the 'and' of 3, then a snare eighth and two sixteenths on 4
        FA=f'{x}+k {x} | {x}+s {x} | {x}+k s | 8:s 16:s 16:s',
        # hand on the 'and' of 3, then a snare eighth and two sixteenths on 4
        FB=f'{x}+k {x} | {x}+s {x} | {x}+k {x} | 8:s 16:s 16:s',
        # the bar-long fill: snare on the 'and' of 1, two sixteenths and a high tom on 2,
        # a snare eighth and two sixteenths on 3 and on 4
        F=f'{x}+k s | 16:s 16:s 8:t1 | 8:s 16:s 16:s | 8:s 16:s 16:s',
    )


H, R = grooves('h'), grooves('b')
END = 'c+k | - | - | -'


def hh(*names):
    return [H[n] for n in names]


def rb(*names):
    return [R[n] for n in names]


INTRO = hh('CR', 'B', 'B', 'FA', 'CR', 'B', 'B', 'F')

SECTIONS = [
    ('Intro',      INTRO),                                                         # 1-8
    ('Chorus',     hh('CR', 'S3', 'B', 'FT', 'CR', 'S3', 'B', 'F',
                      'CR', 'B', 'B', 'FB', 'CR', 'B', 'B', 'FA')),                # 9-24
    ('Verse 1',    rb('CR', 'B', 'B', 'F', 'CR', 'S3', 'B', 'FT')
                   + hh('CR', 'B', 'B', 'F', 'CR', 'S3', 'B', 'FT')),              # 25-40
    ('Chorus',     hh('CR', 'S3', 'B', 'F', 'CR', 'B', 'B', 'FB',
                      'CR', 'B', 'B', 'FA', 'CR', 'B', 'B', 'F')),                 # 41-56
    ('Interlude',  INTRO),                                                         # 57-64
    ('Verse 2',    rb('CR', 'S3', 'B', 'FT', 'CR', 'S3', 'B', 'F')
                   + hh('CR', 'B', 'B', 'FB', 'CR', 'B', 'B', 'FA')),              # 65-80
    ('Chorus',     hh('CR', 'B', 'B', 'F', 'CR', 'S3', 'B', 'FT',
                      'CR', 'S3', 'B', 'F', 'CR', 'B', 'B', 'FB')),                # 81-96
    ('Interlude',  INTRO),                                                         # 97-104
    ('Outro',      rb('CR', 'S3', 'B', 'FT', 'CR', 'S3', 'B', 'F') + [END]),       # 105-113
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 113, len(measures)

# tools/fit-sync.py --first 2 through 111 downbeats timed from the score cursor
# (.captures/last-christmas/downbeats.json, video bars 2-114, leaving out video bars 10 and
# 111, two single-step misreads at page turns): max residual 0.073 s, so the straight line
# is enough and there are no points.
START = 4.58
BPM = 106.88


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', "Crash in; eighth hi-hats, kick on 1 and 3, snare on 2 and 4; snare sixteenths on 4 (bar 4), "
                 "a bar-long snare fill (bar 8)"),
    (9, 'Chorus', "A crash every four bars; an extra snare on the 'and' of 3; snare and tom fills"),
    (25, 'Verse 1', "Eight bars on the ride bell, then eight on the hi-hat"),
    (41, 'Chorus', "As before, with the fills in new places"),
    (57, 'Interlude', "The intro again"),
    (65, 'Verse 2', "Ride bell, then hi-hat"),
    (81, 'Chorus', "Sixteen bars"),
    (97, 'Interlude', "The intro again"),
    (105, 'Outro', "Ride bell; the bar-long fill (bar 112) and a final crash (bar 113)"),
]

score = {
    'format': 1,
    'id': 'last-christmas-full',
    'title': 'Last Christmas · Full Score',
    'difficulty': 3,
    'style': 'Pop',
    'description': ("Last Christmas from the first drum bar: an eighth-note groove at 107 BPM with a crash every "
                    "four bars, an extra snare on the 'and' of 3, and fills built from a snare eighth and two "
                    "sixteenths; the verses and the outro move the right hand to the ride bell. "
                    "Practise the Last Christmas lessons before this one."),
    'focus': ['Whole-song form', 'Eighth and two sixteenths on the snare', 'Hi-hat to ride bell'],
    'tempo': {'bpm': 107, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Last Christmas', 'artist': 'Wham!', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=QAyuZnTLRjI',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}

out = ROOT / 'patterns' / 's57h-last-christmas-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
