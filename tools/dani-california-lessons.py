#!/usr/bin/env python3.13
"""Builds the Dani California lessons from the full score.

Each lesson takes four bars in a row of patterns/s21f-dani-california-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3.13 tools/dani-california-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's21f-dani-california-full.json')

LESSONS = [
    dict(file='s21a-dani-california-verse.json', id='dani-california-verse',
         title='Dani California · Verse Groove', difficulty=4,
         bars=[(3, 'Verse groove'), (4, 'Open hi-hat on 4'), (5, 'Crash + groove'), (6, "Open hi-hat on 4 and the 'and'")],
         focus=["Kick on the 'a' of 2", "Snare on the 'a' of 4", 'Opening the hi-hat on time'],
         part='The start of the verse and its open hi-hats',
         description="The start of verse 1. The groove: kick on 1, the 'and' of 1, the 'a' of 2, 3 and the 'and' of 3; snare on 2, 4 and the 'a' of 4. Bar 2 opens the hi-hat with the snare on 4 and lets it ring until the 'a'. Bar 3 starts with a crash. Bar 4 opens the hi-hat on 4 and again on its 'and'. Close the hi-hat right on the next note."),
    dict(file='s21b-dani-california-chorus.json', id='dani-california-chorus',
         title='Dani California · Chorus', difficulty=5,
         bars=[(26, 'Chorus groove'), (27, "Snare on the 'a' of 2"), (28, "Kick on the 'a' of 2"), (29, 'Snare pair')],
         focus=['Linear figure on 3 (crash, snare, crash + kick)', "Kick or snare on the 'a' of 2", 'Sixteenth-note snare pair'],
         part='The start of the chorus',
         description="The first four bars of the chorus. You ride the crash in eighth notes, with the kick on 1 and its 'and'. Beat 3 is linear: crash, snare on the 'e', then crash + kick on the 'and'. The 'a' of 2 switches between kick (bars 1 and 3) and snare (bars 2 and 4), and bar 4 ends with two sixteenths on the snare."),
    dict(file='s21c-dani-california-pre-chorus.json', id='dani-california-pre-chorus',
         title='Dani California · Pre-Chorus Run', difficulty=4,
         bars=[(72, 'Crash + open hi-hat'), (73, 'Open hi-hat'), (74, "Snare on the 'a'"), (75, 'Snare run')],
         focus=['Open hi-hat eighths', "Kick on the 'and' of 3", 'Six-note snare run'],
         part='The long pre-chorus before the last chorus',
         description="The four-bar pre-chorus before the last chorus. Keep the hi-hat loose and open on every eighth note, with the kick on the 'and' of 3. Bar 3 adds the snare on the 'a' of 2 and of 4. Bar 4 ends with six sixteenth notes on the snare from the 'and' of 3, getting louder into the chorus."),
    dict(file='s21d-dani-california-fills.json', id='dani-california-fills',
         title='Dani California · Sextuplet Fill', difficulty=6,
         bars=[(90, 'Chorus groove'), (91, "Kick on the 'a' of 2"), (92, 'Kick pickup'), (93, 'Sextuplet fill')],
         focus=['Sextuplets on snare and toms', "Kick pickup on the 'a' of 4", 'Linear figure on beat 1'],
         part='The end of the last chorus and its big fill',
         description="The end of the last chorus. Bars 1 and 2 are the chorus groove, with the 'a' of 2 on the snare, then on the kick. Bar 3 adds a kick on the 'a' of 4, which leads into bar 4, where the linear figure starts on beat 1: crash, snare on the 'e', crash + kick on the 'and'. Then the big fill: six notes per beat, on the snare for beat 3, then two each on the high, mid and floor toms, getting louder."),
    dict(file='s21e-dani-california-outro.json', id='dani-california-outro',
         title='Dani California · Outro Pushes', difficulty=5,
         bars=[(100, 'Outro crash'), (101, "Crash pushes on the 'a'"), (102, 'Snare-tom fill'), (103, 'Crash + groove')],
         focus=["Crash pushes on the 'a'", 'Half-open hi-hat on 3', 'Sixteenth-note tom fill'],
         part='The outro pushes and fill',
         description="Four bars of the outro. The groove moves the snare to the 'a' of 2 and the 'e' of 3, with a half-open hi-hat on 3 and the kick on 1, its 'and' and the 'and' of 3. Bar 2 pushes crash + kick onto the 'a' of 2 and the 'a' of 4. Bar 3 leaves beat 1 empty under the ringing crash and ends with a fill on beat 4: snare, high tom and two floor toms. Bar 4 starts the next phrase with a crash."),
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
