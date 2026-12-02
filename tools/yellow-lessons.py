#!/usr/bin/env python3
"""Builds the Yellow lessons from the full score.

Each lesson takes four bars of patterns/s25e-yellow-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3 tools/yellow-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's25e-yellow-full.json')

LESSONS = [
    dict(file='s25a-yellow-intro.json', id='yellow-intro',
         title='Yellow · Intro', difficulty=2,
         bars=[(5, 'Crash + groove'), (6, 'Loose hi-hat'), (7, 'Crash + groove'), (8, 'Snare-tom fill')],
         focus=['Loose open hi-hat eighths', "Kick on 3 and the 'and' of 3", 'Snare, snare, high tom on 4'],
         part='Intro groove and the fill into the verse',
         description="The intro groove: the hi-hat stays loose and open on every eighth note, with the kick on 1, 3 and the 'and' of 3 and the snare on 2 and 4. Crash on 1 every other bar. Bar 4 ends with two sixteenths on the snare and a high tom on the 'and' of 4, leading into the verse."),
    dict(file='s25b-yellow-verse.json', id='yellow-verse',
         title='Yellow · Verse Groove', difficulty=2,
         bars=[(9, 'Crash + verse groove'), (10, "Open hi-hat on the 'and' of 4"), (19, 'Closed again'), (20, 'Snare fill')],
         focus=["Kick on the 'and' of 1", "Open hi-hat on the 'and' of 4", 'Snare eighth + two sixteenths'],
         part='Verse groove, open hi-hats and the snare fill',
         description="The verse closes the hi-hat and adds a kick on the 'and' of 1, so the kick plays 1, 'and', 3, 'and'. Every other bar opens the hi-hat on the 'and' of 4; close it again right on the next 1. Bar 4 ends with the snare on 4 and two sixteenths on the snare."),
    dict(file='s25c-yellow-chorus.json', id='yellow-chorus',
         title='Yellow · Chorus', difficulty=3,
         bars=[(29, 'Chorus groove'), (30, 'Chorus groove'), (34, 'Snare-tom fill'), (35, 'Stop')],
         focus=['Crash eighths', "Kick on the 'and' of 2 and of 3", 'Crash + kick, then silence'],
         part='Chorus groove, fill and stop',
         description="The chorus rides the crash in eighth notes. The kick plays on 1, then on the 'and' of 2 and the 'and' of 3, between the snares on 2 and 4. Bar 3 ends with snare, snare, high tom, and bar 4 is a single crash + kick on 1, then the band stops: let it ring and count the rests."),
    dict(file='s25d-yellow-fills.json', id='yellow-fills',
         title='Yellow · Tom Fill & Outro', difficulty=3,
         bars=[(27, 'Open hi-hat'), (28, 'High tom + fill'), (79, 'Crash + groove'), (80, "Kick on the 'and' of 1 + fill")],
         focus=["High tom on the 'and' of 3", 'Snare, high tom, mid tom', "Switching the kick on the 'and' of 1"],
         part='The fill into the chorus, and the outro',
         description="Bars 1 and 2 are the end of the verse: the hi-hat opens up, then bar 2 puts a high tom on the 'and' of 3 and plays snare, high tom, mid tom on beat 4 into the chorus. Bars 3 and 4 come from the outro: the crash bar has the kick on 1 only, the next adds the kick on the 'and' of 1 and ends with a snare fill."),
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
