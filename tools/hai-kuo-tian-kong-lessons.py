#!/usr/bin/env python3
"""Builds the 海闊天空 lessons from the full score.

Each lesson takes four bars of patterns/s22e-hai-kuo-tian-kong-full.json with
the hard parts of the song, so they can be practised on their own before the
full song. Bar numbers are the full score's (the video's bar number minus 32).

    python3 tools/hai-kuo-tian-kong-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's22e-hai-kuo-tian-kong-full.json')

LESSONS = [
    dict(file='s22a-hai-kuo-tian-kong-verse.json', id='hai-kuo-tian-kong-verse',
         title='海闊天空 · Verse to Pre-Chorus', difficulty=2,
         bars=[(7, 'Verse, kick pickup'), (9, 'Verse end'), (10, 'Pre-chorus, cross-stick'), (11, 'Pre-chorus, snare')],
         focus=['Cross-stick on 3', "Kick on the 'and' of 2", 'Cross-stick to snare'],
         part='The end of the verse into the pre-chorus',
         description="The verse is half time: kick on 1, cross-stick on 3. Bar 1 adds a kick on the 'and' of 4, and bar 2 ends with two sixteenth hi-hats and an open hi-hat. The pre-chorus adds kicks on the 'and' of 2 and on 3, with the backbeat on 4: cross-stick in bar 3, full snare in bar 4."),
    dict(file='s22b-hai-kuo-tian-kong-build.json', id='hai-kuo-tian-kong-build',
         title='海闊天空 · Pre-Chorus Build', difficulty=3,
         bars=[(15, 'Pre-chorus'), (16, 'Kick pair'), (17, 'Snare + floor-tom stabs'), (18, 'Into the chorus')],
         focus=["Kick on 3 and the 'a' of 3", 'Crash on the off-beat', 'Snare + floor-tom stabs'],
         part='The build at the end of the pre-chorus',
         description="The last four bars of the pre-chorus. Bar 2 adds a kick on the 'a' of 3. Bars 3 and 4 put the crash on 1 and on the 'and' of 2: bar 3 ends with snare + floor tom on the 'and' of 3 and on 4, and bar 4 ends with two sixteenth kicks, the snare on 4 and an open hi-hat into the chorus."),
    dict(file='s22c-hai-kuo-tian-kong-chorus.json', id='hai-kuo-tian-kong-chorus',
         title='海闊天空 · Chorus & Open Hi-Hats', difficulty=3,
         bars=[(22, 'Sixteenth hi-hat chorus'), (28, 'Open hi-hats + fill'), (32, 'Snare sixteenths'), (39, 'Chorus end')],
         focus=['Sixteenth-note hi-hat', 'Open hi-hat eighths', 'Syncopated kicks'],
         part='Choruses and the fills between them',
         description="Bar 1 is the chorus groove with sixteenth hi-hats, ending on an open hi-hat. Bar 2 opens the hi-hat on beats 2 and 3 and ends with snare, snare, high tom. Bar 3 ends with four sixteenths on the snare. Bar 4 is the end of the second chorus: a quarter hi-hat on 3, kicks on 3 and the 'a' of 3, and a kick on the 'and' of 4 after the snare."),
    dict(file='s22d-hai-kuo-tian-kong-fills.json', id='hai-kuo-tian-kong-fills',
         title='海闊天空 · Last-Chorus Fills', difficulty=4,
         bars=[(44, 'Break fill'), (55, 'Linear fill'), (59, 'Tom + kick fill'), (63, 'Triplet fill')],
         focus=['Snare + floor-tom eighths', 'Snare and kick sixteenths', 'Sixteenth-note triplets'],
         part='The fills in the break and the last chorus',
         description="Four fills. Bar 1 brings the drums back after the break: snare + floor tom on the 'and' of 1, 2 and the 'and' of 2, then snares on 3, 4 and the 'and' of 4. Bar 2 slips snares between the hi-hats (the 'e' of 1, the 'a' of 2, the 'and' of 3) and ends with four snare sixteenths. Bar 3 plays snare, high tom and floor tom on each beat with two kicks after each, then two snare + floor-tom hits. Bar 4 ends with two beats of sixteenth-note triplets on the snare, getting louder, finishing on the high tom."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m.pop('dynamic', None)
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        bars[0]['dynamic'] = 'mf'
        out = {
            'format': 1, 'id': L['id'], 'title': L['title'], 'difficulty': L['difficulty'],
            'style': full['style'], 'description': L['description'], 'focus': L['focus'],
            'tempo': full['tempo'], 'timeSignature': full['timeSignature'],
            'measures': bars,
            'song': {k: full['song'][k] for k in ('title', 'artist', 'video')} | {'part': L['part']},
        }
        with open(os.path.join(ROOT, 'patterns', L['file']), 'w') as f:
            json.dump(out, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print('wrote', L['file'])


if __name__ == '__main__':
    main()
