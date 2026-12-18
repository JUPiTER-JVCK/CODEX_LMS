#!/usr/bin/env python3
"""Assemble the single-file book.

Inputs (all under the project root):
  src/head.html     title, meta and font links (everything before <style>)
  src/favicon.html  the page's icon, as <link> tags for the <head> of dist/index.html (made by tools/make_app_icon.py;
                    a browser only reads an icon from the <head>, so it is not part of the page text in pub.html)
  src/fonts/*.woff2 bundled fonts, inlined into the stylesheet as data: URIs
  src/style.css     base stylesheet; src/*.add.css files are appended in name order
  src/sim.js        simulated zsh
  src/sbsrc.js      source injected into every sandboxed playground frame
  src/engine.js     page engine + widgets (recovered from the published page)
  src/ws-*.js       widgets for the chapters (one <script> each, in name order)
  data/book.json    existing chapters, vars, fixtures, missions
  data/parts.json   canonical part order and titles
  data/new/*.json   new chapters (built by chapters/*.py); each has an "after" key naming
                    the chapter it follows

Outputs:
  dist/index.html   full document for local testing (python3 -m http.server in dist/)
  dist/toc.json     table of contents, sections, command cards and practice item ids for the
                    native Apple app (apple/)
  pub.html          the same page without doctype/html/head/body, for the artifact host

Usage: python3 tools/build.py
"""
import base64, json, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


# Fonts are bundled into the page (SIL OFL 1.1, see src/fonts/LICENSE-*.txt) so opening the book,
# in a browser or in the app, never contacts a font server.
FONTS = [('Inter', 'src/fonts/Inter-latin-wght-normal.woff2', '100 900'),
         ('JetBrains Mono', 'src/fonts/JetBrainsMono-latin-wght-normal.woff2', '100 800')]


def font_css():
    out = ''
    for family, path, weights in FONTS:
        with open(os.path.join(ROOT, path), 'rb') as f:
            b64 = base64.b64encode(f.read()).decode('ascii')
        out += ('@font-face{font-family:"%s";font-style:normal;font-weight:%s;font-display:swap;'
                'src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (family, weights, b64))
    return out


def js_json(obj):
    # Same encoding the original build used: compact, UTF-8, every '<' escaped so no
    # string can close the <script> element.
    return json.dumps(obj, separators=(',', ':'), ensure_ascii=False).replace('<', '\\u003c')


# Same as EXTRA in src/engine.js: pages the engine generates rather than chapters.
SPECIAL = [{'id': 'contents', 'title': 'Contents', 'sub': 'Every chapter of the book, part by part'},
           {'id': 'atlas', 'title': 'Command Atlas', 'sub': 'Every command in the book, searchable'},
           {'id': 'practice', 'title': 'Practice Hub', 'sub': 'Exercises, checkpoints, projects and the practice terminal'},
           {'id': 'glossary', 'title': 'Glossary', 'sub': 'Every term, one line each'},
           {'id': 'values', 'title': 'My Values', 'sub': 'Fill the yellow placeholders once'}]


def item_ids(c):
    # Mirrors itemIds() in src/engine.js: the ids progress is stored under in state.done.
    ids = []
    for b in c['blocks']:
        if b['t'] in ('exercise', 'checkpoint'):
            ids.append(b['id'])
        elif b['t'] == 'project':
            n = sum(1 for x in b['blocks'] if x['t'] == 'h' and x.get('level') == 3)
            ids.extend('%s#%d' % (b['id'], i) for i in range(n))
    return ids


def toc(book, parts):
    # Number chapters in part order, then by their ASCII file keys.
    part_index = {part: index for index, (part, _) in enumerate(parts)}
    chs = sorted(book['chapters'], key=lambda c: (part_index[c.get('part', 'found')], c.get('file') or ''))
    out = []
    for i, c in enumerate(chs):
        out.append({
            'id': c['id'], 'num': i, 'title': c['title'], 'sub': c.get('sub', ''), 'part': c.get('part', 'found'),
            **({'section': c['section']} if c.get('section') else {}),
            'time': c.get('time') or 0, 'level': c.get('level', ''),
            'sections': [{'id': b['id'], 'text': b['text'], 'level': b['level']}
                         for b in c['blocks'] if b['t'] == 'h' and b.get('level') == 2],
            'cards': [{'id': 'cmd-' + (b['id'] if b.get('id') else slug(b['name'])), 'name': b['name'],
                       'sum': b.get('sum', ''), 'cat': b.get('cat', '')}
                      for b in c['blocks'] if b['t'] == 'cmd'],
            'items': item_ids(c),
        })
    return {'version': 1, 'parts': [{'id': p, 'title': t} for p, t in parts], 'chapters': out, 'special': SPECIAL}


def slug(s):
    return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', str(s).lower()))


def merge_chapters(base, generated, parts):
    part_ids = {part for part, _ in parts}
    chapter_ids = set()
    for chapter in [*base, *generated]:
        ident = chapter['id']
        if ident in chapter_ids:
            raise SystemExit(f'duplicate chapter id {ident}')
        chapter_ids.add(ident)
        part = chapter.get('part', 'found')
        if part not in part_ids:
            raise SystemExit(f'unknown part {part!r} for chapter {ident}')

    chapters = list(base)
    inserted = [chapter['id'] for chapter in chapters]
    pending = list(generated)
    for chapter in pending:
        after = chapter.get('after')
        if after not in chapter_ids:
            raise SystemExit(f'missing after dependency {after!r} for chapter {chapter["id"]}')

    while pending:
        deferred = []
        for chapter in pending:
            after = chapter['after']
            if after not in inserted:
                deferred.append(chapter)
                continue
            index = inserted.index(after) + 1
            chapters.insert(index, {key: value for key, value in chapter.items() if key != 'after'})
            inserted.insert(index, chapter['id'])
        if len(deferred) == len(pending):
            cycle = ', '.join(f'{chapter["id"]} after {chapter["after"]}' for chapter in deferred)
            raise SystemExit(f'cyclic after dependencies: {cycle}')
        pending = deferred
    return chapters


def build():
    book = json.loads(rd('data/book.json'))
    parts = json.loads(rd('data/parts.json'))
    new = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'data/new/*.json'))):
        with open(p, encoding='utf-8') as f:
            new.append(json.load(f))
    book['chapters'] = merge_chapters(book['chapters'], new, parts)
    css = font_css() + rd('src/style.css')
    for p in sorted(glob.glob(os.path.join(ROOT, 'src/*.add.css'))):
        with open(p, encoding='utf-8') as f:
            css += f.read()
    sb = 'window.__SBSRC=' + json.dumps(rd('src/sbsrc.js'), ensure_ascii=False).replace('<', '\\u003c') + ';'
    extra = ''
    for p in sorted(glob.glob(os.path.join(ROOT, 'src/ws-*.js'))):
        with open(p, encoding='utf-8') as f:
            ws = f.read()
        if '</script' in ws:
            raise SystemExit(p + ' contains </script')
        extra += '<script>\n' + ws + '</script>\n'
    pub = (rd('src/head.html') + '<style>' + css + '</style>\n<noscript>This book needs JavaScript.</noscript>\n'
           + '<script id="book-data" type="application/json">' + js_json(book) + '</script>\n'
           + '<script>window.__PARTS=' + js_json(parts) + ';'
           + 'window.__BOOK=JSON.parse(document.getElementById("book-data").textContent);</script>\n'
           + '<script>' + rd('src/sim.js') + '</script>\n'
           + '<script>\n' + sb + '\n' + rd('src/engine.js') + '</script>\n'
           + extra
           + '<script>window.__boot();</script>\n\n')
    with open(os.path.join(ROOT, 'pub.html'), 'w', encoding='utf-8') as f:
        f.write(pub)
    full = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
            + rd('src/favicon.html') + '</head><body>\n'
            + pub + '\n</body></html>')
    with open(os.path.join(ROOT, 'dist/index.html'), 'w', encoding='utf-8') as f:
        f.write(full)
    with open(os.path.join(ROOT, 'dist/toc.json'), 'w', encoding='utf-8') as f:
        json.dump(toc(book, parts), f, ensure_ascii=False, indent=1)
        f.write('\n')
    n = len(book['chapters'])
    print('built: %d KB, %d chapters (%d new), %d command cards' % (
        len(pub.encode('utf-8')) // 1024, n, len(new),
        sum(1 for c in book['chapters'] for b in c['blocks'] if b['t'] == 'cmd')))
    return book


if __name__ == '__main__':
    build()
