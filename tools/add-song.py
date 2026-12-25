#!/usr/bin/env python3
"""Adds a transcribed song to the app in one step.

A song session leaves its scripts and pattern files (lessons of four bars in a
row from the score, as many as the song needs, then the full score on the last letter, e.g.
`patterns/s27a…s27e-zombie-*.json`) plus a short info
file, `tools/songs/<slug>.json`:

    {
      "chapter": "styles",               // id of the chapter in patterns/index.json the song closes
      "genre": "Rock",                   // data/catalog.json songs genre
      "lessons": "intro & crash pushes, cross-stick verse, riff, last chorus",
      "level": "—",                      // the video's level, if it shows one
      "groove": "8th hi-hat, kick 1 & 3 …",   // research-doc "Main groove"
      "hardest": "Full score (104 bars) and four lessons: …"  // "Hardest part"
    }

Then:

    python3 tools/add-song.py zombie            # or several slugs at once
    python3 tools/add-song.py zombie --dry-run  # show what would change

It (re)places the song in `patterns/index.json` as a song section (lessons, then
the full score) at the end of that chapter, sets the genre in `data/catalog.json`, adds or
replaces its rows in the README song table and the research doc's findings
table, updates the README's lesson
count, then runs the validator, rebuilds `sw.js` and checks every song
against the shared rules. Running it again for the same song changes nothing.
Chapter intros name their songs in prose, so it prints the chapter's intro for
you to update by hand, and reminds you to write the teaching notes.
"""
import argparse, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)


def read(path):
    with open(P(path), encoding='utf-8') as f:
        return f.read()


def song_files(slug):
    full = glob.glob(P('patterns', f's[0-9][0-9][a-z]-{slug}-full.json'))
    if len(full) != 1:
        sys.exit(f'{slug}: expected one patterns/sNN?-{slug}-full.json, found {len(full)}')
    full = os.path.basename(full[0])
    prefix = re.match(r's\d+', full).group(0)
    # Lessons: sNN<letter>-<slug>-*.json, plus a few older songs' sNN-<slug>-*.json; in song order
    # (by their first bar), so working through them walks through the song.
    found = glob.glob(P('patterns', f'{prefix}[a-z]-{slug}-*.json')) + glob.glob(P('patterns', f'{prefix}-{slug}-*.json'))
    lessons = [os.path.basename(f) for f in found if os.path.basename(f) != full]
    return prefix, sorted(lessons, key=lambda f: (first_bar(f), f)), full


def first_bar(fn):
    m = json.loads(read(f'patterns/{fn}'))['measures'][0]
    n = re.search(r'\(bar (\d+)\)$', m.get('label', ''))
    return int(n.group(1)) if n else 0


def all_files(idx):
    return [f for c in idx['chapters'] for sec in c['sections'] for f in sec['patterns']]


def place_in_index(text, chapter_id, title, files):
    """The song is one section of its chapter: {"song": title, "patterns": lessons + full score}."""
    idx = json.loads(text)
    chapters = {c['id']: c for c in idx['chapters']}
    if chapter_id not in chapters:
        sys.exit(f'unknown chapter {chapter_id!r}; chapters: {", ".join(chapters)}')
    mine = [sec for sec in chapters[chapter_id]['sections'] if sec.get('song') == title]
    if mine and mine[0]['patterns'] == files:  # already in place: leave it alone
        pass
    elif mine:  # lessons changed: update the section where it is
        mine[0]['patterns'] = files
    else:
        for c in idx['chapters']:
            c['sections'] = [sec for sec in c['sections'] if sec.get('song') != title]
            for sec in c['sections']:
                sec['patterns'] = [f for f in sec['patterns'] if f not in files]
        chapters[chapter_id]['sections'].append({'song': title, 'title': title, 'brief': {}, 'note': '', 'patterns': files})
    return json.dumps(idx, indent=2, ensure_ascii=False) + '\n', chapters[chapter_id]


def set_genre(text, title, genre, cover=None):
    """Set the song's catalog line; `cover` is its artwork (covers/<slug>.jpg) when that file exists."""
    art = f', "cover": {json.dumps(cover)}' if cover else ''
    color = json.loads(text)['songs'].get(title, {}).get('color') # tools/song-colors.py picks it: kept
    if color: art += f', "color": {json.dumps(color)}'
    entry = f'    {json.dumps(title, ensure_ascii=False)}: {{ "genre": {json.dumps(genre)}{art} }}'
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


def check_songs():
    """The shared rules every song follows; returns a list of problems."""
    idx = json.loads(read('patterns/index.json'))
    order = all_files(idx)
    cat = json.loads(read('data/catalog.json'))
    problems = []
    for path in sorted(glob.glob(P('patterns', 's*-full.json'))):
        fn = os.path.basename(path)
        p = json.loads(read(f'patterns/{fn}'))
        s, sy = p.get('song', {}), p.get('song', {}).get('sync', {})
        bad = []
        if not p['title'].endswith(' · Full Score'): bad.append('title should end " · Full Score"')
        if not p['id'].endswith('-full'): bad.append('id should end "-full"')
        if not isinstance(sy.get('hideVideo'), bool): bad.append('sync.hideVideo should be true (or false, to show the video behind the score)')
        if not s.get('map'): bad.append('no song.map')
        if s.get('title') not in cat['songs']: bad.append('no genre in data/catalog.json')
        if fn not in order:
            bad.append('not in patterns/index.json')
        else:
            prefix = re.match(r's\d+', fn).group(0)
            lessons = [x for x in order if re.match(prefix + r'[a-z]?-', x) and x != fn]
            info = P('tools', 'songs', re.sub(r'^s\d+[a-z]?-|-full\.json$', '', fn) + '.json')
            version = os.path.exists(info) and json.loads(read(info)).get('version_of')  # another recording of a song: its lessons serve both
            if not lessons and not version: bad.append('no lessons listed')
            if any(order.index(x) > order.index(fn) for x in lessons): bad.append('a lesson comes after the full score')
            if [x for x in order if x in lessons] != sorted(lessons, key=lambda x: (first_bar(x), x)):
                bad.append('lessons are not in song order (by their first bar)')
            for x in lessons:
                l = json.loads(read(f'patterns/{x}'))
                if l.get('song', {}).get('video') != s.get('video'): bad.append(f'{x}: different video')
                if len(l['measures']) != 4:
                    bad.append(f'{x}: {len(l["measures"])} bars, expected 4')
                if not all(re.search(r'\(bar \d+\)$', m.get('label', '')) for m in l['measures']):
                    bad.append(f'{x}: bar labels should end "(bar N)"')
                nums = [int(m.group(1)) for m in (re.search(r'\(bar (\d+)\)$', b.get('label', '')) for b in l['measures']) if m]
                if any(b - a != 1 for a, b in zip(nums, nums[1:])):
                    bad.append(f'{x}: bars {nums} are not a passage of the song (bars in a row), so it cannot play with the song')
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
        if 'chapter' not in info and 'unit' in info:  # info files before 2026-12 called the chapter "unit"
            print(f'{info_path}: "unit" is the old name of "chapter"; rename the key to "chapter"', file=sys.stderr)
            info['chapter'] = info.pop('unit')
        if 'chapter' not in info:
            sys.exit(f'{info_path}: no "chapter" (the id of the chapter in patterns/index.json the song closes)')
        prefix, lessons, full = song_files(slug)
        score = json.loads(read(f'patterns/{full}'))
        song, title = score['song'], score['song']['title']
        print(f'{title} ({prefix}): {len(lessons)} lessons + {full} → {info["chapter"]}, {info["genre"]}')

        files['patterns/index.json'], chapter = place_in_index(files['patterns/index.json'], info['chapter'], title, lessons + [full])
        intros[info['chapter']] = chapter
        files['data/catalog.json'] = set_genre(files['data/catalog.json'], title, info['genre'],
                                              f'covers/{slug}.jpg' if os.path.exists(P(f'covers/{slug}.jpg')) else None)

        bars = len(score['measures'])
        files['README.md'] = upsert_row(files['README.md'], r'^\| ' + re.escape(title) + r' \| \d+ bars \|.*$',
                                        f'| {title} | {bars} bars | {info["lessons"]} |', '| Song | Full score | Lessons |')

        vid = re.search(r'v=([\w-]{11})', song['video']).group(1)
        tempo = score['tempo']['bpm']
        extra = f' {info["video_extra"]}' if info.get('video_extra') else ''  # e.g. a tutorial link
        row = (f'| {title} – {song["artist"]} | [{vid}]({song["video"]}){extra} | {info.get("level", "—")} | '
               f'{info.get("tempo", tempo)} | {info["groove"]} | {info["hardest"]} |')
        files['docs/song-research.md'] = upsert_row(files['docs/song-research.md'], r'^\| ' + re.escape(title) + r' – .*$',
                                                    row, '| Song | Video | Level | Tempo |')

    count = len(all_files(json.loads(files['patterns/index.json'])))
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
    # The link-preview page and picture for sharing the song (share/<slug>.html + .jpg); needs Chrome.
    cards = subprocess.run(['node', 'tools/share-cards.mjs', *args.slugs], cwd=ROOT, capture_output=True, text=True)
    print('share cards:', 'written' if cards.returncode == 0 else 'not written: ' + (cards.stderr.strip().splitlines() or ['?'])[-1])
    problems = check_songs()
    print('song rules:', 'all songs pass' if not problems else 'problems:\n  ' + '\n  '.join(problems))
    for chapter_id, c in intros.items():
        print(f'\nChapter {chapter_id} ("{c["title"]}"): its intro and note name its songs; update them by hand:\n  {c.get("intro", "")}')
    print('\nThen write the teaching notes (docs/course-notes.md says how): the song section\'s "brief" and "note"\n'
          'in patterns/index.json, and an entry for each new pattern in data/lesson-notes.json.\n'
          'Finish with: python3 tools/course-notes.py')
    if ok.returncode or problems:
        sys.exit(1)


if __name__ == '__main__':
    main()
