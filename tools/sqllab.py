#!/usr/bin/env python3
"""Pack what the SQL workbench needs: the SQLite engine (sql.js, from node_modules) and the practice databases (data/sqllab/*.sql).

usage: python3 tools/sqllab.py [--check]     run after `npm ci`; writes src/packs/{sqljs.js,sqlite.wasm,sqldb.json}.gz
       python3 tools/sqllab.py --results     run every query of the chapters with Python's SQLite and store the results the page
                                             shows before anything runs (data/sqllab/results.json); test/sqlviz.py compares them
                                             with the engine in the page

Compressed bytes differ between zlib versions, so a pack is rewritten only when what is inside it changed, and --check compares contents.
"""
import glob, gzip, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(path, mode='rb'):
    with open(os.path.join(ROOT, path), mode) as f:
        return f.read()


def results():
    """First result of every sqlplay block, at most 12 rows, keyed like chapters/more.py does."""
    import sqlite3
    sys.path[:0] = [os.path.join(ROOT, 'chapters'), os.path.join(ROOT, 'tools')]
    from more import sql_key
    from build import assemble
    fresh, bad = {}, 0

    def walk(blocks):
        for b in blocks:
            if b['t'] == 'widget' and b['name'] == 'sqlplay':
                yield b['args']
            yield from walk(b.get('blocks', []))
    for c in assemble()['chapters']:
        for a in walk(c['blocks']):
            script = read('data/sqllab/%s.sql' % a['db']).decode()
            for sql in [a['sql']] + [t['answer'] for t in a.get('tasks', [])]:
                db = sqlite3.connect(':memory:', isolation_level=None)
                db.executescript(script + '\n' + a.get('setup', ''))
                db.execute('PRAGMA foreign_keys = ON')
                cur = None
                try:
                    for statement in split(sql):
                        cur = db.execute(statement)
                        rows, cols = cur.fetchall(), [x[0] for x in cur.description or []]
                except sqlite3.Error as e:
                    bad += 1
                    print('%s: %s\n%s\n' % (c['id'], e, sql))
                    continue
                if sql == a['sql'] and cols:
                    fresh[sql_key(a['db'], a.get('setup', ''), sql)] = {'cols': cols, 'rows': rows[:12], **({'more': len(rows) - 12} if len(rows) > 12 else {})}
    with open(os.path.join(ROOT, 'data/sqllab/results.json'), 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join('%s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in sorted(fresh.items())) + '\n}\n')
    print(len(fresh), 'results stored')
    sys.exit(1 if bad else 0)


def split(script):
    """Split a script into statements."""
    import sqlite3
    part = ''
    for line in script.splitlines(True):
        part += line
        if sqlite3.complete_statement(part):
            yield part
            part = ''
    if part.strip():
        yield part


def main():
    if '--results' in sys.argv:
        results()
    glue = read('node_modules/sql.js/dist/sql-wasm.js')
    version = json.loads(read('node_modules/sql.js/package.json'))['version']
    note = '/* sql.js %s, https://github.com/sql-js/sql.js, MIT licence, Copyright (c) 2017 sql.js authors. SQLite itself is in the public domain. */\n' % version
    scripts = {os.path.basename(p)[:-4]: read(p).decode() for p in sorted(glob.glob(os.path.join(ROOT, 'data/sqllab/*.sql')))}
    packs = {'sqljs.js': note.encode() + glue, 'sqlite.wasm': read('node_modules/sql.js/dist/sql-wasm.wasm'), 'sqldb.json': json.dumps(scripts).encode()}
    stale = []
    for name, want in packs.items():
        path = os.path.join(ROOT, 'src/packs', name + '.gz')
        have = gzip.decompress(read(path)) if os.path.exists(path) else None
        if have == want:
            continue
        stale.append(name)
        if '--check' not in sys.argv:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as f:
                f.write(gzip.compress(want, 9, mtime=0))
    if '--check' in sys.argv and stale:
        sys.exit('stale packs: %s; run python3 tools/sqllab.py and commit src/packs' % ', '.join(stale))
    print('sql.js %s, %d practice databases%s' % (version, len(scripts), '' if stale else ' (up to date)'))


if __name__ == '__main__':
    main()
