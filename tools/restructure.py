#!/usr/bin/env python3
"""The proof that the restructure loses nothing, and the helpers for the agents that work on it (docs/restructure/PLAN.md, Task 0.2).

usage: python3.12 tools/restructure.py COMMAND

  snapshot [--name NAME] [--at COMMIT]   write docs/restructure/NAME.json (default: baseline): every practice item, mission, puzzle,
                                         card, route, term, and a hash of every lab, code block, table, box, list and paragraph.
                                         An existing snapshot is only replaced with --force
  read CHAPTER[/SECTION] ... [--cards]   print chapters or sections as plain text; --cards prints the command cards in full
  concepts                               write docs/restructure/concepts.json: where each glossary term first appears and where it is
                                         explained, in the target order
  brief UNIT                             print what a reviewer of this unit has to know: what the student has read, rows of the plan,
                                         terms, links and phrases that the new order makes early or false (run concepts first)
  audit                                  exit 1 and list every main section without a verdict in docs/restructure/audit/
  check [--phase N] [--terms]            exit 1 and list everything that breaks a rule of that phase (default: all rules);
                                         --terms looks only for terms that are defined twice
  facts OLD NEW CHAPTER                  compare a chapter in two commits: numbers, code, commands, files, addresses, links and
                                         limiting words that are missing or new. OLD and NEW are commits, branches or snapshot names
  time [CHAPTER[/SECTION] ...]           study time by the one formula of Task 1.4: every chapter with its stated time, or the parts named
  unit-check BRANCH [--base REF]         refuse a unit branch that touches chapters of another unit or shared files

The target order, the work units and the merge groups are read from the tables of docs/restructure/BLUEPRINT.md, or of PLAN.md where
the blueprint has no such table.
"""
import argparse
import collections
import csv
import difflib
import hashlib
import io
import itertools
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build import assemble, in_order, item_ids, slug  # noqa: E402
from chapters import load_chapters  # noqa: E402

DOCS = 'docs/restructure'
LOCKED = ('danger', 'warn', 'gotcha')           # D13: the text of these boxes changes only with Gotti's approval
VERDICTS = ('keep', 'retitle', 'trim', 'move', 'merge', 'split', 'drop')
NEEDS_NOTE = ('retitle', 'trim', 'move', 'merge', 'split', 'drop')   # the new title, home, target, partner, parts or reason
LIMITS = ('only', 'never', 'not', 'unless', 'except', 'must', 'before', 'after')
REWRITTEN = ('paragraph', 'list', 'callout', 'anatomy')   # the edit of Phase 4 rewrites these; facts and the second reader take over
NAMED = ('exercise', 'checkpoint', 'project', 'mission', 'puzzle', 'card')   # found again by their ID, not by their text
COLUMNS = ['item', 'kind', 'from', 'to', 'action', 'reason']
# merged and dropped say that an item is gone. changed says that it is still there under its ID, with other content on purpose.
ACTIONS = ('merged', 'dropped', 'changed')
DELETED = '(deleted)'                           # as "New text" in locked-changes.md


# ---------------------------------------------------------------------------------------------------------------- reading the book
def rd(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def git(*args, root=ROOT):
    r = subprocess.run(['git', '-C', root, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'git {" ".join(args)}: {r.stderr.strip()}')
    return r.stdout.strip()


def load():
    """The book in reading order, straight from the sources of this checkout. data/new/ may be stale, and another tool may be reading it."""
    book, parts = assemble([json.loads(json.dumps(c)) for _, c in load_chapters()]), json.loads(rd('data/parts.json'))
    return {'parts': parts, 'chapters': in_order(book['chapters'], parts), 'missions': book['missions'], 'values': sorted(book['vars']['vars']),
            'also': json.loads(rd('data/placements.json')).get('also', {})}


def load_at(name):
    """The book of a commit, a branch or a named snapshot, built from its own sources in a temporary folder."""
    path = os.path.join(ROOT, DOCS, name + '.json')
    commit = read_snapshot(path)['commit'] if re.fullmatch(r'[\w-]+', name) and os.path.exists(path) else name
    commit = git('rev-parse', '--verify', commit + '^{commit}')
    with tempfile.TemporaryDirectory() as tmp:
        packed = subprocess.run(['git', '-C', ROOT, 'archive', commit, 'chapters', 'data', 'labs', 'tools', 'packages/apex'], capture_output=True)
        if packed.returncode:
            raise SystemExit(f'the book of {name} cannot be read: {packed.stderr.decode().strip()}')
        with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
            tar.extractall(tmp, filter='data')
        subprocess.run([sys.executable, 'tools/chapters.py'], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
        script = ("import json, sys; sys.path.insert(0, 'tools'); import build; b = build.assemble(); p = json.loads(build.rd('data/parts.json')); "
                  "print(json.dumps({'parts': p, 'chapters': build.in_order(b['chapters'], p), 'missions': b['missions'], 'values': sorted(b['vars']['vars']), "
                  "'also': json.loads(build.rd('data/placements.json')).get('also', {})}))")
        out = subprocess.run([sys.executable, '-c', script], cwd=tmp, check=True, capture_output=True, text=True).stdout
    return {**json.loads(out), 'commit': commit}


# ---------------------------------------------------------------------------------------------------------------- blocks as text
def listed(items, mark, depth=0):
    for n, it in enumerate(items, 1):
        yield '  ' * depth + (mark if mark == '-' else f'{n}.') + ' ' + it['text']
        yield from listed(it.get('children') or [], '-', depth + 1)


def card_id(b):
    return 'cmd-' + (b.get('id') or slug(b['name']))


def lab_id(b):
    """Mirrors labId() in src/engine.js: a lab with a title can be linked to."""
    a = b['args']
    return 'lab-' + (a['id'] if isinstance(a.get('id'), str) else slug(a['title'])) if a.get('title') else ''


def lines(b, cards=False):
    t = b['t']
    if t == 'h':
        yield ''
        yield '#' * b['level'] + ' ' + b['text'] + f"  [{b['id']}]"
    elif t == 'p':
        yield b['text']
    elif t in ('ul', 'ol'):
        yield from listed(b['items'], '-' if t == 'ul' else '1')
    elif t == 'callout':
        yield f"[{b['kind']}] {b['title']}"
        for x in b['blocks']:
            yield from lines(x, cards)
    elif t == 'table':
        if b.get('title'):
            yield f"[table] {b['title']}"
        for row in [b['head'], *b['rows']]:
            yield ' | '.join(row)
    elif t == 'code':
        yield f"[{b['lang']}]" + (' ' + b['attrs']['name'] if b.get('attrs', {}).get('name') else '')
        yield b['code']
        if b.get('out'):
            yield '[prints]'
            yield b['out']
    elif t == 'anatomy':
        yield f"[anatomy] {b['title']}"
        for x in b['tokens']:
            yield f"{x['tok']}: {x['exp']}"
    elif t == 'cmd':
        yield f"[card {card_id(b)}] {b['name']}: {b['sum']}"
        if cards:
            yield b['syntax']
            for x in b['how']:
                yield from lines(x, cards)
            for x in b['flags']:
                yield f"{x['f']}: {x['d']}"
            for x in b['examples']:
                yield f"{x['desc']}:"
                yield x['code']
                if x.get('out'):
                    yield x['out']
            yield from (str(x) for x in [*b['gotchas'], *b['notes']])
            if b['see']:
                yield 'See ' + ', '.join(b['see'])
    elif t == 'exercise':
        yield f"[exercise {b['id']}] {b['title']} ({b['type']})"
        for x in b['task']:
            yield from lines(x, cards)
        yield from ('Hint: ' + x for x in b['hints'])
        for name in ('starter', 'stdin', 'page', 'check', 'verify', 'solution'):
            if b.get(name):
                yield f'[{name}]'
                yield b[name]
        for x in b['why']:
            yield from lines(x, cards)
    elif t == 'checkpoint':
        yield f"[checkpoint {b['id']}] {b['title']}"
        for q in b['questions']:
            yield q['q']
            yield from (('  (x) ' if o['ok'] else '  ( ) ') + o['text'] for o in q['options'])
            yield from ('  = ' + a for a in q['answers'])
            yield q['why']
    elif t == 'project':
        yield f"[project {b['id']}] {b['title']} ({b['level']}, {b['time']} min; {', '.join(b['skills'])})"
        for x in b['blocks']:
            yield from lines(x, cards)
    elif t == 'widget':
        a = b['args']
        yield f"[lab {b['name']}] " + ' '.join(str(a[k]) for k in ('title', 'goal', 'about', 'cap', 'sub', 'hint') if a.get(k))
    elif t == 'var':
        yield f"[value {b['key']}] {b.get('desc', '')}"
    else:
        raise SystemExit(f'restructure.py does not know the block type {t!r}')


def text_of(blocks, cards=True):
    return '\n'.join(line for b in blocks for line in lines(b, cards))


def plain(chapter, cards=False):
    head = [f"{chapter['title']}  [{chapter['id']}]", chapter.get('sub', ''), f"{chapter.get('time', 0)} minutes, {chapter.get('level', '')}"]
    goals = ['After this chapter you can:', *('- ' + g for g in chapter['goals'])] if chapter.get('goals') else []
    terms = ['', 'Terms:', *(f"- {t['term']}: {t['def']}" for t in chapter['terms'])] if chapter.get('terms') else []
    return '\n'.join([*head, *goals, text_of(chapter['blocks'], cards), *terms])


def sections(chapter):
    """(heading ID, blocks) for each main section, the heading included. What stands before the first one has the ID ''."""
    out = [('', [])]
    for b in chapter['blocks']:
        if b['t'] == 'h' and b['level'] == 2:
            out.append((b['id'], []))
        out[-1][1].append(b)
    return [s for s in out if s[1] or s[0]]


# ---------------------------------------------------------------------------------------------------------------- the snapshot
def titles_of(book):
    return {c['id']: c['title'] for c in book['chapters']} | {f"{c['id']}/{b['id']}": b['text'] for c in book['chapters'] for b in c['blocks'] if b['t'] == 'h' and b['level'] == 2}


LINK = re.compile(r'\[([^\]]*)\]\(((?:#|https?://)[^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)')


def normal(value, titles):
    """The value without what may change when a chapter moves: link targets, chapter titles used as link texts, and line numbers."""
    if isinstance(value, str):
        return LINK.sub(lambda m: '[TITLE](#)' if m[2][0] == '#' and m[1] in titles else f'[{m[1]}](#)', value)
    if isinstance(value, dict):
        return {k: normal(v, titles) for k, v in value.items() if k not in ('line', '_fmt')}
    if isinstance(value, list):
        return [normal(v, titles) for v in value]
    return value


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def core(b):
    """The part of a named item that the edit of Phase 4 must not touch: code, answers, the order of steps, the number of warnings."""
    t = b.get('t')
    if t == 'exercise':
        return [b[k] for k in ('type', 'lang', 'solution', 'starter', 'check', 'verify', 'stdin', 'page')]
    if t == 'checkpoint':
        return [[[o['ok'] for o in q['options']], q['answers']] for q in b['questions']]
    if t == 'project':
        return [x['id'] for x in b['blocks'] if x['t'] == 'h' and x['level'] == 3]
    if t == 'cmd':
        return [b['name'], b['syntax'], [x['f'] for x in b['flags']], [[x['code'], x.get('out') or ''] for x in b['examples']], len(b['gotchas']), len(b['notes'])]
    if t == 'widget':
        return b['args']
    return b['solution']      # a mission


def texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for v in value.values() if isinstance(value, dict) else value:
            yield from texts(v)


SEEN = {}      # (chapter as text, titles, fresh titles) -> its records; a check of a changed book reads only the changed chapters again


def items(book, titles, fresh=frozenset()):
    """One record for everything the reader can meet. Items with an ID are found again by it, the others by the hash of their content.

    titles are those of the old book. fresh are the ones that came later: a link whose text is one of them may have been updated after a
    retitle, or may always have read like that, so the record then has a hash for each case (`any`)."""
    titles, fresh, out = frozenset(titles), frozenset(fresh), []
    for part in [*({'chapters': [c], 'missions': []} for c in book['chapters']), {'chapters': [], 'missions': book['missions']}]:
        key = json.dumps(part, ensure_ascii=False), titles, fresh
        if key not in SEEN:
            SEEN[key] = records(part, titles, fresh)
        out += SEEN[key]
    return out


def records(book, titles, fresh):
    out = []

    def add(kind, key, b, ch, sec, text, parent=''):
        doubtful = sorted({m[1] for t in texts(b) for m in LINK.finditer(t) if m[2][0] == '#' and m[1] in fresh})[:3] if fresh else []
        marks = [digest([kind, normal(b, titles | set(some))]) for n in range(len(doubtful) + 1) for some in itertools.combinations(doubtful, n)]
        named = {'hash': marks[0], 'core': digest(core(b))} if kind in NAMED else {}
        if kind == 'checkpoint':
            named['answers'] = [[[normal(o['text'], titles) for o in q['options'] if o['ok'] == right] for right in (True, False)] for q in b['questions']]
        out.append({'kind': kind, 'key': key or marks[0], 'ch': ch, 'sec': sec, **named, 'text': text if named or kind == 'warning' else text[:80],
                    **({'in': parent} if parent else {}), **({'any': marks} if doubtful else {})})

    def visit(blocks, ch, sec, parent=''):
        for b in blocks:
            t = b['t']
            if t == 'h' and b['level'] == 2 and not parent:
                sec = b['id']
            text = text_of([b])
            if t in ('exercise', 'checkpoint', 'project'):
                add(t, b['id'], b, ch, sec, text, parent)
                for part in ('task', 'why', 'blocks'):
                    visit(b.get(part, []), ch, sec, f"{t} {b['id']}")
            elif t == 'cmd':
                add('card', f"{card_id(b)} {b['name']}", b, ch, sec, text, parent)
                visit(b['how'], ch, sec, f"card {card_id(b)} {b['name']}")
            elif t == 'widget':
                puzzle = b['name'] == 'bitgrid'
                add('puzzle' if puzzle else 'lab', b['args']['id'] if puzzle else '', b, ch, sec, text, parent)
            elif t in ('code', 'table'):
                add(t, '', b, ch, sec, text, parent)
            elif t == 'callout':
                add('warning' if b['kind'] in LOCKED else 'callout', '', b, ch, sec, text, '' if b['kind'] in LOCKED else parent)
                visit(b['blocks'], ch, sec, parent or 'callout')
            elif not parent and t in ('p', 'ul', 'ol', 'anatomy'):
                # inside a box, an exercise or a card the text belongs to that item
                add({'p': 'paragraph', 'ul': 'list', 'ol': 'list'}.get(t, t), '', b, ch, sec, text)

    for c in book['chapters']:
        visit(c['blocks'], c['id'], '')
    for m in book['missions']:
        add('mission', m['id'], m, m['ch'], '', f"{m['title']}\n{m['goal']}\n{m['hint']}\n{m['solution']}")
    for c in book['chapters']:
        for t in c['terms']:
            out.append({'kind': 'term', 'key': term_key(t['term']), 'ch': c['id'], 'sec': '', 'hash': digest(normal(t['def'], titles)), 'text': f"{t['term']}: {t['def']}"})
    return out


def term_key(term):
    """`stream (Node.js)` and `stream (media)` are both still an entry for `stream`."""
    return re.sub(r'\s*\([^()]*\)$', '', term).strip().casefold() or term.casefold()


def walk(blocks):
    for b in blocks:
        yield b
        if isinstance(b.get('blocks'), list):
            yield from walk(b['blocks'])


def routes(book):
    """Every place of the book a link can lead to: chapters, headings, cards, labs with a title, exercises, checkpoints, projects."""
    out = {}
    for c in book['chapters']:
        out[c['id']] = c['title']
        for b in walk(c['blocks']):
            if b.get('id'):
                out[f"{c['id']}/{b['id']}"] = str(b.get('text') or b.get('title') or b.get('name') or '')
            if b['t'] == 'cmd':
                out[f"{c['id']}/{card_id(b)}"] = b['name']
            if b['t'] == 'widget' and lab_id(b):
                out[f"{c['id']}/{lab_id(b)}"] = str(b['args']['title'])
    return out


def snapshot(book, name, commit):
    found = items(book, set(titles_of(book).values()))
    count = collections.Counter(i['kind'] for i in found)
    keys = {k: c['id'] for c in book['chapters'] for k in item_ids(c)}
    blocks = [b for c in book['chapters'] for b in c['blocks']]
    top = [b for b in blocks if b['t'] == 'callout' and b['kind'] in LOCKED]
    totals = {'chapters': len(book['chapters']), 'parts': len(book['parts']), 'main sections': sum(b['t'] == 'h' and b['level'] == 2 for b in blocks),
              'practice items': sum(count[k] for k in ('exercise', 'checkpoint', 'project')), 'progress keys': len(keys),
              'missions': count['mission'], 'puzzles': count['puzzle'], 'cards': sum(b['t'] == 'cmd' for b in blocks), 'cards with those in projects': count['card'],
              'locked boxes': len(top), 'locked boxes with those in projects': count['warning'], 'places': len(routes(book)),
              'terms': len({i['key'] for i in found if i['kind'] == 'term'}), 'definitions': count['term'],
              **{kind + 's': count[kind] for kind in ('lab', 'code', 'table', 'callout', 'list', 'paragraph')}}
    return {'name': name, 'commit': commit, 'totals': totals, 'progress': keys, 'values': book['values'], 'routes': routes(book),
            'titles': sorted(set(titles_of(book).values())), 'items': found}


def write_snapshot(base, path):
    """One item per line, so that two snapshots can be compared with git diff."""
    head = {k: v for k, v in base.items() if k != 'items'}
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(head, ensure_ascii=False, indent=1)[:-2] + ',\n "items": [\n  ')
        f.write(',\n  '.join(json.dumps(i, ensure_ascii=False) for i in base['items']) + '\n ]\n}\n')


def read_snapshot(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


# ---------------------------------------------------------------------------------------------------------------- check
def is_project(ident):
    """A project of its own: the maps and introductions of the project parts are not."""
    return ident.startswith(('pr-', 'itp-')) and ident not in ('pr-map', 'itp-intro') or ident in ('capstone', 'web-capstone')


def short(text, n=90):
    text = ' '.join(text.split())
    return text if len(text) <= n else text[:n - 1] + '…'


def cell(text):
    """A text the way it stands in one cell of a table."""
    return ' '.join(text.split())


def progress_lost(book, base, ledger):
    """The keys under which readers have ticked something off that the new book does not know any more."""
    gone = {(r['kind'], r['item']) for r in ledger if r['action'] != 'changed'}
    keys = {k for c in book['chapters'] for k in item_ids(c)}
    for key, ch in base['progress'].items():
        if key not in keys and not any((kind, key.split('#')[0]) in gone for kind in ('exercise', 'checkpoint', 'project')):
            yield f'progress {key} ({ch}): readers who finished it lose their tick'


def swapped(old, new):
    """Questions in which an option that was wrong is right now, or the other way round."""
    return any(set(b[0]) & set(a[1]) - set(a[0]) or set(b[1]) & set(a[0]) - set(a[1]) for a, b in zip(old['answers'], new['answers']))


def lost(book, base, phase, ledger, approved, now):
    """Everything of the old book that is neither in the new one nor in the ledger, and every item with an ID whose content is another."""
    have = collections.defaultdict(list)
    for i in now:
        for key in [i['key']] if i['kind'] in NAMED or i['kind'] == 'term' else i.get('any', [i['key']]):
            have[i['kind'], key].append(i)
    was = collections.defaultdict(list)
    for i in base['items']:
        was[i['kind'], i['key']].append(i)
    rows = collections.Counter((r['kind'], r['item']) for r in ledger if r['action'] != 'changed')
    changed = {(r['kind'], r['item']) for r in ledger if r['action'] == 'changed'}
    present = {f"{kind} {key}" for kind, key in have}
    titles = set(base['titles']) | set(titles_of(book).values())
    same = lambda text: cell(normal(text, titles))
    new_boxes = [i for i in now if i['kind'] == 'warning' and not any(('warning', key) in was for key in i.get('any', [i['key']]))]
    free = collections.Counter(same(i['text']) for i in new_boxes)       # approved texts are taken from here, one box for each line
    for (kind, key), old in was.items():
        if kind in REWRITTEN and phase >= 4:
            continue
        # what stood in an exercise, a project or a card that is gone is reported with that item
        old = [i for i in old if i.get('in', 'callout') == 'callout' or i['in'] in present]
        cur = have.get((kind, key), [])
        where = ', '.join(dict.fromkeys(i['ch'] + ('/' + i['sec'] if i['sec'] else '') for i in old))
        gone = len(old) - len(cur)
        if kind == 'warning':
            for box, text in approved:
                if box == key and gone > 0:
                    if text == DELETED:
                        gone -= 1
                    elif free[same(text)]:
                        free[same(text)] -= 1
                        gone -= 1
            if gone > 0:
                close = difflib.get_close_matches(old[0]['text'], [i['text'] for i in new_boxes], 1, 0.6)
                yield f"warning {key} ({where}): a locked box has changed or is gone: {short(old[0]['text'])}" + (' NOW: ' + cell(close[0]).replace('|', '\\|') if close else '')
        elif kind == 'term':
            if not cur and not rows[kind, key]:
                yield f"term {key} ({where}): no chapter defines it any more"
            elif cur and phase < 4 and (kind, key) not in changed and {i['hash'] for i in cur} - {i['hash'] for i in old} and {i['hash'] for i in old} - {i['hash'] for i in cur}:
                yield f"term {key} ({where}): its definition has changed: {short(old[0]['text'])}"
        elif gone > rows[kind, key]:
            yield f"{kind} {key} ({where}): " + (f'{gone} of {len(old)} are gone' if len(old) > 1 else 'is gone') + f" and not in the ledger: {short(old[0]['text'])}"
        elif kind in NAMED and cur and (kind, key) not in changed:
            allowed = [{i['core']} if phase >= 4 else set(i.get('any', [i['hash']])) for i in cur]
            before = {i['core' if phase >= 4 else 'hash'] for i in old}
            # a card that stands once instead of twice has to be one of the two
            if not all(marks & before for marks in allowed) or gone <= 0 and before - set().union(*allowed):
                yield f"{kind} {key} ({where}): " + ('its steps have changed' if kind == 'project' and phase >= 4 else 'its content has changed' + (' (steps, text or code)' if kind == 'project' else ''))
            elif kind == 'checkpoint' and swapped(old[0], cur[0]):
                yield f"{kind} {key} ({where}): its content has changed: an answer that was wrong is right now, or the other way round"
    yield from progress_lost(book, base, ledger)


def ledger_rows(book, bases, ledger, now):
    if not ledger:
        return
    known = collections.Counter()
    for base in bases:
        known |= collections.Counter((i['kind'], i['key']) for i in base['items'])
    now = collections.Counter((i['kind'], key) for i in now for key in i.get('any' if i['kind'] not in NAMED else '', [i['key']]))
    live = routes(book)
    given = collections.Counter((r['kind'], r['item']) for r in ledger if r['action'] != 'changed')
    for n, r in enumerate(ledger, 2):
        name, item = f"ledger line {n} ({r['kind']} {r['item']})", (r['kind'], r['item'])
        if r['action'] not in ACTIONS:
            yield f"{name}: the action {r['action']!r} is not one of {', '.join(ACTIONS)}"
        if not (r['reason'] or '').strip():
            yield f'{name}: no reason'
        if r['kind'] == 'warning':
            yield f'{name}: a warning box needs an answer in locked-changes.md, not a ledger line'
        if item not in known:
            yield f'{name}: the baseline has no such item'
        elif r['action'] == 'changed':
            if r['kind'] not in (*NAMED, 'term'):
                yield f"{name}: only something with an ID can be \"changed\"; the old {r['kind']} is merged or dropped"
        elif now[item] + (given[item] if r['kind'] != 'term' else known[item]) > known[item]:
            yield f'{name}: it is still in the book'
        if r['action'] == 'merged' and not r['to']:
            yield f'{name}: merged, but the column "to" does not say where'
        if r['to'] and r['to'] not in live:
            yield f"{name}: there is no place {r['to']}"


def announced(text):
    """The chapter that a closing paragraph calls the next one. '' if no word says so."""
    link = r'\[[^\]]*\]\(#([\w-]+)(?:/[\w-]*)?\)'
    m = re.search(r'(?i:\[(?:the )?next chapter\])\(#([\w-]+)', text) or re.search(link + r',? (?:which is )?the next chapter', text) or re.search(r'\bNext\b.*?' + link, text, re.S) or re.search(r'\bnext\b(?! to\b).*?' + link, text, re.S)
    return m[1] if m else ''


def closing(book):
    """The last paragraph of a chapter announces the chapter that really comes next. A project box after it does not count."""
    for c, after in zip(book['chapters'], book['chapters'][1:]):
        if 'ref' in (c['part'], after['part']):
            continue
        said = next((b['text'] for b in reversed(c['blocks']) if b['t'] == 'p'), '')
        name, tail = announced(said), short('…' + said[-110:], 120)
        if name and name != after['id']:
            yield f"next {c['id']}: the closing paragraph announces {name}, but {after['id']} comes next: {tail}"
        elif not name and after['id'] not in re.findall(r'\]\(#([\w-]+)[)/]', said):
            yield f"next {c['id']}: the closing paragraph does not link to {after['id']}, which comes next: {tail}"


def listings(book):
    by_id, where, names = {c['id']: c for c in book['chapters']}, collections.defaultdict(list), dict(book['parts'])
    for part, groups in book['also'].items():
        for idents in groups.values():
            for ident in idents:
                if ident not in by_id or part not in names:
                    yield f'also {part}/{ident}: unknown part or chapter'
                    continue
                if by_id[ident]['part'] == part:
                    yield f'also {ident}: listed twice in its own part {part}'
                where[ident].append(part)
    for ident, parts in where.items():
        if len(parts) > 1:
            yield f"also {ident}: listed in two other parts or more: {', '.join(parts)}"
    boxes = collections.defaultdict(list)
    for c in book['chapters']:
        if c['part'] not in ('proj', 'field'):
            for b in c['blocks']:
                if b['t'] == 'callout' and b['kind'] == 'try' and b['title'].startswith('Project'):
                    for ident in set(re.findall(r'\]\(#([\w-]+)[)/]', json.dumps(b))):
                        boxes[ident].append(c)
    for c in book['chapters']:
        if is_project(c['id']):
            found = boxes[c['id']]
            if len(found) != 1:
                yield f"box {c['id']}: {len(found)} chapters end with a box for this project instead of one" + (': ' + ', '.join(x['id'] for x in found) if found else '')
            elif found[0]['part'] not in where[c['id']]:
                yield f"box {c['id']}: the box stands in {found[0]['id']} ({found[0]['part']}), but the project is also listed in {', '.join(where[c['id']]) or 'no other part'}"


def redirected(book, base, redirects):
    """Every place of the old book still opens the same content.

    IDs are permanent, so content that has moved is found by its ID, and its redirect has to lead there. The redirect of a chapter alone
    is enough only for places that have the same ID in the new chapter: the readers then keep the section (Task 3.1)."""
    live, chapters = routes(book), {c['id'] for c in book['chapters']}
    homes = collections.defaultdict(list)
    for route in live:
        if '/' in route and route not in base['routes']:
            homes[route.split('/', 1)[1]].append(route)
    for old, new in redirects.items():
        if old in live:
            yield f'redirect {old}: the old place is still live'
        if new not in live:
            yield f'redirect {old}: leads to {new}, which does not exist'
    for old in base['routes']:
        if old in live:
            continue
        ident, _, place = old.partition('/')
        home = homes[place][0] if len(homes[place]) == 1 and place not in ('practice', 'glossary-and-next-steps') else ''   # every chapter has these, so the name says nothing about the content
        taken = {n for o, n in redirects.items() if o != old and o.partition('/')[2] == place}   # that place already is the home of another old place
        if old in redirects:
            if home and redirects[old] != home and home not in taken:
                yield f'redirect {old}: leads to {redirects[old]}, but what stood there stands in {home}'
        elif not (place and ident not in chapters and f"{redirects.get(ident, '').split('/')[0]}/{place}" in live):
            yield f'redirect {old}: this place of the old book is gone and has no redirect' + (f'; it stands in {home} now' if home else '')


def twice_defined(book):
    where = collections.defaultdict(list)
    for c in book['chapters']:
        for t in c['terms']:
            where[t['term'].strip().casefold()].append(c['id'])
    for term, chapters in where.items():
        if len(chapters) > 1:
            yield f"term {term}: defined {len(chapters)} times: {', '.join(chapters)}"


def needs(book):
    place = {c['id']: i for i, c in enumerate(book['chapters'])}
    for c in book['chapters']:
        for ident in c.get('needs', []):
            if place.get(ident, len(place)) >= place[c['id']]:
                yield f"needs {c['id']}: {ident} " + ('comes later in the book' if ident in place else 'does not exist')


def check(book, base, phase, ledger=(), redirects=None, approved=(), later=None):
    """later is the snapshot taken after Phase 3. From Phase 4 on, what it holds is protected like the old book."""
    now = items(book, set(base['titles']), set(titles_of(book).values()) - set(base['titles']))
    bases = [base, later] if later and phase >= 4 else [base]
    found = [*lost(book, base, phase, ledger, approved, now), *ledger_rows(book, bases, ledger, now)]
    for more in bases[1:]:
        now = items(book, set(more['titles']), set(titles_of(book).values()) - set(more['titles']))
        found += [f"{line} (since {more['name']})" for line in lost(book, more, phase, ledger, approved, now) if line not in found]
    if phase >= 2:
        found += [*closing(book), *listings(book)]
    if phase >= 3:
        found += redirected(book, base, redirects or {})
    if phase >= 4:
        found += [*twice_defined(book), *needs(book)]
    return found


def read_ledger():
    with open(os.path.join(ROOT, DOCS, 'ledger.csv'), encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise SystemExit('ledger.csv must have the columns ' + ','.join(COLUMNS))
        return list(reader)


def read_approved(folder=None):
    """[(box, new text)] for every line of locked-changes.md whose answer starts with yes."""
    out = []
    with open(os.path.join(folder or os.path.join(ROOT, DOCS), 'locked-changes.md'), encoding='utf-8') as f:
        for line in f:
            if line.startswith('|') and not re.match(r'\|\s*(Box|-+)\s*\|', line):
                cells = [x.strip().replace('\\|', '|') for x in re.split(r'(?<!\\)\|', line.strip())[1:-1]]
                if len(cells) != 6:
                    raise SystemExit(f'locked-changes.md: {len(cells)} cells instead of 6 (write \\| for a | in a text): {line.strip()[:120]}')
                if cells[5].lower().startswith('yes'):
                    out.append((cells[0].strip('`'), cells[3]))
    return out


# ---------------------------------------------------------------------------------------------------------------- facts
UNIT = (r'%|°C?|[KMGT]i?B(?:/s)?|[kMGT]?bit/s|[KMGT]bps|[kMG]?Hz|dBm?i?|[mµn]?s|ms|[kcmµn]?m|[km]?V|m?A|m?W|kg|g|bits?|bytes?|octets?|seconds?|minutes?|hours?|days?|weeks?|'
        r'months?|years?|times|characters?|digits?|lines?|packets?|hops?|cores?|users?|requests?|euros?|dollars?')
FACTS = [('link', re.compile(r'\]\(([^)\s]+)\)')),
         ('code', re.compile(r'`([^`\n]+)`')),
         ('address', re.compile(r'(https?://[^\s)>\]"\']+|\b\d{1,3}(?:\.\d{1,3}){3}(?:/\d+)?(?::\d+)?|\b[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5}\b|\b[\w.+-]+@[\w-]+\.[\w.]+\w)')),
         ('file', re.compile(r'(?<![\w/])((?:~|\.{1,2})?/?(?:[\w.-]+/)*[\w-]+\.(?:py|js|mjs|ts|mts|tsx|json|txt|log|csv|html?|css|sh|zsh|ya?ml|toml|md|pcapng|pcap|conf|plist|pem|key|crt|db|sqlite|sql|xml|tar|gz|zip|png|jpe?g|lua|tf|pkg|dmg|icns|env))\b')),
         # every word with a digit in it, with its unit: 8080, 30 seconds, −70 dBm, 10-20 ms, AES-128, IPv4, 802.11ac, v3.12, 0x1F
         ('number', re.compile(r'(?<!\w)((?:[−–-](?=\d))?(?:\w+[-–./:,+])*\w*\d\w*(?:[-–./:,+]\w+)*(?:\s?(?:' + UNIT + r')(?!\w))?)')),
         ('number', re.compile(r'\b((?:one\s(?:' + UNIT + r')|(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|sixteen|twenty|thirty|forty|fifty|sixty|hundred|thousand|million|billion|half|twice|'
                                r'double|triple)(?:\s(?:' + UNIT + r'))?)(?!\w))', re.I))]


def facts_in(blocks):
    """What an edit must not lose: {(kind, fact): count}, the number of words, and the sentences for the limiting words."""
    count, prose = collections.Counter(), []
    for b in blocks:
        if b['t'] == 'code':
            # spacing and the length of an arrow say nothing; whether the code is the same to the letter is what check looks at
            count.update(('command', re.sub(r'([─━═])\1+', r'\1', ' '.join(line.split()))) for line in b['code'].splitlines() if line.strip())
        else:
            prose.append(text_of([b]))
        for q in b['questions'] if b['t'] == 'checkpoint' else ():
            count.update(('answer', x) for x in [*(o['text'] for o in q['options'] if o['ok']), *q['answers']])
    text = rest = '\n'.join(prose)
    for kind, pattern in FACTS:
        count.update((kind, ' '.join(m[1].split())) for m in pattern.finditer(rest))
        rest = pattern.sub(' ] ' if kind == 'link' else ' ', rest)
    words = re.findall(r"[a-z]+(?:[’'][a-z]+)?", rest.lower())
    for w in words:
        w = 'not' if w == 'cannot' or re.search(r"n[’']t$", w) else w
        if w in LIMITS:
            count['word', w] += 1
    return count, len(re.findall(r'\S+', text_of(blocks))), re.split(r'(?<=[.!?:])\s+|\n+', text)


def says(sentence, word):
    return re.search(rf"\b{word}\b" + (r"|n[’']t\b|\bcannot\b" if word == 'not' else ''), sentence, re.I)


def around(chapter):
    """What the reader sees of a chapter outside its blocks, as sections: title, goals and one for each term."""
    say = lambda *said: [{'t': 'p', 'text': x} for x in said if x]
    out = {'(title)': say(chapter['title'], chapter.get('sub')), '(goals)': say(*chapter.get('goals') or [])}
    out.update({f"(term {t['term']})": say(t['def']) for t in chapter.get('terms') or []})
    return {name: blocks for name, blocks in out.items() if blocks}


def facts(old, new):
    """The findings, one line each, for two versions of one chapter."""
    was, now = dict(sections(old)) | around(old), dict(sections(new)) | around(new)
    key = lambda b: digest(normal(b, set()))
    marks = [{s: {key(b) for b in blocks} for s, blocks in side.items()} for side in (was, now)]
    left = {k: s for s in was for k in marks[0][s] - marks[1].get(s, set())}        # stood here and does not any more
    came = {k: s for s in now for k in marks[1][s] - marks[0].get(s, set())}        # stands here and did not before
    out = []
    for s, blocks in was.items():
        for b in blocks:
            if left.get(key(b)) == s and key(b) in came:
                name = short(next((x for x in lines(b) if x.strip()), b['t']), 60)
                out.append(f"{old['id']}/{s}: moved to {came[key(b)] or 'the opening'}: {name}")

    # a block that has moved unchanged is neither missing in one section nor new in the other
    old_side = {s: facts_in([b for b in blocks if not (left.get(key(b)) == s and key(b) in came)]) for s, blocks in was.items()}
    new_side = {s: facts_in([b for b in blocks if not (came.get(key(b)) == s and key(b) in left)]) for s, blocks in now.items()}
    gained = {s: new_side[s][0] - old_side.get(s, (collections.Counter(),))[0] for s in now}
    given = {s: old_side[s][0] - new_side.get(s, (collections.Counter(),))[0] for s in was}
    for s in dict.fromkeys([*was, *now]):
        at = f"{old['id']}/{s}" if s else f"{old['id']} (opening)"
        what, least = ('', 0.7) if s.startswith('(') else ('the section ', 0.9)      # a definition is short: a few words less mean nothing
        if s not in now:
            out.append(f'{at}: {what}is gone')
        if s not in was:
            out.append(f'{at}: {what}is new')
        a = old_side.get(s, (collections.Counter(), 0, []))
        b = new_side.get(s, (collections.Counter(), 0, []))
        for mark, diff, mine, theirs, elsewhere in (('missing', given.get(s, {}), a, b, gained), ('new', gained.get(s, {}), b, a, given)):
            for (kind, fact), n in diff.items():
                other = [x or 'the opening' for x in elsewhere if x != s and elsewhere[x][kind, fact]]
                hint = (' (now in ' if mark == 'missing' else ' (was in ') + ', '.join(other) + ')' if other else ''
                if kind == 'word':
                    context = [x for x in mine[2] if says(x, fact) and x not in theirs[2]]
                    out.append(f'{at}: {mark} "{fact}" ({a[0][kind, fact]} → {b[0][kind, fact]}){hint}: ' + ' / '.join(short(x, 140) for x in context[:3]))
                else:
                    out.append(f'{at}: {mark} {kind} {fact}' + (f' ({n} times)' if n > 1 else '') + hint)
        if s in now and s in was and b[1] < least * a[1]:
            out.append(f'{at}: {a[1]} → {b[1]} words, {round(100 - 100 * b[1] / a[1])}% less')
    return out


# ---------------------------------------------------------------------------------------------------------------- the tables of the plan
SOURCE = {}      # which file the last table came from, by its first column


def table(*columns, must=False):
    """(header, rows) of the table that has these columns, the first of them first. The blueprint's table wins, if it has one. With must,
    a blueprint without it stops the tool, because PLAN.md would then give the old answer without a word."""
    for name in ('BLUEPRINT.md', 'PLAN.md'):
        if not os.path.exists(os.path.join(ROOT, DOCS, name)):
            continue
        block = []
        for line in [*rd(f'{DOCS}/{name}').splitlines(), '']:
            if line.startswith('|'):
                block.append([c.strip() for c in line.strip().strip('|').split('|')])
            elif block:
                if block[0][0] == columns[0] and set(columns) <= set(block[0]):
                    SOURCE[columns[0]] = name
                    return block[0], block[2:]
                block = []
        if must and name == 'BLUEPRINT.md':
            raise SystemExit(f'BLUEPRINT.md has no table with the columns {", ".join(columns)}. It replaces section 4 of PLAN.md, so it needs one')
    raise SystemExit(f'neither BLUEPRINT.md nor PLAN.md has a table with the columns {", ".join(columns)}')


def chapters_in(cell):
    return re.findall(r'`([\w-]+)`', cell)


def plan_parts():
    """[(number, ID, title, {section: chapters})] in the target order. Chapters outside a section stand under ''."""
    out = []
    head, rows = table('Part', 'ID', 'Title', 'Order', must=True)
    for number, ident, title, order in ([row[head.index(name)] for name in ('Part', 'ID', 'Title', 'Order')] for row in rows):
        groups, name = collections.OrderedDict(), ''
        for line in order.split('<br>'):
            m = re.match(r'\*\*(.+?):\*\*\s*', line)
            name = m[1] if m else name
            groups.setdefault(name, []).extend(chapters_in(line))
        out.append((int(number), ident.strip('`'), title, groups))
    return out


def target_order():
    return [c for *_, groups in plan_parts() for chapters in groups.values() for c in chapters]


def units():
    """{unit: chapters}. A unit is written as "Part 2", "Parts 4 and 5" or "Networking: Seeing traffic, Connecting networks"."""
    parts, out = plan_parts(), {}
    head, rows = table('Unit', 'Chapters')
    for row in rows:
        for unit, what in ((row[i], row[i + 1]) for i, name in enumerate(head) if name == 'Unit'):      # two units in one line
            if not unit:
                continue
            found = []
            m = re.fullmatch(r'Parts? (\d+)(?: and (\d+))?', what)
            if m:
                found = [c for number, *_, groups in parts if str(number) in m.groups() for chapters in groups.values() for c in chapters]
            else:
                short_title, _, names = what.partition(': ')
                groups = next((g for _, _, title, g in parts if title.startswith(short_title)), {})
                left = names
                for name in sorted(filter(None, groups), key=len, reverse=True):    # a section title may contain a comma
                    if name in left:
                        left = left.replace(name, '', 1)
                        found += groups[name]
                for start in filter(None, (x.strip() for x in left.split(','))):    # "Testing" for "Testing and reporting"
                    full = [name for name in groups if name.startswith(start)]
                    if len(full) != 1:
                        raise SystemExit(f'unit {unit}: {short_title} has no section {start!r}')
                    found += groups[full[0]]
            if not found:
                raise SystemExit(f'unit {unit}: nothing matches {what!r}')
            out[unit] = [c for c in target_order() if c in found]
    return out


def groups():
    head, rows = table('Group', 'Chapters')
    return {row[0].split()[0]: chapters_in(row[head.index('Chapters')]) for row in rows}


# ---------------------------------------------------------------------------------------------------------------- unit-check
def unit_check(branch, base=None, root=ROOT, names=None, old=None):
    """What a unit branch changed and may not change."""
    m = re.fullmatch(r'(?:.*/)?unit/((?:[UG])?\d+)([a-z]?)', branch)
    names = names or {**units(), **groups()}
    unit = m and (m[1] if m[1] in names else 'U' + m[1])
    if not m or unit not in names:
        return [f'{branch}: no unit or merge group has this name; expected unit/U05, unit/U05a or unit/G02']
    name, mine = unit + m[2], set(names[unit])
    if base is None:
        known = git('for-each-ref', '--format=%(refname:short)', root=root).split()
        base = next((r for r in ('restructure/v2', 'origin/restructure/v2') if r in known), None)
        if base is None:
            raise SystemExit('unit-check: there is no restructure/v2 here; name the commit of the lead with --base')
    start = git('merge-base', base, branch, root=root)
    out = []
    if old and start != git('rev-parse', base + '^{commit}', root=root) and subprocess.run(['git', '-C', root, 'merge-base', '--is-ancestor', start, old], capture_output=True).returncode == 0:
        out.append(f'{branch}: starts from the old book ({start[:7]}), not from {base}. The work has to be done again on the right commit')

    def show(ref, path):
        r = subprocess.run(['git', '-C', root, 'show', f'{ref}:{path}'], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else ''

    own = {f'{DOCS}/notes/{name}.json', f'{DOCS}/notes/{name}.csv', f'{DOCS}/changes/{name}.md', f'{DOCS}/audit/{name}.md'}
    ids = lambda ref, path: set(re.findall(r"\bchapter\(\s*['\"]([\w-]+)['\"]", show(ref, path)))
    changed = git('diff', '--name-only', '--no-renames', start, branch, root=root).splitlines()
    if not changed:
        out.append(f'{branch}: nothing is committed on it since {start[:7]}')
    for path in changed:
        chapter = None
        if m := re.fullmatch(r'data/base/([\w-]+)\.json', path):
            chapter = {m[1]}
        elif re.fullmatch(r'chapters/ch_\w+\.py', path):
            chapter = ids(start, path) | ids(branch, path)
        elif m := re.fullmatch(r'data/blocks/([\w-]+)\.json', path):
            r = subprocess.run(['git', '-C', root, 'grep', '-lE', rf"BLOCKS\([[:space:]]*['\"]{m[1]}['\"]", branch, '--', 'chapters'], capture_output=True, text=True)
            chapter = {x for reader in r.stdout.splitlines() for x in ids(branch, reader.split(':', 1)[1])}
            if not chapter:
                out.append(f'{path}: no chapter reads these blocks')
                continue
        elif path in own:
            continue
        if chapter is None:
            hint = '; the lead runs test/blocks.py --update' if path == 'data/outcache.json' else ''
            out.append(f'{path}: a unit branch commits its chapters and its notes, nothing else{hint}')
        elif not chapter or chapter - mine:
            out.append(f"{path}: {', '.join(sorted(chapter - mine)) or 'this chapter'} does not belong to {name}")
    return out


# ---------------------------------------------------------------------------------------------------------------- audit and concepts
def audit(book, folder):
    said, out = collections.defaultdict(dict), []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not name.endswith('.md'):
            continue
        with open(os.path.join(folder, name), encoding='utf-8') as f:
            chapter = None
            for line in f:
                if line.startswith('## '):          # "## Consolidation map" ends the last chapter
                    m = re.match(r'## ([\w-]+):', line)
                    chapter = m and m[1]
                elif chapter and line.startswith('|'):
                    cells = [c.strip() for c in line.strip()[1:].split('|')]
                    if len(cells) >= 3 and cells[0] != 'Section' and not cells[0].startswith('--'):
                        said[chapter][cells[0].strip('`')] = (cells[1].strip('`').lower(), cells[2], name)
    live = {c['id']: [s for s, _ in sections(c) if s] for c in book['chapters']}
    for ident, idents in live.items():
        for sec in idents:
            verdict, note, name = said[ident].get(sec, (None, '', ''))
            if verdict is None:
                out.append(f'{ident}/{sec}: no verdict')
            elif verdict not in VERDICTS:
                out.append(f'{ident}/{sec}: unknown verdict {verdict!r} in {name}')
            elif verdict in NEEDS_NOTE and not note:
                out.append(f'{ident}/{sec}: {verdict} needs a note in {name}')
    for ident, rows in said.items():
        out += [f'{ident}/{sec}: {rows[sec][2]} has a verdict for a section that does not exist' for sec in rows if sec not in live.get(ident, [])]
    return out


WORD = re.compile(r"[^\W_]+(?:[-'’./+#][^\W_]+)*[+#]*")


def stem(word):
    return word[:-1] if len(word) > 3 and word.endswith('s') and not word.endswith('ss') else word


def prose(blocks):
    """The text of blocks without code and addresses: `switch` in a program and `https` in a link are not the terms of that name."""
    text = LINK.sub(lambda m: m[1], text_of([b for b in blocks if b['t'] != 'code']))
    return re.sub(r'https?://\S+', ' ', text)


def concepts(book, order):
    """{term: where it is defined, where it first appears, where it is explained}, reading the chapters in the target order."""
    by_id = {c['id']: c for c in book['chapters']}
    chapters = [by_id[i] for i in order if i in by_id] + [c for c in book['chapters'] if c['id'] not in order]
    out, starts = {}, collections.defaultdict(list)
    for c in chapters:
        for t in c['terms']:
            entry = out.setdefault(t['term'].casefold(), {'term': t['term'], 'defined': [], 'first': '', 'explained': '', 'uses': {}})
            entry['defined'].append(c['id'])
    for name in out:
        words = tuple(stem(w) for w in WORD.findall(name))
        if words:
            starts[words[0]].append((words, name))
    for c in chapters:
        for sec, blocks in sections(c):
            written = WORD.findall(prose(blocks))
            words = [stem(w.casefold()) for w in written]
            bold = ' '.join(re.findall(r'\*\*([^*]+)\*\*', text_of(blocks, False)) + [b['text'] for b in blocks if b['t'] == 'h']).casefold()
            place = f"{c['id']}/{sec}" if sec else c['id']
            for i, w in enumerate(words):
                for wanted, name in starts.get(w, ()):
                    # MAC is not the Mac, and REST is not the rest
                    if tuple(words[i:i + len(wanted)]) == wanted and not (out[name]['term'].isupper() and not w[:2].isdigit() and not written[i][:2].isupper()):
                        entry = out[name]
                        entry['first'] = entry['first'] or place
                        entry['uses'][c['id']] = entry['uses'].get(c['id'], 0) + 1
                        if c['id'] == entry['defined'][0] and (not entry['explained'] or name in bold and not entry.get('sure')):
                            entry['explained'], entry['sure'] = place, name in bold
    for entry in out.values():
        entry.pop('sure', None)
        entry['first'] = entry['first'] or entry['defined'][0]
        entry['explained'] = entry['explained'] or entry['defined'][0]
    rank = {c['id']: i for i, c in enumerate(chapters)}
    for entry in out.values():
        entry['early'] = [i for i in entry['uses'] if rank[i] < rank[entry['defined'][0]]]
        entry['uses'] = sum(entry['uses'].values())
    return dict(sorted(out.items()))


# glossary terms of one field that are everyday words in every other text
EVERYDAY = set('this never open build page plan rest task collection feature finding image engine power promise state site tag window valid origin listen trace key value'.split())


def brief(unit):
    """What the scripts know about the chapters of a unit, in the target order. The lists are made by word matching: a reviewer checks them."""
    import consistency as C
    order, book_ = target_order(), {c['id']: c for c in load()['chapters']}
    rank, mine, out = {c: i for i, c in enumerate(order)}, units()[unit], []
    with open(os.path.join(ROOT, DOCS, 'concepts.json'), encoding='utf-8') as f:
        known = json.load(f)
    say = out.append
    first = min(rank[c] for c in mine)
    say(f"# Brief for {unit}: {', '.join(mine)}\n\n## What the student has read before this unit, in this order\n")
    for number, _, title, groups_ in plan_parts():
        before = [c for chapters in groups_.values() for c in chapters if rank[c] < first]
        if before:
            say(f"- Part {number}, {title}: {', '.join(before)}")
    say('\n## Rows of the plan that name these chapters\n')
    for name in ('BLUEPRINT.md', 'PLAN.md'):
        if os.path.exists(os.path.join(ROOT, DOCS, name)):
            for line in rd(f'{DOCS}/{name}').splitlines():
                if re.match(r'\| [CSD]\d+ \|', line) and any(re.search(rf'`{re.escape(c)}[`/]', line) for c in mine):
                    say('- ' + line.strip('| '))
            break
    turned, into = collections.defaultdict(list), collections.defaultdict(list)
    for ch, target, around_ in C.turned(order):
        turned[ch].append(f'- #{target}: …{short(around_, 170)}…')
    for ch, _, target, _ in C.links():
        into[target.split('/')[0]].append((ch, target))
    for ident in mine:
        say(f'\n## {ident}\n')
        if ident not in book_:
            say('Not in the book yet: Phase 2 or 3 makes it. It gets no record.')
            continue
        c, before, after = book_[ident], order[max(0, rank[ident] - 1)], next((x for x in order[rank[ident] + 1:] if x in book_), '')
        ends = [b['text'].strip() for b in c['blocks'] if b['t'] == 'p'][-2:]
        say(f"Stated: {c['time']} minutes, {c['level']}. Before it: {before}. After it: {after or 'nothing'}.")
        picture = next((b['args']['cap'] for b in c['blocks'] if b['t'] == 'widget' and b['name'] == 'art'), '')
        say(f"Caption of the opening picture: {picture or 'none'}")
        if before in book_ and before != ident:
            say(f"Last paragraph of {before}: {[b['text'] for b in book_[before]['blocks'] if b['t'] == 'p'][-1].strip()}")
        say(f"The one before its own last paragraph: {ends[0]}\nIts own last paragraph: {ends[-1]}")
        early = [f"{v['term']} ({v['defined'][0]})" for k, v in known.items() if ident in v['early'] and k not in EVERYDAY]
        say('\nTerms in the text whose glossary entry stands only in a later chapter; the text may explain them itself:\n' + (', '.join(early) or 'none'))
        shared = [f"{v['term']}: also {', '.join(d for d in v['defined'] if d != ident)}" for v in known.values() if ident in v['defined'] and len(v['defined']) > 1]
        say('\nTerms that this chapter defines and others define too:\n' + ('; '.join(shared) or 'none'))
        say('\nLinks that point back today and forward in the new order:\n' + ('\n'.join(turned[ident]) or 'none'))
        ahead = sorted({t.split('/')[0] for ch, _, t, _ in C.links() if ch == ident and rank.get(t.split('/')[0], -1) > rank[ident]} - {after}, key=rank.get)
        say('\nAll later chapters it links to: ' + (', '.join(ahead) or 'none'))
        say('\nLinks from other chapters to this one: ' + ('; '.join(f"{ch} ({'earlier' if rank[ch] < rank[ident] else 'later'}) to #{t}" for ch, t in into[ident] if ch != ident) or 'none'))
        phrases = [short(s[max(0, m.start() - 90):m.end() + 90], 200) for s in C.strings(c) for m in [*C.POSITION.finditer(s), *C.CLAIM.finditer(s)]]
        say('\nPhrases about position, or about what the reader has seen:\n' + ('\n'.join('- ' + p for p in phrases) or 'none'))
    return '\n'.join(out)


# ---------------------------------------------------------------------------------------------------------------- the commands
# Task 1.4: study time for somebody who reads the chapter and does what it asks. PACE is the amount for one minute, EACH the minutes for one.
# Command cards are for looking things up, and a project states its own time, so both count nothing here.
PACE = {'words': 200, 'code': 6}
EACH = {'run': 0.5, 'py': 12, 'js': 12, 'terminal': 5, 'think': 5, 'question': 1, 'lab': 5, 'poster': 1}
SHORT, LONG = 45, 180                           # rule 6
FREE = ('start', 'field', 'proj', 'ref')        # parts whose chapters may be shorter or longer
OUTSIDE = ('hardware',)                         # the placeholder


def minutes(blocks):
    total = 0
    for b in blocks:
        t = b['t']
        if t == 'code':
            total += sum(bool(x.strip()) for x in b['code'].splitlines()) / PACE['code'] + EACH['run'] * (b['lang'] in ('run', 'jsrun'))
        elif t == 'exercise':
            total += EACH[b['type']]
        elif t == 'checkpoint':
            total += EACH['question'] * len(b['questions'])
        elif t == 'widget':
            total += {'poster': EACH['poster'], 'art': 0}.get(b['name'], EACH['lab'])
        elif t == 'callout':
            total += minutes(b['blocks'])
        elif t not in ('cmd', 'project'):
            total += len(text_of([b]).split()) / PACE['words']
    return total


def in_fives(x):
    return max(5, 5 * round(x / 5))


def study_times(book):
    return {c['id']: in_fives(minutes(c['blocks'])) for c in book['chapters']}


def time_table(book):
    by_id, times = {c['id']: c for c in book['chapters']}, study_times(book)
    out, outliers = [], []
    for number, ident, title, groups_ in plan_parts():
        here = [c for chapters in groups_.values() for c in chapters if c in by_id]
        out.append(f"\nPart {number}, {title}: {sum(times[c] for c in here) / 60:.0f} hours (stated {sum(by_id[c].get('time') or 0 for c in here) / 60:.0f})")
        for c in here:
            wrong = ident not in FREE and c not in OUTSIDE and not SHORT <= times[c] <= LONG
            outliers += [f'{c} {times[c]}'] if wrong else []
            projects = sum(b['time'] or 0 for b in walk(by_id[c]['blocks']) if b['t'] == 'project')
            out.append(f"  {c:18} {times[c]:4}  stated {by_id[c].get('time') or 0:4}" + (f'  projects {projects}' if projects else '') + ('  OUTSIDE' if wrong else ''))
    out.append(f"\nOutside {SHORT} to {LONG} minutes ({len(outliers)}): {', '.join(outliers) or 'none'}")
    return '\n'.join(out)


def report(found, good):
    for line in found:
        print(line)
    print(f'{len(found)} problem(s)' if found else good)
    return int(bool(found))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('snapshot')
    p.add_argument('--name', default='baseline')
    p.add_argument('--at')
    p.add_argument('--force', action='store_true')
    p = sub.add_parser('read')
    p.add_argument('route', nargs='+')
    p.add_argument('--cards', action='store_true')
    sub.add_parser('concepts')
    sub.add_parser('audit')
    p = sub.add_parser('brief')
    p.add_argument('unit')
    p = sub.add_parser('time')
    p.add_argument('route', nargs='*')
    p = sub.add_parser('check')
    p.add_argument('--phase', type=int, default=6)
    p.add_argument('--terms', action='store_true')
    p = sub.add_parser('facts')
    p.add_argument('old')
    p.add_argument('new')
    p.add_argument('chapter')
    p = sub.add_parser('unit-check')
    p.add_argument('branch')
    p.add_argument('--base')
    args = parser.parse_args()
    baseline = os.path.join(ROOT, DOCS, 'baseline.json')

    if args.command == 'snapshot':
        path = os.path.join(ROOT, DOCS, args.name + '.json')
        if os.path.exists(path) and not args.force:
            raise SystemExit(f'{DOCS}/{args.name}.json exists. It is the proof of what the book was, so it is only replaced with --force')
        if args.at:
            book = load_at(args.at)
        else:
            if git('status', '--porcelain', '--', 'chapters', 'data'):
                raise SystemExit('snapshot: commit chapters/ and data/ first, because the snapshot names the commit it was taken from')
            book = {**load(), 'commit': git('rev-parse', 'HEAD')}
        base = snapshot(book, args.name, book['commit'])
        write_snapshot(base, path)
        for name, n in base['totals'].items():
            print(f'{n:6} {name}')
        print(f"wrote {DOCS}/{args.name}.json from {book['commit'][:7]}")
        return 0
    if args.command == 'read':
        by_id = {c['id']: c for c in load()['chapters']}
        for route in args.route:
            ident, _, sec = route.partition('/')
            if ident not in by_id:
                raise SystemExit(f'read: there is no chapter {ident}')
            found = dict(sections(by_id[ident]))
            if sec and sec not in found:
                raise SystemExit(f'read: {ident} has no main section {sec}; it has {", ".join(s for s in found if s)}')
            print(text_of(found[sec], args.cards) if sec else plain(by_id[ident], args.cards), end='\n\n')
        return 0
    if args.command == 'time':
        book = load()
        by_id = {c['id']: c for c in book['chapters']}
        for route in args.route:
            ident, _, sec = route.partition('/')
            found = dict(sections(by_id[ident])) if ident in by_id else {}
            if not found or sec and sec not in found:
                raise SystemExit(f'time: there is no {route}')
            print(f"{minutes(found[sec] if sec else by_id[ident]['blocks']):5.0f}  {route}")
        if not args.route:
            print(time_table(book))
        return 0
    if args.command == 'concepts':
        found = concepts(load(), target_order())
        with open(os.path.join(ROOT, DOCS, 'concepts.json'), 'w', encoding='utf-8') as f:
            f.write('{\n' + ',\n'.join(f' {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}' for k, v in found.items()) + '\n}\n')
        print(f"{len(found)} terms, {sum(len(v['defined']) > 1 for v in found.values())} defined more than once, {sum(bool(v['early']) for v in found.values())} used in a chapter before the one that defines them; order from {SOURCE['Part']}")
        return 0
    if args.command == 'brief':
        print(brief(args.unit))
        return 0
    if args.command == 'audit':
        return report(audit(load(), os.path.join(ROOT, DOCS, 'audit')), 'every main section has a verdict')
    if args.command == 'check':
        book = load()
        if args.terms:
            return report(list(twice_defined(book)), 'no term is defined twice')
        path = os.path.join(ROOT, 'data/redirects.json')
        redirects = json.loads(rd(path)) if os.path.exists(path) else {}
        phase3 = os.path.join(ROOT, DOCS, 'phase3.json')
        later = read_snapshot(phase3) if os.path.exists(phase3) else None
        found = check(book, read_snapshot(baseline), args.phase, read_ledger(), redirects, read_approved(), later)
        if args.phase >= 4 and not later:
            found.append('snapshot phase3: there is none, so nothing that Phase 3 has written is protected (snapshot --name phase3)')
        return report(found, f'check --phase {args.phase}: nothing is missing')
    if args.command == 'facts':
        found = []
        for name in (args.old, args.new):
            chapter = next((c for c in load_at(name)['chapters'] if c['id'] == args.chapter), None)
            if chapter is None:
                raise SystemExit(f'facts: {name} has no chapter {args.chapter}')
            found.append(chapter)
        for line in facts(*found):
            print(line)
        return 0
    return report(unit_check(args.branch, args.base, old=read_snapshot(baseline)['commit']), f'{args.branch}: only its own chapters and notes')


if __name__ == '__main__':
    sys.exit(main())
