"""tools/consistency.py has to find what it promises: one mistake for every row that section 7 of docs/restructure/PLAN.md gives to a
script is planted in a copy of the repository, and the tool of that copy must name it. An untouched copy must pass.

usage: python3 test/consistency.py [ROW ...]        (needs npm ci, but neither a server nor a browser)
"""
import concurrent.futures, json, os, queue, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import restructure as R
WORKERS = 4
problems = []


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text, flush=True)
    if not ok:
        problems.append(text)


def copy_to(folder):
    """The files the tools read. Large folders that no check changes are linked."""
    os.makedirs(folder)
    linked = ('node_modules', '.git')
    for name in os.listdir(ROOT):
        source = os.path.join(ROOT, name)
        if name in linked:
            if name != '.git':
                os.symlink(source, os.path.join(folder, name))
        elif name in ('pub.html', '.superpowers', 'out') or name.startswith('.claude'):
            continue
        elif os.path.isdir(source):
            shutil.copytree(source, os.path.join(folder, name), symlinks=True, ignore=shutil.ignore_patterns('__pycache__', 'py', 'node_modules', '.build'))
        else:
            shutil.copy(source, folder)


class Copy:
    def __init__(self, folder):
        self.folder, self.kept = folder, {}

    def path(self, name):
        return os.path.join(self.folder, name)

    def read(self, name):
        with open(self.path(name), encoding='utf-8') as f:
            return f.read()

    def write(self, name, text):
        if name not in self.kept:
            self.kept[name] = self.read(name) if os.path.exists(self.path(name)) else None
        with open(self.path(name), 'w', encoding='utf-8') as f:
            f.write(text)

    def swap(self, name, old, new):
        text = self.read(name)
        assert old in text, f'{name} has no {old!r}'
        self.write(name, text.replace(old, new, 1))

    def data(self, name, change):
        value = json.loads(self.read(name))
        change(value)
        self.write(name, json.dumps(value, ensure_ascii=False, indent=1) + '\n')

    def restore(self):
        for name, text in self.kept.items():
            if text is None:
                os.remove(self.path(name))
            else:
                with open(self.path(name), 'w', encoding='utf-8') as f:
                    f.write(text)
        self.kept = {}

    def run(self, *args, tool='consistency.py'):
        r = subprocess.run([sys.executable, os.path.join(self.folder, 'tools', tool), *args], capture_output=True, text=True, cwd=self.folder)
        return r.returncode, r.stdout + r.stderr


def block(chapter, kind, **have):
    return next(b for b in chapter['blocks'] if b['t'] == kind and all(b.get(k) == v for k, v in have.items()))


def first_text(chapter):
    return next(b for b in chapter['blocks'] if b['t'] == 'p')


FILES, NEXT, WIKI = 'data/base/files.json', 'data/base/next.json', 'docs/wiki/Security-Ethical-Hacking-and-Wireless.md'
say = lambda text: lambda c: first_text(c).update(text=first_text(c)['text'] + ' ' + text)
end_of = lambda name, text: lambda r: r.write(name, r.read(name) + text)
with open(os.path.join(ROOT, FILES), encoding='utf-8') as f:
    files = json.load(f)
TITLE = files['title']
with open(os.path.join(ROOT, 'data/base/setup.json'), encoding='utf-8') as f:
    SETUP = json.load(f)['title']
an_exercise = block(files, 'exercise')['id']
a_card = block(files, 'cmd')
a_heading = next(b for b in files['blocks'] if b['t'] == 'h' and b['level'] == 2)['id']


def old_chapter(r):
    """The old book had a chapter that is gone now."""
    base = json.loads(r.read('docs/restructure/baseline.json'))
    base['routes']['gone-chapter'] = 'A Chapter That Is Gone'
    base['titles'].append('A Chapter That Is Gone')
    r.write('docs/restructure/baseline.json', json.dumps(base, ensure_ascii=False))


def with_old(more):
    def plant(r):
        old_chapter(r)
        more(r)
    return plant


def places():
    with open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8') as f:
        return {c['id']: c['num'] for c in json.load(f)['chapters']}


def backward():
    """(position of a paragraph in the last chapter of data/base/, the chapter it points back to): one that comes after `dns`.
    The paragraph is one of the old book, word for word. The tool knows where such a text stood, and not where a new one belongs."""
    at = places()
    with open(os.path.join(ROOT, 'docs/restructure/baseline.json'), encoding='utf-8') as f:
        base = json.load(f)
    old = {i['key'] for i in base['items']}
    with open(os.path.join(ROOT, NEXT), encoding='utf-8') as f:
        for i, b in enumerate(json.load(f)['blocks']):
            if b['t'] == 'p' and {i['key'] for i in R.items({'chapters': [{'id': 'next', 'blocks': [b], 'terms': []}], 'missions': []}, base['titles'])} <= old:
                for to in re.findall(r'\]\(#([\w-]+)\)', b['text']):
                    if at.get(to, 999) < at['next'] and at.get(to, 0) > at['dns']:
                        return i, to


AT, BACK = backward()


def move_section(r):
    block = json.loads(r.read(NEXT))['blocks'][AT]
    r.data(NEXT, lambda c: c['blocks'].pop(AT))
    r.data('data/base/dns.json', lambda c: c['blocks'].insert(2, block))


def leave_term(r):
    """A term that two chapters define stays only where the text never uses it."""
    r.data('data/base/dns.json', lambda c: c['terms'].append({'term': 'sticky bit', 'def': 'A bit.', 'line': 1}))
    base = json.loads(r.read('docs/restructure/baseline.json'))
    base['items'].append({'kind': 'term', 'key': 'sticky bit', 'ch': 'dns', 'sec': '', 'hash': 'x', 'text': 'sticky bit: A bit.'})
    r.write('docs/restructure/baseline.json', json.dumps(base, ensure_ascii=False))
    r.data(FILES, lambda c: c.update(terms=[t for t in c['terms'] if t['term'] != 'sticky bit']))


AHEAD = next(m for m in re.findall(r'\]\(#([\w-]+)', open(os.path.join(ROOT, 'data/base/welcome.json'), encoding='utf-8').read()) if m != 'welcome')


def turn_round(r):
    """Welcome links to a chapter that comes later. In the old book of this copy it came before Welcome."""
    base = json.loads(r.read('docs/restructure/baseline.json'))
    base['routes'] = {AHEAD: base['routes'][AHEAD], **base['routes']}
    r.write('docs/restructure/baseline.json', json.dumps(base, ensure_ascii=False))


def twice(kind):
    def change(c):
        c['blocks'].append(json.loads(json.dumps(block(c, kind))))
    return change


# (row, what is wrong, how to plant it, words that one line of the answer must contain, is it a line to look at instead of a problem)
PLANTS = [
    ('M1', 'a dead link between chapters', lambda r: r.data(FILES, say('See [the setup](#setupp).')), ['files', 'setupp'], False),
    ('M1', 'a link to a section that does not exist', lambda r: r.data(FILES, say('See [the setup](#setup/nowhere).')), ['files', 'setup/nowhere'], False),
    ('M2', 'an old title as link text', lambda r: r.data(FILES, lambda c: c.update(title='Files and Folders')), [TITLE, '#files', 'Files and Folders'], False),
    ('M2', 'an old title before a route in the wiki', lambda r: (end_of(WIKI, f'\nStart with {SETUP} (`#setup`).\n')(r), r.data('data/base/setup.json', lambda c: c.update(title=SETUP.split()[-1]))), ['Security-Ethical', SETUP, f'"{SETUP.split()[-1]}"'], False),
    ('M3', 'a dead route in a wiki page', end_of(WIKI, '\nRead `#no-such-chapter`.\n'), ['Security-Ethical', '#no-such-chapter'], False),
    ('M3', 'a dead section in the README', end_of('README.md', '\nRead `#files/no-such-section`.\n'), ['README.md', '#files/no-such-section'], False),
    ('M3', 'a dead section in the source of a lab', end_of('src/ws-4-cloud.js', "\n// '#files/no-such-section'\n"), ['ws-4-cloud.js', '#files/no-such-section'], False),
    ('M3', 'a dead route in a test', end_of('test/theme.py', "\nx = lambda pg: pg.goto(BASE + 'files/no-such-section')\n"), ['theme.py', '#files/no-such-section'], False),
    ('M4', 'an old place without a redirect', lambda r: r.data(FILES, lambda c: block(c, 'h', id=a_heading).update(id='elsewhere')), [f'files/{a_heading}'], False),
    ('M4', 'a redirect to a place that does not exist', with_old(lambda r: r.write('data/redirects.json', '{"gone-chapter": "files/nowhere"}')), ['gone-chapter', 'files/nowhere'], False),
    ('M5', 'a link that pointed back and points forward now', turn_round, ['welcome', '#' + AHEAD], True),
    ('M5', 'a link that turned round because its section has moved', lambda r: move_section(r), ['dns', '#' + BACK], True),
    ('M6', 'a phrase that names a position', lambda r: r.data(FILES, say('The next chapter shows how.')), ['files', 'next chapter'], True),
    ('M6', 'a claim about what the reader has seen', lambda r: r.data(FILES, say('You have already seen this.')), ['files', 'You have already seen'], True),
    ('M6', 'the name of a part', lambda r: r.data(FILES, say('More in the Networking part.')), ['files', 'Networking part'], True),
    ('M8', 'a link to a file of the repository that does not exist', end_of(WIKI, '\n[x](https://github.com/JUPiTER-JVCK/CODEX_LMS/blob/main/tools/no-such.py)\n'), ['Security-Ethical', 'tools/no-such.py'], False),
    ('M8', 'a folder of lab files that does not exist', lambda r: r.data(FILES, say('Take the files in `labs/no-such/kit`.')), ['files', 'labs/no-such/kit'], False),
    ('M9', 'an exercise whose tick gets lost', lambda r: r.data(FILES, lambda c: c.update(blocks=[b for b in c['blocks'] if b.get('id') != an_exercise])), [an_exercise], False),
    ('M9', 'a mission whose tick gets lost', lambda r: r.data('data/book.json', lambda b: b['missions'].pop(0)), ['m:files-count-lines'], False),
    ('M9', 'a value the reader has filled in that gets lost', lambda r: r.data('data/book.json', lambda b: b['vars']['vars'].pop('host')), ['host'], False),
    ('M11', 'a contents list with an old title', lambda r: r.swap('dist/toc.json', TITLE, 'Old Files'), ['toc.json', 'files'], False),
    ('M11', 'a chapter missing from the terminal list', lambda r: r.swap('dist/index.html', '"id":"files","title"', '"id":"filez","title"'), ['terminal', 'files'], False),
    ('M11', 'a part missing from the terminal reader', lambda r: r.write('apps/tui/src/book.ts', re.sub(r'\["zsh", "[^"]*"\],', '', r.read('apps/tui/src/book.ts'), count=1)), ['book.ts', 'zsh'], False),
    ('M11', 'another number of parts in the Welcome chapter', lambda r: r.data('data/base/welcome.json', lambda c: next(b for b in c['blocks'] if b['t'] == 'p' and b['text'].startswith('The book has')).update(text='The book has nineteen parts.')), ['Welcome'], False),
    ('M12', 'a card that stands twice in a chapter', lambda r: r.data(FILES, twice('cmd')), ['files', a_card['name']], False),
    ('M12', 'an exercise ID that is used twice', lambda r: r.data(NEXT, lambda c: c['blocks'].append(block(files, 'exercise'))), [an_exercise, 'next'], False),
    ('M12', 'a card that is gone', lambda r: r.data(FILES, lambda c: c['blocks'].remove(block(c, 'cmd'))), ['card', a_card['name']], False),
    ('M12', 'a term that no chapter defines any more', lambda r: r.data(FILES, lambda c: c.update(terms=[t for t in c['terms'] if t['term'] != 'sticky bit'])), ['sticky bit'], False),
    ('M12', 'a term whose only definition is left in a chapter that never uses it', leave_term, ['dns', 'sticky bit', 'never'], True),
    ('M12', 'a mission of a chapter that does not exist', lambda r: r.data('data/book.json', lambda b: b['missions'][0].update(ch='filez')), ['files-count-lines', 'filez'], False),
    ('M13', 'an unknown level', lambda r: r.data(FILES, lambda c: c.update(level='hard')), ['files', 'hard'], False),
    ('M13', 'a chapter without a study time', lambda r: r.data(FILES, lambda c: c.update(time=0)), ['files', 'time'], False),
    ('M13', 'a study time that does not match the formula', lambda r: r.data(FILES, lambda c: c.update(time=(c.get('time') or 0) + 5)), ['files', 'study time'], False),
    ('M13', 'a chapter that needs a later one', lambda r: r.data(FILES, lambda c: c.update(needs=['next'])), ['files', 'next'], False),
    ('M15', 'a wrong range in the README', lambda r: r.write('README.md', re.sub(r'\| Networking \| \d{3}', '| Networking | 099', r.read('README.md'))), ['README.md'], False),
    ('M15', 'a wrong number of projects in the README', end_of('README.md', '\nTwelve build projects.\n'), ['README.md', 'Twelve build projects', 'Fourteen build projects'], False),
    ('M15', 'a wrong number of projects in a chapter', lambda r: r.data(FILES, say('There are twelve Field Projects.')), ['files', 'twelve Field Projects', 'thirteen'], False),
    ('M16', 'a wrong row in the curriculum page', lambda r: r.swap('docs/wiki/Curriculum-and-Book-Map.md', f'| {TITLE} |', '| Old Files |'), ['Curriculum-and-Book-Map.md'], False),
    ('M16', 'a Field Project missing from its page', lambda r: r.write('docs/wiki/Field-Projects-and-iTERMiNAL.md', re.sub(r'\| P05 .*\n', '', r.read('docs/wiki/Field-Projects-and-iTERMiNAL.md'))), ['Field-Projects-and-iTERMiNAL.md'], False),
    ('M18', 'a retired ID in a test', with_old(end_of('test/theme.py', "\nOLD = ['gone-chapter']\n")), ['theme.py', 'gone-chapter'], False),
    ('M18', 'a retired ID in a chapter', with_old(lambda r: r.data(FILES, say('It was in `gone-chapter`.'))), ['files.json', 'gone-chapter'], False),
]


def lines_of(said, row, look):
    """The findings of one row. Problems start with FAIL, lines to read with LOOK."""
    mark = f'{"LOOK" if look else "FAIL"} {row}'
    return [line for line in said.splitlines() if line.startswith(mark + ' ') or line.startswith(mark + ':')]


only = set(sys.argv[1:])
with tempfile.TemporaryDirectory() as tmp, concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
    copies = queue.Queue()
    for made in pool.map(lambda i: (copy_to(os.path.join(tmp, str(i))), Copy(os.path.join(tmp, str(i))))[1], range(WORKERS)):
        copies.put(made)

    def borrowed(job):
        r = copies.get()
        try:
            return job(r)
        finally:
            r.restore()
            copies.put(r)

    # ---- an untouched copy passes, and nothing is ticked off without a check
    if not only:
        code, said = borrowed(lambda r: r.run())
        expect(code == 0, f'an unchanged book passes {said if code else ""}')
        rows = {p[0] for p in PLANTS}
        expect(all(re.search(rf'^ok   {row} ', said, re.M) for row in rows), 'and the answer has a line for every row')
        # section 7 marks the rows a script can check; a row added there without a test here is an omission
        with open(os.path.join(ROOT, 'docs/restructure/PLAN.md'), encoding='utf-8') as f:
            plan = [[c.strip() for c in line.strip().strip('|').split('|')] for line in f if re.match(r'\| M\d+ \|', line)]
        wanted = {c[0] for c in plan if 'script' in c[4]}
        expect(wanted == rows, f'every row of section 7 that says "script" has a planted mistake {sorted(wanted ^ rows)}')

    def planted(job):
        row, name, plant, words, look = job

        def attempt(r):
            plant(r)
            return r.run('--rows', row, '--list')
        code, said = borrowed(attempt)
        hit = any(all(w in line for w in words) for line in lines_of(said, row, look))
        return hit and bool(code) != look, f'{row}: {name}', said

    for ok, name, said in pool.map(planted, [p for p in PLANTS if not only or p[0] in only]):
        expect(ok, name + ('' if ok else ' is not found:\n' + '\n'.join(said.splitlines()[:12])))

    # ---- --fix repairs what needs no judgement
    def fixes(r):
        r.data(FILES, lambda c: c.update(title='Files & “Folders”'))
        r.write('README.md', r.read('README.md') + '\nTwelve build projects, tested.\n')
        for name in ('dist/index.html', 'dist/toc.json', 'data/base/welcome.json', 'docs/wiki/Curriculum-and-Book-Map.md', 'docs/wiki/Home.md', 'docs/wiki/Projects.md', 'docs/wiki/Field-Projects-and-iTERMiNAL.md'):
            r.write(name, r.read(name))
        linking = [os.path.join(d, n) for d in ('chapters', 'data/base', 'data') for n in os.listdir(r.path(d)) if n.endswith(('.py', '.json')) and TITLE in r.read(os.path.join(d, n))]
        for name in linking:
            r.write(name, r.read(name))
        before = r.run('--rows', 'M2,M11,M15,M16')
        code, said = r.run('--fix')
        after = r.run()
        return before, code, said, after, sum(f'[{TITLE}](#files' in r.read(n) for n in linking), 'Fourteen build projects, tested.' in r.read('README.md')

    if not only:
        before, code, said, after, left, counted = borrowed(fixes)
        expect(before[0] != 0 and code == 0, f'--fix has something to do and does it {said if code else ""}')
        expect(left == 0 and after[0] == 0, f'after --fix the links use the new title and every check passes {after[1] if after[0] else ""}')
        expect(counted, 'and the number of projects in the README is right again')

        # ---- the Welcome chapter counts the parts of the book
        def parts(r):
            r.data('data/parts.json', lambda p: p.append(['extra', 'Extra']))
            r.data('data/placements.json', lambda p: p['move'].update(fixes={'part': 'extra', 'file': '99-fixes.gm'}))
            r.write('tools/add_v3_updates.py', r.read('tools/add_v3_updates.py').replace("OUTCOMES = {", "OUTCOMES = {\n    'extra': ('fixes', 'More.'),", 1))
            r.write('data/base/welcome.json', r.read('data/base/welcome.json'))
            code, said = r.run(tool='add_v3_updates.py')
            return code, said, len(json.loads(r.read('data/parts.json'))), r.read('data/base/welcome.json')
        code, said, n, welcome = borrowed(parts)
        words = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
        expect(code == 0 and f'The book has {words[n]} parts' in welcome, f'the Welcome chapter says how many parts there are {said if code else ""}')

        # ---- the tables sync_docs.py writes: a part `field` and chapters that are listed in a second part (Phase 2)
        def listings(r):
            toc = json.loads(r.read('dist/toc.json'))
            for c in toc['chapters']:
                if c['id'] == 'pr-backup':
                    c['also'] = {'part': 'zsh', 'group': 'Something to build'}      # not the group of the real book
            r.write('dist/toc.json', json.dumps(toc, ensure_ascii=False))
            page = 'docs/wiki/Curriculum-and-Book-Map.md'
            for name in (page, 'docs/wiki/Field-Projects-and-iTERMiNAL.md'):
                r.write(name, r.read(name))
            first = r.run('--check', tool='sync_docs.py')
            r.run(tool='sync_docs.py')
            return first[0], r.read(page), r.run('--check', tool='sync_docs.py')[0], r.run(tool='audit_phase9.py')

        def field(r):
            toc = json.loads(r.read('dist/toc.json'))
            page = 'docs/wiki/Field-Projects-and-iTERMiNAL.md'
            before = r.read(page)
            if not any(p['id'] == 'field' for p in toc['parts']):       # until Phase 2 makes the part
                for c in toc['chapters']:
                    if c['id'].startswith('itp-'):
                        c['part'] = 'field'
                toc['parts'].insert(-1, {'id': 'field', 'title': 'Field Projects (iTERMiNAL)'})
                r.write('dist/toc.json', json.dumps(toc, ensure_ascii=False))
                r.swap('README.md', '| Reference |', '| Field Projects (iTERMiNAL) | 000–001 | 1 | x |\n| Reference |')
            r.write(page, re.sub(r'\| P05 (.*)\n\| P06 (.*)\n', r'| P06 \2\n| P05 \1\n', before))
            for name in ('docs/wiki/Curriculum-and-Book-Map.md', 'docs/wiki/Home.md', 'docs/wiki/Learn-to-Code-and-Interactive-Labs.md', 'docs/wiki/Protocol-and-System-Labs.md', 'docs/wiki/Projects.md'):
                r.write(name, r.read(name))
            code, said = r.run(tool='sync_docs.py')
            return code, said, r.read(page) == before

        first, page, again, audit = borrowed(listings)
        with open(os.path.join(ROOT, 'data/parts.json'), encoding='utf-8') as f:
            shell = page[page.index(f"## {dict(json.load(f))['zsh']}\n") + 3:].split('\n## ')[0]
        expect(first == 1 and again == 0 and re.search(r'Also listed here.*Something to build.*`#pr-backup`', shell, re.S), 'the curriculum page lists a chapter in its second part too')
        expect(audit[0] == 0, f'and audit_phase9.py still counts every chapter once {audit[1][-200:] if audit[0] else ""}')
        code, said, same = borrowed(field)
        expect(code == 0 and same, f'the Field Projects page gets its table from the part `field` {said if code else ""}')

print('problems:', len(problems))
sys.exit(1 if problems else 0)
