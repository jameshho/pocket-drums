#!/usr/bin/env python3.13
"""Generates the 20-step beginner path (patterns/b01-*.json … b20-*.json).

Each groove is written on a beat grid (8ths or 16ths) so bar lengths always add
up, then emitted in the normal pattern format. Re-run after editing:

    python3.13 tools/beginner-path.py && node tools/validate-patterns.mjs
"""
import json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OFF = '@0.5'  # off-beat hi-hats / ride a little softer, so the groove breathes


def feet(slots, per_beat=2):
    """slots: list of '' / 'k' / 'hp' / 'k hp', one per grid step -> merged entries."""
    out = []
    for b in range(0, len(slots), per_beat):
        beat = slots[b:b + per_beat]
        if not any(beat):
            out.append('4 r')
        elif all(not x for x in beat[1:]):
            out.append('4 ' + beat[0])
        elif per_beat == 4 and not beat[1] and not beat[3]:
            out += ['8 ' + (beat[0] or 'r'), '8 ' + (beat[2] or 'r')]
        else:
            d = '8' if per_beat == 2 else '16'
            out += [f'{d} {x or "r"}' for x in beat]
    return out


def kick8(*pos, hp=()):
    """Kick on 8th-grid positions 0..7 (0 = beat 1, 1 = '&' of 1 …)."""
    s = [''] * 8
    for p in pos: s[p] = 'k'
    for p in hp: s[p] = (s[p] + ' hp').strip()
    return feet(s, 2)


def kick16(*pos):
    s = [''] * 16
    for p in pos: s[p] = 'k'
    return feet(s, 4)


def hats8(cym='hh', snare=(2, 6), crash=False, opens=(), soft_off=True, over=None, stick=False):
    """8th-note cymbal line with snare on given 8th positions."""
    out = []
    for i in range(8):
        c = 'ho' if i in opens else cym
        tok = c + (OFF if (i % 2 and soft_off and c != 'ho') else '')
        if i == 0 and crash: tok = 'cr'
        if i in snare: tok += ' s'
        if stick: tok += ' R'
        out.append('8 ' + tok)
    for k, v in (over or {}).items(): out[k] = v
    return out


def hats16(snare=(4, 12), two_hand=False, over=None):
    out = []
    for i in range(16):
        if two_hand:
            hand = 'R' if i % 2 == 0 else 'L'
            if i in snare: tok = 's R'
            else: tok = 'hh' + ('>' if i % 4 == 0 else '' if i % 2 == 0 else OFF) + ' ' + hand
        else:
            tok = 'hh' + ('' if i % 4 == 0 else '@0.6' if i % 4 == 2 else '@0.42')
            if i in snare: tok += ' s'
        out.append('16 ' + tok)
    for k, v in (over or {}).items(): out[k] = v
    return out


def bar(hands, feet_, **kw):
    m = {'hands': hands, 'feet': feet_}
    m.update(kw)
    return m


P = []

def pattern(slug, title, difficulty, style, bpm, desc, focus, measures):
    P.append(dict(slug=slug, json={
        'format': 1, 'id': slug, 'title': title, 'difficulty': difficulty, 'style': style,
        'description': desc, 'focus': focus, 'tempo': {'bpm': bpm, 'unit': 'q'},
        'timeSignature': '4/4', 'measures': measures}))

# ---------------------------------------------------------------- ½ star (difficulty 1)

# 1 — one extra kick on the "&" of 3
K = kick8(0, 4, 5)
pattern('back-porch', 'Back Porch', 1, 'Rock', 82,
  "First Light with one new note: a second kick on the 'and' of 3 that gives the beat a little bounce. The last bar ends with two eighth notes on the snare.",
  ["Kick on the 'and' of 3", 'Softer off-beat hi-hats', 'Two-note snare pickup'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(), K), {'copy': 1},
   bar(hats8(over={6: '8 s R', 7: '8 s L'}), K)])

# 2 — kick on the "&" of 2
K = kick8(0, 3, 4)
pattern('lean-forward', 'Lean Forward', 1, 'Pop Rock', 84,
  "The kick moves to the 'and' of 2, right after the snare, which makes the groove lean forward. In the last bar the kick also anticipates the next bar on the 'and' of 4.",
  ["Kick on the 'and' of 2", 'Kick right after the snare', 'Anticipating beat 1'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(), K), {'copy': 1},
   bar(hats8(), kick8(0, 3, 4, 7))])

# 3 — quarter-note hats, heavy and simple, then pickup kick
pattern('big-sky', 'Big Sky', 1, 'Arena Rock', 76,
  "A wide, slow arena-rock beat with quarter notes on the hi-hat, so you can focus on locking the kick and snare together. Bars 2 and 4 add a kick on the 'and' of 3, and bar 4 also on the 'and' of 4.",
  ['Quarter-note hi-hat', 'Locking kick and snare', 'Big, even backbeat'],
  [bar(['4 cr', '4 hh s', '4 hh', '4 hh s'], kick8(0, 4), dynamic='mf'),
   bar(['4 hh', '4 hh s', '4 hh', '4 hh s'], kick8(0, 4, 5)),
   bar(['4 hh', '4 hh s', '4 hh', '4 hh s'], kick8(0, 4)),
   bar(['4 hh', '4 hh s', '4 hh', '8 hh s', '8 s'], kick8(0, 4, 5, 7))])

# 4 — four on the floor
K = kick8(0, 2, 4, 6)
pattern('neon-floor', 'Neon Floor', 1, 'Dance Rock', 100,
  "Four on the floor: the kick lands on every beat while the snare stays on 2 and 4. On beats 2 and 4 the kick and snare must land exactly together. The hi-hat opens on the last eighth note of the phrase.",
  ['Kick on every beat', 'Kick and snare together', 'First open hi-hat'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(), K), {'copy': 1},
   bar(hats8(opens=(7,)), K)])

# 5 — quarter-note fill around the kit
K = kick8(0, 4, 5)
pattern('quarter-steps', 'Quarter Steps', 1, 'Rock', 80,
  "Your first full-bar fill. Three bars of groove, then one note per beat from the snare down to the floor tom, landing on a crash when the loop starts again.",
  ['Quarter-note fill', 'Moving around the toms', 'Crash on beat 1'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(), K), bar(hats8(), K),
   bar(['4 s R', '4 t1 R', '4 t2 R', '4 t3 R'], kick8(0, 4), label='Fill')])

# 6 — half time
K = kick8(0, 3)
pattern('half-moon', 'Half Moon', 1, 'Half-Time Rock', 72,
  "Half-time feel: the snare moves to beat 3, so the groove feels twice as slow and heavy at the same tempo. Count the eighth notes and let beat 3 hit hard.",
  ['Half-time feel', 'Snare on beat 3', 'Space between notes'],
  [bar(hats8(crash=True, snare=(4,)), K, dynamic='mf'), bar(hats8(snare=(4,)), K),
   bar(hats8(snare=(4,)), kick8(0, 3, 7)),
   bar(hats8(snare=(4,), over={6: '8 s R', 7: '8 s L'}), K)])

# 7 — eighth-note snare fill on beat 4 + open hat
K = kick8(0, 4, 5)
pattern('breathing-room', 'Breathing Room', 1, 'Rock', 90,
  "The hi-hat opens on the 'and' of 4 and closes again on beat 1, a classic rock sound. Keep the open note short and close it right on the 1.",
  ["Open hi-hat on the 'and' of 4", 'Closing on beat 1', 'Hi-hat sound control'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(opens=(7,)), K), bar(hats8(), K),
   bar(hats8(opens=(3, 7)), K)])

# 8 — Motown: snare on every beat
pattern('motor-city', 'Motor City', 1, 'Motown Soul', 104,
  "A bright soul beat with the snare on all four beats, louder on 2 and 4, like a tambourine on the backbeat. The kick plays a bouncy pattern underneath.",
  ['Snare on every beat', 'Accent on 2 and 4', 'Bouncy kick'],
  [bar(['8 cr s@0.45', '8 hh' + OFF, '8 hh s>', '8 hh' + OFF, '8 hh s@0.45', '8 hh' + OFF, '8 hh s>', '8 hh' + OFF],
       kick8(0, 3, 4), dynamic='mf'),
   bar(['8 hh s@0.45', '8 hh' + OFF, '8 hh s>', '8 hh' + OFF, '8 hh s@0.45', '8 hh' + OFF, '8 hh s>', '8 hh' + OFF], kick8(0, 3, 4)),
   {'copy': 1},
   bar(['8 hh s@0.45', '8 hh' + OFF, '8 hh s>', '8 hh' + OFF, '8 hh s@0.45', '8 hh' + OFF, '8 s> R', '8 s L'], kick8(0, 3, 4, 7))])

# 9 — eighth-note fill down the toms
K = kick8(0, 4, 5)
pattern('downstairs', 'Downstairs', 1, 'Rock', 84,
  "Three bars of groove, then an eighth-note fill walking down the kit two notes at a time: snare, high tom, mid tom, floor tom, back to a crash on 1.",
  ['Eighth-note fill', 'Alternating sticking', 'Steady kick under a fill'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(), K), bar(hats8(), K),
   bar(['8 s R', '8 s L', '8 t1 R', '8 t1 L', '8 t2 R', '8 t2 L', '8 t3 R', '8 t3 L'], kick8(0, 2, 4, 6), label='Fill')])

# 10 — disco
K = kick8(0, 2, 4, 6)
pattern('saturday-night', 'Saturday Night', 1, 'Disco', 108,
  "A classic disco groove: four on the floor, with the hi-hat opening on every 'and'. Each open note closes on the next beat, creating the familiar 'tss' between kicks.",
  ['Open hi-hat on every off-beat', 'Four on the floor', 'Dance feel'],
  [bar(['8 cr', '8 ho', '8 hh s', '8 ho', '8 hh', '8 ho', '8 hh s', '8 ho'], K, dynamic='mf'),
   bar(['8 hh', '8 ho', '8 hh s', '8 ho', '8 hh', '8 ho', '8 hh s', '8 ho'], K), {'copy': 1},
   bar(['8 hh', '8 ho', '8 hh s', '8 ho', '8 hh', '8 ho', '8 s R', '8 s L'], K)])

# ---------------------------------------------------------------- 1 star (difficulty 2)

# 11 — kick pairs
K = kick8(0, 1, 4, 5)
pattern('heartland', 'Heartland', 2, 'Heartland Rock', 86,
  "Pairs of eighth-note kicks on 1-and and 3-and drive this open-road rock beat. Keep both kicks even, with no flam against the hi-hat.",
  ['Two kicks in a row', 'Even eighth-note kicks', 'Driving rock feel'],
  [bar(hats8(crash=True), K, dynamic='mf'), bar(hats8(), K), bar(hats8(), kick8(0, 1, 3, 4, 5)),
   bar(hats8(over={6: '8 s R', 7: '8 t3 L'}), K)])

# 12 — extra snare on the "&" of 4
K = kick8(0, 3, 4)
pattern('back-alley', 'Back Alley', 2, 'Pop Rock', 92,
  "A second snare on the 'and' of 4 gives this groove its swagger. Play it softer than the backbeat, like an answer to it.",
  ["Snare on the 'and' of 4", 'Softer second snare', 'Syncopation'],
  [bar(hats8(crash=True), K, dynamic='mf'),
   bar(hats8(over={7: '8 hh' + OFF + ' s@0.5'}), K), bar(hats8(), K),
   bar(hats8(over={7: '8 hh' + OFF + ' s@0.5'}), kick8(0, 3, 4, 5))])

# 13 — verse / chorus with crash-ride
K = kick8(0, 3, 4)
pattern('chorus-lights', 'Chorus Lights', 2, 'Rock Song', 96,
  "An eight-bar song section. A hi-hat verse leads into a chorus where you ride on the crash, with a fill to join them. Keep the time steady when the energy changes.",
  ['Verse to chorus', 'Riding on the crash', 'Fill as a transition'],
  [bar(hats8(crash=True), K, dynamic='mf', label='Verse'), bar(hats8(), K), bar(hats8(), K),
   bar(hats8(over={4: '8 s R', 5: '8 s L', 6: '8 t1 R', 7: '8 t3 L'}), K),
   bar(['4 cr', '4 cr s', '4 cr', '4 cr s'], kick8(0, 3, 4, 5), dynamic='f', label='Chorus'),
   bar(['4 cr', '4 cr s', '4 cr', '4 cr s'], kick8(0, 3, 4, 5)), {'copy': 5},
   bar(['4 cr', '4 cr s', '8 s R', '8 s L', '8 t1 R', '8 t3 L'], kick8(0, 3, 4, 6))])

# 14 — one-hand 16th hi-hat
K = kick16(0, 8)
pattern('sixteen-slow', 'Sixteen Slow', 2, 'Pop', 66,
  "Sixteenth notes on the hi-hat with one hand, at a relaxed tempo. Keep the quarter notes strongest and let the in-between notes stay light so the hand doesn't tire.",
  ['One-hand sixteenths', 'Hi-hat dynamics', 'Relaxed wrist'],
  [bar(hats16(over={0: '16 cr'}), K, dynamic='mf'), bar(hats16(), K), bar(hats16(), kick16(0, 8, 10)),
   bar(hats16(), kick16(0, 6, 8, 10))])

# 15 — 16th hats + syncopated kick + 16th snare fill
K = kick16(0, 6, 8)
pattern('city-lights', 'City Lights', 2, 'Funk Pop', 72,
  "One-hand sixteenth hi-hats over a kick on the 'and' of 2, with your first sixteenth-note fill: four quick snare strokes leading back to the crash.",
  ['Kick on the \'and\' of 2', 'Sixteenth-note fill', 'Return to the groove'],
  [bar(hats16(over={0: '16 cr'}), K, dynamic='mf'), bar(hats16(), K), bar(hats16(), kick16(0, 6, 8, 10)),
   bar(hats16(over={12: '16 s> R', 13: '16 s L', 14: '16 s R', 15: '16 s L'}), K)])

# 16 — two-handed 16ths
K = kick16(0, 8, 10)
pattern('two-hands', 'Two Hands', 2, 'Pop', 92,
  "Two-handed sixteenths: alternate R L on the hi-hat, and move the right hand to the snare on 2 and 4. This lets you play a sixteenth feel at faster tempos.",
  ['Alternating sixteenths', 'Right hand moves to snare', 'Faster sixteenth feel'],
  [bar(hats16(two_hand=True, over={0: '16 cr R'}), K, dynamic='mf'), bar(hats16(two_hand=True), K),
   bar(hats16(two_hand=True), kick16(0, 6, 8, 10)),
   bar(hats16(two_hand=True, over={12: '16 s R', 13: '16 s L', 14: '16 t1 R', 15: '16 t3 L'}), K)])

# 17 — ride with hi-hat foot
K = kick8(0, 3, 4, hp=(2, 6))
pattern('ride-home', 'Ride Home', 2, 'Rock', 90,
  "Move to the ride cymbal and add the hi-hat foot on 2 and 4 with the snare. It's the first groove where your left foot keeps time on 2 and 4 while all four limbs play.",
  ['Ride cymbal', 'Hi-hat foot on 2 and 4', 'Four-limb coordination'],
  [bar(hats8(cym='rd', crash=True), K, dynamic='mf'), bar(hats8(cym='rd'), K), {'copy': 1},
   bar(hats8(cym='rd', over={6: '8 s R', 7: '8 t3 L'}), kick8(0, 3, 4, hp=(2,)))])

# 18 — 16th fills around the toms
K = kick8(0, 4, 5)
pattern('round-trip', 'Round Trip', 2, 'Rock', 86,
  "Two fills in one phrase: a one-beat sixteenth fill at the end of bar 2, then a two-beat fill around the toms at the end of bar 4. Keep the kick on the beat while your hands move.",
  ['Sixteenth-note tom fills', 'Short and long fills', 'Landing on the crash'],
  [bar(hats8(crash=True), K, dynamic='mf'),
   bar(hats8()[:6] + ['16 s R', '16 s L', '16 t1 R', '16 t1 L'], K),
   bar(hats8(), K),
   bar(hats8()[:4] + ['16 s> R', '16 s L', '16 s R', '16 s L', '16 t1 R', '16 t1 L', '16 t3 R', '16 t3 L'], kick8(0, 4, 6), label='Fill')])

# 19 — shuffle
T = lambda a, b, c: {'tuplet': '3:2', 'notes': [a, b, c]}
pattern('easy-shuffle', 'Easy Shuffle', 2, 'Blues Shuffle', 88,
  "Your first shuffle. Each beat is split into three, and you play the first and last part, giving the long-short swing of blues and rock 'n' roll.",
  ['Swing feel', 'Triplet subdivision', 'Shuffle hi-hat'],
  [bar([T('8 cr', '8 r', '8 hh' + OFF), T('8 hh s', '8 r', '8 hh' + OFF), T('8 hh', '8 r', '8 hh' + OFF), T('8 hh s', '8 r', '8 hh' + OFF)],
       ['4 k', '4 r', '4 k', '4 r'], dynamic='mf'),
   bar([T('8 hh', '8 r', '8 hh' + OFF), T('8 hh s', '8 r', '8 hh' + OFF), T('8 hh', '8 r', '8 hh' + OFF), T('8 hh s', '8 r', '8 hh' + OFF)],
       ['4 k', '4 r', T('8 k', '8 r', '8 k'), '4 r']),
   {'copy': 1},
   bar([T('8 hh', '8 r', '8 hh' + OFF), T('8 hh s', '8 r', '8 hh' + OFF), T('8 hh', '8 r', '8 hh' + OFF), T('8 s> R', '8 s L', '8 s R')],
       ['4 k', '4 r', '4 k', '4 r'])])

# 20 — capstone song
KV = kick8(0, 3, 4)
KC = kick8(0, 3, 4, 5)
pattern('encore', 'Encore', 2, 'Song Form', 100,
  "An eight-bar song with a hi-hat verse, an open hi-hat at the end of bar 3, a fill into a ride chorus, and a sixteenth-note snare fill back to the top. It uses most of what you've learned so far.",
  ['Song form', 'Fills as transitions', 'Hi-hat to ride'],
  [bar(hats8(crash=True), KV, dynamic='mf', label='Verse'), bar(hats8(), KV), bar(hats8(opens=(7,)), KV),
   bar(hats8()[:4] + ['8 s R', '8 s L', '8 t1 R', '8 t3 L'], kick8(0, 3, 4, 6)),
   bar(hats8(cym='rd', crash=True), KC, dynamic='f', label='Chorus'), bar(hats8(cym='rd'), KC),
   bar(hats8(cym='rd', over={7: '8 rd' + OFF + ' s@0.5'}), KC),
   bar(hats8(cym='rd')[:4] + ['16 s> R', '16 s L', '16 s R', '16 s L', '16 s> R', '16 s L', '16 t1 R', '16 t3 L'], kick8(0, 3, 4, 6), label='Fill')])


def dump(obj):
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    # keep note lists on one line
    s = re.sub(r'\[\s*\n\s*("(?:[^"\\]|\\.)*"(?:,\s*\n\s*"(?:[^"\\]|\\.)*")*)\s*\n\s*\]',
               lambda m: '[' + re.sub(r',\s*\n\s*', ', ', m.group(1)) + ']', s)
    return s + '\n'


if __name__ == '__main__':
    files = []
    for i, p in enumerate(P, 1):
        name = f'b{i:02d}-{p["slug"]}.json'
        with open(os.path.join(ROOT, 'patterns', name), 'w') as f: f.write(dump(p['json']))
        files.append(name)
    print('\n'.join(files))
