"""SHELF('sound#sound-files', 'what to try'): a shelf of file-anatomy sheets, from packages/anatomy.

One widget block for each reference section: the reader picks a format and its sheet opens in the same place. The formats, their
groups and their section stand in packages/anatomy/placement.json. The parsers, texts, samples and patterns travel in
src/packs/sheets*.gz; tools/anatomy_formats.py collects the placed shelves into packages/anatomy/used.json, which decides what
goes into the packs. Not a chapter module: tools/chapters.py only loads chapters/ch_*.py.
"""
import json
import os
import re

from lib import WIDGET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(name):
    with open(os.path.join(ROOT, 'packages/anatomy', name), encoding='utf-8') as f:
        return json.load(f)


def _load_formats():
    out = _read('formats.json')
    own_dir = os.path.join(ROOT, 'packages/anatomy/own')
    if os.path.isdir(own_dir):
        for fn in sorted(os.listdir(own_dir)):
            if not fn.endswith('.json'):
                continue
            key = fn[:-5]
            if key in out:
                raise ValueError(f'own/{fn} collides with formats.json')
            out[key] = _read(os.path.join('own', fn))
    return out


FORMATS, SHELVES = _load_formats(), _read('placement.json')


def SHELF(place, about):
    if place not in SHELVES:
        raise KeyError(f'no shelf for {place} (packages/anatomy/placement.json)')
    shelf = SHELVES[place]
    if not shelf['groups']:
        raise ValueError(f'the shelf {place} is still empty')
    return WIDGET('anatomy', id=place, title=shelf['title'], about=about,
                  groups=[[name, [{'id': i, 'name': FORMATS[i]['name'], 'exts': FORMATS[i]['exts'],
                                   **({'own': True} if FORMATS[i].get('own') else {})} for i in ids]] for name, ids in shelf['groups'].items()])


def _general_articles():
    extra = _read('extra.json')
    out = []
    for slug in extra.get('articles', {}).get('supplementary', []):
        md = os.path.join(ROOT, 'packages/anatomy/vendor/content/blog', slug, 'en.md')
        with open(md, encoding='utf-8') as f:
            text = f.read()
        m = re.search(r'^title:\s*(.+)$', text, re.M)
        title = m.group(1).strip().strip('"\'') if m else slug
        out.append({'slug': slug, 'title': title})
    return out


def INDEX(about):
    entries = []
    for place, shelf in SHELVES.items():
        for group, ids in shelf['groups'].items():
            for i in ids:
                entries.append({
                    'id': i,
                    'name': FORMATS[i]['name'],
                    'exts': FORMATS[i]['exts'],
                    'group': group,
                    'shelf': place,
                    'shelfTitle': shelf['title'],
                })
    return WIDGET('anatomyindex', id='file-reference#find', title='Find a format', about=about,
                  entries=entries, generalArticles=_general_articles())
