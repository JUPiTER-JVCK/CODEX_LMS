#!/usr/bin/env python3
"""Everything that names a chapter, a title, a number or an address has to match the book. This checks all rows that section 7 of
docs/restructure/PLAN.md gives to a script, in one run.

usage: python3.12 tools/consistency.py                    (exit 1 if something does not match)
       python3.12 tools/consistency.py --rows M3,M18      only these rows
       python3.12 tools/consistency.py --list             also prints the places a person has to read (M5, M6)
       python3.12 tools/consistency.py --fix              repairs what needs no judgement, builds the book and checks again

Run it after tools/build.py. It needs npm ci, because it asks the terminal reader for its list of chapters. --fix rewrites link texts
that are an old title, the Welcome map, the generated tables and the counts. Only the lead runs it, because it writes dist/.
Not checked here: M7 (test/links.py --outside, from a normal internet connection), M10 (browser tests), and the rows that a person reads.
"""
import argparse
import collections
import functools
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import restructure as R  # noqa: E402
from add_v3_updates import NUMBERS  # noqa: E402
from build import toc  # noqa: E402

DOCS = 'docs/restructure'
REPO = r'github(?:usercontent)?\.com/JUPiTER-JVCK/CODEX_LMS/(?:(?:blob|tree|raw)/)?main/'
LEVELS = ('basics', 'core', 'intermediate', 'advanced')
UNWRITTEN = ('hardware',)      # D7: stays empty until Gotti writes it


# ---------------------------------------------------------------------------------------------------------------- what is compared
def rd(path):
    # some lab files only pretend to be text, so what cannot be read is replaced
    with open(os.path.join(ROOT, path), encoding='utf-8', errors='replace') as f:
        return f.read()


def run(*args):
    r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


@functools.cache
def book():
    return R.load()


@functools.cache
def base():
    return R.read_snapshot(os.path.join(ROOT, DOCS, 'baseline.json'))


@functools.cache
def lost():
    """What restructure.py misses, without the kinds that its own check is for."""
    return list(R.lost(book(), base(), 6, R.read_ledger(), R.read_approved(), R.items(book(), set(base()['titles']) | set(R.titles_of(book()).values()))))


@functools.cache
def redirects():
    path = 'data/redirects.json'
    return json.loads(rd(path)) if os.path.exists(os.path.join(ROOT, path)) else {}


@functools.cache
def contents():
    return toc(book(), book()['parts'])


@functools.cache
def live():
    """Every place a link may lead to, the pages the reader makes itself included."""
    places = set(R.routes(book())) | {s['id'] for s in contents()['special']}
    # src/engine.js gives the playground of a chapter this ID, and "Open in playground" jumps to it
    return places | {c['id'] + '/playground' for c in book()['chapters'] if any(b['t'] == 'widget' and b['name'] == 'playground' for b in R.walk(c['blocks']))}


@functools.cache
def files(*roots):
    """The text files under these folders, without anything that is generated or belongs to somebody else."""
    out = []
    for root in roots:
        if os.path.isfile(os.path.join(ROOT, root)):
            out.append(root)
        for folder, inside, names in os.walk(os.path.join(ROOT, root)):
            inside[:] = sorted(d for d in inside if d not in ('node_modules', '__pycache__', 'dist', 'build', 'vendor', '.build', 'new', 'corkami', 'posters', 'samples'))
            out += [os.path.relpath(os.path.join(folder, n), ROOT) for n in sorted(names) if re.search(r'\.(md|py|js|mjs|ts|tsx|swift|html|css|json|sh|txt|ya?ml|toml)$', n)]
    # the last two plant dead links and retired chapters to test the tools
    return [p for p in out if p not in ('data/redirects.json', 'data/outcache.json', 'src/ws-apex.js', 'src/ws-labs.js', 'test/consistency.py', 'test/restructure.py')]


OUTSIDE = ('README.md', 'docs/wiki', 'tools', 'test', 'src', 'labs', 'docker', 'apps', 'apple', 'packages', '.github')


def strings(value):
    """Every text of a chapter except its code, whose links are examples (as in test/links.py)."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k not in ('code', 'solution', 'starter', 'check', 'out', 'page'):
                yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


@functools.cache
def links():
    """(chapter, text of the link, target, the sentence around it)"""
    return [(c['id'], m[1], m[2], s[max(0, m.start() - 90):m.end() + 60]) for c in book()['chapters'] for s in strings(c) for m in re.finditer(r'\[([^\]]*)\]\(#([A-Za-z0-9/_-]+)\)', s)]


@functools.cache
def old_titles():
    """{chapter: titles it had before}: in the baseline, in later snapshots and in the last build."""
    out = collections.defaultdict(set)
    for path in glob.glob(os.path.join(ROOT, DOCS, '*.json')):
        with open(path, encoding='utf-8') as f:
            shot = json.load(f)
        if isinstance(shot, dict) and 'routes' in shot:
            for route, title in shot['routes'].items():
                if '/' not in route:
                    out[route].add(title)
    if os.path.exists(os.path.join(ROOT, 'dist/toc.json')):
        for c in json.loads(rd('dist/toc.json'))['chapters']:
            out[c['id']].add(c['title'])
    return out


def line_of(text, at):
    return text.count('\n', 0, at) + 1


# ---------------------------------------------------------------------------------------------------------------- the rows
def m1():
    code, said = run(sys.executable, 'test/links.py', '--static')
    if code:
        yield 'FAIL', next((x[5:] for x in said.splitlines() if x.startswith('FAIL')), said[-300:])


def stale():
    """Links in chapters and routes in documents that still carry a title the chapter no longer has."""
    now = {c['id']: c['title'] for c in book()['chapters']}
    retired = {t: c for c, titles in old_titles().items() if c not in now for t in titles}
    for ch, text, target, _ in links():
        ident = target.split('/')[0]
        if ident in now and text != now[ident] and (text in old_titles()[ident] or text in retired and text not in now.values()):
            yield ch, text, target, now[ident]
    for path in files('README.md', 'docs/wiki', 'labs'):
        if path.endswith('.md'):
            s = rd(path)
            for m in re.finditer(r' \(`#([\w-]+)`', s):
                for old in old_titles()[m[1]] - {now.get(m[1])} if m[1] in now else ():
                    # the new title may be the end of the old one, or the other way round: the longer one is what stands there
                    if s[:m.start()].endswith(old) and not (len(now[m[1]]) > len(old) and s[:m.start()].endswith(now[m[1]])):
                        yield path, old, m[1], now[m[1]]


def m2():
    for where, text, target, title in stale():
        yield 'FAIL', f'{where}: [{text}](#{target}) should say "{title}"'


def m3():
    known = {c['id'] for c in book()['chapters']} | {r for r in base()['routes'] if '/' not in r}
    for path in files(*OUTSIDE):
        s, found = rd(path), []
        if path.endswith('.md'):
            found += [(m.start(), m[1]) for m in re.finditer(r'`#([a-z][\w/-]*)`', s)]
        found += [(m.start(), m[1]) for m in re.finditer(r'(?<![\w&])#([a-z][a-z0-9-]*(?:/[\w-]+)?)', s) if m[1].split('/')[0] in known]
        if path.startswith('test/'):
            found += [(m.start(), m[1]) for m in re.finditer(r'''(?:BASE|PAGE) \+ ['"]([a-z][\w/-]*)['"]''', s)]
        for at, route in dict.fromkeys(found):
            if route not in live() and not route.endswith('-'):      # rfdev-nrf/cmd- is the start of an address made at run time
                yield 'FAIL', f'{path}:{line_of(s, at)}: #{route} leads nowhere'


def m4():
    for line in R.redirected(book(), base(), redirects()):
        yield 'FAIL', line.removeprefix('redirect ')


@functools.cache
def came_from():
    """(in which chapter of the old book a block stood, which old chapter a new one is made of). Moved text keeps its links, so they
    count from where it stood."""
    old = {r for r in base()['routes'] if '/' not in r}
    stood, homes_of = collections.defaultdict(set), collections.defaultdict(set)
    for i in base()['items']:
        stood[i['kind'], i['key']].add(i['ch'])
    for route in base()['routes']:
        if '/' in route:
            homes_of[route.split('/', 1)[1]].add(route.split('/')[0])
    titles = set(base()['titles'])
    fresh = set(R.titles_of(book()).values()) - titles

    def items(blocks, ch):
        return R.items({'chapters': [{'id': ch, 'blocks': blocks, 'terms': []}], 'missions': []}, titles, fresh)

    @functools.cache
    def mostly(ch):
        if ch in old:
            return ch
        found = collections.Counter(was for c in book()['chapters'] if c['id'] == ch for i in items(c['blocks'], ch) for was in stood.get((i['kind'], i['key']), ()))
        return found.most_common(1)[0][0] if found else ch

    def origin(block, ch, sec):
        first = next(iter(items([block], ch)), None)
        homes = set().union(*(stood.get((first['kind'], key), set()) for key in first.get('any', [first['key']]))) if first else set()
        if not homes and f'{ch}/{sec}' not in base()['routes'] and len(homes_of[sec]) == 1:
            homes = homes_of[sec]           # the text was edited, but its section is an old one
        return mostly(ch) if ch in homes or len(homes) != 1 else next(iter(homes))
    return origin, mostly


def turned(order):
    """Links that pointed back in the old book and point forward if the chapters stand in this order."""
    was = {r: i for i, r in enumerate(r for r in base()['routes'] if '/' not in r)}
    now = {c: i for i, c in enumerate(order)}
    origin, mostly = came_from()
    for c in book()['chapters']:
        for sec, blocks in R.sections(c):
            for b in blocks:
                for s in strings(b):
                    for m in re.finditer(r'\]\(#([\w/-]+)\)', s):
                        to = m[1].split('/')[0]
                        if c['id'] in now and now.get(to, -1) > now[c['id']] and was.get(mostly(to), len(was)) < was.get(origin(b, c['id'], sec), -1):
                            yield c['id'], m[1], s[max(0, m.start() - 90):m.end() + 60]


def m5():
    for ch, target, around in turned([c['id'] for c in book()['chapters']]):
        yield 'LOOK', f'{ch}: #{target} comes later now: …{R.short(around, 160)}…'


POSITION = re.compile(r'\b(?:(?:the |this |a )?(?:next|previous|preceding|following|earlier|later|last|first|coming) (?:\w+ )?(?:chapters?|parts?)|this part|(?:chapters?|parts?) (?:before|after|above|below|to come|that follows?) (?:this|it|that))\b', re.I)
CLAIM = re.compile(r'\byou(?:[’\']ve| have)?(?: already)? (?:saw|seen|built|met|learned)\b', re.I)


def m6():
    names = sorted({t for _, t in book()['parts']} | {'Foundations', 'The shell', 'shell', 'Learn to Code', 'Networking', 'Python', 'Data', 'Web', 'Servers', 'AI', 'Security', 'RF', 'Projects'}, key=len, reverse=True)
    part = re.compile(rf"\b(?:{'|'.join(map(re.escape, names))}) (?:part|chapters)\b", re.I)
    for c in book()['chapters']:
        for s in strings(c):
            for m in [*POSITION.finditer(s), *CLAIM.finditer(s), *part.finditer(s)]:
                yield 'LOOK', f"{c['id']}: {m[0]}: …{R.short(s[max(0, m.start() - 70):m.end() + 70], 160)}…"


def m8():
    for path in files(*OUTSIDE, 'chapters', 'data'):
        s = rd(path)
        found = [(m.start(), m[1]) for m in re.finditer(REPO + r'([^\s)"\'#?`<>\\]+)', s)]
        # `labs/projects/NAME/` stands for any project; ~/lab/ and https://…/labs/ are other places
        found += [(m.start(), m[1]) for m in re.finditer(r'(?<![\w/.~-])((?:labs|docker)/[\w./-]+)', s) if not re.search(r'/[A-Z]+(/|$)', m[1])]
        for at, name in found:
            name = name.rstrip('/.,-')
            if not os.path.exists(os.path.join(ROOT, name)):
                yield 'FAIL', f'{path}:{line_of(s, at)}: the repository has no {name}'


def m9():
    ledger = {(r['kind'], r['item']) for r in R.read_ledger() if r['action'] != 'changed'}
    for line in R.progress_lost(book(), base(), R.read_ledger()):
        yield 'FAIL', line.removeprefix('progress ')
    now = {(i['kind'], i['key']) for i in R.items(book(), set()) if i['kind'] in ('mission', 'puzzle')}
    for i in base()['items']:
        if i['kind'] in ('mission', 'puzzle') and (i['kind'], i['key']) not in now | ledger:
            yield 'FAIL', f"{ {'mission': 'm:', 'puzzle': 'bg:'}[i['kind']] }{i['key']} ({i['ch']}): readers who solved it lose their tick"
    for name in base()['values']:
        if name not in book()['values']:
            yield 'FAIL', f'{name}: a value that readers have filled in under My Values is gone'


def m11():
    want, have = contents(), json.loads(rd('dist/toc.json'))
    if have['parts'] != want['parts']:
        yield 'FAIL', 'dist/toc.json has other parts than data/parts.json; build the book'
    old = {c['id']: c for c in have['chapters']}
    for c in want['chapters']:
        if old.get(c['id']) != c:
            what = [k for k in c if old.get(c['id'], {}).get(k) != c[k]]
            yield 'FAIL', f"dist/toc.json: {c['id']} " + ('is missing' if c['id'] not in old else 'differs in ' + ', '.join(what)) + '; build the book'
    if [c['id'] for c in have['chapters']] != [c['id'] for c in want['chapters']]:
        yield 'FAIL', 'dist/toc.json lists the chapters in another order; build the book'
    code, said = run('node', '--import', 'tsx', 'apps/tui/src/cli.ts', '--list')
    if code:
        yield 'FAIL', f'the terminal reader cannot list its chapters (npm ci?): {said[-200:]}'
    else:
        listed = [line.split(None, 2) for line in said.splitlines()]
        for c, row in zip(want['chapters'], [*listed, *[None] * len(want['chapters'])]):
            if row != [f"{c['num']:03}", c['id'], c['title']]:
                yield 'FAIL', f"the terminal reader shows {' '.join(row) if row else 'nothing'} instead of {c['num']:03} {c['id']} {c['title']}"
        if len(listed) > len(want['chapters']):
            yield 'FAIL', f"the terminal reader lists {len(listed)} chapters instead of {len(want['chapters'])}"
    path = 'apps/tui/src/book.ts'
    m = re.search(r'const DEFAULT_PARTS[^=]*= (\[.*?\n\]);', rd(path), re.S)
    parts = json.loads(re.sub(r',\s*\]$', ']', m[1])) if m else []
    if parts != book()['parts']:
        wrong = [p[0] for p in book()['parts'] if p not in parts] + [p[0] for p in parts if p not in book()['parts']]
        yield 'FAIL', f"{path}: DEFAULT_PARTS is not data/parts.json: {', '.join(dict.fromkeys(wrong)) or 'another order'}"
    code, said = run(sys.executable, 'tools/add_v3_updates.py', '--check')
    if code:
        yield 'FAIL', f'the map in the Welcome chapter: {said.splitlines()[-1]}'


@functools.cache
def words_of(ch, introduced):
    """The words of a chapter, or only those in bold and in headings, where a term is introduced."""
    blocks = next(c['blocks'] for c in book()['chapters'] if c['id'] == ch)
    text = R.text_of(blocks)
    if introduced:
        text = ' | '.join([*re.findall(r'\*\*([^*]+)\*\*', text), *(b['text'] for b in blocks if b['t'] == 'h')])
    return ' ' + ' '.join(R.stem(w) for w in R.WORD.findall(text.casefold())) + ' '


def says(ch, term, introduced=False):
    return ' ' + ' '.join(R.stem(w) for w in R.WORD.findall(term)) + ' ' in words_of(ch, introduced)


def m12():
    ids = {c['id'] for c in book()['chapters']}
    seen = {}
    for c in book()['chapters']:
        cards = collections.Counter(R.card_id(b) for b in c['blocks'] if b['t'] == 'cmd')
        for b in {R.card_id(b): b for b in c['blocks'] if b['t'] == 'cmd'}.values():
            if cards[R.card_id(b)] > 1:
                yield 'FAIL', f"{c['id']}: the card {b['name']} ({R.card_id(b)}) stands there {cards[R.card_id(b)]} times"
        for name, n in collections.Counter(b['id'] for b in c['blocks'] if b['t'] == 'h').items():
            if n > 1:
                yield 'FAIL', f"{c['id']}: {n} headings have the ID {name}"
        for name, n in collections.Counter(t['term'].casefold() for t in c['terms']).items():
            if n > 1:
                yield 'FAIL', f"{c['id']}: the term {name} is defined {n} times"
        for b in c['blocks']:
            if b['t'] in ('exercise', 'checkpoint', 'project'):
                if b['id'] in seen:
                    yield 'FAIL', f"{b['id']}: used in {seen[b['id']]} and in {c['id']}, so one tick counts for both"
                seen[b['id']] = c['id']
    for m in book()['missions']:
        if m['ch'] not in ids:
            yield 'FAIL', f"mission {m['id']}: there is no chapter {m['ch']}"
    for line in lost():
        if line.split()[0] in ('card', 'term', 'exercise', 'checkpoint', 'project'):
            yield 'FAIL', line
    # The glossary sends readers to the chapter that defines a term. Where that is another choice than in the old book, the chapter has
    # to explain the term and not only mention it.
    was, now = collections.defaultdict(set), collections.defaultdict(list)
    for i in base()['items']:
        if i['kind'] == 'term':
            was[i['key']].add(i['ch'])
    for c in book()['chapters']:
        for t in c['terms']:
            now[R.term_key(t['term'])].append(c['id'])
    for key, owners in now.items():
        for ch in owners if len(owners) < len(was[key]) else [ch for ch in owners if ch not in was[key]]:
            if not says(ch, key):
                yield 'LOOK', f'{ch}: the glossary sends readers of "{key}" here, but the text never uses these words'
            elif not says(ch, key, True):
                better = [c for c in sorted(was[key]) if c != ch and c in ids and says(c, key, True)]
                if better:
                    yield 'LOOK', f'{ch}: the glossary sends readers of "{key}" here, but {better[0]} introduces the term'


def m13():
    place = {c['id']: i for i, c in enumerate(book()['chapters'])}
    formula = R.study_times(book())
    for c in book()['chapters']:
        if c['level'] not in LEVELS:
            yield 'FAIL', f"{c['id']}: unknown level {c['level']!r}"
        if c['id'] not in UNWRITTEN:
            if not c['time']:
                yield 'FAIL', f"{c['id']}: no study time"
            elif c.get('part') not in R.FREE and c['id'] in formula and c['time'] != formula[c['id']]:
                yield 'FAIL', f"{c['id']}: study time {c['time']} does not match the formula ({formula[c['id']]})"
            if not c['goals']:
                yield 'FAIL', f"{c['id']}: no goals"
    for line in R.needs(book()):
        yield 'FAIL', line.removeprefix('needs ')


def number_words():
    """Written counts of projects: (file and line, or chapter; words as written; words as they should be)."""
    ids = list(contents()['chapters'])
    count = {'build projects': sum(c['id'].startswith('pr-') and c['id'] != 'pr-map' for c in ids), 'Field Projects': sum(c['id'].startswith('itp-') and c['id'] != 'itp-intro' for c in ids)}
    names = '|'.join(NUMBERS[2:])
    said = [(path, rd(path)) for path in files('README.md', 'docs/wiki')] + [(c['id'], s) for c in book()['chapters'] for s in strings(c)]
    for path, s in said:
        for m in re.finditer(rf'\b({names}|\d+)( )(build projects|Field Projects)\b', s, re.I):
            kind = next(k for k in count if k.lower() == m[3].lower())
            right = str(count[kind]) if m[1].isdigit() else NUMBERS[count[kind]]
            if m[1].lower() != right:
                yield f'{path}:{line_of(s, m.start())}' if path.endswith('.md') else path, m[0], (right.capitalize() if m[1][0].isupper() else right) + m[2] + m[3]


@functools.cache
def documents():
    code, said = run(sys.executable, 'tools/sync_docs.py', '--check')
    if not code:
        return []
    m = re.search(r'would change (.*)', said)
    return m[1].split(', ') if m else [said.splitlines()[-1]]      # it names a page that needs a person


def m15():
    for path in documents():
        if path == 'README.md':
            yield 'FAIL', 'README.md: counts or ranges are not those of the book; run tools/sync_docs.py'
    for where, wrong, right in number_words():
        yield 'FAIL', f'{where}: "{wrong}" should be "{right}"'


def m16():
    for path in documents():
        if path != 'README.md':
            yield 'FAIL', f'{path}: its generated table is not that of the book; run tools/sync_docs.py' if path.endswith('.md') else path
    code, said = run(sys.executable, 'tools/audit_phase9.py')
    if code:
        yield 'FAIL', f'tools/audit_phase9.py: {R.short(said.splitlines()[-1], 300)}'


def m18():
    gone = {r for r in base()['routes'] if '/' not in r} - {c['id'] for c in book()['chapters']}
    if gone:
        pattern = re.compile(rf"(?<![\w-])(?:{'|'.join(map(re.escape, sorted(gone)))})(?![\w-])")
        for path in files(*OUTSIDE, 'chapters', 'data'):
            s = rd(path)
            for m in pattern.finditer(s):
                yield 'FAIL', f'{path}:{line_of(s, m.start())}: the retired chapter {m[0]}'


ROWS = {'M1': ('links between chapters', m1), 'M2': ('link texts are the current titles', m2), 'M3': ('chapter addresses outside the chapters', m3),
        'M4': ('old addresses', m4), 'M5': ('links that change direction', m5), 'M6': ('words about position', m6),
        'M8': ('links into the repository', m8), 'M9': ('saved progress', m9), 'M11': ('lists of contents', m11),
        'M12': ('glossary, cards and practice items', m12), 'M13': ('study times, levels, goals', m13), 'M15': ('README', m15),
        'M16': ('tables in the wiki', m16), 'M18': ('retired chapter IDs', m18)}


# ---------------------------------------------------------------------------------------------------------------- repair
def fix():
    """Link texts after a retitle, counts, the Welcome map and the generated tables."""
    changed = collections.Counter()
    sources = [p for p in files('chapters', 'data/base', 'data/blocks') if p.endswith(('.py', '.json'))] + ['data/placements.json', 'data/book.json']
    for where, text, target, title in sorted(set(stale())):
        words = r'\s+'.join(re.escape(w).replace("'", r"\\?'") for w in text.split())
        if where.endswith('.md'):
            s = rd(where)
            new = re.sub(rf'{words}(?= \(`#{re.escape(target)}`)', lambda m: title, s)
            pairs = [(where, s, new)]
        else:
            pairs = []
            for path in sources:
                s = rd(path)
                put = json.dumps(title, ensure_ascii=False)[1:-1] if path.endswith('.json') else title.replace("'", "\\'")
                pairs.append((path, s, re.sub(rf'\[{words}\](?=\(#{re.escape(target)}\))', lambda m: f'[{put}]', s)))
        for path, s, new in pairs:
            if s != new:
                with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
                    f.write(new)
                changed[path] += 1
    for where, wrong, right in list(number_words()):
        path = where.split(':')[0]
        if not path.endswith('.md'):
            continue            # in a chapter it is left to a person
        s = rd(path)
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
            f.write(s.replace(wrong, right))
        changed[path] += 1
    for path, n in changed.items():
        print(f'repaired {path}')
    for step in ('tools/add_v3_updates.py', 'tools/chapters.py', 'tools/build.py', 'tools/sync_docs.py'):
        code, said = run(sys.executable, step)
        if code:
            raise SystemExit(f'{step} failed:\n{said[-800:]}')
        print(said.splitlines()[-1])
    for cached in (book, contents, live, links, old_titles, lost, documents, came_from, words_of):
        cached.cache_clear()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rows', default=','.join(ROWS))
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--fix', action='store_true')
    args = parser.parse_args()
    unknown = set(args.rows.split(',')) - set(ROWS)
    if unknown:
        parser.error(f"no script checks {', '.join(sorted(unknown))}; there is {', '.join(ROWS)}")
    if args.fix:
        fix()
    bad = 0
    for row in args.rows.split(','):
        title, look = ROWS[row]
        found = list(dict.fromkeys(look()))
        wrong, read = [t for kind, t in found if kind == 'FAIL'], [t for kind, t in found if kind == 'LOOK']
        bad += len(wrong)
        if not wrong:
            print(f'ok   {row} {title}' + (f' ({len(read)} places to read' + ('' if args.list else ', --list prints them') + ')' if read else ''))
        for text in wrong:
            print(f'FAIL {row} {text}')
        for text in read if args.list else []:
            print(f'LOOK {row} {text}')
    print('problems:', bad)
    return int(bool(bad))


if __name__ == '__main__':
    sys.exit(main())
