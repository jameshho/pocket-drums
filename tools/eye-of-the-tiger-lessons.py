#!/usr/bin/env python3.13
"""Builds the Eye of the Tiger lessons from the full score.

Each lesson takes four bars in a row of patterns/s15h-eye-of-the-tiger-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3.13 tools/eye-of-the-tiger-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's15h-eye-of-the-tiger-full.json')

LESSONS = [
    dict(file='s15b-eye-of-the-tiger-intro-stabs.json', id='eye-of-the-tiger-intro-stabs',
         title='Eye of the Tiger · Intro Stabs', difficulty=4,
         bars=[(5, 'Stabs from 1'), (6, "Stabs on the 'and' of 3"), (7, 'Stabs from 1'), (8, 'Rest, let it ring')],
         focus=['Choking the crash', "Stabs on the 'a' of 3 and the 'and' of 4", 'Counting a bar of rest'],
         part='The second half of the intro stabs',
         description="The second half of the famous intro: crash and kick together, choked right away (grab the cymbal). Bars 1 and 3 play stabs on 1, then on 3, the 'a' of 3 and the 'and' of 4, a dotted eighth apart. Bar 2 has only two, on the 'and' of 3 and the 'e' of 4. Bar 4 is a whole bar of rest: let the last stab ring and count the sixteenths through it."),
    dict(file='s15c-eye-of-the-tiger-intro-fills.json', id='eye-of-the-tiger-intro-fills',
         title='Eye of the Tiger · Intro Groove & Fills', difficulty=3,
         bars=[(15, 'Four on the floor'), (16, 'Snare pair, crash on 4'), (17, 'Crash + groove'), (18, 'Snare-snare-tom')],
         focus=['Kick on every beat', 'Two sixteenths on the snare', 'Crash on beat 4'],
         part='The intro groove and its two fills',
         description="The groove under the whole song: eighth notes on the hi-hat, kick on every beat, snare on 2 and 4. Bar 2 plays two sixteenths on the snare on the 'and' and 'a' of 3 and lands on a crash on beat 4, a beat early. Bar 4 ends with two sixteenths on the snare on beat 4 and the high tom on its 'and'."),
    dict(file='s15d-eye-of-the-tiger-verse-fills.json', id='eye-of-the-tiger-verse-fills',
         title='Eye of the Tiger · Verse Fill', difficulty=3,
         bars=[(25, 'Verse groove'), (26, 'Snare-tom fill, open hi-hat'), (27, 'Pre-chorus crash'), (28, 'Groove')],
         focus=["Open hi-hat with the kick on the 'and' of 4", "Snare on 3, high tom on its 'and'", 'Closing the hi-hat on the crash'],
         part='The fill at the end of verse 1, into the pre-chorus',
         description="The end of verse 1 into the pre-chorus. Bar 2 is the verse fill: snare and kick on beat 3, high tom on its 'and', two sixteenths on the snare on beat 4 with no kick, then an open hi-hat and kick together on the 'and' of 4. Bar 3 starts the pre-chorus with a crash on 1, and the hi-hat is closed again."),
    dict(file='s15e-eye-of-the-tiger-pre-chorus.json', id='eye-of-the-tiger-pre-chorus',
         title='Eye of the Tiger · Pre-Chorus Flam', difficulty=3,
         bars=[(33, 'Pre-chorus groove'), (34, 'Flam on 4'), (35, 'Chorus crash'), (36, 'Chorus groove')],
         focus=['Flam on beat 4', 'Kick on every beat under the flam', 'Crash into the chorus'],
         part='The end of the pre-chorus into the first chorus',
         description="The end of the pre-chorus into the first chorus. Bar 2 stops the hi-hat on beat 4 and plays a flam on the snare there instead, while the kick carries on through every beat. Bar 3 starts the chorus with a crash on 1, back on the same groove."),
    dict(file='s15f-eye-of-the-tiger-last-chorus.json', id='eye-of-the-tiger-last-chorus',
         title='Eye of the Tiger · Last Chorus Fills', difficulty=4,
         bars=[(80, 'Last chorus groove'), (81, 'Snare-tom fill, no kick'), (82, 'Crash + groove'), (83, 'Open hi-hat, snare-tom')],
         focus=['Sixteenths with a gap on the snare', 'Flam on 3, then silence', 'Open hi-hat before a fill'],
         part='The fills at the end of the last chorus',
         description="The end of the last chorus. Bar 2 is the fill on snare and toms only, with no kick: snare on 1, the 'e' and the 'a', then snare, high tom and mid tom on beat 2, a flam on 3 and silence on 4. Bar 3 comes back in with the crash and the kick on every beat. Bar 4 opens the hi-hat on the 'and' of 3, then plays two sixteenths on the snare on 4 and the high tom on its 'and', into the outro."),
    dict(file='s15g-eye-of-the-tiger-outro.json', id='eye-of-the-tiger-outro',
         title='Eye of the Tiger · Outro Figure', difficulty=3,
         bars=[(88, 'Outro crash'), (89, 'Groove'), (90, 'Groove'), (91, 'Kick-flam-kick')],
         focus=["Kick on 3 and its 'and'", 'Flam on 4 with no kick', "Kick on the 'and' of 4"],
         part='The outro figure',
         description="Four bars of the outro, which repeats as the song fades. Bars 1 to 3 are the groove, with a crash on 1 of bar 1. Bar 4 is the outro figure: the hi-hat stops after beat 3, the kick plays 3 and its 'and', then a flam on the snare on 4 and one more kick on the 'and' of 4."),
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
