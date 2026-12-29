#!/usr/bin/env python3.13
"""Builds the What I've Done lessons from the full score.

Each lesson takes four bars in a row of patterns/s56i-what-ive-done-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/what-ive-done-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's56i-what-ive-done-full.json')

LESSONS = [
    dict(file='s56a-what-ive-done-intro.json', id='what-ive-done-intro',
         title="What I've Done · Intro Groove", difficulty=1,
         bars=[(5, 'Open hi-hat on 1'), (6, 'Main groove'), (7, 'Open hi-hat on 1'), (8, 'Stop on 4')],
         focus=["Snare on 2 and the 'and' of 3", "Kick on the 'and' of 2 and the 'and' of 4", 'Open hi-hat on 1'],
         part='Intro: the main groove',
         description="The groove the whole song is built on. Eighth hi-hats, the kick on 1, the 'and' of 2, 3 "
                     "and the 'and' of 4, and the snare on 2 and the 'and' of 3. Bars 1 and 3 open the hi-hat on "
                     "1. Bar 4 leaves beat 4 empty."),
    dict(file='s56b-what-ive-done-break.json', id='what-ive-done-break',
         title="What I've Done · Break", difficulty=2,
         bars=[(15, 'Loose hi-hat'), (16, 'Loose hi-hat'), (17, 'Crash stop'), (18, 'Flam and kick pickup')],
         focus=['Groove on a loose hi-hat', 'A crash and three beats of rest', "Flam on the 'and' of 3"],
         part='The break before the first verse',
         description="Two bars of the groove on a loose hi-hat, then a crash with the kick and three beats of "
                     "rest. The next bar is silent until a flam on the 'and' of 3 and a kick on the 'and' of 4. "
                     "Count every eighth through the gap."),
    dict(file='s56c-what-ive-done-chorus.json', id='what-ive-done-chorus',
         title="What I've Done · Chorus", difficulty=2,
         bars=[(27, 'Chorus on the crash'), (28, 'Chorus on the crash'), (29, "Kick on the 'and' of 4"), (30, 'Crash stop')],
         focus=['Eighths on the crash', "Kick on the 'and' of 4 only in bar 3", 'A crash stop'],
         part='Chorus 1: the crash and the stop',
         description="The chorus plays the main groove with the right hand on the crash. The first two bars "
                     "leave out the kick on the 'and' of 4; bar 3 puts it back. Bar 4 is one crash with the kick "
                     "and three beats of rest."),
    dict(file='s56d-what-ive-done-tom-fill.json', id='what-ive-done-tom-fill',
         title="What I've Done · Tom Fill", difficulty=2,
         bars=[(35, 'Crash, loose hi-hat'), (36, 'Loose hi-hat'), (37, 'Loose hi-hat'), (38, 'Tom fill')],
         focus=['Groove on a loose hi-hat', "High tom on the 'and' of 3", 'Mid tom and two floor-tom sixteenths'],
         part='End of chorus 1: the tom fill',
         description="Three bars of the groove on a loose hi-hat, then the fill. Snare on 3, high tom on its "
                     "'and'; beat 4 is a mid-tom eighth and two floor-tom sixteenths. The next verse starts with "
                     "a crash."),
    dict(file='s56e-what-ive-done-flam-stop.json', id='what-ive-done-flam-stop',
         title="What I've Done · Flam Stop", difficulty=2,
         bars=[(47, 'Chorus on the crash'), (48, 'Chorus on the crash'), (49, 'Chorus on the crash'), (50, 'Crash, flams on 3 and 4')],
         focus=['Eighths on the crash', 'Flams on 3 and 4', "Kicks on the 'and's"],
         part='Chorus 2: the flam stop',
         description="Three bars of the chorus on the crash, then a crash with the kick and a rest on 2. Beats "
                     "3 and 4 are flams on the snare, each with a kick on its 'and'."),
    dict(file='s56f-what-ive-done-bridge.json', id='what-ive-done-bridge',
         title="What I've Done · Bridge", difficulty=2,
         bars=[(66, 'Bridge groove'), (67, "Snare on 3 and 4"), (68, 'Snare and high tom on 4'), (69, 'Crash stop')],
         focus=["Kick on 1, 2 and the 'and' of 2", 'Snare on 3 only', 'A crash stop'],
         part='End of the bridge',
         description="The bridge plays crash eighths with the kick on 1, 2 and the 'and' of 2 and the snare on 3 "
                     "only. Bar 2 adds a snare on 4; bar 3 hits the snare and high tom together on 4. Bar 4 is a "
                     "crash stop, and three bars of silence follow in the song."),
    dict(file='s56g-what-ive-done-build.json', id='what-ive-done-build',
         title="What I've Done · Build", difficulty=2, dynamic='mp',
         bars=[(74, 'Snare and kick eighths'), (75, 'Louder'), (76, 'Louder'), (77, 'Flam on 4')],
         focus=['Snare and kick together', 'Getting louder evenly', 'A flam on 4'],
         part='The build into the last chorus',
         description="Snare and kick together on every eighth, starting quietly and getting louder bar by bar. "
                     "Keep the eighths even as you get louder. The last bar ends with a flam on 4."),
    dict(file='s56h-what-ive-done-ending.json', id='what-ive-done-ending',
         title="What I've Done · Ending", difficulty=2,
         bars=[(91, 'Loose hi-hat'), (92, 'Loose hi-hat'), (93, 'Crash and snare on every beat'), (94, 'Final crash')],
         focus=['Groove on a loose hi-hat', 'Crash and snare on every beat', "Kick on every 'and'"],
         part='The end of the outro',
         description="Two bars of the groove on a loose hi-hat, then a bar of crash and snare together on every "
                     "beat with the kick on every 'and'. The last bar is one crash with the kick."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            if not bars:
                m.pop('dynamic', None)
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        bars[0]['dynamic'] = L.get('dynamic', 'mf')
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
