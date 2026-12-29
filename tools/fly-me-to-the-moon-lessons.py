#!/usr/bin/env python3.13
"""Builds the Fly Me to the Moon lessons from the full score.

Each lesson takes four bars in a row of patterns/s34g-fly-me-to-the-moon-full.json,
a real passage of the song, so it can be practised on its own (and played
along with the recording) before the full song.

    python3.13 tools/fly-me-to-the-moon-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's34g-fly-me-to-the-moon-full.json')

LESSONS = [
    dict(file='s34a-fly-me-to-the-moon-hi-hat-swing.json', id='fly-me-to-the-moon-hi-hat-swing',
         title='Fly Me to the Moon · Hi-Hat Swing', difficulty=3,
         bars=[(1, 'Hi-hat swing'), (2, 'Hi-hat swing'), (3, 'Hi-hat swing'), (4, "Push on the 'and' of 1")],
         focus=['Swung eighths', 'Open hi-hat on 1 and 3', "A push on the 'and' of 1"],
         part='Intro: hi-hat swing',
         description="The song swings: each beat is split into three, and the 'and' falls on the last third, so the eighths are written as triplets. The stick plays the hi-hat on its own, open on 1 and 3 and closed on 2, the 'and' of 2, 4 and the 'and' of 4. Bar 4 is the intro's push: closed on 1, then an open hi-hat on the 'and' of 1, held over beat 2, before the pattern picks up again on the 'and' of 2."),
    dict(file='s34b-fly-me-to-the-moon-cross-stick.json', id='fly-me-to-the-moon-cross-stick',
         title='Fly Me to the Moon · Verse 2 Cross-Stick', difficulty=3,
         bars=[(25, 'Cross-stick on 2 and 4'), (26, 'Cross-stick on 2 and 4'), (27, 'Cross-stick on 2 and 4'), (28, 'Cross-stick on 4')],
         focus=['Swung hi-hat with the stick', 'Cross-stick on 2 and 4', 'Ending the verse on beat 4'],
         part='The end of verse 2: hi-hat swing with cross-stick',
         description="Verse 2 keeps the hi-hat swing, open on 1 and 3 and closed on 2, the 'and' of 2, 4 and the 'and' of 4, and adds a cross-stick with the other hand on 2 and 4, landing with the hi-hat. Bar 4 ends the verse: cross-stick + hi-hat on 4 and nothing on its 'and', a gap before the ride comes in."),
    dict(file='s34c-fly-me-to-the-moon-triplet-build.json', id='fly-me-to-the-moon-triplet-build',
         title='Fly Me to the Moon · Ride & Triplet Build', difficulty=4,
         bars=[(33, 'Ride and hi-hat foot'), (34, 'Triplets on 4'), (35, 'Snare + floor tom triplets'), (36, "Crash on the 'and' of 4")],
         focus=['Ride quarters', 'Hi-hat foot on 2 and 4', 'Triplet crescendo into a push'],
         part="The ride section and the build into the instrumental",
         description="The ride plays quarter notes, with a cross-stick and the hi-hat foot together on 2 and 4. On beat 4 of bar 2 the snare and floor tom start playing triplets together, growing louder through bar 3. Bar 4 keeps the triplets going to beat 4, then ends with snare + floor tom on 4 and a crash + kick on the swung 'and' of 4, a push that rings over the next downbeat."),
    dict(file='s34d-fly-me-to-the-moon-instrumental.json', id='fly-me-to-the-moon-instrumental',
         title='Fly Me to the Moon · Instrumental', difficulty=4,
         bars=[(37, "Kick on the 'and' of 2"), (38, 'Snare double'), (39, "Ride on the 'and' of 4"), (40, "Kick on the 'and' of 4")],
         focus=['Snare on 2 and 4 under the ride', 'Kicks on the swung "and"', 'A snare double'],
         part="The start of the band's instrumental",
         description="Under the band's instrumental the ride keeps quarter notes and the snare plays 2 and 4 with the hi-hat foot. Bar 1 starts with the ride silent (the crash from the push is still ringing) and puts a kick on the swung 'and' of 2 and on 3. Bar 2 adds two quick snares on the last third of beat 1, a double into the snare on 2, and a kick on 3. Bar 3 adds a ride on the 'and' of 4. Bar 4 adds one on the 'and' of 2 and puts the kick with the ride on the 'and' of 4."),
    dict(file='s34e-fly-me-to-the-moon-last-chorus.json', id='fly-me-to-the-moon-last-chorus',
         title='Fly Me to the Moon · Doubles & Crash Triplets', difficulty=5,
         bars=[(61, 'Snare doubles'), (62, 'Double, then snare triplet'), (63, 'Crash quarter-note triplets'), (64, 'Crash quarter-note triplets')],
         focus=['Triplet-sixteenth doubles on the snare', 'Quarter-note triplets', 'Snare on 2 and 4 with the hi-hat foot'],
         part='The last "In other words": snare doubles and crash triplets',
         description="The last chorus fills in the swing. Bar 1: ride + kick on 1 with a snare double on its last third, snare on 2, ride + kick on its 'and' and on 3, a snare on the 'and' of 3, then ride + snare on 4 and ride + kick on its 'and'. Bar 2 plays the double on the last third of 3 and a snare triplet on 4. Bars 3 and 4 are crash + snare in quarter-note triplets: three even hits across each two beats."),
    dict(file='s34f-fly-me-to-the-moon-triplet-fill.json', id='fly-me-to-the-moon-triplet-fill',
         title='Fly Me to the Moon · Triplet Fill', difficulty=4,
         bars=[(65, 'Ride groove'), (66, 'Triplet fill with kick'), (67, 'Crash + snare on 1'), (68, 'Ride groove')],
         focus=["Kick on the swung 'and'", 'Hands and kick inside a triplet', 'Landing on the crash'],
         part='The end of the last "In other words": the triplet fill',
         description="The ride plays quarter notes with snare + hi-hat foot on 2 and 4 and the kick on 1, 3 and the swung 'and' of 2 and 4. Bar 2 is the triplet fill: ride + kick on 1, snare + floor tom on the 'and' of 1, then on beats 2, 3 and 4 snare + floor tom on the beat, the kick on the middle third and snare + floor tom on the 'and'. Bar 3 lands with crash + snare on 1 and goes back to the groove."),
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
