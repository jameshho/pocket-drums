#!/usr/bin/env python3.13
"""Fit a song's `sync` from downbeats timed from the video's score cursor.

    python3.13 tools/fit-sync.py DOWNBEATS --first VIDEO_BAR [--from BAR] [--to BAR] [--every N]

DOWNBEATS is a JSON file (or `-` for stdin, or the JSON text itself) holding
[[video bar, seconds], ...], or an object with a "downbeats" list, as
`sc.timeDownbeats()` in tools/score-capture.js returns it. --first is the video
bar that is our bar 1. --from/--to keep only those video bars (e.g. leave out a
count-in, or bars after the drums stop).

Prints the least-squares straight line as `start` (video time of our bar 1) and
`bpm` (4/4: 4 beats a bar; pass --beats for other meters), the max and RMS
residuals, the bars that are furthest off, and, if the max residual is over
0.15 s (a drifting recording), a `points` list (one downbeat every N bars, our
bar numbers) to paste into the song script, as tools/zombie.py does.
"""
import argparse, json, math, os, sys


def load(arg):
    if arg == '-':
        text = sys.stdin.read()
    elif os.path.exists(arg):
        text = open(arg).read()
    else:
        text = arg
    data = json.loads(text)
    if isinstance(data, dict):
        data = data['downbeats']
    if isinstance(data, str):
        data = json.loads(data)
    return [(int(b), float(t)) for b, t in data]


def fit(pairs, first):
    xs = [b - first for b, _ in pairs]
    ys = [t for _, t in pairs]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - a * mx, a  # time of our bar 1, seconds per bar


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('downbeats')
    ap.add_argument('--first', type=int, required=True, help='video bar of our bar 1')
    ap.add_argument('--from', dest='lo', type=int, help='first video bar to use')
    ap.add_argument('--to', dest='hi', type=int, help='last video bar to use')
    ap.add_argument('--every', type=int, default=4, help='bars between points (4-8)')
    ap.add_argument('--beats', type=float, default=4, help='beats per bar (quarter notes)')
    ap.add_argument('--limit', type=float, default=0.15, help='max residual before points are needed')
    o = ap.parse_args()

    pairs = sorted(load(o.downbeats))
    pairs = [(b, t) for b, t in pairs if (o.lo is None or b >= o.lo) and (o.hi is None or b <= o.hi)]
    if len(pairs) < 2:
        sys.exit('need at least two downbeats')
    start, bar = fit(pairs, o.first)
    res = [(b, t - (start + (b - o.first) * bar)) for b, t in pairs]
    worst = max(abs(r) for _, r in res)
    rms = math.sqrt(sum(r * r for _, r in res) / len(res))
    bpm = 60 * o.beats / bar
    shift = o.first - 1
    print(f'{len(pairs)} downbeats, video bars {pairs[0][0]}-{pairs[-1][0]}; our bar = video bar {"-" if shift >= 0 else "+"} {abs(shift)}')
    print(f"start {start:.2f}  bpm {bpm:.2f}   ->  'sync': {{'start': {start:.2f}, 'bpm': {bpm:.2f}}}")
    print(f'residuals: max {worst:.3f} s, rms {rms:.3f} s')
    off = sorted(res, key=lambda r: -abs(r[1]))[:5]
    print('furthest off (video bar, s): ' + ', '.join(f'{b} {r:+.3f}' for b, r in off))

    # bar lengths far from the fit usually mean a missed or doubled bar in the timing
    for (b0, t0), (b1, t1) in zip(pairs, pairs[1:]):
        per = (t1 - t0) / (b1 - b0)
        if abs(per - bar) > 0.25 * bar:
            print(f'check video bars {b0}-{b1}: {per:.3f} s a bar, fit {bar:.3f}')

    if worst > o.limit:
        pts, last = [], None
        for b, t in pairs:
            if last is None or b - last >= o.every or (b, t) == pairs[-1]:
                pts.append([b - o.first + 1, round(t, 3)])
                last = b
        print(f'max residual over {o.limit} s: add points (our bar, s), one every {o.every}+ bars:')
        print(f"'points': {json.dumps(pts)}")


if __name__ == '__main__':
    main()
