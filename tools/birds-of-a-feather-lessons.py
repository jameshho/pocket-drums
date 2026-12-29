#!/usr/bin/env python3.13
"""Builds the BIRDS OF A FEATHER lessons from the full score.

Each lesson takes four bars in a row of patterns/s39g-birds-of-a-feather-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/birds-of-a-feather-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's39g-birds-of-a-feather-full.json')

LESSONS = [
    dict(file='s39a-birds-of-a-feather-verse.json', id='birds-of-a-feather-verse',
         title='BIRDS OF A FEATHER · Verse Groove', difficulty=3,
         bars=[(15, 'Verse groove'), (16, 'Verse groove'), (17, 'Verse groove'), (18, "Snare on 4 and its 'e'")],
         focus=["Kick on 1, the 'a' of 1 and the 'and' of 2 and 3", 'Hi-hat sixteenths that stop for the snare', "Two snares on 4 and its 'e'"],
         part='The end of the first verse',
         description="The right hand plays hi-hat sixteenths and leaves them out where the snare plays on 2 and 4; the kick plays 1, the 'a' of 1, the 'and' of 2 and the 'and' of 3. The song keeps this groove for most of its length. Bar 4 ends the verse: snare on 4 and its 'e', then the hi-hat on the 'and'."),
    dict(file='s39b-birds-of-a-feather-chorus.json', id='birds-of-a-feather-chorus',
         title='BIRDS OF A FEATHER · Chorus & Tom Pickup', difficulty=3,
         bars=[(23, 'Chorus groove'), (24, 'Chorus groove'), (25, 'Chorus groove'), (26, 'Tom pickup')],
         focus=['Three bars of groove', 'Three beats of rest', 'High tom, then floor tom, in sixteenths'],
         part='The end of the first half of the chorus and the tom pickup',
         description="Three bars of the groove: hi-hat sixteenths, snare on 2 and 4, kick on 1, the 'a' of 1 and the 'and' of 2 and 3. Bar 4 is the pickup into the second half of the chorus: the drums stop for three beats, then two high-tom and two floor-tom sixteenths on 4."),
    dict(file='s39c-birds-of-a-feather-pickups.json', id='birds-of-a-feather-pickups',
         title='BIRDS OF A FEATHER · Chorus Pickups', difficulty=4,
         bars=[(31, 'Chorus groove'), (32, 'Chorus groove'), (33, "Extra kick on the 'a' of 4"), (34, 'Snare and tom pickup')],
         focus=["Kick on the 'a' of 4 into the next bar", 'Hi-hat eighths with snare on 1, 2 and 3', "Snare on 4 and its 'e', high tom on the 'and'"],
         part='The end of the chorus and the pickups out of it',
         description="Two bars of the groove. Bar 3 adds a kick on the 'a' of 4. Bar 4 changes the feel: hi-hat eighths, snare with the hi-hat on 1, 2 and 3, the kick on every 'and', then snare on 4 and its 'e' and the high tom on the 'and'."),
    dict(file='s39d-birds-of-a-feather-breakdown.json', id='birds-of-a-feather-breakdown',
         title='BIRDS OF A FEATHER · Breakdown', difficulty=4,
         bars=[(59, 'Crash + kick'), (60, "Hi-hat on the kick's rhythm"), (61, "Hi-hat on the 'e' of 1"), (62, 'Two hi-hats into the next bar')],
         focus=['One crash and kick, then nothing', "The kick's rhythm on the hi-hat", 'Counting through the rests'],
         part='The start of the breakdown',
         description="Bar 1 is a crash and kick on 1, then rest. Bar 2 plays the kick's rhythm on the hi-hat (1, the 'a' of 1, the 'and' of 2 and 3) and 4, with no feet. Bar 3 has one hi-hat, on the 'e' of 1, and bar 4 rests until two hi-hat sixteenths at the very end. Count every beat out loud."),
    dict(file='s39e-birds-of-a-feather-breakdown-fill.json', id='birds-of-a-feather-breakdown-fill',
         title='BIRDS OF A FEATHER · Breakdown Fill', difficulty=4,
         bars=[(63, 'Hi-hat quarters'), (64, 'Hi-hat quarters'), (65, 'Hi-hat quarters'), (66, 'Snare and tom fill')],
         focus=['Steady hi-hat quarter notes', 'Snares between the kicks', 'Snare, high tom, floor tom on 4'],
         part='The end of the breakdown and the fill into the last chorus',
         description="Three bars of hi-hat quarter notes, no feet. Bar 4 is the fill into the last chorus: snare on 1 and its 'e', kick on 2, snare on the 'and' and 'a' of 2, hi-hat with the kick on the 'and' of 3, then snare, high tom and floor tom on 4."),
    dict(file='s39f-birds-of-a-feather-outro.json', id='birds-of-a-feather-outro',
         title='BIRDS OF A FEATHER · Into the Outro', difficulty=3,
         bars=[(81, 'Post-chorus groove'), (82, 'Post-chorus groove'), (83, 'Outro groove'), (84, 'Outro groove')],
         focus=['Hi-hat sixteenths to hi-hat eighths', "The 'e' of 3 on the hi-hat", 'The same kick, no snare'],
         part='The end of the post-chorus and the start of the outro',
         description="Two bars of the groove, then the outro: the hi-hat drops to eighth notes plus the 'e' of 3, the snare stops, and the kick keeps its pattern (1, the 'a' of 1, the 'and' of 2 and 3). Keep the hi-hat as even as before while the snare drops out."),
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
