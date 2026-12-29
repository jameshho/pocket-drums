#!/usr/bin/env python3.13
"""Builds the Don't Stop Believin' lessons from the full score.

Each lesson takes four bars in a row of patterns/s31e-dont-stop-believin-full.json,
a real passage of the song, so it can be practised on its own (and played
along with the recording) before the full song.

    python3.13 tools/dont-stop-believin-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's31e-dont-stop-believin-full.json')

LESSONS = [
    dict(file='s31a-dont-stop-believin-groove.json', id='dont-stop-believin-groove',
         title="Don't Stop Believin' · Pre-Chorus Groove", difficulty=3,
         bars=[(4, 'Crash + groove'), (5, 'High tom and floor tom'), (6, 'Mid tom on 4'), (7, 'High tom and floor tom')],
         focus=['Kick on every beat', 'Hi-hat with one hand, snare and toms with the other', "Toms on the 'and's"],
         part='Pre-chorus groove, the first four bars',
         description="The first four bars of the pre-chorus. The kick plays every beat; after the opening crash on 1, one hand plays the hi-hat in eighth notes and the other plays the snare on 2 and the toms. Bars 1 and 3 put the mid tom on 4. Bars 2 and 4 move the toms to the 'and's: high tom on the 'and' of 3, floor tom on the 'and' of 4. The pre-chorus keeps swapping these two bars."),
    dict(file='s31b-dont-stop-believin-hits.json', id='dont-stop-believin-hits',
         title="Don't Stop Believin' · Stop Hits", difficulty=3,
         bars=[(17, 'Three toms'), (18, 'Crash hits'), (19, 'Crash hits'), (20, 'Crash + bell groove')],
         focus=['Crash + kick hits', 'Counting the rests', 'Coming back in on 1'],
         part='The crash hits at the end of the pre-chorus',
         description="The end of each pre-chorus: one groove bar with the three-tom walk-down, then two bars of hits with the band. Bar 2: crash + kick on 1 and on the 'and' of 2, then rest. Bar 3: crash + kick on 1, 2 and the 'and' of 2, then rest. Count the rests out loud and come back in on 1 of bar 4 with the crash, where the ride bell joins on the 'and' of 3."),
    dict(file='s31c-dont-stop-believin-bell-groove.json', id='dont-stop-believin-bell-groove',
         title="Don't Stop Believin' · Bell Groove & Build", difficulty=4,
         bars=[(36, "Bell on the 'and' of 3"), (37, 'Bell on 3'), (38, 'Open hi-hat on 4'), (39, 'Build')],
         focus=['Hi-hat and ride bell at the same time', 'Open hi-hat', 'Snare + floor tom build'],
         part='Verse 3 bell groove and the build into the pre-chorus',
         description="In verse 3 the free hand adds the ride bell while the other hand keeps the hi-hat going: in bar 1 on the 'and' of 3, in bar 2 on 3, right before the high tom. Bar 3 ends on 4 with an open hi-hat, mid tom and kick, held for the whole beat. Bar 4 is the build: snare and floor tom together on every eighth note, kick on every beat, getting louder into the pre-chorus."),
    dict(file='s31d-dont-stop-believin-chorus.json', id='dont-stop-believin-chorus',
         title="Don't Stop Believin' · Chorus", difficulty=4,
         bars=[(56, 'Crash + groove'), (57, 'Snare on 4'), (58, 'Floor tom on 4'), (59, 'Tom turn')],
         focus=["A ride bell that moves each bar", 'A different bar 4 each time', 'High tom, snare, floor tom'],
         part='The chorus phrase, played eight times to the end',
         description="The chorus plays these four bars eight times. Bar 2: ride bell on 1, its 'and' and 3, snare on 2 and 4, mid tom on the 'and' of 4. Bar 3: bell on the 'and' of 1 and on 3, floor tom on 4. Bar 4 turns the phrase around: after the bell on 3, the hi-hat stops and the hand plays high tom on the 'and' of 3, snare on 4 and floor tom on its 'and'."),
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
