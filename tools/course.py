#!/usr/bin/env python3.13
"""Generates the course's core-skill lessons (patterns/c01-*.json … c34-*.json).

These fill the gaps between the grooves and songs: counting, subdivisions,
rudiments, accents, independence, triplets and swing. Each bar is written on a
beat grid so bar lengths always add up. Re-run after editing:

    python3.13 tools/course.py && node tools/validate-patterns.mjs
"""
import json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OFF = '@0.5'  # off-beat cymbal notes a little softer


def voice(slots, per_beat=4):
    """slots: one token string per grid step ('' = nothing). A note lasts until
    the next note in its beat, so kicks read '8. k', '16 k' rather than rests."""
    names = {4: {1: '16', 2: '8', 3: '8.', 4: '4'}, 2: {1: '8', 2: '4'}}[per_beat]
    out = []
    for b in range(0, len(slots), per_beat):
        beat = slots[b:b + per_beat]
        on = [i for i, x in enumerate(beat) if x]
        if not on:
            out.append('4 r')
            continue
        if on[0] > 0:
            out.append(f'{names[on[0]]} r')
        for j, i in enumerate(on):
            end = on[j + 1] if j + 1 < len(on) else per_beat
            out.append(f'{names[end - i]} {beat[i]}')
    return out


def at(n, per_beat, tokens):
    s = [''] * n
    for pos, tok in tokens.items():
        s[pos] = (s[pos] + ' ' + tok).strip()
    return voice(s, per_beat)


def k8(*pos, hp=()):
    """Kick on 8th-grid positions 0..7; hp = hi-hat foot positions."""
    s = [''] * 8
    for p in pos: s[p] = 'k'
    for p in hp: s[p] = (s[p] + ' hp').strip()
    return voice(s, 2)


def k16(*pos):
    return at(16, 4, {p: 'k' for p in pos})


def hats8(cym='hh', snare=(2, 6), crash=False, over=None):
    out = []
    for i in range(8):
        tok = cym + (OFF if i % 2 else '')
        if i == 0 and crash: tok = 'cr'
        if i in snare: tok += ' s'
        out.append('8 ' + tok)
    for k, v in (over or {}).items(): out[k] = v
    return out


def seq(dur, drum, sticking, accents=(), soft=''):
    """A run of equal notes on one drum: sticking is a string like 'RLRR'."""
    return [f"{dur} {drum}{'>' if i in accents else soft} {h}" for i, h in enumerate(sticking)]


def T(a, b, c):
    return {'tuplet': '3:2', 'notes': ['8 ' + a, '8 ' + b, '8 ' + c]}


def bar(hands, feet=None, **kw):
    m = {'hands': hands}
    if feet: m['feet'] = feet
    m.update(kw)
    return m


PULSE = ['4 k'] * 4          # kick on every beat: the metronome you play yourself
K13 = ['4 k', '4 r', '4 k', '4 r']
P = []


def lesson(n, slug, title, difficulty, style, bpm, focus, description, measures, ts='4/4', grouping=None, tempo_unit='q'):
    P.append((f'c{n:02d}-{slug}.json', {
        **({'grouping': grouping} if grouping else {}),
        'format': 1, 'id': slug, 'title': title, 'difficulty': difficulty, 'style': style,
        'description': description, 'focus': focus, 'tempo': {'bpm': bpm, 'unit': tempo_unit},
        'timeSignature': ts, 'measures': measures,
    }))


# ---------------------------------------------------------------- Unit 1: pulse and counting
lesson(1, 'count-four', 'Count Four', 1, 'Snare Study', 70,
       ['Quarter notes', 'Counting out loud', 'Kick and hand together'],
       "Quarter notes: one note on every beat. Count \"1 2 3 4\" out loud and alternate hands on the snare. "
       "In bar 3 the kick joins on 1 and 3, and in bar 4 on every beat. Each kick should land exactly with the stick, as one sound.",
       [bar(seq('4', 's', 'RLRL'), dynamic='mf', label='Hands'),
        bar(seq('4', 's', 'RLRL')),
        bar(seq('4', 's', 'RLRL'), K13, label='Kick on 1 and 3'),
        bar(seq('4', 's', 'RLRL'), PULSE, label='Kick on every beat')])

lesson(2, 'rests-count-too', 'Rests Count Too', 1, 'Snare Study', 70,
       ['Quarter rests', 'Half notes', 'Keeping the pulse through silence'],
       "A rest is a beat you count but don't play. The kick keeps the pulse on every beat while the snare leaves beats out. "
       "Keep saying the count through the gaps. Bar 3 has half notes, which last two beats each.",
       [bar(['4 s R', '4 s L', '4 s R', '4 r'], PULSE, dynamic='mf'),
        bar(['4 s R', '4 r', '4 s R', '4 r'], PULSE),
        bar(['2 s R', '2 s L'], PULSE, label='Half notes'),
        bar(['4 r', '4 s R', '4 r', '4 s R'], PULSE, label='Snare on 2 and 4')])

lesson(3, 'one-and-two-and', 'One And Two And', 1, 'Snare Study', 70,
       ['Eighth notes', 'Counting "1 & 2 &"', 'Right hand on the beat'],
       "Eighth notes split each beat in two. Count \"1 and 2 and 3 and 4 and\": the right hand plays the numbers and the left plays the \"ands\". "
       "The kick stays on the beat, so you can hear the eighth notes fit two to a kick. Bars 3 and 4 mix quarters and eighths.",
       [bar(seq('4', 's', 'RRRR'), PULSE, dynamic='mf', label='Quarters'),
        bar(seq('8', 's', 'RLRLRLRL'), PULSE, label='Eighths'),
        bar(['4 s R', '8 s R', '8 s L', '4 s R', '8 s R', '8 s L'], PULSE, label='Mixed'),
        bar(['8 s R', '8 s L', '4 s R', '8 s R', '8 s L', '4 s R'], PULSE)])

lesson(4, 'three-limbs', 'Three Limbs', 1, 'Rock', 72,
       ['Building a beat one limb at a time', 'Kick on 1 and 3', 'Snare on 2 and 4'],
       "The way most teachers build a first beat: one limb at a time. Bar 1 is the hi-hat alone on every beat. Bar 2 adds the kick on 1 and 3. "
       "Bars 3 and 4 add the snare on 2 and 4, the backbeat. Loop a single bar until it feels easy before you move on to the next.",
       [bar(['4 hh'] * 4, dynamic='mf', label='Hi-hat'),
        bar(['4 hh'] * 4, K13, label='Add the kick'),
        bar(['4 hh', '4 hh s', '4 hh', '4 hh s'], K13, label='Add the snare'),
        bar(['4 hh', '4 hh s', '4 hh', '4 hh s'], K13)])

# ---------------------------------------------------------------- Unit 2: first grooves
lesson(5, 'kick-menu', 'Kick Menu', 2, 'Rock', 84,
       ['Four kick patterns', 'Changing the kick without stopping', 'Hands on autopilot'],
       "Four kick patterns in a row, one per bar, over the same hands. A: kick on 1 and 3. B: add the 'and' of 3. "
       "C: the 'and' of 2 as well. D: two kicks on 1 and on 3. Your hands should not change at all when the kick does. Loop any bar that trips you up.",
       [bar(hats8(crash=True), k8(0, 4), dynamic='mf', label='A'),
        bar(hats8(), k8(0, 4, 5), label='B'),
        bar(hats8(), k8(0, 3, 4, 5), label='C'),
        bar(hats8(), k8(0, 1, 4, 5), label='D')])

# ---------------------------------------------------------------- Unit 3: first fills
lesson(6, 'short-fills', 'Short Fills', 1, 'Rock', 84,
       ['One-beat fill', 'Two-beat fill', 'Crash on beat 1 after a fill'],
       "A fill doesn't need a whole bar. Bar 2 keeps the groove going and fills only beat 4, with two eighth notes on the snare. "
       "Bar 4 fills beats 3 and 4, from the snare to the toms. After each fill, land on the crash and the kick together on beat 1.",
       [bar(hats8(crash=True), k8(0, 4), dynamic='mf'),
        bar(hats8(over={6: '8 s R', 7: '8 s L'}), k8(0, 4), label='One-beat fill'),
        bar(hats8(crash=True), k8(0, 4)),
        bar(hats8(over={4: '8 s R', 5: '8 s L', 6: '8 t1 R', 7: '8 t3 L'}), k8(0, 4), label='Two-beat fill')])

# ---------------------------------------------------------------- Unit 5: sixteenth notes
lesson(7, 'gear-shift', 'Gear Shift', 2, 'Snare Study', 70,
       ['Quarters, eighths, sixteenths', 'Counting "1 e & a"', 'Same tempo, more notes'],
       "The subdivision ladder: quarter notes, then eighths, then sixteenths, all over the same steady kick. The tempo never changes, "
       "only how many notes fit in a beat. Count sixteenths \"1 e and a\". Bar 4 changes gear on every beat.",
       [bar(seq('4', 's', 'RLRL'), PULSE, dynamic='mf', label='Quarters'),
        bar(seq('8', 's', 'RLRLRLRL'), PULSE, label='Eighths'),
        bar(seq('16', 's', 'RLRL' * 4), PULSE, label='Sixteenths'),
        bar(['4 s R'] + seq('8', 's', 'RL') + seq('16', 's', 'RLRL') + ['4 s R'], PULSE, label='Mixed')])

lesson(8, 'in-between', 'In Between', 3, 'Rock', 80,
       ["Kick on the 'a'", 'Sixteenth kicks under eighth hi-hats', 'Even hi-hat over a moving kick'],
       "The kick lands on a sixteenth between the hi-hat notes for the first time. The 'a' is the last sixteenth of a beat, just before the next hi-hat. "
       "Count \"1 e and a\" and place the kick on the 'a' of 2 (bar 1), the 'a' of 3 (bar 2) and the 'a' of 1 (bar 3), and the 'a' of 1 and of 3 (bar 4). "
       "The hi-hat must stay even: don't let the hand follow the foot.",
       [bar(hats8(crash=True), k16(0, 7, 8), dynamic='mf'),
        bar(hats8(), k16(0, 8, 11)),
        bar(hats8(), k16(0, 3, 8, 10)),
        bar(hats8(), k16(0, 3, 8, 11))])

# ---------------------------------------------------------------- Unit 6: sticking and rudiments
lesson(9, 'singles', 'Singles', 2, 'Rudiment', 80,
       ['Single stroke roll', 'Leading with either hand', 'Even sound from both hands'],
       "The single stroke roll: R L R L. It is the first rudiment, and most fills are made of it. Play eighths, then sixteenths, "
       "then sixteenths starting with the left hand. Both hands should sound the same: same height, same spot on the drum. Bar 4 takes it around the kit.",
       [bar(seq('8', 's', 'RLRLRLRL'), PULSE, dynamic='mf', label='Eighths'),
        bar(seq('16', 's', 'RLRL' * 4), PULSE, label='Sixteenths'),
        bar(seq('16', 's', 'LRLR' * 4), PULSE, label='Left hand leads'),
        bar(seq('16', 's', 'RLRL') + seq('16', 't1', 'RLRL') + seq('16', 't2', 'RLRL') + seq('16', 't3', 'RLRL'), PULSE, label='Around the kit')])

lesson(10, 'doubles', 'Doubles', 2, 'Rudiment', 72,
       ['Double stroke roll', 'Two even notes per hand', 'Doubles between two drums'],
       "The double stroke roll: R R L L. Each hand plays two notes, and the second must be as loud as the first. Start with eighths, "
       "then sixteenths. In bar 4 the right hand moves to the floor tom while the left stays on the snare, so you can hear each pair.",
       [bar(seq('8', 's', 'RRLLRRLL'), PULSE, dynamic='mf', label='Eighths'),
        bar(seq('16', 's', 'RRLL' * 4), PULSE, label='Sixteenths'),
        bar(seq('16', 's', 'RRLL' * 4), PULSE),
        bar((seq('16', 't3', 'RR') + seq('16', 's', 'LL')) * 4, PULSE, label='Two drums')])

lesson(11, 'paradiddle', 'Paradiddle', 3, 'Rudiment', 76,
       ['Single paradiddle', 'Accent on the first note', 'Accents moved to the toms'],
       "The single paradiddle: R L R R, L R L L. Two singles and a double, so the leading hand swaps every beat. Say \"pa-ra-did-dle\". "
       "Accent the first note of each group and keep the other three low. In bar 4 the accents move to the toms: right hand to the floor tom, left to the high tom.",
       [bar(seq('8', 's', 'RLRRLRLL', accents=(0, 4)), PULSE, dynamic='mp', label='Eighths'),
        bar(seq('16', 's', 'RLRRLRLL' * 2, accents=(0, 4, 8, 12)), PULSE, label='Sixteenths'),
        bar(seq('16', 's', 'RLRRLRLL' * 2, accents=(0, 4, 8, 12)), PULSE),
        bar((['16 t3> R'] + seq('16', 's', 'LRR') + ['16 t1> L'] + seq('16', 's', 'RLL')) * 2, PULSE, label='Accents on toms')])

lesson(12, 'flams-and-drags', 'Flams & Drags', 3, 'Rudiment', 80,
       ['Flam', 'Drag', 'Grace notes low, main note high'],
       "Two rudiments made of grace notes. A flam is one quiet note just before the main stroke: start with one stick low and one high, and drop both. "
       "It should sound like \"f-lam\", not two separate hits. A drag is two quick quiet notes before the stroke. "
       "Bars 1 and 2 are flams, bar 3 is drags, and bar 4 uses both in a fill.",
       [bar(['4 s:fl R', '4 s:fl L', '4 s:fl R', '4 s:fl L'], PULSE, dynamic='mf', label='Flams'),
        bar(['8 s:fl R', '8 s L', '8 s R', '8 s L'] * 2, PULSE),
        bar(['4 s:dr R', '4 s:dr L', '4 s:dr R', '4 s:dr L'], PULSE, label='Drags'),
        bar(['4 s>:fl R', '4 t1>:fl L', '8 s:dr R', '8 s L', '4 t3>:fl R'], PULSE, label='Fill')])

lesson(13, 'rudiment-fills', 'Four Rudiments, Four Fills', 3, 'Rock', 84,
       ['Rudiments as fills', 'Groove, fill, groove', 'Singles, doubles, paradiddle, flams'],
       "Every rudiment becomes a fill when you move it around the kit. Each two-bar phrase is a bar of groove and a one-bar fill: "
       "singles down the toms, doubles with the right hand on the toms, a paradiddle with tom accents, and flams. Count through each fill and land on the crash.",
       [bar(hats8(crash=True), k8(0, 4, 5), dynamic='mf'),
        bar(seq('16', 's', 'RLRL') + seq('16', 't1', 'RLRL') + seq('16', 't2', 'RLRL') + seq('16', 't3', 'RLRL'), PULSE, label='Singles'),
        bar(hats8(crash=True), k8(0, 4, 5)),
        bar(seq('16', 't1', 'RR') + seq('16', 's', 'LL') + seq('16', 't2', 'RR') + seq('16', 's', 'LL') + (seq('16', 't3', 'RR') + seq('16', 's', 'LL')) * 2, PULSE, label='Doubles'),
        bar(hats8(crash=True), k8(0, 4, 5)),
        bar((['16 t3> R'] + seq('16', 's', 'LRR') + ['16 t1> L'] + seq('16', 's', 'RLL')) * 2, PULSE, label='Paradiddle'),
        bar(hats8(crash=True), k8(0, 4, 5)),
        bar(['4 s>:fl R', '4 t1>:fl L', '4 t2>:fl R', '4 t3>:fl L'], PULSE, label='Flams')])

# ---------------------------------------------------------------- Unit 7: dynamics and accents
lesson(14, 'loud-and-soft', 'Loud & Soft', 2, 'Rock', 84,
       ['Playing the same beat at p and f', 'Crescendo and decrescendo', 'Tempo stays the same'],
       "One groove at different volumes. Bar 1 is quiet (p): keep the sticks low. Bar 2 grows louder through the bar. Bar 3 is loud (f), "
       "and bar 4 comes back down. The tempo must not change with the volume: most players speed up when they get louder.",
       [bar(hats8(), k8(0, 4, 5), dynamic='p'),
        bar(hats8(), k8(0, 4, 5), hairpins=[{'type': '<', 'from': 0, 'to': 7}]),
        bar(hats8(crash=True), k8(0, 4, 5), dynamic='f'),
        bar(hats8(), k8(0, 4, 5), hairpins=[{'type': '>', 'from': 0, 'to': 7}])])

SOFT = '@0.4'
lesson(15, 'moving-accents', 'Moving Accents', 2, 'Snare Study', 80,
       ['Accents and taps', 'Stick height', 'Accents in a 3-3-2 grouping'],
       "An accent is a louder note; the quiet notes around it are taps. The difference comes from stick height: high for accents, low for taps. "
       "The hands keep alternating eighths while the accent moves: on the beats, then on the 'ands', then in a 3-3-2 pattern. "
       "In bar 4 the same accents move to the toms.",
       [bar(seq('8', 's', 'RLRLRLRL', accents=(0, 2, 4, 6), soft=SOFT), PULSE, dynamic='mf', label='On the beat'),
        bar(seq('8', 's', 'RLRLRLRL', accents=(1, 3, 5, 7), soft=SOFT), PULSE, label="On the 'and'"),
        bar(seq('8', 's', 'RLRLRLRL', accents=(0, 3, 6), soft=SOFT), PULSE, label='3-3-2'),
        bar(['8 t3> R'] + seq('8', 's', 'LR', soft=SOFT) + ['8 t1> L'] + seq('8', 's', 'RL', soft=SOFT) + ['8 t3> R', '8 s' + SOFT + ' L'], PULSE, label='On the toms')])

lesson(16, 'sixteenth-accents', 'Sixteenth Accents', 3, 'Snare Study', 76,
       ['Accents on 1, e, & and a', 'Left-hand accents', 'Groups of three'],
       "Alternating sixteenths with one accent per beat. First on the beat, then on the 'and' (both right hand), then on the 'e', "
       "which is the left hand. Bar 4 accents every third note, so the accent swaps hands each time and crosses the beat. Keep the taps low and even.",
       [bar(seq('16', 's', 'RLRL' * 4, accents=(0, 4, 8, 12), soft=SOFT), PULSE, dynamic='mf', label='On the beat'),
        bar(seq('16', 's', 'RLRL' * 4, accents=(2, 6, 10, 14), soft=SOFT), PULSE, label="On the 'and'"),
        bar(seq('16', 's', 'RLRL' * 4, accents=(1, 5, 9, 13), soft=SOFT), PULSE, label="On the 'e'"),
        bar(seq('16', 's', 'RLRL' * 4, accents=(0, 3, 6, 9, 12), soft=SOFT), PULSE, label='Every third note')])

# ---------------------------------------------------------------- Unit 11: four-limb independence
RIDE = hats8(cym='rd')
lesson(17, 'left-foot-time', 'Left Foot Time', 3, 'Rock', 88,
       ['Hi-hat foot on every beat', 'Four limbs, three rhythms', 'Kick changes over a steady left foot'],
       "The left foot becomes the timekeeper: it closes the hi-hat on every beat while the right hand rides. "
       "Start with the feet alone if you need to. The kick pattern changes each bar, and the left foot must not change with it.",
       [bar(hats8(cym='rd', crash=True), k8(0, 4, hp=(0, 2, 4, 6)), dynamic='mf'),
        bar(RIDE, k8(0, 4, 5, hp=(0, 2, 4, 6))),
        bar(RIDE, k8(0, 3, 4, hp=(0, 2, 4, 6))),
        bar(RIDE, k8(0, 1, 4, 5, hp=(0, 2, 4, 6)))])

lesson(18, 'free-snare', 'Free Snare', 4, 'Pop Rock', 92,
       ['Moving the snare over steady feet', 'Hi-hat foot on 2 and 4', "Snare on the 'and'"],
       "The other kind of independence: the ride and both feet repeat (kick on 1 and 3, hi-hat foot on 2 and 4) while the snare moves. "
       "Bar 1 is the backbeat. Then the snare shifts to the 'and' of 3, adds the 'and' of 4, and ends up mostly on the 'ands'. "
       "If the feet wobble, loop that bar slowly.",
       [bar(hats8(cym='rd', crash=True), k8(0, 4, hp=(2, 6)), dynamic='mf'),
        bar(hats8(cym='rd', snare=(2, 5)), k8(0, 4, hp=(2, 6))),
        bar(hats8(cym='rd', snare=(2, 6, 7)), k8(0, 4, hp=(2, 6))),
        bar(hats8(cym='rd', snare=(1, 3, 6)), k8(0, 4, hp=(2, 6)))])


def bossa(clave):
    return ['8 hh' + (' sx' if i in clave else '') for i in range(8)]


lesson(19, 'bossa-nova', 'Bossa Nova', 4, 'Bossa Nova', 108,
       ['Bossa nova kick pattern', 'Two-bar cross-stick clave', 'Playing softly and evenly'],
       "A first Latin groove. The kick copies the bass: beat 1, the 'and' of 2, beat 3, the 'and' of 4. Learn it under even hi-hat eighths (bars 1 and 2). "
       "Then add the cross-stick clave, a two-bar rhythm: three clicks in the first bar (1, the 'and' of 2, 4) and two in the second (2, the 'and' of 3). "
       "Play everything quietly and evenly, with no accents.",
       [bar(bossa(()), k8(0, 3, 4, 7), dynamic='mp', label='Hi-hat and kick'),
        bar(bossa(()), k8(0, 3, 4, 7)),
        bar(bossa((0, 3, 6)), k8(0, 3, 4, 7), label='Add the clave'),
        bar(bossa((2, 5)), k8(0, 3, 4, 7))])

# ---------------------------------------------------------------- Unit 12: triplets, shuffle and swing
lesson(20, 'one-trip-let', 'One Trip Let', 2, 'Snare Study', 72,
       ['Eighth-note triplets', 'Counting "1 trip let"', 'The leading hand swaps each beat'],
       "Triplets split the beat in three. Count \"1 trip let, 2 trip let\". Bar 1 is eighth notes, two per beat; bar 2 is triplets, three per beat, "
       "over the same kick. With alternating sticking each beat starts on the other hand. Bar 3 accents the beat, and bar 4 moves a triplet to each drum.",
       [bar(seq('8', 's', 'RLRLRLRL'), PULSE, dynamic='mf', label='Eighths'),
        bar([T('s R', 's L', 's R'), T('s L', 's R', 's L')] * 2, PULSE, label='Triplets'),
        bar([T('s> R', 's L', 's R'), T('s> L', 's R', 's L')] * 2, PULSE, label='Accent the beat'),
        bar([T('s R', 's L', 's R'), T('t1 L', 't1 R', 't1 L'), T('t2 R', 't2 L', 't2 R'), T('t3 L', 't3 R', 't3 L')], PULSE, label='Around the kit')])

SH = T('hh', 'r', 'hh' + OFF)
SHS = T('hh s', 'r', 'hh' + OFF)
lesson(21, 'rolling-home', 'Rolling Home', 3, 'Blues Shuffle', 88,
       ['Triplet fills', 'Shuffle groove into a fill', 'Landing on the crash'],
       "Triplet fills for a shuffle. A straight sixteenth fill sounds wrong over a swing feel, so the fill uses triplets too. "
       "Bar 2 ends with one triplet on the snare. Bar 4 is a full bar of triplets down the kit. Keep the kick on the beat under both.",
       [bar([T('cr', 'r', 'hh' + OFF), SHS, SH, SHS], K13, dynamic='mf'),
        bar([SH, SHS, SH, T('s> R', 's L', 's R')], K13, label='One-beat fill'),
        bar([T('cr', 'r', 'hh' + OFF), SHS, SH, SHS], K13),
        bar([T('s> R', 's L', 's R'), T('t1> L', 't1 R', 't1 L'), T('t2> R', 't2 L', 't2 R'), T('t3> L', 't3 R', 't3 L')], PULSE, label='Full-bar fill')])

SW = T('rd', 'r', 'rd@0.6')
lesson(22, 'swing-time', 'Swing Time', 4, 'Jazz', 120,
       ['Jazz ride pattern', 'Hi-hat foot on 2 and 4', 'Soft snare comping'],
       "The jazz ride pattern: \"ding, ding-a-ding\". Quarter notes on 1 and 3, and on 2 and 4 the first and last note of a triplet. "
       "The hi-hat foot closes on 2 and 4, which is where the time sits in jazz. Bar 2 adds a very soft kick on every beat (\"feathering\"). "
       "Bars 3 and 4 add quiet snare notes on the last triplet of a beat. This is comping: answering the music, not playing a backbeat.",
       [bar(['4 rd', SW, '4 rd', SW], ['4 r', '4 hp', '4 r', '4 hp'], dynamic='mp', label='Ride and hi-hat foot'),
        bar(['4 rd', SW, '4 rd', SW], ['4 k@0.3', '4 k@0.3 hp', '4 k@0.3', '4 k@0.3 hp'], label='Feather the kick'),
        bar(['4 rd', T('rd', 'r', 'rd@0.6 s@0.45'), '4 rd', SW], ['4 k@0.3', '4 k@0.3 hp', '4 k@0.3', '4 k@0.3 hp'], label='Comping'),
        bar(['4 rd', T('rd', 'r', 'rd@0.6 s@0.45'), '4 rd', T('rd', 'r', 'rd@0.6 s@0.45')], ['4 k@0.3', '4 k@0.3 hp', '4 k@0.3', '4 k@0.3 hp'])])

# ---------------------------------------------------------------- Unit 14: ghost notes and funk


def ghosts(g, crash=False):
    s = {i: 'hh' for i in range(0, 16, 2)}
    if crash: s[0] = 'cr'
    s[4] = 'hh s>'; s[12] = 'hh s>'
    for i in g: s[i] = '(s)'
    return at(16, 4, s)


lesson(23, 'whisper-and-crack', 'Whisper & Crack', 4, 'Funk', 80,
       ['Ghost note control', 'Two stick heights in one hand', 'Ghosts around the backbeat'],
       "Ghost notes are taps so quiet they are felt more than heard. The left hand needs two heights: a full stroke for the backbeat and about an inch for a ghost. "
       "Bar 1 adds one ghost on the 'a' of 2, the next note your left hand plays after the backbeat. Bar 2 adds another on the 'e' of 3. "
       "The hard part is the change of height: the stick has to stay low after the loud note. Bars 3 and 4 add a ghost on the 'a' of 4 and a busier kick.",
       [bar(ghosts((7,), crash=True), k16(0, 8), dynamic='mf'),
        bar(ghosts((7, 9)), k16(0, 8)),
        bar(ghosts((7, 9, 15)), k16(0, 8)),
        bar(ghosts((7, 9, 15)), k16(0, 8, 10))])


# ---------------------------------------------------------------- Chapter 16: odd meters and the half-time shuffle
SEVEN = ['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s']
lesson(24, 'first-seven', 'First Seven', 6, 'Rock', 120,
       ['7/8 time', 'Counting 2+2+3', 'A backbeat in an odd meter'],
       "Your first odd meter. A bar of 7/8 has seven eighth notes, felt as three groups: 2+2+3. Say \"1 2, 1 2, 1 2 3\". "
       "The hi-hat plays all seven, the kick starts the first and third groups, and the snare starts the second and ends the bar. Bar 4 is a fill that follows the same groups.",
       [bar(['8 cr'] + SEVEN[1:], ['4 k', '4 r', '4. k'], dynamic='mf'),
        bar(SEVEN, ['4 k', '4 r', '4. k']),
        bar(SEVEN, ['4 k', '4 r', '4. k']),
        bar(['8 s> R', '8 s L', '8 t1> R', '8 t1 L', '8 t3> R', '8 t3 L', '8 t3 R'], ['4 k', '4 k', '4. k'], label='Fill')],
       ts='7/8', grouping=[2, 2, 3])

FIVE = ['8 hh', '8 hh' + OFF, '8 hh', '8 hh' + OFF, '8 hh s', '8 hh' + OFF, '8 hh', '8 hh' + OFF, '8 hh s', '8 hh' + OFF]
FIVE_K = ['4 k', '8 r', '8 k', '4 r', '4 k', '4 r']
lesson(25, 'five-to-go', 'Five to Go', 6, 'Rock', 100,
       ['5/4 time', 'Feeling 3+2', 'Snare on 3 and 5'],
       "Five beats in a bar, felt as 3+2: \"1 2 3, 1 2\". The kick starts each group (beats 1 and 4) and the snare ends each one (beats 3 and 5), "
       "with one extra kick on the 'and' of 2. Count all five beats out loud until the bar stops feeling too long. Bar 4 fills the last two beats.",
       [bar(['8 cr'] + FIVE[1:], FIVE_K, dynamic='mf'),
        bar(FIVE, FIVE_K),
        bar(FIVE, FIVE_K),
        bar(FIVE[:6] + ['8 s> R', '8 s L', '8 t1 R', '8 t3 L'], FIVE_K, label='Fill')],
       ts='5/4')

HT, HTS = T('hh', 'r', 'hh' + OFF), T('hh s>', 'r', 'hh' + OFF)
HTG = T('hh', '(s)', 'hh' + OFF)
HT_K = ['4 k', T('r', 'r', 'k'), '4 r', T('r', 'r', 'k')]
lesson(26, 'slow-roller', 'Slow Roller', 7, 'Half-Time Shuffle', 80,
       ['Half-time shuffle', 'Backbeat on 3', 'Ghost notes inside a half-time shuffle'],
       "The half-time shuffle, built in two steps. Bars 1 and 2 are the frame: shuffled hi-hats, one big backbeat on beat 3, and kicks on 1 and on the last triplet of 2 and 4. "
       "Bars 3 and 4 add a ghost note in the middle of the triplet on beats 2 and 4. Those ghosts are what makes this groove roll, and the next pattern puts one in every beat.",
       [bar([T('cr', 'r', 'hh' + OFF), HT, HTS, HT], HT_K, dynamic='mf', label='The frame'),
        bar([HT, HT, HTS, HT], HT_K),
        bar([HT, HTG, HTS, HTG], HT_K, label='Add two ghosts'),
        bar([HT, HTG, HTS, HTG], HT_K)])


# ---------------------------------------------------------------- Added from the graded syllabi (RSL, Trinity)
# Fills you make up: the hands rest in the bars labelled "Your fill" (as in
# Thriller's full score) while the kick keeps every beat.
FILL_K = PULSE
lesson(27, 'over-to-you', 'Over to You', 2, 'Rock', 84,
       ['Making up your own fill', 'Two-beat fills', 'Coming back on beat 1'],
       "Your first fills of your own. Bar 2 is an example: two beats of eighth notes from the snare to the toms. "
       "In bars 4, 6 and 8 the hands stop on beat 3 and the kick plays every beat. That gap is yours: fill beats 3 and 4 with eighth notes on any drums, "
       "a different fill each time, and come back with the crash on beat 1.",
       [bar(hats8(crash=True), k8(0, 4), dynamic='mf'),
        bar(hats8(over={4: '8 s R', 5: '8 s L', 6: '8 t1 R', 7: '8 t3 L'}), FILL_K, label='Example fill'),
        bar(hats8(crash=True), k8(0, 4)),
        bar(hats8()[:4] + ['2 r'], FILL_K, label='Your fill'),
        bar(hats8(crash=True), k8(0, 4)),
        bar(hats8()[:4] + ['2 r'], FILL_K, label='Your fill'),
        bar(hats8(crash=True), k8(0, 4)),
        bar(hats8()[:4] + ['2 r'], FILL_K, label='Your fill')])

lesson(28, 'your-turn', 'Your Turn', 3, 'Rock', 80,
       ['Improvising sixteenth-note fills', 'Two-beat and one-bar fills', 'Counting through a bar of rests'],
       "Make up your own sixteenth-note fills. Bar 2 is an example: two beats on the snare, then down the toms. "
       "Bar 4 leaves you beats 3 and 4, and bars 6 and 8 leave you the whole bar, with only the kick on every beat. "
       "Count \"1 e and a\" through each gap, play a new fill every time, and land on the crash.",
       [bar(hats8(crash=True), k8(0, 4, 5), dynamic='mf'),
        bar(seq('16', 's', 'RLRLRLRL') + seq('16', 't1', 'RL') + seq('16', 't2', 'RL') + seq('16', 't3', 'RLRL'), FILL_K, label='Example fill'),
        bar(hats8(crash=True), k8(0, 4, 5)),
        bar(hats8()[:4] + ['2 r'], FILL_K, label='Your fill'),
        bar(hats8(crash=True), k8(0, 4, 5)),
        {'feet': FILL_K, 'label': 'Your fill'},
        bar(hats8(crash=True), k8(0, 4, 5)),
        {'feet': FILL_K, 'label': 'Your fill'}])


def ftap(a, b, ra='R'):
    """One beat of flam taps in sixteenths: flam and tap with one hand on drum a, then the other hand on b."""
    la = 'L' if ra == 'R' else 'R'
    return [f'16 {a}>:fl {ra}', f'16 {a} {ra}', f'16 {b}>:fl {la}', f'16 {b} {la}']


lesson(29, 'flam-taps', 'Flam Taps', 3, 'Rudiment', 70,
       ['Flam tap', 'Flam and tap with the same hand', 'Flam taps around the kit'],
       "The flam tap: a flam, then a quiet tap with the same hand, then the same from the other hand. Sticking: (l)R R, (r)L L. "
       "The tap is a low rebound off the accented flam, so the hand that just played the main note stays near the drum. "
       "Eighth notes first, then sixteenths. Bar 3 moves each beat to a new drum, and bar 4 uses them as a two-beat fill.",
       [bar(['8 s>:fl R', '8 s R', '8 s>:fl L', '8 s L'] * 2, PULSE, dynamic='mf', label='Eighths'),
        bar(ftap('s', 's') * 4, PULSE, label='Sixteenths'),
        bar(ftap('s', 's') + ftap('t1', 't1') + ftap('t2', 't2') + ftap('t3', 't3'), PULSE, label='Around the kit'),
        bar(hats8()[:4] + ftap('t1', 't2') + ftap('t3', 't3'), PULSE, label='Fill')])

lesson(30, 'drag-taps', 'Drag Taps', 3, 'Rudiment', 72,
       ['Single drag tap', 'Two grace notes, then a tap', 'Drag taps on the toms'],
       "The single drag tap: an accented drag, then a tap from the other hand. Sticking: (ll)R L, (rr)L R. "
       "The two grace notes are a quick, quiet double just before the main stroke; the tap after it stays low. "
       "Bars 1 and 2 are on the snare. Bar 3 puts the drags on the toms, and bar 4 is a two-beat fill.",
       [bar(['8 s>:dr R', '8 s L', '8 s>:dr L', '8 s R'] * 2, PULSE, dynamic='mf', label='Snare'),
        bar(['8 s>:dr R', '8 s L', '8 s>:dr L', '8 s R'] * 2, PULSE),
        bar(['8 t1>:dr R', '8 s L', '8 t3>:dr L', '8 s R'] * 2, PULSE, label='On the toms'),
        bar(hats8()[:4] + ['8 s>:dr R', '8 s L', '8 t3>:dr L', '8 t3 R'], PULSE, label='Fill')])

lesson(31, 'five-stroke', 'Five-Stroke Roll', 3, 'Rudiment', 72,
       ['Five-stroke roll', 'Two doubles and an accent', 'A roll into the backbeat'],
       "The five-stroke roll: two doubles and an accented single, R R L L R. Here the doubles are sixteenths on one beat and the accent lands on the next. "
       "The next roll starts with the other hand. Bar 2 puts the accents on the toms. In bar 3 the roll leads into the backbeat on 4, "
       "and in bar 4 it ends the groove on a crash with the kick.",
       [bar(seq('16', 's', 'RRLL') + ['4 s> R'] + seq('16', 's', 'LLRR') + ['4 s> L'], PULSE, dynamic='mf', label='Snare'),
        bar(seq('16', 's', 'RRLL') + ['4 t3> R'] + seq('16', 's', 'LLRR') + ['4 t1> L'], PULSE, label='Accents on toms'),
        bar(hats8(crash=True)[:4] + seq('16', 's', 'RRLL') + ['4 s> R'], k8(0, 4), label='Into the backbeat'),
        bar(hats8()[:4] + seq('16', 's', 'RRLL') + ['4 cr> R'], ['4 k', '4 r', '4 k', '4 k'], label='Ending')])

lesson(32, 'buzz-roll', 'Buzz Roll', 3, 'Rudiment', 66,
       ['Buzz strokes', 'Closed (buzz) roll', 'Pressing the stick into the head'],
       "A buzz stroke presses the stick into the head so it bounces several times, a short \"bzzz\" instead of one note; it is written with a z on the stem. "
       "Bar 1 is one buzz per beat. Bar 2 is eighths. In bars 3 and 4 the buzzes are sixteenths, close enough to join into a smooth closed roll, "
       "which ends on an accented note. Keep the grip relaxed and the pressure even.",
       [bar(['4 s:z R', '4 s:z L', '4 s:z R', '4 s:z L'], PULSE, dynamic='mp', label='One buzz a beat'),
        bar(['8 s:z R', '8 s:z L'] * 4, PULSE, label='Eighths'),
        bar(['16 s:z R', '16 s:z L'] * 6 + ['4 s> R'], PULSE, label='Closed roll'),
        bar(['16 s:z R', '16 s:z L'] * 6 + ['4 s> R'], PULSE, hairpins=[{'type': '<', 'from': 0, 'to': 12}])])

SIX = ['8 hh', '8 hh' + OFF, '8 hh' + OFF, '8 hh s', '8 hh' + OFF, '8 hh' + OFF]
lesson(33, 'six-eight', 'Six-Eight', 3, 'Rock Ballad', 60,
       ['6/8 time', 'Two beats of three', 'Backbeat on 4'],
       "A 6/8 bar has six eighth notes in two groups of three, so it is felt in two big beats. Count \"1 and a, 2 and a\", "
       "or all six: \"1 2 3 4 5 6\". The kick starts the bar and the snare marks the second big beat, eighth note 4. "
       "Bar 2 adds a kick on 6 and bar 3 one on 3. Bar 4 fills the second half.",
       [bar(['8 cr'] + SIX[1:], ['4. k', '4. r'], dynamic='mf'),
        bar(SIX, ['4. k', '4 r', '8 k']),
        bar(SIX, ['4 k', '8 k', '4. r']),
        bar(SIX[:3] + ['8 s> R', '8 t1 L', '8 t3 R'], ['4. k', '4. r'], label='Fill')],
       ts='6/8', tempo_unit='q.')

FA_R, FA_L = T('s>:fl R', 's L', 's R'), T('s>:fl L', 's R', 's L')
lesson(34, 'flam-accents', 'Flam Accents', 4, 'Rudiment', 66,
       ['Flam accent', 'Flams in triplets', 'A flam accent fill in a shuffle'],
       "The flam accent: a flam and two taps in a triplet, (l)R L R, (r)L R L. The flam lands on the beat and the lead swaps every beat, "
       "as with any triplet in alternating sticking. Bars 1 and 2 are on the snare, bar 3 puts each flam on a tom, "
       "and bar 4 uses two beats of flam accents as a fill in a shuffle.",
       [bar([FA_R, FA_L] * 2, PULSE, dynamic='mf', label='Snare'),
        bar([FA_R, FA_L] * 2, PULSE),
        bar([T('t3>:fl R', 's L', 's R'), T('t1>:fl L', 's R', 's L')] * 2, PULSE, label='Flams on toms'),
        bar([SH, SHS, FA_R, T('t3>:fl L', 't3 R', 't3 L')], K13, label='Fill')])


def dump(obj):
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    # keep short arrays of strings on one line, like the hand-written patterns
    return re.sub(r'\[\n\s+((?:"[^"\n]*",?\s*)+)\n\s+\]', lambda m: '[' + re.sub(r'\s*\n\s*', ' ', m.group(1)) + ']', s) + '\n'


if __name__ == '__main__':
    for name, data in P:
        with open(os.path.join(ROOT, 'patterns', name), 'w', encoding='utf-8') as f:
            f.write(dump(data))
    print(f'wrote {len(P)} lessons')
