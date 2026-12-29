#!/usr/bin/env python3.13
"""Builds The Scientist lessons from the full score.

Each lesson takes four bars in a row of patterns/s55i-the-scientist-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/the-scientist-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's55i-the-scientist-full.json')

LESSONS = [
    dict(file='s55a-the-scientist-verse.json', id='the-scientist-verse',
         title='The Scientist · Verse', difficulty=1,
         bars=[(1, 'Crash in'), (2, 'Verse groove'), (3, 'Verse groove'), (4, "Open hi-hat on the 'and' of 4")],
         focus=['Slow eighth hi-hats', "Kick on 3 and the 'and' of 3", "Open hi-hat on the 'and' of 4"],
         part='Verse 2: where the drums come in',
         description="The drums come in with a crash. The groove is eighth hi-hats, the kick on 1, 3 and the "
                     "'and' of 3, and the snare on 2 and 4. Bar 4 opens the hi-hat on the 'and' of 4; close it "
                     "again on the next 1. At 73 BPM the gaps are long, so count the eighths."),
    dict(file='s55b-the-scientist-verse-fill.json', id='the-scientist-verse-fill',
         title='The Scientist · Verse Fill', difficulty=2,
         bars=[(5, 'Verse groove'), (6, 'Verse groove'), (7, 'Verse groove'), (8, 'Snare and tom fill')],
         focus=['Verse groove', "Open hi-hat on the 'and' of 3", 'Snare, snare, high tom on 4'],
         part='End of verse 2: the fill into verse 3',
         description="Three bars of the verse groove, then the fill. The hi-hat opens on the 'and' of 3, over the "
                     "kick. Beat 4 is two snare sixteenths and a high-tom eighth, then the crash of the next "
                     "verse."),
    dict(file='s55c-the-scientist-chorus.json', id='the-scientist-chorus',
         title='The Scientist · Chorus', difficulty=2,
         bars=[(17, 'Chorus crash'), (18, "Kick on the 'and' of 1"), (19, 'Verse groove'), (20, "Kick on the 'and' of 1, open hi-hat")],
         focus=["Kick on the 'and' of 1", 'Two grooves in turn', "Open hi-hat on the 'and' of 4"],
         part='Chorus: the two grooves in turn',
         description="The chorus swaps two grooves. The odd bars are the verse groove. The even bars add a kick "
                     "on the 'and' of 1, so the kick plays two eighths on 1 and two on 3. Bar 4 also opens the "
                     "hi-hat on the 'and' of 4."),
    dict(file='s55d-the-scientist-chorus-stop.json', id='the-scientist-chorus-stop',
         title='The Scientist · Chorus Stop', difficulty=2,
         bars=[(23, 'Verse groove'), (24, "Kick on the 'and' of 1, open hi-hat"), (25, 'Snare and tom fill'), (26, 'Crash stop')],
         focus=['Chorus grooves', 'Snare and tom fill', 'A crash and three beats of rest'],
         part='End of the chorus: the fill and the stop',
         description="The last bars of the chorus. Bar 3 is the verse fill: open hi-hat on the 'and' of 3, two "
                     "snare sixteenths and a high tom on 4. Bar 4 is a crash with the kick on 1 and three beats "
                     "of rest. Count the rest through."),
    dict(file='s55e-the-scientist-outro.json', id='the-scientist-outro',
         title='The Scientist · Outro', difficulty=2,
         bars=[(27, 'Outro on the crash'), (28, 'Outro groove'), (29, 'Outro groove'), (30, 'Snare sixteenths on 4')],
         focus=['Eighths on the crash', "Kick on 1, the 'and' of 1, 3 and the 'and' of 3", 'Snare eighth and two sixteenths'],
         part='Outro: the crash groove',
         description="After the stop the outro rides the crash in eighths. The kick plays 1 and its 'and', 3 and "
                     "its 'and'; the snare stays on 2 and 4. Bar 4 ends with the snare and crash on 4, then two "
                     "snare sixteenths."),
    dict(file='s55f-the-scientist-outro-tom-fill.json', id='the-scientist-outro-tom-fill',
         title='The Scientist · Outro Tom Fill', difficulty=2,
         bars=[(31, 'Outro groove'), (32, 'Outro groove'), (33, 'Outro groove'), (34, 'Tom fill')],
         focus=['Outro groove', "High tom on the 'and' of 3", 'Snare, high tom, mid tom on 4'],
         part='Outro: the tom fill',
         description="Three bars of the outro groove, then the fill. The kick and crash play on 3, the high tom "
                     "on its 'and'. Beat 4 is a snare and a high-tom sixteenth, then a mid-tom eighth."),
    dict(file='s55g-the-scientist-outro-sixteenths.json', id='the-scientist-outro-sixteenths',
         title='The Scientist · Outro Sixteenth Fill', difficulty=2,
         bars=[(39, 'Outro groove'), (40, 'Outro groove'), (41, 'Outro groove'), (42, 'Sixteenths on 4')],
         focus=['Outro groove', 'Four sixteenths on beat 4', 'Snare to high tom'],
         part='Outro: the sixteenth fill',
         description="Three bars of the outro groove, then four sixteenths on beat 4: snare, snare, high tom, "
                     "high tom. The kick plays 3 and its 'and' under the crash before the fill."),
    dict(file='s55h-the-scientist-ending.json', id='the-scientist-ending',
         title='The Scientist · Ending', difficulty=2,
         bars=[(44, 'Outro groove'), (45, 'Outro groove'), (46, 'Flam and tom fill'), (47, 'Final crash')],
         focus=['Flam on the high tom', 'Mid tom to floor tom', 'Last crash'],
         part='The end of the outro',
         description="Two bars of the outro groove, then the last fill. A flam on the high tom on the 'and' of 3, "
                     "two mid-tom sixteenths and a floor-tom eighth on 4. The last bar is one crash with the "
                     "kick."),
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
