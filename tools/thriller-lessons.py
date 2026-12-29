#!/usr/bin/env python3.13
"""Builds the Thriller lessons from the full score.

Each lesson is four bars in a row of patterns/s08f-thriller-full.json, a real
passage of the song, labelled "(bar N)" so the app can play it along with the
recording. The lessons are in song order. The chorus hits (s08) used to be
written by tools/song-path.py; this script now writes them.

    python3.13 tools/thriller-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's08f-thriller-full.json')

LESSONS = [
    dict(file='s08a-thriller-drums-in.json', id='thriller-drums-in',
         title='Thriller · Drums In', difficulty=2,
         bars=[(1, 'Pickup'), (2, 'Hi-hat quarters'), (3, 'Hi-hat eighths'), (4, 'Hi-hat eighths')],
         focus=["Sixteenth-note pickup (1, 'e', 'a')", 'Hi-hat quarters, then eighths', 'Kick on 1 and 3, no snare'],
         part='How the drums come in',
         description="How the drums come in. Bar 1 starts with snare + floor tom on 1 and the kick on the 'e' and the 'a', then hi-hat quarters on 2, 3 and 4 with the kick on 3. Bar 2 is hi-hat quarters with the kick on 1 and 3. Bars 3 and 4 move to hi-hat eighths, still with no snare."),
    dict(file='s08b-thriller-intro.json', id='thriller-intro',
         title='Thriller · Intro Stabs', difficulty=3,
         bars=[(11, 'Stabs'), (12, 'Stab fill'), (13, 'Crash + groove'), (14, 'Groove')],
         focus=['Dotted-eighth crash stab', 'Crash + kick on 1, 2 and 3', 'Snare sixteenths into the groove'],
         part='The band hits and the start of the groove',
         description="The band hits at the end of the intro. Bar 1 is two crash + kick stabs, on 1 and on the 'a' of 1, then silence. Bar 2 plays crash + kick on 1, 2 and 3, then the snare on the 'and' and 'a' of 3, on 4, and on the 'and' and 'a' of 4. Bar 3 lands on the crash and the groove starts, with the snare on 2 and 4 for the first time."),
    dict(file='s08c-thriller-fills.json', id='thriller-fills',
         title='Thriller · Interlude Fill', difficulty=3,
         bars=[(17, 'Groove'), (18, 'Groove'), (19, 'Groove'), (20, 'Fill')],
         focus=['Groove until beat 3, then the fill', "Snare sixteenths on the 'and' and 'a' of 3", 'High tom into the verse crash'],
         part='The interlude and its fill into verse 1',
         description="The interlude before verse 1: three bars of the groove, kick on 1 and 3 and snare on 2 and 4. Bar 4 keeps the groove up to beat 3, then fills: two snare sixteenths on the 'and' and 'a' of 3, the snare on 4 and the high tom on its 'and'. It's the song's most common fill and comes back in the second interlude and the outro."),
    dict(file='s08-thriller-chorus-hits.json', id='thriller-chorus-hits',
         title='Thriller · Chorus Hits', difficulty=3,
         bars=[(35, 'Pre-chorus'), (36, 'Build fill'), (37, 'Chorus'), (38, 'Hits')],
         focus=['Snare + floor-tom build', 'Sixteenths into the chorus', 'Chorus hits'],
         part='The build fill and the chorus hits',
         description="The end of the pre-chorus into the chorus. After a bar of groove comes the build fill: hi-hat and kick on 1, five eighth notes on the snare and floor tom together, then four sixteenths on the snare on beat 4. The chorus starts on the crash, and its second bar is the chorus hits: crash on 1, 2 and 3 with the kick on 1 and 3 and the snare on 2, then hi-hat and snare on 4."),
    dict(file='s08d-thriller-bridge.json', id='thriller-bridge',
         title='Thriller · Bridge', difficulty=3,
         bars=[(80, 'Crash groove'), (81, 'Crash groove'), (82, 'Crash groove'), (83, 'Bridge build')],
         focus=['Riding on the crash', 'Snare + floor-tom build', "Snare on 4, the 'e' and the 'a'"],
         part='The end of the bridge and its build',
         description="The end of the bridge, which moves the eighth notes from the hi-hat to the crash, with the kick on 1 and 3 and the snare on 2 and 4. Bar 4 is the bridge build: crash and kick on 1, five eighth notes on snare + floor tom, then the snare on 4, its 'e' and its 'a'. Don't play the snare on the 'and' of 4."),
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
        ns = [n for n, _ in L['bars']]
        assert ns == list(range(ns[0], ns[0] + len(ns))), f"{L['id']}: bars must be in a row"
        bars = []
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        # The dynamic in force at the first bar (later changes stay on their own bars).
        bars[0]['dynamic'] = next((m['dynamic'] for m in reversed(ms[:ns[0]]) if 'dynamic' in m), 'mf')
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
