#!/usr/bin/env python3.13
"""Each song's own colour, picked from its album cover: replaces the gold while the song is practised.

    python3.13 tools/song-colors.py            fill in songs that have a cover but no "color" yet
    python3.13 tools/song-colors.py "Yellow" "#f0a030"    set one by hand from its cover (still made readable)

Writes "color": ["<dark theme>", "<light theme>"] beside the cover in data/catalog.json. Both are checked:
4.5:1 as text on the page and on the tinted bar, and as the button under its label. A cover without a
colour of its own (black and white) gets none and stays gold, like a song without a cover. macOS only (sips).
"""
import json, math, os, re, struct, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, 'data', 'catalog.json')
TINT = 0.14  # the header's share of the colour (css/app.css, "A song's own colour")


def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def lin(c): return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def gam(c): return 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
def lum(c): return sum(w * lin(v) for w, v in zip((.2126, .7152, .0722), c))
def mix(a, b, t): return tuple(x * t + y * (1 - t) for x, y in zip(a, b))
def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def oklch(c):
    r, g, b = map(lin, c)
    l, m, s = (v ** (1 / 3) for v in (.4122215 * r + .5363325 * g + .0514460 * b, .2119035 * r + .6806995 * g + .1073970 * b, .0883025 * r + .2817188 * g + .6299787 * b))
    L, A, B = .2104543 * l + .7936178 * m - .0040720 * s, 1.9779985 * l - 2.4285922 * m + .4505937 * s, .0259040 * l + .7827718 * m - .8086758 * s
    return L, math.hypot(A, B), math.atan2(B, A)


def from_oklch(L, C, h):
    """The colour, with its chroma lowered until a screen can show it."""
    while True:
        A, B = C * math.cos(h), C * math.sin(h)
        l, m, s = ((L + x * A + y * B) ** 3 for x, y in ((.3963378, .2158038), (-.1055613, -.0638542), (-.0894842, -1.2914855)))
        c = (4.0767417 * l - 3.3077116 * m + .2309699 * s, -1.2684380 * l + 2.6097574 * m - .3413194 * s, -.0041961 * l - .7034186 * m + 1.7076147 * s)
        if C <= 0 or all(-.0005 <= v <= 1.0005 for v in c): return tuple(gam(min(1, max(0, v))) for v in c)
        C -= .004


def pixels(path):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'c.bmp')
        subprocess.run(['sips', '-s', 'format', 'bmp', '-z', '64', '64', path, '--out', out], check=True, capture_output=True)
        d = open(out, 'rb').read()
    start, w, h, bits = struct.unpack('<I', d[10:14])[0], *struct.unpack('<ii', d[18:26]), struct.unpack('<H', d[28:30])[0]
    n, row = bits // 8, (w * bits // 8 + 3) // 4 * 4
    for y in range(abs(h)):
        for x in range(w):
            i = start + y * row + x * n
            yield d[i + 2] / 255, d[i + 1] / 255, d[i] / 255


def main_color(path):
    """The hue that carries the cover: its colourful pixels, the stronger the more they count."""
    bins = [[0, 0, 0, 0] for _ in range(24)]
    total = 0
    for p in pixels(path):
        L, C, h = oklch(p)
        total += 1
        if C < .055 or L < .2: continue
        b = bins[int((h % math.tau) / math.tau * 24) % 24]
        w = C ** 1.5
        b[0] += w; b[1] += w * C; b[2] += w * math.cos(h); b[3] += w * math.sin(h)
    score = [bins[i][0] + .6 * (bins[i - 1][0] + bins[(i + 1) % 24][0]) for i in range(24)]
    i = score.index(max(score))
    if score[i] / total < .0022: return None
    near = [bins[i - 1], bins[i], bins[(i + 1) % 24]]
    return sum(b[1] for b in near) / sum(b[0] for b in near), math.atan2(sum(b[3] for b in near), sum(b[2] for b in near))


def readable(C, h):
    """[dark theme, light theme] for a hue: clear and flat, never below 4.5:1."""
    C = min(.19, max(.15, C))
    out = []
    for base, ink, L, step in (((10 / 255,) * 3, (10 / 255,) * 3, .66, .005), ((1, 1, 1), (1, 1, 1), .58, -.005)):
        while True:
            c = from_oklch(L, C, h)
            grounds = [base, mix(c, base, TINT), mix(c, mix(c, base, TINT), TINT)] + ([] if step > 0 else [rgb('#f6f0e2')])
            if contrast(c, ink) >= 4.5 and all(contrast(c, g) >= 4.5 for g in grounds): break
            L += step
        out.append('#' + ''.join(f'{round(v * 255):02x}' for v in c))
    return out


def for_cover(cover):
    m = main_color(os.path.join(ROOT, cover))
    return readable(*m) if m else None


def main():
    text = open(CATALOG, encoding='utf-8').read()
    songs = json.loads(text)['songs']
    if len(sys.argv) == 3: todo = {sys.argv[1]: readable(*oklch(rgb(sys.argv[2]))[1:])}; songs[sys.argv[1]]
    else: todo = {t: for_cover(s['cover']) for t, s in songs.items() if s.get('cover') and 'color' not in s}
    for title, color in todo.items():
        entry = {k: v for k, v in songs[title].items() if k != 'color'}
        if color: entry['color'] = color
        body = json.dumps(entry, ensure_ascii=False)
        line = re.compile(r'^(    ' + re.escape(json.dumps(title, ensure_ascii=False)) + r': )\{[^\n]*?\}(,?)$', re.M)
        text, n = line.subn(lambda m: m.group(1) + '{ ' + body[1:-1] + ' }' + m.group(2), text)
        assert n == 1, title
        print(f'{title}: {" ".join(color) if color else "no colour of its own, stays gold"}')
    json.loads(text)
    open(CATALOG, 'w', encoding='utf-8').write(text)


if __name__ == '__main__':
    main()
