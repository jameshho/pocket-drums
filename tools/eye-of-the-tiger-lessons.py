#!/usr/bin/env python3
"""Builds the Eye of the Tiger lessons from the full score.

Each lesson takes four bars of patterns/s15f-eye-of-the-tiger-full.json with
the hard parts of the song, so they can be practised on their own before the
full song. (The older drill, s15-eye-of-the-tiger-stabs.json, stays as it is.)

    python3 tools/eye-of-the-tiger-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's15f-eye-of-the-tiger-full.json')

LESSONS = [
    dict(file='s15b-eye-of-the-tiger-intro-stabs.json', id='eye-of-the-tiger-intro-stabs',
         title='Eye of the Tiger · Intro Stabs', difficulty=4,
         bars=[(1, 'Stabs on 1 and 3'), (2, 'Stabs from 3'), (6, "Stabs from the 'and' of 3"), (7, 'Stabs, held')],
         focus=['Choking the crash', "Stabs on the 'a' of 3 and the 'and' of 4", 'Counting the rests'],
         part='The intro stabs',
         description="The famous intro: crash and kick together, choked right away (grab the cymbal). The stabs come a dotted eighth apart: on 3, the 'a' of 3 and the 'and' of 4 in bars 1, 2 and 4 (bars 1 and 4 also start with one on beat 1), and on the 'and' of 3 and the 'e' of 4 in bar 3. Count the sixteenths through the rests. Let the last stab ring."),
    dict(file='s15c-eye-of-the-tiger-intro-fills.json', id='eye-of-the-tiger-intro-fills',
         title='Eye of the Tiger · Intro Groove & Fills', difficulty=3,
         bars=[(15, 'Four on the floor'), (16, 'Snare pair, crash on 4'), (17, 'Crash + groove'), (18, 'Snare-snare-tom')],
         focus=['Kick on every beat', 'Two sixteenths on the snare', 'Crash on beat 4'],
         part='The intro groove and its two fills',
         description="The groove under the whole song: eighth notes on the hi-hat, kick on every beat, snare on 2 and 4. Bar 2 plays two sixteenths on the snare on the 'and' and 'a' of 3 and lands on a crash on beat 4, a beat early. Bar 4 ends with two sixteenths on the snare on beat 4 and the high tom on its 'and'."),
    dict(file='s15d-eye-of-the-tiger-verse-fills.json', id='eye-of-the-tiger-verse-fills',
         title='Eye of the Tiger · Verse Fills', difficulty=4,
         bars=[(25, 'Verse groove'), (26, 'Snare-tom fill, open hi-hat'), (33, 'Pre-chorus groove'), (34, 'Flam on 4')],
         focus=["Open hi-hat with the kick on the 'and' of 4", "Snare on 3, high tom on its 'and'", 'Flam on beat 4'],
         part='The fills at the end of the verse and the pre-chorus',
         description="Bar 2 ends the verse: snare on beat 3, high tom on its 'and', two sixteenths on the snare on beat 4 with no kick, then an open hi-hat and kick together on the 'and' of 4. Bar 4 ends the pre-chorus with a flam on the snare on beat 4, and the hi-hat stops there."),
    dict(file='s15e-eye-of-the-tiger-last-chorus.json', id='eye-of-the-tiger-last-chorus',
         title='Eye of the Tiger · Last Chorus & Outro', difficulty=4,
         bars=[(81, 'Snare-tom fill, no kick'), (82, 'Crash + groove'), (83, 'Open hi-hat, snare-tom'), (91, 'Kick-flam-kick')],
         focus=['Sixteenths with a gap on the snare', 'Flam on 3, then silence', 'Kick on the off-beats'],
         part='The fill out of the last chorus, and the outro figure',
         description="Bar 1 is the fill at the end of the last chorus, on snare and toms only: snare on 1, the 'e' and the 'a', then snare, high tom and mid tom on beat 2, a flam on 3 and silence on 4. Bar 3 opens the hi-hat on the 'and' of 3 before a snare-tom fill. Bar 4 is the outro figure: kick on the 'and' of 3, a flam on 4, and a kick on the 'and' of 4."),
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
