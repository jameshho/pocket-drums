#!/usr/bin/env python3
"""Builds the Uptown Funk lessons from the full score.

Each lesson takes four bars of patterns/s29e-uptown-funk-full.json with the
hard parts of the song, so they can be practised on their own before the full
song.

    python3 tools/uptown-funk-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's29e-uptown-funk-full.json')

LESSONS = [
    dict(file='s29a-uptown-funk-verse.json', id='uptown-funk-verse',
         title='Uptown Funk · Verse Groove', difficulty=3,
         bars=[(14, "Open hi-hat on the 'and' of 4"), (16, 'First ending'), (23, 'Groove'), (24, 'Second ending')],
         focus=['Four-on-the-floor kick', "Open hi-hat on the 'and' of 4", 'Snare, snare, high tom'],
         part='Verse groove and its two endings',
         description="The verse groove puts the kick on every beat under eighth-note hi-hats, with the snare on 2 and 4. Bar 1 opens the hi-hat on the last 'and'; close it on the next 1. Bars 2 and 4 are the two endings of the verse: an open hi-hat on 3 (bar 2) or on the 'and' of 3 (bar 4), then quick snares into the high tom on the 'and' of 4, with the kick still on every beat."),
    dict(file='s29b-uptown-funk-pre-chorus.json', id='uptown-funk-pre-chorus',
         title='Uptown Funk · Pre-Chorus Build', difficulty=3,
         bars=[(28, 'Kick alone'), (29, 'Snare + floor tom'), (31, 'Snare sixteenths'), (32, 'Flam pickup')],
         focus=['Snare and floor tom together', 'Crescendo', 'Flam'],
         part='Pre-chorus build into the chorus',
         description="The pre-chorus starts with the kick alone on every beat. Then both hands play eighth notes, snare and floor tom together, getting louder; then sixteenth notes on the snare, still getting louder, with the kick on the beat. Bar 4 stops: snare + kick on 1, then a flam on 4 and a kick on its 'e' to lead into the chorus."),
    dict(file='s29c-uptown-funk-chorus.json', id='uptown-funk-chorus',
         title='Uptown Funk · Chorus', difficulty=4,
         bars=[(35, 'Crash + loose hi-hat'), (36, 'Snare sixteenths'), (43, 'Closed hi-hat'), (44, 'Hey, hey, hey')],
         focus=["Snare sixteenths from the 'and' of 3", 'Loose hi-hat', 'Flams with the kick in between'],
         part="The \"Don't believe me just watch\" chorus",
         description="The chorus plays the groove on a loose hi-hat. Every fourth bar the hands leave the hi-hat on the 'and' of 3 and play six sixteenth notes on the snare, with the kick on 4. Bar 3 is the same with a closed hi-hat. Bar 4 is the \"hey, hey, hey\": snare on 1, flams on 2, 3 and 4, and the kick on the 'and' of 1, 2 and 3 and on the 'e' of 4."),
    dict(file='s29d-uptown-funk-outro.json', id='uptown-funk-outro',
         title='Uptown Funk · Outro Fills', difficulty=4,
         bars=[(115, 'Ride groove'), (116, 'Snare run'), (120, 'Flams'), (128, 'Ending')],
         focus=['Ride groove', 'Sixteenth-note snare run', 'Ending on the crash'],
         part='The outro on the ride and its fills',
         description="The outro moves the groove to the ride. Every fourth bar ends in a fill. Bar 2: sixteenth notes on the snare on 3, then the 'e', 'and' and 'a' of 4. Bar 3: crash on 1, snare eighths, flams on 3 and 4 with the kick on the 'and' of 3 and the 'e' of 4. Bar 4 is the last bar: snare sixteenths, then the 'e' and 'a' of 2, 3 and its 'e', and crash + snare + kick on 4."),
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
