#!/usr/bin/env python3.13
"""Builds the Smells Like Teen Spirit lessons from the full score.

Each lesson takes four bars of patterns/s30e-smells-like-teen-spirit-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3.13 tools/smells-like-teen-spirit-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's30e-smells-like-teen-spirit-full.json')

LESSONS = [
    dict(file='s30a-smells-like-teen-spirit-intro.json', id='smells-like-teen-spirit-intro',
         title='Smells Like Teen Spirit · Intro', difficulty=4,
         bars=[(1, 'Open hi-hat quarters'), (2, 'Flam fill'), (3, 'Held crash + groove'), (4, 'Main groove')],
         focus=['Flams on the snare', "Kick on the 'a' of 1 and of 3", "Snare on the 'a' of 2 and the 'e' of 3"],
         part='Intro: hi-hat, flam fill and the main groove',
         description="Bar 1 counts in on open hi-hat quarters. Bar 2 is the famous fill: each beat is a flam on the snare, then kick, open hi-hat, kick in sixteenths, with a flam and a kick to finish on 4. Bars 3 and 4 are the main groove on a loose open hi-hat: kick on 1 and its 'a', snare on 2 and its 'a', kick on 3, snare on the 'e' of 3, kick on the 'and' and the 'a' of 3, snare on 4 and kick on its 'and'. Bar 3 holds the crash on 1 and leaves out the hi-hat on the 'and' of 1."),
    dict(file='s30b-smells-like-teen-spirit-verse.json', id='smells-like-teen-spirit-verse',
         title='Smells Like Teen Spirit · Verse & Pre-Chorus', difficulty=3,
         bars=[(21, 'Verse groove'), (22, 'Open hi-hat + snare on 4'), (23, 'Crash, open hi-hats'), (24, 'Open hi-hat eighths')],
         focus=["Kick on 1, the 'and' of 1, 3 and the 'and' of 3", 'Closed to open hi-hat', 'Quiet verse, louder pre-chorus'],
         part='End of the verse into the "hello, hello" pre-chorus',
         description="The verse is quiet: closed hi-hat eighths, kick on 1, the 'and' of 1, 3 and the 'and' of 3, snare on 2 and 4. "
                     "Bar 2 ends the verse on an open hi-hat + snare on 4, held for the whole beat. The pre-chorus keeps the kick and snare "
                     "but opens the hi-hat and gets louder: a crash + kick on 1 with a kick alone on its 'and' in bar 3, open hi-hat eighths all through bar 4."),
    dict(file='s30c-smells-like-teen-spirit-into-chorus.json', id='smells-like-teen-spirit-into-chorus',
         title='Smells Like Teen Spirit · Into the Chorus', difficulty=5,
         bars=[(28, 'Kick on every eighth'), (29, 'Crash + open hi-hats'), (30, 'Snare and kick fill'), (31, 'Chorus groove')],
         focus=['Kick on every eighth but 2 and 4', 'Snare sixteenths over the kick', 'Flam into the chorus'],
         part='End of the pre-chorus, the fill and the chorus',
         description="The second half of the pre-chorus adds the kick on every eighth note except 2 and 4, under open hi-hats. Bar 3 is the fill: snare sixteenths with the kick on each beat and its 'and', snare and kick on beat 3 ending with a kick on its 'a', then a flam on 4 and a kick on its 'and'. Bar 4 is the chorus: a crash + kick held on 1, kick on the 'a', and the main groove with the kick alone on the 'and' of 4."),
    dict(file='s30d-smells-like-teen-spirit-break.json', id='smells-like-teen-spirit-break',
         title='Smells Like Teen Spirit · Break', difficulty=5,
         bars=[(43, 'Triplet kick and floor tom'), (44, "Kicks on the 'e' and 'a'"), (45, 'Triplet again'), (46, 'Snare fill')],
         focus=['Sixteenth-note triplet', "Kick on the 'e' and the 'a'", "Snare sixteenths from the 'and' of 3"],
         part='The break after the chorus',
         description="Every bar of the break starts with crash + kick on 1, a kick on its 'and' and open hi-hat + snare on 2. "
                     "Bar 1 goes on with a sixteenth-note triplet of kick, kick, floor tom on the 'and' of 2, a snare on 3, "
                     "open hi-hat + kick on its 'and', and silence on 4. Bar 2 answers with open hi-hats on the 'and's, snare on 3 "
                     "and floor tom on 4, and kicks on the 'a' of 2, the 'e' and 'a' of 3 and the 'e' and 'a' of 4. Bar 3 repeats bar 1. "
                     "Bar 4 ends the break with open hi-hat + kick on the 'and' of 2 and on 3, then six snare sixteenths from the 'and' of 3."),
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
