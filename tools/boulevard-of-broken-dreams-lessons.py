#!/usr/bin/env python3.13
"""Builds the Boulevard of Broken Dreams lessons from the full score.

Each lesson is four bars in a row of
patterns/s24f-boulevard-of-broken-dreams-full.json, a real passage of the song,
so it can be practised on its own (and played along with the recording) before
the full song.

    python3.13 tools/boulevard-of-broken-dreams-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's24f-boulevard-of-broken-dreams-full.json')

LESSONS = [
    dict(file='s24a-boulevard-of-broken-dreams-verse.json', id='boulevard-of-broken-dreams-verse',
         title='Boulevard of Broken Dreams · Verse Groove', difficulty=2,
         bars=[(9, 'Verse groove'), (10, 'Verse groove'), (11, 'Verse groove'), (12, 'Open hi-hat fill')],
         focus=["Kick on the 'and' of 3", 'Open hi-hat with the snare', 'Sixteenth notes on the snare'],
         part='The end of the first verse and the fill into the chorus',
         description="The last four bars of the first verse. The groove: eighth notes on the hi-hat, kick on 1, 3 and the 'and' of 3, snare on 2 and 4. Bar 4 is the fill into the chorus: open the hi-hat with the snare on 2 and let it ring for a beat, crash with the kick on 3 and its 'and', then four sixteenths on the snare."),
    dict(file='s24b-boulevard-of-broken-dreams-chorus.json', id='boulevard-of-broken-dreams-chorus',
         title='Boulevard of Broken Dreams · Chorus', difficulty=3,
         bars=[(13, 'Crash + chorus'), (14, 'Chorus groove'), (15, 'Chorus groove'), (16, "Snare on the 'a' of 2")],
         focus=["Kick on 1 and the 'and' of 1", "Snare on the 'a' of 2", "Kick on the 'and' of 4"],
         part='The first four bars of the chorus',
         description="The chorus moves to the ride, starting with a crash on 1. The kick doubles up: 1, the 'and' of 1, 3 and the 'and' of 3, with the snare on 2 and 4. Bar 4 adds a sixteenth on the snare on the 'a' of 2 and a kick on the 'and' of 4, which pushes into the next bar."),
    dict(file='s24c-boulevard-of-broken-dreams-fills.json', id='boulevard-of-broken-dreams-fills',
         title='Boulevard of Broken Dreams · Chorus Ending: Drag Fill', difficulty=4,
         bars=[(17, 'Crash + chorus'), (18, "Snare on the 'a' of 2"), (19, "Crash, kick on the 'and' of 4"), (20, 'Drag fill')],
         focus=['Crash + snare eighths getting louder', 'Drag into snare, high tom, mid tom', "Kick on the 'and' of 4"],
         part='How the first chorus ends',
         description="The second half of the first chorus. Bars 1 to 3 are the chorus groove on the ride, with a crash on 1 of bars 1 and 3, the snare on the 'a' of 2 in bar 2 and a kick on the 'and' of 4 in bars 2 and 3. Bar 4 plays crash, snare and kick together in eighth notes up to 3, getting louder, then on 4 a drag on the snare, the high tom on the 'e' and the mid tom on the 'and'."),
    dict(file='s24d-boulevard-of-broken-dreams-choke.json', id='boulevard-of-broken-dreams-choke',
         title='Boulevard of Broken Dreams · Chorus Ending: Choked Stop', difficulty=4,
         bars=[(43, 'Crash + chorus'), (44, "Snare on the 'a' of 2"), (45, "Crash, kick on the 'and' of 4"), (46, 'Choked stop')],
         focus=['Crash + snare eighths getting louder', 'Choking the crash', 'Counting the silence'],
         part='How the second chorus ends',
         description="The second chorus ends differently. Bars 1 to 3 are the same chorus groove as before. Bar 4 builds the same way, crash and kick on 1, then crash, snare and kick together in eighth notes getting louder, but it stops on 3: grab the crash to choke it and stay silent for the rest of the bar."),
    dict(file='s24e-boulevard-of-broken-dreams-bridge.json', id='boulevard-of-broken-dreams-bridge',
         title='Boulevard of Broken Dreams · Bridge Stabs', difficulty=3,
         bars=[(55, 'Tom stabs'), (56, 'Flam on 4'), (57, 'Stabs + crash'), (58, 'Crash eighths')],
         focus=['Stabs on mid tom, floor tom and kick', 'Flam on 4', 'Counting the rests'],
         part='The stabs and flams in the bridge',
         description="The bridge hits with the band. Bars 1 and 3 are stabs: mid tom, floor tom and kick together on 1 and its 'and', and on 3 and its 'and', with rests in between. Bar 2 is the ride groove with a crash on 1, a snare on the 'a' of 2 and a flam on 4. Bar 3 ends with a crash and snare on the 'and' of 4, and bar 4 rides the crash in eighth notes."),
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
