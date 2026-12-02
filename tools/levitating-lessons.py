#!/usr/bin/env python3
"""Builds the Levitating prep lessons from the full score.

Each lesson takes four bars of patterns/s02f-levitating-full.json that are new
compared with the earlier lessons, so they can be practised on their own
before the full song.

    python3 tools/levitating-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's02f-levitating-full.json')

LESSONS = [
    dict(file='s02b-levitating-rest-and-pickup.json', id='levitating-rest-and-pickup',
         title='Levitating · Rest & Pickup', difficulty=2,
         bars=[(22, 'End of chorus'), (25, 'Rest'), (26, 'Pickup'), (27, 'Back in')],
         focus=['Counting a silent bar', 'Snare + floor-tom pickup', 'Coming back in on the crash'],
         part='End of the first chorus into verse 2',
         description="The end of the first chorus and the way back into verse 2. Bar 1 ends with snare + floor tom on the 'and' of 3 and on 4. Then the drums stop: count bar 2 out loud, play the pickup on the 'and' of 3 and on 4 in bar 3, and come back in with the crash on bar 4."),
    dict(file='s02c-levitating-ride-walk-down.json', id='levitating-ride-walk-down',
         title='Levitating · Ride & Walk-Down', difficulty=2,
         bars=[(53, 'Ride groove'), (54, 'Tom walk-down'), (57, 'Ride groove'), (58, 'Build')],
         focus=['Ride cymbal groove', 'High → mid → floor tom walk-down', 'Snare + floor-tom build'],
         part='Post-chorus ride groove',
         description="The post-chorus moves the groove to the ride. Bar 2 ends with a walk down the toms (high, mid, floor) on the last three eighth notes. Bar 4 ends with three snare + floor-tom hits, getting louder, into the bridge."),
    dict(file='s02d-levitating-bridge-build.json', id='levitating-bridge-build',
         title='Levitating · Bridge Fill & Long Build', difficulty=3,
         bars=[(61, 'Bridge groove'), (62, 'Fill'), (65, 'Bridge groove'), (66, 'Long build')],
         focus=['Snare → toms fill', 'Seven-note build', 'Even crescendo'],
         part='The bridge and its long build',
         description="The bridge. Bar 2 ends with snare, high tom, mid tom on the last three eighth notes. Bar 4 is the long build: one hi-hat, then seven eighth notes on snare + floor tom, getting louder all the way to the half-time section."),
    dict(file='s02e-levitating-half-time.json', id='levitating-half-time',
         title='Levitating · Half-Time & Drums Out', difficulty=3,
         bars=[(69, 'Half-time'), (70, 'Half-time end'), (74, 'Drums out'), (75, 'Back in on the ride')],
         focus=['Half-time feel (snare on 3)', 'Counting a silent bar', 'Crash + ride re-entry'],
         part='Half-time pre-chorus, drums out, then the ride',
         description="The last pre-chorus is in half time: kick on 1, snare on 3. Bar 2 ends with hi-hat + snare on 4. The drums then stop for the chorus (bar 3 is silent: keep counting), and come back on bar 4 with a crash and the ride groove."),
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
