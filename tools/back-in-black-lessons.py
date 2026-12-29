#!/usr/bin/env python3.13
"""Builds the Back in Black lessons from the full score.

Each lesson takes four bars in a row of
patterns/s53h-back-in-black-full.json, so the riff, the stabs and
the stops can be practised on their own before the full song.

    python3.13 tools/back-in-black-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's53h-back-in-black-full.json')
SONG = 'Back in Black'

LESSONS = [
    dict(file='s53a-back-in-black-intro.json', id='back-in-black-intro',
         title=f'{SONG} · Intro Riff', difficulty=3,
         bars=[(2, 'Crash and groove'), (3, 'Groove'), (4, 'Groove'), (5, "The riff's answer")],
         focus=['Eighth-note rock groove at 94', 'Open hi-hats with the kick', 'Sixteenth-note snares between the stabs'],
         part='The first four bars of the intro',
         description="The groove that runs under the riff, and the bar that answers it. Three bars: crash on 1, then eighth notes on the hi-hat, kick on 1 and 3, snare on 2 and 4. In bar 4 the drums play the band's stabs: snare on 2, open hi-hat and kick on the 'e' of 2, open hi-hat and kick on 3, snare on the 'and' of 3, open hi-hat and kick on the 'a' of 3, then snares on the 'e' and 'and' of 4."),
    dict(file='s53b-back-in-black-verse-end.json', id='back-in-black-verse-end',
         title=f'{SONG} · Verse Ending', difficulty=3,
         bars=[(22, 'Crash every bar'), (23, 'Crash every bar'), (24, 'Extra kicks'), (25, 'Stab bar')],
         focus=['A crash at the top of every bar', 'Kick on the and of 3 and 4', 'Stabs and a flam'],
         part='The end of verse 1',
         description="The end of verse 1. Two bars of groove with a crash on every 1. Bar 3 adds kicks on the 'and' of 3 and the 'and' of 4. Bar 4 is the stab bar: crash and kick together on 1, the 'a' of 1 and the 'and' of 2, an open hi-hat on 3 and a flam on 4."),
    dict(file='s53c-back-in-black-chorus.json', id='back-in-black-chorus',
         title=f'{SONG} · Chorus Pushes', difficulty=3,
         bars=[(42, 'Chorus crash'), (43, 'Groove'), (44, 'Crash'), (45, 'Pushes')],
         focus=['Crashes on the and', 'Kick under every crash', 'Back to the groove on time'],
         part='The start of the chorus',
         description="The chorus. Three bars of groove, crashing on 1 of bars 1 and 3. Bar 4 pushes with the band: crash and kick on the 'and' of 2, crash and kick on 3, crash and kick on the 'and' of 4, with the snare still on 2 and 4 and the hi-hat in between."),
    dict(file='s53d-back-in-black-break.json', id='back-in-black-break',
         title=f'{SONG} · Chorus End & Break', difficulty=4,
         bars=[(55, 'Kick on the and of 4'), (56, 'Crashes on 1 and 3'), (57, 'Break'), (58, 'Break')],
         focus=['Two bars of stabs', 'A flam on 1', 'Counting through the gaps'],
         part='The end of the chorus and the break into verse 3',
         description="The end of the chorus. Bar 1 is the groove with an extra kick on the 'and' of 4. Bar 2 crashes on 1 and 3 over the push kick (1, the 'and' of 2, 3, the 'and' of 4). Then two bars of stabs: in bar 3, groove for two beats, then crash and kick on 3, the 'a' of 3 and the 'and' of 4. In bar 4, a flam on 1, crash and kick on the 'and' of 1, the 'e' of 2 and on 3, then hi-hat and snare to the end."),
    dict(file='s53e-back-in-black-stop.json', id='back-in-black-stop',
         title=f'{SONG} · Flams & Stop', difficulty=4,
         bars=[(64, 'Two flams'), (65, 'Stab bar'), (66, 'Stop'), (67, "The riff's answer")],
         focus=['Flams on 4 and its and', 'Quarter notes in a stop', 'Crash stabs between the snares'],
         part='The end of verse 3 and the stop before the solo',
         description="The run into the solo. Bar 1 is the groove with two flams on 4 and the 'and' of 4, and kicks on 1, 3 and the 'and' of 3. Bar 2 is the stab bar. Bar 3 stops: crash and kick on 1, hi-hat quarters on 2, 3 and 4, and a flam on the 'and' of 4. Bar 4 is the riff's answer with crashes: crash on 1, hi-hat on 2 and snare on its 'a', crash and kick on 3, a snare on its 'and', crash and kick on the 'a' of 3, a snare on the 'e' of 4, then crash and kick on the 'and'."),
    dict(file='s53f-back-in-black-solo.json', id='back-in-black-solo',
         title=f'{SONG} · Solo Groove & Fill', difficulty=4,
         bars=[(70, 'Solo groove'), (71, 'Solo groove'), (72, 'Solo groove'), (73, 'Sixteenth fill')],
         focus=['Kick on every beat', 'Crashes on 1, 2, 3 and the and of 4', 'Sixteenths down to the floor tom'],
         part='The end of the guitar solo',
         description="The guitar solo. The kick plays every beat plus the 'and' of 4, and the right hand crashes on 1, 2, 3 and the 'and' of 4 with the hi-hat between and the snare on 2 and 4. Bar 4 keeps the kick for three beats, plays snare on 3, then sixteenths: two snares on the 'and' and 'a' of 3, two snares and two floor toms on 4."),
    dict(file='s53g-back-in-black-after-solo.json', id='back-in-black-after-solo',
         title=f'{SONG} · Stabs, Stop & Flam Fill', difficulty=4,
         bars=[(80, 'Snares on 4'), (81, 'Stabs with flams'), (82, 'Stop'), (83, 'Flam fill')],
         focus=['Flams on 3 and 4', 'Keeping time in a stop', 'A flam fill into the last chorus'],
         part='The end of the section after the solo',
         description="The run into the last chorus. Bar 1 is the groove with snares on 4 and the 'and' of 4 and kicks on 1, 3 and the 'and' of 3. Bar 2 stabs with crash and kick on 1, the 'a' of 1 and the 'and' of 2, then flams on 3 and 4. Bar 3 stops: crash and kick on 1, then hi-hat quarters. Bar 4: two hi-hat quarters, a flam on 3 and a snare on its 'a', a snare on 4 and a kick on the 'and' of 4 into the last chorus."),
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
