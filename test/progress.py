"""Export and import of saved progress: validation, preview-before-write, old saves, and the completed field.

The progress widget is mounted on #values.

usage: python3 test/progress.py        (needs dist/ served, see test/served.py)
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
    page.wait_for_timeout(600)
    return page


def mount_progress(page):
    page.evaluate('''() => {
      const slot = document.querySelector('#page') || document.body;
      const w = document.createElement('div');
      w.id = 'pg-test';
      slot.appendChild(w);
      w.appendChild(window.__widgets.progress());
    }''')


def main():
    old_save = {'vals': {'host': '10.0.0.1'}, 'done': {'a': 1, 'b': False}, 'theme': 'dark', 'last': 'dns'}
    good_import = {
        'vals': {'host': '192.168.1.1'},
        'done': {'ex-1': 1},
        'completed': {'ex-1': '2025-01-15'},
        'theme': 'light',
        'last': 'welcome',
    }
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = fresh(browser, 'values', old_save)
        check(page.evaluate('() => !!window.__progress'), '__progress helpers are defined')
        check(page.locator('[data-pg="export"]').count() == 1, 'My Values mounts the export control')

        v = page.evaluate('x => window.__progress.validateProgress(x)', old_save)
        check(v['ok'] and v['data']['done']['a'] == 1 and v['data'].get('completed') == {}, 'old saves without completed validate')

        bad_file = page.evaluate('x => window.__progress.validateProgress(x)', {'done': 'not-an-object'})
        check(not bad_file['ok'], 'invalid done is rejected')

        bad_date = page.evaluate('x => window.__progress.validateProgress(x)', {'completed': {'x': '15-01-2025'}})
        check(not bad_date['ok'], 'malformed completed dates are rejected')

        feb30 = page.evaluate('x => window.__progress.validateProgress(x)', {'completed': {'ex': '2025-02-30'}})
        check(not feb30['ok'], '2025-02-30 is rejected')

        feb28 = page.evaluate('x => window.__progress.validateProgress(x)', {'completed': {'ex': '2025-02-28'}})
        check(feb28['ok'], '2025-02-28 is accepted')

        before = page.evaluate('() => window.__progress.snapshotState(window.__core.S)')
        check(before['vals'].get('host') == '10.0.0.1', 'snapshot reads current progress')

        page.wait_for_timeout(400)
        ls_before = page.evaluate("() => localStorage.getItem('ppp-v1')")

        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as tmp:
            json.dump(good_import, tmp)
            preview_path = tmp.name
        page.set_input_files('[data-pg="file"]', preview_path)
        page.wait_for_timeout(150)
        check('Replace my progress' in page.inner_text('[data-pg="slot"]'), 'preview is shown before write')
        check(page.evaluate("() => localStorage.getItem('ppp-v1')") == ls_before, 'choosing a file and seeing the preview does not change localStorage')
        page.click('[data-pg="cancel"]')
        page.wait_for_timeout(100)
        check(page.evaluate("() => localStorage.getItem('ppp-v1')") == ls_before, 'cancel leaves the old progress in place')
        page.set_input_files('[data-pg="file"]', preview_path)
        page.wait_for_timeout(150)
        check('Replace my progress' in page.inner_text('[data-pg="slot"]'), 'the same file can be chosen again after cancel')
        page.click('[data-pg="cancel"]')
        page.wait_for_timeout(100)
        old_parsed = json.loads(ls_before)
        check(page.evaluate('() => window.__core.S.vals.host') == old_parsed.get('vals', {}).get('host'), 'cancel leaves live state unchanged')
        os.unlink(preview_path)

        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as tmp:
            json.dump(good_import, tmp)
            imp_path = tmp.name
        page.set_input_files('[data-pg="file"]', imp_path)
        page.wait_for_timeout(150)
        page.click('[data-pg="confirm"]')
        page.wait_for_timeout(500)
        check(page.evaluate('() => window.__core.S.vals.host') == '192.168.1.1', 'confirm applies imported vals through the widget')
        check('Progress imported' in (page.text_content('[data-pg="msg"]') or ''), 'confirm leaves the imported message on My Values')
        shown = page.eval_on_selector_all('#page input', 'els => els.map(e => e.value)')
        check('192.168.1.1' in shown, 'My Values inputs show the imported placeholder')
        os.unlink(imp_path)

        page.evaluate("""() => {
          window.showSaveFilePicker = () => Promise.reject(Object.assign(new Error('aborted'), { name: 'AbortError' }));
        }""")
        page.click('[data-pg="export"]')
        page.wait_for_timeout(400)
        toast_txt = page.locator('#toast').text_content() or ''
        check('Progress exported' not in toast_txt, 'cancelled save picker does not toast exported')

        page.evaluate("""() => {
          window.showSaveFilePicker = () => Promise.resolve({
            createWritable: () => Promise.resolve({
              write: () => Promise.resolve(),
              close: () => Promise.resolve(),
            }),
          });
        }""")
        page.click('[data-pg="export"]')
        page.wait_for_timeout(400)
        check('Progress exported' in (page.locator('#toast').text_content() or ''), 'successful save picker toasts exported')

        page.goto(BASE + 'tls')
        page.wait_for_timeout(500)
        box = page.locator('[data-done="tls-ex-parse-suite"]')
        check(box.count() == 1, 'a practice checkbox is on the chapter')
        if box.count():
            box.check()
            page.wait_for_timeout(500)
            marked = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
            day = (marked.get('completed') or {}).get('tls-ex-parse-suite')
            check(marked.get('done', {}).get('tls-ex-parse-suite') not in (None, False), 'checking the box marks the item done')
            check(isinstance(day, str) and len(day) == 10, 'checking the box records a completion date')
            box.uncheck()
            page.wait_for_timeout(500)
            unmarked = page.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
            check(unmarked.get('done', {}).get('tls-ex-parse-suite') in (None, False), 'unchecking clears done')
            check((unmarked.get('completed') or {}).get('tls-ex-parse-suite') == day, 'unchecking keeps the completion date')

        page.close()

        page2 = fresh(browser, 'values', old_save)
        page2.set_input_files('[data-pg="file"]', {
            'name': 'bad.json',
            'mimeType': 'application/json',
            'buffer': b'not json',
        })
        page2.wait_for_timeout(200)
        check(page2.is_visible('.pg-bad') or 'not valid JSON' in (page2.text_content('.pg-msg') or ''), 'bad JSON shows an error and changes nothing')
        still = page2.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check(still.get('vals', {}).get('host') == '10.0.0.1', 'bad file leaves storage alone')
        page2.close()
        browser.close()

    grid_src = open(os.path.join(ROOT, 'src/ws-code-d-grid.js'), encoding='utf-8').read()
    check('markBitSolved' in grid_src and 'K.noteCompleted' in grid_src, 'bitgrid marks done through noteCompleted when the helper exists')
    print('(Bit completion dates in saved progress need engine noteCompleted; not exercised in the browser here.)')

    print('problems:', len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()