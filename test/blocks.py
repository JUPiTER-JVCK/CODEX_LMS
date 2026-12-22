"""Run every runnable block and exercise in the given chapters inside the real page.

usage: python3 test/blocks.py CHAPTER_ID [...] [--update] [--jobs N]
       python3 test/blocks.py --all [--jobs N]
  run / jsrun blocks: compare with 'out'; with --update store actual output in data/outcache.json
  exercises (py/js): solution must pass its check; starter (if any) must not pass
  --jobs N shares the chapters among N processes, each with a browser of its own; it works with --update too
Needs dist/ served on http://localhost:8765.
"""
import fcntl, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'chapters'))
from lib import okey
from playwright.sync_api import sync_playwright
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
argv = sys.argv[1:]
jobs = int(argv.pop(argv.index('--jobs') + 1)) if '--jobs' in argv else 1
ids = [a for a in argv if not a.startswith('--')]
upd = '--update' in argv
if '--all' in argv:
    with open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8') as f:
        ids = [c['id'] for c in json.load(f)['chapters']]
if jobs > 1:
    def share(ident):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), ident] + ['--update'] * upd, capture_output=True, text=True)
        return ident, r.returncode, r.stdout + r.stderr
    failed = []
    with ThreadPoolExecutor(jobs) as pool:
        for ident, code, text in pool.map(share, ids):
            print(text if code else next((l for l in text.splitlines() if l.startswith('COVERAGE')), text), flush=True)
            if code:
                failed.append(ident)
    print('chapters:', len(ids), 'with problems:', len(failed), ' '.join(failed))
    sys.exit(1 if failed else 0)
cachep = os.path.join(ROOT, 'data/outcache.json')
mine = {}
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8765/index.html#welcome'); pg.wait_for_timeout(800)
    CH = pg.evaluate("window.__BOOK.chapters.map(c=>({id:c.id,blocks:c.blocks}))")
    known = {c['id'] for c in CH}
    missing = sorted(set(ids) - known)
    if not ids or missing:
        sys.exit('Specify existing chapter IDs' + (': missing ' + ', '.join(missing) if missing else ''))
    for c in CH:
        if c['id'] not in ids: continue
        runnable = exercises = 0
        def walk(bl):
            for x in bl:
                yield x
                if x['t'] in ('callout', 'project'): yield from walk(x['blocks'])
        for x in walk(c['blocks']):
            if x['t'] == 'code' and x['lang'] in ('run', 'jsrun'):
                runnable += 1
                a = x.get('attrs', {})
                if x['lang'] == 'run':
                    r = pg.evaluate("([c,s]) => window.__py.run(c,s,null)", [x['code'], x.get('stdin', '')])
                    got = r['out'] + (('' if r['out'].endswith('\n') or not r['out'] else '\n') + r['msg'] if r['status'] == 'error' else '')
                    ok_status = r['status'] == 'ok' or a.get('raises')
                else:
                    r = pg.evaluate("([c,m,pg]) => window.__js.run(c,{module:m,page:pg}).then(r=>({out:r.out,status:r.status,unc:r.uncaught,logs:r.logs.filter(l=>l.uncaught||l.sys).map(l=>l.text)}))", [x['code'], not a.get('classic'), x.get('page', '')])
                    got = r['out'] + ''.join(t + '\n' for t in r['logs']) if a.get('raises') else r['out']
                    ok_status = r['status'] == 'ok' or a.get('raises')
                got = got.rstrip('\n')
                k = okey(x['lang'], x['code'])
                if upd and ok_status: mine[k] = got
                # an older block that fails on purpose stores only what it printed before; a timing is different every time
                exp = x.get('out') or ''
                same = got == exp or a.get('noout') or a.get('raises') and r['out'].rstrip('\n') == exp
                mark = 'ok ' if (same and ok_status) else 'BAD'
                if not ok_status or (mark == 'BAD' and not upd): bad += 1
                if mark == 'BAD' or upd:
                    print('==', c['id'], x['lang'], 'line', x['line'], mark, 'status', r['status'])
                    print(x['code'][:300]); print('-- got:'); print(got[:1500]); print()
            if x['t'] == 'exercise' and x['type'] in ('py', 'js'):
                exercises += 1
                def runex(code):
                    if x['type'] == 'py':
                        r = pg.evaluate("([c,s,k]) => window.__py.run(c,s,k)", [code, x.get('stdin', ''), x['check']])
                        return r['status'] == 'ok', r
                    r = pg.evaluate("([c,k,pg]) => window.__js.run(c,{module:false,check:k,page:pg}).then(r=>({status:r.status,msg:r.msg,out:r.out}))", [code, x['check'], x.get('page', '')])
                    return r['status'] == 'pass', r
                ok, r = runex(x['solution'])
                print('EX', x['id'], 'solution', 'pass' if ok else 'FAIL ' + json.dumps(r)[:600])
                if not ok: bad += 1
                if x.get('starter'):
                    ok2, r2 = runex(x['starter'])
                    print('EX', x['id'], 'starter', 'fails (good)' if not ok2 else 'PASSES (bad)')
                    if ok2: bad += 1
        print('COVERAGE', c['id'], 'runnable', runnable, 'exercises', exercises)
    print('page errors:', errs)
    bad += len(errs)
    b.close()
if upd and not bad:
    # several runs may share the work: take a lock, read what the others wrote, add mine
    with open(cachep, 'a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        cache = {**json.loads(f.read() or '{}'), **mine}
        f.seek(0); f.truncate()
        json.dump(cache, f, indent=0, sort_keys=True)
print('problems:', bad)
sys.exit(1 if bad else 0)
