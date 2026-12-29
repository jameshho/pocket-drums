#!/usr/bin/env python3.13
"""Builds the Uptown Funk lessons from the full score.

Each lesson takes four bars of patterns/s29g-uptown-funk-full.json with the
hard parts of the song, so they can be practised on their own before the full
song.

    python3.13 tools/uptown-funk-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's29g-uptown-funk-full.json')

LESSONS = [
    dict(file='s29a-uptown-funk-verse.json', id='uptown-funk-verse',
         title='Uptown Funk · Verse Groove', difficulty=3,
         bars=[(13, 'Groove'), (14, "Open hi-hat on the 'and' of 4"), (15, 'Groove'), (16, 'Verse ending')],
         focus=['Four-on-the-floor kick', "Open hi-hat on the 'and' of 4", 'Snare run into the high tom'],
         part='Verse groove and its ending',
         description="The verse groove puts the kick on every beat under eighth-note hi-hats, with the snare on 2 and 4. Bar 2 opens the hi-hat on the last 'and'; close it on the next 1. Bar 4 ends the first half of the verse: an open hi-hat on 3, then the snare on its 'and', on 4 and on the 'e' of 4, and the high tom on the 'and' of 4, with the kick still on every beat."),
    dict(file='s29b-uptown-funk-pre-chorus.json', id='uptown-funk-pre-chorus',
         title='Uptown Funk · Pre-Chorus Build', difficulty=3,
         bars=[(29, 'Snare + floor tom'), (30, 'Louder'), (31, 'Snare sixteenths'), (32, 'Flam pickup')],
         focus=['Snare and floor tom together', 'Crescendo', 'Flam'],
         part='Pre-chorus build into the chorus',
         description="The second half of the pre-chorus build. Both hands play eighth notes, snare and floor tom together, with the kick on every beat, getting louder over two bars; then sixteenth notes on the snare, still getting louder. Bar 4 stops: snare + kick on 1, then a flam on 4 and a kick on its 'e' to lead into the chorus."),
    dict(file='s29c-uptown-funk-chorus.json', id='uptown-funk-chorus',
         title='Uptown Funk · Chorus', difficulty=3,
         bars=[(33, 'Crash + loose hi-hat'), (34, 'Loose hi-hat'), (35, 'Crash'), (36, 'Snare sixteenths')],
         focus=['Loose hi-hat', "Snare sixteenths from the 'and' of 3", 'Four-on-the-floor kick'],
         part="The start of the \"Don't believe me just watch\" chorus",
         description="The chorus plays the groove on a loose, half-open hi-hat, with the kick on every beat and the snare on 2 and 4. Bars 1 and 3 start with a crash. In bar 4 the hands leave the hi-hat on the 'and' of 3 and play six sixteenth notes on the snare, with the kick on 4."),
    dict(file='s29d-uptown-funk-hey-hey-hey.json', id='uptown-funk-hey-hey-hey',
         title='Uptown Funk · Hey, Hey, Hey', difficulty=4,
         bars=[(41, 'Closed hi-hat, snare sixteenths'), (42, 'Snare sixteenths'), (43, 'Snare sixteenths'), (44, 'Hey, hey, hey')],
         focus=["Snare sixteenths from the 'and' of 3", 'Closed hi-hat', 'Flams with the kick in between'],
         part='The end of the chorus and the "hey, hey, hey" flams',
         description="The end of the chorus closes the hi-hat and plays the snare run in every bar: hi-hat eighths with the kick on every beat and the snare on 2, then six sixteenth notes on the snare from the 'and' of 3, with the kick on 4. Bar 4 is the \"hey, hey, hey\": snare on 1, flams on 2, 3 and 4, and the kick on the 'and' of 1, 2 and 3 and on the 'e' of 4."),
    dict(file='s29e-uptown-funk-outro.json', id='uptown-funk-outro',
         title='Uptown Funk · Outro Ride & Flams', difficulty=4,
         bars=[(117, 'Crash + ride groove'), (118, 'Ride groove'), (119, 'Ride groove'), (120, 'Snare and flam fill')],
         focus=['Ride groove', 'Snare eighths into flams', 'Kick between the flams'],
         part='The outro on the ride and its flam fill',
         description="The outro moves the groove to the ride: ride eighths, the kick on every beat and the snare on 2 and 4, with a crash on 1 of bar 1. Bar 4 is the fill: crash + kick on 1, snare on its 'and', on 2 and on the 'and' of 2, then flams on 3 and 4 with the kick on the 'and' of 3 and the 'e' of 4."),
    dict(file='s29f-uptown-funk-ending.json', id='uptown-funk-ending',
         title='Uptown Funk · Ending', difficulty=4,
         bars=[(125, 'Crash + ride groove'), (126, 'Ride groove'), (127, 'Ride groove'), (128, 'Last bar')],
         focus=['Ride groove', 'Snare run with rests', 'Ending on the crash'],
         part='The last four bars of the song',
         description="The last four bars of the song: three bars of the ride groove, with a crash on 1 of bar 1, then the last bar with no kick until the end. Snare sixteenths on beat 1, then the 'e' and 'a' of 2, 3 and its 'e', and crash + snare + kick together on 4."),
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
