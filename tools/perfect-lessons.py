#!/usr/bin/env python3.13
"""Builds the Perfect lessons from the full score.

Each lesson takes four bars in a row of patterns/s33f-perfect-full.json, a
real passage of the song, so it can be practised on its own (and played along
with the recording) before the full song.

    python3.13 tools/perfect-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's33f-perfect-full.json')

LESSONS = [
    dict(file='s33a-perfect-groove.json', id='perfect-groove',
         title='Perfect · 12/8 Groove', difficulty=3,
         bars=[(5, 'Groove'), (6, 'Groove'), (7, 'Groove'), (8, 'Stop')],
         focus=['Counting 1-2-3 4-5-6 in 12/8', 'Cross-stick on 2 and 4', 'Closing the hi-hat with the foot'],
         part='The second half of the pre-chorus and its stop',
         description="Count each bar as four beats of three eighths. The hi-hat plays every eighth, the cross-stick lands on beats 2 and 4, and the kick plays 1, the last eighth of beat 2, and 3, so the two kicks in the middle sit right next to each other. Bars 1 to 3 are the groove. Bar 4 is the stop that ends the pre-chorus: open the hi-hat on beat 3, close it with the foot on the next eighth, then let the bar ring out."),
    dict(file='s33b-perfect-interlude.json', id='perfect-interlude',
         title='Perfect · Chorus Fill & Interlude', difficulty=3,
         bars=[(15, 'Ride on 1'), (16, 'Mid and floor tom'), (17, 'Ride on the beats'), (18, 'Ride and tom run')],
         focus=['A short tom fill in triplet eighths', 'Open and closed hi-hat', 'Dotted quarters on the ride'],
         part='The end of the first chorus and the interlude',
         description="Bar 1 starts with the ride on 1, with the kick and the hi-hat foot, then plays the groove. Bar 2 is the fill: open the hi-hat on beat 3, play the mid tom on its last eighth and the floor tom on 4, closing the hi-hat with the foot. Bars 3 and 4 are the interlude: no kick, only the ride on the beats. Beat 4 of bar 3 and beat 2 of bar 4 add the ride on their last eighth, and bar 4 runs down the toms on beat 4."),
    dict(file='s33c-perfect-fills.json', id='perfect-fills',
         title='Perfect · Pre-Chorus Flam Fill', difficulty=3,
         bars=[(31, 'Crash + snare groove'), (32, 'Open hi-hat on the last eighth'), (33, 'Groove'), (34, 'Crash, flam, toms')],
         focus=['Snare on 2 and 4', 'Kick on the last eighth of beat 3', 'A flam on the snare'],
         part='The second pre-chorus and its fill',
         description="From verse 2 the cross-stick becomes a full snare on 2 and 4. Bar 1 opens with a crash and the kick and hi-hat foot together on 1. Bar 2 opens the hi-hat on the last eighth and closes it on the next 1. Bar 4 keeps the groove for two beats, then plays crash + kick on 3, a kick on its last eighth, and on beat 4 a snare flam, high tom and mid tom."),
    dict(file='s33d-perfect-chorus-fills.json', id='perfect-chorus-fills',
         title='Perfect · Chorus Flam Fill', difficulty=4,
         bars=[(39, 'Crash + groove'), (40, 'Groove'), (41, 'Crash + groove'), (42, 'Sixteenths inside the fill')],
         focus=['A flam on the high tom', 'Kick on the last eighth of beat 3', 'Two sixteenths inside a triplet eighth'],
         part='The end of the second chorus',
         description="The snare groove with a crash on 1 of bars 1 and 3. Bar 4 keeps the groove for two beats, plays hi-hat + kick on 3, then a high-tom flam on its second eighth and a kick on its last eighth. Beat 4 starts with snare and high tom as two sixteenths inside one eighth, then the mid and floor tom."),
    dict(file='s33e-perfect-last-chorus.json', id='perfect-last-chorus',
         title='Perfect · Ride & Last Chorus', difficulty=4,
         bars=[(51, 'Crash + ride groove'), (52, 'Ride groove'), (53, 'Crash + ride groove'), (54, 'Two flams and kicks')],
         focus=['Groove on the ride', 'Kick on the last eighth of beat 3', 'Flams moving down the toms'],
         part='The last chorus and its final fill',
         description="The last third of the song moves the right hand to the ride, with the snare on 2 and 4 and a crash on 1 of bars 1 and 3. Bar 4 is the last fill: ride on the first eighth of beat 3, a high-tom flam on its second eighth, a kick on its last eighth, then a mid-tom flam on 4 and the floor tom. The kick also plays 3 and the last eighth of the bar."),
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
