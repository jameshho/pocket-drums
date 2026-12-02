#!/usr/bin/env python3
"""Builds the Dance Monkey lessons from the full score.

Each lesson takes four bars of patterns/s11f-dance-monkey-full.json with
the hard parts of the song, so they can be practised on their own before the
full song. The stops and the first chorus fill are already in the Dance
Monkey drill (s11), so these lessons cover the rest.

    python3 tools/dance-monkey-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's11f-dance-monkey-full.json')

LESSONS = [
    dict(file='s11b-dance-monkey-verses.json', id='dance-monkey-verses',
         title='Dance Monkey · Verse Grooves', difficulty=3,
         bars=[(4, 'Verse 1 hi-hat'), (6, 'Cross-stick'), (28, "Kick on the 'and' of 2"), (29, 'Snare on 2 and 4')],
         focus=["Hi-hat on 1, the 'and' of 2 and 4", 'Cross-stick on 2 and 4', "Kick on the 'and' of 2"],
         part='The verse 1 and verse 2 grooves',
         description="The two verses. Bar 1 plays only three hi-hats: on 1, the 'and' of 2 and 4. Bar 2 fills in the hi-hat eighths with a cross-stick on 2 and 4. Bars 3 and 4 are verse 2: kick on 1 and the 'and' of 2, with the snare on 4 only in bar 3 and on 2 and 4 in bar 4."),
    dict(file='s11c-dance-monkey-into-chorus.json', id='dance-monkey-into-chorus',
         title='Dance Monkey · Into the Chorus', difficulty=2,
         bars=[(39, 'Pre-chorus'), (40, 'Silent bar'), (41, 'Crash + four on the floor'), (42, 'Chorus')],
         focus=['Counting a silent bar', 'Coming back in on the crash', 'Switching to four on the floor'],
         part='End of the pre-chorus into the chorus',
         description="The end of the pre-chorus and the way into the chorus. Bar 1 is the rock groove. In bar 2 the drums stop: count it out loud. Come back in with crash + kick on bar 3, and from there the kick plays every beat with no snare."),
    dict(file='s11d-dance-monkey-chorus-fills.json', id='dance-monkey-chorus-fills',
         title='Dance Monkey · Chorus Fills', difficulty=3,
         bars=[(48, 'Tom fill'), (49, 'Crash + rock groove'), (55, 'Rock groove'), (56, 'Snare + tom fill')],
         focus=['High → mid → floor tom fill', 'Switching from four on the floor to the backbeat', 'Snare + mid tom together'],
         part='The second chorus: its tom fills and the switch to the rock groove',
         description="The second chorus. Bar 1 ends with the tom fill: hi-hat + kick on 3, then high tom, mid tom and floor tom on the 'and' of 3, 4 and the 'and' of 4. Bar 2 switches to the rock groove, kick on 1 and 3 and snare on 2 and 4. Bar 4 ends with a fill that hits snare and mid tom together on 4."),
    dict(file='s11e-dance-monkey-last-chorus.json', id='dance-monkey-last-chorus',
         title='Dance Monkey · Last Chorus & Ending', difficulty=3,
         bars=[(64, 'Silent bar'), (65, 'Crash eighths'), (72, 'Tom fill'), (78, 'Ending')],
         focus=['Riding the crash in eighths', 'Tom fill from the crash', 'Snare + floor tom ending'],
         part='The last chorus and the ending',
         description="The last chorus rides the crash instead of the hi-hat. Count the silent bar at the end of the bridge, then come in with the crash groove. Bar 3 ends with the high, mid and floor tom fill. The last bar ends the song with snare + floor tom together on 4 and the 'and' of 4."),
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
