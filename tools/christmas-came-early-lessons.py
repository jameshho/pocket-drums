#!/usr/bin/env python3.13
"""Builds the Christmas Came Early lessons from the full score.

Each lesson takes four bars in a row of
patterns/s64g-christmas-came-early-full.json, so the shuffle and its fills can be
practised on their own before the full song.

    python3.13 tools/christmas-came-early-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's64g-christmas-came-early-full.json')
SONG = 'Christmas Came Early'

LESSONS = [
    dict(file='s64a-christmas-came-early-opening.json', id='christmas-came-early-opening',
         title=f'{SONG} · Opening', difficulty=2,
         bars=[(1, 'Snare pickup'), (2, 'Crash, quarters'), (3, 'Quarters'), (4, 'Quarters')],
         focus=['Snare triplets into the first bar', 'Quarter-note groove at 156', 'Settling the tempo'],
         part='The pickup and the start of verse 1',
         description="The start of the song. Bar 1 rests for two beats, then plays three snares on 3 and three on 4. Bar 2 lands on a crash and starts the verse groove: hi-hat on every beat, kick on 1 and 3, snare on 2 and 4, all straight quarters."),
    dict(file='s64b-christmas-came-early-intro.json', id='christmas-came-early-intro',
         title=f'{SONG} · Verse Groove', difficulty=2,
         bars=[(18, 'Crash, quarters'), (19, 'Swung 2 and 3'), (20, 'Quarters'), (21, 'Swung 2 and 3')],
         focus=['Quarter-note groove at 156', 'An open hi-hat on the swung partial', 'Two kicks on beat 3'],
         part='The middle of verse 1',
         description="The second half of the verse. Bars 1 and 3 are straight quarters: hi-hat on every beat, kick on 1 and 3, snare on 2 and 4, with a crash on the first 1. Bars 2 and 4 swing: on 2 the snare and hi-hat, then an open hi-hat on the last triplet partial; on 3 the kick and hi-hat, then both again on the last partial."),
    dict(file='s64c-christmas-came-early-intro-fill.json', id='christmas-came-early-intro-fill',
         title=f'{SONG} · Verse Fill', difficulty=3,
         bars=[(22, 'Quarters'), (23, 'Kick pickup'), (24, 'Quarters'), (25, 'Snare triplets')],
         focus=['A kick on the last partial of 4', 'Snare triplets from the swung 2', 'Keeping 156 through the fill'],
         part='The end of verse 1 and its fill',
         description="The end of the verse. Bar 2 swings beat 2 with the open hi-hat and ends with a kick on the last partial of beat 4. Bar 4 is the fill: hi-hat and kick on 1, snare with the hi-hat on 2 and another snare on its last partial, then three snares on 3 and three on 4."),
    dict(file='s64d-christmas-came-early-shuffle.json', id='christmas-came-early-shuffle',
         title=f'{SONG} · Shuffle Groove', difficulty=3,
         bars=[(26, 'Crash'), (27, 'Open hi-hat'), (28, 'Crash'), (29, 'Open hi-hat')],
         focus=['Swung hi-hat on 2 and 4', 'A crash every other bar', 'Opening the hi-hat on the swing'],
         part='The start of chorus 1',
         description="The chorus groove. The hi-hat plays every beat and swings on 2 and 4, with a second note on the last triplet partial; the kick is on 1 and 3 and the snare on 2 and 4. The first bar of each pair starts with a crash, and the second opens the hi-hat on the swung partial of beat 2."),
    dict(file='s64e-christmas-came-early-push.json', id='christmas-came-early-push',
         title=f'{SONG} · Snare Push', difficulty=3,
         bars=[(31, 'Open hi-hat'), (32, 'Crash'), (33, 'Snare push'), (34, 'Crash')],
         focus=['A snare on the swung partial of 3', 'Snare alone on 4', 'Landing on the crash'],
         part='The middle of chorus 1',
         description="The push in the middle of the chorus. Bar 3 swings beat 3 with a snare on its last partial, then plays the snare alone on 4, with no hi-hat, and bar 4 lands on the crash."),
    dict(file='s64f-christmas-came-early-ending.json', id='christmas-came-early-ending',
         title=f'{SONG} · Chorus Fill', difficulty=3,
         bars=[(38, 'Crash'), (39, 'Open hi-hat'), (40, 'No crash'), (41, 'Snare triplets')],
         focus=['A bar without the crash', 'Snare triplets on 3 and 4', 'Keeping 156 through the fill'],
         part='The end of chorus 1',
         description="The end of the chorus. Bar 3 is the groove without the crash, and bar 4 plays two beats of shuffle, then three snares on 3 and three on 4, out of the chorus."),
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
