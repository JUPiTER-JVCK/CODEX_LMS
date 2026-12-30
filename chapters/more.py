"""Everything a chapter of the data, AI, systems and security parts uses: the block helpers, Apex labs, posters, SQL and message sequences."""
import hashlib
import json
import os

from anatomy import INDEX, SHELF    # noqa: F401  (re-exported)
from apex import LAB          # noqa: F401  (re-exported)
from lib import *             # noqa: F401,F403
from lib import WIDGET, _ln, d
from posters import POSTER    # noqa: F401

_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'sqllab', 'results.json')
_results = json.load(open(_CACHE, encoding='utf-8')) if os.path.exists(_CACHE) else {}


def sql_key(db, setup, sql):
    return hashlib.sha1('\0'.join((db, setup, sql)).encode()).hexdigest()[:16]


def SQL(sql, title='', about='', db='network', setup='', tasks=()):
    """A query the reader can change and run on real SQLite. The first result is shown at once from data/sqllab/results.json,
    which `python3 tools/sqllab.py --results` writes and test/sqlviz.py checks against the engine in the page.
    tasks: (question, one correct query, hint, does row order matter?)
    """
    sql, setup = d(sql), d(setup) if setup else ''
    args = {'sql': sql, 'db': db}
    if title:
        args['title'] = title
    if about:
        args['about'] = about
    if setup:
        args['setup'] = setup
    out = _results.get(sql_key(db, setup, sql))
    if out:
        args['out'] = out
    if tasks:
        args['tasks'] = [{'ask': t[0], 'answer': d(t[1]), **({'hint': t[2]} if len(t) > 2 and t[2] else {}), **({'ordered': True} if len(t) > 3 and t[3] else {})} for t in tasks]
    return WIDGET('sqlplay', **args)


def SEQ(title, actors, steps, verdict, about=''):
    """A message sequence to step through. actors: (label, sub); steps: (from, to, kind, label, note) with actor numbers and
    kind req, data, ok, warn, bad or none; verdict: (ok|warn|bad, headline, text)."""
    args = {'title': title, 'actors': [{'label': a, 'sub': b} for a, b in actors],
            'steps': [{'f': f, 't': t, 'kind': k, 'label': lb, 'note': n} for f, t, k, lb, n in steps],
            'verdict': {'cls': verdict[0], 'head': verdict[1], 'text': verdict[2]}}
    if about:
        args['about'] = about
    return WIDGET('seqview', **args)


def EXPECT(*rows):
    """What the reader should be able to do, as the short table that closes a long section."""
    return {'t': 'table', 'head': ['If you see', 'It means'], 'rows': [list(r) for r in rows], 'title': '', 'line': _ln()}
