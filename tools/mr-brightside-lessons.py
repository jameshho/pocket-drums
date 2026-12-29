#!/usr/bin/env python3.13
"""Builds the Mr. Brightside lessons from the full score.

Each lesson takes four bars of patterns/s28f-mr-brightside-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3.13 tools/mr-brightside-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's28f-mr-brightside-full.json')

LESSONS = [
    dict(file='s28a-mr-brightside-verse.json', id='mr-brightside-verse',
         title='Mr. Brightside · Verse Groove', difficulty=4,
         bars=[(13, "Kick on the 'and' of 4"), (14, "Open hi-hat on the 'a' of 3 and 4"), (15, "Kick on the 'and' of 4"), (16, 'Break')],
         focus=['Sixteenth-note hi-hat with both hands', "Open hi-hat on the 'a'", 'Stop on beat 3'],
         part='Verse groove and the break',
         description="The verse runs sixteenth notes on the hi-hat at 148, so alternate hands. On 2 and 4 the hand leaves the hi-hat to play the snare. The kick plays 1 and 3, and bars 1 and 3 add one on the 'and' of 4. Bar 2 opens the hi-hat on the 'a' of 3 and the 'a' of 4 (close it on the next beat) and leaves out the 'e' of 4. Bar 4 is the break: groove for two beats, then a kick on 3, open hi-hat + snare on its 'and' and on 4, and a kick on the 'and' of 4."),
    dict(file='s28b-mr-brightside-pre-chorus.json', id='mr-brightside-pre-chorus',
         title='Mr. Brightside · Pre-Chorus into Chorus', difficulty=4,
         bars=[(30, 'Floor-tom eighths'), (31, 'Floor-tom eighths'), (32, 'Crash and kick fill'), (33, 'Chorus: open sixteenths')],
         focus=['Floor tom instead of hi-hat', 'Crash hits between the kicks', 'Sixteenth-note open hi-hat'],
         part='Pre-chorus tom groove, the fill and the start of the chorus',
         description="The pre-chorus moves the right hand to the floor tom in eighth notes, with the snare on 2, the 'and' of 2 and 4, and the kick on 1, 3 and the 'and' of 4; bars 1 and 2 are the same. Bar 3 is the fill: kick on 1, crash + snare on its 'and', kicks on 2 and its 'and', crash + snare on 3 and its 'and', kick on 4. Bar 4 is the chorus: crash + kick on 1, then sixteenth notes on a loose, open hi-hat, snare on 2 and 4, kick on 3 and the 'and' of 4."),
    dict(file='s28c-mr-brightside-stop-and-tom-fill.json', id='mr-brightside-stop-and-tom-fill',
         title='Mr. Brightside · Stop & Pickup', difficulty=4,
         bars=[(61, "Open hi-hat on the 'a' of 3 and 4"), (62, 'Straight sixteenths'), (63, 'Stop'), (64, 'Pickup back in')],
         focus=['Counting through a stop', "Coming back in on the 'and' of 1", 'Crash and snare between the kicks'],
         part='The stop in verse 2 and the pickup back in',
         description="Verse 2 plays the verse groove, then stops. Bars 1 and 2 are the groove: sixteenth notes on the hi-hat with both hands, the snare on 2 and 4, the kick on 1 and 3; bar 1 opens the hi-hat on the 'a' of 3 and of 4. Bar 3 is open hi-hat + kick on 1, then three empty beats: keep counting. Bar 4 comes back in on the 'and' of 1 with crash + snare, kicks on 2 and its 'and', open hi-hat + snare on 3 and its 'and', and a kick on 4."),
    dict(file='s28d-mr-brightside-tom-fill.json', id='mr-brightside-tom-fill',
         title='Mr. Brightside · Snare-Tom Fill', difficulty=5,
         bars=[(69, "Kick on the 'and' of 4"), (70, "Open hi-hat on the 'a' of 3 and 4"), (71, "Kick on the 'and' of 4"), (72, 'Snare-tom fill, 6 + 6 + 4')],
         focus=['Snare, high tom, floor tom in sixteenths', 'Grouping 6 + 6 + 4', 'From the groove straight into the fill'],
         part='The snare-tom fill into the second half of verse 2',
         description="Three bars of the verse groove, then the fill into the second half of verse 2. Bars 1 and 3 add a kick on the 'and' of 4; bar 2 opens the hi-hat on the 'a' of 3 and of 4. Bar 4 is the fill, with no kick: sixteenth notes going snare, high tom, floor tom, high tom, floor tom, high tom, twice, then snare, high tom, floor tom, floor tom. The groups of six cross the beat, so keep counting 1 e and a."),
    dict(file='s28e-mr-brightside-bridge.json', id='mr-brightside-bridge',
         title='Mr. Brightside · Bridge Build', difficulty=5,
         bars=[(109, 'Snare sixteenths, quiet'), (110, 'Louder'), (111, 'Louder still'), (112, 'Snare-tom fill')],
         focus=['Four-on-the-floor kick', 'Sixteenth notes on the snare at 148', 'Crescendo'],
         part='Bridge build and the fill into the outro',
         description="The bridge builds on the snare: sixteenth notes with both hands over a kick on every beat, getting louder through three bars. Bar 4 is the fill, with the kick still on every beat: snare sixteenths with a high tom on the 'a' of 1, floor tom on 2 and high toms on the 'and' and 'a' of 3."),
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
