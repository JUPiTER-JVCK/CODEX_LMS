"""The labs, the exercises and the project of the chapter `screens`.

Labs: every control changes the evidence, the numbers are the ones this file works out for itself, one choice is right, every wrong one
gets its own reply, a held key counts once, and nothing moves. Exercises: solutions with a typical mistake do not pass. Project: done
from start to finish with nothing but the files the page offers; probe.html is opened from the disk, sends nothing and stores nothing.

usage: python3 test/screens.py        (needs dist/ served, see test/served.py)
       python3 test/screens.py --shots DIR     also stores pictures of the opening, of every lab and of every section
"""
import json, math, os, re, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'labs/screens')
NAMES = ['screen.py', 'probe.html', 'touch-log.csv', 'card.txt', 'NOTE.txt']
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
LABS = {'density': 'scrdensity', 'fit': 'scrfit', 'wear': 'scrwear', 'matrix': 'scrmatrix', 'hold': 'scrhold', 'resistive': 'scrresist', 'grid': 'scrgrid'}
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def lab(page, ident):
    return page.locator('#lab-screens-' + ident)


def flat(text):
    return re.sub(r'\s+', ' ', text)


def evidence(box):
    return flat(box.locator('.v3-results').inner_text())


def state(box):
    """What a reader sees: the numbers, the pictures and the buttons of the grid."""
    return evidence(box), box.locator('canvas').evaluate_all('l => l.map(c => c.toDataURL()).join()'), box.locator('.scr-grid button').evaluate_all('l => l.map(b => b.className + b.getAttribute("aria-pressed")).join()')


def pick(box, label, value):
    box.get_by_label(label, exact=True).select_option(str(value))


def slide(box, label, value):
    box.get_by_label(label, exact=True).evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }", str(value))


def says(box, *wanted):
    text = evidence(box)
    missing = [w for w in wanted if w not in text]
    check(not missing, '%s shows %s%s' % (box.get_attribute('id'), ', '.join(wanted), ' (missing %s in: %s)' % (missing, text[:400]) if missing else ''))


def changes(box, what, action):
    before = state(box)
    action()
    after = state(box)
    check(before != after, '%s: %s changes the evidence' % (box.get_attribute('id'), what))


def ask(box, right, wrong):
    """One right choice, and a reply of its own for every wrong one."""
    group, said, name = box.get_by_role('group').last, box.locator('.scr-said'), box.get_attribute('id')
    button = group.get_by_role('button', name='Check')
    button.click()
    check('Choose' in said.inner_text(), name + ': nothing chosen is not an answer')
    labels = [t.strip() for t in group.locator('label').all_inner_texts()]
    check(sorted(labels) == sorted([right[0], *wrong]), '%s offers %s' % (name, labels))
    check(labels[0] != right[0], name + ': the right choice is not simply the first')
    for label, reply in [*wrong.items(), right]:
        group.get_by_label(label, exact=True).check()
        button.click()
        text = said.inner_text()
        check(reply in text and text.startswith('Right.') == (label == right[0]), '%s: "%s" is answered with: %s' % (name, label, text))


def hides(box, answer, *controls):
    """No setting of the lab prints the answer to its question."""
    seen = []

    def walk(rest):
        if not rest:
            seen.append(evidence(box))
            return
        label, values = rest[0]
        for v in values:
            pick(box, label, v)
            walk(rest[1:])
    walk(controls)
    check(not [t for t in seen if re.search(r'(?<![\d.,])%s(?![\d.,]*\d)' % re.escape(answer), t)], '%s: none of the %d settings prints the answer' % (box.get_attribute('id'), len(seen)))
    odd = [t for t in seen if re.search(r'NaN|undefined|Infinity|(?<![\d.,])1 (pixels|rows|hours|crossings)\b', t)]
    check(not odd, '%s: every setting reads well %s' % (box.get_attribute('id'), odd[:1]))


# ---------------------------------------------------------------------------------------------------------------- the same sums, once more
def ppi(w, h, inches):
    return math.hypot(w, h) / inches


def ppd(density, cm):
    return 2 * cm / 2.54 * math.tan(math.radians(0.5)) * density


def labs(page):
    box = lab(page, 'density')
    for w, h in ((1920, 1080), (3840, 2160)):
        for inches in (13, 27):
            for cm in (30, 60, 120):
                pick(box, 'Resolution', w), pick(box, 'Diagonal', inches), pick(box, 'Distance', cm)
                d = ppi(w, h, inches)
                says(box, f'{w * h:,}', f'{d:.1f}', f'{25.4 / d:.3f} mm', f'{ppd(d, cm):.1f}')
    says(box, 'Pixels per degree')
    changes(box, 'the resolution', lambda: pick(box, 'Resolution', 1920))
    changes(box, 'the diagonal', lambda: pick(box, 'Diagonal', 13))
    changes(box, 'the distance', lambda: pick(box, 'Distance', 30))
    tv, monitor = ppd(ppi(3840, 2160, 55), 250), ppd(ppi(3840, 2160, 32), 75)
    check(tv > 1.9 * monitor and ppi(3840, 2160, 55) < ppi(3840, 2160, 32), 'density: %.0f against %.0f pixels per degree' % (tv, monitor))
    ask(box, ('The television: its greater distance outweighs its fewer pixels per inch', 'three times as far'), {
        'The monitor': 'It has more pixels per inch', 'The same, both are 4K': 'not the same angle',
        'The television, because it is bigger': 'fewer pixels per degree'})

    box = lab(page, 'fit')
    for sw in (1920, 2560):
        for name in ('4:3', '16:9', '64:27'):
            pw, ph = map(int, name.split(':'))
            for mode in ('fit', 'fill', 'stretch'):
                pick(box, 'Screen', sw), pick(box, 'Picture', name), pick(box, 'Mode', mode)
                wide, tall = max if mode == 'fill' else min, 1080
                scale = wide(sw / pw, tall / ph)
                w, h = (sw, tall) if mode == 'stretch' else (round(pw * scale), round(ph * scale))
                want = [f'{w:,} × {h:,}']
                if (w, h) == (sw, tall):
                    want += ['none']
                elif mode == 'fit':
                    want += [f'{(sw - w) // 2} pixels on the left and on the right' if w < sw else f'{(tall - h) // 2} pixels above and below']
                else:
                    want += [f'{100 * (w * h - sw * tall) / (w * h):.0f}% of the picture']
                says(box, *want)
    pick(box, 'Screen', 1920), pick(box, 'Picture', '4:3'), pick(box, 'Mode', 'fit')
    changes(box, 'the mode', lambda: pick(box, 'Mode', 'stretch'))
    says(box, '1.33 times')
    changes(box, 'the screen', lambda: pick(box, 'Screen', 2560))
    changes(box, 'the picture', lambda: pick(box, 'Picture', '16:9'))
    hides(box, '192', ('Screen', (1920, 2560)), ('Picture', ('4:3', '16:9', '64:27')), ('Mode', ('fit', 'fill', 'stretch')))
    check((3840 - 2160 * 16 // 10) // 2 == 192 and (3840 - 2160 * 4 // 3) // 2 == 480, 'fit: 192 is right, and 480 belongs to 4:3')
    ask(box, ('192 pixels', '3,456'), {'96 pixels': 'half as wide', '384 pixels': 'both bars together', '480 pixels': '4:3 picture'})

    box = lab(page, 'wear')
    for kind, places in (('still', 1), ('moving', 10)):
        for hours in (500, 1000, 2000):
            for level in (50, 100):
                pick(box, 'Picture', kind), pick(box, 'Hours', hours), pick(box, 'Logo level', level)
                each = hours / places
                loss = each * level / 100 * 0.01
                says(box, f'{each:,.0f} hours', f'{100 - loss:.2f}%', '100.00%')
    changes(box, 'the picture', lambda: pick(box, 'Picture', 'still'))
    changes(box, 'the hours', lambda: pick(box, 'Hours', 500))
    changes(box, 'the logo level', lambda: pick(box, 'Logo level', 50))
    check('not a real lifetime' in box.inner_text(), 'wear says that its rule is invented')
    ask(box, ('Panel A', '750'), {'Panel B, it was brighter': 'Multiply level by hours', 'The same': 'A ran longer', 'Neither, half level does not wear': 'read the logo region'})

    box = lab(page, 'matrix')
    for rows in (4, 8, 16):
        pick(box, 'Panel', 'passive'), pick(box, 'Rows', rows)
        says(box, f'row 1 of {rows}', f'1/{rows} of the time', f'{rows * 100:,} units', 'dark')
        for turn in range(2, rows + 2):
            before = state(box)
            box.get_by_role('button', name='Next row').click()
            check(state(box) != before and f'row {(turn - 1) % rows + 1} of {rows}' in evidence(box), f'matrix: "Next row" moves to row {(turn - 1) % rows + 1} of {rows}')
        changes(box, 'the panel', lambda: pick(box, 'Panel', 'active'))
        says(box, f'row 1 of {rows}', 'all of the time', '100 units', 'keep')
        changes(box, 'the next row of an active panel', lambda: box.get_by_role('button', name='Next row').click())
    hides(box, '6,400', ('Panel', ('active', 'passive')), ('Rows', (4, 8, 16)))
    ask(box, ('6,400 units', '64 × 100'), {'100 units': 'active answer', '164 units': 'multiplies', '1.6 units': 'needs more light'})

    box = lab(page, 'hold')
    for hz in (60, 120, 240):
        for speed in (480, 960, 1920):
            pick(box, 'Refresh rate', hz), pick(box, 'Speed', speed)
            says(box, f'{1000 / hz:.2f} ms', f'{speed / hz:.0f} pixels')
    changes(box, 'the refresh rate', lambda: pick(box, 'Refresh rate', 60))
    changes(box, 'the speed', lambda: pick(box, 'Speed', 480))
    hides(box, '20', ('Refresh rate', (60, 120, 240)), ('Speed', (480, 960, 1920)))
    ask(box, ('20 pixels', '1,800 / 90'), {'11.1 pixels': 'milliseconds', '30 pixels': '60 Hz', '90 pixels': 'one refresh'})

    box = lab(page, 'resistive')
    across, up = 'Press, left to right', 'Press, bottom to top'
    for x, y in ((0, 0), (50, 20), (100, 100), (70, 10)):
        slide(box, across, x), slide(box, up, y)
        pick(box, 'Drive', 'x')
        says(box, f'X reading {3.3 * x / 100:.2f} V', 'Y reading not measured')
        pick(box, 'Drive', 'y')
        says(box, f'Y reading {3.3 * y / 100:.2f} V', 'X reading not measured')
    changes(box, 'the press, up,', lambda: slide(box, up, 60))
    changes(box, 'the driven sheet', lambda: pick(box, 'Drive', 'x'))
    changes(box, 'the press, across,', lambda: slide(box, across, 30))
    shown = evidence(box)
    slide(box, up, 90)
    check(evidence(box) == shown, 'resistive: while X is driven, moving up changes no reading')
    changes(box, 'lifting the finger', lambda: box.get_by_label('Pressed', exact=True).set_checked(False))
    says(box, 'no contact')
    check(' V' not in evidence(box).replace('3.3 V', '').replace('0 V', ''), 'resistive: without contact there is no reading')
    box.get_by_label('Pressed', exact=True).set_checked(True)
    where = box.locator('canvas').bounding_box()
    changes(box, 'a click on the sheet', lambda: box.locator('canvas').click(position={'x': where['width'] * 0.8, 'y': where['height'] * 0.5}))
    check(box.get_by_label(across, exact=True).input_value() in ('80', '90', '100') and box.get_by_label(up, exact=True).input_value() == '50', 'resistive: a click sets both positions')
    check(round(3.3 * 0.75, 3) == 2.475 and round(3.3 * 0.15, 3) == 0.495, 'resistive: 75% and 15% give the voltages of the question')
    ask(box, ('75% in X, 15% in Y', '2.475 / 3.3'), {'15% in X, 75% in Y': 'swapped', '25% in X, 85% in Y': 'powered edges', '82.5% in X, 16.5% in Y': 'supply is 3.3 V'})

    box = lab(page, 'grid')
    cell = lambda r, c: box.get_by_role('button', name=re.compile(f'^Row {r}, column {c}(?!\\d)'))
    check(box.locator('.scr-grid button').count() == 48, 'grid: 6 rows and 8 columns of buttons')
    box.get_by_role('button', name='Clear').click()
    pick(box, 'Measure', 'self')
    says(box, 'none', '14 measurements')
    changes(box, 'a finger', lambda: cell(2, 3).click())
    says(box, 'Rows that changed 2', 'Columns that changed 3', '1 crossing')
    cell(5, 7).click()
    says(box, 'Rows that changed 2, 5', 'Columns that changed 3, 7', '4 crossings', 'row 2, column 7', 'row 5, column 3')
    changes(box, 'the way of measuring', lambda: pick(box, 'Measure', 'mutual'))
    says(box, '48 measurements', 'row 2, column 3', 'row 5, column 7')
    check('row 2, column 7' not in evidence(box), 'grid: mutual capacitance shows no ghosts')
    held = box.locator('.scr-grid').inner_html()
    cell(1, 1).click()
    check(box.locator('.scr-grid').inner_html() == held and 'Two fingers at most' in box.inner_text(), 'grid: a third finger only gets a message')
    cell(5, 7).click()
    check('Two fingers at most' not in box.inner_text() and 'row 5' not in evidence(box), 'grid: pressing a held crossing lifts that finger')
    pick(box, 'Measure', 'self')
    cell(2, 7).click()
    says(box, 'Rows that changed 2', 'Columns that changed 3, 7', '2 crossings')
    changes(box, 'Clear', lambda: box.get_by_role('button', name='Clear').click())
    ask(box, ('9', '3 × 3'), {'3': 'not pairs', '6': 'rows times columns', '48': 'ruled out'})
    cell(2, 3).click()
    cell(5, 7).click()


def keyboard(page):
    for ident in LABS:
        box = lab(page, ident)
        if ident == 'fit':
            pick(box, 'Screen', 1920), pick(box, 'Picture', '4:3')      # shapes that differ, or the mode would make no difference
        for control in box.locator('.v3-controls select').all():
            control.focus()
            before = state(box)
            if ident == 'fit' and control.get_attribute('aria-label') == 'Mode':
                pick(box, 'Picture', '4:3')
                before = state(box)
            options = control.locator('option').count()
            at = control.evaluate('e => e.selectedIndex')
            page.keyboard.press('ArrowUp' if at == options - 1 else 'ArrowDown')
            check(control.evaluate('e => e.selectedIndex') != at and state(box) != before, '%s: an arrow key changes "%s"' % (ident, control.get_attribute('aria-label')))
        first = box.locator('.scr-ask input').first
        first.focus()
        page.keyboard.press('ArrowDown')
        check(box.locator('.scr-ask input').nth(1).is_checked(), ident + ': arrow keys move through the answers')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        check(len(box.locator('.scr-said').inner_text()) > 20, ident + ': Tab and Enter check the answer')
        names = box.locator('canvas').evaluate_all("l => l.map(c => c.getAttribute('role') + ' ' + c.getAttribute('aria-label'))")
        check(all(n.startswith('img ') and len(n) > 60 for n in names), ident + ': every picture is described in words')
        check('implified model, not a measured panel' in box.inner_text(), ident + ' says what it is')

    box = lab(page, 'resistive')
    for control in box.locator('input[type=range]').all():
        control.focus()
        at = int(control.input_value())
        page.keyboard.press('ArrowLeft' if at else 'ArrowRight')
        check(abs(int(control.input_value()) - at) == 10 and '%' in control.get_attribute('aria-valuetext'), 'resistive: an arrow key moves "%s" by 10%%' % control.get_attribute('aria-label'))

    # a held key repeats; it must not press the button again
    box = lab(page, 'matrix')
    pick(box, 'Panel', 'passive'), pick(box, 'Rows', 16)
    button = box.get_by_role('button', name='Next row')
    for key in ('Enter', ' '):
        button.focus()
        row = int(re.search(r'row (\d+) of 16', evidence(box))[1])
        for _ in range(5):
            page.keyboard.down(key)
        page.keyboard.up(key)
        check(f'row {row + 1} of 16' in evidence(box), 'matrix: holding %r counts once (%s)' % (key, evidence(box)[:60]))

    box = lab(page, 'grid')
    pick(box, 'Measure', 'self')
    box.get_by_role('button', name='Clear').click()
    check(box.locator('.scr-grid button[tabindex="0"]').count() == 1, 'grid: one stop for the Tab key')
    box.locator('.scr-grid button[tabindex="0"]').focus()
    page.keyboard.press('Home')
    for _ in range(6):
        page.keyboard.press('ArrowUp')
    here = lambda: page.evaluate('document.activeElement.getAttribute("aria-label")')
    start = here()
    for key, want in (('ArrowRight', 'Row 1, column 2'), ('ArrowDown', 'Row 2, column 2'), ('ArrowLeft', 'Row 2, column 1'), ('ArrowUp', 'Row 1, column 1'), ('ArrowUp', 'Row 1, column 1')):
        page.keyboard.press(key)
        check(here().startswith(want), 'grid: %s leads to %s (from %s)' % (key, here(), start))
    for _ in range(4):
        page.keyboard.down(' ')
    page.keyboard.up(' ')
    check(page.evaluate('document.activeElement.getAttribute("aria-pressed")') == 'true', 'grid: a held Space puts one finger down and leaves it there')
    says(box, 'Rows that changed 1', 'Columns that changed 1')


def fits(page, name):
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), name + ': the page does not scroll sideways')
    for ident in LABS:
        box = lab(page, ident)
        wide = box.evaluate("b => [...b.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > b.getBoundingClientRect().right + 1).map(e => e.tagName + '.' + e.className)")
        check(not wide, '%s: %s stays inside its frame %s' % (name, ident, wide[:3]))
        empty = box.locator('canvas').evaluate_all("l => l.filter(c => new Set(c.getContext('2d').getImageData(0, 0, c.width, c.height).data).size < 6).length")
        check(empty == 0, '%s: the pictures of %s are drawn' % (name, ident))
        check(box.evaluate('b => b.getAnimations({ subtree: true }).length') == 0, '%s: nothing in %s moves by itself' % (name, ident))


# ---------------------------------------------------------------------------------------------------------------- the exercises
WRONG = {
    'screens-ex-fit': {
        'fills instead of fitting': 'def fit(pw, ph, sw, sh):\n    if pw * sh >= sw * ph:\n        w, h = sh * pw // ph, sh\n    else:\n        w, h = sw, sw * ph // pw\n    return w, h, (sw - w) // 2, (sh - h) // 2',
        'both bars together': 'def fit(pw, ph, sw, sh):\n    if pw * sh <= sw * ph:\n        w, h = sh * pw // ph, sh\n    else:\n        w, h = sw, sw * ph // pw\n    return w, h, sw - w, sh - h',
        'only bars at the sides': 'def fit(pw, ph, sw, sh):\n    w = sh * pw // ph\n    return w, sh, (sw - w) // 2, 0',
        'one pixel too wide': 'def fit(pw, ph, sw, sh):\n    if pw * sh <= sw * ph:\n        w, h = -(-sh * pw // ph), sh\n    else:\n        w, h = sw, -(-sw * ph // pw)\n    return w, h, (sw - w) // 2, (sh - h) // 2',
        'rounds to the nearest': 'def fit(pw, ph, sw, sh):\n    if pw * sh <= sw * ph:\n        w, h = round(sh * pw / ph), sh\n    else:\n        w, h = sw, round(sw * ph / pw)\n    return w, h, (sw - w) // 2, (sh - h) // 2',
        'bars swapped': 'def fit(pw, ph, sw, sh):\n    if pw * sh <= sw * ph:\n        w, h = sh * pw // ph, sh\n    else:\n        w, h = sw, sw * ph // pw\n    return w, h, (sh - h) // 2, (sw - w) // 2',
        'compares width with width': 'def fit(pw, ph, sw, sh):\n    if pw <= ph * 16 / 9:\n        w, h = sh * pw // ph, sh\n    else:\n        w, h = sw, sw * ph // pw\n    return w, h, (sw - w) // 2, (sh - h) // 2',
    },
    'screens-ex-contacts': {
        'forgets the fingers after every snapshot': ('frames.append({s["ID"]: (s["X"], s["Y"]) for s in slots.values()})', 'frames.append({s["ID"]: (s["X"], s["Y"]) for s in slots.values() if len(s) == 3}); slots = {k: {"ID": v["ID"]} for k, v in slots.items()}'),
        'goes back to slot 0 after every snapshot': ('for s in slots.values()})', 'for s in slots.values()}); slot = 0'),
        'gives slot numbers': ('{s["ID"]: (s["X"], s["Y"]) for s in slots.values()}', '{k: (s["X"], s["Y"]) for k, s in slots.items()}'),
        'loses the last snapshot': ('return frames', 'return frames[:-1]'),
        'leaves out empty snapshots': ('frames.append(', 'if slots: frames.append('),
        'keeps lifted fingers': ('del slots[slot]', 'pass'),
        'lifts every finger': ('del slots[slot]', 'slots.clear()'),
        'one snapshot too late': ('slot, slots, frames = 0, {}, []', 'slot, slots, frames = 0, {}, [{}]'),
    },
}


def exercises(page):
    book = {b['id']: b for b in page.evaluate("() => window.__BOOK.chapters.find(c => c.id === 'screens').blocks.filter(b => b.t === 'exercise')")}

    def passes(code, ident):
        env = {}
        try:
            exec(code, env)
            exec(book[ident]['check'], env)
        except Exception:
            return False
        return True

    for ident, variants in WRONG.items():
        good = book[ident]['solution']
        check(passes(good, ident), ident + ': the solution passes')
        check(not passes(book[ident]['starter'], ident), ident + ': the starter does not')
        for name, code in variants.items():
            if isinstance(code, tuple):
                check(good.count(code[0]) == 1, '%s: there is one place for "%s"' % (ident, name))
                code = good.replace(*code)
            compile(code, name, 'exec')
            check(not passes(code, ident), '%s: a solution that %s is rejected' % (ident, name))
    return book['screens-ex-contacts']['solution']


# ---------------------------------------------------------------------------------------------------------------- the project
def rows(probe):
    return probe.locator('#log').input_value().splitlines()


def probe_page(browser, path):
    ctx = browser.new_context(viewport={'width': 1000, 'height': 1000}, has_touch=True)
    probe, asked, errors = ctx.new_page(), [], []
    probe.on('request', lambda r: asked.append(r.url))
    probe.on('pageerror', lambda e: errors.append(str(e)))
    probe.goto('file://' + path)
    head = 'time_ms,type,pointerType,pointerId,x,y,pressure,width,height'
    check(rows(probe) == [head, 'no event yet'] and probe.locator('#log').get_attribute('readonly') is not None, 'probe: the log starts with its header and "no event yet"')

    # a tab that is hidden when the run begins, one that is hidden half way, and then a good run
    button = probe.get_by_role('button', name='Measure frames')
    probe.evaluate("() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); }")
    button.click()
    probe.wait_for_function("document.querySelector('#frames').textContent.includes('hidden')", timeout=15000)
    check('tab was hidden: measure again' in probe.locator('#frames').inner_text(), 'probe: a hidden tab gives no figure')
    probe.evaluate('() => { delete document.hidden; }')
    button.click()
    probe.wait_for_timeout(300)
    check('Measuring' in probe.locator('#frames').inner_text(), 'probe: it says that it is measuring')
    probe.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
    check('tab was hidden: measure again' in probe.locator('#frames').inner_text(), 'probe: hiding the tab half way stops the run')
    button.click()
    probe.wait_for_function("document.querySelector('#frames').textContent.includes('second')", timeout=60000)
    text = probe.locator('#frames').inner_text()
    m = re.search(r'([\d.]+) ms.*?(\d+) frames per second', flat(text))
    check(m and abs(1000 / float(m[1]) - int(m[2])) <= 0.05 * int(m[2]) + 1, 'probe: median gap and frames per second fit together (%s)' % flat(text))
    check('1000 × 1000' in flat(probe.locator('#screen').inner_text()) and 'devicePixelRatio' in probe.locator('#screen').inner_text(), 'probe: size and scale (%s)' % flat(probe.locator('#screen').inner_text()))
    probe.set_viewport_size({'width': 1000, 'height': 1000})

    pad = probe.locator('#pad')
    pad.scroll_into_view_if_needed()
    b = pad.bounding_box()
    probe.mouse.move(b['x'] + 20, b['y'] + 20)
    check(rows(probe)[1] == 'no event yet', 'probe: a mouse that only passes over is not logged')
    probe.mouse.down()
    probe.mouse.move(b['x'] + 40, b['y'] + 30)
    probe.mouse.move(b['x'] + 40, b['y'] + b['height'] + 40)
    probe.mouse.up()
    got = [r.split(',') for r in rows(probe)[1:]]
    check(got[0][1:4] == ['pointerdown', 'mouse', got[0][3]] and got[0][6:] == ['0.5', '1', '1'], 'probe: a mouse press has the stand-ins 0.5, 1 and 1 (%s)' % got[0])
    check([r[1] for r in got] == ['pointerdown', 'pointermove', 'pointermove', 'pointerup'] and float(got[-1][6]) == 0, 'probe: a release outside the pad is logged (%s)' % [r[1] for r in got])
    check(all(re.fullmatch(r'\d+', r[0]) for r in got), 'probe: whole milliseconds')

    pad.focus()
    before = len(rows(probe))
    for _ in range(4):
        probe.keyboard.down('a')
    probe.keyboard.up('a')
    got = rows(probe)[before:]
    check(len(got) == 1 and re.fullmatch(r'\d+,keydown,keyboard,,,,,,', got[0]), 'probe: a held key is one row (%s)' % got)

    # two fingers with a pressure that has no short decimal form
    client = ctx.new_cdp_session(probe)
    b = pad.bounding_box()
    finger = lambda i, dx, dy: {'x': b['x'] + dx, 'y': b['y'] + dy, 'id': i, 'radiusX': 5 + i, 'radiusY': 7, 'force': 0.4}
    before = len(rows(probe))
    client.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [finger(1, 30, 30), finger(2, 90, 40)]})
    client.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    probe.wait_for_timeout(200)
    got = [r.split(',') for r in rows(probe)[before:]]
    down = [r for r in got if r[1] == 'pointerdown']
    check(len(down) == 2 and down[0][3] != down[1][3] and all(r[2] == 'touch' for r in down), 'probe: two fingers have two pointerIds %s' % down)
    check(all(len(v.partition('.')[2]) <= 2 for r in got for v in r[4:]), 'probe: at most two decimals %s' % got[0])

    for i in range(210):
        probe.keyboard.press('b')
    check(len(rows(probe)) == 202 and rows(probe)[-1] == 'log full: reload', 'probe: the log stops after 200 rows (%d lines)' % len(rows(probe)))
    check([u for u in asked if not u.startswith('file://' + path)] == [], 'probe: it asks for nothing but itself %s' % asked)
    check(probe.evaluate('() => localStorage.length + sessionStorage.length + document.cookie.length') == 0, 'probe: it stores nothing')
    check(probe.evaluate('() => document.getAnimations().length') == 0, 'probe: nothing moves')
    check(not errors, 'probe: no errors %s' % errors)
    if SHOTS:
        probe.screenshot(path=os.path.join(SHOTS, 'probe.png'))
    ctx.close()
    for width, scheme in ((390, 'dark'), (390, 'light')):
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, color_scheme=scheme)
        probe = ctx.new_page()
        probe.goto('file://' + path)
        check(probe.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'probe: fits on a phone')
        if SHOTS:
            probe.screenshot(path=os.path.join(SHOTS, 'probe-phone-%s.png' % scheme), full_page=True)
        ctx.close()


def project(browser, page, contacts):
    with tempfile.TemporaryDirectory() as folder:
        for step in page.locator('#screens-project details.step').all():
            step.evaluate('d => { d.open = true; }')
        for name in NAMES:
            with page.expect_download() as got:
                page.get_by_role('button', name='Download ' + name).click()
            got.value.save_as(os.path.join(folder, name))
            with open(os.path.join(FILES, name), 'rb') as a, open(os.path.join(folder, name), 'rb') as b:
                check(got.value.suggested_filename == name and a.read() == b.read(), 'the page gives out ' + name)
        text = page.locator('#screens-project').inner_text()

        def run(*args):
            r = subprocess.run([sys.executable, *args], cwd=folder, capture_output=True, text=True)
            check(r.returncode == 0, '%s runs %s' % (args[0], r.stderr[-300:]))
            return r.stdout.strip()

        for args in (('2560', '1600', '13.3', '50'), ('3840', '2160', '27', '60')):
            out = run('screen.py', *args)
            w, h, inches, cm = map(float, args)
            check(f'pixels per inch: {ppi(w, h, inches):.1f}' in out and f'pixels per degree: {ppd(ppi(w, h, inches), cm):.1f}' in out, 'screen.py: %s' % out.replace('\n', ' | '))
            if args[0] == '2560':
                check(flat(out) in flat(text), 'the chapter prints what screen.py prints')
        code = [c for c in page.locator('#screens-project .cb pre, #screens-project .cb code').all_inner_texts() if 'touch-log.csv' in c and 'contacts(events)' in c][0]
        with open(os.path.join(folder, 'read_log.py'), 'w', encoding='utf-8') as f:
            f.write(contacts + '\n\n' + code)
        lines = run('read_log.py').splitlines()
        check([int(l.split()[0]) for l in lines] == [0, 90, 600, 800, 1000, 1040], 'read_log.py prints six snapshots %s' % lines)
        check(lines[0] == '0 {41: (540, 960)}' and lines[1] == '90 {}' and set(json.loads('[%s]' % ','.join(re.findall(r'(\d+): \(', lines[4])))) == {43}, 'the log is a tap, then two fingers of which 42 lifts first')
        answers = text.index('42 lifts first') if '42 lifts first' in text else -1
        check(answers > text.index('read_log.py'), 'the answer comes after the work')
        with open(os.path.join(folder, 'card.txt'), encoding='utf-8') as f:
            check('27 inch, 3840 × 2160' in f.read(), 'the card has a size and a resolution')
        probe_page(browser, os.path.join(folder, 'probe.html'))


def shots(browser):
    for scheme, width in (('light', 1100), ('dark', 1100), ('light', 390), ('dark', 390)):
        ctx = browser.new_context(viewport={'width': width, 'height': 1100}, color_scheme=scheme, device_scale_factor=2, reduced_motion='reduce')
        page = ctx.new_page()
        page.goto(BASE + 'screens')
        page.wait_for_selector('#lab-screens-grid')
        page.wait_for_timeout(500)
        name = ('phone-' if width < 600 else '') + scheme
        page.screenshot(path=os.path.join(SHOTS, 'opening-%s.png' % name))
        page.set_viewport_size({'width': width, 'height': 2600})      # a whole lab at once, so that the bar at the top covers nothing
        page.wait_for_timeout(300)
        if page.locator('main .art').count():
            page.locator('main .art').first.screenshot(path=os.path.join(SHOTS, 'picture-%s.png' % name))
        for ident in LABS:
            lab(page, ident).screenshot(path=os.path.join(SHOTS, '%s-%s.png' % (ident, name)))
        for i, box in enumerate(page.locator('#page .cb.ascii').all()):
            box.screenshot(path=os.path.join(SHOTS, 'ascii-%02d-%s.png' % (i, name)))
        ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 1100, 'height': 900}, color_scheme='light', accept_downloads=True)
        page, errors = ctx.new_page(), []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.goto(BASE + 'screens')
        page.wait_for_timeout(900)
        for ident, widget in LABS.items():
            check(page.locator('#lab-screens-%s[data-w=%s]' % (ident, widget)).count() == 1, 'lab-screens-%s is on the page' % ident)
        if not bad:
            labs(page)
            keyboard(page)
            fits(page, 'desktop, light')
            project(browser, page, exercises(page))
            for scheme, width in (('dark', 1100), ('light', 390), ('dark', 390)):
                small = browser.new_context(viewport={'width': width, 'height': 844}, color_scheme=scheme, reduced_motion='reduce').new_page()
                small.on('pageerror', lambda e: errors.append(str(e)))
                small.goto(BASE + 'screens')
                small.wait_for_selector('#lab-screens-density canvas')
                small.wait_for_timeout(400)
                fits(small, '%d px, %s' % (width, scheme))
            check(not errors, 'no page errors %s' % errors[:3])
        if SHOTS:
            shots(browser)
        browser.close()
    print('\n%d problem(s)' % len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
