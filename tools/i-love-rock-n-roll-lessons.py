#!/usr/bin/env python3.13
"""Builds the I Love Rock 'N Roll lessons from the full score.

Each lesson takes four bars in a row of patterns/s60g-i-love-rock-n-roll-full.json,
so the intro, the dropped beats, the fill into the chorus, the breakdown flams and
the ending can be practised on their own before the full song.

    python3.13 tools/i-love-rock-n-roll-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's60g-i-love-rock-n-roll-full.json')
SONG = "I Love Rock 'N Roll"

LESSONS = [
    dict(file='s60a-i-love-rock-n-roll-intro.json', id='i-love-rock-n-roll-intro',
         title=f'{SONG} · Intro', difficulty=1,
         bars=[(1, 'Snare pickup'), (2, 'No hi-hat'), (3, 'No hi-hat'), (4, 'No hi-hat')],
         focus=['Eight sixteenth snares on 3 and 4', 'Two kicks on 1 and two on 3', 'Snare on 2 and 4'],
         part='Where the drums come in',
         description="Where the drums come in. Two beats of rest, then eight sixteenth notes on the snare on 3 and 4. "
                     "Then the song's kick pattern with no hi-hat: kick on 1 and its 'and', kick on 3 and its 'and', "
                     "snare on 2 and 4."),
    dict(file='s60b-i-love-rock-n-roll-verse.json', id='i-love-rock-n-roll-verse',
         title=f'{SONG} · Verse & a 2/4 Bar', difficulty=2,
         bars=[(11, 'Groove'), (12, 'Groove'), (13, '2/4'), (14, 'Back to 4/4')],
         focus=['Quarter notes on the hi-hat', 'A bar of only two beats', 'Coming back in on 1'],
         part='The middle of verse 1',
         description="The verse groove: hi-hat on every beat, kick on 1 and 3 and their 'and', snare on 2 and 4. "
                     "The band drops two beats in the third bar, so it is a 2/4 bar: play the first half of the "
                     "groove, then start again from 1."),
    dict(file='s60c-i-love-rock-n-roll-fill.json', id='i-love-rock-n-roll-fill',
         title=f'{SONG} · Fill into the Chorus', difficulty=2,
         bars=[(16, 'Groove'), (17, 'Groove'), (18, 'Fill'), (19, 'Chorus crash')],
         focus=['Snare quarters, eighths and sixteenths', 'Kick on every eighth under the fill', 'Crash on 1'],
         part='The end of verse 1 and the start of the chorus',
         description="Two bars of the groove, then the fill: snare on 1 and 2, eighths on 3, two sixteenths and an "
                     "eighth on 4, with the kick on every eighth up to beat 4. The chorus starts with a crash on 1 "
                     "in place of the hi-hat."),
    dict(file='s60d-i-love-rock-n-roll-chorus.json', id='i-love-rock-n-roll-chorus',
         title=f'{SONG} · Chorus & a 3/4 Bar', difficulty=2,
         bars=[(20, 'Groove'), (21, 'Groove'), (22, '3/4'), (23, 'Back to 4/4')],
         focus=['A bar of three beats', 'Counting 1 2 3, then 1 2 3 4', 'Keeping the kicks the same'],
         part='The middle of the chorus',
         description="The chorus groove, then a 3/4 bar where the band drops a beat: hi-hat on 1, 2 and 3, the "
                     "snare on 2, kicks on 1, 3 and their 'and'. The next bar starts again on 1."),
    dict(file='s60e-i-love-rock-n-roll-breakdown.json', id='i-love-rock-n-roll-breakdown',
         title=f'{SONG} · Breakdown Flams', difficulty=2,
         bars=[(53, 'Flams'), (54, 'Flams'), (55, 'Flams'), (56, 'Flam and fill')],
         focus=['Flams on 2 and 4', 'No cymbals', 'Two sixteenths and an eighth on 4'],
         part='The breakdown after verse 3',
         description="The breakdown, where the crowd claps. No cymbals: the kicks stay the same and the snare plays "
                     "a flam on 2 and 4. In the last bar, beat 4 is two sixteenths and an eighth on the snare into "
                     "the last choruses."),
    dict(file='s60f-i-love-rock-n-roll-ending.json', id='i-love-rock-n-roll-ending',
         title=f'{SONG} · Ending', difficulty=2,
         bars=[(70, 'Groove'), (71, 'Groove'), (72, '3/4'), (73, 'Last hit')],
         focus=['A 3/4 bar', 'Crash and kick on 1', 'Stopping with the band'],
         part='The last bars of the song',
         description="The end of the last chorus: two bars of the groove, a 3/4 bar, then one last bar of three "
                     "beats with a crash and kick on 1 and nothing after."),
]


def main():
    full = json.load(open(FULL))
    ms = full['measures']
    for L in LESSONS:
        bars = []
        meter = full['timeSignature']
        for n, label in L['bars']:
            m = copy.deepcopy(ms[n - 1])
            m.pop('dynamic', None)
            m['label'] = f'{label} (bar {n})'
            bars.append(m)
        # the meter each bar is in, written where it changes
        for n, m in zip((n for n, _ in L['bars']), bars):
            here = next((ms[i].get('timeSignature') for i in range(n - 1, -1, -1) if ms[i].get('timeSignature')), full['timeSignature'])
            m.pop('timeSignature', None)
            if here != meter:
                m['timeSignature'] = here
            meter = here
        bars[0]['dynamic'] = 'f'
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
