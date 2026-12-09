#!/usr/bin/env python3
"""Builds patterns/s51i-all-i-want-for-christmas-is-you-full.json, All I Want For
Christmas Is You by Mariah Carey, from the score video.

Source: https://www.youtube.com/watch?v=H05WVvkZQvk (126 bars, a scrolling score with
a cursor). The video's bars 1-11 are the free-tempo intro led by the vocals
(cymbal swells, no beat) and bars 12-13 are sleigh bells alone, so our bar 1 is
the video's bar 14, the first drum fill in tempo: our bar = video bar - 13.

Reading of the video's notation: triangle above the staff = sleigh bells,
played here on the closed hi-hat (the drummer covers the quarter-note bell
part with the right hand); x with a ledger line = crash; plain x above the
staff = closed hi-hat; notes in the top space, on the 4th line and in the 2nd
space = high, mid and floor tom. The two-tom chords in video bar 105 (2nd
line and 2nd space) are written as mid + floor tom.

Each bar is written as four beats. A beat is one string:
  "hh k"         a quarter note (all the hits on the beat)
  "hh|t3|t3"     an eighth-note triplet ("r" for a rest inside it)
Kick goes to the feet voice and everything else to the hands.

    python3 tools/all-i-want-for-christmas-is-you.py && node tools/validate-patterns.mjs
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FEET = {'k', 'hp'}


def split(note):
    toks = note.split()
    hands = [t for t in toks if t.split(':')[0].rstrip('>') not in FEET and t != 'r']
    feet = [t for t in toks if t.split(':')[0].rstrip('>') in FEET]
    return ' '.join(hands) or 'r', ' '.join(feet) or 'r'


def beat(b):
    parts = b.split('|')
    hands, feet = zip(*(split(p) for p in parts))
    out = []
    for voice in (hands, feet):
        if all(v == 'r' for v in voice):
            out.append(['4 r'])
        elif len(parts) == 1:
            out.append([f'4 {voice[0]}'])
        elif len(parts) == 2:
            out.append([f'8 {v}' for v in voice])
        else:
            if voice[0] != 'r' and all(v == 'r' for v in voice[1:]):
                out.append([f'4 {voice[0]}'])        # a kick under a triplet: one quarter
            else:
                out.append([{'tuplet': '3:2', 'notes': [f'8 {v}' for v in voice]}])
    return out


def bar(*beats, hairpin=None):
    assert len(beats) == 4, beats
    m = {'hands': [], 'feet': []}
    for b in beats:
        h, f = beat(b)
        m['hands'] += h
        m['feet'] += f
    if hairpin:
        m['hairpins'] = [{'type': '<', 'from': hairpin[0], 'to': hairpin[1], 'voice': 'hands'}]
    return m


# The groove: kick on every beat (four on the floor), hi-hat (the sleigh-bell part)
# on every beat, snare on 2 and 4.
G = bar('hh k', 'hh s k', 'hh k', 'hh s k')
CR = bar('cr k', 'hh s k', 'hh k', 'hh s k')

# Intro fills (video bars 14-15): high tom, mid tom, floor tom, then a snare shuffle.
INTRO_TOMS = bar('t1|t1|r', 't1|r|t1', 't2|t2|(t2)', 't2|t3|t3')
INTRO_SHUFFLE = bar('t3|r|s', 's|r|s', 's|r|s', 's|r|s')

# Fills, all eighth-note triplets over the kick on every beat.
FILL_31 = bar('hh k|r|s', 's k|s|s', 'r k|t1|t1', 't2 k|t2|t3')        # end of verse 1
FILL_HALF = bar('hh k', 'hh s k', 'hh k|s|s', 's k|t2|t3')               # beats 3-4
FILL_SWING = bar('hh k|r|s', 's k|r|s', 's k|r|s', 's k|t2|t3')          # a shuffle bar
FILL_THREE = bar('hh k', 'hh s k|r|s', 's k|s|s', 's k|t2|t3')           # beats 2-4
FILL_BEAT4 = bar('hh k', 'hh s k', 'hh k', 'hh s k|t2|t3')               # beat 4 only

# Verse 3: the fill across two bars into chorus 3, getting louder.
FILL_86 = bar('cr k', 'hh s k', 'hh k|r|s', 's k|s|s', hairpin=(5, 7))
FILL_87 = bar('s k|s|s', 's k|s|s', 's k|s|s', 'r k|t2|t3', hairpin=(0, 8))

# End of chorus 3.
FILL_99 = bar('hh k', 's k|s|s', 's k|r|t2', 's k|t3|t3')

# Break and build: crash on 2, the kick stops, snare triplets getting louder, then
# a flam and mid + floor tom together.
BREAK = bar('hh k', 'cr s k', 'hh', 'hh')
BUILD = bar('hh|r|s', 's|s|s', 's|s|s', 's|s|s', hairpin=(0, 11))
TOMS = bar('s:fl|r|t2 t3', 't2 t3|r|t2 t3', 't2 t3|r|t2 t3', 't2 t3|t3|t3')

# Outro fills and the last hit.
FILL_117 = bar('hh k|r|s', 's k|s|s', 's k|s|s', 's k|t2|t3')
FILL_121 = bar('hh k|s|s', 's k|s|s', 's k|s|s', 's k|t2|t3')
FILL_125 = bar('hh k', 'hh s k', 't1 k|r|t2', 's k|t3|t3')
END = bar('cr k', 'r', 'r', 'r')

SECTIONS = [
    ('Intro fills', [INTRO_TOMS, INTRO_SHUFFLE]),
    ('Verse 1', [CR] + [G] * 14 + [FILL_31]),
    ('Chorus 1', [CR] + [G] * 6 + [FILL_HALF] + [G] * 3 + [FILL_SWING]),
    ('Verse 2', [CR] + [G] * 6 + [FILL_HALF, CR] + [G] * 6 + [FILL_THREE]),
    ('Chorus 2', [G, G, G, FILL_BEAT4, CR, G, G, FILL_HALF, G, G, G, FILL_THREE]),
    ('Verse 3', [CR] + [G] * 6 + [FILL_BEAT4, CR, G, CR, G, G, G, FILL_86, FILL_87]),
    ('Chorus 3', [CR] + [G] * 6 + [FILL_HALF, G, G, G, FILL_99]),
    ('Break & build', [CR, G, CR, BREAK, BUILD, TOMS]),
    ('Last chorus', [CR, G, G, FILL_BEAT4, G, G, G, FILL_SWING]),
    ('Outro', [CR, G, G, FILL_117, CR, G, G, FILL_121, CR, G, G, FILL_125, END]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 113, len(measures)

START, BPM = 70.85, 150.05
BAR = 240 / BPM
def at(n):
    return round(START + (n - 1) * BAR)

score = {
    'format': 1,
    'id': 'all-i-want-for-christmas-is-you-full',
    'title': 'All I Want For Christmas Is You · Full Score',
    'difficulty': 4,
    'style': 'Pop',
    'description': ("The whole of All I Want For Christmas Is You from the first drum fill: a fast "
                    "four-on-the-floor groove with the kick and hi-hat on every beat and the snare on 2 "
                    "and 4, and eighth-note triplet fills on the snare and toms at the end of almost every "
                    "phrase, from a single triplet on 4 to whole bars of shuffle. A break and a snare build "
                    "come before the last chorus. Practise the All I Want For Christmas Is You lessons "
                    "before this one."),
    'focus': ['Four on the floor at 150', 'Eighth-note triplet fills', 'Whole-song form'],
    'tempo': {'bpm': 150, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': 'All I Want For Christmas Is You', 'artist': 'Mariah Carey', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=H05WVvkZQvk',
        'map': [
            {'t': at(1), 'section': 'Intro', 'play': 'Tom triplets, then a snare shuffle'},
            {'t': at(3), 'section': 'Verse 1', 'mark': 'A', 'play': 'Kick and hi-hat on every beat, snare on 2 and 4; triplet fill (bar 16)'},
            {'t': at(19), 'section': 'Chorus 1', 'mark': 'C', 'play': 'Triplet fill on 3 and 4 (bar 8); a bar of shuffle (bar 12)'},
            {'t': at(31), 'section': 'Verse 2', 'mark': 'A', 'play': 'Triplet fills (bars 8 and 16)'},
            {'t': at(47), 'section': 'Chorus 2', 'mark': 'C', 'play': 'A triplet fill every four bars'},
            {'t': at(59), 'section': 'Verse 3', 'mark': 'A', 'play': 'Crashes (bars 9 and 11); two-bar fill, getting louder (bars 15-16)'},
            {'t': at(75), 'section': 'Chorus 3', 'mark': 'C', 'play': 'Triplet fills (bars 8 and 12)'},
            {'t': at(87), 'section': 'Break', 'play': 'Crash on 2, the kick stops; snare triplets build, then flam and toms'},
            {'t': at(93), 'section': 'Last chorus', 'mark': 'C', 'play': 'Triplet fills (bars 4 and 8)'},
            {'t': at(101), 'section': 'Outro', 'play': 'Fills every four bars, then a last crash'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's51i-all-i-want-for-christmas-is-you-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars')
