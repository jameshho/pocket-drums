#!/usr/bin/env python3
"""Builds the Zombie lessons from the full score.

Each lesson takes four bars of patterns/s27e-zombie-full.json with the hard
parts of the song, so they can be practised on their own before the full
song.

    python3 tools/zombie-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's27e-zombie-full.json')

LESSONS = [
    dict(file='s27a-zombie-intro.json', id='zombie-intro',
         title='Zombie · Intro & Chorus', difficulty=3,
         bars=[(2, 'Crash + groove'), (3, "Crash push on the 'and' of 4"), (8, 'Crash push'), (9, 'Pushes and fill')],
         focus=["Kick on the 'and' of 1, 2 and 4", "Crash on the 'and' of 4", 'Loose open hi-hat'],
         part='Intro groove, crash pushes and the fill',
         description="The intro and the chorus share this groove: loose open hi-hat eighths, the snare on 2 and 4, "
                     "and the kick on 1, the 'and' of 1, the 'and' of 2, 3, the 'and' of 3 and the 'and' of 4. "
                     "Bars 2 and 3 end with a crash + snare on the 'and' of 4 that pushes into the next bar; "
                     "bar 2 starts with a closed hi-hat and leaves out the kick on the 'and' of 1. Bar 4 crashes on the 'and' of 2 and of 3, then plays two snares and two high toms."),
    dict(file='s27b-zombie-verse.json', id='zombie-verse',
         title='Zombie · Verse Groove', difficulty=3,
         bars=[(10, 'Crash + sixteenths'), (11, "Open hi-hat on the 'and' and 'a' of 4"), (12, 'Groove'), (13, 'High tom + crash')],
         focus=['Sixteenth-note hi-hat', 'Cross-stick on 2 and 4', 'Small fills inside the groove'],
         part='Verse groove and its small fills',
         description="The verse moves the hi-hat to sixteenth notes and the snare to a cross-stick on 2 and 4: "
                     "lay the stick across the snare and click the rim. The kick stays where it was in the intro. "
                     "Bar 2 drops the kick on the 'and' of 1 and the 'and' of 4 and opens the hi-hat on the "
                     "last two sixteenths. Bar 4 ends with a high tom on the 'and' of 4 and a crash on its 'a'."),
    dict(file='s27c-zombie-riff.json', id='zombie-riff',
         title='Zombie · Instrumental Riff', difficulty=4,
         bars=[(70, 'Crash + riff'), (71, 'Riff'), (72, "Snare on the 'a' of 4"), (73, 'Snare sixteenths')],
         focus=['Snare between hi-hat and kick', 'Sixteenth-note snare run', 'Crash on the beat'],
         part='The instrumental riff',
         description="The instrumental plays the guitar riff. Beat 1 is two crashes with the kick. Then: snare, "
                     "kick and crash or hi-hat on 2, an open hi-hat + kick on its 'and' and a snare on its 'a'; on "
                     "3, a hi-hat + kick, a snare on the 'e' and a hi-hat + kick on the 'and'; crash + snare on 4. "
                     "The kick plays with every hi-hat. Bar 4 ends with ten snare sixteenths from the 'and' of 2, "
                     "with the kick on each beat and its 'and'."),
    dict(file='s27d-zombie-last-chorus.json', id='zombie-last-chorus',
         title='Zombie · Last Chorus', difficulty=4,
         bars=[(90, 'Riff on the hi-hat'), (91, 'Two crashes on 4'), (94, 'Crash and snare on every beat'), (97, 'Snare and tom fill')],
         focus=['Kick on every eighth', 'Crash + snare on every beat', 'Snare and high tom fill'],
         part='Last-chorus riff, crash beats and the fill',
         description="In the last chorus the kick plays every eighth note. Bars 1 and 2 put the riff on the open "
                     "hi-hat, with the snare on the 'a' of 2 and the 'e' of 3; bar 2 ends with crash + snare on 4 "
                     "and its 'and'. Bar 3 plays crash + snare + kick on every beat with an open hi-hat on each "
                     "'and'. Bar 4 is snare + open hi-hat on every eighth, a crash on the 'and' of 3, then snare, "
                     "snare, high tom, high tom."),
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
