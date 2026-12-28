"""The labs and the project of the chapter `images`.

Labs: every control changes the picture or the numbers, the numbers are the ones this file works out for itself, one choice is right,
and every wrong one gets its own reply. Exercises: the given solution passes and typical wrong ones do not. Project: done from start to
finish with nothing but the files the page offers for download.

usage: python3 test/images.py        (needs dist/ served, see test/served.py)
       python3 test/images.py --shots DIR     also stores pictures of the opening and of every lab
"""
import hashlib, io, contextlib, math, os, re, struct, subprocess, sys, tempfile, zlib
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'labs/images')
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
LABS = {'images-sensor': 'imgsensor', 'images-mosaic': 'imgmosaic', 'images-gamma': 'imggamma', 'images-gamut': 'imggamut',
        'images-profile': 'imgprofile', 'images-develop': 'imgdevelop', 'images-hdr': 'imghdr'}
HASH = 'c75e266eace8b4ab0efc7b6156e9a4b2f7e22b008c24473b487952067e0e4754'
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def lab(page, ident):
    return page.locator('#lab-' + ident)


def evidence(box):
    return box.locator('.v3-results').inner_text()


def state(box):
    """What a reader sees: the numbers and the pixels of the pictures."""
    return evidence(box), box.locator('canvas').evaluate_all('l => l.map(c => c.toDataURL()).join()')


def slide(box, label, value):
    box.get_by_label(label, exact=True).evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }", str(value))


def pick(box, label, value):
    box.get_by_label(label, exact=True).select_option(str(value))


def tick(box, label, on):
    box.get_by_label(label, exact=True).set_checked(on)


def press(box, name):
    box.get_by_role('button', name=name, exact=True).click()


def says(box, *wanted):
    text = re.sub(r'\s+', ' ', evidence(box))
    missing = [w for w in wanted if w not in text]
    check(not missing, '%s shows %s%s' % (box.get_attribute('id'), ', '.join(wanted), ' (missing %s in: %s)' % (missing, text[:500]) if missing else ''))


def changes(page, box, what, action):
    before = state(box)
    action()
    page.wait_for_timeout(60)
    after = state(box)
    check(before != after, '%s: %s changes the evidence' % (box.get_attribute('id'), what))


def ask(box, right, wrong):
    """One right choice, and a reply of its own for every wrong one."""
    group, said = box.get_by_role('group'), box.locator('.images-said')
    button = group.get_by_role('button', name='Check')
    button.click()
    check('Choose' in said.inner_text(), '%s: nothing chosen is not an answer' % box.get_attribute('id'))
    labels = [t.strip() for t in group.locator('label').all_inner_texts()]
    check(sorted(labels) == sorted([right[0], *wrong]), '%s offers %s' % (box.get_attribute('id'), labels))
    check(labels[0] != right[0], '%s: the right choice is not simply the first' % box.get_attribute('id'))
    for label, reply in [*wrong.items(), right]:
        group.get_by_label(label, exact=True).check()
        button.click()
        text = said.inner_text()
        check(reply in text and text.startswith('Right.') == (label == right[0]), '%s: "%s" is answered with: %s' % (box.get_attribute('id'), label, text))
    check(not re.search(r'(?<![\d.,])%s(?![\d.,])' % re.escape(right[0]), evidence(box)), '%s: the evidence does not print the answer' % box.get_attribute('id'))


def settings(box, labels):
    """Every combination of the named selects and switches."""
    if not labels:
        yield ()
        return
    control = box.get_by_label(labels[0], exact=True)
    if control.get_attribute('type') == 'checkbox':
        for on in (False, True):
            control.set_checked(on)
            for rest in settings(box, labels[1:]):
                yield (on, *rest)
    else:
        for value in control.locator('option').evaluate_all('l => l.map(o => o.value)'):
            control.select_option(value)
            for rest in settings(box, labels[1:]):
                yield (value, *rest)


# ---------------------------------------------------------------------------------------------------------------- the same sums, once more
def light(v):
    c = v / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def code(v):
    v = min(1.0, max(0.0, v))
    return math.floor(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) + 0.5)


def solve(m, b):
    """m x = b by Cramer's rule, so that no inverse matrix is copied from the lab."""
    det = lambda a: (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
                     + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    return [det([[b[i] if j == k else m[i][j] for j in range(3)] for i in range(3)]) / det(m) for k in range(3)]


def to_xyz(primaries, white=(0.3127, 0.3290)):
    """The matrix of a colour space, worked out from the x, y of its primaries and its white: the figures of the chapter's table."""
    columns = [(x / y, 1, (1 - x - y) / y) for x, y in primaries]
    m = [[columns[j][i] for j in range(3)] for i in range(3)]
    x, y = white
    scale = solve(m, [x / y, 1, (1 - x - y) / y])
    return [[m[i][j] * scale[j] for j in range(3)] for i in range(3)]


SPACES = {'srgb': ('sRGB', to_xyz(((0.640, 0.330), (0.300, 0.600), (0.150, 0.060)))), 'p3': ('Display P3', to_xyz(((0.680, 0.320), (0.265, 0.690), (0.150, 0.060))))}


def convert(rgb, source, target):
    xyz = [sum(m * v for m, v in zip(row, rgb)) for row in SPACES[source][1]]
    return [0.0 if abs(v) < 5e-4 else v for v in solve(SPACES[target][1], xyz)], xyz


def printed(values, digits=3):
    return '(' + ', '.join('%.*f' % (digits, v) for v in values) + ')'


# ---------------------------------------------------------------------------------------------------------------- the labs
def labs(page):
    box = lab(page, 'images-sensor')
    for exposure in (0.25, 1, 2, 4):
        pick(box, 'Exposure', exposure)
        rows = []
        for l in (0.03, 0.18, 0.5, 0.9):
            v = min(1023, 64 + round(800 * l * exposure))
            rows.append('%.2f %d %.3f%s' % (l, v, (v - 64) / 800 / exposure, ' or more' if v == 1023 else ''))
        says(box, *rows)
    says(box, 'Two patches read 1023')
    changes(page, box, 'the exposure', lambda: pick(box, 'Exposure', 1))
    check('1024' not in evidence(box) and '8' not in box.get_by_label('Exposure', exact=True).locator('option').all_inner_texts(), 'images-sensor: the exposure of the question cannot be set')
    ask(box, ('No, both stop at the white level', '64 + 960 = 1024'), {'Yes, 0.15 is a sixth of 0.90': 'Only while neither has reached the ceiling', 'Yes, after dividing by 8': 'cannot undo a ceiling', 'No, both fall below the black level': 'far above it'})

    box = lab(page, 'images-mosaic')
    pick(box, 'Scene', 'even')
    pick(box, 'Method', 'bilinear')
    # (column, row): a red, a blue and the two kinds of green site
    for (x, y), want in {(3, 3): (255, 127.5, 0), (4, 4): (255, 127.5, 0), (4, 3): (255, 0, 0), (3, 4): (255, 255, 0)}.items():
        slide(box, 'Column', x)
        slide(box, 'Row', y)
        says(box, *('%s %g' % pair for pair in zip(('red', 'green', 'blue'), want)), 'on average (255, 127.5, 0): orange', 'measured here')
    pick(box, 'Scene', 'odd')
    says(box, 'on average (0, 127.5, 255): azure blue')
    changes(page, box, 'the column', lambda: slide(box, 'Column', 6))
    changes(page, box, 'the row', lambda: slide(box, 'Row', 1))
    changes(page, box, 'the method', lambda: pick(box, 'Method', 'nearest'))
    says(box, 'on average (0, 127.5, 255): azure blue', 'copied from column')
    changes(page, box, 'the scene', lambda: pick(box, 'Scene', 'grey'))
    says(box, 'red 118', 'green 118', 'blue 118', 'on average (118, 118, 118): grey')
    changes(page, box, 'the method on a flat scene', lambda: pick(box, 'Method', 'bilinear'))
    ask(box, ('Orange', 'Red is full, blue is zero'), {'Grey, the scene has no colour': 'only the mosaic', 'Blue': 'black row', 'Green, there is twice as much of it': 'split between'})

    box = lab(page, 'images-gamma')
    for v in (0, 1, 2, 14, 24, 25, 128, 188, 254, 255):
        slide(box, 'Stored value', v)
        share = 100 * light(v)
        says(box, 'Light of the stored value %d %.*f %%' % (v, 2 if 0 < share < 1 else 1, share), 'nothing: 255 is the last' if v == 255 else '%.2f %% of full light' % (100 * (light(v + 1) - light(v))))
    changes(page, box, 'the stored value', lambda: slide(box, 'Stored value', 128))
    shown = set()
    for pair, method in settings(box, ['Board of', 'Averaged by']):
        a, b = map(int, pair.split())
        half = (light(a) + light(b)) / 2
        flat = code(half) if method == 'light' else (a + b) // 2 + (a + b) % 2
        shown.add(flat)
        says(box, 'Light of the board %.1f %%' % (100 * half), '%d, which is %.1f %% light' % (flat, 100 * light(flat)))
    check(shown == {128, 188, 166}, 'images-gamma: the flat patches are 128, 188 and 166 (%s)' % sorted(shown))
    changes(page, box, 'the board', lambda: pick(box, 'Board of', '0 255'))
    changes(page, box, 'the way of averaging', lambda: pick(box, 'Averaged by', 'numbers'))
    ask(box, ('146', 'half of that is 0.289'), {'100': 'averages the stored values', '200': 'Half the pixels give no light', '74': 'read directly'})
    check(code(light(200) / 2) == 146 and math.floor(255 * light(200) / 2 + 0.5) == 74, 'images-gamma: 146 is right, and 74 is the mistake it names')

    box = lab(page, 'images-gamut')
    pure = {'red': (1, 0, 0), 'blue': (0, 0, 1), 'white': (1, 1, 1)}
    for colour, source, target in settings(box, ['Colour', 'The numbers are in', 'Convert to']):
        there, xyz = convert(pure[colour], source, target)
        ok = all(0 <= round(v, 3) <= 1 for v in there)
        got = re.sub(r'\s+', ' ', evidence(box))
        x, y = xyz[0] / sum(xyz), xyz[1] / sum(xyz)
        linear = [float(v) for v in re.search(r'Linear values in [\w ]+ \(([^)]*)\)', got)[1].split(',')]
        point = [float(v) for v in re.search(r'x, y ([\d.]+), ([\d.]+)', got).groups()]
        # the primaries of the table have three digits, so the last digit may differ
        check(max(abs(a - b) for a, b in zip(linear + point, there + [x, y])) < 0.0021, 'images-gamut: %s, %s to %s gives %s' % (colour, source, target, printed(there)))
        check(('inside the gamut' in got) == ok and ('outside the gamut' in got) != ok, '... and is %s' % ('inside' if ok else 'outside'))
        check(ok == (source == target or source == 'srgb' or colour == 'white'), '... as it must be')
        stored = tuple(int(v) for v in re.search(r'Stored in [\w ]+ \(([^)]*)\)', got)[1].split(','))
        check(all(abs(a - b) <= 1 for a, b in zip(stored, map(code, there))) and ('clipped' in got) != ok, '... stored as %s' % (stored,))
    pick(box, 'Colour', 'red')
    pick(box, 'The numbers are in', 'srgb')
    pick(box, 'Convert to', 'p3')
    says(box, '(234, 51, 35)', '0.640, 0.330')
    changes(page, box, 'the colour', lambda: pick(box, 'Colour', 'blue'))
    says(box, '(0, 0, 245)', '0.150, 0.060')
    changes(page, box, 'the source', lambda: pick(box, 'The numbers are in', 'p3'))
    changes(page, box, 'the target', lambda: pick(box, 'Convert to', 'srgb'))
    says(box, '(0.000, 0.000, 1.098)', 'more than full', 'does not show brightness')
    pick(box, 'Colour', 'red')
    says(box, '(1.225, -0.042, -0.020)', 'more than full and less than none')
    check('green' not in box.get_by_label('Colour', exact=True).inner_text(), 'images-gamut: the colour of the question cannot be set')
    ask(box, ('It is clipped or remapped', 'below 0 or above full'), {'It stays (0, 255, 0) and looks the same': 'other primary', 'It fits, both spaces have a green': 'green corner', 'It becomes darker but exact': 'does not move a point'})

    box = lab(page, 'images-profile')
    says(box, '(255, 0, 0)', 'Label sRGB', '0.640, 0.330', 'as at the start')
    changes(page, box, 'Assign', lambda: press(box, 'Assign Display P3'))
    says(box, '(255, 0, 0)', 'Label Display P3', '0.680, 0.320', 'Colour changed')
    changes(page, box, 'Convert, when nothing has to be converted,', lambda: press(box, 'Convert to Display P3'))
    says(box, '(255, 0, 0)', 'in Display P3 already')
    changes(page, box, 'Start again', lambda: press(box, 'Start again'))
    changes(page, box, 'Convert', lambda: press(box, 'Convert to Display P3'))
    says(box, '(234, 51, 35)', 'Label Display P3', 'as at the start')
    changes(page, box, 'Remove', lambda: press(box, 'Remove the profile'))
    says(box, '(234, 51, 35)', 'Label none', 'Colour changed')
    changes(page, box, 'Assign after Remove', lambda: press(box, 'Assign Display P3'))
    says(box, '(234, 51, 35)', 'as at the start')
    press(box, 'Start again')
    press(box, 'Remove the profile')
    says(box, '(255, 0, 0)', 'Label none', 'as at the start')
    press(box, 'Convert to Display P3')
    says(box, '(234, 51, 35)', 'as at the start', 'took them for sRGB')
    ask(box, ('The same blue hue, a little dimmer', 'only the brightness is lost'), {'A greyer blue, as happened with red': 'two blue primaries', 'Exactly the intended blue': '245 is read without', 'A more saturated blue': 'moved the point outwards'})

    box = lab(page, 'images-develop')
    with open(os.path.join(FILES, 'paper.dng'), 'rb') as f:
        reference = Reference(f.read())
    names = ['Black level', 'White balance', 'Matrix', 'Curve']
    for steps in settings(box, names):
        got = evidence(box).split('\n')
        got = [row for row in got if row.startswith('curve')][0]
        want = [' '.join(map(str, reference.pixel(x, y, *steps))) for x, y in ((8, 8), (24, 8), (8, 24))]
        check(all(w in got for w in want), 'images-develop: with %s the three patches are %s' % (', '.join(n for n, on in zip(names, steps) if on) or 'nothing', want) + ('' if all(w in got for w in want) else ' BUT ' + got))
    says(box, '150 237 172', '0.090 0.180 0.113', '0.179 0.180 0.180', '0.179 0.181 0.180', '117 118 118', '244 243 243', '179 48 39', 'All steps are on')
    for name in names:
        changes(page, box, name, lambda: tick(box, name, False))
        tick(box, name, True)
    ask(box, ('R 1.29, G 1, B 2.67', '176 / 66 is 2.67'), {'R 1.2, G 1, B 1.85': 'Subtract the black level', 'R 0.77, G 1, B 0.375': 'Inverted', 'None, raw is already balanced': 'what the filters caught'})

    box = lab(page, 'images-hdr')
    room, times = (0.004, 0.05, 0.6, 4, 40), (1, 1 / 8, 1 / 64)
    reads = [[round(min(1, l * t) * 1023) for t in times] for l in room]
    for used, tone in settings(box, ['Exposures', 'Shown by']):
        found = []
        for row in reads:
            i = int(used) if used != 'all' else next(i for i, v in enumerate(row) if v < 1023)
            found.append(row[i] / 1023 / times[i])
        seen = [v for v in found if v]
        scale = 0.18 / math.exp(sum(map(math.log, seen)) / len(seen))
        out = [code(v if tone == 'clip' else v / max(found) if tone == 'max' else scale * v / (1 + scale * v)) for v in found]
        rows = [row.split() for row in evidence(box).split('\n')[1:6]]
        check([[int(v) for v in row[1:4]] for row in rows] == reads and [int(row[-1]) for row in rows] == out, 'images-hdr: exposures %s, %s shows %s %s' % (used, tone, out, '' if [int(row[-1]) for row in rows] == out else rows))
        if (used, tone) == ('all', 'reinhard'):
            check(out == [5, 38, 122, 206, 248], 'images-hdr: merged, Reinhard’s curve gives the five numbers of the chapter')
    pick(box, 'Exposures', 'all')
    changes(page, box, 'the way of showing', lambda: pick(box, 'Shown by', 'max'))
    says(box, 'the shadow as plain black')
    changes(page, box, 'the exposure', lambda: pick(box, 'Exposures', 0))
    says(box, 'Clipped in this exposure: paper and window', 'Shown alike: paper and window')
    check([round(l / 256 * 1023) for l in (80, 200)] == [320, 799] and 200 / 128 > 1, 'images-hdr: 1/256 measures both lamps, 1/128 does not')
    ask(box, ('1/256', '320 and 799'), {'1/128': 'brighter lamp still clips', '8': 'clips sooner', 'None, Reinhard’s curve will separate them': 'never taken'})


class Reference:
    """A second developer, written from the text of the chapter. Steps can be left out."""
    def __init__(self, data):
        self.raw = struct.unpack('<3072H', data[-6144:])
        # the camera of make_raw.py: linear sRGB to its three channels, once the white balance is right
        self.camera = ((0.80, 0.15, 0.05), (0.10, 0.80, 0.10), (0.05, 0.20, 0.75))

    def pixel(self, x, y, black=True, balance=True, matrix=True, curve=True):
        low = 64 if black else 0

        def site(i, j):
            colour = (i % 2) + (j % 2)
            v = max(0, (self.raw[64 * j + i] - low) / (1023 - low))
            return colour, min(1, v / (0.5, 1, 0.625)[colour]) if balance else v

        around = [site(i, j) + (abs(i - x) + abs(j - y),) for j in range(max(0, y - 1), min(48, y + 2)) for i in range(max(0, x - 1), min(64, x + 2))]
        rgb = []
        for colour in range(3):
            near = min(d for c, _, d in around if c == colour)
            values = [v for c, v, d in around if (c, d) == (colour, near)]
            rgb.append(sum(values) / len(values))
        if matrix:
            rgb = solve(self.camera, rgb)
        return tuple(code(v) if curve else math.floor(255 * min(1, max(0, v)) + 0.5) for v in rgb)


# ---------------------------------------------------------------------------------------------------------------- the exercises
MIX = 'def light(v):\n    c = v / 255\n    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4\ndef code(v):\n    return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))\n'
SIDES, CORNERS = '[m[y-1][x], m[y+1][x], m[y][x-1], m[y][x+1]]', '[m[y-1][x-1], m[y-1][x+1], m[y+1][x-1], m[y+1][x+1]]'
MERGE = 'def radiance(values, times, white=1023):\n'
SITES = 'def rgb_at(m, y, x):\n    s, c = %s, %s\n    lr, ud = (m[y][x-1] + m[y][x+1]) / 2, (m[y-1][x] + m[y+1][x]) / 2\n    s, c, me = sum(s) / 4, sum(c) / 4, m[y][x]\n' % (SIDES, CORNERS)
WRONG = {
    'images-ex-light': {
        'averages the numbers': 'def mix(a, b):\n    return round((a + b) / 2)',
        'forgets the straight part of the curve': 'def mix(a, b):\n    f = lambda v: ((v / 255 + 0.055) / 1.055) ** 2.4\n    m = (f(a) + f(b)) / 2\n    return round(255 * (1.055 * m ** (1 / 2.4) - 0.055))',
        'the plain exponent 2.2': 'def mix(a, b):\n    return round(255 * (((a / 255) ** 2.2 + (b / 255) ** 2.2) / 2) ** (1 / 2.2))',
        'adds the light and does not halve it': MIX + 'def mix(a, b):\n    return code(min(1, light(a) + light(b)))',
        'returns light, not the stored value': MIX + 'def mix(a, b):\n    return round(255 * (light(a) + light(b)) / 2)',
        'cuts instead of rounding': MIX + 'def mix(a, b):\n    v = (light(a) + light(b)) / 2\n    return int(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))',
        'a table of the visible answers': 'def mix(a, b):\n    return {(0, 255): 188, (0, 0): 0, (255, 255): 255, (100, 200): 160}.get((a, b), 128)',
    },
    'images-ex-demosaic': {
        'treats every site as red': SITES + '    return me, s, c',
        'swaps red and blue': SITES + '    if y % 2 == x % 2 == 0: return c, s, me\n    if y % 2 and x % 2: return me, s, c\n    return (lr, me, ud) if y % 2 else (ud, me, lr)',
        'swaps the rows of the green sites': SITES + '    if y % 2 == x % 2 == 0: return me, s, c\n    if y % 2 and x % 2: return c, s, me\n    return (lr, me, ud) if y % 2 else (ud, me, lr)',
        'copies one neighbour': 'def rgb_at(m, y, x):\n    if y % 2 == x % 2 == 0: return m[y][x], (m[y][x-1] + m[y][x+1] + m[y-1][x] + m[y+1][x]) / 4, m[y+1][x+1]\n    if y % 2 and x % 2: return m[y-1][x-1], (m[y][x-1] + m[y][x+1] + m[y-1][x] + m[y+1][x]) / 4, m[y][x]\n    return (m[y-1][x], m[y][x], m[y][x-1]) if y % 2 else (m[y][x-1], m[y][x], m[y-1][x])',
        'uses only two sides for green': SITES + '    if y % 2 == x % 2 == 0: return me, lr, c\n    if y % 2 and x % 2: return c, lr, me\n    return (ud, me, lr) if y % 2 else (lr, me, ud)',
        'returns the four expected triples from a table': 'def rgb_at(m, y, x):\n    return {(0, 0): (255, 127.5, 0), (1, 1): (255, 127.5, 0), (0, 1): (255, 0, 0), (1, 0): (255, 255, 0)}[y % 2, x % 2]',
        'averages the measured site into the mean': SITES + '    s2 = (4 * s + me) / 5\n    if y % 2 == x % 2 == 0: return me, s2, c\n    if y % 2 and x % 2: return c, s2, me\n    return (ud, me, lr) if y % 2 else (lr, me, ud)',
    },
    'images-ex-merge': {
        'the first exposure': MERGE + '    return values[0] / white / times[0] if values[0] < white else None',
        'the last exposure': MERGE + '    return values[-1] / white / times[-1] if values[-1] < white else None',
        'the shortest exposure': MERGE + '    t, v = min(zip(times, values))\n    return v / white / t if v < white else None',
        'the first that did not clip': MERGE + '    for v, t in zip(values, times):\n        if v < white: return v / white / t',
        'the average of all that did not clip': MERGE + '    clear = [v / white / t for v, t in zip(values, times) if v < white]\n    return sum(clear) / len(clear) if clear else None',
        'never None': MERGE + '    clear = [(t, v) for v, t in zip(values, times) if v < white] or [min(zip(times, values))]\n    t, v = max(clear)\n    return v / white / t',
        'counts the white level as measured': MERGE + '    clear = [(t, v) for v, t in zip(values, times) if v <= white]\n    if not clear: return None\n    t, v = max(clear)\n    return v / white / t',
        'forgets the time': MERGE + '    clear = [(t, v) for v, t in zip(values, times) if v < white]\n    return max(clear)[1] / white if clear else None',
        'ignores the parameter white': MERGE + '    clear = [(t, v) for v, t in zip(values, times) if v < 1023]\n    if not clear: return None\n    t, v = max(clear)\n    return v / 1023 / t',
        'the smallest reading, longest exposure or not': MERGE + '    clear = [(v, t) for v, t in zip(values, times) if v < white]\n    if not clear: return None\n    v, t = min(clear)\n    return v / white / t',
    },
}


def exercises():
    sys.path.insert(0, os.path.join(ROOT, 'chapters'))
    import ch_images
    blocks = {b['id']: b for b in ch_images.CHAPTER['blocks'] if b['t'] == 'exercise' and b['type'] == 'py'}
    check(set(blocks) == set(WRONG), 'the Python exercises are %s' % sorted(blocks))

    def passes(answer, test):
        space = {}
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(answer, space)
                exec(test, space)
        except Exception:
            return False
        return True

    for ident, b in blocks.items():
        check(passes(b['solution'], b['check']), ident + ': the solution passes')
        check(not passes(b['starter'], b['check']), ident + ': the starter does not')
        for name, answer in WRONG[ident].items():
            compile(answer, name, 'exec')
            check(not passes(answer, b['check']), '%s: rejected: %s' % (ident, name))


# ---------------------------------------------------------------------------------------------------------------- keyboard, sizes, colours
def keyboard(page):
    for ident in LABS:
        box = lab(page, ident)
        for control in box.locator('.v3-controls input[type=range]').all():
            control.focus()
            before = state(box)
            page.keyboard.press('ArrowRight' if control.evaluate('e => e.value === e.min') else 'ArrowLeft')
            page.wait_for_timeout(60)
            check(state(box) != before, '%s: an arrow key moves "%s"' % (ident, control.get_attribute('aria-label')))
            check(re.search(r'\d', control.get_attribute('aria-valuetext') or ''), '%s: a screen reader hears "%s"' % (ident, control.get_attribute('aria-valuetext')))
        for control in box.locator('.v3-controls input[type=checkbox]').all():
            before = state(box)
            control.focus()
            page.keyboard.press('Space')
            page.wait_for_timeout(60)
            check(state(box) != before, '%s: the space bar works a switch' % ident)
        first = box.locator('.images-ask input').first
        first.focus()
        page.keyboard.press('ArrowDown')
        check(box.locator('.images-ask input').nth(1).is_checked(), ident + ': arrow keys move through the answers')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        check(len(box.locator('.images-said').inner_text()) > 10, ident + ': Tab and Enter check the answer')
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
# what a reader may write, each function from the text of the project alone
SOLUTION = {
    'read_tags': '''
    if data[:4] != b"II*\\0":
        raise ValueError("not a little-endian TIFF file")
    size, letter = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 10: 8}, {1: "B", 3: "H", 4: "I", 5: "I", 10: "i"}
    at, tags = struct.unpack_from("<I", data, 4)[0], {}
    for n in range(struct.unpack_from("<H", data, at)[0]):
        entry = at + 2 + 12 * n
        tag, kind, count = struct.unpack_from("<HHI", data, entry)
        place = entry + 8
        if size[kind] * count > 4:
            place = struct.unpack_from("<I", data, place)[0]
        if kind == 2:
            tags[tag] = data[place:place + count]
        elif kind in (5, 10):
            pairs = struct.unpack_from(f"<{2 * count}{letter[kind]}", data, place)
            tags[tag] = tuple(a / b for a, b in zip(pairs[::2], pairs[1::2]))
        else:
            tags[tag] = struct.unpack_from(f"<{count}{letter[kind]}", data, place)
    return tags
''',
    'black_level': '''
    return [[max(0, (v - black) / (white - black)) for v in row] for row in mosaic]
''',
    'balance': '''
    return [[min(1, v / neutral[filter_at(x, y)]) for x, v in enumerate(row)] for y, row in enumerate(plane)]
''',
    'demosaic': '''
    height, width = len(plane), len(plane[0])
    edges, corners = ((-1, 0), (1, 0), (0, -1), (0, 1)), ((-1, -1), (1, -1), (-1, 1), (1, 1))

    def one(x, y, colour):
        if filter_at(x, y) == colour:
            return plane[y][x]
        for places in (edges, corners):
            found = [plane[y + dy][x + dx] for dx, dy in places
                     if 0 <= x + dx < width and 0 <= y + dy < height and filter_at(x + dx, y + dy) == colour]
            if found:
                return sum(found) / len(found)

    return [[tuple(one(x, y, colour) for colour in range(3)) for x in range(width)] for y in range(height)]
''',
    'to_srgb': '''
    camera = times(color_matrix, SRGB_TO_XYZ)
    back = inverse([[v / n for v in row] for row, n in zip(camera, neutral)])
    return [[tuple(sum(m * v for m, v in zip(row, pixel)) for row in back) for pixel in line] for line in image]
''',
    'curve': '''
    def encode(v):
        v = min(1, max(0, v))
        return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))

    return [[tuple(encode(v) for v in pixel) for pixel in line] for line in image]
''',
    'write_png': '''
    body = b"".join(b"\\0" + bytes(v for pixel in line for v in pixel) for line in image)
    with open(path, "wb") as f:
        f.write(b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(image[0]), len(image), 8, 2, 0, 0, 0))
                + chunk(b"sRGB", b"\\0") + chunk(b"IDAT", zlib.compress(body)) + chunk(b"IEND", b""))
    return True
''',
}
# one step left out: the change, and the grey and the red patch it gives. The letters are those of the project.
BROKEN = {
    'A': ('v / neutral[filter_at(x, y)]', 'v', (74, 125, 85), (128, 70, 17)),
    'B': ('round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))', 'round(255 * v)', (46, 46, 46), (115, 8, 5)),
    'C': ('sum(m * v for m, v in zip(row, pixel)) for row in back', 'v for v in pixel', (117, 118, 118), (163, 75, 59)),
    'D': ('(v - black) / (white - black)', 'v / white', (151, 128, 144), (198, 77, 101)),
}


def run(folder, *args):
    return subprocess.run([sys.executable, '-I', *args], cwd=folder, capture_output=True, text=True)


def words(text):
    return re.sub(r'\s+', ' ', text)


def project(page):
    names = ['paper.dng', 'develop.py', 'make_raw.py']
    with tempfile.TemporaryDirectory() as folder:
        for step in page.locator('#images-project details.step').all():
            step.evaluate('d => { d.open = true; }')
        for name in names:
            with page.expect_download() as got:
                page.get_by_role('button', name='Download ' + name).click()
            got.value.save_as(os.path.join(folder, name))
            with open(os.path.join(FILES, name), 'rb') as a, open(os.path.join(folder, name), 'rb') as b:
                check(got.value.suggested_filename == name and a.read() == b.read(), 'the page gives out ' + name)
        text = words(page.locator('#images-project').inner_text())

        with open(os.path.join(folder, 'paper.dng'), 'rb') as f:
            data = f.read()
        check(len(data) == 6590 and hashlib.sha256(data).hexdigest() == HASH and HASH in text, 'paper.dng has 6,590 bytes and the hash of the page')

        # the starter names the next function, one after the other, as the reader writes them
        path = os.path.join(folder, 'develop.py')
        with open(path, encoding='utf-8') as f:
            source = f.read()
        for name, body in SOLUTION.items():
            r = run(folder, 'develop.py', 'paper.dng')
            check('next: write %s()' % name in r.stderr, 'the program asks for %s() next %s' % (name, r.stderr[-200:]))
            if name == 'read_tags':
                shown = words(page.locator('#images-project .cb.term').first.inner_text())
                check(words(r.stdout + r.stderr).strip() in shown, 'the chapter prints what the starter prints')
            source, n = re.subn(r'(def %s\(.*?\):\n)    """TODO: (.*?)"""\n' % name, lambda m: m[1] + '    """%s"""' % m[2] + body, source)
            check(n == 1, 'there is one place to write ' + name)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(source)

        r = run(folder, 'develop.py', 'paper.dng')
        check(r.returncode == 0, 'the finished program runs %s' % r.stderr[-300:])
        for line in re.findall(r'^(?:raw|black level|balance|demosaic|matrix|curve) .*$', r.stdout, re.M):
            check(words(line) in text, 'the chapter prints the line: ' + words(line))
        # pixels as lists are as good as pixels as tuples: show() must print both
        with open(path, encoding='utf-8') as f:
            finished = f.read()
        with open(path, 'w', encoding='utf-8') as f:
            f.write(re.sub(r'(?m)^(\s*)if not isinstance\(value, \(tuple, list\)\):', r'\1value = list(value) if isinstance(value, tuple) else value\n\g<0>', finished, count=1))
        again = run(folder, 'develop.py', 'paper.dng')
        check(again.returncode == 0 and again.stdout == r.stdout, 'a solution that returns lists prints the same %s' % again.stderr[-200:])
        with open(path, 'w', encoding='utf-8') as f:
            f.write(finished)
        patches = {name.strip(): tuple(map(int, value.split(', '))) for name, value in re.findall(r'^  ([a-z][\w ,]*?) +\(([\d, ]+)\)$', r.stdout, re.M)}
        check(len(patches) == 11, 'eleven places are printed %s' % patches)
        for name, value in patches.items():
            check('(%d, %d, %d)' % value in text, 'the chapter has the value of %s: %s' % (name, value))
        reference = Reference(data)
        with open(os.path.join(folder, 'developed.png'), 'rb') as f:
            image = read_png(f.read())
        check(image == [[reference.pixel(x, y) for x in range(64)] for y in range(48)], 'developed.png holds the 3,072 pixels of the second developer')
        inner = [image[y][x] for y in range(33, 47) for x in range(1, 63)]
        mean = [sum(px[i] for px in inner) / len(inner) for i in range(3)]
        check(abs(mean[0] - 253.5) < 0.1 and abs(mean[1] - 153.8) < 0.1 and mean[2] == 0, 'the inner stripes average about (254, 154, 0): %s' % mean)
        check(text.count('about (254, 154, 0)') >= 1, 'and the chapter says so')

        # one step left out
        for letter, (old, new, grey, red) in BROKEN.items():
            check(source.count(old) == 1, 'there is one place for the fault ' + letter)
            with open(os.path.join(folder, 'broken.py'), 'w', encoding='utf-8') as f:
                f.write(source.replace(old, new))
            r = run(folder, 'broken.py', 'paper.dng')
            check('grey          (%d, %d, %d)' % grey in r.stdout and 'red           (%d, %d, %d)' % red in r.stdout, '%s: grey %s, red %s' % (letter, grey, red))
            row = '%s (%d, %d, %d) (%d, %d, %d)' % (letter, *grey, *red)
            check(row in text, '%s: the table of the project has these numbers' % letter)

        # the last step: the recipe makes the same file
        r = run(folder, 'make_raw.py', 'again.dng')
        with open(os.path.join(folder, 'again.dng'), 'rb') as f:
            check(r.returncode == 0 and f.read() == data, 'make_raw.py makes the same file')
        order = page.locator('#images-project').inner_text()
        check(order.index('Download develop.py') < order.index('Download make_raw.py'), 'the recipe comes last')


def read_png(data):
    """The pixels of an 8-bit RGB picture without filters, and a check of its chunks."""
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    at, found, body = 8, [], b''
    while at < len(data):
        size, name = struct.unpack_from('>I4s', data, at)
        part = data[at + 8:at + 8 + size]
        assert struct.unpack_from('>I', data, at + 8 + size)[0] == zlib.crc32(name + part)
        found.append(name)
        if name == b'IHDR':
            width, height, *rest = struct.unpack('>IIBBBBB', part)
        body += part if name == b'IDAT' else b''
        at += 12 + size
    check(found == [b'IHDR', b'sRGB', b'IDAT', b'IEND'] and rest == [8, 2, 0, 0, 0], 'developed.png has the chunks %s' % b' '.join(found).decode())
    raw = zlib.decompress(body)
    rows = [raw[y * (3 * width + 1):(y + 1) * (3 * width + 1)] for y in range(height)]
    assert all(row[0] == 0 for row in rows)
    return [[tuple(row[1 + 3 * x:4 + 3 * x]) for x in range(width)] for row in rows]


def shots(browser):
    for scheme, width in (('light', 1100), ('dark', 1100), ('light', 390)):
        ctx = browser.new_context(viewport={'width': width, 'height': 1100}, color_scheme=scheme, device_scale_factor=2, reduced_motion='reduce')
        page = ctx.new_page()
        page.goto(BASE + 'images')
        page.wait_for_selector('#lab-images-hdr canvas')
        page.wait_for_timeout(500)
        name = 'phone' if width < 600 else scheme
        page.screenshot(path=os.path.join(SHOTS, 'opening-%s.png' % name))
        page.set_viewport_size({'width': width, 'height': 2600})      # a whole lab at once, so that the bar at the top covers nothing
        page.wait_for_timeout(300)
        page.locator('main .art').screenshot(path=os.path.join(SHOTS, 'picture-%s.png' % name)) if page.locator('main .art').count() else None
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
        page.goto(BASE + 'images')
        page.wait_for_timeout(900)
        for ident, widget in LABS.items():
            check(page.locator('#lab-%s[data-w=%s] canvas' % (ident, widget)).count() >= 1, 'lab-%s is on the page' % ident)
        if not bad:
            exercises()
            labs(page)
            keyboard(page)
            fits(page, 'desktop, light')
            project(page)
            for scheme, width in (('dark', 1100), ('light', 390), ('dark', 390)):
                small = browser.new_context(viewport={'width': width, 'height': 844}, color_scheme=scheme, reduced_motion='reduce').new_page()
                small.on('pageerror', lambda e: errors.append(str(e)))
                small.goto(BASE + 'images')
                small.wait_for_selector('#lab-images-hdr canvas')
                small.wait_for_timeout(400)
                fits(small, '%d px, %s' % (width, scheme))
            check(not errors, 'no page errors %s' % errors[:3])
        if SHOTS and not bad:
            shots(browser)
        browser.close()
    print('\n%d problem(s)' % len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
