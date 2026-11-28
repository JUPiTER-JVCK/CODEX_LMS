"""The Ethical Hacking course's lab files and practice-terminal missions, run in the real page's simulated shell.

Every mission's solution must run without an error and print something; the fixtures must exist; the lab must not have
disturbed the older chapters' globs. Needs dist/ served on http://localhost:8765.
usage: python3 test/hacklab.py
"""
import json, sys
from playwright.sync_api import sync_playwright

bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8765/index.html#welcome'); pg.wait_for_timeout(800)
    res = pg.evaluate("""() => {
      const out = [], files = window.__BOOK.fixtures.files;
      const sh0 = () => new SIM.Shell({ files });
      for (const m of window.__BOOK.missions.filter(m => m.ch.startsWith('hack-'))) {
        const sh = sh0(); if (m.cwd) sh.run('cd ' + m.cwd);
        let o = '', e = '';
        for (const l of m.solution.split('\\n')) { if (!l.trim()) continue; const r = sh.run(l); o = r.out; e += r.err || ''; }
        out.push({ id: m.id, out: o, err: e });
      }
      const sh = sh0();
      const globs = { logs: sh.run("find . -name '*.log' | sort").out, ls: sh.run('ls').out, sec: sh.run('ls sec').out };
      return { out, globs };
    }""")
    for r in res['out']:
        ok = r['out'].strip() != '' and not r['err']
        if not ok: bad += 1
        print(('ok  ' if ok else 'BAD ') + r['id'], '|', r['out'].strip().replace('\n', ' / ')[:110], r['err'][:120])
    print('find *.log ->', res['globs']['logs'].split('\n'))
    print('ls sec ->', res['globs']['sec'].split('\n'))
    if res['globs']['logs'].count('sec/'):
        bad += 1; print('BAD: course files match *.log')
    print('page errors:', errs); bad += len(errs)
print('problems:', bad)
sys.exit(1 if bad else 0)
