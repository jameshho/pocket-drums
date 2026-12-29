#!/usr/bin/env python3.13
"""Builds the Last Christmas lessons from the full score.

Each lesson takes four bars in a row of patterns/s57h-last-christmas-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/last-christmas-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's57h-last-christmas-full.json')

LESSONS = [
    dict(file='s57a-last-christmas-intro.json', id='last-christmas-intro',
         title='Last Christmas · Intro', difficulty=2,
         bars=[(1, 'Crash in'), (2, 'Groove'), (3, 'Groove'), (4, 'Snare sixteenths on 4')],
         focus=['Eighth-note groove at 107 BPM', "Snare alone on the 'and' of 3", 'Snare eighth and two sixteenths'],
         part='Intro: where the drums come in',
         description="The drums come in with a crash. The groove is eighth hi-hats, the kick on 1 and 3 and the "
                     "snare on 2 and 4. In bar 4 the hand leaves the hi-hat on the 'and' of 3 for the snare, "
                     "then beat 4 is a snare eighth and two sixteenths."),
    dict(file='s57b-last-christmas-intro-fill.json', id='last-christmas-intro-fill',
         title='Last Christmas · Intro Fill', difficulty=3,
         bars=[(5, 'Crash'), (6, 'Groove'), (7, 'Groove'), (8, 'Bar-long snare fill')],
         focus=['A fill across the whole bar', 'Two snare sixteenths and a high tom', 'Eighth and two sixteenths on 3 and 4'],
         part='End of the intro: the bar-long fill',
         description="Three bars of the groove, then a fill for the whole bar. Kick and hi-hat on 1, snare on its "
                     "'and'. Beat 2 is two snare sixteenths and a high-tom eighth. Beats 3 and 4 are each a snare "
                     "eighth and two sixteenths. Then the crash of the chorus."),
    dict(file='s57c-last-christmas-chorus.json', id='last-christmas-chorus',
         title='Last Christmas · Chorus', difficulty=2,
         bars=[(9, 'Chorus crash'), (10, "Snare on the 'and' of 3"), (11, 'Groove'), (12, 'Snare and tom fill')],
         focus=["Extra snare on the 'and' of 3", 'Snare, snare, high tom on 4', 'Back to the crash on 1'],
         part='Chorus: the extra snare and the short fill',
         description="The chorus adds a snare on the 'and' of 3 with the hi-hat, softer than the backbeat. Bar 4 "
                     "takes the hand off the hi-hat on the 'and' of 3 for the snare, then plays two snare "
                     "sixteenths and a high tom on 4."),
    dict(file='s57d-last-christmas-chorus-fill.json', id='last-christmas-chorus-fill',
         title='Last Christmas · Chorus Fill', difficulty=2,
         bars=[(17, 'Crash'), (18, 'Groove'), (19, 'Groove'), (20, 'Snare sixteenths on 4')],
         focus=['Crash every four bars', "Hi-hat on the 'and' of 3", 'Snare eighth and two sixteenths on 4'],
         part='Second half of the chorus',
         description="Three bars of the groove after the crash, then a short fill on beat 4 only: a snare eighth "
                     "and two sixteenths. Unlike the intro, the hi-hat keeps the 'and' of 3; the snare waits "
                     "for beat 4."),
    dict(file='s57e-last-christmas-verse.json', id='last-christmas-verse',
         title='Last Christmas · Verse', difficulty=3,
         bars=[(25, 'Crash, then the ride bell'), (26, 'Ride bell groove'), (27, 'Ride bell groove'), (28, 'Bar-long snare fill')],
         focus=['Eighths on the ride bell', 'Crash to ride bell', 'The bar-long fill'],
         part='Verse 1: the ride bell',
         description="The verse moves the right hand from the hi-hat to the ride bell; the kick and snare stay "
                     "the same. After the crash, play the bell's 'and' of 1 and keep it there. Bar 4 is the "
                     "bar-long fill from the intro, starting with the bell and kick on 1."),
    dict(file='s57f-last-christmas-verse-fill.json', id='last-christmas-verse-fill',
         title='Last Christmas · Verse Fill', difficulty=3,
         bars=[(29, 'Crash, then the ride bell'), (30, "Snare on the 'and' of 3"), (31, 'Ride bell groove'), (32, 'Snare and tom fill')],
         focus=["Extra snare on the 'and' of 3 under the bell", 'Snare and tom fill', 'Ride bell back to the hi-hat'],
         part='End of the verse\'s ride bell half',
         description="The chorus bars on the ride bell: an extra snare on the 'and' of 3 in bar 2, and in bar 4 "
                     "two snare sixteenths and a high tom on 4. The next bar is a crash with the hand back on "
                     "the hi-hat."),
    dict(file='s57g-last-christmas-ending.json', id='last-christmas-ending',
         title='Last Christmas · Ending', difficulty=3,
         bars=[(110, "Snare on the 'and' of 3"), (111, 'Ride bell groove'), (112, 'Bar-long snare fill'), (113, 'Final crash')],
         focus=['Ride bell groove', 'The bar-long fill', 'One crash to end'],
         part='The end of the outro',
         description="The outro on the ride bell: an extra snare on the 'and' of 3, a bar of groove and the "
                     "bar-long fill. The last bar is one crash with the kick and three beats of rest."),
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
