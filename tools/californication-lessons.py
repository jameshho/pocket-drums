#!/usr/bin/env python3.13
"""Builds the Californication lessons from the full score.

Each lesson takes four bars in a row of patterns/s35g-californication-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/californication-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's35g-californication-full.json')

LESSONS = [
    dict(file='s35a-californication-verse.json', id='californication-verse',
         title='Californication · Verse Groove', difficulty=4,
         bars=[(8, 'Verse groove'), (9, 'Open hi-hat on 4'), (10, 'First ending in eighths'), (11, 'Held hi-hat on 4')],
         focus=["Snare on the 'e' and 'a' of 2", "Kick on the 'and' of 3", "Snare on the 'a' of 4"],
         part='The end of the first verse and its first ending',
         description="The verse groove puts the snare in between the hi-hats: on beat 2 the snare plays 2, its 'e' and its 'a' with the hi-hat on the 'and'; beat 3 is hi-hat, snare on the 'e', then hi-hat + kick on the 'and'; beat 4 is snare, hi-hat, snare on the 'a'. Bar 2 opens the hi-hat on 4. Bars 3 and 4 are the first ending: the same idea in eighths, kick on 1 and 3, snare on 2 and 4 with a snare on the 'a' of 2 and of 4, and in bar 4 the hi-hat on 4 is held through the 'and'."),
    dict(file='s35b-californication-pre-chorus.json', id='californication-pre-chorus',
         title='Californication · Pre-Chorus & Snare Fill', difficulty=4,
         bars=[(30, 'Crash + groove'), (31, 'Verse groove'), (32, "Kick on the 'and' of 4"), (33, 'Snare fill')],
         focus=['Crash + kick on 1', "Kick on the 'and' of 4", 'Seven snare sixteenths'],
         part='The second half of the pre-chorus and the snare fill into the chorus',
         description="The verse groove with a crash + kick on 1 of bar 1 (in the song a crash push on the 'a' of 4 comes just before it). Bar 3 adds a kick on the 'and' of 4 under the hi-hat. Bar 4 is the fill into the chorus: kick on 1 and its 'a', snare on 2 and its 'a', then hi-hat + kick on 3 and seven sixteenths on the snare from the 'e' of 3 to the 'a' of 4."),
    dict(file='s35c-californication-chorus.json', id='californication-chorus',
         title='Californication · Chorus & Stop', difficulty=4,
         bars=[(34, 'Chorus groove'), (35, 'Chorus groove'), (36, 'Flam and crash hits'), (37, 'Stop')],
         focus=["Kick on the 'and' of 2", 'Flam into crash hits', 'Counting a silent bar'],
         part='The first chorus: groove, crash hits and the stop',
         description="The chorus groove is in eighths: crash + kick on 1 and 3 (hi-hat + kick in bar 2), hi-hat + kick on the 'and' of 2, snare on 2 and 4 with a snare on the 'a' of 2 and of 4. Bar 3 plays a kick instead of the snare on the 'a' of 2, then a flam on 3 and crash + kick on the 'and' of 3, on 4 and on the 'and' of 4. Bar 4 is silent until a snare on the 'a' of 4, which leads into the next verse."),
    dict(file='s35d-californication-chorus-push.json', id='californication-chorus-push',
         title='Californication · Chorus Push', difficulty=5,
         bars=[(70, 'Chorus groove'), (71, 'Chorus groove'), (72, 'Push over the bar line'), (73, 'Tied beat 1')],
         focus=["Crash + kick on the 'and' of 4, held over", "Coming in on the 'e' of 1", "Kicks on the 'e' of 3 and the 'a' of 4"],
         part='The second chorus: the crash push tied over the bar line',
         description="Two bars of the chorus groove, then bar 3 plays kick + hi-hat on 3 and its 'and', snare on 4, and a crash + kick on the 'and' of 4 that is held over the bar line. In bar 4 don't hit on 1: come in with the snare on the 'e', hi-hat + kick on the 'and', snare on 2, its 'e' and its 'a', and kicks on the 'e' and 'and' of 3 and the 'a' of 4."),
    dict(file='s35e-californication-fills.json', id='californication-fills',
         title='Californication · Solo Groove & Tom Fill', difficulty=4,
         bars=[(90, 'Crash + eighth groove'), (91, 'Eighth groove'), (92, 'Crash on 1 and 3'), (93, 'Tom fill')],
         focus=['Eighth-note groove', 'Crash on 1 and 3', 'High tom, then snare + floor tom'],
         part='The end of the guitar solo and its tom fill',
         description="The end of the solo plays the groove in eighths: kick on 1 and 3, snare on 2 and 4 with a snare on the 'a' of 2 and of 4. Bar 1 crashes on 1 and bar 3 on 1 and 3. Bar 4 is the fill into the break: high tom on the 'and' of 3, snare + floor tom together on 4 and a kick on its 'and'."),
    dict(file='s35f-californication-floor-tom-fill.json', id='californication-floor-tom-fill',
         title='Californication · Snare + Floor-Tom Fill', difficulty=5,
         bars=[(112, 'Crash + groove'), (113, 'Verse groove'), (114, 'Crash + groove'), (115, 'Snare + floor tom run')],
         focus=['Crash + kick on 1', 'Snare and floor tom together', 'Sixteenth-note crescendo'],
         part='The end of the last pre-chorus and the fill into the last chorus',
         description="The verse groove with a crash + kick on 1 of bars 1 and 3. Bar 4 is the fill into the last chorus: hi-hat + kick on the 'and' of 2 and snare on its 'a', hi-hat + kick on 3, then snare + floor tom together in six sixteenths from the 'and' of 3, getting louder."),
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
