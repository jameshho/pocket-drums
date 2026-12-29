#!/usr/bin/env python3.13
"""Builds the From The Start lessons from the full score.

Each lesson takes four bars in a row of patterns/s41e-from-the-start-full.json,
in song order, so they can be practised on their own before the full song.

    python3.13 tools/from-the-start-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's41e-from-the-start-full.json')

LESSONS = [
    dict(file='s41a-from-the-start-verse.json', id='from-the-start-verse',
         title='From The Start · Verse Groove', difficulty=3,
         bars=[(1, "Cross-stick on 2 and the 'and' of 3"), (2, "Cross-stick on 1, 2 and the 'and' of 4"),
               (3, 'First bar again'), (4, 'Second bar again')],
         focus=["Bossa nova kick: 1, the 'and' of 2, 3, the 'and' of 4", 'Two-bar cross-stick pattern', 'Steady hi-hat eighths'],
         part='Verse groove: bossa nova with the cross-stick',
         description="The verse is a quick bossa nova. The right hand plays hi-hat eighths and the kick plays 1, "
                     "the 'and' of 2, 3 and the 'and' of 4 in every bar. The cross-stick changes over two bars: "
                     "2 and the 'and' of 3 in the first, then 1, 2 and the 'and' of 4 in the second, where the "
                     "kick on the 'and' of 4 drops out. Lay the stick across the snare and click the rim."),
    dict(file='s41b-from-the-start-chorus-stop.json', id='from-the-start-chorus-stop',
         title='From The Start · Chorus Push & Stop', difficulty=3,
         bars=[(43, "Snare on 2 and the 'and' of 3"), (44, "Snare on 1, 2 and the 'and' of 4"),
               (45, "Snare push on the 'and' of 4"), (46, 'Land on 1 and stop')],
         focus=['The bossa pattern on the snare', "Snare push on the 'and' of 4", 'Stopping dead'],
         part='End of the chorus: snare groove, push and stop',
         description="The chorus plays the same pattern with the stick on the snare head. Bar 3 plays the first "
                     "bar's groove but drops the hi-hat on the 'and' of 4 for a snare push. Bar 4 is a single "
                     "snare on 1, then three beats of silence: stop all four limbs at once and count the rests."),
    dict(file='s41c-from-the-start-break.json', id='from-the-start-break',
         title='From The Start · Hi-Hat Break', difficulty=3,
         bars=[(47, 'Hi-hat alone'), (48, "Hi-hat on the 'and' of 1 and on 2"),
               (49, 'Back to the cross-stick'), (50, 'Groove')],
         focus=['Hi-hat with rests', 'Counting the gaps', 'Coming back into the groove'],
         part='The break and back into verse 3',
         description="After the chorus the hi-hat plays alone: a quarter on 1, eighths on 2 and its 'and', then "
                     "only the 'and' of 3 and the 'and' of 4. The next bar has the 'and' of 1 and 2, then two "
                     "beats of rest. Then the verse groove comes back with the kick and cross-stick on 1 of bar 3."),
    dict(file='s41d-from-the-start-ending.json', id='from-the-start-ending',
         title='From The Start · Ending', difficulty=3,
         bars=[(95, 'Snare groove'), (96, 'Snare groove'), (97, "Snare push on the 'and' of 4"), (98, 'Crash + kick')],
         focus=['Snare groove at full volume', "Snare push on the 'and' of 4", 'Last crash'],
         part='End of the last chorus and the last crash',
         description="The last chorus ends like the others: two bars of the snare groove, then the push bar with "
                     "a snare on the 'and' of 4 (left hand). The song ends on one crash with the kick on 1 of the "
                     "last bar; let it ring through the rests."),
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
