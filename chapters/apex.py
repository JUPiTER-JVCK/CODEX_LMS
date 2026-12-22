"""LAB('attention', 'what to try'): one of the interactive labs vendored from penpalabs/apex (packages/apex, MIT licence).

New chapters call LAB directly. Labs that belong in chapters stored in data/book.json, or in older chapter modules, are listed in
data/placements.json and added by tools/build.py. tools/apex_labs.py collects both into packages/apex/used.json, which
decides what goes into the page. Not a chapter module: tools/chapters.py only loads chapters/ch_*.py.
"""
import json, os
from lib import WIDGET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, 'packages/apex/vendor/labs.json'), encoding='utf-8') as _f:
    LABS = json.load(_f)['labs']


def LAB(id, about, title=None):
    if id not in LABS:
        raise KeyError('no vendored lab called ' + id)
    return WIDGET('apex', id=id, title=title or LABS[id]['title'], about=about)
