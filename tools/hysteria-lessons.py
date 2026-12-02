#!/usr/bin/env python3
"""Builds the Hysteria lessons from the full score.

Each lesson takes four bars of patterns/s38e-hysteria-full.json with the hard
parts of the song, so they can be practised on their own before the full song.

    python3 tools/hysteria-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's38e-hysteria-full.json')

LESSONS = [
    dict(file='s38a-hysteria-intro.json', id='hysteria-intro',
         title='Hysteria · Intro & Riff Groove', difficulty=4,
         bars=[(4, 'Toms, flam and snare run'), (5, 'Riff groove'), (8, 'Snare sixteenths on 4'), (32, 'Snare and flam fill')],
         focus=['Flams over a hi-hat pedal', "Ride with an open hi-hat on every 'and'", 'Snare sixteenths into the next bar'],
         part='Intro, the riff groove and its fills',
         description="Bar 1 is the intro: mid tom, floor tom and kick on 1, a snare flam on 2 and four snare sixteenths on 4, while the left foot plays the hi-hat pedal in eighth notes. From bar 2 the right hand rides in eighth notes and the left hand opens the hi-hat on every 'and' and plays the snare on 2 and 4, with the kick on every beat. Bar 4 ends with snare on the 'and' and 'a' of 3, on 4, and a flam on the 'and' of 4."),
    dict(file='s38b-hysteria-verse.json', id='hysteria-verse',
         title='Hysteria · Verse Groove', difficulty=5,
         bars=[(13, 'Crash + verse groove'), (16, 'Snare sixteenths on 4'), (17, 'Hi-hat on every eighth'), (20, 'Flam fill')],
         focus=["Kick on 1, the 'and' of 1 and the 'e' of 2", "Open hi-hat on every 'and'", 'Flams between kicks'],
         part='Verse groove and the flam fill into the chorus',
         description="The verse kick pattern is 1, the 'and' of 1, the 'e' of 2, then the same from 3. In bars 1 and 2 the hi-hat plays only on 1, 3 and the 'ands' (open), and the snare is alone on 2 and 4; bar 3 adds the hi-hat on the snare too. Bar 4 is the fill into the chorus: snare flams, high tom + floor tom, with the kick filling the sixteenths in between."),
    dict(file='s38c-hysteria-chorus.json', id='hysteria-chorus',
         title='Hysteria · Chorus', difficulty=6,
         bars=[(21, 'Chorus groove'), (24, 'Tom + crash ending'), (27, 'Two kicks at the end'), (28, 'Linear crash fill')],
         focus=["Kick on the 'a' of 1, 2 and 3", "Snare on the 'e' of 3", 'Crash on every eighth in the fill'],
         part='Chorus groove and the fill out of the chorus',
         description="The chorus follows the bass riff: kick on 1, the 'a' of 1, the 'a' of 2, the 'a' of 3 and the 'e' of 4. The hands play crash on 1, ride, snare on 2 and 4, an open hi-hat on the 'a' of 2 and an extra snare on the 'e' of 3. Bar 2 ends with high + floor tom on 4 and crash + snare on the 'and'. Bar 4 is the fill: the crash on every eighth over snare and kick, with single snares and kicks in between, then flams on 4 and its 'and'."),
    dict(file='s38d-hysteria-fills.json', id='hysteria-fills',
         title='Hysteria · Builds & Ending', difficulty=6,
         bars=[(48, 'Snare build'), (52, 'Flam and tom fill'), (60, 'Flams between kicks'), (82, 'Ending figure')],
         focus=['Five snare sixteenths in a row', 'Flams on the off-beats', 'Hands against the kick in the ending'],
         part='The snare build, the solo fills and the ending',
         description="Bar 1 is the build out of the second chorus: snare, then crash + kick on the 'e', crash + snare on 2, five snare sixteenths from the 'and' of 2 and crash + snare on 4. Bars 2 and 3 are the fills of the interlude and the solo: snare flams on and off the beat, high + floor tom, with the kick in between. Bar 4 is the ending figure: the kick plays a 3-3-2 rhythm (1, the 'a' of 1, the 'and' of 2, then the same from 3) and snare + floor tom fill the gaps."),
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
