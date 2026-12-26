"""Notes and bookmarks: old saves, chapter page, list, export, import, merge, replace, and bad fields.

The notes UI is drawn by src/ws-0-notes.js after the chapter page. Export and import still go
through the progress widget on My Values.

usage: python3 test/notes.py        (needs dist/ served, see test/served.py)
"""
import json
import os
import sys
import tempfile
from playwright.sync_api import sync_playwright
from served import BASE, ORIGIN


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def fresh(browser, route='welcome', state=None):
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
    old_save = {'vals': {'host': '10.0.0.1'}, 'done': {'a': 1}, 'theme': 'dark', 'last': 'dns'}
    with_notes = {
        'vals': {},
        'done': {},
        'theme': 'dark',
        'last': 'dns',
        'notes': {'dns': {'text': 'Read the resolver twice.', 'updated': '2026-03-01'}},
        'bookmarks': [{'href': 'dns/practice', 'title': 'Practice'}],
    }
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = fresh(browser, 'dns', old_save)
        check(page.evaluate('() => !!window.__notes'), '__notes helpers are defined')
        check(page.locator('[data-notes="bar"]').count() == 1, 'a chapter page shows the notes bar')
        check(page.evaluate('() => window.__core.S.notes') in (None, {}), 'an old save opens with no notes')
        check(page.evaluate('() => window.__core.S.bookmarks') in (None, []), 'an old save opens with no bookmarks')

        page.click('[data-notes="mark"]')
        page.wait_for_timeout(400)
        saved = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        marks = saved.get('bookmarks') or []
        check(len(marks) == 1 and isinstance(marks[0].get('href'), str) and marks[0].get('title'), 'bookmarking the current place writes href and title')

        page.fill('[data-notes="text"]', 'Remember the cache.')
        page.click('[data-notes="save"]')
        page.wait_for_timeout(400)
        saved = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        notes = saved.get('notes') or {}
        check(any(v.get('text') == 'Remember the cache.' for v in notes.values()), 'saving a note writes the text')
        check(all(isinstance(v.get('updated'), str) and len(v.get('updated')) == 10 for v in notes.values()), 'saving a note writes an updated date')

        page.click('[data-notes="list"]')
        page.wait_for_timeout(200)
        panel = page.inner_text('[data-notes="panel"]')
        check('Notes and bookmarks' in panel, 'the list names notes and bookmarks')
        check('Remember the cache.' in panel, 'the list shows the note')
        check(marks[0]['href'] in panel or marks[0]['title'] in panel, 'the list shows the bookmark')
        page.click('[data-notes="close"]')

        page.goto(BASE + 'dns/practice')
        page.wait_for_timeout(700)
        check(page.locator('[data-notes="bar"]').count() == 1, 'a section page shows the notes bar')
        page.click('[data-notes="mark"]')
        page.wait_for_timeout(400)
        saved = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        hrefs = [b.get('href') for b in (saved.get('bookmarks') or [])]
        check(any(h == 'dns/practice' or (h or '').startswith('dns/') for h in hrefs), 'a section can be bookmarked')

        page.goto(BASE + 'values')
        page.wait_for_timeout(700)
        snap = page.evaluate('() => window.__progress.snapshotState(window.__core.S)')
        check((snap.get('notes') or {}) and (snap.get('bookmarks') or []), 'export snapshot includes notes and bookmarks')
        check(snap.get('format') == 1, 'export stays at format 1')

        empty = page.evaluate('x => window.__progress.validateProgress(x)', old_save)
        check(empty['ok'], 'a file with no notes or bookmarks still validates')

        good = page.evaluate('x => window.__progress.validateProgress(x)', with_notes)
        check(good['ok'] and good['data']['notes']['dns']['text'] == 'Read the resolver twice.', 'a well formed notes file validates')

        bad_notes = page.evaluate('x => window.__progress.validateProgress(x)', {'notes': {'dns': {'text': 'x'}}})
        check(not bad_notes['ok'], 'a note without an updated date is refused')

        bad_date = page.evaluate('x => window.__progress.validateProgress(x)', {'notes': {'dns': {'text': 'x', 'updated': '2026-02-30'}}})
        check(not bad_date['ok'], 'a note with 2026-02-30 is refused')

        bad_mark = page.evaluate('x => window.__progress.validateProgress(x)', {'bookmarks': [{'href': 'dns'}]})
        check(not bad_mark['ok'], 'a bookmark without a title is refused')

        bad_href = page.evaluate('x => window.__progress.validateProgress(x)', {'bookmarks': [{'href': '', 'title': 'X'}]})
        check(not bad_href['ok'], 'a bookmark with an empty href is refused')

        current = {
            'vals': {}, 'done': {}, 'theme': 'dark', 'last': 'dns',
            'notes': {'dns': {'text': 'Keep this note.', 'updated': '2026-01-02'}},
            'bookmarks': [{'href': 'dns', 'title': 'DNS'}],
        }
        merge_file = {
            'notes': {
                'dns': {'text': 'From the file.', 'updated': '2026-04-01'},
                'tls': {'text': 'A new note.', 'updated': '2026-04-02'},
            },
            'bookmarks': [
                {'href': 'dns', 'title': 'DNS again'},
                {'href': 'tls', 'title': 'TLS'},
            ],
        }
        merged = page.evaluate('([a, b]) => window.__progress.mergeProgress(a, b)', [current, merge_file])
        check((merged.get('notes') or {}).get('dns', {}).get('text') == 'Keep this note.', 'merge keeps an existing note')
        check((merged.get('notes') or {}).get('tls', {}).get('text') == 'A new note.', 'merge adds a note for an address that had none')
        hrefs = [b.get('href') for b in (merged.get('bookmarks') or [])]
        check('dns' in hrefs and 'tls' in hrefs, 'merge adds a bookmark that was not already present')
        check(hrefs.count('dns') == 1, 'merge does not duplicate a bookmark that is already present')

        page2 = fresh(browser, 'values', current)
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as tmp:
            json.dump(merge_file, tmp)
            merge_path = tmp.name
        page2.set_input_files('[data-pg="file"]', merge_path)
        page2.wait_for_timeout(200)
        page2.click('[data-pg="confirm"]')
        page2.wait_for_timeout(500)
        replaced = page2.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check((replaced.get('notes') or {}).get('dns', {}).get('text') == 'From the file.', 'replace writes the note from the file')
        check([b.get('href') for b in (replaced.get('bookmarks') or [])] == ['dns', 'tls'], 'replace writes the bookmarks from the file')
        os.unlink(merge_path)
        page2.close()

        page3 = fresh(browser, 'dns', with_notes)
        check(page3.evaluate("() => (window.__core.S.notes || {}).dns && window.__core.S.notes.dns.text") == 'Read the resolver twice.', 'notes load from an old-format save that already has them')
        check(page3.evaluate("() => (window.__core.S.bookmarks || [])[0] && window.__core.S.bookmarks[0].href") == 'dns/practice', 'bookmarks load from a save that already has them')
        page3.close()

        phone = browser.new_page(viewport={'width': 390, 'height': 844})
        phone.goto(BASE + 'welcome')
        phone.wait_for_timeout(700)
        phone.click('#menu')
        phone.wait_for_timeout(200)
        menu_notes = phone.locator('#side [data-notes="menu"]')
        check(menu_notes.count() == 1 and menu_notes.is_visible(), 'the phone Contents menu has a Notes link')
        menu_notes.click()
        phone.wait_for_timeout(200)
        check(phone.locator('[data-notes="panel"]').count() == 1, 'the phone Notes link opens notes and bookmarks')
        phone.close()
        page.close()
        browser.close()

    src = open(os.path.join(ROOT, 'src/ws-0-notes.js'), encoding='utf-8').read()
    check('bookmarks' in src and 'notes' in src, 'the notes source names both fields')
    print('problems:', len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
