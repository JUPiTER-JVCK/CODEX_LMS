"""SHELF('sound#sound-files', 'what to try'): a shelf of file-anatomy sheets, from packages/anatomy.

One widget block for each reference section: the reader picks a format and its sheet opens in the same place. The formats, their
groups and their section stand in packages/anatomy/placement.json. The parsers, texts, samples and patterns travel in
src/packs/anatomy*.gz; tools/anatomy_formats.py collects the placed shelves into packages/anatomy/used.json, which decides what
goes into the packs. Not a chapter module: tools/chapters.py only loads chapters/ch_*.py.
"""
import json
import os

from lib import WIDGET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(name):
    with open(os.path.join(ROOT, 'packages/anatomy', name), encoding='utf-8') as f:
        return json.load(f)


FORMATS, SHELVES = _read('formats.json'), _read('placement.json')


def SHELF(place, about):
    if place not in SHELVES:
        raise KeyError(f'no shelf for {place} (packages/anatomy/placement.json)')
    shelf = SHELVES[place]
    if not shelf['groups']:
        raise ValueError(f'the shelf {place} is still empty')
    return WIDGET('anatomy', id=place, title=shelf['title'], about=about,
                  groups=[[name, [{'id': i, 'name': FORMATS[i]['name'], 'exts': FORMATS[i]['exts']} for i in ids]] for name, ids in shelf['groups'].items()])
