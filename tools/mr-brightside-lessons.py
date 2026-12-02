#!/usr/bin/env python3
"""Builds the Mr. Brightside lessons from the full score.

Each lesson takes four bars of patterns/s28e-mr-brightside-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3 tools/mr-brightside-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's28e-mr-brightside-full.json')

LESSONS = [
    dict(file='s28a-mr-brightside-verse.json', id='mr-brightside-verse',
         title='Mr. Brightside · Verse Groove', difficulty=4,
         bars=[(1, "Open hi-hat on the 'a' of 3 and 4"), (4, 'Straight sixteenths'), (9, "Crash + kick on the 'and' of 4"), (16, 'Break')],
         focus=['Sixteenth-note hi-hat with both hands', "Open hi-hat on the 'a'", 'Stop on beat 3'],
         part='Verse groove',
         description="The verse runs sixteenth notes on the hi-hat at 148, so alternate hands. On 2 and 4 the hand leaves the hi-hat to play the snare. Bar 1 opens the hi-hat on the 'a' of 3 and the 'a' of 4 (close it on the next beat); bar 2 is straight sixteenths; bar 3 adds a crash on 1 and a kick on the 'and' of 4. Bar 4 is the break: groove for two beats, then a kick on 3, open hi-hat + snare on its 'and' and on 4, and a kick on the 'and' of 4."),
    dict(file='s28b-mr-brightside-pre-chorus.json', id='mr-brightside-pre-chorus',
         title='Mr. Brightside · Pre-Chorus into Chorus', difficulty=4,
         bars=[(29, 'Crash + floor-tom eighths'), (31, 'Floor-tom eighths'), (32, 'Crash and kick fill'), (33, 'Chorus: open sixteenths')],
         focus=['Floor tom instead of hi-hat', 'Crash hits between the kicks', 'Sixteenth-note open hi-hat'],
         part='Pre-chorus tom groove, the fill and the start of the chorus',
         description="The pre-chorus moves the right hand to the floor tom in eighth notes, with the snare on 2, the 'and' of 2 and 4, and the kick on 1, 3 and the 'and' of 4. Bar 3 is the fill: kick on 1, crash + snare on its 'and', kicks on 2 and its 'and', crash + snare on 3 and its 'and', kick on 4. Bar 4 is the chorus: sixteenth notes on a loose, open hi-hat, snare on 2 and 4."),
    dict(file='s28c-mr-brightside-stop-and-tom-fill.json', id='mr-brightside-stop-and-tom-fill',
         title='Mr. Brightside · Stop & Tom Fill', difficulty=5,
         bars=[(63, 'Stop'), (64, 'Pickup back in'), (71, "Kick on the 'and' of 4"), (72, 'Snare-tom fill, 6 + 6 + 4')],
         focus=['Counting through a stop', 'Snare, high tom, floor tom in sixteenths', 'Grouping 6 + 6 + 4'],
         part='The stop in verse 2 and the snare-tom fill into its second half',
         description="Bar 1 stops after beat 1: count the three empty beats. Bar 2 comes back in on the 'and' of 1 with crash + snare, kicks on 2 and its 'and', open hi-hat + snare on 3 and its 'and', kick on 4. Bar 4 is the fill: sixteenth notes going snare, high tom, floor tom, high tom, floor tom, high tom, twice, then snare, high tom, floor tom, floor tom. The groups of six cross the beat, so keep counting 1 e and a."),
    dict(file='s28d-mr-brightside-bridge.json', id='mr-brightside-bridge',
         title='Mr. Brightside · Bridge Build', difficulty=5,
         bars=[(108, 'Hi-hat eighths, kick every beat'), (109, 'Snare sixteenths, crescendo'), (111, 'Louder still'), (112, 'Snare-tom fill')],
         focus=['Four-on-the-floor kick', 'Sixteenth notes on the snare at 148', 'Crescendo'],
         part='Bridge build and the fill into the outro',
         description="The bridge plays hi-hat eighths over a kick on every beat. Then the hands switch to sixteenth notes on the snare, still with the kick on every beat, and get louder over three bars (two of them here). Bar 4 is the fill: snare sixteenths with a high tom on the 'a' of 1, floor tom on 2 and high toms on the 'and' and 'a' of 3."),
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
