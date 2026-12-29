#!/usr/bin/env python3.13
"""Builds the Believer lessons from the full score.

Each lesson takes four bars in a row of patterns/s40h-believer-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/believer-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's40h-believer-full.json')

LESSONS = [
    dict(file='s40a-believer-intro.json', id='believer-intro',
         title='Believer · Intro Groove', difficulty=3,
         bars=[(1, 'Kick + floor tom + snare'), (2, 'Intro groove'), (3, 'Intro groove'), (4, 'No triplet')],
         focus=['Snare on 3 (half-time feel)', 'Floor-tom triplet on 4', 'Leaving space on 2'],
         part='The intro',
         description="The groove the whole song is built on. Kick and floor tom together on 1 (bar 1 adds the snare), nothing on 2, snare on 3, and an eighth-note triplet on the floor tom on 4 that leads back to 1. Bar 4 leaves the triplet out and rests on 4."),
    dict(file='s40b-believer-pre-chorus.json', id='believer-pre-chorus',
         title='Believer · Pre-chorus', difficulty=3,
         bars=[(21, 'Open hi-hat + crash'), (22, 'Pre-chorus groove'), (23, 'Pre-chorus groove'), (24, 'No triplet')],
         focus=['Crash on 2', 'Crash on the first note of the triplet', 'Kick on 1 only'],
         part='The first half of the pre-chorus',
         description="Kick on 1, crash on 2, snare on 3, and the floor-tom triplet on 4 now starts with a crash. Bar 1 opens the hi-hat with the kick on 1. Bar 4 rests on 4, ready for the next four bars."),
    dict(file='s40c-believer-chorus.json', id='believer-chorus',
         title='Believer · Chorus', difficulty=4,
         bars=[(29, '"Pain!"'), (30, 'Chorus groove'), (31, 'Chorus groove'), (32, 'Hi-hat on 4')],
         focus=['Open hi-hat with the snare on 3', 'Hi-hat + floor-tom triplet on 4', 'Hi-hat quarter notes'],
         part='The start of the chorus',
         description='Bar 1 is the "Pain!" bar: kick on 1, rest on 2, snare and open hi-hat on 3, then a triplet of hi-hat and two floor-tom notes on 4. From bar 2 the hi-hat plays quarter notes with the kick on 1 and the snare on 3, and the triplet comes back on 4. Bar 4 plays a plain hi-hat on 4.'),
    dict(file='s40d-believer-crash-chorus.json', id='believer-crash-chorus',
         title="Believer · Crash Chorus & Flam Fill", difficulty=5,
         bars=[(37, "Crash with kicks on the 'ands'"), (38, "Kick on the 'and' of 3"), (39, "Kicks on the 'ands'"), (40, 'Triplet flam fill')],
         focus=["Kick on the 'and' of 1 and 2", 'Crash on every beat', 'Flams inside a triplet fill'],
         part='The second half of the chorus and its fill',
         description="The chorus moves to the crash, and the kick adds the 'and' of 1 and 2 (bars 1 and 3) or the 'and' of 3 (bar 2). Bar 1 starts on the open hi-hat. Bar 4 is the fill: crash + kick on 1, a crash and two kicks in triplets on 2, a snare flam, kick and high-tom flam on 3, then kick and two floor toms on 4."),
    dict(file='s40e-believer-verse-2.json', id='believer-verse-2',
         title='Believer · Triplet Verse', difficulty=4,
         bars=[(45, 'Hi-hat triplets'), (46, 'Hi-hat triplets'), (47, 'Hi-hat triplets'), (48, 'Hi-hat on 4')],
         focus=['Eighth-note triplets on the hi-hat', 'Kick and snare on the first note of the triplet', 'Floor-tom triplet on 4'],
         part='The first half of verse 2',
         description="Verse 2 fills every beat with an eighth-note triplet. The kick (beat 1) or snare (beat 3) plays the first note of the triplet and the hi-hat the other two; on 2 the first note is a rest. Beat 4 is a floor-tom triplet, and in bar 4 it goes back to the hi-hat."),
    dict(file='s40f-believer-pre-chorus-2.json', id='believer-pre-chorus-2',
         title='Believer · Pre-chorus 2', difficulty=5,
         bars=[(57, 'Open hi-hat + triplets'), (58, 'Hi-hat triplets'), (59, 'Hi-hat triplets'), (60, '"It rained down"')],
         focus=['Hi-hat triplets on all of beat 2', 'Floor-tom triplet on 4', 'Tom fill into a stop'],
         part='The end of the second pre-chorus',
         description='Like verse 2, but the hi-hat plays all three notes of the triplet on 2. Bar 1 opens the hi-hat on 1. Bar 4 ("it rained down") is a short fill: kick and two floor toms on 1, high and mid tom on 2, one snare on 3, and a rest on 4 before "Pain!".'),
    dict(file='s40g-believer-last-chorus.json', id='believer-last-chorus',
         title='Believer · Last Chorus', difficulty=6,
         bars=[(89, 'Floor-tom roll'), (90, 'Open hi-hat chorus'), (91, "Kicks on the 'ands'"), (92, 'Triplet tom fill')],
         focus=['Thirty-second notes on the floor tom, getting louder', "Open hi-hat with kicks on the 'ands'", 'Triplet tom fill'],
         part='The start of the last chorus',
         description="Bar 1 is the build: thirty-second notes on the floor tom for two beats, getting louder, then open hi-hat and kick on 3 (\"Pain!\") and on 4. From bar 2 the open hi-hat plays every beat, the snare is on 3 and the kick adds the 'ands'. Bar 4 ends with a triplet of snare, kick and high tom on 3 and high, mid and floor tom on 4."),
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
