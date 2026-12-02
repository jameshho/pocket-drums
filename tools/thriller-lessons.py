#!/usr/bin/env python3
"""Builds the Thriller lessons from the full score.

Each lesson takes four bars of patterns/s08f-thriller-full.json with parts of
the song that the Thriller drill (s08, the build fill and the chorus hits)
does not cover, so they can be practised on their own before the full song.

    python3 tools/thriller-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's08f-thriller-full.json')

LESSONS = [
    dict(file='s08b-thriller-intro.json', id='thriller-intro',
         title='Thriller · Intro & Stabs', difficulty=3,
         bars=[(1, 'Pickup'), (2, 'Hi-hats'), (11, 'Stabs'), (12, 'Stab fill')],
         focus=["Sixteenth-note pickup (1, 'e', 'a')", 'Dotted-eighth crash stab', 'Snare sixteenths on 3 and 4'],
         part='The pickup at the start and the band hits',
         description="How the drums come in. Bar 1 starts with snare + floor tom on 1 and the kick on the 'e' and the 'a', then hi-hat quarters. Bar 2 is hi-hat quarters with the kick on 1 and 3. Bar 3 is a crash stab on 1 and on the 'a' of 1, then silence. Bar 4 plays crash + kick on 1, 2 and 3, then sixteenth notes on the snare."),
    dict(file='s08c-thriller-fills.json', id='thriller-fills',
         title='Thriller · Groove Fills', difficulty=3,
         bars=[(19, 'Groove'), (20, 'Fill 1'), (28, 'Fill 2'), (44, 'Fill 3')],
         focus=['Groove for two beats, fill for two', 'Snare sixteenths into a tom', 'Getting back to the groove'],
         part='The fills at the end of the interlude, the verse and the first chorus',
         description="The groove keeps the kick on 1 and 3 and the snare on 2 and 4. Each fill keeps the groove for beats 1 and 2 and fills beats 3 and 4: two snare sixteenths on the 'and' and 'a' of 3, a snare on 4 and a high tom on its 'and' (bar 2); the snare on the 'and' of 3, two sixteenths on 4 and the high tom again (bar 3); a high tom on the 'and' of 3, two snares, then the floor tom (bar 4)."),
    dict(file='s08d-thriller-bridge.json', id='thriller-bridge',
         title='Thriller · Bridge', difficulty=3,
         bars=[(73, 'Crash + snare on 4'), (74, 'Crash groove'), (82, 'Crash groove'), (83, 'Bridge build')],
         focus=['Riding on the crash', 'Crash + snare on beat 4', "Snare on 4, the 'e' and the 'a'"],
         part='Into the bridge, and its build fill',
         description="The bridge moves the eighth notes from the hi-hat to the crash. Bar 1 ends with crash + snare on 4, which leads in. Bar 4 is the bridge build: five eighth notes on snare + floor tom, then the snare on 4, its 'e' and its 'a'. Don't play the snare on the 'and' of 4."),
    dict(file='s08e-thriller-coda.json', id='thriller-coda',
         title='Thriller · Coda', difficulty=4,
         bars=[(107, 'Coda hits'), (108, 'Tom fill'), (109, 'Build'), (110, 'Last chorus')],
         focus=['Hits with a rest on 3', 'Snare → toms → snare fill', 'Build into the crash'],
         part='The coda into the last chorus',
         description="The coda after the last chorus. Bar 1: crash + kick on 1, snare on 2, crash + kick on the 'and' of 2, rest on 3, then snare + floor tom on 4. Bar 2 is a tom fill with no kick: snare, high tom, mid tom, snare, mid tom, floor tom, snare on 4. Bar 3 is the build (crash, five snare + floor-tom eighths, four snare sixteenths), into the last chorus on bar 4."),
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
