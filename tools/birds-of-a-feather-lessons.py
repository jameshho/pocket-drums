#!/usr/bin/env python3
"""Builds the BIRDS OF A FEATHER lessons from the full score.

Each lesson takes four bars of patterns/s39e-birds-of-a-feather-full.json with the hard
parts of the song, so they can be practised on their own before the full song.

    python3 tools/birds-of-a-feather-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's39e-birds-of-a-feather-full.json')

LESSONS = [
    dict(file='s39a-birds-of-a-feather-groove.json', id='birds-of-a-feather-groove',
         title='BIRDS OF A FEATHER · Verse Groove', difficulty=3,
         bars=[(1, 'Main groove'), (2, 'Main groove'), (17, 'Verse groove'), (18, 'Snare on 4 and its e')],
         focus=["Kick on 1, the 'a' of 1 and the 'and' of 2 and 3", 'Hi-hat sixteenths that stop for the snare', "Two snares on 4 and its 'e'"],
         part='The main groove and the end of the verse',
         description="The right hand plays hi-hat sixteenths and leaves them out where the snare plays on 2 and 4; the kick plays 1, the 'a' of 1, the 'and' of 2 and the 'and' of 3. The song keeps this groove for most of its length. Bar 4 is the end of the verse: snare on 4 and its 'e', then the hi-hat on the 'and'."),
    dict(file='s39b-birds-of-a-feather-chorus.json', id='birds-of-a-feather-chorus',
         title='BIRDS OF A FEATHER · Chorus & Tom Pickup', difficulty=3,
         bars=[(19, 'Crash + groove'), (20, 'Groove'), (25, 'Groove'), (26, 'Tom pickup')],
         focus=['Crash on 1 in place of the hi-hat', 'Three bars of rest, then the toms', 'High tom, then floor tom, in sixteenths'],
         part='Chorus groove and the tom pickup',
         description="The chorus starts with a crash on 1 in place of the first hi-hat, then the groove: hi-hat sixteenths, snare 2 and 4, kick 1, the 'a' of 1 and the 'and' of 2 and 3. Bar 4 is the pickup at the end of the first half of the chorus: the drums stop for three beats, then two high-tom and two floor-tom sixteenths on 4."),
    dict(file='s39c-birds-of-a-feather-pickups.json', id='birds-of-a-feather-pickups',
         title='BIRDS OF A FEATHER · Pickups', difficulty=4,
         bars=[(32, 'Groove'), (33, 'Extra kick on the a of 4'), (34, 'Snare and tom pickup'), (74, 'Last chorus pickup')],
         focus=["Kick on the 'a' of 4 into the next bar", 'Hi-hat eighths with snare on 1, 2 and 3', "Snare on 4 and its 'e', high tom on the 'and'"],
         part='The pickups out of the chorus',
         description="Bar 2 adds a kick on the 'a' of 4. Bar 3 changes the feel: hi-hat eighths, snare with the hi-hat on 1, 2 and 3, the kick on every 'and', then snare on 4 and its 'e' and the high tom on the 'and'. Bar 4 is the pickup out of the last chorus: no hi-hat on the 'a' of 2 and the 'a' of 3, then the same snare and tom pickup."),
    dict(file='s39d-birds-of-a-feather-breakdown.json', id='birds-of-a-feather-breakdown',
         title='BIRDS OF A FEATHER · Breakdown & Outro', difficulty=4,
         bars=[(60, 'Hi-hat on the kick rhythm'), (62, 'Two hi-hats into the next bar'), (66, 'Snare and tom fill'), (83, 'Outro groove')],
         focus=["The kick's rhythm on the hi-hat", 'Snares between the kicks', 'An outro groove without snare'],
         part='The breakdown, its fill and the outro',
         description="Bar 1 is the breakdown: the hi-hat plays the kick's rhythm (1, the 'a' of 1, the 'and' of 2 and 3) and 4, with no feet. Bar 2 rests until two hi-hat sixteenths at the end. Bar 3 is the fill into the last chorus: snare on 1 and its 'e', kick on 2, snare on the 'and' and 'a' of 2, hi-hat with the kick on the 'and' of 3, then snare, high tom and floor tom on 4. Bar 4 is the outro: hi-hat eighths plus the 'e' of 3, the groove's kick and no snare."),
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
