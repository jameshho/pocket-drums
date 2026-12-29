#!/usr/bin/env python3.13
"""Builds the Levitating lessons from the full score.

Each lesson is four bars in a row of patterns/s02f-levitating-full.json, a real
passage of the song, labelled "(bar N)" so the app can play it along with the
recording. The lessons are in song order. The first one (s02, the pre-chorus
build) used to be written by tools/song-path.py; this script now writes it.

    python3.13 tools/levitating-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's02f-levitating-full.json')

LESSONS = [
    dict(file='s02-levitating-build-up.json', id='levitating-build-up',
         title='Levitating · Build-Up', difficulty=2,
         bars=[(11, 'Pre-chorus'), (12, "Extra snare"), (13, 'Crash'), (14, 'Build')],
         focus=['Song groove', 'Snare + floor-tom build', 'Crash hits on the "and" of 3 and on 4'],
         part='The pre-chorus and the build into the chorus',
         description="The first pre-chorus. Bars 1 and 3 start with a crash, and bar 2 has an extra snare on the 'and' of 3. Bar 4 is the build into the chorus: crash and kick on 1, then four eighth notes on snare + floor tom together, getting louder, ending with crash + snare on the 'and' of 3 and on 4."),
    dict(file='s02b-levitating-rest-and-pickup.json', id='levitating-rest-and-pickup',
         title='Levitating · Rest & Pickup', difficulty=2,
         bars=[(24, 'Rest'), (25, 'Rest'), (26, 'Pickup'), (27, 'Back in')],
         focus=['Counting silent bars', 'Snare + floor-tom pickup', 'Coming back in on the crash'],
         part='The way back into verse 2',
         description="Verse 2 starts with the drums out. Bars 1 and 2 are silent: count them out loud. Bar 3 stays silent until the pickup, snare + floor tom on the 'and' of 3 and on 4. Bar 4 comes back in with the crash and the groove."),
    dict(file='s02c-levitating-ride-walk-down.json', id='levitating-ride-walk-down',
         title='Levitating · Ride & Walk-Down', difficulty=2,
         bars=[(51, 'Crash + ride'), (52, 'Ride groove'), (53, 'Crash + ride'), (54, 'Tom walk-down')],
         focus=['Ride cymbal groove', "Extra snare on the 'and' of 3", 'High → mid → floor tom walk-down'],
         part='The start of the post-chorus, on the ride',
         description="The post-chorus moves the groove to the ride, with a crash on bars 1 and 3 and the extra snare on the 'and' of 3 in bar 2. Bar 4 ends with a walk down the toms on the last three eighth notes: high tom on the 'and' of 3, mid tom on 4, floor tom on the 'and' of 4."),
    dict(file='s02d-levitating-bridge-build.json', id='levitating-bridge-build',
         title='Levitating · Bridge & Long Build', difficulty=3,
         bars=[(63, 'Crash'), (64, 'Bridge groove'), (65, 'Bridge groove'), (66, 'Long build')],
         focus=['Backbeat without the extra snare', 'Seven-note build', 'Even crescendo'],
         part='The second half of the bridge and its long build',
         description="The second half of the bridge. Its groove has no extra snare, just the snare on 2 and 4, with a crash on bar 1. Bar 4 is the long build: hi-hat and kick on 1, then seven eighth notes on snare + floor tom, getting louder all the way into the half-time section."),
    dict(file='s02e-levitating-half-time.json', id='levitating-half-time',
         title='Levitating · Half-Time Pre-Chorus', difficulty=2,
         bars=[(67, 'Half-time'), (68, 'Half-time'), (69, 'Half-time'), (70, 'Half-time end')],
         focus=['Half-time feel (snare on 3)', 'Kick on 1 only', 'Hi-hat + snare on 4 to finish'],
         part='The half-time pre-chorus, before the drums drop out',
         description="The last pre-chorus is in half time: kick on 1 and snare on 3, with the hi-hat eighths at the same speed as before. Bar 1 starts with a crash. Bar 4 adds hi-hat + snare on 4, the last hit before the drums stop for the chorus."),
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
