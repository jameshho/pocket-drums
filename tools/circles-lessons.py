#!/usr/bin/env python3
"""Builds the Circles lessons from the full score.

Each lesson takes four bars of patterns/s37e-circles-full.json with the hard
parts of the song, so they can be practised on their own before the full song.

    python3 tools/circles-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's37e-circles-full.json')

LESSONS = [
    dict(file='s37a-circles-verses.json', id='circles-verses',
         title='Circles · Verses', difficulty=1,
         bars=[(9, 'Crash + kick on every beat'), (16, 'Kick on every beat'), (41, 'Crash + kicks, snare on 4'), (44, 'Backbeat, rest on 4')],
         focus=['Kick on every beat', 'Snare on 2 and 4 in quarters', 'Counting a rest'],
         part='The two verse openings',
         description="The verses start sparse. Bars 1 and 2 are the first verse: a crash with the kick on 1, then the kick alone on every beat. Bars 3 and 4 are the second verse: crash and kick on 1, kicks on 2 and 3 and a snare on 4, then kick on 1 and 3 and snare on 2, with a rest on 4. Keep the quarters even and count the rest."),
    dict(file='s37b-circles-groove.json', id='circles-groove',
         title='Circles · Groove & Snare Fill', difficulty=1,
         bars=[(1, 'Crash + groove'), (2, 'Groove'), (7, 'Groove'), (8, 'Three-snare fill')],
         focus=['Eighth-note hi-hat', 'Kick 1 and 3, snare 2 and 4', "Snare on the 'and' of 3, 4 and the 'and' of 4"],
         part='Intro groove and the fill at the end of each phrase',
         description="The song's groove: eighth notes on the hi-hat, the kick on 1 and 3 and the snare on 2 and 4, with a crash on the first bar of each phrase. Bar 4 is the fill: play the groove up to the hi-hat and kick on 3, then three snares on the 'and' of 3, 4 and the 'and' of 4, and land on the crash."),
    dict(file='s37c-circles-chorus-fills.json', id='circles-chorus-fills',
         title='Circles · Chorus Fills', difficulty=2,
         bars=[(31, 'Groove'), (32, 'Snare, snare, high tom'), (39, 'Groove'), (40, 'Snare + floor tom')],
         focus=['Moving from snare to high tom', 'Snare and floor tom together', 'Landing on the crash'],
         part='The fills in the middle and at the end of the chorus',
         description="The chorus has two fills, both on the 'and' of 3, 4 and the 'and' of 4. Bar 2: snare, snare, then the high tom. Bar 4: snare and floor tom together, both hands, three times. Keep the kick on 3 under the first note of each fill, and come back in on the crash."),
    dict(file='s37d-circles-bridge.json', id='circles-bridge',
         title='Circles · Fill, Bridge & Pickup', difficulty=2,
         bars=[(56, 'Fill after a rest'), (57, 'Crash + groove'), (80, 'Snare pickup'), (81, 'Crash + groove')],
         focus=['Starting a fill after a rest', 'Snare pickup from the bridge', 'Crash on the 1'],
         part='The fill into the second chorus and the pickup into the last chorus',
         description="Bar 1 is the fill into the second chorus: kick on 1, rest on 2, then snare, high tom and two snare + floor tom hits from beat 3. Bar 3 is the end of the bridge, where the drums have been out or playing only the hi-hat: rest to the 'and' of 3, then three snares on the 'and' of 3, 4 and the 'and' of 4. Both land on a crash and the groove."),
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
