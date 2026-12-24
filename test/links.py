"""Links: every internal link and anchor of the book resolves, every link into this repository names a file that exists, and a
link into the middle of a chapter stops at its target although the labs above it take their size later.

usage: python3 test/links.py             (needs dist/ served, see test/served.py)
       python3 test/links.py --static    without the browser: only whether the targets exist (tools/consistency.py uses it)
       python3 test/links.py --outside   also asks every external address once and lists those that do not answer; not in CI,
                                         because some sites refuse programs
"""
import glob, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = 'https://github.com/JUPiTER-JVCK/CODEX_LMS/'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
problems = []


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok:
        problems.append(text)


def slug(s):
    return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', str(s).lower()))


def walk(blocks):
    for b in blocks:
        yield b
        if isinstance(b.get('blocks'), list):
            yield from walk(b['blocks'])


def strings(value):
    """Every text of a block except the code, whose links are examples."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k not in ('code', 'solution', 'starter', 'check', 'out', 'page'):
                yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def main():
    from build import assemble
    chapters = assemble()['chapters']
    with open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8') as f:
        special = {s['id'] for s in json.load(f)['special']}
    anchors, inside, outside = {}, [], {}
    for c in chapters:
        have = anchors[c['id']] = set()
        for b in walk(c['blocks']):
            if b.get('id'):
                have.add(b['id'])
            if b['t'] == 'cmd':
                have.add('cmd-' + (b.get('id') or slug(b['name'])))
            if b['t'] == 'widget' and b['args'].get('title'):
                have.add('lab-' + (b['args']['id'] if isinstance(b['args'].get('id'), str) else slug(b['args']['title'])))
    # places without a mark of their own on the page: the steps of a project, and a card under its bare ID (its mark is cmd-ID)
    unmarked = {f"{c['id']}/{b['id']}" for c in chapters for p in c['blocks'] if p['t'] == 'project' for b in walk(p['blocks']) if b['t'] == 'h' and b.get('id')}
    unmarked |= {f"{c['id']}/{b['id']}" for c in chapters for b in walk(c['blocks']) if b['t'] == 'cmd' and b.get('id')}
    sources = [(c['id'], s) for c in chapters for s in strings(c)]
    for path in glob.glob(os.path.join(ROOT, 'src', '*.js')):
        with open(path, encoding='utf-8') as f:
            sources.append((os.path.basename(path), f.read()))
    for where, text in sources:
        for m in re.finditer(r'\]\(#([a-z0-9/_-]+)\)|href=\\?["\']#([a-z0-9/_-]+)\\?["\']', text):
            inside.append((where, m[1] or m[2]))
        for m in re.finditer(r'\]\((https?://[^)\s]+(?:\([^)\s]*\)[^)\s]*)?)\)|href=\\?["\'](https?://[^"\'\\]+)', text):
            outside.setdefault(m[1] or m[2], where)
    bad = []
    for where, target in inside:
        ident, _, anchor = target.partition('/')
        if ident not in anchors and ident not in special or anchor and ident in anchors and anchor not in anchors[ident]:
            bad.append((where, target))
    expect(not bad and len(inside) > 1000, '%d internal links resolve %s' % (len(inside), bad[:8]))
    ours = [u for u in outside if u.startswith(HERE)]
    gone = [u for u in ours if (m := re.match(r'(?:tree|blob)/main/([^#?]+)', u[len(HERE):])) and not os.path.exists(os.path.join(ROOT, m[1]))]
    expect(not gone, '%d links into this repository name files that exist %s' % (len(ours), gone))
    only_http = ('http://www.visual6502.org/',)       # it offers nothing else
    plain = [u for u in outside if u.startswith('http://') and u not in only_http and not re.match(r'http://(localhost|127\.|192\.168\.|10\.|[\w.-]+\.(example|test|lan|local|arpa|invalid))', u)]
    expect(not plain, 'links to the outside use https %s' % plain[:5])

    if '--outside' in sys.argv:
        def ask(u):
            r = subprocess.run(['curl', '-sL', '-m', '20', '-A', 'Mozilla/5.0', '-o', os.devnull, '-w', '%{http_code}', u], capture_output=True, text=True)
            return r.stdout, u
        real = [u for u in outside if u.startswith('https://') and not u.startswith(HERE) and '.example' not in u]
        with ThreadPoolExecutor(12) as pool:
            for code, u in pool.map(ask, real):
                if code != '200':
                    print('     ', code, u, '(in %s)' % outside[u])

    if '--static' in sys.argv:
        print('problems:', len(problems))
        sys.exit(1 if problems else 0)

    from playwright.sync_api import sync_playwright
    from served import BASE
    targets = ['distributed/lab-raft', 'tcp/tcp-ex-bdp', 'machine/mach-ex-program', 'net-reach/cmd-ping', 'ai-transformer/lab-attention', 'crypto-pki/transparency', 'routing/practice', 'stats/bayes']
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pages = [(w, t, browser.new_page(viewport={'width': w, 'height': 850})) for w in (1180, 390) for t in targets]
        for _, t, page in pages:
            page.goto(BASE + t)
        pages[-1][2].wait_for_timeout(3500)
        where = "t => { const e = document.getElementById(t) || document.getElementById(t.split('/')[1]); if (!e) return null; return [Math.round(e.getBoundingClientRect().top), Math.round(scrollY + innerHeight), document.documentElement.scrollHeight]; }"
        for w, t, page in pages:
            # the page scrolls smoothly and labs still grow on a slow machine: read once it has stood still for 1.5 s
            r, still, end = page.evaluate(where, t), 0, time.time() + 30
            while still < 5 and time.time() < end:
                page.wait_for_timeout(300)
                r, before = page.evaluate(where, t), r
                still = still + 1 if r == before else 0
            expect(r and (30 <= r[0] <= 90 or r[1] >= r[2] - 2), '#%s at %d px stops at its target %s' % (t, w, r))
        # on a slow computer the labs above the target take their size one after the other, the last ones long after the jump
        page = browser.new_page(viewport={'width': 1180, 'height': 850})
        page.add_init_script("addEventListener('DOMContentLoaded', () => { document.documentElement.style.overflowAnchor = 'none'; })")   # not every browser helps
        page.goto(BASE + 'stats/bayes')
        for _ in range(3):
            page.wait_for_timeout(2000)
            page.evaluate("() => { document.querySelector('main p').style.paddingBottom = (parseFloat(getComputedStyle(document.querySelector('main p')).paddingBottom) + 200) + 'px'; }")
        page.wait_for_timeout(400)
        top = page.evaluate("() => Math.round(document.getElementById('stats/bayes').getBoundingClientRect().top)")
        expect(30 <= top <= 90, 'a jump stays at its target while something above grows for six seconds [%d]' % top)
        page.mouse.wheel(0, -500)
        page.wait_for_timeout(300)
        page.evaluate("() => { document.querySelector('main p').style.paddingBottom = '900px'; }")
        page.wait_for_timeout(400)
        away = page.evaluate("() => Math.round(document.getElementById('stats/bayes').getBoundingClientRect().top)")
        expect(away > 300, 'and lets go as soon as the reader scrolls [%d]' % away)
        # a lab can keep the page busy for longer than the reader waits for things to settle, so it looks once more after that
        busy = browser.new_page(viewport={'width': 1180, 'height': 850})
        busy.add_init_script("addEventListener('DOMContentLoaded', () => { document.documentElement.style.overflowAnchor = 'none'; })")
        busy.goto(BASE + 'stats/bayes')
        busy.wait_for_timeout(500)
        busy.evaluate("() => { document.querySelector('main p').style.paddingBottom = '600px'; const end = Date.now() + 3500; while (Date.now() < end); }")
        try:     # the page scrolls smoothly: give it the time to arrive
            busy.wait_for_function("() => { const t = document.getElementById('stats/bayes').getBoundingClientRect().top; return t >= 30 && t <= 90; }", timeout=8000)
        except Exception:
            pass
        top = busy.evaluate("() => Math.round(document.getElementById('stats/bayes').getBoundingClientRect().top)")
        expect(30 <= top <= 90, 'a jump stays at its target after the page was busy for longer than three seconds [%d]' % top)
        # the reader itself takes every old address to a place that exists
        page.goto(BASE + 'welcome')
        redirects = page.evaluate('() => window.__BOOK.redirects')
        with open(os.path.join(ROOT, 'docs/restructure/baseline.json'), encoding='utf-8') as f:
            old = list(json.load(f)['routes'])
        now = dict(zip(old, page.evaluate('old => old.map(window.__core.redirect)', old)))
        dead = [(a, b) for a, b in now.items() if b.partition('/')[0] not in anchors or '/' in b and b.partition('/')[2] not in anchors[b.partition('/')[0]]]
        expect(not dead and len(old) > 5000, 'all %d places of the old book lead somewhere %s' % (len(old), dead[:8]))
        lost = []
        for a in redirects:
            page.evaluate("a => { location.hash = 'contents'; }", a)
            page.wait_for_function("() => document.querySelector('#toclist')")
            page.evaluate("a => { location.hash = a; }", a)
            page.wait_for_timeout(60)
            r = page.evaluate("() => { const t = decodeURIComponent(location.hash.slice(1)); return [t, !t.includes('/') || Boolean(document.getElementById(t) || document.getElementById(t.split('/')[1]))]; }")
            to = page.evaluate('a => window.__core.redirect(a)', a)
            if r[0] != to or not r[1] and to not in unmarked:
                lost.append((a, r))
        expect(not lost, '%d redirects open their new place %s' % (len(redirects), lost[:8]))
        browser.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
