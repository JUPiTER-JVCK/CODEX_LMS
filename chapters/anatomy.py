"""SHEET('aac', 'what to try'): the file-anatomy sheet of one format, from packages/anatomy (File Anatomy, Apache-2.0).

One widget block. The parsers, texts and sample files travel in src/packs/anatomy*.gz; tools/anatomy_formats.py collects the
placed formats into packages/anatomy/used.json, which decides what goes into the packs. A chapter calls SHEET(id, about) after
its own H2 and its own paragraphs. packages/anatomy/placement.json says which chapter owns which format, and SHEET refuses
any other. Not a chapter module: tools/chapters.py only loads chapters/ch_*.py.
"""
import json
import os

from lib import WIDGET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, 'packages/anatomy/formats.json'), encoding='utf-8') as _f:
    FORMATS = json.load(_f)


def SHEET(id, about, chapter):
    if id not in FORMATS:
        raise KeyError('no file-anatomy sheet called ' + id)
    if FORMATS[id]['chapter'] != chapter:
        raise ValueError(f'{id} belongs in {FORMATS[id]["chapter"]}, not in {chapter} (packages/anatomy/placement.json)')
    return WIDGET('anatomy', id=id, title=FORMATS[id]['name'], about=about)
