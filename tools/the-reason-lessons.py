#!/usr/bin/env python3.13
"""Builds The Reason lessons from the full score.

Each lesson takes four bars in a row of patterns/s49h-the-reason-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/the-reason-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's49h-the-reason-full.json')

LESSONS = [
    dict(file='s49a-the-reason-pre-chorus.json', id='the-reason-pre-chorus',
         title='The Reason · Pre-chorus', difficulty=2,
         bars=[(12, 'Verse groove'), (13, 'Verse groove'), (14, 'Verse groove'), (15, 'Open hi-hat lead-in')],
         focus=['Eighth-note groove', 'Opening the hi-hat', "Kick on the 'a' of 3"],
         part='Pre-chorus: the groove and its open hi-hat lead-in',
         description="Three bars of the verse groove: eighth notes on the hi-hat, kick on 1 and 3, snare on 2 "
                     "and 4. Bar 4 opens the hi-hat from beat 2 to the end of the bar and adds a kick on the "
                     "'a' of 3, a sixteenth after the hi-hat on the 'and'."),
    dict(file='s49b-the-reason-chorus-1.json', id='the-reason-chorus-1',
         title='The Reason · First Chorus', difficulty=2,
         bars=[(16, 'Crash'), (17, 'Open hi-hat on 4'), (18, 'Crash'), (19, 'Open hi-hat on 4')],
         focus=['Crash on 1 every other bar', 'Open hi-hat on beat 4', 'Closing the hi-hat on 1'],
         part='First chorus: crashes and open hi-hats',
         description="The verse groove with a two-bar shape: a crash with the kick on 1 of the first bar, then "
                     "the hi-hat opens on beat 4 and its 'and' at the end of the second. Close the hi-hat right "
                     "on the next 1 so the crash stands out."),
    dict(file='s49c-the-reason-ride-chorus.json', id='the-reason-ride-chorus',
         title='The Reason · Ride Chorus', difficulty=2,
         bars=[(36, 'Crash + ride'), (37, "Kick on the 'and' of 4"), (38, 'Crash + ride'), (39, "Kick on the 'and' of 4")],
         focus=['Eighth notes on the ride', "Kick on the 'and' of 4", 'Crash on 1 every other bar'],
         part='Second chorus: the ride groove',
         description="The second chorus moves the right hand to the ride: eighth notes, kick on 1 and 3, snare "
                     "on 2 and 4. Every other bar starts with a crash, and the bar in between adds a kick on the "
                     "'and' of 4 that pushes into the next crash."),
    dict(file='s49d-the-reason-chorus-kicks.json', id='the-reason-chorus-kicks',
         title='The Reason · Chorus Kicks', difficulty=3,
         bars=[(44, "Kicks on the 'ands'"), (45, 'Snare sixteenths'), (46, "Kicks on the 'ands'"), (47, 'Crash + snare on 4')],
         focus=["Kicks on the 'and' of 2 and of 4", "Sixteenth kick on the 'a' of 3", 'Crash + snare on 4'],
         part='Second half of the chorus: more kicks and hits on 4',
         description="The ride groove gets busier: kicks on the 'and' of 2 and the 'and' of 4 as well as 1 and 3. "
                     "In bars 2 and 4 a sixteenth kick on the 'a' of 3 leads to a crash with the snare on 4. "
                     "Bar 2 follows it with two snare sixteenths; bar 4 goes back to the ride with a kick on the "
                     "'and'."),
    dict(file='s49e-the-reason-fill-and-stop.json', id='the-reason-fill-and-stop',
         title='The Reason · Tom Fill & Stop', difficulty=4,
         bars=[(49, 'Two crashes'), (50, "Kicks on the 'ands'"), (51, 'Flam and tom fill'), (52, 'Crash and stop')],
         focus=['Crashes on 4 and its "and"', 'A flam then high, mid and floor tom', 'Holding the stop'],
         part='End of the second chorus: the tom fill and the stop',
         description="Bar 1 ends with two crashes, on 4 (with the snare) and on its 'and' (with the kick). Bar 3 "
                     "is the fill: crash and kick on 1, a sixteenth kick on the 'a' of 1, open hi-hat and snare "
                     "on 2 with a kick on its 'a', a flam on 3, the high tom on its 'and', the mid tom on 4 and "
                     "two floor-tom sixteenths. Bar 4 is one crash with the kick, then silence."),
    dict(file='s49f-the-reason-build.json', id='the-reason-build',
         title='The Reason · Into the Last Chorus', difficulty=2,
         bars=[(57, 'Verse groove'), (58, 'Verse groove'), (59, 'Open hi-hat bar'), (60, 'Crash + ride')],
         focus=['Coming back in after the break', 'A whole bar of open hi-hat', 'Moving from hi-hat to ride'],
         part='After the break: the build into the last chorus',
         description="Two bars of the verse groove, then a bar with the hi-hat open on every eighth and a kick on "
                     "the 'a' of 3. Bar 4 is the start of the last chorus: crash and kick on 1, then the right "
                     "hand moves to the ride."),
    dict(file='s49g-the-reason-ending.json', id='the-reason-ending',
         title='The Reason · Ending', difficulty=3,
         bars=[(73, "Kick on the 'and' of 4"), (74, 'Crash + ride'), (75, 'Held last note'), (76, 'Last crash')],
         focus=["Kick on the 'and' of 4", "Sixteenth kick on the 'a' of 3", 'Letting the last notes ring'],
         part='End of the last chorus and the last crash',
         description="Two bars of the ride chorus. Bar 3 adds kicks on the 'and' of 2 and the 'a' of 3, then ends "
                     "with an open hi-hat and snare on 4, held for the whole beat. Bar 4 is the last crash with "
                     "the kick on 1, left to ring."),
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
