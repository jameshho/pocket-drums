#!/usr/bin/env python3
"""Builds the Fly Me to the Moon lessons from the full score.

Each lesson takes four bars of patterns/s34e-fly-me-to-the-moon-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3 tools/fly-me-to-the-moon-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's34e-fly-me-to-the-moon-full.json')

LESSONS = [
    dict(file='s34a-fly-me-to-the-moon-hi-hat-swing.json', id='fly-me-to-the-moon-hi-hat-swing',
         title='Fly Me to the Moon · Hi-Hat Swing', difficulty=3,
         bars=[(1, 'Hi-hat swing'), (4, "Push on the 'and' of 1"), (21, 'Cross-stick on 2 and 4'), (28, 'Cross-stick on 4')],
         focus=['Swung eighths', 'Open hi-hat on 1 and 3', 'Cross-stick on 2 and 4'],
         part='Intro and verse: hi-hat swing',
         description="The song swings: each beat is split into three, and the 'and' falls on the last third, so the eighths are written as triplets. The stick plays the hi-hat on its own, open on 1 and 3 and closed on 2, the 'and' of 2, 4 and the 'and' of 4. Bar 2 is the intro's push: open hi-hat on the 'and' of 1, held over beat 2. Bars 3 and 4 add a cross-stick with the hi-hat on 2 and 4, as in the second verse."),
    dict(file='s34b-fly-me-to-the-moon-triplet-build.json', id='fly-me-to-the-moon-triplet-build',
         title='Fly Me to the Moon · Ride & Triplet Build', difficulty=4,
         bars=[(29, 'Ride and hi-hat foot'), (34, 'Triplets on 4'), (35, 'Snare + floor tom triplets'), (36, "Crash on the 'and' of 4")],
         focus=['Ride quarters', 'Hi-hat foot on 2 and 4', 'Triplet crescendo into a push'],
         part="The ride section and the build into the instrumental",
         description="The ride takes over in quarter notes, with a cross-stick and the hi-hat foot together on 2 and 4. On beat 4 of bar 2 the snare and floor tom start playing triplets together, growing louder through bar 3. Bar 4 ends with snare + floor tom on 4 and a crash + kick on the swung 'and' of 4, a push that rings over the next downbeat."),
    dict(file='s34c-fly-me-to-the-moon-instrumental.json', id='fly-me-to-the-moon-instrumental',
         title='Fly Me to the Moon · Instrumental', difficulty=4,
         bars=[(37, "Kick on the 'and' of 2"), (38, 'Snare double'), (40, "Kick on the 'and' of 4"), (52, 'Crash hits')],
         focus=['Snare on 2 and 4 under the ride', 'Kicks on the swung "and"', 'Crash and kick hits'],
         part="The band's instrumental",
         description="Under the band's instrumental the ride keeps quarter notes and the snare plays 2 and 4. Bar 1 starts with the ride silent (the crash from the push is still ringing) and puts a kick on the swung 'and' of 2 and on 3. Bar 2 adds two quick snares on the last third of beat 1, a double into the snare on 2. Bar 3 puts the kick under the ride on the 'and' of 4. Bar 4 is the hit at the end: snare + floor tom on 1, crash + kick on its 'and', rest, then snare on 4 and kick on its 'and'."),
    dict(file='s34d-fly-me-to-the-moon-last-chorus.json', id='fly-me-to-the-moon-last-chorus',
         title='Fly Me to the Moon · Doubles & Crash Triplets', difficulty=5,
         bars=[(61, 'Snare doubles'), (62, 'Double, then snare triplet'), (63, 'Crash quarter-note triplets'), (66, 'Triplet fill with kick')],
         focus=['Triplet-sixteenth doubles on the snare', 'Quarter-note triplets', 'Hands and kick inside a triplet'],
         part='The last "In other words": fills and crash triplets',
         description="The last chorus fills in the swing. Bar 1: ride + kick on 1 with a snare double on its last third, snare on 2, ride + kick on the 'and', a snare on the 'and' of 3, then ride + snare and ride + kick. Bar 2 ends with the double on 3 and a snare triplet on 4. Bar 3 is crash + snare in quarter-note triplets: three even hits across two beats. Bar 4 is a triplet fill: after ride + kick on 1, snare + floor tom on the first and last third of beats 2 to 4 with the kick in the middle."),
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
