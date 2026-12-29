#!/usr/bin/env python3.13
"""Builds the Get Lucky lessons from the full score.

Each lesson is four bars in a row of patterns/s05f-get-lucky-full.json, a real
passage of the song, labelled "(bar N)" so the app can play it along with the
recording. The phrase pickup (s05) used to be written by tools/song-path.py;
this script now writes it.

    python3.13 tools/get-lucky-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's05f-get-lucky-full.json')

LESSONS = [
    dict(file='s05b-get-lucky-ride-intro.json', id='get-lucky-ride-intro',
         title='Get Lucky · Ride Intro', difficulty=2,
         bars=[(5, 'Ride groove'), (6, 'Ride groove'), (7, 'Ride groove'), (8, 'Snare-tom pickup')],
         focus=['Eighth notes on the ride', "Two sixteenths on the 'and' of 3", "High tom on the 'and' of 4"],
         part='The end of the intro on the ride, and its pickup',
         description="The second half of the intro, with the groove on the ride: kick on 1 and 3, snare on 2 and 4. Bar 4 ends the intro with a pickup: after the kick on 3, two sixteenth notes on the snare on the 'and' and 'a' of 3, the snare on 4 and the high tom on the 'and' of 4. Keep the ride steady right up to the fill."),
    dict(file='s05c-get-lucky-verse-run.json', id='get-lucky-verse-run',
         title='Get Lucky · Verse Snare Run', difficulty=3,
         bars=[(13, 'Groove'), (14, 'Groove'), (15, 'Groove'), (16, 'Snare run')],
         focus=['Four sixteenths on the snare', 'High tom to finish', 'Hi-hat groove'],
         part='The end of verse 1 and its snare run',
         description="The end of verse 1: three bars of the groove on the hi-hat, kick on 1 and 3 and snare on 2 and 4. Bar 4 ends the verse with a longer run: after the kick on 3, four sixteenth notes on the snare from the 'and' of 3, then the high tom on the 'and' of 4."),
    dict(file='s05-get-lucky-pickup.json', id='get-lucky-pickup',
         title='Get Lucky · Phrase Pickup', difficulty=2,
         bars=[(21, 'Crash + groove'), (22, 'Groove'), (23, 'Groove'), (24, 'Pickup')],
         focus=['Song groove at 116 BPM', 'Phrase pickup fill', "Snare on the 'and' of 3 and on 4"],
         part='The end of the pre-chorus and its pickup',
         description="The second half of the pre-chorus: a crash on bar 1, then the groove, and the pickup that ends the phrase. Bar 4: after the kick on 3, the snare on the 'and' of 3 and on 4, then two sixteenths on the 'and' and 'a' of 4. It's the same fill as Pickup, but faster. Keep the groove relaxed and even."),
    dict(file='s05d-get-lucky-tom-pickups.json', id='get-lucky-tom-pickups',
         title='Get Lucky · Interlude Tom Pickup', difficulty=3,
         bars=[(37, 'Crash + groove'), (38, 'Groove'), (39, 'Groove'), (40, 'Tom pickup')],
         focus=["High tom on the 'and' of 3", 'Two snare sixteenths on 4', "Floor tom on the 'and' of 4"],
         part='The interlude and the tom pickup into verse 2',
         description="The short interlude after the first chorus: a crash on bar 1, then the groove. Bar 4 is a pickup that goes round the kit: after the kick on 3, the high tom on the 'and' of 3, two sixteenth notes on the snare on 4, then the floor tom on the 'and' of 4, leading into verse 2."),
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
