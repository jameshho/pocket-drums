#!/usr/bin/env python3.13
"""Builds the Wonderwall lessons from the full score.

Each lesson takes four bars in a row of patterns/s54h-wonderwall-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/wonderwall.py && python3.13 tools/wonderwall-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's54h-wonderwall-full.json')

LESSONS = [
    dict(file='s54a-wonderwall-verse.json', id='wonderwall-verse',
         title='Wonderwall · Drums In and the Verse Groove', difficulty=3,
         bars=[(1, 'Flam pickup'), (2, 'Verse crash'), (3, 'Verse groove'), (4, 'Ghost double')],
         focus=['Flam and two sixteenths as a pickup', "Ghost notes on the 'e' of 1 and the 'a' of 4", 'Kick on 1, 3 and their \'and\''],
         part='Verse 2: the drums come in',
         description="The drums come in after three beats of rest with a flammed snare eighth and two snare "
                     "sixteenths. Then the groove: eighth hi-hats, kick on 1, 3 and their 'and', snare on 2 and 4 "
                     "with one more on the 'a' of 2 and the 'e' of 3. A ghost note sits on the 'e' of 1 and the "
                     "'a' of 4. Bar 4 doubles that last ghost: two quiet thirty-seconds into the next bar."),
    dict(file='s54b-wonderwall-verse-fill.json', id='wonderwall-verse-fill',
         title='Wonderwall · Verse into the First Fill', difficulty=3,
         bars=[(5, 'Crash and two kicks'), (6, 'Verse groove'), (7, 'Verse groove'), (8, 'Snare fill')],
         focus=['Steady groove with ghosts', 'Snare double inside a fill', 'Four snare sixteenths on 4'],
         part='End of verse 2: the fill into the pre-chorus',
         description="Three bars of the verse groove, the first with a crash and two kick eighths on beat 1. Bar 4 "
                     "is the fill: the groove's first half, then on 3 a hi-hat, a snare, a hi-hat with the kick and "
                     "a snare double, then four snare sixteenths on 4."),
    dict(file='s54c-wonderwall-pre-chorus.json', id='wonderwall-pre-chorus',
         title='Wonderwall · Pre-chorus Crashes and Fill', difficulty=4,
         bars=[(13, 'Crash on 1'), (14, 'Crashes on every beat'), (15, 'Kick on the \'e\' of 4'), (16, 'Snare fill')],
         focus=['Crash and kick on every beat', 'Ghost notes between the crashes', 'Snare doubles across a whole bar'],
         part='End of the first pre-chorus: crashes and the fill into the chorus',
         description="One bar of groove, then a crash with the kick on every beat, the snare on the 'a' of 1 "
                     "and ghost notes on the 'a' of 2 and 3, ending with a ghost double and a snare eighth. Bar 3 "
                     "puts a kick on the 'e' of 4. Bar 4 is a fill on the snare with the kick under it: a double on "
                     "the 'a' of 1 and of 3, then four snare sixteenths."),
    dict(file='s54d-wonderwall-break.json', id='wonderwall-break',
         title='Wonderwall · The 2/4 Bar and the Break', difficulty=4,
         bars=[(23, 'Chorus groove'), (24, 'Bar of 2/4'), (25, 'Crash, then rest'), (26, 'Bar of rest')],
         focus=['A single bar of two beats', 'Counting through a bar and a half of rest', 'Three kicks on beat 1'],
         part='End of the first chorus: the 2/4 bar and the break before verse 3',
         description="The chorus groove with three kick sixteenths on beat 1. Bar 2 is only two beats long: beat 1 "
                     "and the backbeat, then bar 3 starts straight away with a crash and the kick on 1. Then "
                     "silence: three beats and a whole bar. Count every beat, so verse 3 comes in on time."),
    dict(file='s54e-wonderwall-pre-chorus-2.json', id='wonderwall-pre-chorus-2',
         title='Wonderwall · Second Pre-chorus Fill', difficulty=4,
         bars=[(39, 'Crash on 1'), (40, 'Crashes and doubles'), (41, 'Snare eighths on 4'), (42, 'Tom pickup and doubles')],
         focus=['Snare doubles after a kick', 'A high tom on the \'a\' of 2', 'Doubles on every other sixteenth'],
         part='End of the second pre-chorus: the fill into the chorus',
         description="One bar of groove, then crashes with the kick on 1, 2 and 3 and a fill on 4: a kick, a "
                     "snare double, a snare and another double. Bar 3 ends with two snare eighths. Bar 4 has a "
                     "high tom on the 'a' of 2 and ends with snare sixteenths, doubling every other one."),
    dict(file='s54f-wonderwall-chorus-fill.json', id='wonderwall-chorus-fill',
         title='Wonderwall · Chorus Tom Fill', difficulty=4,
         bars=[(43, 'Chorus crash'), (44, 'Chorus groove'), (45, 'Kicks after 3'), (46, 'Tom sixteenths')],
         focus=['Crash on 2 as well as 1', 'Kicks between the hi-hats', 'High tom then floor tom'],
         part='Second chorus: the first tom fill',
         description="The chorus starts with crashes on 1 and 2. Bar 3 has them again, with kicks on the 'and' and "
                     "'a' of 3 and the 'e' of 4 between the hi-hats. Bar 4 is the song's one tom fill: two high-tom sixteenths and two "
                     "floor-tom sixteenths on beat 4."),
    dict(file='s54g-wonderwall-ending.json', id='wonderwall-ending',
         title='Wonderwall · Outro and the Last Hit', difficulty=4,
         bars=[(71, 'Three kicks on 1 and 3'), (72, 'Kick on 2'), (73, 'Three kicks on 1 and 3'), (74, 'Last hit')],
         focus=['Three kick sixteenths on 1 and 3', 'Kick and snare split on beat 2', 'Stopping on the \'and\' of 2'],
         part='Outro: the last bars',
         description="The outro groove puts three kick sixteenths on 1 and on 3 under the hi-hat, with the "
                     "snare on 2 and 4 and their 'a'. Bar 2 has the kick on 2 and the snare on its 'and', and ends "
                     "with a snare double. The last bar is snare sixteenths, then a crash with the kick on the "
                     "'and' of 2, and the song stops."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m.pop('dynamic', None)
            if m.get('timeSignature') == '4/4' and not bars:
                m.pop('timeSignature')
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
