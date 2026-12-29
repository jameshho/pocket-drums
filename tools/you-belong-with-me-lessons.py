#!/usr/bin/env python3.13
"""Builds the You Belong With Me lessons from the full score.

Each lesson is four bars in a row of patterns/s44k-you-belong-with-me-full.json,
in song order, so the parts can be practised on their own before the full
song. The cowbell is played on the ride bell (see tools/you-belong-with-me.py).

    python3.13 tools/you-belong-with-me.py && python3.13 tools/you-belong-with-me-lessons.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's44k-you-belong-with-me-full.json')

LESSONS = [
    dict(file='s44a-you-belong-with-me-intro.json', id='you-belong-with-me-intro',
         title='You Belong With Me · Intro Groove', difficulty=2,
         bars=[(1, 'Groove'), (2, "Kick on the 'and' of 4"), (3, 'Groove'), (4, "Kick on the 'and' of 4")],
         focus=['Kick on every beat', 'Snare with the kick on 2 and 4', "Kick push on the 'and' of 4"],
         part="Intro: the main groove",
         description="The groove for most of the song: hi-hat eighths, the kick on every beat, and the snare "
                     "with the kick on 2 and 4. Every other bar adds a kick on the 'and' of 4, which leans "
                     "into the next bar. Keep the hi-hat even and let the kick sit under it at 130."),
    dict(file='s44b-you-belong-with-me-pre-chorus.json', id='you-belong-with-me-pre-chorus',
         title='You Belong With Me · Pre-chorus & Break', difficulty=3,
         bars=[(25, "Kick on the 'and' of 4"), (26, "Kick on the 'and' of 4"), (27, 'Crash + cowbell'), (28, 'Flam on 3, crash on 4')],
         focus=["Hi-hat without the 'and' of 2 and 4", 'Cowbell quarters', 'Flam into a crash'],
         part='End of the pre-chorus and the cowbell break into chorus 1',
         description="The pre-chorus leaves the hi-hat out on the 'and' of 2 and the 'and' of 4, so the snare "
                     "beats stand alone, and the kick pushes on the 'and' of 4. Then the break: crash + kick on "
                     "1, cowbell (played on the ride bell) on 2, 3 and 4, kick on the 'and' of 2 and on 3. The "
                     "last bar has a snare flam on 3 and crash + snare on 4."),
    dict(file='s44c-you-belong-with-me-chorus-stop.json', id='you-belong-with-me-chorus-stop',
         title='You Belong With Me · Tom Fill & Stop', difficulty=3,
         bars=[(34, 'High-tom fill'), (35, 'Crash stop'), (36, 'Hi-hat + snare pickup'), (37, 'Back in')],
         focus=['Short tom fill', 'Counting through a stop', 'Pickup on 3 and 4'],
         part='End of chorus 1: tom fill, stop and pickup',
         description="Bar 1 plays the groove to 3, then two high-tom sixteenths on the 'and' of 3, the mid "
                     "tom on 4 and a kick on its 'and'. Bar 2 is one crash + kick on 1 and silence. In bar 3 "
                     "count 1, 2, then play the hi-hat on 3 and the snare on 4 to bring the band back in on bar 4."),
    dict(file='s44d-you-belong-with-me-verse-2.json', id='you-belong-with-me-verse-2',
         title='You Belong With Me · Verse 2 Groove', difficulty=2,
         bars=[(52, 'Kick on 1 and 3'), (53, 'Kick on 1 and 3'), (54, 'Snare break'), (55, 'Crash: pre-chorus 2')],
         focus=['Kick on 1 and 3 only', 'Snares on 2 and its \'and\'', "Hi-hat gap on the 'and' of 3"],
         part='Verse 2 groove into pre-chorus 2',
         description="Verse 2 thins the kick to 1 and 3. Bar 3 breaks it up: kick on 1 and its 'and', snare + "
                     "hi-hat on 2 and its 'and', kick on 3, snare on its 'and', kick on 4. Bar 4 starts "
                     "pre-chorus 2 with a crash and leaves out the hi-hat on the 'and' of 3."),
    dict(file='s44e-you-belong-with-me-snare-fill.json', id='you-belong-with-me-snare-fill',
         title='You Belong With Me · Cowbell Break & Snare Fill', difficulty=4,
         bars=[(59, 'Pre-chorus groove'), (60, "Kick on the 'and' of 2"), (61, "Cowbell, snare on the 'and' of 4"), (62, 'Snare sixteenths')],
         focus=["Kick on the 'and' of 2", 'Cowbell quarters with the kick', 'Snare sixteenth fill'],
         part='End of pre-chorus 2: cowbell break and the snare fill into chorus 2',
         description="Bar 1 leaves the hi-hat out on the 'and' of 3; bar 2 moves a kick to the 'and' of 2 and leaves the hi-hat out on the 'and' of 4. "
                     "Bar 3: crash, then cowbell (ride bell) on 2, 3 and 4 with the kick on every beat and a snare "
                     "on the 'and' of 4. Bar 4 is the fill: kick on 1, snare on its 'and', then snare sixteenths "
                     "from the 'e' of 2, with the kick on 2, 3 and 4."),
    dict(file='s44f-you-belong-with-me-cowbell-chorus.json', id='you-belong-with-me-cowbell-chorus',
         title='You Belong With Me · Fill into the Cowbell', difficulty=3,
         bars=[(77, "Kick on the 'and' of 2 and 3"), (78, 'Snare fill'), (79, 'Crash + cowbell'), (80, "Kick on the 'and' of 4")],
         focus=['Syncopated kick', 'Snare fill with the kick', 'Cowbell eighths'],
         part='End of chorus 2 and its cowbell half',
         description="Bar 1 moves the kick to 1, the 'and' of 2, the 'and' of 3 and 4. Bar 2 is a fill around "
                     "the hi-hat: snare on 1, kick on the 'and' and 2, snare on the 'and' of 2, kick on 3, two "
                     "snare sixteenths on the 'and' of 3, then snare + kick on 4 and two more sixteenths. Then the "
                     "hand moves to the cowbell (ride bell) for eighths over the same kick and snare."),
    dict(file='s44g-you-belong-with-me-bridge.json', id='you-belong-with-me-bridge',
         title='You Belong With Me · Bridge Groove', difficulty=4,
         bars=[(87, 'Crash + bridge groove'), (88, 'Bridge groove'), (89, 'Bridge groove'), (90, 'Crash + snare hits')],
         focus=['Flam on 2', 'High tom, mid tom, floor tom', 'Kick on every beat'],
         part='Bridge: the flam and tom groove',
         description="The bridge leaves the hi-hat for the drums: kick on every beat, a snare flam on 2, two "
                     "high-tom sixteenths on its 'and', mid tom on 3, floor tom on its 'and', snare on 4 and "
                     "floor tom on its 'and'. Sticking: R, LR, RL, R, R, L, R. Bar 4 ends with crash + snare on "
                     "the 'and' of 3 and on 4."),
    dict(file='s44h-you-belong-with-me-bridge-stop.json', id='you-belong-with-me-bridge-stop',
         title='You Belong With Me · Bridge Push & Stop', difficulty=4,
         bars=[(91, 'Crash + bridge groove'), (92, 'Bridge groove'), (93, "Crash push on the 'and' of 4"), (94, 'Stop')],
         focus=['Flam and tom groove', "Crash push on the 'and' of 4", 'Holding a stop'],
         part='End of the bridge: the push into the stop',
         description="Two bars of the bridge groove, then bar 3 changes its second half: snare on 3 and its "
                     "'and', floor tom on 4, and crash + kick on the 'and' of 4, with no kick on 3 or 4. That "
                     "push lands on the crash + kick of bar 4, and the band stops."),
    dict(file='s44i-you-belong-with-me-build.json', id='you-belong-with-me-build',
         title='You Belong With Me · Stop & Build', difficulty=3,
         bars=[(100, 'Crash stop'), (101, 'Rest'), (102, 'Crash + cowbell'), (103, 'Snare sixteenths')],
         focus=['Counting a long rest', 'Cowbell eighths', 'Snare sixteenths into the last chorus'],
         part='Stop and build into the last chorus',
         description="A crash + kick on 1, then seven beats of silence: count them. Bar 3 comes back on the "
                     "cowbell (ride bell) with the groove, and bar 4 plays the groove to 3, then snare "
                     "sixteenths from the 'e' of 3 to the end of the bar, R L R L, with the kick on 3 and 4."),
    dict(file='s44j-you-belong-with-me-ending.json', id='you-belong-with-me-ending',
         title='You Belong With Me · Ending', difficulty=3,
         bars=[(117, 'Cowbell groove'), (118, 'Syncopated push'), (119, 'Crash + snare hits'), (120, 'Last hits')],
         focus=['Syncopated kick and snare', 'Crash + snare hits', 'Ending together'],
         part='The end of the last chorus and the ending',
         description="Bar 2 is a push: kick on 1, the 'and' of 2 and 4, snare on 2 and the 'and' of 3, under "
                     "cowbell eighths. Bar 3: crash + snare on 1, kick on 2 and 3, crash + snare on the 'and' "
                     "of 3, kick on 4. Bar 4: snare + floor tom on 1 and its 'and', then the last crash + kick on 2."),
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
