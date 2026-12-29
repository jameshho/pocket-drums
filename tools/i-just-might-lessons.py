#!/usr/bin/env python3.13
"""Builds the I Just Might lessons from the full score.

Each lesson takes four bars in a row of patterns/s46h-i-just-might-full.json
with the hard parts of the song, so they can be practised on their own before
the full song.

    python3.13 tools/i-just-might-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's46h-i-just-might-full.json')

LESSONS = [
    dict(file='s46a-i-just-might-intro.json', id='i-just-might-intro',
         title='I Just Might · Intro', difficulty=2,
         bars=[(2, 'Crash + groove'), (3, 'Verse groove'), (4, 'Verse groove'), (5, 'Snare pickup')],
         focus=["Accent on every 'and'", 'Snare in place of the hi-hat on 2 and 4', 'Open hi-hat on the last eighth'],
         part='Intro: the verse groove and its pickup',
         description="Sixteenth hi-hats with an accent on every 'and' and a kick on every beat. On 2 and 4 the "
                     "right hand leaves the hi-hat and plays the snare with the kick. Keep the other hi-hats quiet "
                     "so the accents stand out. Bar 4 is the pickup: an extra accent on the 'e' of 1, a snare on "
                     "the 'a' of 3, then snare + kick on 4 and an open hi-hat on its 'and'."),
    dict(file='s46b-i-just-might-into-chorus.json', id='i-just-might-into-chorus',
         title='I Just Might · Into the Chorus', difficulty=3,
         bars=[(18, 'Verse groove'), (19, 'Verse groove'), (20, 'Open hi-hats'), (21, 'Stop')],
         focus=["Switching to the open hi-hat on the 'and'", 'Crash + kick off the beat', 'Holding the stop'],
         part='End of the pre-chorus: open hi-hats and the stop',
         description="Two bars of verse groove, then the chorus groove arrives a bar early: hi-hat, hi-hat, open "
                     "hi-hat in each beat, closed by the foot with the snare on 2 and 4. Bar 4 is the stop: snares "
                     "on the 'and' of 1, beat 2 and the 'a' of 2 and the snare on 3, then crash + kick on the 'and' "
                     "of 3 and on the 'e' of 4, held into the chorus."),
    dict(file='s46c-i-just-might-chorus.json', id='i-just-might-chorus',
         title='I Just Might · Chorus', difficulty=3,
         bars=[(22, 'Crash + open hi-hats'), (23, 'Chorus groove'), (24, 'Chorus groove'), (25, "Snare on the 'a' of 4")],
         focus=["Open hi-hat on every 'and'", 'Foot closes the hi-hat on 2 and 4', 'Kick on every beat'],
         part='Chorus groove',
         description="The disco groove: the kick on every beat, two closed hi-hat sixteenths and an open hi-hat "
                     "eighth in each beat. On 2 and 4 the snare plays with the kick and the hi-hat foot, which "
                     "closes the open hi-hat. Bar 1 starts with a crash in place of the first two hi-hats; bar 4 "
                     "ends with an open hi-hat and a snare on the 'and' and 'a' of 4."),
    dict(file='s46d-i-just-might-chorus-fills.json', id='i-just-might-chorus-fills',
         title='I Just Might · Chorus Hits & Fills', difficulty=4,
         bars=[(26, 'Chorus groove'), (27, 'Crash hits'), (28, 'Tom fill'), (29, 'Snare fill')],
         focus=['Crash + kick on 3 and 4', 'Sixteenth fills on beat 4', 'Keeping the open hi-hat under the fills'],
         part='End of the chorus: hits and two fills',
         description="Bar 2 plays two snare sixteenths on 2, then crash + kick on 3 and on 4 with an open hi-hat "
                     "after each. Bar 3 is the groove with a crash on 1 and a fill on 4: snare + kick, snare, high "
                     "tom, high tom. Bar 4 moves the fill earlier: snares on the 'and' and 'a' of 3 and four "
                     "sixteenth snares on 4, the first with the kick."),
    dict(file='s46e-i-just-might-verse-2.json', id='i-just-might-verse-2',
         title='I Just Might · Verse 2 Break', difficulty=3,
         bars=[(33, 'Snare pickup'), (34, 'Band drops out'), (35, 'Snare and kick pickup'), (36, 'Crash + groove')],
         focus=['Space with quarter-note hi-hats', 'Sixteenth pickups between the hands and feet', 'Coming back in with a crash'],
         part='End of the interlude and the break at the start of verse 2',
         description="Bar 1 ends the interlude with snares on the 'and' and 'a' of 3, snare + kick on 4 and an "
                     "open hi-hat. Then the band drops out: kick and hi-hat foot on 1 and the hi-hat on 2 and 4. "
                     "Bar 3 is the pickup: a snare on the 'e' of 3, kick and open hi-hat on its 'and', then snare "
                     "with the hi-hat foot, kick, hi-hat and snare in sixteenths on 4. Bar 4 is back in the verse "
                     "groove with a crash."),
    dict(file='s46f-i-just-might-bridge.json', id='i-just-might-bridge',
         title='I Just Might · Bridge', difficulty=2,
         bars=[(58, 'Crash, no snare'), (59, 'Four on the floor'), (60, 'Four on the floor'), (61, 'Snare pickup')],
         focus=['Four on the floor with no snare', "Accents on the 'and'", 'Snare pickup into the groove'],
         part='Bridge: hi-hats and kick only',
         description="The bridge takes the snare out: sixteenth hi-hats accented on every 'and' over a kick on "
                     "every beat, with the right hand on the hi-hat on 2 and 4 too. Bar 1 starts with a crash. "
                     "Bar 4 brings the snare back for the pickup: snare on the 'a' of 3, snare + kick on 4 and an "
                     "open hi-hat on its 'and'."),
    dict(file='s46g-i-just-might-chorus-stop.json', id='i-just-might-chorus-stop',
         title='I Just Might · Chorus Stop', difficulty=4,
         bars=[(74, 'Chorus groove'), (75, 'Crash hits'), (76, 'Crash + open hi-hats'), (77, 'Snare fill and stop')],
         focus=['Crash hits', 'Six snare sixteenths in a row', 'Crash + kick off the beat'],
         part='End of a chorus: the snare fill into the stop',
         description="The chorus groove, the crash hits on 3 and 4, and a crash bar. Bar 4 is the fill and stop: "
                     "crash + kick on 1, then sixteenth snares from the 'and' of 1 through beat 2, a snare on 3, "
                     "and crash + kick on the 'and' of 3 and the 'e' of 4, held."),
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
