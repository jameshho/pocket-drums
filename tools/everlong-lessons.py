#!/usr/bin/env python3
"""Builds the Everlong lessons from the full score.

Each lesson takes four bars of patterns/s36e-everlong-full.json with the hard
parts of the song, so they can be practised on their own before the full song.

    python3 tools/everlong-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's36e-everlong-full.json')

LESSONS = [
    dict(file='s36a-everlong-verse.json', id='everlong-verse',
         title='Everlong · Verse Groove', difficulty=5,
         bars=[(15, 'Crash + groove'), (16, "Kick on the 'and' of 1"), (17, "Kick on the 'and' of 4"), (21, 'Snare fill')],
         focus=['Two-handed sixteenth hi-hat', "Kick on the 'and' of 4 and of 1", "Snare on the 'and' and 'a' of 4"],
         part='Verse groove',
         description="The verse plays sixteenth notes on the hi-hat with both hands, and the snare takes the hi-hat's place on 2 and 4. The kick plays 3 and the 'and' of 3 in every bar; bars 1 and 3 add the 'and' of 4, which pushes into the next bar, where the kick moves from 1 to the 'and' of 1 (bar 2) or adds the 'and' of 1 (bar 4). Bar 4 ends the phrase with snares on the 'and' and 'a' of 4. At 158 BPM, start slow and keep the hands even."),
    dict(file='s36b-everlong-chorus.json', id='everlong-chorus',
         title='Everlong · Chorus Crashes', difficulty=5,
         bars=[(50, 'Crash + snare 1, &2, 4'), (51, 'Crash + snare &1, 3, flam'), (53, 'Snare run'), (54, 'Snare and tom run')],
         focus=['Crash + snare every three eighths', 'Open hi-hat + kick on the eighths', 'Snare and tom sixteenths'],
         part='Chorus: crashes every three eighths and the snare runs',
         description="The chorus moves to eighth notes: open hi-hat + kick, with crash + snare every three eighths, across two bars (1, the 'and' of 2 and 4, then the 'and' of 1 and 3), a flam on 4 and a crash + kick on the 'and' of 4. Bars 3 and 4 are the snare runs: open hi-hat + kick on 1, the 'and' of 2 and 4 with snare sixteenths between, then two high toms, two floor toms and a crash on the 'and' of 4."),
    dict(file='s36c-everlong-stabs.json', id='everlong-stabs',
         title='Everlong · Stabs & Pushes', difficulty=6,
         bars=[(58, "Crash push on the 'and' of 4"), (59, 'Stabs'), (60, "Snare on the 'and' and 'a' of 3"), (61, 'Snare and tom fill')],
         focus=["Crash push on the 'and' of 4", 'Crash + snare stabs on 2 and 4', 'Sixteenth fill with the kick'],
         part='Chorus: crash stabs, pushes and fills',
         description="The second half of the chorus leaves beat 1 empty: kick on the 'and' of 1, crash + snare on 2, crash + kick on 3, kick on its 'and', crash + snare on 4. Bar 1 pushes a crash onto the 'and' of 4; bar 2 doesn't. Bar 3 starts with a crash on 1, adds a kick on the 'and' of 2 and snares on the 'and' and 'a' of 3, and ends with a kick on 4 and open hi-hat + kick on its 'and'; bar 4 is a fill: snare, high tom and floor tom sixteenths with the kick on every eighth, ending on a crash on the 'and' of 4."),
    dict(file='s36d-everlong-build-outro.json', id='everlong-build-outro',
         title='Everlong · Snare Build & Outro', difficulty=6,
         bars=[(126, 'Snare sixteenths'), (128, 'Snare into the toms'), (147, 'Floor-tom groove'), (150, 'Flams')],
         focus=['Snare sixteenths with accents', 'High, mid and floor tom run', 'Floor-tom groove with flams'],
         part='The snare build before the last chorus and the outro',
         description="Bar 1 is the build after the quiet bridge: snare sixteenths, accents and kick on every beat. Bar 2 turns it into a fill: high tom on the 'and' and 'a' of 3, mid tom, mid tom, floor tom and kick on 4. Bars 3 and 4 are the outro: crash on 1, floor tom on the eighths with the kick on 1, 3 and their 'and's, snare + floor tom on 2 with a high tom pickup, a crash + snare on 4, and in the last bar two flams on the 'and' of 3 and on 4."),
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
