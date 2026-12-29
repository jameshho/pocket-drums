#!/usr/bin/env python3.13
"""Builds the Sunflower lessons from the full score.

Each lesson takes four bars in a row of patterns/s52h-sunflower-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/sunflower-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's52h-sunflower-full.json')

LESSONS = [
    dict(file='s52a-sunflower-intro.json', id='sunflower-intro',
         title='Sunflower · Intro', difficulty=2,
         bars=[(1, 'Sixteenths, then eighths'), (2, 'Snare and tom pickup'), (3, 'Crash + groove'), (4, 'The groove')],
         focus=['Switching between sixteenth and eighth hi-hats', "Kick on the 'and' of 2", 'Snare in place of the hi-hat on 2 and 4'],
         part="Intro: the drums' first bars",
         description="The first two bars play sixteenth hi-hats on beat 1 and eighths after it, with the kick on 1 "
                     "and the 'and' of 2 and the snare on 2 and 4. Bar 2 ends with two snare sixteenths and a high "
                     "tom on 4. From bar 3 the hi-hat plays sixteenths all the way, and the right hand leaves it "
                     "for the snare on 2 and 4."),
    dict(file='s52b-sunflower-intro-fill.json', id='sunflower-intro-fill',
         title="Sunflower · Snare on the 'e' of 3", difficulty=3,
         bars=[(7, 'The groove'), (8, 'The groove'), (9, 'The groove'), (10, "Snare on the 'e' of 3 + pickup")],
         focus=['Steady sixteenth hi-hats with one hand', "Snare on the 'e' of 3", 'Snare-tom pickup on 4'],
         part="End of the intro: the groove and the snare on the 'e' of 3",
         description="Three bars of the groove, then bar 4 changes beat 3: hi-hat on 3, snare on its 'e', kick and "
                     "hi-hat on the 'and', hi-hat on the 'a'. Beat 4 is the pickup into the verse: two snare "
                     "sixteenths and a high tom eighth."),
    dict(file='s52c-sunflower-verse-fill.json', id='sunflower-verse-fill',
         title='Sunflower · Verse Tom Fill', difficulty=3,
         bars=[(15, 'The groove'), (16, 'The groove'), (17, 'The groove'), (18, 'Tom fill + crash on the a')],
         focus=["Snare on the 'e' and 'and' of 3", 'Snare, high tom, floor tom in sixteenths', "A crash alone on the 'a' of 4"],
         part='End of verse 1: the fill into the pre-chorus',
         description="Three bars of the groove, then the fill: a hi-hat on 3, snares on its 'e' and 'and', then "
                     "snare, high tom and floor tom in sixteenths on 4 and a crash alone on the 'a' of 4. The "
                     "crash comes a sixteenth before the next bar, so land it with the hand, not the kick."),
    dict(file='s52d-sunflower-pre-chorus.json', id='sunflower-pre-chorus',
         title='Sunflower · Pre-chorus Hi-Hats', difficulty=2,
         bars=[(19, 'Crash + hi-hats'), (20, 'Hi-hats, accents on 2 and 4'), (21, 'Hi-hats, accents on 2 and 4'), (22, 'Open hi-hat on the a')],
         focus=['Sixteenth hi-hats with no kick or snare', 'Accents on 2 and 4', "Open hi-hat on the 'a' of 4"],
         part='Pre-chorus: hi-hats alone',
         description="The kick and snare drop out: only sixteenth hi-hats, with an accent on 2 and 4 where the "
                     "snare would be. Bar 1 starts with a crash, and bar 4 opens the hi-hat on its last sixteenth, "
                     "the 'a' of 4."),
    dict(file='s52e-sunflower-back-in.json', id='sunflower-back-in',
         title='Sunflower · Back into the Chorus', difficulty=2,
         bars=[(25, 'Rest'), (26, 'Snare on 4'), (27, 'Crash + groove'), (28, 'Open hi-hat on the and')],
         focus=['Counting a bar of rest', 'One snare on 4', 'Landing the crash on 1'],
         part='End of the pre-chorus: the rest and the snare into the chorus',
         description="The drums stop for a bar, then play a single snare on 4 and come back with a crash and kick "
                     "on 1 for the chorus. Bar 4 is the groove with an open hi-hat on the 'and' of 4, after a "
                     "snare and a hi-hat sixteenth."),
    dict(file='s52f-sunflower-chorus-break.json', id='sunflower-chorus-break',
         title='Sunflower · Chorus Break', difficulty=3,
         bars=[(31, 'Crash + groove'), (32, 'Open hi-hat on the and'), (33, 'The groove'), (34, 'Break')],
         focus=['Open hi-hat on the \'and\' of 4', 'High tom inside the hi-hats', 'Stopping on the "and" of 2'],
         part='End of the first chorus: the break',
         description="The second half of the chorus, then the break: hi-hats on beat 1 with the high tom on the "
                     "'and', two snare sixteenths on 2, then kick and open hi-hat on the 'and' of 2. Beats 3 and 4 "
                     "are silent, so count them."),
    dict(file='s52g-sunflower-ending.json', id='sunflower-ending',
         title='Sunflower · Ending Fill', difficulty=3,
         bars=[(51, 'Crash + groove'), (52, 'Open hi-hat on the and'), (53, 'The groove'), (54, 'Last fill')],
         focus=['Snares and toms in sixteenths', 'Kick and open hi-hat on the "and" of 2', 'Moving down the toms'],
         part='End of the last chorus: the final fill',
         description="The end of the last chorus and the song's longest fill. After beat 1 on the hi-hat, two snare "
                     "sixteenths and a kick with an open hi-hat on 2; on 3 a snare eighth, a snare and a high tom; on "
                     "4 snare, high tom, mid tom and floor tom."),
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
