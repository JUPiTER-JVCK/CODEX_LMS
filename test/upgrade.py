"""Load progress saved by v1.5.1 and v2.4.6 into the current web reader.

The old books are read from those tags. Every practice id that was marked done
must still count as done, the placeholder values and the theme must stay, and
the last chapter must still open, including a chapter whose id has since moved.

usage: python3 test/upgrade.py        (needs dist/ served, see test/served.py)
"""
import json
import os
import re
import subprocess
import sys
from playwright.sync_api import sync_playwright
from served import BASE, ORIGIN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def ensure_tag(tag):
    """CI checks out one commit, so the release tag is not there until it is fetched."""
    probe = subprocess.run(['git', 'rev-parse', '--verify', '--quiet', tag + '^{commit}'],
                           cwd=ROOT, capture_output=True)
    if probe.returncode == 0:
        return
    subprocess.check_call(['git', 'fetch', '--depth=1', 'origin', 'refs/tags/%s:refs/tags/%s' % (tag, tag)], cwd=ROOT)


def book_at(tag):
    ensure_tag(tag)
    html = subprocess.check_output(['git', 'show', '%s:dist/index.html' % tag], cwd=ROOT, text=True)
    match = re.search(r'<script id="book-data" type="application/json">(.*?)</script>', html)
    if not match:
        raise SystemExit('no book data in ' + tag)
    return json.loads(match.group(1))


def item_ids(data):
    ids = []
    for chapter in data['chapters']:
        for block in chapter.get('blocks') or []:
            if block.get('t') in ('exercise', 'checkpoint') and block.get('id'):
                ids.append(block['id'])
            elif block.get('t') == 'project' and block.get('id'):
                steps = [b for b in (block.get('blocks') or []) if b.get('t') == 'h' and b.get('level') == 3]
                for i in range(len(steps)):
                    ids.append(block['id'] + '#' + str(i))
    return ids


def old_save(tag, last, data=None):
    data = data if data is not None else book_at(tag)
    done = {item: 1 for item in item_ids(data)}
    save = {
        'vals': {'host': '10.0.0.8', 'user': 'reader'},
        'done': done,
        'theme': 'dark',
        'last': last,
    }
    if tag == 'v2.4.6':
        save['open'] = ['start', 'sec']
    return save, done


def fresh(browser, state):
    page = browser.new_context(storage_state={
        'cookies': [],
        'origins': [{'origin': ORIGIN.rstrip('/'), 'localStorage': [{'name': 'ppp-v1', 'value': json.dumps(state)}]}],
    }).new_page()
    page.on('pageerror', lambda e: bad.append(str(e)) or print('FAIL page error:', e))
    page.goto(BASE + 'contents')
    page.wait_for_timeout(700)
    return page


def marked(page, item):
    return page.evaluate(
        '''(id) => {
          const done = (window.__core && window.__core.S && window.__core.S.done) || {};
          const v = done[id];
          return v !== undefined && v !== false && v !== null;
        }''',
        item,
    )


def current_titles():
    toc = json.load(open(os.path.join(ROOT, 'dist', 'toc.json'), encoding='utf-8'))
    return {chapter['id']: chapter['title'] for chapter in toc['chapters']}


def redirects():
    return json.load(open(os.path.join(ROOT, 'data', 'redirects.json'), encoding='utf-8'))


def last_place(tag, data):
    """A saved last chapter: one that moved, when the old book has one, otherwise one that is still here."""
    here = current_titles()
    moved = redirects()
    if tag == 'v1.5.1':
        for chapter in data['chapters']:
            target = moved.get(chapter['id'])
            if target and chapter['id'] not in here:
                dest = target.split('/')[0]
                return chapter['id'], here[dest]
        raise SystemExit('v1.5.1 has no chapter that later moved')
    for chapter in data['chapters']:
        if chapter['id'] in here and chapter['id'] != 'welcome':
            return chapter['id'], here[chapter['id']]
    raise SystemExit(tag + ' has no chapter that is still in the book')


def check_release(browser, tag):
    data = book_at(tag)
    last, expect_title = last_place(tag, data)
    state, done = old_save(tag, last, data)
    page = fresh(browser, state)
    missing = [item for item in done if not marked(page, item)]
    # v1.5.1 stored this exercise under its old id. The reader copies it to the current id.
    if tag == 'v1.5.1' and 'rfdev-layers-ex-ad' in missing and marked(page, 'ble-ex-ad'):
        missing = [item for item in missing if item != 'rfdev-layers-ex-ad']
    check(not missing, tag + ' keeps every marked practice item' + ('' if not missing else ': ' + ', '.join(missing[:8])))
    check(page.evaluate("() => window.__core.S.vals.host") == '10.0.0.8', tag + ' keeps the saved placeholder')
    check(page.evaluate("() => window.__core.S.theme") == 'dark', tag + ' keeps the saved theme')
    theme = page.evaluate("() => document.documentElement.getAttribute('data-theme') || document.body.getAttribute('data-theme') || ''")
    check(theme == 'dark', tag + ' applies the saved dark theme, got ' + theme)
    cont = page.locator('a.btn', has_text='Continue:')
    check(cont.count() == 1, tag + ' offers Continue for the saved chapter')
    if cont.count() == 1:
        label = cont.inner_text()
        href = cont.get_attribute('href') or ''
        check(expect_title in label, tag + ' Continue names the chapter that holds the old place: ' + label)
        check(href.startswith('#'), tag + ' Continue link is a chapter address')
    invented = page.evaluate("() => window.__core.S.completed || {}")
    check(not any(invented.get(item) for item in list(done)[:20]), tag + ' does not invent completion dates for an old save')
    page.evaluate("() => { window.__core.S.theme = 'light'; window.__core.save(); }")
    page.wait_for_timeout(500)
    page.reload()
    page.wait_for_timeout(700)
    still = [item for item in done if item != 'rfdev-layers-ex-ad' and not marked(page, item)]
    check(not still, tag + ' still has the marked items after a save and a reload')
    check(page.evaluate("() => window.__core.S.vals.user") == 'reader', tag + ' still has the placeholder after a reload')
    stored = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
    check(stored.get('vals', {}).get('host') == '10.0.0.8', tag + ' saved file still holds the placeholder')
    page.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        check_release(browser, 'v1.5.1')
        check_release(browser, 'v2.4.6')
        browser.close()
    if bad:
        print(len(bad), 'failed')
        sys.exit(1)
    print('upgrade checks passed')


if __name__ == '__main__':
    main()
