#!/usr/bin/env python3
"""Full Perfect (Ed Sheeran) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=heFkdb974DI, written in 12/8 at about
63 dotted quarters a minute. The video's first eight bars (the first verse) are
rests; the drums come in at the video's bar 9 (0:35), so the score starts
there: our bar 1 is the video's bar 9. The video ends on the crash of its bar 63
(our bar 55) and cuts to the end card, so that is where the score ends.
Writes patterns/s33e-perfect-full.json; then run tools/perfect-lessons.py for
the four lessons.

Reading of the video's notation: x above the staff = closed hi-hat, o over a
hi-hat = open hi-hat, + = closed again (over a rest or another drum: closed with
the foot), x through the ledger line above the staff = ride (the camera shows
the right hand on the ride there), circled x above it = crash, x in the snare
space = cross-stick, note in the top space = high tom, on the second line = mid
tom, in the third space = floor tom, slashed grace note = flam. Section names
follow the video's section letters (A verse, B pre-chorus, C chorus,
I interlude).
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 9  # video bar of our bar 1


def compress(slots):
    """12 eighth-note slots -> entries. A slot is 'r', a hit ('hh sx'), or a
    list of literal entries filling that eighth (e.g. ['16 t1', '16 t1']).
    Inside each dotted-quarter group a hit followed by rests becomes one longer
    note (except an open hi-hat), and a silent group one dotted-quarter rest."""
    assert len(slots) == 12, slots
    out = []
    for g in range(4):
        grp = slots[3 * g:3 * g + 3]
        if all(s == 'r' for s in grp):
            out.append('4. r')
            continue
        i = 0
        while i < 3:
            s = grp[i]
            if isinstance(s, list):
                out += s
                i += 1
                continue
            n = 1
            if s != 'r' and not s.startswith('ho'):  # an open hi-hat stays an eighth
                while i + n < 3 and grp[i + n] == 'r':
                    n += 1
            out.append({1: '8', 2: '4', 3: '4.'}[n] + ' ' + s)
            i += n
    return out


def feet(*kicks, hp=()):
    """Kick on the given eighths (1-12), hi-hat foot on the eighths in hp."""
    s = ['r'] * 12
    for k in kicks:
        s[k - 1] = 'k'
    for h in hp:
        s[h - 1] = 'hp' if s[h - 1] == 'r' else s[h - 1] + ' hp'
    return compress(s)


KICK = (1, 6, 7)  # kick on 1, the last eighth of beat 2, and 3


def groove(back='sx', cym='hh', first=None, open12=False, tail=None, kicks=KICK, hp=()):
    """Eighth notes on the hi-hat (or ride), backbeat (cross-stick or snare) on
    2 and 4, kick on 1, the third eighth of 2, and 3. `tail` replaces eighths
    7-12 (the fill)."""
    s = [cym] * 12
    if first:
        s[0] = first
    s[3] += ' ' + back
    s[9] += ' ' + back
    if open12:
        s[11] = 'ho'
    if tail:
        s[6:] = tail
    return dict(hands=compress(s), feet=feet(*kicks, hp=hp))


# ---- one-off bars ----
V16 = groove(tail=['ho', 'r', 'r', 'r', 'r', 'r'], hp=(8,))                  # stop, close with the foot
V20 = groove(tail=['hh', 'ho', 'hh', 'hh sx', 't1', 't2'])
V23 = groove(first='rd', hp=(1,))
V24 = groove(tail=['ho', 'r', 't2', 't3', 'r', 'r'], hp=(10,))
V25 = dict(hands=compress(['rd', 'r', 'r', 'rd', 'r', 'r', 'rd', 'r', 'r', 'rd', 'r', 'rd']), feet=['1. r'])
V26 = dict(hands=compress(['rd', 'r', 'r', 'rd', 'r', 'rd', 'rd', 'r', 'r', 't1', 't2', 't3']), feet=['1. r'])
V34 = groove('s', tail=['hh', 'hh', 't1', 's', 't2', 't3'])
V38 = groove('s', tail=['hh', 'hh s', 'hh', 'ho s', 't1', 't2'], kicks=(1, 6, 7, 9))
V42 = groove('s', tail=['cr', 'r', 'r', 's:fl', 't1', 't2'], kicks=(1, 6, 7, 9))
V46 = groove('s', tail=['hh', 'hh s', 'hh', 't1:fl', 't2', 't3'], kicks=(1, 6, 7, 9))
V50 = groove('s', tail=['hh', 't1:fl', 'r', ['16 s', '16 t1'], 't2', 't3'], kicks=(1, 6, 7, 9))
V54 = groove('s', 'rd', tail=['cr', 'r', 'r', 's t1', 't2', 't3'], kicks=(1, 6, 7, 9))
V58 = groove('s', 'rd', tail=['rd', ['16 t1', '16 t1'], 't2', 's:fl', 't2', 't3'])
V62 = groove('s', 'rd', tail=['rd', 't1:fl', 'r', 't2:fl', 't3', 'r'], kicks=(1, 6, 7, 9, 12))
END = dict(hands=['4. cr', '4. r', '4. r', '4. r'], feet=['4. k', '4. r', '4. r', '4. r'])

X = lambda **kw: groove('sx', **kw)        # cross-stick groove (first half)
S = lambda **kw: groove('s', **kw)         # snare groove
R = lambda **kw: groove('s', 'rd', **kw)   # ride groove (last half)

SECTIONS = [
    ('Pre-chorus',  [X(first='cr'), X(), X(), X(open12=True), X(), X(), X(), V16]),   # video 9-16 (B)
    ('Chorus',      [X(first='cr'), X(open12=True), X(), V20,
                     X(first='cr'), X(open12=True), V23, V24]),                        # 17-24 (C)
    ('Interlude',   [V25, V26]),                                                       # 25-26 (I)
    ('Verse 2',     [S(first='cr'), S(), S(), S(open12=True), S(), S(), S(), V34]),    # 27-34 (A)
    ('Pre-chorus',  [S(first='cr'), S(open12=True), S(), V38,
                     S(first='cr', hp=(1,)), S(open12=True), S(), V42]),               # 35-42 (B)
    ('Chorus',      [S(first='cr'), S(), S(), V46, S(first='cr'), S(), S(first='cr'), V50]),  # 43-50 (C)
    ('Interlude',   [R(first='cr'), R(), R(), V54]),                                   # 51-54 (I)
    ('Last chorus', [R(first='cr'), R(), R(), V58, R(first='cr'), R(), R(first='cr'), V62]),  # 55-62 (C)
    ('End',         [END]),                                                            # 63
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = dict(b)
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 63 - FIRST + 1, len(measures)

BPM = 63.34    # dotted quarters a minute, fitted through the score cursor
BAR = 4 * 60 / BPM
START = 34.95  # video time of our bar 1 (the video's bar 9)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'perfect-full',
    'title': 'Perfect · Full Score',
    'difficulty': 4,
    'style': '12/8 Ballad',
    'description': ("The whole of Perfect from where the drums come in, in 12/8: eighth notes on the hi-hat, a "
                    "cross-stick on 2 and 4 and the kick on 1, the last eighth of 2 and 3. The second half moves "
                    "to the snare and then to the ride, with a crash every few bars and a short tom fill at the "
                    "end of each phrase, some with flams. Practise the Perfect lessons before this one."),
    'focus': ['Counting in 12/8', 'Cross-stick to snare to ride', 'Fills in triplet eighths'],
    'tempo': {'bpm': 63, 'unit': 'q.'},
    'timeSignature': '12/8',
    'grouping': [3, 3, 3, 3],
    'song': {
        'title': 'Perfect', 'artist': 'Ed Sheeran', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=heFkdb974DI',
        'map': [
            {'t': 4, 'section': 'Verse', 'mark': 'A', 'play': 'Drums out for eight bars'},
            {'t': t(1), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Hi-hat eighths, cross-stick on 2 and 4; stop (bar 8)'},
            {'t': t(9), 'section': 'Chorus', 'mark': 'C', 'play': 'Same groove, open hi-hats; tom fills (bars 12 and 16)'},
            {'t': t(17), 'section': 'Interlude', 'mark': 'I', 'play': 'Ride hits on the beats, tom run (bar 18)'},
            {'t': t(19), 'section': 'Verse 2', 'mark': 'A', 'play': 'Snare on 2 and 4; snare-tom fill (bar 26)'},
            {'t': t(27), 'section': 'Pre-chorus', 'mark': 'B', 'play': 'Open hi-hats; fills (bars 30 and 34), flam on 4'},
            {'t': t(35), 'section': 'Chorus', 'mark': 'C', 'play': 'Snare groove; flam tom fills (bars 38 and 42)'},
            {'t': t(43), 'section': 'Interlude', 'mark': 'I', 'play': 'Ride eighths; crash and tom fill (bar 46)'},
            {'t': t(47), 'section': 'Last chorus', 'mark': 'C', 'play': 'Ride groove; flam fills (bars 50 and 54)'},
            {'t': t(55), 'section': 'End', 'play': 'Crash + kick (the video ends here)'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's33e-perfect-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
