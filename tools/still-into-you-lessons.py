#!/usr/bin/env python3.13
"""Builds the Still Into You lessons from the full score.

Each lesson takes four bars in a row of patterns/s43j-still-into-you-full.json,
a real passage of the song, so it can be practised on its own (and played
with the recording) before the full song.

    python3.13 tools/still-into-you-lessons.py && node tools/validate-patterns.mjs
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, 'patterns', 's43j-still-into-you-full.json')

LESSONS = [
    dict(file='s43a-still-into-you-verse.json', id='still-into-you-verse',
         title='Still Into You · Verse & Flam Fill', difficulty=3,
         bars=[(13, 'Verse groove'), (14, 'Verse groove'), (15, "Snare on the 'and' of 3"), (16, 'Flam and tom fill')],
         focus=["Kick on the 'and' of 2 and the 'and' of 3", "An extra snare on the 'and' of 3", 'A flam, then high and mid tom'],
         part='The end of the first verse and the fill into the pre-chorus',
         description="The verse groove: hi-hat eighths, snare on 2 and 4, kick on 1, the 'and' of 2, 3 and the 'and' of 3. Bar 3 moves the second kick of beat 3 to the snare and leaves the 'and' of 4 empty. Bar 4 is the fill: the groove up to 3, a snare flam on the 'and' of 3, then high tom on 4 and mid tom on its 'and'."),
    dict(file='s43b-still-into-you-pre-chorus.json', id='still-into-you-pre-chorus',
         title='Still Into You · Stop & Fill', difficulty=4,
         bars=[(17, 'Crash, then stop'), (18, 'Rest'), (19, 'Rest'), (20, 'Snare and tom fill')],
         focus=['Counting through two bars of silence', "Coming in on the 'and' after an eighth rest", 'A crash in the middle of a fill'],
         part='The first pre-chorus: the stop and the fill into the chorus',
         description="Crash + kick on 1 of bar 1, then nothing for almost three bars: count every beat. The fill in bar 4 starts after an eighth rest with two snare sixteenths, then high tom, snare, high tom; two snares and a crash + kick on the 'and' of 3; and four snare sixteenths on 4 into the chorus."),
    dict(file='s43c-still-into-you-chorus.json', id='still-into-you-chorus',
         title='Still Into You · Chorus & Flam Fill', difficulty=4,
         bars=[(25, 'Chorus groove'), (26, 'Chorus groove'), (27, 'Chorus groove'), (28, 'Flam fill')],
         focus=['Kick on every beat', 'Sixteenth snares after an eighth', 'High and mid tom sixteenths to finish'],
         part='The second half of the first chorus and its fill',
         description="The chorus groove is hi-hat eighths with the kick on every beat and the snare on 2 and 4. Bar 4 is the fill: hi-hat + kick, snare, kick in an eighth and two sixteenths; a snare flam and two snares; an eighth and two sixteenths on the snare; then two high tom and two mid tom sixteenths on 4."),
    dict(file='s43d-still-into-you-interlude.json', id='still-into-you-interlude',
         title='Still Into You · Interlude Fill', difficulty=5,
         bars=[(35, 'Crash + verse groove'), (36, 'Verse groove'), (37, "Snare on the 'and' of 3"), (38, 'Syncopated fill')],
         focus=['Fill notes off the beat', 'Snare and high tom sixteenths', 'Around the toms on 4'],
         part='The interlude after the first chorus',
         description="Three bars of the verse groove, bar 1 with a crash on 1. Bar 4 is a syncopated fill: kick on 1, snare and high tom on the 'and' and 'a'; nothing on 2, snare on its 'e' and high tom on its 'a'; snare on 3 and its 'e', kick on the 'a'; then snare, high tom, mid tom, floor tom in sixteenths on 4."),
    dict(file='s43e-still-into-you-post-chorus.json', id='still-into-you-post-chorus',
         title='Still Into You · Crash Groove & Flams', difficulty=4,
         bars=[(69, 'Crash groove'), (70, 'Crash pushes'), (71, 'Crash groove'), (72, 'Flams and kicks')],
         focus=['The chorus groove on the crash', "Snare on the 'and' of 3", 'Flams between kicks'],
         part='The end of the second post-chorus, into the bridge',
         description="The chorus groove played on the crash: crash eighths, kick on every beat, snare on 2 and 4. Bar 2 moves notes off the beat: snare on 2, kick on its 'and', kick on 3, snare on its 'and' and on 4, kick on the 'and' of 4. Bar 4: crash on 1 and its 'and', snare on 2, kick on its 'and', then snare flam, kick, snare flam, kick in eighths."),
    dict(file='s43f-still-into-you-bridge.json', id='still-into-you-bridge',
         title='Still Into You · Bridge Hits', difficulty=4,
         bars=[(77, 'Crash + bridge groove'), (78, 'Hit and rest'), (79, 'Crash + bridge groove'), (80, 'Hit and rest')],
         focus=["Hi-hat on the 'ands' only", 'Kick on every beat', 'Stopping on the beat'],
         part='The second half of the bridge\'s first part',
         description="The bridge groove has the hi-hat on the 'ands' only, the kick on every beat and the snare on 2 and 4; bars 1 and 3 start with a crash. Bar 2 ends with crash, snare and kick together on 4 and a rest on its 'and'. Bar 4 plays kick, hi-hat, snare in an eighth and two sixteenths on 3, then snare + kick on 4 and stops."),
    dict(file='s43g-still-into-you-bridge-toms.json', id='still-into-you-bridge-toms',
         title='Still Into You · Bridge Toms & Fill', difficulty=5,
         bars=[(85, 'High tom'), (86, 'High and floor tom'), (87, 'High tom'), (88, 'Snare fill')],
         focus=["High tom on the 'and' of 3", "Floor tom on the 'and' of 4", 'Sixteenth snares between kicks'],
         part='The end of the bridge',
         description="The bridge groove with the high tom instead of the hi-hat on the 'and' of 3; bars 1 and 3 start with a crash, and bar 2 adds the floor tom on the 'and' of 4. Bar 4 is the fill: kick on 1, hi-hat + snare on its 'and', kick on 2 and its 'and', two snare sixteenths and hi-hat + kick on 3, two snare sixteenths and floor tom on 4."),
    dict(file='s43h-still-into-you-build.json', id='still-into-you-build',
         title='Still Into You · Build & Tom Fill', difficulty=5,
         bars=[(93, 'Kick quarters'), (94, 'Kick quarters'), (95, 'Snare + floor tom eighths'), (96, 'Tom fill')],
         focus=['Kick quarters alone', 'Snare and floor tom together', 'A sixteenth fill around the kit'],
         part='The end of the build, into the last chorus',
         description="Two bars of kick on every beat and nothing else. Bar 3 plays snare and floor tom together on every eighth, with the kick on the beats. Bar 4 is a sixteenth fill: snare, high tom, floor tom, kick; snare and two sixteenths; floor tom, kick, snare, snare; then snare, high tom, mid tom, floor tom."),
    dict(file='s43i-still-into-you-outro.json', id='still-into-you-outro',
         title='Still Into You · Outro', difficulty=3,
         bars=[(111, 'Crash + chorus groove'), (112, 'Crash + chorus groove'), (113, 'Snare on every beat'), (114, 'Snare on every beat')],
         focus=['A crash quarter on 1', "Kick on every 'and'", 'Snare on every beat'],
         part='The last four bars',
         description="Bars 1 and 2 are the chorus groove with a crash + kick quarter on 1; bar 2 ends with the kick on the 'and' of 4. In bars 3 and 4 the snare plays every beat, with the hi-hat (a crash on 1) on top, and the kick plays every 'and'; the last 'and' is hi-hat + snare instead of the kick."),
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
