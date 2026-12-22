"""Posters of file formats by Ange Albertini (github.com/corkami/pics, CC BY 4.0), embedded in the book.

POSTER(id, note)   one poster with its title and a sentence of our own
GALLERY()          all of them, with a filter
The pictures are data/posters/<id>.avif; data/posters/index.json is written by tools/posters.py.
"""
import json
import os

from lib import WIDGET

_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'posters')
INDEX = {r['id']: r for r in json.load(open(os.path.join(_ROOT, 'index.json'), encoding='utf-8'))}


def POSTER(id, note=''):
    r = INDEX[id]
    return WIDGET('poster', title=r['title'], about=note or r['about'], items=[{k: r[k] for k in ('id', 'title', 'about', 'src', 'w', 'h')}])


def GALLERY():
    return WIDGET('poster', title='All posters', about='Choose a group or search, then open a poster to zoom and move around in it.', gallery=True,
                  items=[{k: r[k] for k in ('id', 'title', 'group', 'about', 'src', 'w', 'h')} for r in INDEX.values()])
