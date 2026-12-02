#!/usr/bin/env python3
"""Builds the Basket Case lessons from the full score.

Each lesson takes four bars of patterns/s32e-basket-case-full.json with the
hard parts of the song, so they can be practised on their own before the full
song.

    python3 tools/basket-case-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's32e-basket-case-full.json')

LESSONS = [
    dict(file='s32a-basket-case-verse.json', id='basket-case-verse',
         title='Basket Case · Verse Groove', difficulty=3,
         bars=[(20, 'Crash + groove'), (25, "Kick on the 'and' of 2"), (26, 'Crash push'), (27, 'After the push')],
         focus=["Kick on the 'and's", "Crash on the 'and' of 4", 'Leaving beat 1 empty after a push'],
         part='Verse groove and the crash push',
         description="The verse groove is eighth notes on the hi-hat with the snare on 2 and 4, at a punk tempo. Bar 1: crash + kick on 1, kick on 3 and its 'and' and on the 'and' of 4. Bar 2 moves the kicks to the 'and' of 1, 2 and 3. Bar 3 is the push: snare alone on 4, then crash + kick on its 'and', held over the bar line. Bar 4 leaves beat 1 empty and comes back in on its 'and'."),
    dict(file='s32b-basket-case-entrance.json', id='basket-case-entrance',
         title='Basket Case · Band Entrance', difficulty=4,
         bars=[(12, 'Crash + snare sixteenths'), (13, 'Snare and high tom'), (14, 'Crash push'), (15, 'After the push')],
         focus=['Sixteenth-note snare fill', 'Open hi-hat on an off-beat', "Crash on the 'and' of 4"],
         part='The fill where the band comes in (also before the second and last chorus)',
         description="The fill where the band comes in. Bar 1: crash + kick on 1, then snare sixteenths through beat 2, crash on 3 and an open hi-hat + kick on its 'and', snare on 4 and a crash pushed onto its 'and'. Bar 2 rests on 1, opens the hi-hat on its 'and', then plays snare sixteenths, starting beats 3 and 4 on the high tom. Bars 3 and 4 are the groove with its crash push."),
    dict(file='s32c-basket-case-bridge.json', id='basket-case-bridge',
         title='Basket Case · Open Hi-Hat & Flams', difficulty=4,
         bars=[(50, 'Open hi-hat on every beat'), (53, 'Dotted kick and flam'), (60, 'Flammed snare eighths'), (61, 'Stop')],
         focus=['Open hi-hat on every beat', 'Flams on the snare', "Kick on the 'a' of 3"],
         part='"Am I just paranoid" and the bridge',
         description="Bars 1 and 2 are the \"Am I just paranoid\" part: an open hi-hat on every beat, snare on 2 and 4, kick on 1, 3 and the 'and' of 2 and 4. Bar 2 ends with a kick on the 'a' of 3 and a flam on 4. Bars 3 and 4 are from the bridge: flams on every beat with hi-hat + kick on the 'and's, then a flam on 1, silence, a kick on the 'and' of 3 and a flam on 4."),
    dict(file='s32d-basket-case-fills.json', id='basket-case-fills',
         title='Basket Case · Snare & Tom Fills', difficulty=4,
         bars=[(18, 'Hi-hat pedal'), (19, 'Snare + floor tom fill'), (98, 'Crash on 1 and on 3'), (99, 'Tom run')],
         focus=['Snare and floor tom together', 'Sixteenths around the toms', 'Hi-hat pedal on 2 and 4'],
         part='The fill after the first chorus and the tom run in the outro',
         description="Bars 1 and 2 end the first chorus: the hi-hat pedal on 2 and 4, then a fill of snare + floor tom hits mixed with floor-tom and snare sixteenths, kicks on 1 and 3, ending on a kick on the 'and' of 4. Bars 3 and 4 are from the outro: crashes on 1 and 3 with a crash push, then a fill that starts on the 'and' of 1 with the kick: snare, two high toms, two high-tom eighths, then mid, mid, floor, floor."),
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
