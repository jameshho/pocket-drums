#!/usr/bin/env python3.13
"""Builds the Hysteria lessons from the full score.

Each lesson takes four bars in a row of patterns/s38f-hysteria-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/hysteria-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's38f-hysteria-full.json')

LESSONS = [
    dict(file='s38a-hysteria-intro.json', id='hysteria-intro',
         title='Hysteria · Intro & Riff Groove', difficulty=4,
         bars=[(3, 'Toms and flams'), (4, 'Snare sixteenths on 4'), (5, 'Crash + riff groove'), (6, 'Riff groove')],
         focus=['Flams over a hi-hat pedal', 'Snare sixteenths into the riff', "Ride with an open hi-hat on every 'and'"],
         part='The end of the intro and the start of the riff groove',
         description="Bars 1 and 2 are the end of the intro: mid tom, floor tom and kick on 1 and snare flams on 2 and 4, while the left foot plays the hi-hat pedal in eighth notes. Bar 2 ends with four snare sixteenths on 4 instead of the flam. From bar 3 the right hand rides in eighth notes (with a crash on 1 of bar 3), the left hand opens the hi-hat on every 'and' and plays the snare on 2 and 4, and the kick plays every beat."),
    dict(file='s38b-hysteria-verse.json', id='hysteria-verse',
         title='Hysteria · Verse Groove & Flam Fill', difficulty=5,
         bars=[(17, 'Crash + verse groove'), (18, 'Verse groove'), (19, 'Verse groove'), (20, 'Flam fill')],
         focus=["Kick on 1, the 'and' of 1 and the 'e' of 2", "Open hi-hat on every 'and'", 'Flams between kicks'],
         part='The second half of the verse and the flam fill into the chorus',
         description="The verse kick pattern is 1, the 'and' of 1, the 'e' of 2, then the same from 3. The hi-hat plays on every beat, with the snare on 2 and 4, and opens on every 'and'; bar 1 starts with a crash. Bar 4 is the fill into the chorus: snare flams on 1, the 'and' of 2 and 4, high tom + floor tom on the 'a' of 1, the 'e' of 3 and the 'and' of 4, with the kick filling the sixteenths in between."),
    dict(file='s38c-hysteria-chorus.json', id='hysteria-chorus',
         title='Hysteria · Chorus', difficulty=6,
         bars=[(25, 'Chorus groove'), (26, 'Chorus groove'), (27, 'Two kicks at the end'), (28, 'Linear crash fill')],
         focus=["Kick on the 'a' of 1, 2 and 3", "Snare on the 'e' of 3", 'Crash on every eighth in the fill'],
         part='The second half of the chorus and the fill out of it',
         description="The chorus follows the bass riff: kick on 1, the 'a' of 1, the 'a' of 2, the 'a' of 3 and the 'e' of 4. The hands play crash on 1, ride on the 'ands', snare on 2 and 4, an open hi-hat on the 'a' of 2 and an extra snare on the 'e' of 3; nothing is played on 3 itself. Bar 3 ends with two kicks, on the 'and' and 'a' of 4, instead of the one on the 'e'. Bar 4 is the fill: the crash on every eighth over snare or kick, with single snares and kicks on the sixteenths in between, then flams on 4 and its 'and'."),
    dict(file='s38d-hysteria-fills.json', id='hysteria-fills',
         title='Hysteria · Snare Build', difficulty=6,
         bars=[(45, 'Chorus groove'), (46, 'Chorus groove'), (47, "Kick on the 'a' of 4"), (48, 'Snare build')],
         focus=['The chorus kick pattern', 'Five snare sixteenths in a row', "Crash + kick on the 'e' of 1"],
         part='The end of the second chorus and the snare build out of it',
         description="Two bars of the chorus groove; bar 3 ends with one kick on the 'a' of 4 instead of the 'e'. Bar 4 is the build out of the second chorus: snare on 1, crash + kick on the 'e', kick on the 'a', crash + snare on 2, five snare sixteenths from the 'and' of 2, kick on the 'a' of 3 and crash + snare on 4."),
    dict(file='s38e-hysteria-ending.json', id='hysteria-ending',
         title='Hysteria · Ending', difficulty=6,
         bars=[(80, 'Outro groove + pickup'), (81, 'Kick on every eighth'), (82, 'Ending figure'), (83, 'Last crash')],
         focus=['Crash on every eighth', 'Kick in a 3-3-2 rhythm', 'Snare + floor tom against the kick'],
         part='The end of the outro and the ending',
         description="Bar 1 is the outro groove: crash on every eighth, kick on 1, the 'and' of 1 and the 'e' of 2 and the same from 3, snare on 2 and 4, and a snare pickup on the 'a' of 4. Bar 2 puts the kick under every crash, with the snare on 2 and 4. Bar 3 is the ending figure: the kick plays a 3-3-2 rhythm (1, the 'a' of 1, the 'and' of 2, then the same from 3) and snare + floor tom together fill every sixteenth in between. Bar 4 is the last crash + kick."),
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
