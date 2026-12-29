#!/usr/bin/env python3.13
"""Builds the Yellow lessons from the full score.

Each lesson is four bars in a row of patterns/s25f-yellow-full.json, a real
passage of the song, so it can be practised on its own (and played along with
the recording) before the full song.

    python3.13 tools/yellow-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's25f-yellow-full.json')

LESSONS = [
    dict(file='s25a-yellow-intro.json', id='yellow-intro',
         title='Yellow · Intro', difficulty=2,
         bars=[(5, 'Crash + groove'), (6, 'Loose hi-hat'), (7, 'Crash + groove'), (8, 'Snare-tom fill')],
         focus=['Loose open hi-hat eighths', "Kick on 3 and the 'and' of 3", 'Snare, snare, high tom on 4'],
         part='The end of the intro and the fill into the verse',
         description="The last four bars of the intro: the hi-hat stays loose and open on every eighth note, with the kick on 1, 3 and the 'and' of 3 and the snare on 2 and 4. Crash on 1 every other bar. Bar 4 ends with two sixteenths on the snare and a high tom on the 'and' of 4, leading into the verse."),
    dict(file='s25b-yellow-verse.json', id='yellow-verse',
         title='Yellow · Verse Groove', difficulty=2,
         bars=[(17, 'Verse groove'), (18, "Open hi-hat on the 'and' of 4"), (19, 'Closed again'), (20, 'Snare fill')],
         focus=["Kick on the 'and' of 1", "Open hi-hat on the 'and' of 4", 'Snare on 4 + two sixteenths'],
         part='The verse groove, its open hi-hat and the snare fill',
         description="Four bars from the middle of the first verse. The hi-hat is closed and the kick plays 1, the 'and' of 1, 3 and the 'and' of 3, with the snare on 2 and 4. Bar 2 opens the hi-hat on the 'and' of 4; close it again right on the next 1. Bar 4 ends the phrase with the snare on 4 and two sixteenths on the snare on its 'and'."),
    dict(file='s25c-yellow-fills.json', id='yellow-fills',
         title='Yellow · Tom Fill into the Chorus', difficulty=3,
         bars=[(25, 'Verse groove'), (26, "Open hi-hat on the 'and' of 4"), (27, 'Open hi-hat'), (28, 'High tom + fill')],
         focus=["Open hi-hat on the 'and' of 4", 'Loosening the hi-hat for a whole bar', 'Snare, high tom, mid tom'],
         part='The end of the first verse and the tom fill into the chorus',
         description="The last four bars of the first verse. Bars 1 and 2 are the verse groove, with the open hi-hat on the 'and' of 4 in bar 2. In bar 3 the hi-hat opens up for the whole bar over the same kick. Bar 4 is the fill: a high tom on the 'and' of 3, then snare, high tom and mid tom on beat 4, with no kick on the 'and' of 3."),
    dict(file='s25d-yellow-chorus.json', id='yellow-chorus',
         title='Yellow · Chorus Stop', difficulty=3,
         bars=[(32, 'Chorus groove'), (33, 'Chorus groove'), (34, 'Snare-tom fill'), (35, 'Stop')],
         focus=['Crash eighths', "Kick on the 'and' of 2 and of 3", 'Crash + kick, then silence'],
         part='The end of the first chorus: groove, fill and stop',
         description="The last four bars of the first chorus, which rides the crash in eighth notes. The kick plays on 1, then on the 'and' of 2 and the 'and' of 3, between the snares on 2 and 4. Bar 3 ends with snare, snare, high tom, and bar 4 is a single crash + kick on 1, then the band stops: let it ring and count the rests."),
    dict(file='s25e-yellow-outro.json', id='yellow-outro',
         title='Yellow · Outro', difficulty=3,
         bars=[(77, 'Crash + groove'), (78, "Kick on the 'and' of 1"), (79, 'Crash + groove'), (80, "Kick on the 'and' of 1 + fill")],
         focus=['Loose open hi-hat eighths', "Switching the kick on the 'and' of 1", 'Snare on 4 + two sixteenths'],
         part='The outro, where the kick changes every bar',
         description="The outro goes back to the loose open hi-hat, but the kick changes from bar to bar. The crash bars have the kick on 1, 3 and the 'and' of 3; the bars between add a kick on the 'and' of 1. Bar 4 ends with the snare on 4 and two sixteenths on its 'and', leading to the next crash."),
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
