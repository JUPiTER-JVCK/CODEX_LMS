"""Learning paths: open the paths page and follow one chapter link.

The page UI is in src/ws-0-paths.js. The engine must list `paths` in EXTRA and
mount the `paths` widget, as written in docs/expand/notes/2e-lead.md. Until the
lead applies that change and rebuilds dist/, #paths is not a known page and this
test cannot pass.

usage: python3 test/paths.py        (needs dist/ served, see test/served.py)
"""
import json
import os
import sys
from playwright.sync_api import sync_playwright
from served import BASE, DIST, ORIGIN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'hardware'}
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def main():
    with open(os.path.join(DIST, 'toc.json'), encoding='utf-8') as f:
        toc = json.load(f)
    known = {c['id'] for c in toc['chapters']}
    special = {s['id'] for s in toc.get('special') or []}

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context().new_page()
        page.on('pageerror', lambda e: bad.append(str(e)) or print('FAIL page error:', e))
        page.goto(BASE + 'paths')
        page.wait_for_timeout(600)

        heading = page.locator('#page h1.ct')
        title = heading.inner_text() if heading.count() else ''
        check(title == 'Learning Paths', 'the paths page is open (heading %r)' % title)
        check(page.locator('.lp-wrap').count() == 1, 'the paths widget is mounted')
        check(page.locator('[data-path]').count() >= 7, 'at least seven named routes are shown')

        names = page.locator('.lp-name').all_inner_texts()
        for want in ('First steps', 'Programming', 'Networks', 'Security', 'Data and machine learning', 'Systems and hardware', 'Servers and cloud'):
            check(want in names, 'route %r is listed' % want)
        networks = page.locator('[data-path="networks"]').inner_text()
        check('c-memory' not in networks and 'C and Memory' not in networks, 'Networks does not include c-memory')
        data_path = page.locator('[data-path="data"]').inner_text()
        check('Maths for Machine Learning' in data_path, 'Data and machine learning includes ml-maths')
        data_order = page.eval_on_selector_all('[data-path="data"] .lp-ol a[href^="#"]', 'els => els.map(e => e.getAttribute("href"))')
        check('#ml' in data_order and '#ml-maths' in data_order and data_order.index('#ml') < data_order.index('#ml-maths'),
              'Data and machine learning puts ml before ml-maths')
        systems = page.locator('[data-path="systems"]').inner_text()
        check('C and Memory' in systems and 'Embedded Hardware' in systems, 'Systems and hardware includes c-memory and hw-embedded')

        hrefs = page.eval_on_selector_all('.lp-wrap a[href^="#"]', 'els => els.map(e => e.getAttribute("href"))')
        ids = [h[1:].split('/')[0] for h in hrefs if h and h != '#contents']
        check(ids, 'the page offers chapter links')
        unknown = sorted({i for i in ids if i not in known})
        check(not unknown, 'every chapter link is in dist/toc.json %s' % unknown)
        blocked = sorted({i for i in ids if i in SKIP})
        check(not blocked, 'unwritten chapters are left out %s' % blocked)

        disabled = page.locator('.lp-wrap a[aria-disabled="true"], .lp-wrap a.disabled, .lp-wrap [disabled]')
        check(disabled.count() == 0, 'no chapter link is locked')

        go = page.locator('[data-paths-go="first"]')
        check(go.count() == 1, 'First steps offers a continue link')
        target = (go.get_attribute('href') or '').lstrip('#')
        check(target in known and target not in SKIP, 'the continue link names a written chapter (%r)' % target)
        go.click()
        page.wait_for_timeout(500)
        check(page.evaluate('() => location.hash.replace(/^#/, "").split("/")[0]') == target,
              'following the continue link opens that chapter')
        shown = page.locator('#page h1.ct')
        check(shown.count() == 1 and shown.inner_text() != 'Learning Paths',
              'the chapter page is showing after the link is followed')

        if 'paths' not in special:
            print('note: dist/toc.json has no special page "paths" until the lead updates tools/build.py SPECIAL')

        browser.close()

    if bad:
        print('%d failure(s)' % len(bad))
        sys.exit(1)
    print('all ok')


if __name__ == '__main__':
    main()
