"""The SQL workbench against the book: every stored result is what the engine in the page returns, every task accepts its own
answer and refuses something else, and the buttons do what they say.

usage: python3 test/sqlviz.py      (needs dist/ served on http://localhost:8765)
"""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://localhost:8765/index.html#'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
problems = []

CHECK = """async (a) => {
  const L = window.__sqllab, fresh = async () => { const db = await L.open(a.db); if (a.setup) db.run(a.setup); return db; }, bad = [];
  let db = await fresh();
  const first = L.query(db, a.sql);
  db.close();
  if (a.out) {
    const rows = first.rows.slice(0, 12), more = Math.max(0, first.rows.length - 12), close = (x, y) => x === y || typeof x === 'number' && typeof y === 'number' && Math.abs(x - y) <= 1e-9 * Math.max(1, Math.abs(x));
    if (JSON.stringify(first.cols) !== JSON.stringify(a.out.cols) || more !== (a.out.more || 0) || rows.length !== a.out.rows.length || !rows.every((r, i) => r.every((v, j) => close(v, a.out.rows[i][j])))) bad.push('the stored result differs: ' + JSON.stringify([first.cols, rows[0], more]));
  } else if (first.cols.length) bad.push('no stored result');
  for (const t of a.tasks || []) {
    db = await fresh();
    const right = L.query(db, t.answer);
    db.close();
    if (!right.rows.length) bad.push('a task whose answer is empty: ' + t.ask);
    if (!L.same(right, right, t.ordered)) bad.push('an answer that does not match itself: ' + t.ask);
    if (L.same({ rows: right.rows.slice(1) }, right, t.ordered)) bad.push('a missing row goes unnoticed: ' + t.ask);
    if (t.ordered && right.rows.length > 1 && L.same({ rows: right.rows.slice().reverse() }, right, true)) bad.push('the order does not matter although it should: ' + t.ask);
  }
  return bad;
}"""


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok:
        problems.append(text)


def walk(blocks):
    for b in blocks:
        yield b
        if isinstance(b.get('blocks'), list):
            yield from walk(b['blocks'])


def main():
    from build import assemble
    found = [(c['id'], b['args']) for c in assemble()['chapters'] for b in walk(c['blocks']) if b['t'] == 'widget' and b['name'] == 'sqlplay']
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1100, 'height': 900})
        errors, outside = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: outside.append(r.url) if not r.url.startswith(('http://localhost:8765/', 'data:', 'blob:')) else None)
        page.goto(BASE + 'sql')
        page.wait_for_function('() => window.__sqllab')
        for i, (chapter, args) in enumerate(found):
            bad = page.evaluate(CHECK, args)
            expect(not bad, '%s, workbench %d (%s): %d tasks %s' % (chapter, i, args.get('title', 'untitled'), len(args.get('tasks', [])), '; '.join(bad)))

        lab = page.locator('.wmount[data-w="sqlplay"]').filter(has_text='Six questions about the campus')
        lab.scroll_into_view_if_needed()
        area, task = lab.locator('textarea'), lab.locator('.q-tasks li').nth(1)
        area.fill('SELECT s.name, COUNT(d.id) FROM sites s LEFT JOIN devices d ON d.site_id = s.id WHERE d.capacity >= 10 GROUP BY s.id')
        task.get_by_role('button', name='Check').click()
        page.wait_for_timeout(1500)
        expect('Not yet' in task.inner_text(), 'the tempting wrong query (WHERE instead of ON) is refused')
        area.fill('SELECT name, (SELECT count(*) FROM devices WHERE site_id = sites.id AND capacity > 9) FROM sites')
        task.get_by_role('button', name='Check').click()
        page.wait_for_timeout(500)
        expect('Same rows' in task.inner_text(), 'a different query with the same rows is accepted')
        area.fill('DELETE FROM inspections')
        lab.get_by_role('button', name='Run').click()
        page.wait_for_timeout(300)
        expect('3 rows changed' in lab.locator('.q-out').inner_text(), 'a DELETE says how many rows it changed')
        lab.get_by_role('button', name='Reset').click()
        lab.get_by_role('button', name='Run').click()
        page.wait_for_timeout(500)
        expect(lab.locator('.q-out tbody tr').count() == 3, 'Reset brings the rows back')
        area.fill('SELECT * FROM nowhere')
        lab.get_by_role('button', name='Run').click()
        page.wait_for_timeout(300)
        expect('no such table' in lab.locator('.q-err').inner_text(), 'a mistake shows the message of the engine')
        area.fill('SELECT * FROM devices WHERE site_id = 1')
        lab.get_by_role('button', name='Explain plan').click()
        page.wait_for_timeout(300)
        expect('SEARCH' in lab.locator('.q-plan').inner_text(), 'the plan names the index')
        expect(not errors and not outside, 'no page errors, no requests to the outside %s' % (errors + outside)[:3])
        browser.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
