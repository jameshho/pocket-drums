#!/usr/bin/env python3
"""Builds the Californication lessons from the full score.

Each lesson takes four bars of patterns/s35e-californication-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3 tools/californication-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's35e-californication-full.json')

LESSONS = [
    dict(file='s35a-californication-verse.json', id='californication-verse',
         title='Californication · Verse Groove', difficulty=4,
         bars=[(2, 'Verse groove'), (9, 'Open hi-hat on 4'), (10, 'Eighth-note groove'), (11, "Held hi-hat on 4")],
         focus=["Snare on the 'e' and 'a' of 2", "Kick on the 'and' of 3", "Snare on the 'a' of 4"],
         part='Verse groove and the first ending',
         description="The verse groove puts the snare in between the hi-hats: on beat 2 the snare plays 2, its 'e' and its 'a' with the hi-hat on the 'and'; beat 3 is hi-hat, snare on the 'e', then hi-hat + kick on the 'and'; beat 4 is snare, hi-hat, snare on the 'a'. Bar 2 opens the hi-hat on 4. Bars 3 and 4 are the first ending: the same idea in eighths, kick on 1 and 3, snare on 2 and 4 with a snare on the 'a' of 2 and of 4."),
    dict(file='s35b-californication-pre-chorus.json', id='californication-pre-chorus',
         title='Californication · Pre-Chorus Push & Snare Fill', difficulty=4,
         bars=[(29, "Crash push on the 'a' of 4"), (30, 'Crash + groove'), (32, "Kick on the 'and' of 4"), (33, 'Snare fill')],
         focus=["Crash + kick on the 'a' of 4", 'Snare sixteenths', 'Kick inside the fill'],
         part='Pre-chorus push and the snare fill into the chorus',
         description="Bar 1 ends with a crash + kick on the 'a' of 4, a sixteenth early, and bar 2 crashes again on 1. Bar 3 adds a kick on the 'and' of 4 under the hi-hat. Bar 4 is the fill into the chorus: kick on 1 and its 'a', snare on 2 and its 'a', then hi-hat + kick on 3 and seven sixteenths on the snare."),
    dict(file='s35c-californication-chorus.json', id='californication-chorus',
         title='Californication · Chorus Pushes & Stop', difficulty=5,
         bars=[(72, 'Push over the bar line'), (73, 'Tied beat 1'), (76, 'Flam and crash hits'), (77, 'Stop')],
         focus=["Crash + kick on the 'and' of 4, held over", 'Flam into crash hits', 'Counting a silent bar'],
         part='Chorus pushes, crash hits and the stop',
         description="Bar 1 plays kick + hi-hat on 3 and its 'and', then a crash + kick on the 'and' of 4 that is held over the bar line: in bar 2 don't hit on 1, come in with the snare on the 'e', with kicks on the 'and' of 1, the 'e' and 'and' of 3 and the 'a' of 4. Bar 3 is the end of the chorus: kicks on the 'and' and 'a' of 2, a flam on 3, then crash + kick on the 'and' of 3, 4 and the 'and' of 4. Bar 4 is silent until a snare on the 'a' of 4."),
    dict(file='s35d-californication-fills.json', id='californication-fills',
         title='Californication · Tom Fills & Ending', difficulty=5,
         bars=[(93, 'High tom, snare + floor tom'), (103, 'Snare and high tom'), (115, 'Snare + floor tom run'), (122, 'Ending')],
         focus=['Snare and floor tom together', 'Sixteenth-note crescendo', 'Flam into the last hits'],
         part='The fills out of the solo, verse 3 and the last pre-chorus, and the ending',
         description="Bar 1 ends the guitar solo: high tom on the 'and' of 3, snare + floor tom together on 4, kick on its 'and'. Bar 2 builds into the interlude with snares on the 'and' and 'a' of 3, then snare, snare, high tom, high tom on 4. Bar 3 hits snare + floor tom together in sixteenths from the 'and' of 3, getting louder. Bar 4 is the last bar of the song: a flam on 3, then crash + kick on the 'and' of 3, 4 and the 'and' of 4."),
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
