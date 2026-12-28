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
  src/packs/*.gz    large parts that only some chapters need, embedded compressed and unpacked by src/ws-0-packs.js
  data/posters/     corkami posters as AVIF, one inert element each (tools/posters.py)
  data/base/*.json  the older chapters, one file each, named after the chapter
  data/book.json    vars, fixtures, missions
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
import base64, glob, gzip, hashlib, json, os, re, sys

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
           {'id': 'paths', 'title': 'Learning Paths', 'sub': 'Named routes through chapters of the book'},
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


def in_order(chapters, parts):
    """The order in which the reader meets them: by part, then by file name."""
    index = {p: i for i, (p, _) in enumerate(parts)}
    return sorted(chapters, key=lambda c: (index[c.get('part', 'found')], c.get('file') or ''))


def toc(book, parts):
    chs = in_order(book['chapters'], parts)
    out = []
    for i, c in enumerate(chs):
        out.append({
            'id': c['id'], 'num': i, 'title': c['title'], 'sub': c.get('sub', ''), 'part': c.get('part', 'found'),
            **({'section': c['section']} if c.get('section') else {}),
            **({'also': c['also']} if c.get('also') else {}),
            'time': c.get('time') or 0, 'level': c.get('level', ''),
            'sections': [{'id': b['id'], 'text': b['text'], 'level': b['level']}
                         for b in c['blocks'] if b['t'] == 'h' and b.get('level') == 2],
            'cards': [{'id': 'cmd-' + (b['id'] if b.get('id') else slug(b['name'])), 'name': b['name'],
                       'sum': b.get('sum', ''), 'cat': b.get('cat', '')}
                      for b in c['blocks'] if b['t'] == 'cmd'],
            'items': item_ids(c),
        })
    return {'version': 1, 'parts': [{'id': p, 'title': t} for p, t in parts], 'chapters': out, 'special': SPECIAL, 'redirects': json.loads(rd('data/redirects.json'))}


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


def place(chapters, parts):
    """Apply data/placements.json: where chapters sit, the headings over groups of chapters, the opening pictures, and blocks added at
    the end of a section."""
    plan = json.loads(rd('data/placements.json'))
    by_id = {c['id']: c for c in chapters}
    for ident, change in plan['move'].items():
        by_id[ident].update(change)
        if not change.get('section', '-'):
            del by_id[ident]['section']
    order = [c['id'] for c in in_order(chapters, parts)]
    for title, idents in plan['sections'].items():
        for ident in idents:
            by_id[ident]['section'] = title
        at = order.index(idents[0])
        if order[at:at + len(idents)] != idents:
            raise SystemExit(f'placements.json: {title!r} is not {idents} in the book, but {order[at:at + len(idents)]}')
    # chapters that are listed in a second part as well: they stay where they are, and the readers show a second entry
    names, seen = dict(parts), set()
    for part, groups in plan.get('also', {}).items():
        for group, idents in groups.items():
            for ident in idents:
                wrong = ('unknown part' if part not in names else 'unknown chapter' if ident not in by_id else 'its own part' if by_id[ident]['part'] == part
                         else 'listed twice' if ident in seen else '')
                if wrong:
                    raise SystemExit(f'placements.json: also {part}/{group}/{ident}: {wrong}')
                seen.add(ident)
                by_id[ident]['also'] = {'part': part, 'group': group}
    for ident, caption in plan['art'].items():
        # an opening picture follows the first paragraphs of a chapter; src/ws-9-art-a.js draws it
        blocks = by_id[ident]['blocks']
        at = next(i for i, b in enumerate(blocks) if b['t'] != 'p')
        blocks.insert(at, {'t': 'widget', 'name': 'art', 'args': {'id': ident, 'cap': caption}, 'line': blocks[at - 1].get('line', 0)})
    labs = json.loads(rd('packages/apex/vendor/labs.json'))['labs']
    drawn = {r['id']: r for r in json.loads(rd('data/posters/index.json'))}
    for ident, sections in plan['add'].items():
        blocks = by_id[ident]['blocks']
        for section, added in sections.items():
            at = [i for i, b in enumerate(blocks) if b['t'] == 'h' and b.get('id') == section]
            if len(at) != 1:
                raise SystemExit(f'placements.json: {ident} has no single heading #{section}')
            level = blocks[at[0]]['level']
            end = next((i for i in range(at[0] + 1, len(blocks)) if blocks[i]['t'] == 'h' and blocks[i]['level'] <= level), len(blocks))
            # exercises and checkpoints close a section, so a lab goes before them
            while end - 1 > at[0] and blocks[end - 1]['t'] in ('exercise', 'checkpoint'):
                end -= 1
            line, out = blocks[end - 1].get('line', 0), []
            for item in added:
                if 'apex' in item:
                    lab = labs[item['apex']]
                    out.append({'t': 'widget', 'name': 'apex', 'args': {'id': item['apex'], 'title': item.get('title', lab['title']), 'about': item['about']}, 'line': line})
                elif 'poster' in item:
                    r = drawn[item['poster']]
                    out.append({'t': 'widget', 'name': 'poster', 'args': {'title': r['title'], 'about': item['about'], 'items': [{k: r[k] for k in ('id', 'title', 'about', 'src', 'w', 'h')}]}, 'line': line})
                else:
                    out.append({**item, 'line': line})
            blocks[end:end] = out
    return chapters


def checked_redirects(redirects, book):
    """data/redirects.json: {old place: new place}, each "chapter" or "chapter/section". The readers look up the whole old address first,
    then its chapter alone, and then keep the section."""
    from restructure import routes      # here, because restructure.py imports this file
    live = routes(book)
    for old, new in redirects.items():
        if old in live:
            raise SystemExit(f'redirects.json: {old} is still live')
        if new not in live:
            raise SystemExit(f'redirects.json: {old} leads to {new}, which does not exist')
    return redirects


def packs():
    """Inert elements the page reads on demand: the browser neither runs nor decodes them until something asks."""
    def element(ident, path):
        with open(path, 'rb') as f:
            return '<script type="text/plain" id="%s">%s</script>\n' % (ident, base64.b64encode(f.read()).decode('ascii'))
    big = ''.join(element('pack-' + os.path.basename(p).split('.')[0], p) for p in sorted(glob.glob(os.path.join(ROOT, 'src/packs/*.gz'))))
    posters = ''.join(element('poster-' + os.path.basename(p)[:-5], p) for p in sorted(glob.glob(os.path.join(ROOT, 'data/posters/*.avif'))))
    return big, posters


def load_base():
    """The chapters of data/base/ in the order of their file names, with the vars, fixtures and missions of data/book.json."""
    chapters = []
    for p in glob.glob(os.path.join(ROOT, 'data/base/*.json')):
        with open(p, encoding='utf-8') as f:
            chapters.append(json.load(f))
    return {'chapters': sorted(chapters, key=lambda c: c['file']), **json.loads(rd('data/book.json'))}


def save_base(chapter):
    with open(os.path.join(ROOT, 'data/base', chapter['id'] + '.json'), 'w', encoding='utf-8') as f:
        f.write(json.dumps(chapter, ensure_ascii=False, indent=1) + '\n')


def assemble(new=None):
    """The whole book: the chapters of data/base/, the generated ones (of data/new/, unless given) and the placements."""
    book = load_base()
    parts = json.loads(rd('data/parts.json'))
    if new is None:
        new = []
        for p in sorted(glob.glob(os.path.join(ROOT, 'data/new/*.json'))):
            with open(p, encoding='utf-8') as f:
                new.append(json.load(f))
    if not new:
        sys.exit('data/new/ is empty. Run python3 tools/chapters.py first: it writes the chapters from chapters/.')
    book['chapters'] = place(merge_chapters(book['chapters'], new, parts), parts)
    book['new'] = len(new)
    return book


def _checkpoint_blocks(blocks):
    for block in blocks or []:
        if block.get('t') == 'checkpoint':
            yield block
        elif block.get('t') in ('callout', 'project'):
            yield from _checkpoint_blocks(block.get('blocks'))


def _shuffle_options(question, salt):
    """A fixed order from the question text. The same question always gets the same order."""
    options = question.get('options') or []
    if len(options) < 2:
        return
    seed = hashlib.sha256((salt + '\n' + question.get('q', '')).encode()).digest()
    order = list(range(len(options)))
    stream, at = seed, 0
    for i in range(len(order) - 1, 0, -1):
        if at >= len(stream):
            stream = hashlib.sha256(stream).digest()
            at = 0
        j = stream[at] % (i + 1)
        at += 1
        order[i], order[j] = order[j], order[i]
    question['options'] = [options[i] for i in order]


def _right_places(question):
    options = question.get('options') or []
    if not options:
        return None
    return tuple(i for i, option in enumerate(options) if option.get('ok'))


def order_checkpoints(book):
    """Reorder checkpoint options when the book is built. IDs and which option is right stay the same.
    A checkpoint with three or more questions does not keep every right answer in one place."""
    for chapter in book['chapters']:
        for block in _checkpoint_blocks(chapter.get('blocks')):
            questions = block.get('questions') or []
            for index, question in enumerate(questions):
                _shuffle_options(question, block['id'] + ':' + str(index))
            if len(questions) < 3:
                continue
            places = [_right_places(question) for question in questions]
            choice = [place for place in places if place]
            if len(choice) < 2 or len(set(choice)) > 1:
                continue
            # The shuffle left every right answer in one place. Move the last choice one step, still fixed.
            last = max(i for i, place in enumerate(places) if place)
            options = questions[last]['options']
            questions[last]['options'] = options[1:] + options[:1]
    return book


_RFC_RE = re.compile(r'\bRFCs?[\s\u00a0-]*(\d{3,5})', re.I)


def _chapter_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _chapter_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _chapter_strings(v)


def _attach_rfcs(book):
    data = json.loads(rd('data/rfcs.json'))
    catalogue = data['rfcs']
    extra = data.get('extra', {})
    chapter_ids = {c['id'] for c in book['chapters']}
    bad_chapters = sorted(set(extra) - chapter_ids)
    if bad_chapters:
        raise SystemExit('data/rfcs.json extra lists unknown chapters: ' + ', '.join(bad_chapters))
    missing = []
    for c in book['chapters']:
        found = set(extra.get(c['id'], []))
        for s in _chapter_strings(c):
            for m in _RFC_RE.finditer(s):
                found.add(int(m.group(1)))
        if not found:
            continue
        nums = sorted(found)
        for n in nums:
            if str(n) not in catalogue:
                missing.append(f'RFC {n} (in {c["id"]})')
        c['rfcs'] = nums
    if missing:
        raise SystemExit('data/rfcs.json is missing cited standards: ' + ', '.join(missing))
    book['rfcs'] = catalogue


def build():
    book = order_checkpoints(assemble())
    parts = json.loads(rd('data/parts.json'))
    new = [None] * book.pop('new')
    book['openers'] = json.loads(rd('data/part_openers.json'))
    book['redirects'] = checked_redirects(json.loads(rd('data/redirects.json')), book)
    _attach_rfcs(book)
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
    big, posters = packs()
    raw_book = js_json(book)
    packed_book = base64.b64encode(gzip.compress(raw_book.encode('utf-8'), compresslevel=9, mtime=0)).decode('ascii')
    unpack = (
        '<script>\n' + rd('tools/bundle/inflate.min.js') + '\n</script>\n'
        '<script>\n'
        '(function () {\n'
        '  var el = document.getElementById("book-data");\n'
        '  var b = atob(el.textContent), n = b.length, u = new Uint8Array(n);\n'
        '  for (var i = 0; i < n; i++) u[i] = b.charCodeAt(i);\n'
        '  var text = new TextDecoder().decode(__fflate.gunzipSync(u));\n'
        '  el.setAttribute("type", "application/json");\n'
        '  el.textContent = text;\n'
        '  window.__BOOK = JSON.parse(text);\n'
        '})();\n'
        '</script>\n'
    )
    head = rd('src/head.html') + '<style>' + css + '</style>\n<noscript>This book needs JavaScript.</noscript>\n'
    tail = (big + '@POSTERS@'
            + '<script>window.__PARTS=' + js_json(parts) + ';'
            + 'window.__BOOK=JSON.parse(document.getElementById("book-data").textContent);</script>\n'
            + '<script>' + rd('src/sim.js') + '</script>\n'
            + '<script>\n' + sb + '\n' + rd('src/engine.js') + '</script>\n'
            + extra
            + '<script>window.__boot();</script>\n\n')
    pub = head + '<script id="book-data" type="application/json">' + raw_book + '</script>\n' + tail
    # The artifact host takes at most 16 MiB, so that copy goes without the posters. The book JSON is gzipped there
    # and unpacked before the engine reads it. dist/index.html keeps the plain JSON the tests parse.
    lean = (head + '<script id="book-data" type="text/plain">' + packed_book + '</script>\n' + unpack
            + tail.replace('@POSTERS@', '', 1))
    pub = pub.replace('@POSTERS@', posters, 1)
    if len(lean.encode('utf-8')) > 16 * 1024 * 1024:
        raise SystemExit('pub.html is over the 16 MiB the artifact host accepts')
    with open(os.path.join(ROOT, 'pub.html'), 'w', encoding='utf-8') as f:
        f.write(lean)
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
