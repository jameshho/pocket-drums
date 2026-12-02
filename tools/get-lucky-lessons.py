#!/usr/bin/env python3
"""Builds the Get Lucky lessons from the full score.

Each lesson takes four bars of patterns/s05f-get-lucky-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3 tools/get-lucky-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's05f-get-lucky-full.json')

LESSONS = [
    dict(file='s05b-get-lucky-ride-intro.json', id='get-lucky-ride-intro',
         title='Get Lucky · Ride Intro', difficulty=2,
         bars=[(1, 'Crash + ride groove'), (2, 'Ride groove'), (7, 'Ride groove'), (8, 'Snare-tom pickup')],
         focus=['Eighth notes on the ride', "Two sixteenths on the 'and' of 3", "High tom on the 'and' of 4"],
         part='Intro on the ride and its pickup',
         description="The intro plays the groove on the ride: kick on 1 and 3, snare on 2 and 4. Bar 4 ends the phrase with a pickup: after the kick on 3, two sixteenth notes on the snare, the snare on 4 and the high tom on the 'and' of 4. Keep the ride steady right up to the fill."),
    dict(file='s05c-get-lucky-verse-run.json', id='get-lucky-verse-run',
         title='Get Lucky · Verse Snare Run', difficulty=3,
         bars=[(9, 'Crash + groove'), (10, 'Groove'), (15, 'Groove'), (16, 'Snare run')],
         focus=['Four sixteenths on the snare', 'High tom to finish', 'Back to the crash on 1'],
         part='Verse groove and the snare run at the end of the verse',
         description="The verse groove on the hi-hat, with a crash on bar 1. Bar 4 ends the verse with a longer run: after the kick on 3, four sixteenth notes on the snare from the 'and' of 3, then the high tom on the 'and' of 4. Land on the crash when the lesson starts again."),
    dict(file='s05d-get-lucky-tom-pickups.json', id='get-lucky-tom-pickups',
         title='Get Lucky · Tom Pickups', difficulty=3,
         bars=[(32, 'Snare-tom pickup'), (33, 'Crash + groove'), (39, 'Groove'), (40, 'Tom pickup')],
         focus=["High tom on the 'and' of 3", 'Snare to floor tom', 'Two different pickups'],
         part='The pickups in the chorus and into the second verse',
         description="Two of the song's pickups. Bar 1 is the chorus pickup: two sixteenths on the snare, the snare on 4 and the high tom on the 'and'. Bar 2 lands on the crash. Bar 4 goes the other way round the kit: the high tom on the 'and' of 3, two sixteenths on the snare on 4, then the floor tom on the 'and'."),
    dict(file='s05e-get-lucky-breakdown.json', id='get-lucky-breakdown',
         title='Get Lucky · Breakdown', difficulty=3,
         bars=[(66, 'Hi-hat on 2 and 4'), (67, 'Hi-hat on 2 and 4'), (68, 'Fill back in'), (69, 'Crash + ride')],
         focus=['Counting the rests', 'Fill from silence', 'Moving to the ride'],
         part='The breakdown and the fill back into the groove',
         description="In the breakdown the drums almost stop: only the hi-hat on 2 and 4, and nothing on the kick. Count every beat. Bar 3 brings the band back with a fill: snare on 3 and its 'and', two sixteenths on 4 and the high tom on the 'and'. Bar 4 lands on the crash and moves to the ride groove."),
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
