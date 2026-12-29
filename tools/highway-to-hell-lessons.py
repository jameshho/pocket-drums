#!/usr/bin/env python3.13
"""Builds the Highway to Hell lessons from the full score.

Each lesson takes four bars in a row of patterns/s58h-highway-to-hell-full.json,
so the build, the chorus hits, the pushes and stops and the bridge can be
practised on their own before the full song.

    python3.13 tools/highway-to-hell-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's58h-highway-to-hell-full.json')
SONG = 'Highway to Hell'

LESSONS = [
    dict(file='s58a-highway-to-hell-intro.json', id='highway-to-hell-intro',
         title=f'{SONG} · Intro Groove', difficulty=1,
         bars=[(1, 'Groove'), (2, 'Groove'), (3, "Kick on the 'and' of 4"), (4, "Kick on the 'and' of 4")],
         focus=['Eighth-note rock groove at 116', "Kick on the 'and' of 4", 'Steady hi-hat'],
         part='Where the drums come in under the riff',
         description="Where the drums come in under the riff. Two bars of eighth notes on the hi-hat, kick on 1 and 3, "
                     "snare on 2 and 4. Then the verse groove: the same with one more kick on the 'and' of 4, "
                     "leading into the next bar."),
    dict(file='s58b-highway-to-hell-build.json', id='highway-to-hell-build',
         title=f'{SONG} · Build', difficulty=2,
         bars=[(18, 'Verse groove'), (19, 'Groove'), (20, 'Build'), (21, 'Build and flam')],
         focus=['Snare and kick together on every eighth', 'Getting louder without speeding up', 'A flam on 4'],
         part='The end of verse 1 and the build into the chorus',
         description="The end of verse 1. A bar of the verse groove, a bar without the kick on the 'and' of 4, "
                     "then the build: crash, snare and kick on 1, then snare and kick together on every eighth "
                     "note, getting louder, for a bar and a half. A flam on 4 leads into the chorus."),
    dict(file='s58c-highway-to-hell-chorus.json', id='highway-to-hell-chorus',
         title=f'{SONG} · Chorus Hits', difficulty=2,
         bars=[(22, 'Chorus crash'), (23, 'Hits on 3 and 4'), (24, 'Crash'), (25, 'Hits on 3 and 4')],
         focus=['Open hi-hat eighths', 'Crash hits on 3 and 4', 'Back to the groove on 1'],
         part='The start of the chorus',
         description="The chorus. The first bar crashes on 1, then plays open hi-hat eighths with the kick on 1 and 3 "
                     "and the snare on 2 and 4. The second bar plays two beats of open hi-hat, then the band's hits: "
                     "crash and kick on 3, crash and snare on 4. The two bars repeat."),
    dict(file='s58d-highway-to-hell-stop.json', id='highway-to-hell-stop',
         title=f'{SONG} · Push, Stop & Fill', difficulty=3,
         bars=[(28, "Push on the 'and' of 4"), (29, 'Stop'), (30, 'Flam, tom and push'), (31, 'Rest on 1')],
         focus=["Crash on the 'and' of 4", 'Hi-hat quarters in a stop', 'Coming in after a pushed crash'],
         part='The end of chorus 1 and the stop before verse 2',
         description="The end of the first chorus. Bar 1 pushes: crash and kick on the 'and' of 4. In bar 2 the crash "
                     "rings over beat 1, then the hi-hat plays quarters on 2, 3 and 4. Bar 3: hi-hat quarters, a flam "
                     "on the 'and' of 3, high tom on 4 and another push on its 'and'. Bar 4 rests on 1 and picks up "
                     "the verse groove on 2."),
    dict(file='s58e-highway-to-hell-bridge.json', id='highway-to-hell-bridge',
         title=f'{SONG} · Bridge Hits', difficulty=3,
         bars=[(56, 'Hits'), (57, 'Stop'), (58, 'Hits'), (59, 'Hits and flams')],
         focus=['Crash and snare hits with the band', 'Kicks between the hits', 'Flams on 3 and 4'],
         part='The bridge before the guitar solo',
         description="The bridge. Bar 1: crash and snare on 1, the 'and' of 2 and 4, with kicks on the 'and' of 1, "
                     "on 2, 3 and the 'and' of 3. Bar 2 is a stop with hi-hat quarters. Bar 3 repeats bar 1 with a kick "
                     "on the 'and' of 4. Bar 4: kick on 1, crash and snare on its 'and', kicks on 2 and its 'and', "
                     "a flam on 3, a kick on its 'and' and a flam on 4."),
    dict(file='s58f-highway-to-hell-break.json', id='highway-to-hell-break',
         title=f'{SONG} · Flam & Break', difficulty=2,
         bars=[(72, 'Chorus crash'), (73, 'Hits on 3 and 4'), (74, "Flam on the 'and' of 4"), (75, 'Break')],
         focus=["A flam on the 'and' of 4", 'Two beats of silence', 'Crash and kick on 3 and 4'],
         part='The end of the last chorus and the break',
         description="The end of the last chorus. Two bars of the chorus, then a bar that ends with a flam on the "
                     "'and' of 4 instead of the open hi-hat. In the break the drums rest for two beats and play crash "
                     "and kick together on 3 and 4."),
    dict(file='s58g-highway-to-hell-ending.json', id='highway-to-hell-ending',
         title=f'{SONG} · Ending', difficulty=2,
         bars=[(79, 'Hits on 3 and 4'), (80, 'Chorus crash'), (81, 'Hits on 3 and 4'), (82, 'Last hits')],
         focus=['Chorus hits', 'A flam on 3', "Crash and kick on 4 and the 'and' of 4"],
         part='The last bars of the song',
         description="The last four bars. The chorus hits on 3 and 4, a bar of open hi-hat groove, the hits again, "
                     "then the end: crash on 1, open hi-hat and snare on 2, a flam on 3, and crash and kick on 4 and "
                     "its 'and'."),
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
        bars[0]['dynamic'] = 'f'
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
