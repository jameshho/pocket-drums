#!/usr/bin/env python3.13
"""Builds the I Don't Want to Miss a Thing lessons from the full score.

Each lesson takes four bars of patterns/s61f-i-dont-want-to-miss-a-thing-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3.13 tools/i-dont-want-to-miss-a-thing-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's61f-i-dont-want-to-miss-a-thing-full.json')

LESSONS = [
    dict(file='s61a-i-dont-want-to-miss-a-thing-intro.json', id='i-dont-want-to-miss-a-thing-intro',
         title="I Don't Want to Miss a Thing · Intro & Chorus", difficulty=2,
         bars=[(1, 'Open hi-hat on 2 and 4'), (2, 'Snare and kick fill'), (3, 'Chorus groove'), (4, 'Chorus groove')],
         focus=["Kick on 1, the 'and' of 2 and 3", 'Even eighths at 60', 'Snare sixteenths into the chorus'],
         part='The drums come in, the fill and the chorus',
         description="Bar 1 is just two open hi-hats, on 2 and 4. Bar 2 is the fill: snare on 1 and 2 with a kick on each 'and', "
                     "two snare eighths on 3 and four snare sixteenths on 4. Bars 3 and 4 are the chorus groove: crash on 1, "
                     "hi-hat eighths, kick on 1, the 'and' of 2 and 3, snare on 2 and 4. At 60 the eighths are slow, so count them."),
    dict(file='s61b-i-dont-want-to-miss-a-thing-pre-chorus.json', id='i-dont-want-to-miss-a-thing-pre-chorus',
         title="I Don't Want to Miss a Thing · Into Chorus 2", difficulty=3,
         bars=[(16, 'Pre-chorus groove'), (17, 'Pre-chorus groove'), (18, 'Open hi-hat fill'), (19, 'Crash into the chorus')],
         focus=['Closed to open hi-hat', 'Snare, snare, high tom, snare on 4', 'Crash on 1 after the fill'],
         part='End of the pre-chorus, the fill and chorus 2',
         description="Two bars of the groove, then the fill: the hi-hat opens on 2 and stays open through 3, with kicks on the "
                     "'and' of 2 and on 3, snare on the 'and' of 3, then sixteenths on 4: snare, snare, high tom, snare. "
                     "Bar 4 lands on the crash for chorus 2."),
    dict(file='s61c-i-dont-want-to-miss-a-thing-two-four.json', id='i-dont-want-to-miss-a-thing-two-four',
         title="I Don't Want to Miss a Thing · The 2/4 Bar", difficulty=3,
         bars=[(23, 'Kick on 1 and 3'), (24, 'Kick on 1 and 3'), (25, '2/4 bar'), (26, 'Open hi-hat bridge')],
         focus=['A 2/4 bar: only two beats', 'Sixteenths down the toms', 'Open hi-hat eighths'],
         part='End of chorus 2, the 2/4 bar and the bridge',
         description="The end of chorus 2 thins the kick to 1 and 3. Bar 3 is only two beats long: crash + kick, two snare "
                     "sixteenths, then two on the high tom and two on the mid tom. Bar 4 starts the bridge straight away on "
                     "the crash, with the hi-hat open for every other eighth."),
    dict(file='s61d-i-dont-want-to-miss-a-thing-bridge.json', id='i-dont-want-to-miss-a-thing-bridge',
         title="I Don't Want to Miss a Thing · Bridge Fills", difficulty=4,
         bars=[(31, 'Kick on 1 and 3'), (32, 'Kick on 1 and 3'), (33, 'Kick and floor tom eighths'), (34, 'Fill into the last chorus')],
         focus=['Kick and floor tom together', 'Snare sixteenths down the toms', 'Snare + floor tom against the kick'],
         part='The end of the bridge and the fill into chorus 3',
         description="Two bars of the groove with the kick on 1 and 3. Bar 3 plays every eighth on the kick and floor tom "
                     "together, with the high tom on top and the snare on 2 and 4. Bar 4 is the big fill: snare sixteenths "
                     "on 1, snare, high tom, mid tom and a kick on 2, then on 3 and 4 snare + floor tom against kick "
                     "sixteenths."),
    dict(file='s61e-i-dont-want-to-miss-a-thing-outro.json', id='i-dont-want-to-miss-a-thing-outro',
         title="I Don't Want to Miss a Thing · Outro", difficulty=3,
         bars=[(40, 'Crashes on 4'), (41, 'Crash on the snare'), (42, 'Crash on the snare'), (43, 'Push on 4')],
         focus=["Kick on the 'and' of 3 and of 4", 'Crash with the snare on 2 and 4', "Crash + kick on the 'e' of 4"],
         part='End of chorus 3 into the outro',
         description="Bar 1 ends chorus 3 with kicks on 3 and its 'and', and crashes on 4 and its 'and', the last with a kick. "
                     "In the outro the crash plays with the snare on 2 and 4. Bar 4 is the push: the groove to 3, then a "
                     "snare sixteenth on 4 and a crash + kick on its 'e', and a rest."),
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
