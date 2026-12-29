#!/usr/bin/env python3.13
"""Builds the Basket Case lessons from the full score.

Each lesson takes four bars in a row of patterns/s32g-basket-case-full.json,
a real passage of the song, so it can be practised on its own (and played
along with the recording) before the full song.

    python3.13 tools/basket-case-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's32g-basket-case-full.json')

LESSONS = [
    dict(file='s32a-basket-case-entrance.json', id='basket-case-entrance',
         title='Basket Case · Band Entrance', difficulty=4,
         bars=[(12, 'Crash + snare sixteenths'), (13, 'Snare and high tom'), (14, 'Crash push'), (15, 'After the push')],
         focus=['Sixteenth-note snare fill', 'Open hi-hat on an off-beat', "Crash on the 'and' of 4"],
         part='The fill where the band comes in (also before the second and last chorus)',
         description="The fill where the band comes in. Bar 1: crash + kick on 1, then snare sixteenths through beat 2, crash on 3 and an open hi-hat + kick on its 'and', snare on 4 and a crash pushed onto its 'and'. Bar 2 rests on 1, opens the hi-hat on its 'and', then plays snare sixteenths, starting beats 3 and 4 on the high tom. Bars 3 and 4 are the groove with its crash push."),
    dict(file='s32b-basket-case-fills.json', id='basket-case-fills',
         title='Basket Case · Stop & Floor-Tom Fill', difficulty=4,
         bars=[(16, 'Crash, then hi-hat pedal'), (17, 'Hi-hat pedal'), (18, 'Hi-hat pedal'), (19, 'Snare + floor tom fill')],
         focus=['Counting through a stop', 'Hi-hat pedal on 2 and 4', 'Snare and floor tom together'],
         part='The stop after the first chorus and the fill into verse 2',
         description="The stop at the end of the first chorus. Bar 1: crash + kick on 1, then only the hi-hat pedal on 2 and 4, for three bars, while your hands wait. Bar 4 is the fill into verse 2: snare + floor tom together on 1, the 'and' of 2 and 4, floor tom alone on the 'and' of 1, on 2 and on the 'and' of 3, and single snare sixteenths on the 'a' of 1 and the 'e' of 3. The kick plays 1, 3 and the 'and' of 4."),
    dict(file='s32c-basket-case-verse.json', id='basket-case-verse',
         title='Basket Case · Verse Groove', difficulty=3,
         bars=[(24, 'Crash + groove'), (25, "Kick on the 'and' of 2"), (26, 'Crash push'), (27, 'After the push')],
         focus=["Kick on the 'and's", "Crash on the 'and' of 4", 'Leaving beat 1 empty after a push'],
         part='Verse 2 groove and the crash push',
         description="The verse groove is eighth notes on the hi-hat with the snare on 2 and 4, at a punk tempo. Bar 1: crash + kick on 1, kick on 3 and its 'and' and on the 'and' of 4. Bar 2 moves the kicks to the 'and' of 1, 2 and 3. Bar 3 is the push: snare alone on 4, then crash + kick on its 'and', held over the bar line. Bar 4 leaves beat 1 empty and comes back in on its 'and'."),
    dict(file='s32d-basket-case-open-hi-hat.json', id='basket-case-open-hi-hat',
         title='Basket Case · Open Hi-Hat', difficulty=3,
         bars=[(50, 'Crash + open hi-hat'), (51, 'Open hi-hat on every beat'), (52, 'Crash + open hi-hat'), (53, 'Dotted kick and flam')],
         focus=['Open hi-hat on every beat', "Kick on the 'and' of 2 and 4", "Kick on the 'a' of 3"],
         part='"Am I just paranoid"',
         description="The \"Am I just paranoid\" part: an open hi-hat on every beat (a crash on 1 of bars 1 and 3), snare on 2 and 4, kick on 1, 3 and the 'and' of 2 and 4. Bar 4 adds a kick on the 'a' of 3, right before a snare flam on 4 that replaces the hi-hat."),
    dict(file='s32e-basket-case-bridge.json', id='basket-case-bridge',
         title='Basket Case · Bridge Flams', difficulty=4,
         bars=[(58, 'Crash + groove'), (59, "Kicks on the 'and's"), (60, 'Flammed snare'), (61, 'Stop')],
         focus=['Flams on every beat', "Hi-hat + kick on the 'and's", 'Counting the stop'],
         part='The bridge',
         description="The bridge. Bars 1 and 2 are the groove with kicks on the 'and's: bar 1 has crash + kick on 1 and kicks on the 'and' of 2, on 3 and its 'and' and on the 'and' of 4; bar 2 starts on the hi-hat alone, with kicks on every 'and' and on 3. Bar 3 puts a snare flam on every beat with hi-hat + kick on each 'and'. Bar 4 is the stop: a flam on 1, silence, a kick on the 'and' of 3, a flam on 4 and a kick on its 'and'."),
    dict(file='s32f-basket-case-tom-run.json', id='basket-case-tom-run',
         title='Basket Case · Outro Tom Run', difficulty=4,
         bars=[(96, 'Crash + groove'), (97, 'Crash + groove'), (98, 'Crash on 1 and on 3'), (99, 'Tom run')],
         focus=['Half-open hi-hat groove', "Crash on the 'and' of 4", 'Sixteenths down the toms'],
         part='The outro groove and its tom run',
         description="From the outro, on a half-open hi-hat. Bars 1 and 2 have a crash + kick on 1, snare on 2 and 4 and kicks on 3 and its 'and' (bar 1) or on the 'and' of 2 and 3 (bar 2). Bar 3 crashes on 1 and on 3, then plays the snare alone on 4 and a crash push on its 'and'. Bar 4 is the run: kick on the 'and' of 1, snare on 2, two high-tom sixteenths on its 'and', high tom on 3 and its 'and', then mid, mid, floor, floor sixteenths on 4."),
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
