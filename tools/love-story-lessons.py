#!/usr/bin/env python3.13
"""Builds the Love Story lessons from the full score.

Each lesson takes four bars in a row of patterns/s48g-love-story-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/love-story-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's48g-love-story-full.json')

LESSONS = [
    dict(file='s48a-love-story-pre-chorus.json', id='love-story-pre-chorus',
         title='Love Story · Into the Pre-chorus', difficulty=2,
         bars=[(23, 'Kick on 1'), (24, 'Kick on 1'), (25, 'High tom on 4'), (26, 'Snare on 4')],
         focus=['Hi-hat on 2 and 4', "Kick on the 'and' of 2", 'High tom or snare on 4'],
         part='End of verse 1 into the pre-chorus',
         description="The verse is the hi-hat alone on 2 and 4 with the kick on 1. The pre-chorus drops the "
                     "hi-hat: kick on 1, the 'and' of 2 and 3, then a high tom on 4. Bar 4 plays the snare on 4 "
                     "instead."),
    dict(file='s48b-love-story-build.json', id='love-story-build',
         title='Love Story · Build into the Chorus', difficulty=2,
         bars=[(30, 'Pre-chorus'), (31, 'Pre-chorus'), (32, 'Snare and floor tom'), (33, 'Chorus crash')],
         focus=['Pre-chorus kicks', 'Snare and floor tom on every eighth', 'Crash into the chorus groove'],
         part='End of the pre-chorus: the build into chorus 1',
         description="Two bars of the pre-chorus, then the build: snare and floor tom together on every eighth. "
                     "Bar 4 is the first bar of the chorus: crash with the kick on 1, eighth hi-hats, snare on 2 "
                     "and 4, kick on 3 and its 'and'."),
    dict(file='s48c-love-story-break.json', id='love-story-break',
         title='Love Story · Break into Verse 2', difficulty=2,
         bars=[(40, 'Chorus groove'), (41, 'One hit'), (42, 'Hi-hat on 2 and 4'), (43, 'Verse 2 groove')],
         focus=['Chorus groove', 'Stop after one hit', 'Count the rests back in'],
         part='End of chorus 1: the break into verse 2',
         description="One bar of the chorus groove, then a single hi-hat and kick on 1 and three beats of rest. "
                     "Bar 3 is the hi-hat alone on 2 and 4, and bar 4 brings back the full groove for verse 2."),
    dict(file='s48d-love-story-chorus-build.json', id='love-story-chorus-build',
         title='Love Story · Chorus Build', difficulty=2,
         bars=[(64, 'Chorus groove'), (65, 'Chorus groove'), (66, 'Snare and floor tom'), (67, 'Chorus crash')],
         focus=["Kick on 3 and its 'and'", 'Build in the middle of the chorus', 'Back to the groove'],
         part='End of chorus 2: the build into chorus 3',
         description="Two bars of the chorus groove, then the build: snare and floor tom on every eighth. Bar 4 "
                     "crashes back into the groove for chorus 3."),
    dict(file='s48e-love-story-bridge-build.json', id='love-story-bridge-build',
         title='Love Story · Bridge Build', difficulty=2,
         bars=[(96, 'Snare and floor tom'), (97, 'Snare and floor tom'), (98, 'Snare and floor tom'),
               (99, 'Last chorus crash')],
         focus=['Three bars of eighths', 'Steady time through the build', 'Crash into the last chorus'],
         part='End of the bridge: the long build',
         description="After the quiet bridge, the build runs for four bars; these are its last three: snare "
                     "and floor tom together on every eighth. Keep the eighths even and don't rush. Bar 4 crashes "
                     "into the last chorus."),
    dict(file='s48f-love-story-ending.json', id='love-story-ending',
         title='Love Story · Ending', difficulty=2,
         bars=[(112, 'Chorus groove'), (113, 'Chorus groove'), (114, 'Chorus groove'), (115, 'Last crash')],
         focus=['Chorus groove', 'Ending on one crash', 'Let it ring'],
         part='The end of the outro',
         description="Three bars of the chorus groove, then the song ends on one crash with the kick on 1 and "
                     "three beats of rest."),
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
