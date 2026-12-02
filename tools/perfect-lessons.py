#!/usr/bin/env python3
"""Builds the Perfect lessons from the full score.

Each lesson takes four bars of patterns/s33e-perfect-full.json with the hard
parts of the song, so they can be practised on their own before the full song.

    python3 tools/perfect-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's33e-perfect-full.json')

LESSONS = [
    dict(file='s33a-perfect-groove.json', id='perfect-groove',
         title='Perfect · 12/8 Groove', difficulty=3,
         bars=[(1, 'Crash + groove'), (4, 'Open hi-hat on the last eighth'), (5, 'Groove'), (8, 'Stop')],
         focus=['Counting 1-2-3 4-5-6 in 12/8', 'Cross-stick on 2 and 4', 'Closing the hi-hat with the foot'],
         part='Pre-chorus groove and its stop',
         description="Count each bar as four beats of three eighths. The hi-hat plays every eighth, the cross-stick lands on beats 2 and 4, and the kick plays 1, the last eighth of beat 2, and 3, so the two kicks in the middle sit right next to each other. Bar 2 opens the hi-hat on the last eighth and closes it on the next 1. Bar 4 is the stop: open the hi-hat on beat 3, close it with the foot on the next eighth, then let the bar ring out."),
    dict(file='s33b-perfect-interlude.json', id='perfect-interlude',
         title='Perfect · Chorus Fills & Interlude', difficulty=3,
         bars=[(12, 'Open hi-hat, high and mid tom'), (16, 'Mid and floor tom'), (17, 'Ride on the beats'), (18, 'Ride and tom run')],
         focus=['Short tom fills in triplet eighths', 'Open and closed hi-hat', 'Dotted quarters on the ride'],
         part='The fills at the end of the first chorus and the interlude',
         description="Bar 1 opens the hi-hat on the second eighth of beat 3, closes it on the third, then plays a cross-stick, high tom and mid tom on beat 4. Bar 2 opens the hi-hat on beat 3 and plays the mid tom on its last eighth and the floor tom on 4, closing the hi-hat with the foot. Bars 3 and 4 are the interlude: no kick, only the ride on the beats, with one beat split into a quarter and an eighth, and a run down the toms on beat 4."),
    dict(file='s33c-perfect-fills.json', id='perfect-fills',
         title='Perfect · Snare & Flam Fills', difficulty=4,
         bars=[(30, 'Snare + open hi-hat fill'), (34, 'Crash, flam, toms'), (38, 'Flam on the high tom'), (42, 'Sixteenths inside the fill')],
         focus=['Flams on the snare and toms', 'Kick on the last eighth of beat 3', 'Two sixteenths inside a triplet eighth'],
         part='The fills in the second pre-chorus and chorus',
         description="Each bar starts with two beats of the snare groove and fills beats 3 and 4. Bar 1 puts a snare with the hi-hat on the second eighth of 3, then opens the hi-hat with the snare on 4 before the high and mid tom. Bar 2: crash and kick on 3, a kick on its last eighth, then a flam on the snare and the high and mid tom. Bar 3 moves the flam to the high tom on 4, and bar 4 plays it on the second eighth of 3, then snare and high tom as two sixteenths on 4 before the mid and floor tom."),
    dict(file='s33d-perfect-last-chorus.json', id='perfect-last-chorus',
         title='Perfect · Ride & Last Chorus', difficulty=4,
         bars=[(46, 'Crash, snare + high tom'), (47, 'Crash + ride groove'), (50, 'Tom sixteenths + flam'), (54, 'Two flams and kicks')],
         focus=['Groove on the ride', 'Snare and tom together', 'Flams moving down the toms'],
         part='The ride section and the last-chorus fills',
         description="The last third of the song moves the right hand to the ride. Bar 1 ends the interlude: crash and kick on 3, a kick on its last eighth, then snare and high tom together, mid tom, floor tom. Bar 2 is the ride groove. Bar 3 plays two sixteenths on the high tom, the mid tom, then a flam on the snare and the mid and floor tom. Bar 4 has flams on the high tom and the mid tom, with kicks between them and on the last eighth."),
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
            'tempo': full['tempo'], 'timeSignature': full['timeSignature'], 'grouping': full['grouping'],
            'measures': bars,
            'song': {k: full['song'][k] for k in ('title', 'artist', 'video')} | {'part': L['part']},
        }
        with open(os.path.join(ROOT, 'patterns', L['file']), 'w') as f:
            json.dump(out, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print('wrote', L['file'])


if __name__ == '__main__':
    main()
