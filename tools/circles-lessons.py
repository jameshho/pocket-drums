#!/usr/bin/env python3.13
"""Builds the Circles lessons from the full score.

Each lesson takes four bars in a row of patterns/s37g-circles-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/circles-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's37g-circles-full.json')

LESSONS = [
    dict(file='s37a-circles-groove.json', id='circles-groove',
         title='Circles · Groove & Snare Fill', difficulty=1,
         bars=[(5, 'Groove'), (6, 'Groove'), (7, 'Groove'), (8, 'Three-snare fill')],
         focus=['Eighth-note hi-hat', 'Kick 1 and 3, snare 2 and 4', "Snare on the 'and' of 3, 4 and the 'and' of 4"],
         part='The end of the intro: the groove and the fill that ends the phrase',
         description="The song's groove: eighth notes on the hi-hat, the kick on 1 and 3 and the snare on 2 and 4. Bar 4 is the fill that ends the intro: play the groove up to the hi-hat and kick on 3, then three snares on the 'and' of 3, 4 and the 'and' of 4. In the song a crash comes straight after it."),
    dict(file='s37b-circles-verses.json', id='circles-verses',
         title='Circles · Verse 1', difficulty=1,
         bars=[(14, 'Kick on every beat'), (15, 'Kick on every beat'), (16, 'Kick on every beat'), (17, 'Groove comes back')],
         focus=['Kick on every beat', 'Counting bars', 'Bringing the groove back in'],
         part='The end of the kick-only verse and the groove coming back',
         description="The first verse is the sparest part of the song: the kick alone on every beat for eight bars. Bars 1 to 3 are the last three of them. In bar 4 the groove comes back: hi-hat in eighths, kick on 1 and 3, snare on 2 and 4. Keep the quarters even and count the bars so the hands come in on time."),
    dict(file='s37c-circles-chorus-fills.json', id='circles-chorus-fills',
         title='Circles · Chorus Fill', difficulty=2,
         bars=[(37, 'Groove'), (38, 'Groove'), (39, 'Groove'), (40, 'Snare + floor tom')],
         focus=['Snare and floor tom together', 'Keeping the kick on 3', 'Landing on beat 1'],
         part='The end of the first chorus and its snare + floor-tom fill',
         description="The end of the first chorus: three bars of the groove, then the fill on the 'and' of 3, 4 and the 'and' of 4: snare and floor tom together, both hands, three times. Keep the kick on 3, just before the fill starts. In the song the second verse comes in on a crash straight after."),
    dict(file='s37d-circles-verse-2.json', id='circles-verse-2',
         title='Circles · Verse 2', difficulty=1,
         bars=[(41, 'Crash + kicks, snare on 4'), (42, 'Kick and snare'), (43, 'Kick and snare'), (44, 'Rest on 4')],
         focus=['Kick and snare in quarters', 'No hi-hat to lean on', 'Counting a rest'],
         part='The opening of the second verse',
         description="The second verse starts sparse. Bar 1 has crash and kick on 1, kicks on 2 and 3 and a snare on 4. Bars 2 and 3 play the kick on 1 and 3 and the snare on 2 and 4 in quarter notes, with no hi-hat. Bar 4 is the same with a rest on 4. Keep the quarters even and count the rest."),
    dict(file='s37e-circles-rest-fill.json', id='circles-rest-fill',
         title='Circles · Fill After a Rest', difficulty=2,
         bars=[(54, 'Groove'), (55, 'Groove'), (56, 'Fill after a rest'), (57, 'Crash + groove')],
         focus=['Starting a fill after a rest', 'Snare to high tom', 'Landing on the crash'],
         part='The end of the second verse and the fill into the second chorus',
         description="Two bars of the groove, then the fill into the second chorus: kick on 1, nothing on 2, then snare on 3, high tom on its 'and', and snare + floor tom together on 4 and its 'and'. Bar 4 is the start of the chorus: a crash on 1 and the groove."),
    dict(file='s37f-circles-bridge.json', id='circles-bridge',
         title='Circles · Bridge & Pickup', difficulty=2,
         bars=[(78, 'Hi-hat on 2 and 4'), (79, 'Hi-hat on 2 and 4'), (80, 'Snare pickup'), (81, 'Crash + groove')],
         focus=['Hi-hat on 2 and 4 alone', 'Snare pickup after a rest', 'Crash on the 1'],
         part='The end of the bridge and the pickup into the last chorus',
         description="The end of the bridge, where the drums have been out: bars 1 and 2 play only the hi-hat, on 2 and 4. Bar 3 rests until the 'and' of 3, then plays three snares on the 'and' of 3, 4 and the 'and' of 4. Bar 4 is the start of the last chorus: a crash on 1 and the groove."),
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
