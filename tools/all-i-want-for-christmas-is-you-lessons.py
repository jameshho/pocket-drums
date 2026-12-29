#!/usr/bin/env python3.13
"""Builds the All I Want For Christmas Is You lessons from the full score.

Each lesson takes four bars in a row of
patterns/s51i-all-i-want-for-christmas-is-you-full.json, so the fills can be
practised on their own before the full song.

    python3.13 tools/all-i-want-for-christmas-is-you-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's51i-all-i-want-for-christmas-is-you-full.json')
SONG = 'All I Want For Christmas Is You'

LESSONS = [
    dict(file='s51a-all-i-want-for-christmas-is-you-intro.json', id='all-i-want-for-christmas-is-you-intro',
         title=f'{SONG} · Intro Fills & Groove', difficulty=3,
         bars=[(14, 'Tom triplets'), (15, 'Snare shuffle'), (16, 'Verse crash'), (17, 'Four on the floor')],
         focus=['Eighth-note triplets around the toms', 'Shuffle on the snare', 'Kick on every beat'],
         part='The intro fills into verse 1',
         description="The two fills that bring the drums in, then the groove. Bar 1 is eighth-note triplets: high tom, mid tom, floor tom, with rests on the last partial of beat 1 and the middle of beat 2 and a ghost note on the mid tom. Bar 2 is a shuffle: the first and last note of each triplet, floor tom first, then the snare. Bar 3 crashes into the verse groove: kick and hi-hat on every beat, snare on 2 and 4."),
    dict(file='s51b-all-i-want-for-christmas-is-you-verse-fill.json', id='all-i-want-for-christmas-is-you-verse-fill',
         title=f'{SONG} · Verse Fill', difficulty=3,
         bars=[(29, 'Verse groove'), (30, 'Verse groove'), (31, 'Triplet fill'), (32, 'Chorus crash')],
         focus=['Triplet fill over a steady kick', 'High tom to mid tom to floor tom', 'Landing on the crash'],
         part='The end of verse 1 and its fill into the chorus',
         description="The end of verse 1. Bars 1 and 2 are the groove. Bar 3 is the fill, in eighth-note triplets with the kick still on every beat: hi-hat on 1 with a snare on its last partial, three snares on 2, a rest and two high toms on 3, two mid toms and a floor tom on 4. Bar 4 crashes into the chorus."),
    dict(file='s51c-all-i-want-for-christmas-is-you-chorus.json', id='all-i-want-for-christmas-is-you-chorus',
         title=f'{SONG} · Chorus Groove & Half-Bar Fill', difficulty=2,
         bars=[(36, 'Chorus groove'), (37, 'Chorus groove'), (38, 'Chorus groove'), (39, 'Fill on 3 and 4')],
         focus=['Four on the floor at 150', 'Triplets on 3 and 4', 'Snare, mid tom, floor tom'],
         part='The middle of chorus 1',
         description="The chorus groove and the short fill it uses most. Three bars of groove: kick and hi-hat on every beat, snare on 2 and 4. In bar 4 the hi-hat on 3 starts a triplet with two snares, then beat 4 is snare, mid tom, floor tom, with the kick still on every beat."),
    dict(file='s51d-all-i-want-for-christmas-is-you-shuffle-fill.json', id='all-i-want-for-christmas-is-you-shuffle-fill',
         title=f'{SONG} · Shuffle Fill', difficulty=3,
         bars=[(41, 'Chorus groove'), (42, 'Chorus groove'), (43, 'Shuffle fill'), (44, 'Verse 2 crash')],
         focus=['A whole bar of shuffle', 'Hands against the kick', 'Crash on the next 1'],
         part='The end of chorus 1 into verse 2',
         description="The end of chorus 1. Bar 3 is a whole bar of shuffle on the snare: the first and last note of each triplet, with the hi-hat on 1 and the kick on every beat, and beat 4 played in full as snare, mid tom, floor tom. Bar 4 crashes into verse 2."),
    dict(file='s51e-all-i-want-for-christmas-is-you-three-beat-fill.json', id='all-i-want-for-christmas-is-you-three-beat-fill',
         title=f'{SONG} · Three-Beat Fill', difficulty=3,
         bars=[(56, 'Verse groove'), (57, 'Verse groove'), (58, 'Verse groove'), (59, 'Fill from beat 2')],
         focus=['Starting a fill on beat 2', 'Shuffle then full triplets', 'Kick on every beat'],
         part='The end of verse 2',
         description="The end of verse 2. Three bars of groove, then a fill that starts on beat 2: snare with the hi-hat, a rest and a snare on 2, three snares on 3, then snare, mid tom, floor tom on 4. The kick stays on every beat, and chorus 2 starts without a crash."),
    dict(file='s51f-all-i-want-for-christmas-is-you-two-bar-fill.json', id='all-i-want-for-christmas-is-you-two-bar-fill',
         title=f'{SONG} · Two-Bar Fill', difficulty=4,
         bars=[(85, 'Verse groove'), (86, 'Crash, fill on 3'), (87, 'Snare triplets'), (88, 'Chorus 3 crash')],
         focus=['A fill across the barline', 'Getting louder', 'Snare and kick together'],
         part='The end of verse 3 into chorus 3',
         description="The longest fill in the song, across two bars and getting louder. Bar 2 crashes on 1, plays the snare on 2, then triplets from beat 3: hi-hat, rest, snare, then three snares. Bar 3 is snare triplets on beats 1, 2 and 3 with the kick on every beat, then a kick alone and mid tom, floor tom on 4. Bar 4 crashes into chorus 3."),
    dict(file='s51g-all-i-want-for-christmas-is-you-build.json', id='all-i-want-for-christmas-is-you-build',
         title=f'{SONG} · Break & Build', difficulty=4,
         bars=[(103, 'Break'), (104, 'Snare build'), (105, 'Flam and toms'), (106, 'Last chorus crash')],
         focus=['Hands without the kick', 'A crescendo on the snare', 'Flam into two toms together'],
         part='The break before the last chorus',
         description="The break before the last chorus. Bar 1: hi-hat and kick on 1, crash with snare and kick on 2, then hi-hat only on 3 and 4, with no kick. Bar 2 is snare triplets getting louder, still with no kick. Bar 3 starts with a flam and shuffles on the mid and floor tom together, then two floor toms. Bar 4 brings the kick back with a crash."),
    dict(file='s51h-all-i-want-for-christmas-is-you-ending.json', id='all-i-want-for-christmas-is-you-ending',
         title=f'{SONG} · Ending', difficulty=2,
         bars=[(123, 'Outro groove'), (124, 'Outro groove'), (125, 'Toms on 3 and 4'), (126, 'Last crash')],
         focus=['Triplets from the high tom down', 'The last crash', 'Stopping together'],
         part='The last four bars',
         description="The end of the song. Two bars of groove, then a fill on 3 and 4: high tom, rest, mid tom on 3, then snare and two floor toms on 4. Bar 4 is one crash with the kick on 1, then silence."),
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
