"""Export and import of saved progress: validation, preview, merge, replace, format version, unknown fields, old saves, and the completed field.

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
        check(page.evaluate('() => window.__core.S.done.a') == 1, 'an old done item still loads as done')
        check(page.evaluate("() => (window.__core.S.completed || {}).a") in (None, ''), 'an old done item is left with no completion date')

        no_format = page.evaluate('x => window.__progress.validateProgress(x)', {'done': {'ex-1': 1}})
        check(no_format['ok'], 'a file with no format number is accepted')
        format_one = page.evaluate('x => window.__progress.validateProgress(x)', {'format': 1, 'done': {'ex-1': 1}})
        check(format_one['ok'] and format_one['data'].get('format') == 1, 'format 1 is accepted')
        newer = page.evaluate('x => window.__progress.validateProgress(x)', {'format': 2, 'done': {'ex-1': 1}})
        check(not newer['ok'] and 'format 2' in (newer.get('error') or '') and 'format 1' in (newer.get('error') or ''), 'a newer format is refused with a clear message')

        unknown = {'vals': {'host': '10.0.0.1'}, 'done': {'a': 1}, 'theme': 'dark', 'last': 'dns', 'futureNote': 'keep-me'}
        kept = page.evaluate('x => window.__progress.validateProgress(x)', unknown)
        check(kept['ok'] and kept['data'].get('futureNote') == 'keep-me', 'the importer keeps a field it does not know')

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
        preview = page.inner_text('[data-pg="slot"]')
        check('Replace my progress' in preview and 'Merge' in preview, 'preview offers merge and replace before write')
        check('Merge would unmark' in preview and 'Replace would unmark' in preview, 'preview shows what merge and replace would change')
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

        page3 = fresh(browser, 'values', unknown)
        page3.wait_for_timeout(500)
        check(page3.evaluate("() => window.__core.S.futureNote") == 'keep-me', 'the web reader keeps an unknown field on load')
        page3.evaluate('() => { window.__core.S.theme = "dark"; window.__core.save(); }')
        page3.wait_for_timeout(500)
        saved_unknown = page3.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check(saved_unknown.get('futureNote') == 'keep-me', 'the web reader keeps an unknown field on save')
        page3.reload()
        page3.wait_for_timeout(600)
        check(page3.evaluate("() => window.__core.S.futureNote") == 'keep-me', 'the unknown field is still there after a reload')
        snap = page3.evaluate('() => window.__progress.snapshotState(window.__core.S)')
        check(snap.get('futureNote') == 'keep-me' and snap.get('format') == 1, 'export writes the unknown field and format 1')
        check((page3.evaluate("() => window.__core.S.completed || {}") or {}).get('a') in (None, ''), 'loading an old done item does not invent a completion date')
        saved_old = page3.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check((saved_old.get('completed') or {}).get('a') in (None, ''), 'saving an old done item does not invent a completion date')

        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as tmp:
            json.dump({'format': 2, 'done': {'ex-1': 1}}, tmp)
            newer_path = tmp.name
        page3.set_input_files('[data-pg="file"]', newer_path)
        page3.wait_for_timeout(200)
        newer_msg = page3.text_content('[data-pg="msg"]') or ''
        check('format 2' in newer_msg and 'format 1' in newer_msg, 'import refuses a newer format with a clear message')
        still_unknown = page3.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check(still_unknown.get('futureNote') == 'keep-me' and still_unknown.get('vals', {}).get('host') == '10.0.0.1', 'a newer format leaves current progress alone')
        os.unlink(newer_path)

        merge_file = {
            'vals': {'host': '192.168.1.1', 'port': '443'},
            'done': {'b': 1},
            'completed': {'b': '2025-03-04'},
            'theme': 'light',
            'last': 'welcome',
            'futureNote': 'from-file',
            'extraFromFile': 7,
        }
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as tmp:
            json.dump(merge_file, tmp)
            merge_path = tmp.name
        page3.set_input_files('[data-pg="file"]', merge_path)
        page3.wait_for_timeout(150)
        rows = page3.eval_on_selector_all('.pg-sum tr', 'els => els.map(e => [e.children[0].textContent, e.children[1].textContent])')
        row = {a: b for a, b in rows}
        check(row.get('Merge would unmark') == 'none', 'merge preview says finished items stay marked')
        check(row.get('Replace would unmark') == 'a', 'replace preview names the item that would be unmarked')
        check(row.get('Merge would mark') == 'b', 'merge preview names the item the file would add')
        page3.click('[data-pg="merge"]')
        page3.wait_for_timeout(500)
        merged = page3.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check(merged.get('done', {}).get('a') not in (None, False), 'merge keeps an item that was already done')
        check(merged.get('done', {}).get('b') not in (None, False), 'merge adds an item the file marks done')
        check(merged.get('vals', {}).get('host') == '10.0.0.1', 'merge keeps a value the reader already set')
        check(merged.get('vals', {}).get('port') == '443', 'merge fills in a value that was empty')
        check(merged.get('theme') == 'dark', 'merge keeps the current theme')
        check(merged.get('futureNote') == 'keep-me', 'merge keeps the unknown field already saved')
        check(merged.get('extraFromFile') == 7, 'merge keeps an unknown field from the file')
        check((merged.get('completed') or {}).get('a') in (None, ''), 'merge does not invent a date for an old done item')
        check((merged.get('completed') or {}).get('b') == '2025-03-04', 'merge copies a completion date the file recorded')
        check('Progress merged' in (page3.text_content('[data-pg="msg"]') or ''), 'merge leaves the merged message on My Values')

        page3.set_input_files('[data-pg="file"]', merge_path)
        page3.wait_for_timeout(150)
        page3.click('[data-pg="confirm"]')
        page3.wait_for_timeout(500)
        replaced = page3.evaluate("() => JSON.parse(localStorage.getItem('ppp-v1') || '{}')")
        check(replaced.get('done', {}).get('a') in (None, False), 'replace unmarks an item the file does not mark done')
        check(replaced.get('done', {}).get('b') not in (None, False), 'replace marks the item from the file')
        check(replaced.get('vals', {}).get('host') == '192.168.1.1', 'replace writes the file value')
        check(replaced.get('extraFromFile') == 7, 'replace keeps an unknown field from the file')
        check(replaced.get('futureNote') == 'from-file', 'replace writes the unknown field from the file')
        os.unlink(merge_path)
        page3.close()
        browser.close()

    grid_src = open(os.path.join(ROOT, 'src/ws-code-d-grid.js'), encoding='utf-8').read()
    check('markBitSolved' in grid_src and 'K.noteCompleted' in grid_src, 'bitgrid marks done through noteCompleted when the helper exists')
    print('(Bit completion dates in saved progress need engine noteCompleted; not exercised in the browser here.)')

    print('problems:', len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()