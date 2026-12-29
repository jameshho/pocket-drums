#!/usr/bin/env python3.13
"""Builds the Livin' On A Prayer lessons from the full score.

Each lesson takes four bars in a row of patterns/s20h-livin-on-a-prayer-full.json with
the hard parts of the song, so they can be practised on their own before the
full song. The pre-chorus triplet fill keeps its older file name and id
(s20-livin-on-a-prayer-triplets.json, first written by tools/song-path.py).

    python3.13 tools/livin-on-a-prayer-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's20h-livin-on-a-prayer-full.json')

LESSONS = [
    dict(file='s20b-livin-on-a-prayer-verse.json', id='livin-on-a-prayer-verse',
         title="Livin' On A Prayer · Intro Fill & Verse", difficulty=3,
         bars=[(12, 'Crash + loose hi-hat'), (13, 'Intro fill'), (14, 'Verse crash'), (15, 'Verse groove')],
         focus=['Snare and kick in turns', 'Flam on 4', 'Loose to closed hi-hat'],
         part='The intro fill into the verse',
         description="The end of the intro into verse 1. Bar 1 is the intro groove on a loose hi-hat: kick on 1 and 3, snare on 2 and 4. Bar 2 is the intro fill: snare on 1, kicks on the 'and' of 1 and on 2, snare on the 'and' of 2, kicks on 3 and its 'and', then a flam on 4. Bar 3 starts the verse with a crash, and the hi-hat is closed from there."),
    dict(file='s20c-livin-on-a-prayer-pickup.json', id='livin-on-a-prayer-pickup',
         title="Livin' On A Prayer · Into the Pre-Chorus", difficulty=2,
         bars=[(28, 'Verse groove'), (29, 'Snare pickup'), (30, 'Pre-chorus crash'), (31, 'Loose hi-hat')],
         focus=['Snare pickup on the off-beats', 'Closed to loose hi-hat', 'Crash on 1'],
         part='The end of the verse into the pre-chorus',
         description="The end of verse 1 into the pre-chorus. Bar 2 leads in with the snare on the 'and' of 3, on 4 and on the 'and' of 4, with the hi-hat still on every eighth note. Bar 3 crashes into the pre-chorus, where the hi-hat turns loose (half open) and stays that way."),
    dict(file='s20-livin-on-a-prayer-triplets.json', id='livin-on-a-prayer-triplets',
         title="Livin' On A Prayer · Triplet Fill & Chorus", difficulty=4,
         bars=[(35, 'Pre-chorus pickup'), (36, 'Crash'), (37, 'Triplet fill + flam'), (38, 'Chorus')],
         focus=['Quarter-note triplets on the toms', 'Flam into the chorus', "Chorus kick on the 'and' of 2"],
         part='The end of the pre-chorus, its triplet fill and the chorus',
         description="The end of the first pre-chorus into the chorus, on a loose hi-hat. Bar 1 ends with a quarter-note hi-hat on 3 and snare + floor tom on 4. Bar 2 crashes and grooves. Bar 3 is the fill: three quarter-note triplets on the mid and floor tom together across beats 1 and 2, the toms again on 3, then a flam on 4, with no kick. Bar 4 crashes into the chorus with a kick on the 'and' of 2."),
    dict(file='s20d-livin-on-a-prayer-chorus.json', id='livin-on-a-prayer-chorus',
         title="Livin' On A Prayer · Chorus & Interlude", difficulty=4,
         bars=[(44, 'Chorus crash'), (45, "Open hi-hat on the 'and'"), (46, 'Interlude'), (47, 'Snare pickup')],
         focus=["Kick on the 'and' of 2", 'Loose hi-hat', 'Snare pickup'],
         part='The end of the first chorus and the interlude into verse 2',
         description="The end of the first chorus into the interlude. The chorus keeps the hi-hat loose and adds a kick on the 'and' of 2, right before the kick on 3. Bar 2 opens the hi-hat on the last 'and'. Bars 3 and 4 are the interlude: a crash, a closed hi-hat and a kick on the 'and' of 4, then three eighth notes on the snare from the 'and' of 3 into verse 2."),
    dict(file='s20e-livin-on-a-prayer-pushes.json', id='livin-on-a-prayer-pushes',
         title="Livin' On A Prayer · Hits & Tom Pickup", difficulty=4,
         bars=[(80, 'Hits'), (81, 'Tom pickup'), (82, 'Guitar solo crash'), (83, "Kick on the 'and' of 3")],
         focus=["Crash push on the 'and' of 2", 'Counting through the rests', 'Sixteenth-note tom pickup'],
         part='The hits after the second chorus, into the guitar solo',
         description="The hits after the second chorus and the start of the guitar solo. Bar 1: crash + kick on 1, snare on 2, crash + kick on the 'and' of 2 held through 3, and crash + kick on 4. Bar 2 rests, then floor tom and high tom as sixteenths on the 'and' of 3, and the snare on 4. The solo groove moves the kicks: the 'and' of 2 and the 'and' of 4 in bar 3, then 3 and its 'and' in bar 4."),
    dict(file='s20f-livin-on-a-prayer-build.json', id='livin-on-a-prayer-build',
         title="Livin' On A Prayer · Solo Push & Build", difficulty=4,
         bars=[(87, "Kick on the 'and' of 3"), (88, 'Push + open hi-hat'), (89, 'Four on the floor'), (90, 'Build fill')],
         focus=["Crash push on the 'and' of 2", 'Snare and floor tom eighths', 'Getting louder through the build'],
         part='The end of the guitar solo and the build',
         description="The end of the guitar solo. Bar 1 is the solo groove with kicks on 3 and its 'and'. Bar 2 pushes crash + kick onto the 'and' of 2 with nothing on 3, then a kick on the 'and' of 3 and an open hi-hat with the snare on 4. Bar 3 puts the kick on every beat with no snare, then snare + floor tom on the last 'and'. Bar 4 is the build: snare + floor tom in eighth notes, getting louder, a flam on 4 and a kick on its 'and'."),
    dict(file='s20g-livin-on-a-prayer-three-four.json', id='livin-on-a-prayer-three-four',
         title="Livin' On A Prayer · 3/4 Bar & Last Chorus", difficulty=5,
         bars=[(92, 'Pre-chorus'), (93, 'Crash'), (94, '3/4 bar of triplets'), (95, 'Last chorus')],
         focus=['Quarter-note triplets on the toms', 'Counting a 3/4 bar', 'Crash on the next 1'],
         part='The short pre-chorus and the 3/4 bar into the last chorus',
         description="The short pre-chorus before the last chorus. Bars 1 and 2 are the groove on a loose hi-hat, with a crash in bar 2. Bar 3 has only three beats: three quarter-note triplets on the mid and floor tom together across beats 1 and 2, then one more on beat 3, with no kick. Bar 4 is the last chorus, back in 4/4 with the crash and a kick on the 'and' of 2."),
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
