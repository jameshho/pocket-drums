#!/usr/bin/env python3.13
"""Builds the Dance Monkey lessons from the full score.

Each lesson is four bars in a row of patterns/s11f-dance-monkey-full.json, a
real passage of the song, labelled "(bar N)" so the app can play it along with
the recording. The lessons are in song order. The verse 2 stops (s11) used to
be written by tools/song-path.py; this script now writes them.

    python3.13 tools/dance-monkey-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's11f-dance-monkey-full.json')

LESSONS = [
    dict(file='s11b-dance-monkey-verses.json', id='dance-monkey-verses',
         title='Dance Monkey · Verse 1', difficulty=2,
         bars=[(3, 'Three hi-hats'), (4, 'Three hi-hats'), (5, 'Cross-stick'), (6, 'Cross-stick')],
         focus=["Hi-hat on 1, the 'and' of 2 and 4", 'Cross-stick on 2 and 4', 'No kick: keeping time with the hands'],
         part='Verse 1: the three hi-hats and the cross-stick',
         description="Verse 1 has no kick at all. Bars 1 and 2 play only three hi-hats: on 1, the 'and' of 2 and 4. Bars 3 and 4 fill in the hi-hat eighths and add a cross-stick on 2 and 4."),
    dict(file='s11-dance-monkey-stops.json', id='dance-monkey-stops',
         title='Dance Monkey · Verse 2 & Stops', difficulty=3,
         bars=[(29, 'Verse 2 groove'), (30, 'Verse 2 groove'), (31, 'Stop'), (32, 'Stop')],
         focus=["Kick on the 'and' of 2", 'Stops on beat 1', 'Counting the silence after the crash'],
         part='The end of verse 2 and its two stops',
         description="The end of verse 2. Bars 1 and 2 are the verse groove: hi-hat eighths, kick on 1 and the 'and' of 2, snare on 2 and 4. Then two stops: crash + kick on beat 1 of bar 3, and the crash alone on beat 1 of bar 4, each followed by three beats of silence."),
    dict(file='s11c-dance-monkey-into-chorus.json', id='dance-monkey-into-chorus',
         title='Dance Monkey · Into the Chorus', difficulty=2,
         bars=[(39, 'Pre-chorus'), (40, 'Silent bar'), (41, 'Crash + four on the floor'), (42, 'Chorus')],
         focus=['Counting a silent bar', 'Coming back in on the crash', 'Switching to four on the floor'],
         part='End of the pre-chorus into the chorus',
         description="The end of the pre-chorus and the way into the chorus. Bar 1 is the rock groove. In bar 2 the drums stop: count it out loud. Come back in with crash + kick on bar 3, and from there the kick plays every beat with no snare."),
    dict(file='s11d-dance-monkey-chorus-fills.json', id='dance-monkey-chorus-fills',
         title='Dance Monkey · Chorus Tom Fill', difficulty=3,
         bars=[(47, 'Four on the floor'), (48, 'Tom fill'), (49, 'Crash + rock groove'), (50, 'Rock groove')],
         focus=['High → mid → floor tom fill', 'Switching from four on the floor to the backbeat', 'Kick from every beat to 1 and 3'],
         part='The second chorus: its tom fill and the switch to the rock groove',
         description="Halfway through the second chorus. Bar 1 is four on the floor: kick on every beat, hi-hat eighths and no snare. Bar 2 ends with the tom fill: hi-hat + kick on 3, then high tom, mid tom and floor tom on the 'and' of 3, 4 and the 'and' of 4. Bar 3 lands on the crash and switches to the rock groove, kick on 1 and 3 and snare on 2 and 4."),
    dict(file='s11a-dance-monkey-bridge.json', id='dance-monkey-bridge',
         title='Dance Monkey · Bridge', difficulty=2,
         bars=[(62, 'Kick and snare'), (63, 'Kick and snare'), (64, 'Silent bar'), (65, 'Last chorus')],
         focus=['Kick and snare quarter notes', 'Counting a silent bar', 'Coming in loud on the crash'],
         part='The end of the bridge into the last chorus',
         description="The end of the bridge and the way into the last chorus. Bars 1 and 2 are just the kick on 1 and 3 and the snare on 2 and 4, with no cymbals. Bar 3 is silent: count it out loud. Bar 4 comes in loud on the last chorus, with eighth notes on the crash, the snare on 2 and 4 and the kick on 1 and 3."),
    dict(file='s11e-dance-monkey-last-chorus.json', id='dance-monkey-last-chorus',
         title='Dance Monkey · Last Chorus & Ending', difficulty=2,
         bars=[(75, 'Crash groove'), (76, 'Crash groove'), (77, 'Crash groove'), (78, 'Ending')],
         focus=['Riding the crash in eighths', 'Keeping the crash under control', 'Snare + floor tom ending'],
         part='The end of the last chorus',
         description="The end of the song. The last chorus rides the crash in eighth notes, with the kick on 1 and 3 and the snare on 2 and 4. The last bar ends the song with snare + floor tom together on 4 and the 'and' of 4."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        ns = [n for n, _ in L['bars']]
        assert ns == list(range(ns[0], ns[0] + len(ns))), f"{L['id']}: bars must be in a row"
        bars = []
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        # The dynamic in force at the first bar (later changes stay on their own bars).
        bars[0]['dynamic'] = next((m['dynamic'] for m in reversed(ms[:ns[0]]) if 'dynamic' in m), 'mf')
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
