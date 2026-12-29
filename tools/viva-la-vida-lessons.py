#!/usr/bin/env python3.13
"""Builds the Viva la Vida lessons from the full score.

Each lesson is four bars in a row of patterns/s23e-viva-la-vida-full.json,
a real passage of the song, so it can be practised on its own (and played
along with the recording) before the full song.

    python3.13 tools/viva-la-vida-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's23e-viva-la-vida-full.json')

LESSONS = [
    dict(file='s23a-viva-la-vida-verse.json', id='viva-la-vida-verse',
         title='Viva la Vida · Verse Groove', difficulty=3,
         bars=[(27, 'Cross-stick on 3 and the \'and\' of 4'), (28, "Cross-stick on the 'and' of 1, 3, 4"), (29, 'Pattern again'), (30, 'Open hi-hat on 4')],
         focus=['Kick on every beat', 'Cross-stick on the offbeats', 'Two-bar pattern'],
         part='The end of verse 2, up to the build',
         description="The last four bars of verse 2. The kick plays every beat under hi-hat eighths, and the cross-stick makes a two-bar pattern: on 3 and the 'and' of 4 in bar 1, then on the 'and' of 1, on 3 and on 4 in bar 2. Bars 3 and 4 repeat it, and bar 4 ends the verse with an open hi-hat on 4, right before the build. In the third verse the same pattern is played on the snare."),
    dict(file='s23b-viva-la-vida-build.json', id='viva-la-vida-build',
         title='Viva la Vida · Build into the Chorus', difficulty=4,
         bars=[(31, 'Flam + offbeats'), (32, 'Floor-tom pickup'), (33, 'Chorus crash'), (34, 'Chorus toms')],
         focus=['Flam on the snare', 'Snare + floor tom around the kick', 'Moving to the toms'],
         part='The two-bar build and the start of the chorus',
         description="The two bars before the chorus. The kick stays on every beat while the snare and floor tom play together around it, starting with a flam on 1. Bar 2 ends with two sixteenths on the floor tom. Then the chorus: a crash on 1, then the hands move to the floor tom with the mid tom, and in bar 4 the high tom, on top."),
    dict(file='s23c-viva-la-vida-chorus.json', id='viva-la-vida-chorus',
         title='Viva la Vida · Chorus Toms', difficulty=4,
         bars=[(37, 'Mid tom on 2 and 3'), (38, "High and mid tom on the 'ands'"), (39, 'Mid tom on 2 and 3'), (40, 'Floor-tom run')],
         focus=['Floor-tom eighths', 'High and mid tom on top', 'Sixteenth-note floor-tom run'],
         part='The end of the first half of the chorus, with its run',
         description="The chorus is played on the toms over four-on-the-floor kicks. The floor tom plays eighth notes. In bar 1 the mid tom joins on 2 and 3 and the snare on the 'and' of 4. In bar 2 the high tom is on the 'and' of 1 and the mid tom on the 'and' of 2, with two sixteenths on the floor tom at the end. Bar 3 repeats bar 1, and bar 4 ends the first half of the chorus with a run: sixteenths on the floor tom from the 'and' of 3, getting louder."),
    dict(file='s23d-viva-la-vida-bridge.json', id='viva-la-vida-bridge',
         title='Viva la Vida · Bridge Fills', difficulty=5,
         bars=[(94, 'Tom pickup'), (95, 'Crash hits'), (96, 'Snare run'), (97, 'Crash + ride groove')],
         focus=['Sixteenth-note tom pickup', 'Syncopated crash + kick', 'Half-open hi-hat and snare run'],
         part='The fill out of the break, and the bridge',
         description="Bar 1 is the pickup after the break: rest for two and a half beats, then sixteenths down the toms from high to floor, with the kick on the last one. Bar 2 answers with crash and kick hits on the 'and' of 1, on 3 and on the 'and' of 4, between snare notes. Bar 3 plays half-open hi-hat with the snare on 2 and 3, then a sixteenth-note snare run. Bar 4 is the ride groove that follows: crash on 1, snare on 2 and 4, kick on every beat."),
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
