#!/usr/bin/env python3.13
"""Builds the 红色高跟鞋 lessons from the full score.

Each lesson is four bars in a row of
patterns/s26f-hong-se-gao-gen-xie-full.json, a real passage of the song, so it
can be practised on its own (and played along with the recording) before the
full song.

    python3.13 tools/hong-se-gao-gen-xie-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's26f-hong-se-gao-gen-xie-full.json')

LESSONS = [
    dict(file='s26a-hong-se-gao-gen-xie-verse.json', id='hong-se-gao-gen-xie-verse',
         title='红色高跟鞋 · Verse Groove', difficulty=2,
         bars=[(2, 'Crash + groove'), (3, "Snare on the 'and' of 3"), (4, "Open hi-hat on the 'and' of 1"), (5, "Snare on the 'and' of 3")],
         focus=["Kick on 3 and the 'and' of 3", "Snare on the 'and' of 3, 4 and the 'and' of 4", "Open hi-hat on the 'and' of 1"],
         part='The start of the first verse',
         description="The first four bars of the verse switch between two bars. Bars 1 and 3: snare on 2 and 4, kick on 1, 3 and the 'and' of 3. Bars 2 and 4: kick on 1 and 3 only, and after the snare on 2 the snare plays the 'and' of 3, 4 and the 'and' of 4. Bars 2 and 3 open the hi-hat on the 'and' of 1; close it again on 2."),
    dict(file='s26b-hong-se-gao-gen-xie-pre-chorus.json', id='hong-se-gao-gen-xie-pre-chorus',
         title='红色高跟鞋 · Pre-Chorus', difficulty=3,
         bars=[(10, "Snare on the 'a' of 2"), (11, "Snare on the 'and' of 3"), (12, "Snare on the 'a' of 2"), (13, 'Snare-tom fill')],
         focus=["Snare on the 'a' of 2", 'Open hi-hat inside a fill', 'Snare, high tom, mid tom'],
         part='The pre-chorus and the fill into the chorus',
         description="The whole first pre-chorus. It adds a snare on the 'a' of 2, right after a hi-hat on the 'and': play it with the other hand, quieter than the backbeat. Bar 4 is the fill into the chorus: on beat 3 a hi-hat, a snare on the 'e' and an open hi-hat on the 'and', with the kick on the 'and' of 2, on 3 and on its 'and', then snare, high tom, mid tom on 4."),
    dict(file='s26c-hong-se-gao-gen-xie-fills.json', id='hong-se-gao-gen-xie-fills',
         title='红色高跟鞋 · Flam & Drag Fill', difficulty=4,
         bars=[(18, "Snare on the 'a' of 2"), (19, "Snare on the 'and' of 3"), (20, 'Crash + groove'), (21, 'Tom run, flam and drag')],
         focus=["Snare on the 'a' of 2", 'Sixteenth-note tom run', 'Flam and drag on the snare'],
         part='The end of the first chorus and its fill',
         description="The last four bars of the first chorus. Bars 1 to 3 are the chorus groove, with the snare on the 'a' of 2, an open hi-hat on the 'and' of 1 in bar 1, and snares on the 'and' of 3, 4 and the 'and' of 4 in bar 2. Bar 4 is the fill, with no kick: hi-hat, mid tom, then snare, high, mid and floor tom in sixteenths on 2, a flam on 3, and a drag on 4 with a snare on its 'e' and the mid tom on its 'and'."),
    dict(file='s26d-hong-se-gao-gen-xie-double-toms.json', id='hong-se-gao-gen-xie-double-toms',
         title='红色高跟鞋 · Double-Tom Fill', difficulty=3,
         bars=[(38, 'Crash + groove'), (39, "Snare on the 'and' of 3"), (40, "Crash + snare on the 'e' of 3"), (41, 'Crash and double toms')],
         focus=["Snare on the 'a' of 2 and the 'e' of 3", 'Crash + snare on 3', 'Two toms at once'],
         part='The end of the second chorus and its fill',
         description="The last four bars of the second chorus, with a crash every two bars. Bar 2 plays snares on the 'and' of 3, 4 and the 'and' of 4. Bar 3 adds snares on the 'a' of 2 and the 'e' of 3. Bar 4 is the fill: kicks on 1 and its 'and', then a crash + snare on 3, a high tom on its 'and', high and mid tom together on 4 and mid and floor tom together on its 'and'."),
    dict(file='s26e-hong-se-gao-gen-xie-last-chorus.json', id='hong-se-gao-gen-xie-last-chorus',
         title='红色高跟鞋 · Last Chorus', difficulty=3,
         bars=[(60, 'Crash + sixteenths'), (61, "Snare on the 'and' of 3"), (62, "Snare on the 'e' of 3"), (63, 'Stop')],
         focus=['Sixteenth-note hi-hat', "Snare on the 'a' of 2 without the hi-hat", 'Stopping on beat 4'],
         part='The end of the last chorus and its stop',
         description="The last four bars of the last chorus, with the hi-hat in sixteenth notes. On the 'a' of 2 the hand leaves the hi-hat to play the snare. Bar 2 adds snares on the 'and' of 3 and of 4, bar 3 on the 'e' of 3. Bar 4 is the stop: crash and kick on 1, kick + hi-hat on the 'and' and the 'a', snares on 2 and its 'and', an open hi-hat + snare on 3, then silence on 4."),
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
