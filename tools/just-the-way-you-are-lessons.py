#!/usr/bin/env python3.13
"""Builds the Just The Way You Are lessons from the full score.

Each lesson takes four bars in a row of patterns/s47f-just-the-way-you-are-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/just-the-way-you-are-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's47f-just-the-way-you-are-full.json')

LESSONS = [
    dict(file='s47a-just-the-way-you-are-intro.json', id='just-the-way-you-are-intro',
         title='Just The Way You Are · Intro into the Verse', difficulty=3,
         bars=[(3, 'Kick on the quarters'), (4, 'Snare and tom pickup'), (5, 'Verse crash'), (6, 'Verse groove')],
         focus=['Kick alone on the quarter notes', 'Snare sixteenths into the verse', "Kick and snare on the 'a'"],
         part='End of the intro and the start of the verse',
         description="The intro is the kick alone on every beat. Bar 2 adds a high tom on the 'and' of 3 and a "
                     "snare eighth and two sixteenths on 4. Then the verse: eighth hi-hats with sixteenth notes "
                     "between them. The kick plays 1 and its 'a', the snare 2 and its 'a', a snare on the 'e' of 3 "
                     "and a kick on its 'and', then the snare on 4 and its 'a'. Bar 3 starts with a crash."),
    dict(file='s47b-just-the-way-you-are-verse-fill.json', id='just-the-way-you-are-verse-fill',
         title='Just The Way You Are · Fill into the Chorus', difficulty=3,
         bars=[(18, 'Verse groove'), (19, 'Verse groove'), (20, 'Tom fill'), (21, 'Chorus crash')],
         focus=['Verse groove', 'Snare and tom fill', 'Into the chorus with no snare'],
         part='End of the verse: the fill into the chorus',
         description="Two bars of verse groove, then the fill: the groove's first half, two snare sixteenths on 3 "
                     "and a high tom on its 'and', then mid, mid, floor, floor in sixteenths on 4. Bar 4 is the "
                     "first bar of the chorus: crash with the kick on 1, and from there the kick on every beat "
                     "under an eighth and two sixteenth hi-hats, with no snare."),
    dict(file='s47c-just-the-way-you-are-chorus.json', id='just-the-way-you-are-chorus',
         title='Just The Way You Are · Chorus', difficulty=3,
         bars=[(26, 'Sixteenth hi-hats on 3'), (27, 'Chorus groove'), (28, 'Snare and tom pickup'), (29, 'Snare on 2 and 4')],
         focus=['Eighth and two sixteenths on the hi-hat', 'Kick on every beat', 'Snare comes back on 2 and 4'],
         part='Chorus: the hi-hat groove and the pickup into its second half',
         description="The chorus has no snare at first. Each beat is a kick with an eighth hi-hat and then two "
                     "sixteenth hi-hats; bar 1 plays four sixteenths on 3. Bar 3 ends with a snare and kick on 4 "
                     "and two high-tom sixteenths. Bar 4 is the second half of the chorus: the same hi-hat with a "
                     "crash on 1 and the snare on 2 and 4."),
    dict(file='s47d-just-the-way-you-are-chorus-fill.json', id='just-the-way-you-are-chorus-fill',
         title='Just The Way You Are · Chorus Fill', difficulty=4,
         bars=[(33, 'Chorus groove'), (34, 'Sixteenth hi-hats on 3'), (35, 'Chorus groove'), (36, 'Tom fill')],
         focus=['Snare on 2 and 4 under the chorus hi-hat', 'Sixteenth tom fill', 'Kick under the mid tom'],
         part='End of the chorus: the fill into verse 2',
         description="The second half of the chorus: kick on every beat, snare on 2 and 4, an eighth and two "
                     "sixteenths on the hi-hat. Bar 4 is the fill: high tom on the 'e' and 'and' of 3 after the "
                     "kick, then mid tom with the kick on 4, mid tom on its 'e' and the floor tom on its 'and', "
                     "into the crash of verse 2."),
    dict(file='s47e-just-the-way-you-are-bridge-fill.json', id='just-the-way-you-are-bridge-fill',
         title='Just The Way You Are · Bridge Fill', difficulty=4,
         bars=[(73, 'Chorus groove'), (74, 'Sixteenth hi-hats on 3'), (75, 'Chorus groove'), (76, 'Long tom fill')],
         focus=['Snare sixteenths in the groove', 'A fill across the whole bar', 'Two crashes to finish'],
         part='End of the bridge: the long fill',
         description="Three bars of the chorus groove, then a fill across the whole bar. Beat 1 is a hi-hat and "
                     "kick and two snare sixteenths. Beat 2 is snare with the kick and two high toms, beat 3 high "
                     "tom with the kick and two mid toms: each beat steps one drum down. Beat 4 is floor tom with "
                     "the kick, floor tom and two crash sixteenths. The video stops here."),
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
