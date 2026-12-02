#!/usr/bin/env python3
"""Adds a transcribed song to the app in one step.

A song session leaves its scripts and five pattern files (four lessons a–d and
the full score e, e.g. `patterns/s27a…s27e-zombie-*.json`) plus a short info
file, `tools/songs/<slug>.json`:

    {
      "unit": "songs-2",                 // Repertoire unit in patterns/index.json
      "genre": "Rock",                   // data/catalog.json songs genre
      "lessons": "intro & crash pushes, cross-stick verse, riff, last chorus",
      "level": "—",                      // the video's level, if it shows one
      "groove": "8th hi-hat, kick 1 & 3 …",   // research-doc "Main groove"
      "hardest": "Full score (104 bars) and four lessons: …"  // "Hardest part"
    }

Then:

    python3 tools/add-song.py zombie            # or several slugs at once
    python3 tools/add-song.py zombie --dry-run  # show what would change

It (re)places the song in `patterns/index.json` (lessons, then the full score,
at the end of the unit), sets the genre in `data/catalog.json`, adds or
replaces its rows in the README song table and the research doc's findings
table, adds it to both docs' Repertoire lists, updates the README's lesson
count, then runs the validator, rebuilds `sw.js` and checks every song
against the shared rules. Running it again for the same song changes nothing.
Chapter intros name their songs in prose, so it prints the unit's intro for
you to update by hand.
"""
import argparse, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)


def read(path):
    with open(P(path), encoding='utf-8') as f:
        return f.read()


def song_files(slug):
    full = glob.glob(P('patterns', f's[0-9][0-9][a-f]-{slug}-full.json'))
    if len(full) != 1:
        sys.exit(f'{slug}: expected one patterns/sNN?-{slug}-full.json, found {len(full)}')
    full = os.path.basename(full[0])
    prefix = re.match(r's\d+', full).group(0)
    lessons = sorted(os.path.basename(f) for f in glob.glob(P('patterns', f'{prefix}[a-f]-{slug}-*.json')))
    lessons = [f for f in lessons if f != full]
    return prefix, lessons, full


def place_in_index(text, unit, files):
    idx = json.loads(text)
    chapters = {c['id']: c for c in idx['chapters']}
    if unit not in chapters:
        sys.exit(f'unknown unit {unit!r}; units: {", ".join(chapters)}')
    pats = chapters[unit]['patterns']
    placed = all(f in pats for f in files) and \
        pats[pats.index(files[0]):pats.index(files[0]) + len(files)] == files
    if not placed:  # already in place: leave its position alone
        for c in idx['chapters']:
            c['patterns'] = [f for f in c['patterns'] if f not in files]
        chapters[unit]['patterns'] += files
    return json.dumps(idx, indent=2, ensure_ascii=False) + '\n', chapters[unit]


def set_genre(text, title, genre):
    entry = f'    {json.dumps(title, ensure_ascii=False)}: {{ "genre": {json.dumps(genre)} }}'
    line = re.compile(r'^    ' + re.escape(json.dumps(title, ensure_ascii=False)) + r': \{[^\n]*?\}(,?)$', re.M)
    m = line.search(text)
    if m:
        return text[:m.start()] + entry + m.group(1) + text[m.end():]
    songs = text.index('"songs": {')
    close = text.index('\n  }', songs)
    return text[:close] + ',\n' + entry + text[close:]


def upsert_row(text, key_re, row, after_header):
    """Replace the table row matching key_re, or add it at the end of the table under after_header."""
    m = re.search(key_re, text, re.M)
    if m:
        return text[:m.start()] + row + text[m.end():]
    start = text.index(after_header)
    end = start
    for line in text[start:].split('\n'):
        if not line.startswith('|'):
            break
        end += len(line) + 1
    return text[:end] + row + '\n' + text[end:]


def add_to_list_row(text, row_re, title):
    """Append title to the comma list in the last cell of the matching table row."""
    m = re.search(row_re, text, re.M)
    if not m:
        print(f'  ! no row matching {row_re!r}; add {title} by hand')
        return text
    line = m.group(0)
    cells = line.rstrip('|').rstrip().split('|')
    names = [n.strip() for n in cells[-1].split(',') if n.strip()]
    if title in names:
        return text
    cells[-1] = ' ' + ', '.join(names + [title]) + ' '
    return text[:m.start()] + '|'.join(cells) + '|' + text[m.end():]


def check_songs():
    """The shared rules every song follows; returns a list of problems."""
    idx = json.loads(read('patterns/index.json'))
    order = [f for c in idx['chapters'] for f in c['patterns']]
    cat = json.loads(read('data/catalog.json'))
    problems = []
    for path in sorted(glob.glob(P('patterns', 's*-full.json'))):
        fn = os.path.basename(path)
        p = json.loads(read(f'patterns/{fn}'))
        s, sy = p.get('song', {}), p.get('song', {}).get('sync', {})
        bad = []
        if not p['title'].endswith(' · Full Score'): bad.append('title should end " · Full Score"')
        if not p['id'].endswith('-full'): bad.append('id should end "-full"')
        if sy.get('hideVideo') is not True: bad.append('sync.hideVideo should be true')
        if not s.get('map'): bad.append('no song.map')
        if s.get('title') not in cat['songs']: bad.append('no genre in data/catalog.json')
        if fn not in order:
            bad.append('not in patterns/index.json')
        else:
            prefix = re.match(r's\d+', fn).group(0)
            lessons = [x for x in order if re.match(prefix + r'[a-f]-', x) and x != fn]
            if len(lessons) < 4: bad.append(f'{len(lessons)} lessons listed, expected at least 4')
            if any(order.index(x) > order.index(fn) for x in lessons): bad.append('a lesson comes after the full score')
            for x in lessons:
                l = json.loads(read(f'patterns/{x}'))
                if l.get('song', {}).get('video') != s.get('video'): bad.append(f'{x}: different video')
                if len(l['measures']) != 4 and l.get('song', {}).get('part') and x[len(prefix)] in 'abcd':
                    bad.append(f'{x}: {len(l["measures"])} bars, expected 4')
                if x[len(prefix)] in 'abcd' and not all(re.search(r'\(bar \d+\)$', m.get('label', '')) for m in l['measures']):
                    bad.append(f'{x}: bar labels should end "(bar N)"')
        problems += [f'{fn}: {b}' for b in bad]
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('slugs', nargs='+')
    ap.add_argument('--dry-run', action='store_true', help='print what would change and write nothing')
    args = ap.parse_args()

    files = {k: read(k) for k in ('patterns/index.json', 'data/catalog.json', 'README.md', 'docs/song-research.md')}
    intros = {}
    for slug in args.slugs:
        info_path = f'tools/songs/{slug}.json'
        if not os.path.exists(P(info_path)):
            sys.exit(f'{slug}: missing {info_path} (see the top of this script)')
        info = json.loads(read(info_path))
        prefix, lessons, full = song_files(slug)
        score = json.loads(read(f'patterns/{full}'))
        song, title = score['song'], score['song']['title']
        print(f'{title} ({prefix}): {len(lessons)} lessons + {full} → {info["unit"]}, {info["genre"]}')

        files['patterns/index.json'], chapter = place_in_index(files['patterns/index.json'], info['unit'], lessons + [full])
        intros[info['unit']] = chapter
        files['data/catalog.json'] = set_genre(files['data/catalog.json'], title, info['genre'])

        unit_name = chapter['title'].split(' · ')[0]
        bars = len(score['measures'])
        files['README.md'] = upsert_row(files['README.md'], r'^\| ' + re.escape(title) + r' \| \d+ bars \|.*$',
                                        f'| {title} | {bars} bars | {info["lessons"]} |', '| Song | Full score | Lessons |')
        files['README.md'] = add_to_list_row(files['README.md'], r'^\| \| \d+ ' + re.escape(unit_name) + r' \|.*$', title)

        vid = re.search(r'v=([\w-]{11})', song['video']).group(1)
        tempo = score['tempo']['bpm']
        extra = f' {info["video_extra"]}' if info.get('video_extra') else ''  # e.g. a tutorial link
        row = (f'| {title} – {song["artist"]} | [{vid}]({song["video"]}){extra} | {info.get("level", "—")} | '
               f'{info.get("tempo", tempo)} | {info["groove"]} | {info["hardest"]} |')
        files['docs/song-research.md'] = upsert_row(files['docs/song-research.md'], r'^\| ' + re.escape(title) + r' – .*$',
                                                    row, '| Song | Video | Level | Tempo |')
        files['docs/song-research.md'] = add_to_list_row(files['docs/song-research.md'],
                                                         r'^\| ' + re.escape(unit_name) + r' \(`' + re.escape(info['unit']) + r'`\) \|.*$', title)

    count = sum(len(c['patterns']) for c in json.loads(files['patterns/index.json'])['chapters'])
    files['README.md'] = re.sub(r'((?:It has|reference book:) )\d+(\s)', rf'\g<1>{count}\2', files['README.md'], count=1)

    changed = [k for k, v in files.items() if v != read(k)]
    print('changes:', ', '.join(changed) or 'none', f'({count} lessons)')
    if args.dry_run:
        return
    for k in changed:
        with open(P(k), 'w', encoding='utf-8') as f:
            f.write(files[k])

    ok = subprocess.run(['node', 'tools/validate-patterns.mjs'], cwd=ROOT, capture_output=True, text=True)
    fails = [l for l in ok.stdout.splitlines() if l.startswith('✗')]
    print('validator:', 'passed' if ok.returncode == 0 else 'FAILED\n  ' + '\n  '.join(fails))
    sw = subprocess.run(['node', 'tools/build-sw.mjs'], cwd=ROOT, capture_output=True, text=True)
    print(sw.stdout.strip().splitlines()[-1] if sw.stdout.strip() else sw.stderr.strip())
    problems = check_songs()
    print('song rules:', 'all songs pass' if not problems else 'problems:\n  ' + '\n  '.join(problems))
    for unit, c in intros.items():
        print(f'\nUpdate the intro of {unit} ("{c["title"]}") by hand if it names its songs:\n  {c.get("intro", "")}')
    if ok.returncode or problems:
        sys.exit(1)


if __name__ == '__main__':
    main()
