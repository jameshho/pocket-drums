#!/usr/bin/env python3.13
"""Builds the Something Just Like This lessons from the full score.

Each lesson takes four bars in a row of patterns/s62h-something-just-like-this-full.json:
the change from hi-hat to cross-stick, four on the floor and its flams, the chorus toms,
the drop, the floor-tom crescendo, the breakdown stabs and the ending.

    python3.13 tools/something-just-like-this-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's62h-something-just-like-this-full.json')
SONG = 'Something Just Like This'
P = 's62'
S = 'something-just-like-this'

LESSONS = [
    dict(file=f'{P}a-{S}-cross-stick.json', id=f'{S}-cross-stick',
         title=f'{SONG} · Hi-Hat to Cross-Stick', difficulty=1,
         bars=[(3, 'Hi-hat'), (4, 'Hi-hat'), (5, 'Cross-stick'), (6, 'Cross-stick')],
         focus=['Hi-hat eighths, kick on 1 and 3', "A sixteenth cross-stick on the 'a' of 1", "Kick on the 'and' of 3"],
         part='Verse 1',
         description="Verse 1 starts with hi-hat eighths and the kick on 1 and 3, nothing else. Then the cross-stick "
                     "comes in: a sixteenth on the 'a' of 1, then on the 'and' of 2 and on 4, under the hi-hat. "
                     "The second kick moves from 3 to the 'and' of 3."),
    dict(file=f'{P}b-{S}-four-on-the-floor.json', id=f'{S}-four-on-the-floor',
         title=f'{SONG} · Four on the Floor', difficulty=2,
         bars=[(13, 'Crash'), (14, 'Groove'), (15, 'Groove'), (16, 'Flams')],
         focus=['Kick on every beat', "Snare on the 'a' of 1, the 'and' of 2 and on 4", 'Two flams to end'],
         part='The end of verse 1',
         description="The kick plays every beat while the snare takes the cross-stick's place: a sixteenth on the "
                     "'a' of 1, then the 'and' of 2 and beat 4, with the hi-hat on every eighth. The last bar drops "
                     "the hi-hat after beat 3 for two flams, on the 'and' of 3 and on 4."),
    dict(file=f'{P}c-{S}-chorus-toms.json', id=f'{S}-chorus-toms',
         title=f'{SONG} · Chorus Toms', difficulty=2,
         bars=[(21, 'Toms'), (22, 'Toms'), (23, 'Toms'), (24, 'Tom fill')],
         focus=['Sixteenths on the high and mid tom', 'Kick on every beat under the toms', 'A fill down the toms'],
         part='Chorus 1',
         description="The chorus runs down the toms over four on the floor. The first bar of each pair has two "
                     "sixteenths and an eighth on the high tom, then the same on the mid tom. The second goes "
                     "high tom, mid tom, floor tom, snare. The last bar is a fill: two snare sixteenths, a kick "
                     "alone on 3, then sixteenths on each tom."),
    dict(file=f'{P}d-{S}-drop.json', id=f'{S}-drop',
         title=f'{SONG} · The Drop', difficulty=2,
         bars=[(25, 'Drop'), (26, 'Drop'), (27, 'Drop'), (28, 'Snare fill')],
         focus=['Open hi-hat eighths', "Kick on 1, the 'and' of 2, 3 and the 'and' of 4", 'Snare on 2 and 4'],
         part='Drop 1',
         description="The drop after the chorus: open hi-hat eighths with the snare on 2 and 4 and the kick on 1, "
                     "the 'and' of 2, 3 and the 'and' of 4. The fourth bar closes the hi-hat on 3 for snare "
                     "sixteenths and two on the high tom."),
    dict(file=f'{P}e-{S}-floor-toms.json', id=f'{S}-floor-toms',
         title=f'{SONG} · Floor-Tom Crescendo', difficulty=2,
         bars=[(45, 'Floor toms'), (46, 'Floor toms'), (47, 'Floor toms'), (48, 'Crescendo')],
         focus=['Floor-tom eighths in place of the hi-hat', "The mid tom with the floor tom on the 'and' of 3", 'Snare and floor tom getting louder'],
         part='The end of verse 2',
         description="The hi-hat moves to the floor tom: eighths over four on the floor, with the mid tom added "
                     "on the 'and' of 3. The last bar plays snare and floor tom together on every eighth, getting "
                     "louder, then a flam on 4."),
    dict(file=f'{P}f-{S}-breakdown.json', id=f'{S}-breakdown',
         title=f'{SONG} · Breakdown Stabs', difficulty=2,
         bars=[(57, 'Stabs'), (58, 'Stabs'), (59, 'Stabs'), (60, 'Rest')],
         focus=['Crash sixteenths after a rest', 'Counting through the rests', 'A whole bar of silence'],
         part='The breakdown',
         description="The band stops and the crash plays the synth's rhythm: two sixteenths on the 'and' of 2, "
                     "then eighths and sixteenths on 3, with rests in between and only one kick, on 1 of the first "
                     "bar. The fourth bar is a whole bar's rest: keep counting."),
    dict(file=f'{P}g-{S}-ending.json', id=f'{S}-ending',
         title=f'{SONG} · Stabs & Ending', difficulty=3,
         bars=[(93, 'Drop'), (94, 'Stabs'), (95, 'Drop'), (96, 'Last fill')],
         focus=["Crash on the 'and' of 4", 'Crash stabs on the off-beats', 'Sixteenths round the kit to end'],
         part='The last drop',
         description="The last drop answers every groove bar with a bar of stabs: crash and kick on 1, the 'and' "
                     "of 2, the 'and' of 3 and the 'and' of 4, with a rest on 3 and the snare on 2 and 4. The last "
                     "bar is sixteenths on the snare, the high tom and the floor tom, with a crash and kick on 1 and 2."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        meter = full['timeSignature']
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m.pop('dynamic', None)
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        # the meter each bar is in, written where it changes
        for n, m in zip((n for n, _ in L['bars']), bars):
            here = next((ms[i].get('timeSignature') for i in range(n - 1, -1, -1) if ms[i].get('timeSignature')), full['timeSignature'])
            m.pop('timeSignature', None)
            if here != meter:
                m['timeSignature'] = here
            meter = here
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
