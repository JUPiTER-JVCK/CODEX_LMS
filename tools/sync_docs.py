#!/usr/bin/env python3
"""Write the tables in README.md and docs/wiki/ that follow from the book: counts, part ranges, chapter list, lab indexes, projects.

Run it after tools/build.py. The text around the tables is written by hand and stays as it is.

usage: python3 tools/sync_docs.py            (writes the files)
       python3 tools/sync_docs.py --check    (exit 1 if a file would change)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def walk(blocks):
    for b in blocks:
        yield b
        if isinstance(b.get('blocks'), list):
            yield from walk(b['blocks'])


def replace(text, pattern, new, path, flags=re.S):
    out, n = re.subn(pattern, lambda m: new, text, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f'sync_docs: {path} has no place for {pattern[:50]!r}')
    return out


def cell(text):
    return text.replace('|', '\\|')


def main():
    toc = json.loads(rd('dist/toc.json'))
    book = json.loads(re.search(r'<script id="book-data"[^>]*>(.*?)</script>', rd('dist/index.html'), re.S)[1])
    chapters, titles = toc['chapters'], {p['id']: p['title'] for p in toc['parts']}
    blocks = {c['id']: c['blocks'] for c in book['chapters']}
    cards = sum(len(c['cards']) for c in chapters)
    parts = [(p['id'], p['title'], [c for c in chapters if c['part'] == p['id']]) for p in toc['parts']]
    counts = f'{len(parts)} parts and {len(chapters)} chapters'
    files = {}

    # README: the line with the counts, and the ranges in the table of parts
    p = 'README.md'
    s = rd(p)
    s = replace(s, r'\*\*\d+ parts\*\* · \*\*\d+ chapters\*\* · \*\*\d+ command cards\*\*', f'**{len(parts)} parts** · **{len(chapters)} chapters** · **{cards} command cards**', p)
    for _, title, chs in parts:
        s = replace(s, r'^\| ' + re.escape(title) + r' \| \d{3}–\d{3} \| \d+ \|', f'| {title} | {chs[0]["num"]:03}–{chs[-1]["num"]:03} | {len(chs)} |', p, re.M)
    files[p] = s

    p = 'docs/wiki/Home.md'
    files[p] = replace(rd(p), r'All \d+ parts and \d+ chapters', 'All ' + counts, p)

    # the chapter list
    p = 'docs/wiki/Curriculum-and-Book-Map.md'
    s = replace(rd(p), r'The book has \d+ parts and \d+ chapters', 'The book has ' + counts, p)
    lists = []
    for _, title, chs in parts:
        rows, section = [f'## {title}', '', '| No. | Chapter | Route |', '| ---: | --- | --- |'], None
        rows += [f'| {c["num"]:03} | {c["title"]} | `#{c["id"]}` |' for c in chs]
        # chapters whose home is another part and that are listed here as well (`also` in data/placements.json)
        here = {}
        for c in chapters:
            if titles.get(c.get('also', {}).get('part')) == title:
                here.setdefault(c['also']['group'], []).append(f'{c["title"]} (`#{c["id"]}`)')
        rows += [line for group, names in here.items() for line in ('', f'Also listed here, {group}: ' + ', '.join(names) + '.')]
        lists.append('\n'.join(rows))
    files[p] = s[:s.index('## Start here\n')] + '\n\n'.join(lists) + '\n'

    # which widgets stand in which chapter
    p = 'docs/wiki/Learn-to-Code-and-Interactive-Labs.md'
    rows = ['| Part | Chapter route | Widgets |', '| --- | --- | --- |']
    for c in chapters:
        names = list(dict.fromkeys(b['name'] for b in walk(blocks[c['id']]) if b['t'] == 'widget'))
        if names:
            rows.append(f'| {titles[c["part"]]} | `#{c["id"]}` | ' + ', '.join(f'`{n}`' for n in names) + ' |')
    s = rd(p)
    files[p] = replace(s, r'\| Part \| Chapter route \| Widgets \|\n(?:\|[^\n]*\n?)+', '\n'.join(rows) + '\n', p)

    # the protocol and system labs from Apex, by chapter
    p = 'docs/wiki/Protocol-and-System-Labs.md'
    labs = [(c, b['args']) for c in chapters for b in walk(blocks[c['id']]) if b['t'] == 'widget' and b['name'] == 'apex']
    out, here = [], None
    for c, a in labs:
        if c['part'] != here:
            here = c['part']
            out += ['', f'## {titles[here]}', '', '| Lab | Chapter |', '| --- | --- |']
        out.append(f'| {cell(a["title"])} | `#{c["id"]}` |')
    s = rd(p)
    s = replace(s, r'\d+ labs', f'{len(labs)} labs', p)
    files[p] = s[:s.index('\n## ')] + '\n'.join(out) + '\n'

    # the build projects
    p = 'docs/wiki/Projects.md'
    rows = ['| Project | Route | Code and tests |', '| --- | --- | --- |']
    for c in chapters:
        if c['part'] == 'proj' and c['id'].startswith('pr-') and c['id'] != 'pr-map':
            folder = c['id'][3:]
            if not os.path.isdir(os.path.join(ROOT, 'labs/projects', folder)):
                raise SystemExit(f'sync_docs: {c["id"]} has no folder labs/projects/{folder}')
            rows.append(f'| {c["title"]} | `#{c["id"]}` | [labs/projects/{folder}](../../labs/projects/{folder}) |')
    files[p] = replace(rd(p), r'\| Project \| Route \| Code and tests \|\n(?:\|[^\n]*\n?)+', '\n'.join(rows) + '\n', p)

    # the Field Projects: numbers, order and routes come from the book, the work product is written by hand
    p = 'docs/wiki/Field-Projects-and-iTERMiNAL.md'
    s = rd(p)
    product = dict(re.findall(r'^\| P\d+ \| `#([\w-]+)` \| (.*) \|$', s, re.M))
    home = 'field' if 'field' in titles else 'proj'
    rows = ['| Project | Route | Work product |', '| --- | --- | --- |']
    for c in chapters:
        if c['part'] == home and c['id'].startswith('itp-') and c['id'] != 'itp-intro':
            if c['id'] not in product:
                raise SystemExit(f'sync_docs: {p} has no row for `#{c["id"]}`. Add one with its work product')
            rows.append(f'| {re.match(r"P[0-9]+", c["title"])[0]} | `#{c["id"]}` | {product[c["id"]]} |')
    files[p] = replace(s, r'\| Project \| Route \| Work product \|\n(?:\|[^\n]*\n?)+', '\n'.join(rows) + '\n', p)

    changed = [p for p, s in files.items() if s != rd(p)]
    if '--check' in sys.argv:
        print('sync_docs: ' + ('would change ' + ', '.join(changed) if changed else 'up to date'))
        return int(bool(changed))
    for path in changed:
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
            f.write(files[path])
    print('sync_docs: ' + ('wrote ' + ', '.join(changed) if changed else 'nothing to change'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
