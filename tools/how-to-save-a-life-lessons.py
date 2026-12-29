#!/usr/bin/env python3.13
"""Builds the How To Save A Life lessons from the full score.

Each lesson takes four bars in a row of patterns/s50h-how-to-save-a-life-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/how-to-save-a-life-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's50h-how-to-save-a-life-full.json')

LESSONS = [
    dict(file='s50a-how-to-save-a-life-verse.json', id='how-to-save-a-life-verse',
         title='How To Save A Life · Verse into the Chorus', difficulty=3,
         bars=[(6, 'Verse groove'), (7, 'Verse groove'), (8, 'Snare pickup'), (9, 'Chorus crash')],
         focus=["Kick on the 'a' of 2", 'Snare pickup on 4', "Open hi-hat on the 'and' of 3"],
         part='End of verse 1 and the start of the chorus',
         description="The verse groove: eighth hi-hats, snare on 2 and 4, and the kick on 1, the 'a' of 2 and "
                     "the 'and' of 3. The kick on the 'a' of 2 falls between two hi-hats, just before 3. Bar 3 "
                     "ends with a snare eighth and two sixteenths on 4. Bar 4 is the chorus: a crash on 1 and the "
                     "hi-hat opening with the kick on the 'and' of 3."),
    dict(file='s50b-how-to-save-a-life-break.json', id='how-to-save-a-life-break',
         title='How To Save A Life · The Break', difficulty=2,
         bars=[(18, 'Drums out'), (19, 'Drums out'), (20, 'Snare pickup'), (21, 'Verse 2')],
         focus=['Counting rest bars', 'Snare pickup after silence', 'Back into the groove'],
         part='The break after chorus 1, into verse 2',
         description="Two bars of silence while you keep counting, then a snare eighth and two sixteenths on 4 "
                     "of bar 3, and verse 2 starts on 1 of bar 4 with the verse groove."),
    dict(file='s50c-how-to-save-a-life-verse-2.json', id='how-to-save-a-life-verse-2',
         title='How To Save A Life · Verse 2 and its Pickup', difficulty=3,
         bars=[(33, 'Verse groove'), (34, "Kick on the 'and' of 3"), (35, 'Verse groove'), (36, 'Snare pickup')],
         focus=['Two kick patterns in turn', 'Snare sixteenths inside the groove', 'Into the chorus'],
         part='End of verse 2: the pickup into chorus 2',
         description="Verse 2 swaps its kick pattern every bar: the full verse groove with the kick on the 'a' "
                     "of 2, then a plainer bar with the kick only on 1 and the 'and' of 3. Bar 4 is the pickup: "
                     "a snare on the 'e' of 3 between the hi-hats, then a snare eighth and two sixteenths on 4."),
    dict(file='s50d-how-to-save-a-life-stop.json', id='how-to-save-a-life-stop',
         title='How To Save A Life · Chorus Stop', difficulty=3,
         bars=[(43, 'Chorus groove'), (44, 'Crash and stop'), (45, 'Chorus crash'), (46, 'Verse groove')],
         focus=["Open hi-hat on the 'and' of 3", 'A crash and three beats of silence', 'Coming back in on 1'],
         part='End of chorus 2: the stop and verse 3',
         description="One bar of the chorus groove, then a crash and kick on 1 and silence for the rest of the "
                     "bar. Bar 3 comes back in with a crash and the chorus groove, and bar 4 settles into the "
                     "verse groove with a closed hi-hat."),
    dict(file='s50e-how-to-save-a-life-ghost-fill.json', id='how-to-save-a-life-ghost-fill',
         title='How To Save A Life · Fill and Stop', difficulty=4,
         bars=[(78, 'Chorus groove'), (79, 'Chorus groove'), (80, 'Fill with a ghost note'), (81, 'Crash and stop')],
         focus=['Snares off the beat', 'A ghost note in a sixteenth run', 'Stopping dead'],
         part='End of chorus 3: the fill and the stop before the bridge',
         description="Two bars of chorus groove, then a fill bar: snare on the 'and' of 1 and the 'e' of 2, the "
                     "kick on 3, then on 4 a hi-hat, a quiet ghost snare and two snare sixteenths. Bar 4 is a "
                     "crash and kick on 1, then silence: the drums stay out for the bridge."),
    dict(file='s50f-how-to-save-a-life-sixteenth-fill.json', id='how-to-save-a-life-sixteenth-fill',
         title='How To Save A Life · Sixteenth Fill', difficulty=4,
         bars=[(93, 'Chorus crash'), (94, 'Chorus groove'), (95, 'Chorus groove'), (96, 'Sixteenth fill')],
         focus=['Chorus groove after the bridge', 'Snare, open hi-hat and kick in sixteenths', 'Kick on the off-beats'],
         part='Chorus 4: the sixteenth fill',
         description="Three bars of chorus groove, then the fill: kick on the 'and' of 2, two snare sixteenths "
                     "on 3, the hi-hat open on its 'and' and a kick on its 'a', then a snare eighth and two "
                     "sixteenths on 4."),
    dict(file='s50g-how-to-save-a-life-ending.json', id='how-to-save-a-life-ending',
         title='How To Save A Life · Ending', difficulty=3,
         bars=[(117, 'Verse groove'), (118, 'Verse groove'), (119, 'Verse groove'), (120, 'Last bar')],
         focus=['Verse groove to the end', 'Snare sixteenths on 3', 'Hi-hat foot in the last beat'],
         part='Outro: the last four bars',
         description="Three bars of the verse groove, then the last bar: two snare sixteenths on 3 and a hi-hat "
                     "on its 'and', an open hi-hat on 4, then a snare with the hi-hat foot on its 'and' and a "
                     "last snare on the 'a'."),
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
