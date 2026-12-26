"""Practice Hub review queue: export and import link, and a due item.

Needs the built page (dist/), including src/ws-0-review.js and src/review.add.css.
The lead rebuilds dist after this work lands. Until that rebuild, this test
fails against the committed dist/.

usage: python3 test/review.py        (needs dist/ served, see test/served.py)
"""
import json
import os
import sys
from datetime import date, timedelta

from playwright.sync_api import sync_playwright
from served import BASE, ORIGIN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEM = 'tls-ex-parse-suite'
TITLE = 'Decode a cipher suite'
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def fresh(browser, route='practice', state=None):
    ctx_opts = {}
    if state is not None:
        ctx_opts['storage_state'] = {
            'cookies': [],
            'origins': [{'origin': ORIGIN.rstrip('/'), 'localStorage': [{'name': 'ppp-v1', 'value': json.dumps(state)}]}],
        }
    page = browser.new_context(**ctx_opts).new_page()
    page.on('pageerror', lambda e: bad.append(str(e)) or print('FAIL page error:', e))
    page.goto(BASE + route)
    page.wait_for_timeout(700)
    return page


def main():
    two_days_ago = (date.today() - timedelta(days=2)).isoformat()
    due_save = {
        'vals': {},
        'done': {ITEM: 1},
        'completed': {ITEM: two_days_ago},
        'theme': '',
        'last': '',
        'open': None,
    }
    old_save = {
        'vals': {'host': '10.0.0.1'},
        'done': {ITEM: 1},
        'theme': 'dark',
        'last': 'tls',
    }
    with sync_playwright() as p:
        browser = p.chromium.launch()

        page = fresh(browser, 'practice', due_save)
        check(page.locator('#page h1.ct').inner_text() == 'Practice Hub', 'the Practice Hub opens')
        page.wait_for_selector('#hub-filters')
        check(page.locator('[data-hub="type"]').count() == 1, 'the Practice Hub filters by type')
        check(page.locator('[data-hub="part"]').count() == 1, 'the Practice Hub filters by part')
        check(page.locator('[data-hub="done"]').count() == 1, 'the Practice Hub filters by done or not done')
        check(page.locator('#what-next').count() == 1, 'the Practice Hub offers What next')
        check(page.locator('#hub-filters .hub-next a[href^="#"]').count() == 1, 'What next links to the suggested item')
        order = page.evaluate("""() => {
          const next = document.querySelector('#what-next');
          const term = document.querySelector('#page .wmount[data-w="sim"]');
          return !!(next && term && (next.compareDocumentPosition(term) & Node.DOCUMENT_POSITION_FOLLOWING));
        }""")
        check(order, 'What next is above the practice terminal')
        before = page.locator('h3.s + .tw tbody tr').count()
        page.select_option('[data-hub="type"]', 'Checkpoint')
        page.wait_for_timeout(100)
        visible = page.locator('h3.s + .tw tbody tr:not([hidden])')
        kinds = visible.evaluate_all('rows => rows.map(r => r.cells[0].textContent.trim())')
        check(before > 20, 'the unfiltered list is the long practice list')
        check(kinds and all(k == 'Checkpoint' for k in kinds), 'the type filter leaves only checkpoints')
        check(len(kinds) < before, 'the type filter shortens the list')
        page.select_option('[data-hub="type"]', 'all')
        link = page.locator('#review-hub a[href="#values"]')
        check(link.count() >= 1, 'the Practice Hub shows the export and import link')
        check('Export and import' in (link.first.inner_text() if link.count() else ''), 'the link names export and import')
        check(page.locator('#review-hub [data-pg="export"]').count() >= 1, 'the Practice Hub mounts the export control')
        check(page.locator('#review-hub [data-pg="pick"]').count() >= 1, 'the Practice Hub mounts the import control')
        due = page.locator('#review-hub .rv-item[data-rv-id="%s"]' % ITEM)
        check(due.count() == 1, 'a due item appears on the Practice Hub')
        check(TITLE in (due.inner_text() if due.count() else ''), 'the due item names the practice item')
        href = due.locator('a.rv-link').get_attribute('href') if due.count() else ''
        check(href == '#tls/' + ITEM, 'the due item links to the practice item')
        rule = page.locator('#review-hub .rv-rule').inner_text() if page.locator('#review-hub .rv-rule').count() else ''
        check('one day after its completion date' in rule and '30 days' in rule, 'the hub states the review rule')
        check('press Record review' in rule and 'open it from this list' not in rule, 'the hub does not say that opening an item records a review')
        due.locator('a.rv-link').click()
        page.wait_for_timeout(500)
        check(page.evaluate('() => location.hash') == '#tls/' + ITEM, 'opening a due item navigates to the practice item')
        opened = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check(not (opened.get('reviews') or {}).get(ITEM), 'opening a due item does not record a review')
        page.close()

        page_mark = fresh(browser, 'practice', due_save)
        page_mark.locator('#review-hub .rv-item[data-rv-id="%s"] [data-rv-done]' % ITEM).click()
        page_mark.wait_for_timeout(500)
        marked = page_mark.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        rec = (marked.get('reviews') or {}).get(ITEM) or {}
        check(rec.get('count') == 1 and rec.get('last') == date.today().isoformat(), 'Record review writes last, due and count')
        page_mark.close()

        page2 = fresh(browser, 'practice', old_save)
        check(page2.locator('#page h1.ct').inner_text() == 'Practice Hub', 'an old save without reviews still opens the Practice Hub')
        check(page2.evaluate('() => window.__core.S.done["%s"]' % ITEM) not in (None, False), 'the old done item is still done')
        check(page2.evaluate('() => (window.__core.S.completed || {})["%s"]' % ITEM) in (None, ''), 'the old done item is left with no completion date')
        check(page2.evaluate('() => window.__core.S.reviews') in (None, {}), 'an old save does not invent a reviews field on load')
        due_old = page2.locator('#review-hub .rv-item[data-rv-id="%s"]' % ITEM)
        check(due_old.count() == 1, 'the old done item is listed so Record review can start the schedule')
        check(page2.locator('#review-hub h2#review').count() == 1, 'due reviews are listed first on the hub')
        page2.close()

        today = date.today().isoformat()
        fresh_done = {
            'done': {ITEM: 1},
            'completed': {ITEM: today},
        }
        page3 = fresh(browser, 'practice', fresh_done)
        check(page3.locator('#review-hub .rv-item[data-rv-id="%s"]' % ITEM).count() == 0, 'an item finished today is not yet due')
        page3.close()

        snap_page = fresh(browser, 'values', {
            'done': {ITEM: 1},
            'completed': {ITEM: two_days_ago},
            'reviews': {ITEM: {'last': two_days_ago, 'due': two_days_ago, 'count': 1}},
            'futureNote': 'keep-me',
        })
        snap = snap_page.evaluate('() => window.__progress.snapshotState(window.__core.S)')
        check(snap.get('format') == 1, 'export still writes format 1')
        rev = (snap.get('reviews') or {}).get(ITEM) or {}
        check(rev.get('count') == 1 and rev.get('due') == two_days_ago, 'export still round-trips reviews as an unknown field')
        check(snap.get('futureNote') == 'keep-me', 'export still round-trips other unknown fields')
        snap_page.close()
        browser.close()

    src = open(os.path.join(ROOT, 'src/ws-0-review.js'), encoding='utf-8').read()
    check('K.S.reviews' in src and 'dueDate' in src, 'the review widget stores reviews in saved progress')
    print('problems:', len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
