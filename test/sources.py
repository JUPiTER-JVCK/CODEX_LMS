"""The chapter sources: one file for each chapter, stored blocks for sections that move, and labs that show the book's own sample files.

usage: python3 test/sources.py        (needs no server)
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'chapters')]
import build, corkami, lib, samples

problems = []


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok:
        problems.append(text)


def walk(blocks):
    for b in blocks:
        yield b
        if isinstance(b.get('blocks'), list):
            yield from walk(b['blocks'])


# ---- data/base/CHAPTER.json
paths = sorted(glob.glob(os.path.join(ROOT, 'data/base/*.json')))
stored = {}
for path in paths:
    with open(path, encoding='utf-8') as f:
        stored[os.path.basename(path)[:-5]] = json.load(f)
expect(stored and all(name == c['id'] for name, c in stored.items()), f'every file in data/base/ has the name of its chapter ({len(stored)})')
with open(os.path.join(ROOT, 'data/book.json'), encoding='utf-8') as f:
    rest = json.load(f)
expect(sorted(rest) == ['fixtures', 'missions', 'vars'], f'data/book.json keeps vars, fixtures and missions, and no chapter {sorted(rest)}')
book = build.load_base()
expect(list(book)[0] == 'chapters' and {c['id']: c for c in book['chapters']} == stored, 'load_base() gives every chapter of data/base/')
expect([c['file'] for c in book['chapters']] == sorted(c['file'] for c in book['chapters']), 'in the order of their file names')
expect(all(book[k] == rest[k] for k in rest), 'together with vars, fixtures and missions')
path = os.path.join(ROOT, 'data/base', 'files.json')
with open(path, encoding='utf-8') as f:
    before = f.read()
build.save_base(stored['files'])
with open(path, encoding='utf-8') as f:
    expect(f.read() == before, 'save_base() writes a chapter back the way it was')

# ---- BLOCKS(name)
folder = os.path.join(ROOT, 'data/blocks')
made = not os.path.isdir(folder)
os.makedirs(folder, exist_ok=True)
path = os.path.join(folder, 'test-of-blocks.json')
section = stored['thinking']['blocks'][:6]
try:
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(section, f, ensure_ascii=False)
    got = lib.BLOCKS('test-of-blocks')
    expect(got == section, 'BLOCKS(name) returns the blocks of data/blocks/NAME.json, unchanged')
    got[0]['text'] = 'changed'
    expect(lib.BLOCKS('test-of-blocks') == section, 'and a fresh list each time')
finally:
    os.remove(path)
    if made:
        os.rmdir(folder)
try:
    lib.BLOCKS('no-such-blocks')
    expect(False, 'BLOCKS stops at a name that does not exist')
except SystemExit as e:
    expect('no-such-blocks' in str(e), 'BLOCKS stops at a name that does not exist, and says which')

# ---- labs that show sample files: the book's own (data/samples/, chapters/samples.py) and the ones from corkami (data/corkami/)
chapters = build.assemble()['chapters']
packets = {json.dumps(p, sort_keys=True) for p in samples.packets()}
labs = {name: [(c['id'], b['args']) for c in chapters for b in walk(c['blocks']) if b['t'] == 'widget' and b['name'] == name] for name in ('hdrgrid', 'fmtanat')}
old = [ident for ident, a in labs['hdrgrid'] if not {json.dumps(p, sort_keys=True) for p in a['packets']} <= packets]
expect(labs['hdrgrid'] and not old, f"the {len(labs['hdrgrid'])} packet labs show the packets of chapters/samples.py {old}")
files = {s['id']: s for s in [*samples.samples(*samples.FILES), *corkami.samples()]}
old = [f"{ident}: {s['id']}" for ident, a in labs['fmtanat'] for s in a['samples'] if s != files.get(s['id'])]
expect(labs['fmtanat'] and not old, f"the {len(labs['fmtanat'])} format labs show the files of data/samples/ and data/corkami/ {old}")

# Reader metadata must use reading order, not source file order.
intros = {'a': 'first ' * 120, 'b': 'last ' * 200}
sample = [{'id': 'first', 'part': 'a'}, {'id': 'next', 'part': 'a', 'needs': ['first']},
          {'id': 'last', 'part': 'b', 'summary': ['One.', 'Two.', 'Three.']}]
build.reader_features(sample, intros)
expect([c.get('opener') for c in sample] == [intros['a'], None, intros['b']],
       'only the first chapter of each part gets the opener')
for label, patch in [('future chapter', {'needs': ['last']}), ('missing chapter', {'needs': ['absent']}),
                     ('duplicate', {'needs': ['first', 'first']}), ('short summary', {'summary': ['One.']}),
                     ('empty sentence', {'summary': ['One.', ' ', 'Three.']})]:
    try:
        build.reader_features([sample[0], {**sample[1], **patch}, sample[2]], intros)
    except SystemExit as exc:
        expect(str(exc).startswith('next:'), f'reader validation identifies the chapter for {label}')
    else:
        expect(False, f'reader validation missed {label}')

print('problems:', len(problems))
sys.exit(1 if problems else 0)
