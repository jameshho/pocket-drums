#!/usr/bin/env python3.13
"""Builds the Everlong lessons from the full score.

Each lesson takes four bars in a row of patterns/s36f-everlong-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/everlong-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's36f-everlong-full.json')

LESSONS = [
    dict(file='s36a-everlong-verse.json', id='everlong-verse',
         title='Everlong · Verse Groove', difficulty=5,
         bars=[(19, "Kick on the 'and' of 4"), (20, "Kick on the 'and' of 1"), (21, 'Snare fill'), (22, 'Crash + groove')],
         focus=['Two-handed sixteenth hi-hat', "Kick on the 'and' of 4 and of 1", "Snare on the 'and' and 'a' of 4"],
         part='Verse groove and the fill at the end of the phrase',
         description="The verse plays sixteenth notes on the hi-hat with both hands, and the snare takes the hi-hat's place on 2 and 4. The kick plays 3 and the 'and' of 3 in every bar. Bar 1 adds the 'and' of 4, which pushes into bar 2, where the kick moves from 1 to the 'and' of 1. Bar 3 plays the kick on 1 and its 'and' and ends the phrase with snares on the 'and' and 'a' of 4; bar 4 starts the next phrase with a crash and pushes on the 'and' of 4 again. At 158 BPM, start slow and keep the hands even."),
    dict(file='s36b-everlong-chorus.json', id='everlong-chorus',
         title='Everlong · Chorus Crashes', difficulty=5,
         bars=[(50, 'Crash + snare 1, &2, 4'), (51, 'Crash + snare &1, 3, flam'), (52, 'Stabs after the push'), (53, 'Snare run')],
         focus=['Crash + snare every three eighths', 'An empty beat 1 after the push', 'Snare sixteenths between the kicks'],
         part='The start of the chorus: crashes every three eighths, stabs and a snare run',
         description="The chorus moves to eighth notes: open hi-hat + kick, with crash + snare every three eighths, across two bars (1, the 'and' of 2 and 4, then the 'and' of 1 and 3), a flam on 4 and a crash + kick on the 'and' of 4 that pushes over the bar line. So bar 3 leaves beat 1 empty: kick on the 'and' of 1, crash + snare on 2, crash + kick on 3, kick on its 'and', crash + snare on 4, kick on its 'and'. Bar 4 is the first snare run: open hi-hat + kick on 1, the 'and' of 2 and 4, with snare sixteenths in between."),
    dict(file='s36c-everlong-stabs.json', id='everlong-stabs',
         title='Everlong · Stabs & Pushes', difficulty=6,
         bars=[(58, "Crash push on the 'and' of 4"), (59, 'Stabs'), (60, "Snare on the 'and' and 'a' of 3"), (61, 'Snare and tom fill')],
         focus=["Crash push on the 'and' of 4", 'Crash + snare stabs on 2 and 4', 'Sixteenth fill with the kick'],
         part='Chorus: crash stabs, pushes and fills',
         description="The second half of the chorus leaves beat 1 empty: kick on the 'and' of 1, crash + snare on 2, crash + kick on 3, kick on its 'and', crash + snare on 4. Bar 1 pushes a crash onto the 'and' of 4; bar 2 doesn't. Bar 3 starts with a crash on 1, adds a kick on the 'and' of 2 and snares on the 'and' and 'a' of 3, and ends with a kick on 4 and open hi-hat + kick on its 'and'; bar 4 is a fill: snare, high tom and floor tom sixteenths with the kick on every eighth, ending on a crash on the 'and' of 4."),
    dict(file='s36d-everlong-build-outro.json', id='everlong-build-outro',
         title='Everlong · Snare Build', difficulty=6,
         bars=[(126, 'Snare sixteenths'), (127, 'Snare sixteenths'), (128, 'Snare into the toms'), (129, 'Crash + snare 1, &2, 4')],
         focus=['Snare sixteenths with accents', 'High, mid and floor tom run', 'Landing in the chorus'],
         part='The snare build after the bridge, into the last chorus',
         description="Bars 1 and 2 are the build after the quiet bridge: snare sixteenths, with an accent and the kick on every beat. Bar 3 turns it into a fill: high tom on the 'and' and 'a' of 3, mid tom + kick on 4, mid tom on its 'e', floor tom on the 'and' and a kick on the 'a'. Bar 4 lands in the last chorus: crash + snare on 1, the 'and' of 2 and 4, with open hi-hat + kick on the other eighths."),
    dict(file='s36e-everlong-outro.json', id='everlong-outro',
         title='Everlong · Outro', difficulty=5,
         bars=[(147, 'Crash + floor-tom groove'), (148, 'Floor-tom groove'), (149, 'Floor-tom groove'), (150, 'Flams')],
         focus=['Floor-tom groove', "High-tom pickup on the 'a' of 2", "Flams on the 'and' of 3 and on 4"],
         part='The outro: floor-tom groove and flams',
         description="The outro moves the groove to the floor tom: floor tom on every eighth up to the 'and' of 3, with the kick on 1, 3 and their 'and's, snare + floor tom on 2, a high-tom pickup on the 'a' of 2 and crash + snare on 4. Bar 1 starts with a crash instead of the floor tom. Bar 4 drops the pickup and the crash and ends with snare flams on the 'and' of 3 and on 4 and a kick on the 'and' of 4."),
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
