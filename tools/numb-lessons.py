#!/usr/bin/env python3.13
"""Builds the Numb lessons from the full score.

Each lesson takes four bars in a row of patterns/s59i-numb-full.json with the
hard parts of the song, so they can be practised on their own before the full
song.

    python3.13 tools/numb-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's59i-numb-full.json')

LESSONS = [
    dict(file='s59a-numb-intro.json', id='numb-intro',
         title='Numb · Intro Groove', difficulty=2,
         bars=[(2, 'Crash, open hi-hats'), (3, "Kick on the 'e' of 4"), (4, "Crash, kick on the 'e' of 4"),
               (5, 'Crash and snare on 4')],
         focus=["Snare on the 'a' of 1", "Kick on the 'and' of 2 and of 3", "Kick on the 'e' of 4"],
         part='Intro: the main groove',
         description="The groove the whole song is built on, on open hi-hats. Kick on 1, the 'and' of 2 and "
                     "the 'and' of 3; snare on the 'a' of 1, a sixteenth before 2, and on 4. Bars 2 and 3 add a "
                     "kick on the 'e' of 4. Bar 4 ends on a crash and snare on 4."),
    dict(file='s59b-numb-verse.json', id='numb-verse',
         title='Numb · Cross-Stick Verse', difficulty=2,
         bars=[(6, 'Crash, cross-stick'), (7, "Kick on the 'e' of 3"), (8, 'Cross-stick groove'),
               (9, "Kick on the 'e' of 3")],
         focus=['Cross-stick', "Cross-stick on the 'a' of 1 and on 4", "Kick on the 'e' and the 'and' of 3"],
         part='Verse 1: the cross-stick groove',
         description="The same groove on a closed hi-hat, with a cross-stick in place of the snare: on the 'a' "
                     "of 1 and on 4. Bars 2 and 4 add a kick on the 'e' of 3, so beat 3 has a hi-hat, then two "
                     "kicks a sixteenth apart."),
    dict(file='s59c-numb-chorus-fill.json', id='numb-chorus-fill',
         title='Numb · Chorus Fill', difficulty=3,
         bars=[(24, 'Crash, open hi-hats'), (25, "Kick on the 'e' of 4"), (26, "Crash, kick on the 'e' of 4"),
               (27, 'Snare sixteenths on 4')],
         focus=['Groove on open hi-hats', "Kick on the 'e' of 4", 'Four snare sixteenths'],
         part='End of chorus 1: the snare fill',
         description="The chorus groove on open hi-hats with a crash every other bar, then the fill: four snare "
                     "sixteenths on beat 4. The next verse starts with a crash."),
    dict(file='s59d-numb-verse-fill.json', id='numb-verse-fill',
         title='Numb · Verse Fill', difficulty=3,
         bars=[(32, 'Snare groove'), (33, "Kick on the 'e' of 3"), (34, "Kick on the 'e' of 3"),
               (35, 'Snare eighth and two sixteenths')],
         focus=["Snare on the 'a' of 1 and on 4", "Kick on the 'e' and the 'and' of 3", 'A snare eighth and two sixteenths'],
         part='Verse 2: the snare groove and fill',
         description="Verse 2 plays the groove with the snare instead of the cross-stick. Bars 2 to 4 add the "
                     "kick on the 'e' of 3. Bar 4 ends with a snare eighth and two sixteenths on 4."),
    dict(file='s59e-numb-tom-fill.json', id='numb-tom-fill',
         title='Numb · High-Tom Fill', difficulty=3,
         bars=[(48, 'Crash, open hi-hats'), (49, "Kick on the 'e' of 4"), (50, "Kick on the 'e' of 4"),
               (51, 'Snare and high-tom fill')],
         focus=['Groove on open hi-hats', "High tom on the 'and' of 3", 'Two snare sixteenths and a high tom'],
         part='End of chorus 2: the high-tom fill',
         description="Three bars of the chorus groove, then the fill. Bar 4 starts like the groove on a closed "
                     "hi-hat, puts a high tom on the 'and' of 3, then plays two snare sixteenths and a high tom "
                     "on 4."),
    dict(file='s59f-numb-bridge.json', id='numb-bridge',
         title='Numb · Bridge', difficulty=3,
         bars=[(52, 'Crash, no hi-hat on the and'), (53, "Kick on the 'e' of 4"), (54, 'Snare on 2 as well'),
               (55, "Kick on the 'e' of 4")],
         focus=['Crash eighths', "Snare on the 'a' of 1 and on 2", "Kick on the 'e' of 4"],
         part='The bridge on the crash',
         description="The bridge moves the right hand to the crash and adds a snare on 2, right after the snare "
                     "on the 'a' of 1. Bar 1 leaves out the crash on the 'and' of 1. Bars 2 and 4 put the kick "
                     "on the 'e' of 4."),
    dict(file='s59g-numb-bridge-fill.json', id='numb-bridge-fill',
         title='Numb · Bridge Fill', difficulty=3,
         bars=[(57, 'Bridge groove'), (58, "Kick on the 'e' of 4"), (59, "Kick on the 'e' of 4"),
               (60, 'Fill down the toms')],
         focus=['Crash eighths', 'Snare sixteenths on 3', 'Snare, high tom and two floor toms'],
         part='End of the bridge: the tom fill',
         description="Three bars of the bridge groove on the crash, then the fill. Beat 3 is two crash-and-snare "
                     "sixteenths and a crash; beat 4 runs snare, high tom, floor tom, floor tom in sixteenths, "
                     "into the last chorus."),
    dict(file='s59h-numb-ending.json', id='numb-ending',
         title='Numb · Ending', difficulty=2,
         bars=[(73, 'Groove on the crash'), (74, "Kick on the 'e' of 4"), (75, "Kick on the 'e' of 4"),
               (76, 'Crash and snare on 4 and its and')],
         focus=['The groove on the crash', "Kick on the 'e' of 4", 'Ending on 4'],
         part='The end of the outro',
         description="The outro plays the chorus groove with the right hand on the crash. The last bar ends "
                     "with crash and snare together on 4 and on its 'and', and the song stops."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            if not bars:
                m.pop('dynamic', None)
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        bars[0]['dynamic'] = L.get('dynamic', 'mf')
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
