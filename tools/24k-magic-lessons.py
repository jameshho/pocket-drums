#!/usr/bin/env python3.13
"""Builds the 24K Magic lessons from the full score.

Each lesson takes four bars in a row of patterns/s42h-24k-magic-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/24k-magic-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's42h-24k-magic-full.json')

LESSONS = [
    dict(file='s42a-24k-magic-hook.json', id='24k-magic-hook',
         title='24K Magic · Hook Groove', difficulty=3,
         bars=[(2, 'Crash + groove'), (3, "Kick on the 'a' of 2"), (4, 'Open hi-hat, foot on 2'), (5, 'Snare on the end')],
         focus=['Sixteenth-note hi-hat', 'Kicks between the hats', 'Open hi-hat closed with the foot'],
         part='Hook: the main groove',
         description="The hi-hat plays sixteenths and the snare 2 and 4. Bar 1 opens with a crash and puts the kick "
                     "on 1, the 'and' of 2, 3 and the 'e' of 3. Bar 2 has the kick on 1, the 'a' of 2 and 3. Bar 3 "
                     "is an open hi-hat + kick on 1 as a quarter note; the foot closes it with the snare on 2. "
                     "Bar 4 adds a snare on the 'a' of 3 and an eighth-note snare on 4."),
    dict(file='s42b-24k-magic-stops.json', id='24k-magic-stops',
         title='24K Magic · Hook Stops', difficulty=3,
         bars=[(6, 'Open hi-hat, foot on 2'), (7, "Kick on the 'a' of 2"), (8, 'Open hi-hat again'), (9, 'Stops')],
         focus=['Open hi-hat closed with the foot', 'Stops', 'Counting through rests'],
         part='End of the hook: the stops',
         description="The second half of the hook ends every hook and verse. Bars 1 to 3 are the groove, with the "
                     "open hi-hat on 1 of bars 1 and 3. Bar 4 is the stops: an open hi-hat + kick on 1, 3 and 4 as "
                     "eighth notes, each closed with the foot on its 'and', and nothing on 2. Count the rest so "
                     "the next bar starts on time."),
    dict(file='s42c-24k-magic-fill.json', id='24k-magic-fill',
         title='24K Magic · Pre-Chorus Fill', difficulty=4,
         bars=[(22, 'Open hi-hat, foot on 2'), (23, "Kick on the 'a' of 2"), (24, 'Open hi-hat again'), (25, 'Fill down the toms')],
         focus=['Hands-and-kick sixteenth fill', 'High, middle and floor tom', 'Crash + snare on 4'],
         part='End of the pre-chorus: the fill into the hook',
         description="Three bars of groove, then the fill. Each beat of the fill is two hand notes and then the "
                     "kick: snare, snare, kick, kick on 1; high tom, high tom, kick, kick on 2; middle tom, middle "
                     "tom, floor tom, kick on 3. Crash + snare on 4 ends it."),
    dict(file='s42d-24k-magic-verse-2.json', id='24k-magic-verse-2',
         title='24K Magic · Second Verse', difficulty=3,
         bars=[(34, 'Ride on 1'), (35, 'Snare on 4'), (36, 'Open hi-hat, foot on 2'), (37, 'Snare on the end')],
         focus=['Leaving space', 'Coming back in on time', 'Open hi-hat closed with the foot'],
         part='Second verse: the band drops out',
         description="The second verse starts almost empty: the ride on 1 and the hi-hat on 2 and 4 in bar 1, then "
                     "the hi-hat on 2 and the snare on 4 in bar 2. The groove comes back in bar 3 with the open "
                     "hi-hat on 1, and bar 4 ends with snares on the 'a' of 3 and on 4."),
    dict(file='s42e-24k-magic-drop.json', id='24k-magic-drop',
         title='24K Magic · Second Verse Stops', difficulty=4,
         bars=[(38, 'Open hi-hat, foot on 2'), (39, 'Snare on 4 only'), (40, 'Nothing on 1'), (41, 'Stops')],
         focus=['Rests on the beat', 'Stops', 'Kicks between the hats'],
         part='End of the second verse',
         description="Bar 2 ends with one snare on 4 and no hi-hat after it. Bar 3 leaves out beat 1 and comes in "
                     "with the snare on 2. Bar 4 is the stops: an open hi-hat + kick on 1, 3 and 4, each closed with "
                     "the foot on its 'and'."),
    dict(file='s42f-24k-magic-bridge.json', id='24k-magic-bridge',
         title='24K Magic · Bridge', difficulty=4,
         bars=[(66, 'Snare on 3'), (67, 'Hi-hat + snare on 3'), (68, "Kick on the 'and' of 3 and on 4"), (69, "Open hi-hat on the 'and' of 4")],
         focus=['Snare on 3', 'Sixteenth-note hi-hat', 'Kicks between the hats'],
         part='Bridge: the snare moves to 3',
         description="The bridge moves the snare to beat 3 and keeps the sixteenth hi-hat. Bar 1 rests for two beats "
                     "and comes in with the snare on 3. In the next bars the kick plays the 'and' of 3 and a beat "
                     "around it: on 2 in bars 2 and 4, on 4 in bar 3. Bar 4 opens the hi-hat on the 'and' of 4."),
    dict(file='s42g-24k-magic-bridge-fill.json', id='24k-magic-bridge-fill',
         title='24K Magic · Bridge Fills', difficulty=4,
         bars=[(70, 'Foot closes on 1'), (71, 'Snare and tom fill'), (72, 'Crash'), (73, 'Fill into the last hook')],
         focus=['Hi-hat foot on 1', 'Snare and tom fills', 'Hands-and-kick sixteenth fill'],
         part='End of the bridge: two fills',
         description="Bar 1 closes the hi-hat with the foot on 1 and plays the snare on 2 and 3. Bar 2 ends with "
                     "an eighth-note snare and two high toms on 3, then an eighth rest and two floor toms on 4. "
                     "Bar 3 crashes on 1. Bar 4 is the fill into the last hook: snare, high tom, kick, kick on "
                     "1 and 2; snare, high tom, floor tom, kick on 3; crash + snare on 4."),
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
