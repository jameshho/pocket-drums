#!/usr/bin/env python3
"""Builds the Christmas Came Early lessons from the full score.

Each lesson takes four bars in a row of
patterns/s64f-christmas-came-early-full.json, so the shuffle and its fills can be
practised on their own before the full song.

    python3 tools/christmas-came-early-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's64f-christmas-came-early-full.json')
SONG = 'Christmas Came Early'

LESSONS = [
    dict(file='s64a-christmas-came-early-intro.json', id='christmas-came-early-intro',
         title=f'{SONG} · Intro Groove', difficulty=2,
         bars=[(1, 'Crash, quarters'), (2, 'Swung 2 and 3'), (3, 'Quarters'), (4, 'Swung 2 and 3')],
         focus=['Quarter-note groove at 156', 'An open hi-hat on the swung partial', 'Two kicks on beat 3'],
         part='The first four bars',
         description="The start of the song. Bars 1 and 3 are straight quarters: hi-hat on every beat, kick on 1 and 3, snare on 2 and 4, with a crash on the first 1. Bars 2 and 4 swing: on 2 the snare and hi-hat, then an open hi-hat on the last triplet partial; on 3 the kick and hi-hat, then both again on the last partial."),
    dict(file='s64b-christmas-came-early-intro-fill.json', id='christmas-came-early-intro-fill',
         title=f'{SONG} · Intro Fill', difficulty=3,
         bars=[(5, 'Quarters'), (6, 'Kick pickup'), (7, 'Quarters'), (8, 'Snare triplets')],
         focus=['A kick on the last partial of 4', 'Snare triplets from the swung 2', 'Keeping 156 through the fill'],
         part='The end of the intro and its fill',
         description="The end of the intro. Bar 2 swings beat 2 with the open hi-hat and ends with a kick on the last partial of beat 4. Bar 4 is the fill: hi-hat and kick on 1, snare with the hi-hat on 2 and another snare on its last partial, then three snares on 3 and three on 4."),
    dict(file='s64c-christmas-came-early-shuffle.json', id='christmas-came-early-shuffle',
         title=f'{SONG} · Shuffle Groove', difficulty=3,
         bars=[(9, 'Crash'), (10, 'Open hi-hat'), (11, 'Crash'), (12, 'Open hi-hat')],
         focus=['Swung hi-hat on 2 and 4', 'A crash every other bar', 'Opening the hi-hat on the swing'],
         part='The start of the shuffle groove',
         description="The groove of the song. The hi-hat plays every beat and swings on 2 and 4, with a second note on the last triplet partial; the kick is on 1 and 3 and the snare on 2 and 4. The first bar of each pair starts with a crash, and the second opens the hi-hat on the swung partial of beat 2."),
    dict(file='s64d-christmas-came-early-push.json', id='christmas-came-early-push',
         title=f'{SONG} · Snare Push', difficulty=3,
         bars=[(14, 'Open hi-hat'), (15, 'Crash'), (16, 'Snare push'), (17, 'Crash')],
         focus=['A snare on the swung partial of 3', 'Snare alone on 4', 'Landing on the crash'],
         part='The middle of the shuffle groove',
         description="The push in the middle of the groove. Bar 3 swings beat 3 with a snare on its last partial, then plays the snare alone on 4, with no hi-hat, and bar 4 lands on the crash."),
    dict(file='s64e-christmas-came-early-ending.json', id='christmas-came-early-ending',
         title=f'{SONG} · Ending', difficulty=3,
         bars=[(21, 'Crash'), (22, 'Open hi-hat'), (23, 'No crash'), (24, 'Snare triplets')],
         focus=['A bar without the crash', 'Snare triplets on 3 and 4', 'Ending together'],
         part='The last four bars',
         description="The end of the score. Bar 3 is the groove without the crash, and bar 4 plays two beats of shuffle, then three snares on 3 and three on 4 to finish."),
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
