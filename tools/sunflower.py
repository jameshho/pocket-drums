#!/usr/bin/env python3.13
"""Full Sunflower (Post Malone & Swae Lee) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=vjX4Ve8yXgc (the score is marked 90 BPM).
There is no count-in: the drums start at the video's bar 1, so our bar numbers
are the video's. The score ends with a final barline at bar 54, the fill on
"You're the sunflower"; the video then shows the last page again under its end
card, which is not a bar of the song.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat, circled x = crash, > = accent, note in the third space =
snare, top space = high tom, fourth line = mid tom, second space = floor tom,
bottom space = kick. The boxed letters (I, A, B, C) are named here Intro, Verse,
Pre-chorus and Chorus; bars 35-38 (no letter) are the post-chorus.

Each bar is written as four beats separated by '|'. In a beat, two entries are
eighths, four are sixteenths, one is a quarter; an entry can have its length
in front ('8.:', '8:', '16:') and the others in the beat share what is left. Instruments: c crash, h closed hi-hat,
o open hi-hat, s snare, t1 high tom, t2 mid tom, t3 floor tom, k kick, '-' rest;
join hits with '+'; '>' after an instrument accents it.

Sync: tools/score-capture.js timed the cursor's downbeat for video bars 2-54
(.captures/sunflower/downbeats.json; its bar 55 is the end card) and
tools/fit-sync.py fitted them (--first 1 --to 54): bar 1 at 6.34 s, 89.97 BPM,
rms 0.019 s, max 0.053 s, so no points are needed.

Writes patterns/s52h-sunflower-full.json; then run tools/sunflower-lessons.py
for the lessons.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 1  # video bar of our bar 1

CODES = {'c': 'cr', 'h': 'hh', 'o': 'ho', 's': 's', 't1': 't1', 't2': 't2', 't3': 't3', 'k': 'k'}
FEET = {'k'}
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
        fixed = sum(DUR[e.split(':')[0]] for e in beat if ':' in e)
        loose = sum(':' not in e for e in beat)
        default = (4 - fixed) // loose if loose and (4 - fixed) % loose == 0 else None
        for entry in beat:
            if ':' in entry:
                dur, entry = entry.split(':')
                n = DUR[dur]
            else:
                assert default, text
                n = default
            h, f = [], []
            for tok in entry.split('+'):
                acc = tok.endswith('>')
                tok = tok.rstrip('>')
                if tok == '-':
                    continue
                code = CODES[tok] + ('>' if acc else '')
                (f if tok in FEET else h).append(code)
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


# ---- the groove: sixteenth hi-hats with one hand, kick on 1 and the 'and' of 2,
#      the snare in place of the hi-hat on 2 and 4 ----
GROOVE = 'h+k h h h | s h h+k h | h h h h | s h h h'
CRASH = '8:c+k 16:h 16:h | s h h+k h | h h h h | s h h h'
OPEN = 'h+k h h h | s h h+k h | h h h h | 16:s 16:h 8:o'            # open hi-hat on the 'and' of 4
E3_FILL = 'h+k h h h | s h h+k h | h s h+k h | 16:s 16:s 8:t1'        # snare on the 'e' of 3, snare-tom pickup
E3_OPEN = 'h+k h h h | s h h+k h | h s h+k h | 16:s 16:h 8:o'         # snare on the 'e' of 3, open hi-hat
TOM_FILL = 'h+k h h h | s h h+k h | 16:h 16:s 8:s | s t1 t3 c'        # crash alone on the 'a' of 4
TOM_FILL2 = 'h+k h h h | s h h+k h | 16:h 16:s 8:o+k | s t1 t3 c'

# ---- pre-chorus: hi-hats alone, accented on 2 and 4 ----
HATS_CRASH = '8:c 16:h 16:h | h> h h h | h h h h | h> h h h'
HATS = 'h h h h | h> h h h | h h h h | h> h h h'
HATS_OPEN = 'h h h h | h> h h h | h h h h | h> h h o'
REST = '- | - | - | -'
SNARE4 = '- | - | - | s'

# ---- single bars ----
OPEN1 = 'h+k h h h | 8:s 8:h+k | 8:h 8:h | 8:s+h 8:h'                 # eighth hi-hats after beat 1
OPEN2 = 'h+k h h h | 8:s 8:h+k | 8:h 8:h | 16:s 16:s 8:t1'
BREAK = 'h+k h t1 h | 16:s 16:s 8:o+k | - | -'
PICKUP = '- | - | - | s h h h'
QUARTER = 'h+k h h h | s h h+k h | h h h h | s'
END = 'h+k h h h | 16:s 16:s 8:o+k | 8:s 16:s 16:t1 | s t1 t2 t3'

SECTIONS = [
    ('Intro',       [OPEN1, OPEN2, CRASH, GROOVE, GROOVE, OPEN, GROOVE, GROOVE, GROOVE, E3_FILL]),  # 1-10
    ('Verse 1',     [CRASH, GROOVE, GROOVE, OPEN, GROOVE, GROOVE, GROOVE, TOM_FILL]),             # 11-18
    ('Pre-chorus',  [HATS_CRASH, HATS, HATS, HATS_OPEN, REST, REST, REST, SNARE4]),               # 19-26
    ('Chorus',      [CRASH, OPEN, GROOVE, E3_OPEN, CRASH, OPEN, GROOVE, BREAK]),                  # 27-34
    ('Post-chorus', [REST, PICKUP, GROOVE, QUARTER]),                                             # 35-38
    ('Verse 2',     [GROOVE, GROOVE, GROOVE, TOM_FILL2]),                                         # 39-42
    ('Pre-chorus',  [HATS_CRASH, HATS, REST, SNARE4]),                                            # 43-46
    ('Chorus',      [CRASH, OPEN, GROOVE, E3_OPEN, CRASH, OPEN, GROOVE, END]),                    # 47-54
]

measures = []
for label, bars in SECTIONS:
    for i, text in enumerate(bars):
        m = bar(text)
        if i == 0:
            m['label'] = label
        measures.append(m)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 54, len(measures)

START, BPM = 6.34, 89.97


def t(bar):
    return round(START + (bar - 1) * 240 / BPM)


MAP = [
    (1, 'Intro', 'Sixteenth hi-hats, kick on 1 and the "and" of 2, snare on 2 and 4; snare and tom pickups (bars 2, 10)'),
    (11, 'Verse 1', 'The groove with a crash; open hi-hat on the "and" of 4 (bar 14); tom fill into a crash (bar 18)'),
    (19, 'Pre-chorus', 'Hi-hats alone, accented on 2 and 4; the drums stop (bars 23-25); snare on 4 (bar 26)'),
    (27, 'Chorus', 'The groove with open hi-hats; snare on the "e" of 3 (bar 30); break (bar 34)'),
    (35, 'Post-chorus', 'A bar of rest, a pickup on 4, then the groove'),
    (39, 'Verse 2', 'The groove; tom fill into a crash (bar 42)'),
    (43, 'Pre-chorus', 'Hi-hats alone; a bar of rest; snare on 4 (bar 46)'),
    (47, 'Chorus', 'The groove with open hi-hats; last fill down the toms (bar 54)'),
]

score = {
    'format': 1,
    'id': 'sunflower-full',
    'title': 'Sunflower · Full Score',
    'difficulty': 3,
    'style': 'Pop',
    'description': ("The whole of Sunflower from the drums' first bar: sixteenth hi-hats with one hand, the kick "
                    "on 1 and the 'and' of 2 and the snare in place of the hi-hat on 2 and 4; open hi-hats on the "
                    "'and' of 4, a snare on the 'e' of 3, a pre-chorus of hi-hats alone accented on 2 and 4, bars "
                    "where the drums stop, and short sixteenth fills on the snare and toms. Practise the Sunflower "
                    "lessons before this one."),
    'focus': ['Whole-song form', 'Sixteenth hi-hats with one hand', 'Coming back in after rests'],
    'tempo': {'bpm': 90, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'Sunflower', 'artist': 'Post Malone & Swae Lee', 'part': "Full song, from the drums' first bar",
        'video': 'https://www.youtube.com/watch?v=vjX4Ve8yXgc',
        'map': [{'t': t(b), 'section': s, 'play': p} for b, s, p in MAP],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's52h-sunflower-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
