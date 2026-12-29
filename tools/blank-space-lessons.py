#!/usr/bin/env python3.13
"""Builds the Blank Space lessons from the full score.

Each lesson takes four bars in a row of patterns/s45h-blank-space-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/blank-space-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's45h-blank-space-full.json')

LESSONS = [
    dict(file='s45a-blank-space-verse.json', id='blank-space-verse',
         title='Blank Space · Verse', difficulty=2,
         bars=[(7, 'Verse groove'), (8, "Kick on the 'and' of 3"), (9, 'Verse groove'), (10, 'Tom fill')],
         focus=["Kick on the 'a' of 1", 'Space with no hi-hat', 'Snare and high tom pickup'],
         part='Verse groove and the fill into the pre-chorus',
         description="The verse has no hi-hat at all. The kick plays a dotted eighth and a sixteenth: on 1 and "
                     "on the 'a' of 1, just before the snare on 2. Then a kick on the 'and' of 2 and the snare on 4. "
                     "Every other bar adds a kick on the 'and' of 3. Bar 4 is the fill: a hi-hat with that kick, "
                     "then snare on 4 and two high-tom sixteenths on its 'and' and 'a'."),
    dict(file='s45b-blank-space-pre-chorus.json', id='blank-space-pre-chorus',
         title='Blank Space · Pre-chorus', difficulty=3,
         bars=[(11, 'Crash + hi-hats'), (12, "Kick on the 'and' of 3"), (13, 'Groove'), (14, "Kick on the 'and' of 3")],
         focus=['Eighth hi-hats over the verse kick', "Kick alone on the 'a' of 1", "Kick on the 'and' of 3 every other bar"],
         part='Pre-chorus groove',
         description="Eighth hi-hats join the verse kick. The kick on the 'a' of 1 falls between two hi-hats, "
                     "so it sounds on its own, just before the snare on 2. The kick on the 'and' of 2 plays with "
                     "the hi-hat. Bar 1 starts with a crash; bars 2 and 4 add a kick on the 'and' of 3."),
    dict(file='s45c-blank-space-into-chorus.json', id='blank-space-into-chorus',
         title='Blank Space · Into the Chorus', difficulty=3,
         bars=[(16, 'Groove'), (17, 'Groove'), (18, 'Flam and tom fill'), (19, 'Chorus crash')],
         focus=['Flam on the snare', 'Kick between the toms', 'Coming back in with a crash'],
         part='End of the pre-chorus: the fill into the chorus',
         description="Two bars of pre-chorus groove, then the fill. Bar 3 keeps the verse kick on 1 and the 'a' "
                     "of 1, plays a flam on the 'and' of 2, then kick, high tom, kick in a gallop on 3 and snare, "
                     "high tom and floor tom on 4. Bar 4 is the first bar of the chorus: crash with the kick on 1, "
                     "and a kick on the 'and' of 3 as well."),
    dict(file='s45d-blank-space-chorus.json', id='blank-space-chorus',
         title='Blank Space · Chorus Fill', difficulty=3,
         bars=[(23, 'Crash'), (24, 'Groove'), (25, 'Crash'), (26, 'Snare and tom fill')],
         focus=['Crash every other bar', 'Sixteenth snares on beat 3', 'Snare and tom sixteenths on 4'],
         part='Middle of the chorus and its fill',
         description="The chorus groove is the pre-chorus groove with the kick on the 'and' of 3 in every bar. "
                     "Bars 1 and 3 start with a crash. Bar 4 plays two snare sixteenths on 3 and a kick with "
                     "the hi-hat on its 'and', then snare, high tom, floor tom, floor tom in sixteenths on 4."),
    dict(file='s45e-blank-space-chorus-end.json', id='blank-space-chorus-end',
         title='Blank Space · Chorus Ending', difficulty=4,
         bars=[(31, 'Crash'), (32, 'Groove'), (33, 'Crash + snare pickups'), (34, 'Fill and stop')],
         focus=["Snare on the 'e' of 3", 'Snare sixteenths on the end of 4', 'Two beats of silence'],
         part='End of the chorus: the pickups and the stop',
         description="Bar 3 adds snare pickups: a snare on the 'e' of 3, the kick and hi-hat on its 'and', then "
                     "snare + hi-hat on 4, a kick on its 'e' and two snares on the 'and' and 'a'. Bar 4 is a short "
                     "fill, kick, two high toms, floor tom, kick and a flam on the 'and' of 2, and then the band "
                     "stops for beats 3 and 4. Count them and don't play."),
    dict(file='s45f-blank-space-bridge.json', id='blank-space-bridge',
         title='Blank Space · Bridge Flams', difficulty=3,
         bars=[(69, 'Crash + flams'), (70, 'Floor tom pickup'), (71, 'Crash + flams'), (72, 'Floor tom pickup')],
         focus=['Flams on 2 and 4', 'Verse kick under the flams', 'Floor tom sixteenths'],
         part='Bridge: flams on 2 and 4',
         description="The bridge goes back to the verse kick with no hi-hat, but the snare on 2 and 4 is a flam: "
                     "a quiet grace note just before the main stroke. Bars 1 and 3 start with a crash. Bars 2 and 4 "
                     "end with a kick on the 'e' of 4 and the floor tom on its 'and' and 'a'."),
    dict(file='s45g-blank-space-bridge-build.json', id='blank-space-bridge-build',
         title='Blank Space · Bridge Build', difficulty=4,
         bars=[(73, 'Groove on the floor tom'), (74, 'Floor tom and high tom'), (75, 'Flams and toms'), (76, 'Fill into the last chorus')],
         focus=['Groove on the floor tom', 'Flams between toms and kick', 'Sixteenth tom fill'],
         part='Bridge: the floor-tom groove and the fill into the last chorus',
         description="The chorus groove with the right hand on the floor tom in place of the hi-hat. Bar 2 adds a "
                     "high tom on the 'e' of 3 and a kick and two floor toms on 4. Bar 3 mixes flams with the toms "
                     "and kick. Bar 4 is the long fill in sixteenths: kick, flam, kick on 1; floor tom, high tom, "
                     "kick on 2; flam, kick, snare, high tom on 3; mid, mid, floor, floor on 4, into the last chorus."),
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
