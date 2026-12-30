#!/usr/bin/env python3.13
"""Full 給你一瓶魔法藥水 (告五人) score, transcribed from the video's scrolling score.

Source: https://www.youtube.com/watch?v=9_olEq_0FLA (99 BPM, steady). Bar 1 starts at
5.59 s; the video's repeats are written out, so our bars are the bars as played (106).
Writes patterns/s67h-gei-ni-yi-ping-mo-fa-yao-shui-full.json; then run
tools/gei-ni-yi-ping-mo-fa-yao-shui-lessons.py for the lessons.

Reading of the video's notation: F space = kick, A space = floor tom, C space = snare,
D line = mid tom, E space = high tom, x above the staff = hi-hat (o over it = open),
x on a ledger line = crash.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

def bar(hands, feet='k k k k', **kw):
    """Space-separated tokens; '+' joins hits, '@8' sets the length (hands default 16th,
    feet default quarter), '3(a b c)' is a sixteenth-note triplet."""
    def parse(s, unit):
        out, toks = [], s.replace('3(', '3( ').replace(')', ' )').split()
        i = 0
        while i < len(toks):
            if toks[i] == '3(':
                j = toks.index(')', i)
                out.append({'tuplet': '3:2', 'notes': [one(t, '16') for t in toks[i + 1:j]]})
                i = j + 1
                continue
            out.append(one(toks[i], unit)); i += 1
        return out
    def one(t, unit):
        code, _, d = t.partition('@')
        return f"{d or unit} {code.replace('+', ' ')}"
    return dict(hands=parse(hands, '16'), feet=parse(feet, '4'), **kw)

def G(start='', snare3and=False, open8=(), open16=(), beats34=None):
    """Sixteenth hi-hats, snare on 2 and 4, kick on every beat."""
    slots = ['hh'] * 16
    slots[4] = slots[12] = 'hh+s'
    if snare3and:
        slots[10] = 'hh+s'; slots[15] = 'ho'
    for i in open16:
        slots[i] = 'ho'
    for i in open8:
        slots[i], slots[i + 1] = 'ho@8', None
    if start == 'cr4':
        slots[0:4] = ['cr@4', None, None, None]
    elif start == 'cr8':
        slots[0:2] = ['cr@8', None]
    toks = [s for s in slots if s]
    if beats34:
        toks = [s for s in slots[:8] if s] + beats34.split()
    return bar(' '.join(toks))

Gcr = lambda **kw: G('cr4', **kw)
Gc8 = lambda **kw: G('cr8', **kw)
Vo = lambda: G(snare3and=True)
Go = lambda **kw: G(open16=(15,), **kw)

TOMS_A = bar('t3@8 t3@8 s+t3@8 t3@8 t3 s t3@8 s+t3@8 t3 t3')              # floor-tom groove
TOMS_B = bar('t3 t3 t3@8 s+t3@8 t3@8 t3 s t3@8 cr+s@8 t3@8', 'k k k r@8 k@8')
TOMS_C = bar('t3@8 t3@8 s+t3@8 t3 t3 t3 s t3@8 s+t3@8 t3 t3')
STABS = bar('t3@8 t3@8 s+t3@8 t3@8 s+t3@4 s+t3@4')
END = bar('r@4 s@4 r@4 s:fl@8 cr@8', 'k r r k@8 k@8')
REST = bar('r@1', 'r@1')
KICKS = bar('r@1')

SECTIONS = [
    ('Intro', [
        bar('r@4 s@4 r@4 s@4', 'k r r@16 k@16 k@8 r'),
        bar('r@4 s@4 r s r@8 s:z+t1@4', 'k r r@8 k@8 r'),
        bar('cr@4 hh+s hh hh hh hh hh hh hh hh+s hh hh hh', 'k k k k'),
        G(), G(),
        G(beats34='hh hh hh+s@8 s@8 t1 t2'),
        Gcr(), G(), G(), Vo()]),
    ('Verse', [
        Gcr(), G(), G(), Vo(), G(), G(),
        bar('hh hh hh hh hh+s hh hh hh hh hh hh hh s s s s'),
        TOMS_A, TOMS_B,
        Gcr(), G(), G(), Vo(), G(), G(), G(), STABS]),
    ('Chorus', [
        Gcr(), G(), G(), Vo(), G(), G(), G(),
        G(beats34='hh s t1 s s t1 t3 t3'),
        END, bar('r@2 r@4 s+t3@4', 'r@1')]),
    ('Interlude', [
        Gcr(), G(), G(),
        bar('hh hh hh s s s t1 t1 s s s s s t1 t3 t3'),
        G(), Go(), Go(),
        bar('hh s t1 t1 s:fl s s s s t1 3(t3 t3 t3) s t3 s t1', 'k k k r')]),
    ('Verse 2', [
        Gc8(), G(), G(), G(open16=(5,)), G(), G(), G(), STABS]),
    ('Chorus 2', [
        Gcr(), G(), G(),
        G(beats34='hh s hh s s@8 t1 t3'),
        *[Gc8(), G(), G(), G(beats34='hh s hh s s s s s')] * 2,
        Gc8(), G(), G(),
        G(beats34='s t1 s s s t1 t3@8'),
        END, REST]),
    ('Bridge', [
        KICKS, KICKS, KICKS, KICKS, TOMS_C, TOMS_C, TOMS_C,
        bar(' '.join(['s'] * 16), hairpins=[{'type': '<', 'from': 0, 'to': 15, 'voice': 'hands'}])]),
    ('Build', [
        Gc8(open8=(10,)), G(), G(),
        bar('hh hh ho@8 hh+s hh ho@8 hh s ho s s t1 t2 t3'),
        Gcr(), G(open8=(10,)), G(),
        bar('hh hh hh hh hh+s hh ho@8 s+t3@4 s+t3@4')]),
    ('Last chorus', [
        Gcr(), G(open8=(10,), open16=(15,)), Go(),
        bar('t3 s t1 t3 s t2 s t2 s t3 t3 t1 t1 t2 t3 s', 'r@1'),
        Gcr(open16=(15,)), G(), Go(),
        G(beats34='t1 s s s s+t3 s s s'),
        Gc8(), G(), Go(),
        bar('t3 s t1 t3 s t3 s s:fl s s s t3 t3 t3 t3 s', 'r@1'),
        Gcr(), G(open8=(10,)),
        G(beats34='t1 s s s s+t3 s s s'),
        bar('hh hh s s s s s t1 s s t1 t1 s t1 t3@8'),
        END]),
    ('End', [REST, REST]),
]

measures = []
for label, bars in SECTIONS:
    for i, b in enumerate(bars):
        b = json.loads(json.dumps(b))
        if i == 0:
            b['label'] = label
        measures.append(b)
measures[0]['dynamic'] = 'mf'
assert len(measures) == 106, len(measures)
starts, n = {}, 1
for label, bars in SECTIONS:
    starts[label] = n; n += len(bars)

BPM = 99
BAR = 240 / BPM
START = 5.59
t = lambda label: round(START + (starts[label] - 1) * BAR)

score = {
    'format': 1,
    'id': 'gei-ni-yi-ping-mo-fa-yao-shui-full',
    'title': '給你一瓶魔法藥水 · Full Score',
    'difficulty': 3,
    'style': 'Mandopop',
    'description': ("The whole of 給你一瓶魔法藥水: a sixteenth-note hi-hat groove with the kick on every beat, "
                    "floor-tom grooves at the end of the verses, short snare-and-tom fills, a quiet bridge of kick "
                    "and floor tom, and a last chorus with a fill every four bars. Practise the 給你一瓶魔法藥水 "
                    "lessons before this one."),
    'focus': ['Whole-song form', 'Kick on every beat', 'Floor-tom grooves'],
    'tempo': {'bpm': BPM, 'unit': 'q'},
    'timeSignature': '4/4',
    'song': {
        'title': '給你一瓶魔法藥水', 'artist': '告五人', 'part': 'Full song',
        'video': 'https://www.youtube.com/watch?v=9_olEq_0FLA',
        'map': [
            {'t': t('Intro'), 'section': 'Intro', 'play': 'Snare and kick hits, then the sixteenth hi-hat groove'},
            {'t': t('Verse'), 'section': 'Verse', 'play': 'Groove with an open hi-hat every fourth bar; floor-tom groove (bars 18–19, 27)'},
            {'t': t('Chorus'), 'section': 'Chorus', 'play': 'Groove, snare-tom fill (bar 35), stop'},
            {'t': t('Interlude'), 'section': 'Interlude', 'play': 'Snare and tom fills (bars 41, 45)'},
            {'t': t('Verse 2'), 'section': 'Verse 2', 'play': 'Groove, then snare + floor-tom stabs'},
            {'t': t('Chorus 2'), 'section': 'Chorus 2', 'play': 'Groove with a snare fill every fourth bar; stop'},
            {'t': t('Bridge'), 'section': 'Bridge', 'play': 'Kick quarters, floor-tom groove, snare build'},
            {'t': t('Build'), 'section': 'Build', 'play': 'Open hi-hats, tom fill (bar 83)'},
            {'t': t('Last chorus'), 'section': 'Last chorus', 'play': 'Groove with a fill every fourth bar'},
            {'t': t('End'), 'section': 'End', 'play': 'Rest'},
        ],
        'sync': {'start': START, 'bpm': BPM, 'hideVideo': True},
    },
    'measures': measures,
}
out = ROOT / 'patterns' / 's67h-gei-ni-yi-ping-mo-fa-yao-shui-full.json'
out.write_text(json.dumps(score, indent=1, ensure_ascii=False) + '\n')
print(f'{out.name}: {len(measures)} bars', starts)
