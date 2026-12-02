#!/usr/bin/env python3
"""Full Don't Stop Believin' (Journey) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=dar0A6JQcSY (121 BPM written). The video
starts at the end of the second verse with five bars' rest; the drums come in
with hi-hat quarter notes at the video's bar 6 (0:10.8), so the score starts
there: our bar 1 is the video's bar 6, and the video's last bar (93, the final
crash) is our bar 88.
Writes patterns/s31e-dont-stop-believin-full.json; then run
tools/dont-stop-believin-lessons.py for the four lessons.

Reading of the video's notation: x on the top line = closed hi-hat, o over a
hi-hat = open hi-hat, circled x above the staff = crash, triangle on the top
line next to a hi-hat = ride bell (played with the other hand at the same
time as the hi-hat), note in the third space = snare, in the top space = high
tom, on the second line = mid tom, in the second space = floor tom. The hi-hat
plays every eighth note with one hand; the other hand plays snare, toms and
bell. The video prints no section letters; the section names follow the
lyrics shown in the video.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 6  # video bar of our bar 1

K4 = ['4 k'] * 4  # kick on every beat (all grooves)


def bar(beats, feet=K4, **extra):
    """beats: four lists of hand entries, one per beat."""
    hands = []
    for b in beats:
        hands += b
    return dict(hands=hands, feet=feet, **extra)


def hb(on='', off=''):
    """One beat of eighth-note hi-hat, with extra hits on the beat and on its 'and'."""
    return [f'8 hh {on}'.strip(), f'8 hh {off}'.strip()]


# ---- grooves ----
def A(crash=False, bell=False):
    """Snare on 2, mid tom on 4; bell on the 'and' of 3."""
    first = ['4 cr'] if crash else hb()
    return bar([first, hb('s'), hb('', 'rb' if bell else ''), hb('t2')])

def B(bell=None, mid=False):
    """Snare on 2, high tom on the 'and' of 3, floor tom on the 'and' of 4
    (mid tom on 4 too if mid). bell: None, '3' (on 3) or '1+3' (on 1, its 'and' and 3)."""
    b1 = hb('rb', 'rb') if bell == '1+3' else hb()
    b3 = hb('rb' if bell else '', 't1')
    return bar([b1, hb('s'), b3, hb('t2' if mid else '', 't3')])

def C(bell=None):
    return B(bell, mid=True)

OPEN43 = bar([hb(), hb('s'), hb('', 'rb'), ['4 ho t2']])     # video bar 43: open hi-hat + mid tom on 4

# chorus
E = bar([hb('rb', 'rb'), hb('s'), hb('rb'), hb('s', 't2')])   # snare on 4, mid tom on its 'and'
F = bar([hb('', 'rb'), hb('s'), hb('rb'), hb('t3')])           # floor tom on 4
D = bar([hb('rb', 'rb'), hb('s'), ['8 hh rb', '8 t1'], ['8 s', '8 t3']])  # high tom, snare, floor tom

# ---- one-off bars ----
HATS = dict(hands=['4 hh'] * 4, feet=['1 r'])                 # video bar 6: hi-hat quarters
def BUILD(dyn=None):
    m = dict(hands=['8 s t3'] * 8, feet=K4,
             hairpins=[{'type': '<', 'from': 0, 'to': 7, 'voice': 'hands'}])
    if dyn:
        m['dynamic'] = dyn
    return m
HITS1 = dict(hands=['4 cr', '8 r', '8 cr', '2 r'], feet=['4 k', '8 r', '8 k', '2 r'])   # 1, 'and' of 2
HITS2 = dict(hands=['4 cr', '8 cr', '8 cr', '2 r'], feet=['4 k', '8 k', '8 k', '2 r'])  # 1, 2, 'and' of 2
FINAL = dict(hands=['4 cr', '2. r'], feet=['4 k', '2. r'])

CHORUS4 = [A(True, True), E, F, D]

SECTIONS = [
    ('Intro',        [HATS, BUILD('mp'), BUILD()]),                                    # video 6-8
    ('Pre-chorus',   [dict(A(True), dynamic='mf'), B(), A(), B(),
                      A(), B(), A(), C(),
                      A(), B(), A(), B(),
                      A(), C(), HITS1, HITS2]),                                        # 9-24
    ('Interlude',    [A(True, True), B('3'), A(bell=True), C('3')]),                   # 25-28
    ('Verse 3',      [A(bell=True), B('3'), A(bell=True), B('3'),
                      A(bell=True), B('3'), A(bell=True), C('3'),
                      A(bell=True), B('3'), A(bell=True), B('3'),
                      A(bell=True), B('3'), OPEN43, BUILD('mp')]),                     # 29-44
    ('Pre-chorus 2', [dict(A(True, True), dynamic='mf'), B('1+3'), A(bell=True), B('1+3'),
                      A(bell=True), B('1+3'), A(bell=True), C('1+3'),
                      A(bell=True), B('1+3'), A(bell=True), B('1+3'),
                      A(bell=True), C('1+3'), HITS1, HITS2]),                          # 45-60
    ('Chorus',       CHORUS4 * 8),                                                     # 61-92
    ('End',          [FINAL]),                                                         # 93
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 93 - FIRST + 1, len(measures)

BPM = 120.54
BAR = 240 / BPM
START = 10.83  # video time of our bar 1 (the video's bar 6)
t = lambda bar: round(START + (bar - 1) * BAR)

score = {
    'format': 1,
    'id': 'dont-stop-believin-full',
    'title': "Don't Stop Believin' · Full Score",
    'difficulty': 4,
    'style': 'Rock',
    'description': ("The whole of Don't Stop Believin' from where the drums come in: the kick on every beat, the "
                    "hi-hat in eighth notes with one hand and the snare, toms and ride bell with the other. Each "
                    "pre-chorus ends in two bars of crash hits, verse 3 adds the ride bell, and the chorus plays "
                    "one four-bar phrase eight times, ending in a high tom, snare, floor tom turn. Practise the "
                    "Don't Stop Believin' lessons before this one."),
    'focus': ['Whole-song form', 'Hi-hat and ride bell together', 'Tom notes inside the groove'],
    'tempo': {'bpm': 121, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': "Don't Stop Believin'", 'artist': 'Journey', 'part': 'Full song, from where the drums come in',
        'video': 'https://www.youtube.com/watch?v=dar0A6JQcSY',
        'map': [
            {'t': t(1), 'section': 'Intro', 'play': 'Hi-hat quarters, then two bars of snare + floor tom eighths, getting louder'},
            {'t': t(4), 'section': 'Pre-chorus', 'play': 'Kick on every beat, snare 2, mid tom 4; tom bars every other bar'},
            {'t': t(18), 'section': 'Pre-chorus', 'play': "Crash hits: 1 and the 'and' of 2, then 1, 2 and the 'and' of 2"},
            {'t': t(20), 'section': 'Interlude', 'play': "Ride bell joins on the 'and' of 3 (or on 3 in the tom bars)"},
            {'t': t(24), 'section': 'Verse 3', 'play': 'Bell groove; open hi-hat on 4 (bar 38), snare + floor tom build (bar 39)'},
            {'t': t(40), 'section': 'Pre-chorus 2', 'play': "Bell on 1, its 'and' and 3 in the tom bars; crash hits (bars 54-55)"},
            {'t': t(56), 'section': 'Chorus', 'play': 'Four-bar phrase eight times, ending in high tom, snare, floor tom'},
            {'t': t(88), 'section': 'End', 'play': 'Crash + kick'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's31e-dont-stop-believin-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
