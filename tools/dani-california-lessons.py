#!/usr/bin/env python3
"""Builds the Dani California lessons from the full score.

Each lesson takes four bars of patterns/s21e-dani-california-full.json with
the hard parts of the song, so they can be practised on their own before the
full song.

    python3 tools/dani-california-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's21e-dani-california-full.json')

LESSONS = [
    dict(file='s21a-dani-california-verse.json', id='dani-california-verse',
         title='Dani California · Verse Groove', difficulty=4,
         bars=[(5, 'Crash + groove'), (6, 'Open hi-hat on 4'), (10, "Open hi-hat on the 'and'"), (16, 'Phrase end')],
         focus=["Kick on the 'a' of 2", "Snare on the 'a' of 4", 'Opening the hi-hat on time'],
         part='Verse groove and its open hi-hats',
         description="The verse groove: kick on 1, the 'and' of 1, the 'a' of 2, 3 and the 'and' of 3, snare on 2, 4 and the 'a' of 4. Bar 2 opens the hi-hat on 4 and its 'and', bar 3 only on the 'and', and bar 4 ends the phrase with two open hi-hats and no 'a'. Close the hi-hat right on the next note."),
    dict(file='s21b-dani-california-pre-chorus.json', id='dani-california-pre-chorus',
         title='Dani California · Pre-Chorus Run', difficulty=4,
         bars=[(72, 'Crash + open hi-hat'), (73, 'Open hi-hat'), (74, "Snare on the 'a'"), (75, 'Snare run')],
         focus=['Open hi-hat eighths', "Kick on the 'and' of 3", 'Six-note snare run'],
         part='The long pre-chorus before the last chorus',
         description="The four-bar pre-chorus before the last chorus. Keep the hi-hat loose and open on every eighth note, with the kick on the 'and' of 3. Bar 3 adds the snare on the 'a' of 2 and of 4. Bar 4 ends with six sixteenth notes on the snare from the 'and' of 3, getting louder into the chorus."),
    dict(file='s21c-dani-california-chorus.json', id='dani-california-chorus',
         title='Dani California · Chorus', difficulty=5,
         bars=[(28, 'Chorus groove'), (29, 'Snare pair'), (33, 'Kick pickup'), (34, 'Turnaround')],
         focus=['Linear figure on 3 (crash, snare, crash + kick)', "Kick or snare on the 'a' of 2", 'Sixteenth-note snare pair'],
         part='Chorus groove and turnaround',
         description="The chorus rides the crash in eighth notes. Beat 3 is linear: crash, snare on the 'e', then crash + kick on the 'and'. The 'a' of 2 switches between kick (bar 1) and snare (bar 2), and bar 2 ends with two sixteenths on the snare. Bar 3 ends with a kick on the 'a' of 4, which leads into bar 4, where the linear figure starts on beat 1 as well."),
    dict(file='s21d-dani-california-fills.json', id='dani-california-fills',
         title='Dani California · Sextuplet Fill & Outro', difficulty=6,
         bars=[(92, 'End of chorus'), (93, 'Sextuplet fill'), (101, 'Crash pushes'), (102, 'Snare-tom fill')],
         focus=['Sextuplets on snare and toms', "Crash pushes on the 'a'", 'Sixteenth-note tom fill'],
         part='The fill out of the last chorus, and the outro',
         description="Bar 2 is the big fill out of the last chorus: six notes per beat, on the snare for beat 3, then two each on the high, mid and floor toms. Bars 3 and 4 come from the outro: crash + kick pushes on the 'a' of 2 and of 4, then a fill of snare, high tom and two floor toms on beat 4."),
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
