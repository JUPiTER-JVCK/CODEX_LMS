"""Browser tests for the sidebar and the Contents page (buildNav and contentsPage in src/engine.js).

Parts open and close, their state survives a reload, and a chapter that is also listed in a second part has two entries
for one page. What must be listed where is read from dist/toc.json. Also covers the `part` argument of the projfinder lab.

usage: python3 test/navviz.py          (needs dist/ served, see test/served.py)
"""
import json, os, sys
from playwright.sync_api import sync_playwright
from served import BASE, DIST, ORIGIN

with open(os.path.join(DIST, 'toc.json'), encoding='utf-8') as f:
    TOC = json.load(f)
CHAPTERS = TOC['chapters']
ITEMS = 1662
problems = []


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def fresh(browser, route, state=None, **options):
    """A new reader: a page with its own storage, which holds `state` if one is given."""
    if state is not None:
        saved = [{'name': 'ppp-v1', 'value': json.dumps(state)}]
        options['storage_state'] = {'cookies': [], 'origins': [{'origin': ORIGIN.rstrip('/'), 'localStorage': saved}]}
    page = browser.new_context(**options).new_page()
    page.set_default_timeout(5000)
    page.on('pageerror', lambda e: problems.append(str(e)) or print('FAIL page error: %s' % e))
    page.goto(BASE + route)
    page.wait_for_timeout(500)
    return page


def go(page, route):
    page.evaluate('r => { location.hash = r; }', route)
    page.wait_for_timeout(300)


def reload(page):
    page.wait_for_timeout(500)   # the state is saved after a short debounce
    page.reload()
    page.wait_for_timeout(500)


def head(page, part):
    return page.locator('#side button.navgrp[data-part="%s"]' % part)


def opened(page):
    """The open parts. A heading and its rows must say the same."""
    return page.evaluate('''() => [...document.querySelectorAll('#side button.navgrp')].filter(b => {
      const rows = document.getElementById(b.getAttribute('aria-controls')), open = b.getAttribute('aria-expanded') === 'true';
      if (open !== (rows.offsetHeight > 0)) throw new Error(b.textContent + ': aria-expanded is ' + open + ', the rows say otherwise');
      return open;
    }).map(b => b.dataset.part)''')


def rows(page, box, heading, entry):
    """What stands under a part: headings as '# text', entries as 'route number'."""
    return page.locator(box).evaluate('''(box, [heading, entry]) => [...box.querySelectorAll(heading + ',' + entry)].map(e =>
      e.matches(heading) ? '# ' + e.textContent : e.getAttribute('href').slice(1) + ' ' + e.querySelector('.n, .toc-n').textContent)''', [heading, entry])


def wanted(part):
    out, last = [], ''
    for c in CHAPTERS:
        if c['part'] == part:
            if c.get('section', '') != last:
                last = c.get('section', '')
                if last:
                    out.append('# ' + last)
            out.append('%s %02d' % (c['id'], c['num']))
    last = ''
    for c in CHAPTERS:
        if c.get('also', {}).get('part') == part:
            if c['also']['group'] != last:
                last = c['also']['group']
                out.append('# ' + last)
            out.append('%s %02d' % (c['id'], c['num']))
    return out


# ---------------------------------------------------------------- parts that open and close
def parts(browser):
    p = fresh(browser, 'dns')
    expect(p.locator('#side button.navgrp').count() == len(TOC['parts']), 'every part heading is a button')
    expect(opened(p) == ['net'], 'first visit: only the part of the open chapter is open: %s' % opened(p))
    go(p, 'ml-neural')
    expect(opened(p) == ['net', 'mlearn'], 'opening a chapter opens its part, the others stay')
    head(p, 'net').click()
    head(p, 'cry').click()
    expect(opened(p) == ['mlearn', 'cry'], 'a click closes a part and opens another')
    reload(p)
    expect(opened(p) == ['mlearn', 'cry'], 'the state survives a reload')
    head(p, 'mlearn').click()
    reload(p)
    expect(opened(p) == ['cry'], 'the part of the open chapter stays closed after a reload, if the reader closed it')
    go(p, 'contents')
    expect(opened(p) == ['cry'], 'the Contents page opens no part')
    go(p, 'ml-neural')
    expect(opened(p) == ['mlearn', 'cry'], 'coming back to the chapter opens its part again')
    go(p, 'atlas')
    reload(p)
    expect(opened(p) == ['mlearn', 'cry', 'ref'], 'the Atlas opens Reference, and that is saved')

    p = fresh(browser, '')
    expect(opened(p) == ['start'], 'the first visit on the Contents page shows the first part')
    go(p, 'vpn')
    expect(opened(p) == ['net'], 'and then only the part of the first chapter')


def states(browser):
    old = {'vals': {'host': 'my.example'}, 'done': {'a': 1}, 'theme': 'dark', 'last': 'dns'}
    p = fresh(browser, 'vpn', old)
    expect(opened(p) == ['net'], 'an old state without the open parts loads')
    p.wait_for_timeout(400)
    now = p.evaluate("JSON.parse(localStorage.getItem('ppp-v1'))")
    expect(now == dict(old, last='vpn', open=['net'], completed={}), 'it keeps every other field: %s' % now)
    p = fresh(browser, 'vpn', dict(old, open='nonsense'))
    expect(opened(p) == ['net'], 'an unreadable value counts as no value')
    p = fresh(browser, 'vpn', dict(old, open=['gone', 'cry']))
    expect(opened(p) == ['net', 'cry'], 'a part that no longer exists does no harm')
    p.evaluate("s => window.__applyState(s)", dict(old, open=['web']))
    expect(opened(p) == ['web'], 'a state that comes in from outside moves the parts')
    p.evaluate("s => window.__applyState(s)", old)
    expect(opened(p) == ['net'], 'and one without the field shows the part of the open chapter')


def native(browser):
    """The Mac and iOS app gives the page its own store and hides the sidebar."""
    page = browser.new_page()
    page.on('pageerror', lambda e: problems.append(str(e)) or print('FAIL page error: %s' % e))
    page.add_init_script("window.__app = true; window.__store = { load: () => ({ vals: {}, done: { a: 1 }, theme: 'dark', last: 'dns' }), save: s => { window.saved = JSON.parse(JSON.stringify(s)); } };")
    page.goto(BASE + 'vpn')
    page.wait_for_timeout(900)
    now = page.evaluate('window.saved')
    expect(now == {'vals': {}, 'done': {'a': 1}, 'completed': {}, 'theme': 'dark', 'last': 'vpn', 'open': ['net']}, "the app's store gets the same state: %s" % now)
    expect(page.locator('#page h1').is_visible() and not page.locator('#side').is_visible(), 'and the page works without the sidebar')


def keyboard(browser):
    p = fresh(browser, 'dns')
    head(p, 'found').focus()
    p.keyboard.press('Tab')
    on = p.evaluate("document.activeElement.dataset.part")
    expect(on == 'net', 'Tab goes from heading to heading past closed rows: %s' % on)
    ring = p.evaluate("(s => s.outlineStyle + ' ' + s.outlineWidth)(getComputedStyle(document.activeElement))")
    expect(ring == 'solid 2px', 'the focus is visible: %s' % ring)
    p.keyboard.press('Enter')
    expect(opened(p) == [], 'Enter closes the part')
    p.keyboard.press('Space')
    expect(opened(p) == ['net'], 'Space opens it')
    expect(p.evaluate("document.activeElement.dataset.part") == 'net', 'the focus stays on the heading')
    p.keyboard.press('Tab')
    first = next(c['id'] for c in CHAPTERS if c['part'] == 'net')
    expect(p.evaluate("document.activeElement.dataset.nav") == first, 'the next Tab goes to its first chapter')


def phone(browser):
    p = fresh(browser, 'dns', viewport={'width': 390, 'height': 800}, has_touch=True)
    drawer = lambda: p.evaluate("document.body.classList.contains('nav')")
    p.locator('#menu').tap()
    p.wait_for_timeout(300)
    head(p, 'data').tap()
    expect(drawer() and opened(p) == ['net', 'data'], 'phone: the drawer stays open when a part is tapped')
    tall = head(p, 'data').bounding_box()['height']
    expect(tall >= 24, 'phone: a heading is tall enough to tap (%d px)' % tall)
    p.locator('#side [data-nav="sql"]').tap()
    p.wait_for_timeout(300)
    expect(not drawer() and p.url.endswith('#sql'), 'phone: a chapter closes it')


def themes(browser):
    for scheme in ('light', 'dark'):
        p = fresh(browser, 'dns', color_scheme=scheme)
        ratio = p.evaluate('''() => {
          const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(x => (x /= 255) <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
          const a = lum(getComputedStyle(document.querySelector('#side .navgrp')).color), b = lum(getComputedStyle(document.querySelector('#side')).backgroundColor);
          return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
        }''')
        expect(ratio >= 4.5, '%s: the headings are readable (%.1f to 1)' % (scheme, ratio))
        wide = p.evaluate("(s => s.scrollWidth - s.clientWidth)(document.querySelector('#side'))")
        expect(wide <= 0, '%s: the sidebar does not scroll sideways' % scheme)


# ---------------------------------------------------------------- a chapter in two parts
def listings(browser):
    p = fresh(browser, 'contents')
    listed = [c for c in CHAPTERS if c.get('also')]
    expect(len(listed) == 35, '35 chapters are listed twice')
    special = [s['id'] for s in TOC['special']] if TOC.get('special') else []
    for part in [x['id'] for x in TOC['parts']]:
        want = wanted(part)
        side = [r for r in rows(p, '#nav-' + part, '.navsec', '.navl') if r.split()[0] not in special]
        page = rows(p, '[id="contents/%s"]' % part, '.toc-sec', '.toc-li a')
        expect(side == want, '%s: the sidebar lists its own chapters, then the others under their heading' % part)
        expect(page == want, '%s: so does the Contents page' % part)
        own = sum(c['part'] == part for c in CHAPTERS)
        count = p.locator('[id="contents/%s"] h2 small' % part).inner_text()
        expect(count.split()[0] == str(own), '%s: "%s" counts the own chapters only' % (part, count))
    top = p.locator('.csub').inner_text()
    expect(top.startswith('%d chapters in %d parts' % (len(CHAPTERS), len(TOC['parts']))), 'Contents reports the real number of chapters: ' + top)
    hours = int(sum(c.get('time') or 0 for c in CHAPTERS) / 60 + 0.5)  # as the page rounds: a half goes up
    expect('About %d hours' % hours in p.locator('.toc-foot').inner_text(), 'and the real study time, %d hours' % hours)
    expect(p.locator('#plabel').inner_text() == '0 of %d practice items done' % ITEMS, 'the number of practice items: ' + p.locator('#plabel').inner_text())
    go(p, 'practice')
    p.wait_for_selector('#hub-filters')
    double = p.evaluate("""() => {
      const all = [...document.querySelectorAll('#page a[href^="#"]')]
        .filter(a => !a.closest('#hub-filters') && !a.closest('#review-hub'))
        .map(a => a.getAttribute('href'));
      return all.filter((h, i) => h.includes('/') && all.indexOf(h) !== i);
    }""")
    expect(not double, 'the Practice Hub names nothing twice: %s' % double[:3])


def outline(p):
    return p.evaluate("() => [...document.querySelectorAll('.subnav')].map(s => [s.previousElementSibling.dataset.nav, s.parentElement.id])")


def two_entries(browser):
    p = fresh(browser, 'dns')
    both = p.locator('#side [data-nav="wifi"]')
    expect(both.count() == 2, 'Wi-Fi has two entries')
    p.locator('#nav-net [data-nav="wifi"]').click()
    p.wait_for_timeout(400)
    title = p.locator('#page h1').inner_text()
    expect(p.url.endswith('#wifi'), 'the entry in Networking opens the page')
    expect(opened(p) == ['net', 'rf'], 'its home part opens')
    expect(outline(p) == [['wifi', 'nav-rf']], 'the outline opens under the home entry only: %s' % outline(p))
    go(p, 'dns')
    go(p, 'wifi')       # by a link, not from the second entry
    seen = p.evaluate('''() => { const s = document.querySelector('#side').getBoundingClientRect(), r = document.querySelector('#nav-rf [data-nav="wifi"]').getBoundingClientRect(); return r.top >= s.top && r.bottom <= Math.min(s.bottom, innerHeight); }''')
    expect(seen and p.evaluate('scrollY') == 0, 'the sidebar scrolls to the home entry, the page does not move')
    # a click on the second entry leaves that entry under the pointer, also when the home part opens above or below it
    for route, part, ident in (('ports', 'hack', 'rfdev-wifimon'), ('tls', 'net', 'wifi'), ('ports', 'zsh', 'pr-backup'), ('pr-map', 'hack', 'itp-triage')):
        q = fresh(browser, route, {'open': [part]}, viewport={'width': 1180, 'height': 700})
        top = "i => document.querySelector(`.navl.also[data-nav='${i}']`).getBoundingClientRect().top"
        q.evaluate("i => document.querySelector(`.navl.also[data-nav='${i}']`).scrollIntoView({block: 'center'})", ident)
        before = q.evaluate(top, ident)
        q.click(".navl.also[data-nav='%s']" % ident)
        q.wait_for_timeout(400)
        after = q.evaluate(top, ident)
        expect(q.evaluate('location.hash') == '#' + ident and abs(after - before) < 3, 'the second entry of %s stays where it was clicked [%d, %d]' % (ident, before, after))
        q.context.close()
    here = p.locator('#page .eyebrow').inner_text()
    expect('also in networking' in here.lower() and 'wireless and radio' in here.lower(), 'the header names both parts: ' + here)
    order = [c['id'] for c in CHAPTERS]
    i = order.index('wifi')
    near = p.locator('.pnav a').evaluate_all("l => l.map(a => a.getAttribute('href').slice(1))")
    expect(near == [order[i - 1], order[i + 1]], 'Previous and Next follow the home part: %s' % near)
    go(p, 'dns')
    p.locator('#nav-rf [data-nav="wifi"]').click()
    p.wait_for_timeout(400)
    expect(p.locator('#page h1').inner_text() == title, 'the entry in Wireless and Radio opens the same page')

    ticks = lambda: p.locator('#side [data-nav="wifi"] .ck').evaluate_all('l => l.map(e => e.textContent)')
    total = len(next(c for c in CHAPTERS if c['id'] == 'wifi')['items'])
    p.locator('#page input[data-done]').first.check()
    expect(ticks() == ['1/%d' % total] * 2, 'an exercise counts in both entries: %s' % ticks())
    expect(p.locator('#plabel').inner_text() == '1 of %d practice items done' % ITEMS, 'and once in the total')
    p.locator('#page .eyebrow a').click()
    p.wait_for_timeout(1500)   # the page scrolls smoothly
    expect(p.locator('[id="contents/net"]').bounding_box()['y'] < 200, '"also in Networking" leads to Networking on the Contents page')
    marks = p.locator('.toc-li a[href="#wifi"] .toc-m').all_inner_texts()
    expect(marks == ['1/%d' % total] * 2, 'the Contents page shows it in both entries: %s' % marks)
    ids = p.evaluate("() => { const c = __core.BYID.wifi, ids = []; c.blocks.forEach(b => { if (b.t === 'exercise' || b.t === 'checkpoint') ids.push(b.id); if (b.t === 'project') b.blocks.filter(x => x.t === 'h' && x.level === 3).forEach((x, i) => ids.push(b.id + '#' + i)); }); ids.forEach(i => __core.S.done[i] = 1); __core.updateProgress(); return ids.length; }")
    expect(ids == total and ticks() == ['✓'] * 2, 'a finished chapter is ticked in both')
    go(p, 'dns')
    expect('also in' not in p.locator('#page .eyebrow').inner_text().lower(), 'a chapter with one place says nothing about a second')


def filtering(browser):
    p = fresh(browser, 'contents')
    p.locator('#tocq').fill('lora')
    left = p.locator('.toc-li a[href="#lora"]:visible').count()
    expect(left == 2, 'the filter finds both entries')
    empty = p.evaluate('''() => [...document.querySelectorAll('.toc-part')].filter(s => s.offsetHeight && ![...s.querySelectorAll('.toc-li')].some(l => l.offsetHeight)).length
      + [...document.querySelectorAll('.toc-sec')].filter(s => s.offsetHeight).length''')
    expect(empty == 0, 'and leaves no empty heading')
    p.locator('#tocq').fill('no such chapter')
    expect(p.locator('#tocnone').is_visible() and p.locator('.toc-part:visible').count() == 0, 'nothing found: it says so')
    p.locator('#tocq').fill('')
    expect(p.locator('.toc-part:visible').count() == len(TOC['parts']), 'an empty filter shows every part again')
    expect(p.locator('.toc-li:visible').count() == len(CHAPTERS) + 35, 'with every entry')


# ---------------------------------------------------------------- the project finder
def finder(browser):
    p = fresh(browser, 'pr-map')
    draw = '''args => { const l = window.__widgets.projfinder(args), s = l.querySelector('select');
      return { part: s.value, says: l.querySelector('.vz-note[role=status]').textContent, cards: [...l.querySelectorAll('.pf-card')].map(c => c.className) }; }'''
    total = p.evaluate('() => window.__projects().length')
    field = p.evaluate("() => window.__projects().filter(p => p.part === 'field').length")
    plain, some, odd = (p.evaluate(draw, a) for a in ({}, {'part': 'field'}, {'part': 'nowhere'}))
    expect(plain['part'] == '' and plain['says'].startswith('%d of %d ' % (total, total)), 'projfinder shows every project without an argument: ' + plain['says'])
    expect(some['part'] == 'field' and some['says'].startswith('%d of %d ' % (field, total)), "part='field' preselects that part: " + some['says'])
    expect(some['cards'] and all('dom-field' in c for c in some['cards']), 'and shows its projects only')
    expect(odd == plain, 'an unknown part shows all parts')


# ---------------------------------------------------------------- old addresses
def moved(browser):
    old = "window.__BOOK.redirects = { old: 'ssh', 'old/part': 'dns/practice', 'dns/moved': 'ssh/practice' }"
    p = fresh(browser, 'welcome')
    p.evaluate(old)
    for route, to in (('old', 'ssh'), ('old/practice', 'ssh/practice'), ('old/part', 'dns/practice'), ('dns/moved', 'ssh/practice'), ('dns/practice', 'dns/practice')):
        go(p, 'welcome')
        steps = p.evaluate('history.length')
        go(p, route)
        try:
            p.wait_for_function("t => { const e = document.getElementById(t); return !t.includes('/') || Boolean(e) && e.getBoundingClientRect().top < innerHeight; }", arg=to)
            there = True
        except Exception:
            there = False
        expect(p.evaluate('location.hash') == '#' + to and there and p.locator('.navl.on').first.get_attribute('data-nav') == to.split('/')[0], '#%s opens #%s: %s' % (route, to, p.evaluate('location.hash')))
        expect(p.evaluate('history.length') <= steps + 1, 'and Back leads to the page before, not to the old address')
    q = fresh(browser, 'contents', {'last': 'old'})
    q.evaluate(old)
    go(q, 'dns/none')
    q.evaluate("() => window.__applyState({ last: 'old' })")
    go(q, 'contents')
    expect('#ssh' in q.evaluate("[...document.querySelectorAll('.toc-go a')].map(a => a.getAttribute('href'))"), 'Continue leads to the new chapter if the last one is gone')


with sync_playwright() as pw:
    chromium = pw.chromium.launch()
    for test in (parts, states, native, keyboard, phone, themes, listings, two_entries, filtering, finder, moved):
        print('--- ' + test.__name__)
        try:
            test(chromium)
        except Exception as e:
            expect(False, '%s stopped: %s' % (test.__name__, str(e).splitlines()[0]))
    chromium.close()
print('\n%d problem(s)' % len(problems))
sys.exit(1 if problems else 0)
