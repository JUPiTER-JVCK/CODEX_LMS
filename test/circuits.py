"""The labs and the project of the chapter `circuits`.

Labs: every control changes the picture or the numbers, the numbers are the ones this file works out for itself in every setting, one choice
is right, and every wrong one gets its own reply. Exercises: wrong solutions that a reader could write do not pass. Project: done from start
to finish with nothing but the files the page offers for download. Where ngspice is installed it is run and compared with what is recorded
below; elsewhere the recorded values are compared with bench.py.

usage: python3 test/circuits.py        (needs dist/ served, see test/served.py)
       python3 test/circuits.py --shots DIR     also stores pictures of the opening and of every lab
"""
import itertools, json, math, os, re, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'labs/circuits')
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
LABS = {'circ-loop': 'circloop', 'circ-divider': 'circdivider', 'circ-rc': 'circrc', 'circ-amp': 'circamp', 'circ-clock': 'circclock', 'circ-relay': 'circrelay'}
WARNING = ('Read and simulate; leave equipment closed.', 'Nothing in this chapter asks you to open or probe anything. Do not open equipment that plugs into the mains: '
           'a capacitor inside can stay charged after the plug is out.')
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def lab(page, ident):
    return page.locator('#lab-' + ident)


def evidence(box):
    return re.sub(r'\s+', ' ', box.locator('.v3-results').inner_text())


def state(box):
    """What a reader sees: the numbers and the pixels of the pictures."""
    return evidence(box), box.locator('canvas').evaluate_all('l => l.map(c => c.toDataURL()).join()')


def controls(box):
    """{label: its values}, in the order of the page."""
    return dict(box.locator('.v3-controls select').evaluate_all("l => l.map(s => [s.getAttribute('aria-label'), [...s.options].map(o => o.value)])"))


def every(box):
    """Every setting of a lab, one after the other. Yields the setting and what the lab says about it."""
    offered = controls(box)
    for values in itertools.product(*offered.values()):
        box.locator('.v3-controls').evaluate("(c, v) => c.querySelectorAll('select').forEach((s, i) => { s.value = v[i]; s.dispatchEvent(new Event('change', { bubbles: true })); })", list(values))
        yield values, evidence(box)


def compare(box, wanted):
    """wanted(*values) gives the texts that the evidence has to show in this setting."""
    ident, n, wrong = box.get_attribute('id'), 0, []
    for values, text in every(box):
        n += 1
        missing = [w for w in wanted(*values) if w not in text]
        if missing or re.search(r'NaN|Infinity|undefined|−0\.00|-0', text):
            wrong.append('%s: missing %s in: %s' % (values, missing, text))
    check(not wrong, '%s: all %d settings show the numbers of this test %s' % (ident, n, wrong[:2] or ''))


def each_control(page, box):
    """Changing one control and nothing else changes numbers or picture, from the setting the page opens with."""
    first = {k: box.get_by_label(k, exact=True).input_value() for k in controls(box)}
    for label, values in controls(box).items():
        seen = []
        for value in values:
            box.get_by_label(label, exact=True).select_option(value)
            page.wait_for_timeout(40)
            seen.append(state(box))
        check(len({n for n, _ in seen}) == len(values) and len({c for _, c in seen}) == len(values), '%s: every value of "%s" changes the numbers and the picture' % (box.get_attribute('id'), label))
        box.get_by_label(label, exact=True).select_option(first[label])


def ask(box, right, wrong):
    """One right choice, and a reply of its own for every wrong one."""
    group, said, ident = box.get_by_role('group'), box.locator('.circ-said'), box.get_attribute('id')
    button = group.get_by_role('button', name='Check')
    button.click()
    check('Choose' in said.inner_text(), '%s: nothing chosen is not an answer' % ident)
    labels = [t.strip() for t in group.locator('label').all_inner_texts()]
    check(sorted(labels) == sorted([right[0], *wrong]), '%s offers %s' % (ident, labels))
    check(labels[0] != right[0], '%s: the right choice is not simply the first' % ident)
    for label, reply in [*wrong.items(), right]:
        group.get_by_label(label, exact=True).check()
        button.click()
        text = said.inner_text()
        check(reply in text and text.startswith('Right.') == (label == right[0]), '%s: "%s" is answered with: %s' % (ident, label, text))


def never(box, *texts):
    """No setting of the lab may print the answer to its question."""
    found = [(values, t) for values, text in every(box) for t in texts if re.search(r'(?<![\d.,])' + re.escape(t) + r'(?![\d.,])', text)]
    check(not found, '%s: no setting prints %s %s' % (box.get_attribute('id'), ' or '.join(texts), found[:2] or ''))


# ---------------------------------------------------------------------------------------------------------------- the same sums, once more
def both(a, b):
    return a * b / (a + b)


def three(v):
    return f'{v:,.{0 if v >= 99.95 else 1 if v >= 9.995 else 2}f}'


def loop(way, second, wire):
    r1, r2, whole = 1000, int(second), wire == 'whole'
    if way == 'series':
        i = 5 / (r1 + r2) if whole else 0
        rows = [f'R1, 1 kΩ {i * r1:.2f} V {i * 1000:.2f} mA', f'R2, {r2 // 1000} kΩ {i * r2:.2f} V {i * 1000:.2f} mA', f'{(r1 + r2) // 1000} kΩ 5.00 V {i * 1000:.2f} mA' if whole else 'open 5.00 V 0.00 mA']
    else:
        i2 = 5 / r2 if whole else 0
        rows = ['R1, 1 kΩ 5.00 V 5.00 mA', f'R2, {r2 // 1000} kΩ {i2 * r2:.2f} V {i2 * 1000:.2f} mA', f'5.00 V {5 + i2 * 1000:.2f} mA',
                f'both together, {both(r1, r2):.0f} Ω' if whole else 'both together, 1 kΩ']
    return rows + ([] if whole else ['the break 5.00 V 0.00 mA'])


def divider(pair, load):
    r2 = int(pair)
    low = r2 if load == 'Infinity' else both(r2, int(load))
    tap = 5 * low / (10000 + low)
    into = 'none' if load == 'Infinity' else three(tap / int(load) * 1e6) + ' µA'
    return [f'Voltage at the tap {tap:.2f} V', f'Current through R1 {three((5 - tap) / 10000 * 1e6)} µA', f'Current through R2 {three(tap / r2 * 1e6)} µA', f'Current into the load {into}']


def rc(pull, bus, limit):
    tau = int(pull) * int(bus) * 1e-12
    rise, sink = math.log(0.7 / 0.3) * tau * 1e9, 2.9 / int(pull) * 1000
    return [f'Time constant R × C {tau * 1e9:,.0f} ns', f'Climb from 30 % to 70 % {rise:,.0f} ns up to {int(limit):,} ns: ' + ('pass' if rise <= int(limit) else 'fail'),
            f'Current while the line is held low {sink:.2f} mA up to 3.00 mA: ' + ('pass' if sink <= 3 else 'fail')]


def amp(peak, back):
    gain = 1 + int(back)
    n = 20000
    flat = sum(abs(gain * float(peak) * math.sin(2 * math.pi * (k + 0.5) / n)) > 2.5 for k in range(n)) / n
    return [f'{gain} times, {20 * math.log10(gain):.0f} dB', f'asked for {gain * float(peak):.2f} V', f'comes out {min(2.5, gain * float(peak)):.2f} V', f'is flat {100 * flat:.0f} %']


def clock(error, times, one, two):
    off = 1 + int(error) / 1e6
    fast, out, day = 12e6 * int(times), 12e6 * int(times) / int(one) / int(two), int(error) * 0.0864
    fine = 750e6 <= fast <= 1600e6 and out <= 133e6
    return [f'Fast oscillator {fast * off:,.0f} Hz', f'Output {out * off:,.0f} Hz', 'keeps time' if not day else ('gains ' if day > 0 else 'loses ') + f'{abs(day):.2f} s a day',
            'The chip allows this' if fine else 'Not allowed'] + (['outside 750 to 1,600 MHz'] if fast < 750e6 else []) + (['over 133 MHz'] if out > 133e6 else [])


def relay(drive, path):
    supply = 3.3 if drive == 'pin' else 5.0
    amps, drop = supply / 167, {'none': 0, 'diode': 0.7, 'zener': 12.7}[path]
    if drop:
        # the current falls by itself in small steps of time, without the formula
        i, t, dt = amps, 0.0, 1e-8
        while i > 0:
            i -= (drop + i * 167) / 0.1 * dt
            t += dt
        rows = [f'{supply + drop:.1f} V supply plus {drop:.1f} V', f'zero {t * 1000:.2f} ms']
    else:
        rows = [f'about {round(0.1 * amps / 1e-6, -1):,.0f} V', 'zero 1 µs assumed']
    return rows + [f'across the coil {supply:.1f} V ' + ('too little' if supply < 4 else 'enough'), f'in the coil {amps * 1000:.1f} mA ' + ('too much for the pin: 16 mA' if drive == 'pin' else 'the transistor carries it')]


# ---------------------------------------------------------------------------------------------------------------- the labs
def labs(page):
    for ident in LABS:
        each_control(page, lab(page, ident))

    box = lab(page, 'circ-loop')
    compare(box, loop)
    never(box, '0.71 mA')
    ask(box, ('It rises, from 0.50 mA to 0.71 mA', '7 kΩ'), {'It stays 0.50 mA': 'straight across the supply', 'It doubles to 1 mA': 'from 5 to 7 kΩ', 'It falls to zero': 'still complete'})

    box = lab(page, 'circ-divider')
    compare(box, divider)
    never(box, '3.0 V', '3.00 V')
    ask(box, ('3.0 V', '15 kΩ'), {'3.75 V': 'no load', '2.0 V': 'across R1', '2.5 V': '15 kΩ, not 10'})

    box = lab(page, 'circ-rc')
    compare(box, rc)
    never(box, '885 Ω', '967 Ω')
    ask(box, ('No single resistor', 'at most 885 Ω and at least 967 Ω'), {'885 Ω': 'must sink 3.3 mA', '1.8 kΩ': '610 ns', '3.3 kΩ': '1,118 ns'})
    check('450 Ω' in box.locator('.circ-said').inner_text(), 'lab-circ-rc: the right answer goes on to the stronger parts')

    box = lab(page, 'circ-amp')
    compare(box, amp)
    never(box, '7 times')
    ask(box, ('7', '1.54 V'), {'4': 'a larger one does not either', '8': '1.76 V', '15': '6.6 V supply'})

    box = lab(page, 'circ-clock')
    compare(box, clock)
    never(box, '1.7 s', '1.73 s')
    ask(box, ('1.7 s, as before', '86,400'), {'3.5 s': 'fraction is unchanged', '0.86 s': 'does not average', 'Nothing': 'follows its crystal'})

    box = lab(page, 'circ-relay')
    compare(box, relay)
    never(box, '0.11 ms', '29.7 V')
    ask(box, ('The current dies sooner, and the switch sees a higher voltage', '29.7 V'), {'The current dies sooner, and the switch sees a lower voltage': 'also stands across the switch', 'The current dies later': 'drains the field faster', 'Nothing': 'carries the whole decay current'})

    for ident in LABS:
        text = lab(page, ident).inner_text()
        check('Ideal model. It leaves out ' in text, ident + ' says what it leaves out')


# ---------------------------------------------------------------------------------------------------------------- text and exercises
def words(page):
    held = page.evaluate("(({ kind, title, blocks }) => [kind, title, ...blocks.map(b => b.text)])(window.__BOOK.chapters.find(c => c.id === 'circuits').blocks.find(b => b.t === 'callout'))")
    check(held == ['warn', *WARNING], 'the first box is a warning with exactly its approved words')
    said = re.sub(r'\s+', ' ', page.locator('main .co-warn').first.evaluate("e => [...e.children].map(c => c.textContent).join(' ')"))
    check(said == 'Careful: ' + ' '.join(WARNING), 'and the reader sees them (%s)' % said)
    text = page.evaluate("JSON.stringify(window.__BOOK.chapters.find(c => c.id === 'circuits'))")
    for ident in ('images', 'screens', 'hardware', 'video', 'streaming'):
        check('(#%s' % ident not in text, 'no link to %s, which is not written yet' % ident)


WRONG = {
    'circ-ex-divider': {
        'ignores the load': 'def divider(vin, r1, r2, load=None):\n    return vin * r2 / (r1 + r2)',
        'load in series with R2': 'def divider(vin, r1, r2, load=None):\n    low = r2 + (load or 0)\n    return vin * low / (r1 + low)',
        'load beside R1': 'def divider(vin, r1, r2, load=None):\n    if load: r1 = r1 * load / (r1 + load)\n    return vin * r2 / (r1 + r2)',
        'the voltage across R1': 'def divider(vin, r1, r2, load=None):\n    low = r2 * load / (r2 + load) if load else r2\n    return vin * r1 / (r1 + low)',
        'whole ohms and volts': 'def divider(vin, r1, r2, load=None):\n    low = r2 * load // (r2 + load) if load else r2\n    return vin * low // (r1 + low)',
        'the smaller of R2 and load': 'def divider(vin, r1, r2, load=None):\n    low = min(r2, load) if load else r2\n    return vin * low / (r1 + low)',
        'half of R2 with any load': 'def divider(vin, r1, r2, load=None):\n    low = r2 / 2 if load else r2\n    return vin * low / (r1 + low)',
        'only for 5 volts': 'def divider(vin, r1, r2, load=None):\n    low = r2 * load / (r2 + load) if load else r2\n    return 5 * low / (r1 + low)',
    },
    'circ-ex-pullup': {
        'forgets the 0.4 V': 'def pullup_range(vdd, cb, rise_max):\n    low, high = vdd / 0.003, rise_max / (0.8473 * cb)\n    return (low, high) if low <= high else None',
        'one time constant': 'def pullup_range(vdd, cb, rise_max):\n    low, high = (vdd - 0.4) / 0.003, rise_max / cb\n    return (low, high) if low <= high else None',
        '10 to 90 percent': 'def pullup_range(vdd, cb, rise_max):\n    low, high = (vdd - 0.4) / 0.003, rise_max / (2.2 * cb)\n    return (low, high) if low <= high else None',
        'never None': 'def pullup_range(vdd, cb, rise_max):\n    return (vdd - 0.4) / 0.003, rise_max / (0.8473 * cb)',
        'the wrong way round': 'def pullup_range(vdd, cb, rise_max):\n    low, high = (vdd - 0.4) / 0.003, rise_max / (0.8473 * cb)\n    return (high, low) if low <= high else None',
        'always 3.3 V': 'def pullup_range(vdd, cb, rise_max):\n    low, high = 967, rise_max / (0.8473 * cb)\n    return (low, high) if low <= high else None',
        'None by the speed alone': 'def pullup_range(vdd, cb, rise_max):\n    return None if rise_max < 1e-6 else ((vdd - 0.4) / 0.003, rise_max / (0.8473 * cb))',
        'None for a narrow window': 'def pullup_range(vdd, cb, rise_max):\n    low, high = (vdd - 0.4) / 0.003, rise_max / (0.8473 * cb)\n    return (low, high) if low + 100 <= high else None',
        'None by 1,000 ohms': 'def pullup_range(vdd, cb, rise_max):\n    low, high = (vdd - 0.4) / 0.003, rise_max / (0.8473 * cb)\n    return (low, high) if high > 1000 else None',
    },
}
RIGHT = {
    'circ-ex-divider': 'def divider(vin, r1, r2, load=None):\n    low = r2 if load is None else 1 / (1 / r2 + 1 / load)\n    i = vin / (r1 + low)\n    return round(i * low, 4)',
    'circ-ex-pullup': 'import math\ndef pullup_range(vdd, cb, rise_max):\n    low, high = (vdd - 0.4) / 3e-3, rise_max / (math.log(0.7 / 0.3) * cb)\n    if low > high:\n        return None\n    return [round(low), round(high)]',
}


def exercises(page):
    checks = page.evaluate("Object.fromEntries(window.__BOOK.chapters.find(c => c.id === 'circuits').blocks.filter(b => b.t === 'exercise' && b.type === 'py').map(b => [b.id, b.check]))")
    passes = lambda code, ident: page.evaluate("([c, k]) => window.__py.run(c, '', k)", [code, checks[ident]])['status'] == 'ok'
    for ident, tries in WRONG.items():
        check(passes(RIGHT[ident], ident), ident + ': another right solution passes')
        for name, code in tries.items():
            check(not passes(code, ident), '%s: "%s" does not pass' % (ident, name))


# ---------------------------------------------------------------------------------------------------------------- keyboard, sizes, colours
def keyboard(page):
    for ident in LABS:
        box = lab(page, ident)
        first = box.locator('.v3-controls select').first
        first.focus()
        before = state(box)
        page.keyboard.press('ArrowDown')
        if state(box) == before:
            page.keyboard.press('ArrowUp')
        check(state(box) != before, ident + ': an arrow key moves its first control')
        first = box.locator('.circ-ask input').first
        first.focus()
        page.keyboard.press('ArrowDown')
        check(box.locator('.circ-ask input').nth(1).is_checked(), ident + ': arrow keys move through the answers')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        check(len(box.locator('.circ-said').inner_text()) > 10, ident + ': Tab and Enter check the answer')
        names = box.locator('canvas').evaluate_all("l => l.map(c => c.getAttribute('role') + ' ' + c.getAttribute('aria-label'))")
        check(names and all(n.startswith('img ') and len(n) > 60 for n in names), ident + ': every picture is described in words')


def fits(page, name):
    """No sideways scrolling, and pictures that are drawn at the size they are shown."""
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), name + ': the page does not scroll sideways')
    for ident in LABS:
        box = lab(page, ident)
        wide = box.evaluate("b => [...b.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > b.getBoundingClientRect().right + 1).map(e => e.tagName + '.' + e.className)")
        check(not wide, '%s: %s stays inside its frame %s' % (name, ident, wide[:3]))
        flat = box.locator('canvas').evaluate_all("l => l.filter(c => new Set(c.getContext('2d').getImageData(0, 0, c.width, c.height).data).size < 6).length")
        check(flat == 0, '%s: the pictures of %s are drawn' % (name, ident))
        moving = box.evaluate('b => b.getAnimations({ subtree: true }).length')
        check(moving == 0, '%s: nothing in %s moves by itself' % (name, ident))


# ---------------------------------------------------------------------------------------------------------------- the project
# file, what it is, [(line, new line)], what ngspice 42 measured on Linux on 28 December 2026 (None: "failed"), passes the requirement
CASES = [
    ('divider.cir', 'as supplied', [], 4.504505, False),
    ('divider.cir', 'repaired', [('R2 pin 0 100k', 'R2 pin 0 15k')], 2.982107, True),
    ('divider.cir', '5 % low', [('R2 pin 0 100k', 'R2 pin 0 14.25k'), ('R1 sensor pin 10k', 'R1 sensor pin 10.5k'), ('Rin pin 0 1meg', 'Rin pin 0 950k')], 2.860584, True),
    ('divider.cir', '5 % high', [('R2 pin 0 100k', 'R2 pin 0 15.75k'), ('R1 sensor pin 10k', 'R1 sensor pin 9.5k'), ('Rin pin 0 1meg', 'Rin pin 0 1.05meg')], 3.101309, True),
    ('divider.cir', 'just too low', [('R2 pin 0 100k', 'R2 pin 0 8.6k')], 2.301188, False),
    ('divider.cir', 'just too high', [('R2 pin 0 100k', 'R2 pin 0 20k')], 3.311258, False),
    ('pullup.cir', 'as supplied', [], 1.694596e-06, False),
    ('pullup.cir', 'repaired', [('R1 vdd sda 10k', 'R1 vdd sda 4.7k')], 7.964595e-07, True),
    ('pullup.cir', 'quick, but 29 mA', [('R1 vdd sda 10k', 'R1 vdd sda 100')], 1.694139e-08, False),
    ('pullup.cir', 'not there after 10 µs', [('R1 vdd sda 10k', 'R1 vdd sda 47k')], None, False),
    ('reset.cir', 'as supplied', [], 1.203973e-03, False),
    ('reset.cir', 'repaired', [('R1 vdd rst 10k', 'R1 vdd rst 47k')], 5.658672e-03, True),
    ('reset.cir', 'not there after 50 ms', [('R1 vdd rst 10k', 'R1 vdd rst 470k')], None, False),
]
KEY = {'divider.cir': 'v(pin)', 'pullup.cir': 'rise', 'reset.cir': 't70'}
BENCH = {'divider.cir': r'pin settles at ([\d.]+) V', 'pullup.cir': r'rise ([\d.e+-]+) s', 'reset.cir': r'70% after ([\d.e+-]+) s'}


def bench(folder, name):
    r = subprocess.run([sys.executable, '-I', 'bench.py', name], cwd=folder, capture_output=True, text=True, timeout=30)
    return r.stdout + r.stderr


def spice(folder, name):
    r = subprocess.run(['ngspice', '-b', name], cwd=folder, capture_output=True, text=True, timeout=120)
    return r.stdout + r.stderr


def meets(name, value, text):
    if value is None:
        return False
    if name == 'divider.cir':
        return 2.31 <= value <= 3.3
    if name == 'pullup.cir':
        r1 = re.search(r'^R1 vdd sda ([\d.]+)(k?)', text, re.M)
        return value <= 1000e-9 and 2.9 / (float(r1[1]) * (1000 if r1[2] else 1)) <= 0.003
    return 5e-3 <= value <= 20e-3


def same_lines(shown, printed):
    """Every line the chapter shows is a line the program printed, in the same order."""
    have = iter(re.sub(r'\s+', ' ', l).strip() for l in printed.splitlines())
    return all(any(re.sub(r'\s+', ' ', line).strip() == h for h in have) for line in shown)


def project(page):
    names = ['divider.cir', 'pullup.cir', 'reset.cir', 'bench.py']
    have = shutil.which('ngspice')
    version = have and re.search(r'ngspice-(\d+)', subprocess.run(['ngspice', '--version'], capture_output=True, text=True).stdout)
    with tempfile.TemporaryDirectory() as folder:
        steps = page.locator('#circ-project details.step')
        for step in steps.all():
            step.evaluate('d => { d.open = true; }')
        for name in names:
            with page.expect_download() as got:
                page.get_by_role('button', name='Download ' + name, exact=True).click()
            got.value.save_as(os.path.join(folder, name))
            with open(os.path.join(FILES, name), 'rb') as a, open(os.path.join(folder, name), 'rb') as b:
                check(got.value.suggested_filename == name and a.read() == b.read(), 'the page gives out ' + name)
        order = page.locator('#circ-project').inner_text()
        check(order.index('ngspice -b divider.cir') < order.index('4.50 V') and '1,695' not in order[:order.index('4.50 V')], 'the project does not name a fault before the reader can find it')

        for name, what, edits, recorded, passes in CASES:
            with open(os.path.join(FILES, name), encoding='utf-8') as f:
                text = f.read()
            for old, new in edits:
                check(text.count(old + '\n') == 1, '%s has one line "%s" to change' % (name, old))
                text = text.replace(old + '\n', new + '\n')
            with open(os.path.join(folder, name), 'w', encoding='utf-8') as f:
                f.write(text)
            said = bench(folder, name)
            found = re.search(BENCH[name], said)
            value = float(found[1])
            check(meets(name, value, text) == passes, '%s, %s: bench.py measures %s, which %s' % (name, what, found[1], 'passes' if passes else 'fails'))
            if recorded is not None:
                check(abs(value - recorded) <= 0.005 * recorded, '%s, %s: that is within 0.5 %% of the recorded ngspice 42 value %g' % (name, what, recorded))
                check(meets(name, recorded, text) == passes, '%s, %s: the recorded value gives the same verdict' % (name, what))
            if have:
                said = spice(folder, name)
                now = re.search(r'^%s\s*=\s*([\d.e+-]+)' % re.escape(KEY[name]), said, re.M)
                if recorded is None:
                    check(not now and 'failed!' in said, '%s, %s: ngspice says "failed"' % (name, what))
                else:
                    check(bool(now) and abs(float(now[1]) - recorded) <= 1e-4 * recorded, '%s, %s: ngspice now measures %s, as recorded' % (name, what, now and now[1]))
        print('note ngspice', version[1] if version else '', 'was run' if have else 'NOT RUN, it is not installed here: bench.py was compared with the recorded values')

        # what the chapter prints is what the programs print
        for name in names:
            shutil.copy(os.path.join(FILES, name), folder)
        shown = page.evaluate("""() => { const all = [], walk = l => l.forEach(b => { if (b.t === 'code' && b.lang === 'term') all.push(b.code); if (b.blocks) walk(b.blocks); });
            walk(window.__BOOK.chapters.find(c => c.id === 'circuits').blocks); return all; }""")
        for code in shown:
            for part in re.split(r'^\$ ', code, flags=re.M)[1:]:
                command, *lines = part.rstrip().split('\n')
                tool, name = command.split()[0], command.split()[-1]
                if tool == 'python3':
                    check(lines and same_lines(lines, bench(folder, name)), 'the chapter prints what bench.py prints for ' + name)
                elif have:
                    check(lines and same_lines(lines, spice(folder, name)), 'the chapter prints lines of ngspice for ' + name)
                else:
                    number = re.search(r'^%s\s*=\s*(\S+)' % re.escape(KEY[name]), '\n'.join(lines), re.M)
                    check(bool(number) and any(n == name and not e and abs(float(number[1]) - r) < 1e-4 * r for n, _, e, r, _ in CASES), 'the chapter prints the recorded value for ' + name)

        # values a reader may type that do not mean what they seem
        with open(os.path.join(FILES, 'divider.cir'), encoding='utf-8') as f:
            text = f.read()
        with open(os.path.join(folder, 'divider.cir'), 'w', encoding='utf-8') as f:
            f.write(text.replace('R2 pin 0 100k', 'R2 pin 0 1M'))
        check('pin settles at 0.000 V' in bench(folder, 'divider.cir'), '1M is a thousandth of an ohm for bench.py, as the chapter warns')
        check(math.isclose(3.3 / 60, 0.055) and 3.3 / 167 > 0.016 and 0.8 * 5 > 3.3, 'the relay on paper: 55 mA, and both reasons')


def shots(browser):
    for scheme, width in (('light', 1100), ('dark', 1100), ('light', 390)):
        ctx = browser.new_context(viewport={'width': width, 'height': 1100}, color_scheme=scheme, device_scale_factor=2, reduced_motion='reduce')
        page = ctx.new_page()
        page.goto(BASE + 'circuits')
        page.wait_for_selector('#lab-circ-relay canvas')
        page.wait_for_timeout(500)
        name = 'phone' if width < 600 else scheme
        page.screenshot(path=os.path.join(SHOTS, 'opening-%s.png' % name))
        page.set_viewport_size({'width': width, 'height': 2600})      # a whole lab at once, so that the bar at the top covers nothing
        page.wait_for_timeout(300)
        if page.locator('main .art').count():
            page.locator('main .art').screenshot(path=os.path.join(SHOTS, 'picture-%s.png' % name))
        for ident in LABS:
            lab(page, ident).screenshot(path=os.path.join(SHOTS, '%s-%s.png' % (ident, name)))
        ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 1100, 'height': 900}, color_scheme='light', accept_downloads=True)
        page, errors = ctx.new_page(), []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.goto(BASE + 'circuits')
        page.wait_for_timeout(900)
        for ident, widget in LABS.items():
            check(page.locator('#lab-%s[data-w=%s] canvas' % (ident, widget)).count() >= 1, 'lab-%s is on the page' % ident)
        if not bad:
            words(page)
            labs(page)
            keyboard(page)
            fits(page, 'desktop, light')
            exercises(page)
            project(page)
            for scheme, width in (('dark', 1100), ('light', 390), ('dark', 390)):
                small = browser.new_context(viewport={'width': width, 'height': 844}, color_scheme=scheme, reduced_motion='reduce').new_page()
                small.on('pageerror', lambda e: errors.append(str(e)))
                small.goto(BASE + 'circuits')
                small.wait_for_selector('#lab-circ-relay canvas')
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
