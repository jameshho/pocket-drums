#!/usr/bin/env python3.13
"""Builds the 海闊天空 lessons from the full score.

Each lesson takes four bars in a row of patterns/s22g-hai-kuo-tian-kong-full.json with
the hard parts of the song, so they can be practised on their own before the
full song. Bar numbers are the full score's (the video's bar number minus 32).

    python3.13 tools/hai-kuo-tian-kong-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's22g-hai-kuo-tian-kong-full.json')

LESSONS = [
    dict(file='s22a-hai-kuo-tian-kong-verse.json', id='hai-kuo-tian-kong-verse',
         title='海闊天空 · Verse to Pre-Chorus', difficulty=2,
         bars=[(8, 'Verse'), (9, 'Verse end, open hi-hat'), (10, 'Pre-chorus, cross-stick'), (11, 'Pre-chorus, snare')],
         focus=['Cross-stick on 3', "Kick on the 'and' of 2", 'Cross-stick to snare'],
         part='The end of the verse into the pre-chorus',
         description="The verse is half time: kick on 1, cross-stick on 3. Bar 2 ends with two sixteenth hi-hats on 4 and an open hi-hat on its 'and'. The pre-chorus adds kicks on the 'and' of 2 and on 3, with the backbeat on 4: cross-stick in bar 3, full snare in bar 4."),
    dict(file='s22b-hai-kuo-tian-kong-build.json', id='hai-kuo-tian-kong-build',
         title='海闊天空 · Pre-Chorus Build', difficulty=3,
         bars=[(15, 'Pre-chorus'), (16, 'Kick pair'), (17, 'Snare + floor-tom stabs'), (18, 'Into the chorus')],
         focus=["Kick on 3 and the 'a' of 3", 'Crash on the off-beat', 'Snare + floor-tom stabs'],
         part='The build at the end of the pre-chorus',
         description="The last four bars of the pre-chorus. Bar 2 adds a kick on the 'a' of 3. Bars 3 and 4 put the crash on 1 and on the 'and' of 2: bar 3 ends with snare + floor tom on the 'and' of 3 and on 4, and bar 4 ends with two sixteenth kicks, the snare on 4 and an open hi-hat into the chorus."),
    dict(file='s22c-hai-kuo-tian-kong-chorus.json', id='hai-kuo-tian-kong-chorus',
         title='海闊天空 · Chorus & Open Hi-Hat Fill', difficulty=3,
         bars=[(25, 'Sixteenth hi-hat chorus'), (26, "Kick on the 'and' of 3"), (27, 'Crash + groove'), (28, 'Open hi-hats + fill')],
         focus=['Sixteenth-note hi-hat', 'Open hi-hat eighths', 'Snare-snare-tom fill'],
         part='The end of the first chorus',
         description="The end of the first chorus. The groove plays sixteenth notes on the hi-hat, the kick on 1 and 3 and the snare on 2 and 4; bar 2 adds a kick on the 'and' of 3. Bar 3 starts with a crash. Bar 4 is the fill into the bridge: open hi-hat eighths from beat 2, with the snare on 2, then snare, snare, high tom on beat 4."),
    dict(file='s22d-hai-kuo-tian-kong-bridge.json', id='hai-kuo-tian-kong-bridge',
         title='海闊天空 · Bridge', difficulty=3,
         bars=[(29, 'Open hi-hat on 4'), (30, "Kick on the 'and' of 4"), (31, 'Open hi-hat on 4'), (32, 'Snare sixteenths')],
         focus=['Open hi-hat with the snare on 4', 'Closing the hi-hat on the next note', 'Four snare sixteenths'],
         part='The bridge',
         description="The whole bridge. The hi-hat goes back to eighth notes, with the kick on 1 and 3 and the snare on 2 and 4. Each bar opens the hi-hat with the snare on 4 and closes it on the 'and'. Bar 2 adds a kick on the 'and' of 4. Bar 4 opens it half a beat early, with the snare on the 'and' of 3, then plays four sixteenths on the snare into the chorus."),
    dict(file='s22e-hai-kuo-tian-kong-fills.json', id='hai-kuo-tian-kong-fills',
         title='海闊天空 · Last-Chorus Tom Fill', difficulty=4,
         bars=[(56, 'Crash + groove'), (57, "Kick on the 'and' of 3"), (58, 'Groove'), (59, 'Tom + kick fill')],
         focus=['Hands and kick in turns', 'Two kicks after each hand note', 'Snare + floor-tom hits'],
         part='A phrase of the last chorus and its tom fill',
         description="A phrase from the last chorus: three bars of the eighth-note groove, then the fill. Bar 4 plays the snare on 1, the high tom on 2 and the floor tom on 3, each followed by two kicks on the 'e' and the 'a', then snare + floor tom on 4 and on its 'and'."),
    dict(file='s22f-hai-kuo-tian-kong-triplets.json', id='hai-kuo-tian-kong-triplets',
         title='海闊天空 · Triplet Fill', difficulty=4,
         bars=[(60, 'Crash + groove'), (61, "Kick on the 'and' of 3"), (62, 'Groove'), (63, 'Triplet fill')],
         focus=['Sixteenth-note triplets', 'Getting louder through the fill', 'Ending on the high tom'],
         part='The next phrase of the last chorus and its triplet fill',
         description="The next phrase of the last chorus. After three bars of groove, bar 4 keeps the hi-hat for beats 1 and 2, then plays two beats of sixteenth-note triplets, six notes a beat, getting louder: ten on the snare and the last two on the high tom. The kick plays only on 1."),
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
