#!/usr/bin/env python3.13
"""Builds the Sugar lessons from the full score.

Each lesson takes four bars in a row of patterns/s63j-sugar-full.json, so the verse
groove, each kind of fill, the bridge stop, the open hi-hats, the ride chorus and the
ending can be practised on their own before the full song.

    python3.13 tools/sugar-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's63j-sugar-full.json')
SONG = 'Sugar'

LESSONS = [
    dict(file='s63a-sugar-verse.json', id='sugar-verse',
         title=f'{SONG} · Verse', difficulty=2,
         bars=[(1, 'Crash'), (2, 'Groove'), (3, 'Groove'), (4, 'Extra kick, open hi-hat')],
         focus=["Kick on 1 and the 'and' of 2", 'Snare on 2 and 4', "Open hi-hat on the 'and' of 3"],
         part='The start of verse 1',
         description="The groove of the whole song: eighth notes on the hi-hat, kick on 1 and the 'and' of 2, "
                     "snare on 2 and 4. The first bar has a crash on 1. In the fourth bar the kick also plays "
                     "the 'and' of 1, the hi-hat opens on the 'and' of 3 and the foot closes it on 4."),
    dict(file='s63b-sugar-fill-into-chorus.json', id='sugar-fill-into-chorus',
         title=f'{SONG} · Flam Fill into the Chorus', difficulty=2,
         bars=[(13, 'Groove'), (14, 'Groove'), (15, 'Groove'), (16, 'Flam fill')],
         focus=['A flam on 3', 'Two sixteenths and a high tom on 4', 'Back to the hi-hat on 1'],
         part='The end of verse 1',
         description="Three bars of the groove, then the fill at the end of the verse. Its first half is the "
                     "groove with the extra kick on the 'and' of 1. On 3 the hands leave the hi-hat for a flam "
                     "on the snare, with the kick on its 'and'. Beat 4 is two sixteenths on the snare and an "
                     "eighth on the high tom."),
    dict(file='s63c-sugar-chorus.json', id='sugar-chorus',
         title=f'{SONG} · Chorus Sixteenths', difficulty=2,
         bars=[(21, 'Crash'), (22, 'Groove'), (23, 'Groove'), (24, 'Sixteenths on 4')],
         focus=['Crash on 1', 'The extra kick on the fourth bar', "Two sixteenths on the 'and' of 4"],
         part='The middle of chorus 1',
         description="The chorus groove, with a crash on 1 of the first bar. In the fourth bar the kick adds "
                     "the 'and' of 1, the hi-hat keeps going to the snare on 4, then the snare plays two "
                     "sixteenths on the 'and' of 4."),
    dict(file='s63d-sugar-tom-and-flam.json', id='sugar-tom-and-flam',
         title=f'{SONG} · High Tom and Flam', difficulty=2,
         bars=[(29, 'Crash'), (30, 'Groove'), (31, 'Groove'), (32, 'Tom and flam')],
         focus=["High tom on the 'and' of 3", 'A flam on 4', "Kick on the 'and' of 4"],
         part='The end of chorus 1',
         description="The end of chorus 1, going into verse 2. In the fourth bar the hi-hat stops after beat 3: "
                     "the high tom plays the 'and' of 3, a flam on the snare plays 4 and the kick plays its "
                     "'and'."),
    dict(file='s63e-sugar-tom-fill.json', id='sugar-tom-fill',
         title=f'{SONG} · Tom Fill into the Bridge', difficulty=2,
         bars=[(61, 'Crash'), (62, 'Groove'), (63, 'Groove'), (64, 'Tom fill')],
         focus=['Eighths on the toms and snare', 'High tom, high tom, snare, floor tom', 'Kicks under the first half'],
         part='The end of chorus 2',
         description="The end of chorus 2. The fourth bar plays the groove with the extra kick for two beats, "
                     "then eighth notes around the drums on 3 and 4: high tom, high tom, snare, floor tom."),
    dict(file='s63f-sugar-bridge.json', id='sugar-bridge',
         title=f'{SONG} · Bridge Stop', difficulty=2,
         bars=[(73, 'Crash'), (74, 'Groove'), (75, 'Groove'), (76, 'Stop')],
         focus=['A flam on 2', "Open hi-hat on the 'and' of 2", 'Closing it with the foot on 3'],
         part='The second half of the bridge',
         description="The groove comes back after the bridge's six bars of rest. In the fourth bar the kick "
                     "plays 1 and its 'and', a flam on the snare plays 2, and the hi-hat opens with the kick on "
                     "the 'and' of 2. The foot closes it on 3, then silence to the end of the bar."),
    dict(file='s63g-sugar-open-hi-hats.json', id='sugar-open-hi-hats',
         title=f'{SONG} · Open Hi-Hats', difficulty=3,
         bars=[(81, 'Crash'), (82, 'Groove'), (83, 'Groove'), (84, 'Open and close')],
         focus=["Open hi-hat on every 'and' with the kick", 'The foot closes it with the snare', "Two sixteenths on the 'and' of 4"],
         part='The middle of chorus 3',
         description="The chorus groove, then a bar where the hi-hat opens on the 'and' of 2 and of 3, each time "
                     "with the kick, and the foot closes it on the next beat with the snare. Beat 4 ends with "
                     "two sixteenths on the snare."),
    dict(file='s63h-sugar-ride-flams.json', id='sugar-ride-flams',
         title=f'{SONG} · Ride Chorus Flams', difficulty=2,
         bars=[(97, 'Crash'), (98, 'Ride'), (99, 'Ride'), (100, 'Flams')],
         focus=['The groove on the ride', 'Flams on 3 and 4', "Kick on the 'and' after each flam"],
         part='The middle of the last chorus',
         description="The last chorus moves the eighth notes to the ride. In the fourth bar the ride stops after "
                     "beat 2: a flam on the snare on 3 and on 4, with the kick on each 'and'."),
    dict(file='s63i-sugar-ending.json', id='sugar-ending',
         title=f'{SONG} · Ending', difficulty=1,
         bars=[(109, 'No cymbals'), (110, 'No cymbals'), (111, 'No cymbals'), (112, 'Last bar')],
         focus=['No cymbals', 'Rest on 3, snare on 4', 'An extra kick in the last bar'],
         part='The outro',
         description="The outro has no cymbals. Kick on 1, snare on 2 and kick on its 'and', rest on 3, "
                     "snare on 4. The last bar adds a kick on the 'and' of 1."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        meter = full['timeSignature']
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m.pop('dynamic', None)
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        # the meter each bar is in, written where it changes
        for n, m in zip((n for n, _ in L['bars']), bars):
            here = next((ms[i].get('timeSignature') for i in range(n - 1, -1, -1) if ms[i].get('timeSignature')), full['timeSignature'])
            m.pop('timeSignature', None)
            if here != meter:
                m['timeSignature'] = here
            meter = here
        bars[0]['dynamic'] = 'f'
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
