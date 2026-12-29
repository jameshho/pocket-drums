#!/usr/bin/env python3.13
"""Builds the You Give Love a Bad Name lessons from the full score.

Each lesson takes four bars in a row of
patterns/s65j-you-give-love-a-bad-name-full.json with the hard parts of the song, so
they can be practised on their own before the full song.

    python3.13 tools/you-give-love-a-bad-name-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's65j-you-give-love-a-bad-name-full.json')


def lesson(letter, part_id, name, difficulty, bars, focus, part, description):
    return dict(file=f's65{letter}-you-give-love-a-bad-name-{part_id}.json', id=f'you-give-love-a-bad-name-{part_id}',
                title=f'You Give Love a Bad Name · {name}', difficulty=difficulty, bars=bars, focus=focus,
                part=part, description=description)


LESSONS = [
    lesson('a', 'riff', 'Intro Riff', 4,
           [(2, 'Riff + push'), (3, 'Riff answer'), (4, 'Riff + push'), (5, 'Flams')],
           ['Ride bell on every beat', "Crash push on the 'and' of 2", 'Flams on 3 and 4'],
           'The riff that opens the song and returns in every chorus',
           "The first four bars of the riff, with the ride bell on every beat and the snare on 2 and 4. Bars 1 and 3 crash on 1 and again on the 'and' of 2, with the kick under both crashes and no kick on 3. Bar 2 puts the kick on 1, 3 and the 'and' of 4. Bar 4 leaves the bell for two flams, on 3 and 4, each with a kick on the 'and' after it."),
    lesson('b', 'verse', 'Stop & Verse', 4,
           [(8, 'Stop'), (9, 'Open hi-hat pickup'), (10, 'Verse crash'), (11, 'Open hi-hat on 4')],
           ['Counting through the stop', 'Two sixteenth kicks', 'Open hi-hat on 4'],
           'The end of the intro into verse 1',
           "The end of the intro into verse 1. Bar 1 pushes a crash onto the 'and' of 2, leaves beat 3 empty and comes back with an open hi-hat and snare on 4. Bar 2 plays open hi-hat quarters with a kick on the 'and' of 1, two sixteenth kicks on the 'and' of 3 and a snare on the last 'and'. Bar 3 crashes into the verse: closed hi-hat eighths, kick on 1 and 3. Bar 4 adds a kick on the 'and' of 3 and opens the hi-hat on 4."),
    lesson('c', 'tom-fill', 'Verse Tom Fill', 4,
           [(11, 'Open hi-hat on 4'), (12, 'Verse groove'), (13, 'Tom fill'), (14, 'Verse crash')],
           ["Open hi-hat on the 'and' of 1", 'Flam on 3', 'Mid tom to floor tom'],
           'The fill in the middle of verse 1',
           "The fill halfway through verse 1. Bars 1 and 2 are the verse groove, with the hi-hat open on 4 in bar 1. Bar 3 is the fill: hi-hat on 1, open hi-hat and kick on its 'and', snare on 2, a flam on 3 with a kick on its 'and', then mid tom and floor tom as eighths on 4. Bar 4 crashes back into the groove."),
    lesson('d', 'pre-chorus', 'Into the Pre-Chorus', 4,
           [(21, 'Snare pickup'), (22, 'Pre-chorus'), (23, 'Crash + snare hits'), (24, 'Crash + groove')],
           ["Snare eighths from the 'and' of 3", 'Open hi-hat quarters', "Crash + snare on the 'and' of 3 and 4"],
           'The end of verse 1 into the pre-chorus',
           "The end of verse 1 into the pre-chorus. Bar 1 finishes the verse with an open hi-hat on 3 and three snare eighths. In bar 2 the hi-hat stays open and drops to quarter notes, with kicks on 1, the 'and' of 2 and 3. Bar 3 hits crash and snare together on the 'and' of 3 and on 4. Bar 4 crashes on 1 and goes back to closed hi-hat eighths."),
    lesson('e', 'into-chorus', 'Snare Fill & Chorus', 3,
           [(28, 'Pre-chorus'), (29, 'Snare fill'), (30, 'Chorus crash'), (31, 'Chorus riff')],
           ['Sixteenths into eighths on the snare', 'A fill with no kick', 'Open hi-hat to ride bell'],
           'The end of the pre-chorus into the chorus',
           "The end of the pre-chorus into the chorus. Bar 1 is open hi-hat quarters with kicks on 1, the 'and' of 2 and 3. Bar 2 is a whole bar on the snare with no kick: four sixteenths on beat 1, then six eighths. Bar 3 crashes into the chorus and the right hand moves to the ride bell, with kicks on 1, the 'and' of 2 and the 'and' of 4. Bar 4 is the riff's answer, with the kick on 1, 3 and the 'and' of 4."),
    lesson('f', 'break', 'Break & 2/4 Bar', 5,
           [(38, 'Crash push'), (39, 'Break'), (40, '2/4 bar'), (41, 'Verse 2')],
           ["Open hi-hat on the 'and'", 'Snare and floor tom together', 'Counting a 2/4 bar'],
           'The break after the first chorus, into verse 2',
           "The break after the first chorus. Bar 1 pushes a crash onto the 'and' of 2, then plays an open hi-hat on the 'and' of 3 and snare + floor tom on 4. Bar 2 has no kick: rest, open hi-hat on the 'and' of 1, snare + floor tom on 2, and the same again on 3 and 4. Bar 3 has only two beats, a rest and one more snare + floor tom. Bar 4 is verse 2, back in 4/4 with a crash on 1."),
    lesson('g', 'hits', 'Hits into the Solo', 5,
           [(68, 'Chorus end'), (69, 'Crash push'), (70, 'Hits'), (71, 'Guitar solo')],
           ['Two sixteenth kicks', 'Snare eighths on 2', 'Snare and floor tom together'],
           'The end of the second chorus into the guitar solo',
           "The end of the second chorus into the guitar solo. Bar 1 is the riff with the kick on the 'and' of 3. Bar 2 pushes a crash onto the 'and' of 2 and leaves the kick out after that. Bar 3 is the hits: ride bell on 1, two sixteenth kicks on its 'and', two snare eighths on 2, then a rest on 3 with two more sixteenth kicks on its 'and', and snare + floor tom on 4. Bar 4 crashes into the solo, with the push on the 'and' of 2."),
    lesson('h', 'tom-build', 'Solo Tom Build', 5,
           [(77, 'Push + floor tom pickup'), (78, 'Build starts'), (79, 'Build gets louder'), (80, 'Breakdown')],
           ['Two toms together in eighths', 'Kick on every beat', 'Getting louder at one speed'],
           'The end of the guitar solo into the breakdown',
           "The end of the guitar solo. Bar 1 is the riff with the push on the 'and' of 2, a kick on the 'and' of 3 and two floor tom sixteenths on the last 'and'. Bar 2 crashes on 1, then both hands play mid and floor tom together in eighths over a kick on every beat, getting louder. Bar 3 keeps that going for the whole bar. Bar 4 is the breakdown: one kick on 1, then the two toms on 2 and 4 with rests between."),
    lesson('i', 'snare-run', 'Snare Run & Last Chorus', 5,
           [(86, 'Breakdown groove'), (87, 'Snare run + crashes'), (88, 'Last chorus'), (89, 'Riff answer')],
           ['Sixteenths on the snare', "Crashes on 2 and the 'and' of 3", 'Crash on the next 1'],
           'The end of the breakdown into the last chorus',
           "The end of the breakdown into the last chorus. Bar 1 is open hi-hat quarters with kicks on 1 and the 'and' of 3. Bar 2 is the fill: sixteenths on the snare, broken by a crash and kick on 2 and another on the 'and' of 3, then four more sixteenths on 4. Bars 3 and 4 are the last chorus: a crash on 1, then the riff on the ride bell."),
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
