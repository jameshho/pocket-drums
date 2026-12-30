#!/usr/bin/env python3.13
"""Builds the 給你一瓶魔法藥水 lessons from the full score.

Each lesson takes four bars in a row of patterns/s67h-gei-ni-yi-ping-mo-fa-yao-shui-full.json with
the hard parts of the song, so they can be practised on their own before the
full song. Bar numbers are the full score's
(the bars as played, with the video's repeats written out).

    python3.13 tools/gei-ni-yi-ping-mo-fa-yao-shui-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's67h-gei-ni-yi-ping-mo-fa-yao-shui-full.json')

LESSONS = [
    dict(file='s67a-gei-ni-yi-ping-mo-fa-yao-shui-intro.json', id='gei-ni-yi-ping-mo-fa-yao-shui-intro',
         title='給你一瓶魔法藥水 · Intro', difficulty=2,
         bars=[(1, 'Snare and kick hits'), (2, 'Snare + high-tom roll'), (3, 'Crash, groove starts'), (4, 'Groove')],
         focus=['Kick on every beat', 'Sixteenth-note hi-hat', 'Snare + high-tom roll'],
         part='The start of the intro',
         description="The song starts with the snare on 2 and 4 and the kick on 1 and around 3. Bar 2 ends with a roll on the snare and high tom together. Bar 3 brings in the groove with a crash: sixteenth notes on the hi-hat, the snare on 2 and 4 and the kick on all four beats, with an extra kick right after 1."),
    dict(file='s67b-gei-ni-yi-ping-mo-fa-yao-shui-floor-tom.json', id='gei-ni-yi-ping-mo-fa-yao-shui-floor-tom',
         title='給你一瓶魔法藥水 · Verse Floor-Tom Groove', difficulty=3,
         bars=[(16, 'Groove'), (17, 'Snare sixteenths on 4'), (18, 'Floor-tom groove'), (19, 'Floor-tom groove, crash on 4')],
         focus=['Floor tom in eighths', 'Snare on the e of 3', 'Moving from hi-hat to floor tom'],
         part='The end of the first verse',
         description="Bar 1 is the groove. Bar 2 ends with four sixteenths on the snare. Then the right hand moves to the floor tom: eighth notes, with the snare on 2 and 4 and on the 'e' of 3, and the kick still on every beat. Bar 4 puts a crash with the snare on 4 and a kick on its 'and'."),
    dict(file='s67c-gei-ni-yi-ping-mo-fa-yao-shui-chorus.json', id='gei-ni-yi-ping-mo-fa-yao-shui-chorus',
         title='給你一瓶魔法藥水 · Chorus Fill & Stop', difficulty=3,
         bars=[(33, 'Groove'), (34, 'Groove'), (35, 'Snare-tom fill'), (36, 'Stop with a flam')],
         focus=['Short snare-tom fill', 'Flam', 'Stopping together'],
         part='The end of the first chorus',
         description="Two bars of the groove, then a fill on beats 3 and 4: hi-hat, snare, high tom, snare, then snare, high tom and two floor toms. Bar 4 stops the groove: the kick on 1, the snare on 2, a rest, then a flam on the snare on 4 and a crash with the kick on its 'and'."),
    dict(file='s67d-gei-ni-yi-ping-mo-fa-yao-shui-interlude.json', id='gei-ni-yi-ping-mo-fa-yao-shui-interlude',
         title='給你一瓶魔法藥水 · Interlude Fill', difficulty=4,
         bars=[(42, 'Groove'), (43, 'Open hi-hat at the end'), (44, 'Open hi-hat at the end'), (45, 'Fill with a triplet')],
         focus=['Open hi-hat on the last sixteenth', 'Sixteenth-note triplet', 'Flam in a fill'],
         part='The end of the interlude',
         description="The groove, then two bars that open the hi-hat on the last sixteenth and close it on the next 1. Bar 4 is a one-bar fill: hi-hat, snare and high toms, a flam on 2 into snare sixteenths, a sixteenth-note triplet on the floor tom in beat 3, and snare and toms on 4. The kick stops after beat 3."),
    dict(file='s67e-gei-ni-yi-ping-mo-fa-yao-shui-bridge.json', id='gei-ni-yi-ping-mo-fa-yao-shui-bridge',
         title='給你一瓶魔法藥水 · Bridge', difficulty=3,
         bars=[(76, 'Floor-tom groove'), (77, 'Floor-tom groove'), (78, 'Floor-tom groove'), (79, 'Snare sixteenths, getting louder')],
         focus=['Floor-tom sixteenths', 'Kick on every beat', 'Crescendo'],
         part='The end of the bridge',
         description="Three bars of the floor-tom groove: the floor tom in eighths and sixteenths, the snare on 2 and 4 and on the 'e' of 3, the kick on every beat. Bar 4 plays sixteenths on the snare all through the bar, getting louder, into the build."),
    dict(file='s67f-gei-ni-yi-ping-mo-fa-yao-shui-tom-fill.json', id='gei-ni-yi-ping-mo-fa-yao-shui-tom-fill',
         title='給你一瓶魔法藥水 · Last-Chorus Tom Fill', difficulty=4,
         bars=[(88, 'Crash + groove'), (89, 'Open hi-hats'), (90, 'Open hi-hat at the end'), (91, 'Tom fill')],
         focus=['Open hi-hat eighths', 'Sixteenths around the toms', 'Fill without the kick'],
         part='The first phrase of the last chorus',
         description="The first phrase of the last chorus. Bar 2 opens the hi-hat on the 'and' of 3 and on the last sixteenth; bar 3 only on the last. Bar 4 is a fill of sixteenth notes around the snare and all three toms, with no kick."),
    dict(file='s67g-gei-ni-yi-ping-mo-fa-yao-shui-ending.json', id='gei-ni-yi-ping-mo-fa-yao-shui-ending',
         title='給你一瓶魔法藥水 · Ending', difficulty=4,
         bars=[(101, 'Open hi-hat on 3'), (102, 'Snare fill'), (103, 'Snare-tom fill'), (104, 'Last stop')],
         focus=['Two fills in a row', 'Snare + floor tom on 4', 'Flam and crash to end'],
         part='The last four bars',
         description="Bar 1 is the groove with an open hi-hat on the 'and' of 3. Bar 2 plays snare sixteenths on beats 3 and 4, with the floor tom on 4. Bar 3 is a whole-bar fill on the snare and toms, ending on the floor tom. Bar 4 is the stop: kick on 1, snare on 2, rest, flam on 4 and the crash on its 'and'."),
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
