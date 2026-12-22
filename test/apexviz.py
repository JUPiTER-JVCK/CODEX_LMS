"""Every Apex lab in the book starts, fits its card and stays offline, in both themes and at desktop and phone widths.

A lab lives in a shadow root and is unpacked on first use, so this opens the chapters that hold labs and scrolls to each one.

usage: python3 test/apexviz.py [i/n]      (needs dist/ served on http://localhost:8765; i/n runs one share of the chapters, 1/4 .. 4/4)
"""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGIN = 'http://localhost:8765/'
INSPECT = """(id) => {
  const card = document.querySelector('.apx-card[data-lab="' + id + '"]'), host = card.querySelector('.apx-host'), box = host.shadowRoot && host.shadowRoot.querySelector('.apx');
  if (!box) return {mounted: false};
  const right = card.getBoundingClientRect().right + 1, wide = [];
  const scrolls = (e) => { for (let p = e; p && p !== box; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') return true; } return false; };
  box.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.width > 1 && r.right > right && !scrolls(e.parentElement) && !(e instanceof SVGElement && e.tagName !== 'svg')) wide.push((e.className.baseVal ?? e.className ?? '') + ' ' + e.tagName + ' +' + Math.round(r.right - right)); });
  return {mounted: true, height: Math.round(box.getBoundingClientRect().height), wide: wide.slice(0, 4), stopped: (box.querySelector('.apx-err') || {}).textContent || '', nameless: [...box.querySelectorAll('button')].filter(b => !b.textContent.trim() && !b.getAttribute('aria-label') && !b.title).length};
}"""


def main():
    share, of = (int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '1/1').split('/'))
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from build import assemble
    chapters = [(c['id'], [b['args']['id'] for b in c['blocks'] if b['t'] == 'widget' and b['name'] == 'apex']) for c in assemble()['chapters']]
    chapters = [c for c in chapters if c[1]][share - 1::of]
    bad, seen, count = [], [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme, width in (('light', 1180), ('dark', 390)):
            page = browser.new_context(color_scheme=scheme, viewport={'width': width, 'height': 900}, reduced_motion='reduce').new_page()
            page.on('request', lambda r: seen.append(r.url))
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(ORIGIN + 'index.html')
            for chapter, ids in chapters:
                page.evaluate('id => { location.hash = "#" + id }', chapter)
                page.wait_for_selector('.apx-card[data-lab="%s"]' % ids[0], state='attached')
                for ident in ids:
                    page.evaluate("""id => document.querySelector('.apx-card[data-lab="' + id + '"]').scrollIntoView({block: 'start', behavior: 'instant'})""", ident)
                    try:
                        page.wait_for_function("""id => { const r = document.querySelector('.apx-card[data-lab="' + id + '"] .apx-host').shadowRoot; const b = r && r.querySelector('.apx'); return b && b.childElementCount }""", arg=ident, timeout=8000)
                    except Exception:
                        pass
                    r = page.evaluate(INSPECT, ident)
                    where = '%s/%s (%s, %d px): ' % (chapter, ident, scheme, width)
                    count += 1
                    if not r['mounted']:
                        bad.append(where + 'did not start')
                        if sum(b.endswith('did not start') for b in bad) > 3: print('\n'.join(bad)); sys.exit('labs do not start; stopping early')
                        continue
                    if r['stopped']: bad.append(where + r['stopped'])
                    if r['wide']: bad.append(where + 'wider than its card: ' + '; '.join(r['wide']))
                    if r['height'] < 60: bad.append(where + 'is empty')
                    if r['nameless']: bad.append(where + '%d button(s) without a name' % r['nameless'])
                if errors: bad.append('%s (%s): page error %s' % (chapter, scheme, errors[0])); errors.clear()
        browser.close()
    outside = sorted({u for u in seen if not u.startswith((ORIGIN, 'data:', 'blob:', 'about:'))})
    if outside: bad.append('requests left the page: %s' % outside[:5])
    for line in bad: print('FAIL', line)
    print('%d lab views in %d chapters, %d problem(s)' % (count, len(chapters), len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
