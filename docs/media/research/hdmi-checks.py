#!/usr/bin/env python3
"""Checks for docs/media/research/hdmi.md. Reads the brief and the repository, writes only to a temporary folder.

For use BEFORE the chapter is built: it demands that the new IDs are unused, so it fails afterwards. It is not a test of the chapter."""
import hashlib, io, re, shutil, struct, subprocess, sys, tempfile
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BRIEF = (HERE / 'hdmi.md').read_text(encoding='utf-8')
sys.path.insert(0, str(ROOT / 'tools'))
import restructure as R  # noqa: E402  the formula of Task 1.4


def check(ok, what):
    if not ok:
        raise SystemExit('FAIL: ' + what)
    print('ok   ' + what)


def has(phrase):
    check(phrase in BRIEF, 'brief says: ' + phrase[:70])


# ------------------------------------------------------------------ drafts: words, code, run output
drafts = dict(re.findall(r'<!-- draft ([\w-]+) -->\n(.*?)<!-- /draft -->', BRIEF, re.S))
NAMES = ['eedid', 'displayid', 'avlink', 'hec', 'displayport', 'dp-aux', 'dp-adapters', 'mistakes']
check(sorted(drafts) == sorted(NAMES), 'all eight drafts found')


def measure(text):
    code = runs = 0
    for head, body in re.findall(r'```([^\n]*)\n(.*?)```', text, re.S):
        if head.endswith(' out'):
            continue
        code += sum(bool(x.strip()) for x in body.splitlines())
        if head.endswith(' run'):
            runs += 1
            want = re.search(re.escape(body) + r'```\n```text out\n(.*?)```', text, re.S)
            got = io.StringIO()
            with redirect_stdout(got):
                exec(body, {})
            shown = want.group(1) if want else None
            check(shown == got.getvalue(), 'run block prints what the brief shows: ' + got.getvalue().split()[0])
    prose = re.sub(r'```.*?```', ' ', text, flags=re.S)
    words = [w for w in prose.split() if not re.fullmatch(r'[|#\-]+|\d+\.|---', w)]
    return len(words), code, runs


m = {n: measure(drafts[n]) for n in NAMES}
for n in NAMES:
    print(f'     {n:12} words {m[n][0]:4}  code lines {m[n][1]}  runs {m[n][2]}')
    check(m[n][0] <= 900, f'{n} is within 900 words')

# ------------------------------------------------------------------ rates
CLOCK = {'4K30': 297, '4K60': 594, '4K120': 1188}          # MHz, as hdmi#timing prints them
RATE = {'RBR': (1.62, 0.8), 'HBR': (2.7, 0.8), 'HBR2': (5.4, 0.8), 'HBR3': (8.1, 0.8),
        'UHBR10': (10, 0.9671), 'UHBR13.5': (13.5, 0.9671), 'UHBR20': (20, 0.9671)}


def carried(name, lanes):
    rate, eff = RATE[name]
    return rate * lanes * eff


def need(mode, bits):
    return CLOCK[mode] * bits * 3 / 1000


for name in RATE:
    value = f'{carried(name, 4):.2f}'
    row = re.search(r'\| %s \| [\d.]+ \| \w+/\w+ \| ([\d.]+) \|' % re.escape(name), BRIEF)
    check(row and row.group(1) == value, f'table: four lanes of {name} carry {value}')
check(f'{carried("UHBR20", 4):.2f}' == '77.37', 'matches VESA maximum payload 77.37')
check(abs(128 / 132 - 0.9697) < 1e-4, '128b/132b alone is 96.97%; the kernel and VESA figure 96.71% includes more')
check([need('4K60', 8), need('4K60', 10), need('4K120', 8), need('4K120', 10)] == [14.256, 17.82, 28.512, 35.64], 'needs at 8 and 10 bits')
check(carried('HBR2', 4) < need('4K60', 10) <= carried('HBR3', 4), '4K60 10-bit: not HBR2, yes HBR3')
check(round(522.614 * 24 / 1000, 3) == 12.543 <= carried('HBR3', 2) < need('4K60', 8), 'two lanes of HBR3: CTA 4K60 no, reduced blanking yes')
check(65535 * 10 / 1000 == 655.35 < CLOCK['4K120'], 'a two-byte 10 kHz field cannot hold 1188 MHz')
check((1188000 - 1) < 2 ** 24, 'three bytes in kHz can hold it')

# ------------------------------------------------------------------ labs: exactly one right choice
q = CLOCK['4K60'] * 36 / 1000
check(q == 21.384, 'lab link: the question needs 21.384')
choices = [('HBR3', 4), ('HBR2', 4), ('HBR3', 2), ('UHBR10', 2)]
check([carried(*c) >= q for c in choices] == [True, False, False, False], 'lab link: one choice carries it')
check(36 not in (24, 30), 'lab link: 12 bits is not a control setting')
check(148.5 <= 165, '1080p60 is within the type 1 limit')

# ------------------------------------------------------------------ exercise
ex = BRIEF[BRIEF.index('**`hdmi-ex-dp-link`**'):BRIEF.index('**`hdmi-ex-dp-aux`**')]
blocks = dict(re.findall(r'```python (\w+)\n(.*?)```', ex, re.S))
for label, src, passes in (('solution', blocks['solution'], True), ('starter', blocks['starter'], False)):
    space = {}
    exec(src, space)
    try:
        exec(blocks['check'], space)
        ok = True
    except AssertionError:
        ok = False
    check(ok is passes, f'exercise {label} {"passes" if passes else "fails"}')


def rejected(src):
    space = {}
    try:
        exec(src, space)
        exec(blocks['check'], space)
    except (AssertionError, KeyError):
        return True
    return False


GOOD = blocks['solution']
FIT = 'rate * lanes * 8 / 10'
PAIRS = """
def dp_link(d):
    return {(0x1E, 4): (8.1, 4), (0x14, 4): (5.4, 4), (0x0A, 2): (2.7, 2), (0x06, 1): (1.62, 1)}[(d[1], d[2] & 0x1F)]

def dp_fits(d, clock, bpp):
    need = clock * bpp / 1000
    return need <= 25.92 and (d[1] == 0x1E or need <= 17.28)
"""
WRONG = {
    'ignores the lane count': GOOD.replace(FIT, 'rate * 4 * 8 / 10'),
    'no 1.62 in the table': GOOD.replace('0x06: 1.62, ', ''),
    'knows only the tested pairs': PAIRS,
    'takes off a quarter, not a fifth': GOOD.replace(FIT, 'rate * lanes * 0.75'),
    'takes off less than a fifth (0.82)': GOOD.replace(FIT, 'rate * lanes * 0.82'),
    'no coding': GOOD.replace(FIT, 'rate * lanes'),
    'no mask': GOOD.replace('dpcd[2] & 0x1F', 'dpcd[2]'),
}
for label, src in WRONG.items():
    check(src != GOOD and rejected(src), 'wrong solution is rejected: ' + label)

# ------------------------------------------------------------------ panel C: constructed bytes
B = bytes.fromhex("00ffffffffffff006b1101000000000001240103803c22780eee91a3544c99260f50542000000101010101010101010101010101010108e80030f2705a80b0588a0058542100001e000000fd0018780fff77000a202020202020000000fc005a58512050414e454c20420a20000000fe00636f6e73747275637465640a2001f1")


def panel_c():
    base = bytearray(B)                                     # the base block of panel B
    base[19] = 4                                            # EDID 1.4
    base[20] = 0xB5                                         # digital, 10 bits per colour, DisplayPort
    i = base.index(b'PANEL B')
    base[i + 6] = ord('C')
    r = base.index(bytes.fromhex('000000fd00'))
    base[r + 4], base[r + 8], base[r + 10] = 0x08, 270 - 255, 0x01   # horizontal maximum 270 kHz, range limits only
    base[126] = 1
    base[127] = (-sum(base[:127])) % 256
    t = bytearray((1188000 - 1).to_bytes(3, 'little')) + bytes([0x84])      # kHz, preferred, 16:9
    for value in (3840 - 1, 560 - 1, (176 - 1) | 0x8000, 88 - 1, 2160 - 1, 90 - 1, (8 - 1) | 0x8000, 10 - 1):
        t += struct.pack('<H', value)
    name = b'ZXQ PANEL C'
    product = bytes(3) + struct.pack('<HIBB', 1, 0, 1, 26) + bytes([len(name)]) + name

    def xy(x, y):
        a, b = round(x * 4096), round(y * 4096)
        return bytes([a & 0xFF, ((b & 0x0F) << 4) | (a >> 8), b >> 4])

    params = struct.pack('<HHHH', 6000, 3400, 3840, 2160) + bytes([0])
    params += xy(0.6396, 0.3300) + xy(0.2998, 0.5996) + xy(0.1503, 0.0595) + xy(0.3125, 0.3291)
    params += struct.pack('<HHH', 0x5CB0, 0x5E40, 0x3800) + bytes([0x12, 0x78])
    features = bytes([0x06, 0x06, 0x00, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00])
    block = bytes([0x20, 0x00, len(product)]) + product
    block += bytes([0x21, 0x00, len(params)]) + params
    block += bytes([0x26, 0x00, len(features)]) + features
    block += bytes([0x22, 0x00, len(t)]) + bytes(t)
    section = bytearray([0x20, len(block), 0x02, 0x00]) + block
    section.append((-sum(section)) % 256)
    ext = bytearray([0x70]) + section
    ext += bytes(127 - len(ext))
    ext.append((-sum(ext)) % 256)
    return bytes(base + ext)


dump = panel_c()
check(len(dump) == 256 and sum(dump[:128]) % 256 == 0 and sum(dump[128:]) % 256 == 0, 'panel C: 256 bytes, both block checksums')
has(hashlib.sha256(dump).hexdigest())
if shutil.which('edid-decode'):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / 'zxq-panel-c.bin'
        f.write_bytes(dump)
        run = subprocess.run(['edid-decode', '--check', str(f)], capture_output=True, text=True)
    check(run.returncode == 0 and 'EDID conformity: PASS' in run.stdout, 'panel C passes edid-decode --check')
    check('Unknown OUI 00-00-00' in run.stdout, 'its one warning is the unknown OUI')
    check('594.000000 MHz' in run.stdout, 'base block prefers 4K60 at 594 MHz')
    picture = drafts['displayid'].split('```ascii\n')[1].split('```')[0]
    for clock in ('594.000', '1188.000'):
        check(clock in picture and clock + '000 MHz' in run.stdout, f'picture clock {clock} MHz is in the decoder output')
    check('Block 1, DisplayID Extension Block' in run.stdout and 'Version: 2.0' in run.stdout, 'block 1 is DisplayID 2.0')
    for vic, clock in ((16, '148.500000'), (97, '594.000000'), (118, '1188.000000')):
        out = subprocess.run(['edid-decode', '--vic', str(vic)], capture_output=True, text=True).stdout
        check(clock in out, f'VIC {vic} clock {clock} MHz')
    for hz, clock in ((60, '522.614000'),):
        out = subprocess.run(['edid-decode', '--cvt', f'w=3840,h=2160,fps={hz},rb=2'], capture_output=True, text=True).stdout
        check(clock in out, f'CVT reduced blanking 4K{hz}: {clock} MHz')
else:
    print('NOT RUN: edid-decode is not installed, so the decoder output was not checked')

# ------------------------------------------------------------------ the chapter: anchors, IDs, time
chapter_src = (ROOT / 'chapters/ch_found_hdmi.py').read_text(encoding='utf-8')
for anchor in ('The display sends EDID on the display data channel.', 'manufacturers use their own names.',
               'DisplayPort is a different link, and a Mac may use it instead of HDMI.', "H3('What panel A actually offers'"):
    check(chapter_src.count(anchor) == 1, 'chapter anchor found once: ' + anchor)
NEW = ['displayid', 'displayport', 'dp-aux', 'dp-adapters', 'lab-hdmi-dp-link', 'hdmidplink', 'hdmi-ex-dp-link', 'hdmi-ex-dp-aux',
       'hdmi-check-dp']
files = [p for d, pats in (('chapters', ['*.py']), ('data', ['*.json', 'base/*.json', 'blocks/*.json']), ('src', ['*.js']), ('test', ['*.py']))
         for pat in pats for p in (ROOT / d).glob(pat)]
for ident in NEW:
    hit = [p.name for p in files if re.search(r"""['"#/]%s['"]""" % re.escape(ident), p.read_text(encoding='utf-8', errors='ignore'))]
    check(not hit, f'new ID is unused: {ident} {hit}')

book = R.load()
chapter = next(c for c in book['chapters'] if c['id'] == 'hdmi')
today = R.minutes(chapter['blocks'])
check(round(today, 1) == 135.5, f'chapter today: {today:.2f} minutes')
P, E = R.PACE, R.EACH


def text_minutes(*names):
    return sum(m[n][0] / P['words'] + m[n][1] / P['code'] + m[n][2] * E['run'] for n in names)


PARTS = [('`edid` sentence', ['eedid'], 0), ('`displayid`', ['displayid'], 0), ('`control` (two paragraphs)', ['avlink', 'hec'], 0),
         ('`displayport`, lab', ['displayport'], E['lab']), ('`dp-aux`', ['dp-aux'], 0), ('`dp-adapters`', ['dp-adapters'], 0),
         ('`mistakes`', ['mistakes'], 0)]
rows = [(label, text_minutes(*names) + extra) for label, names, extra in PARTS]
rows += [('`hdmi-ex-dp-link`', E['py']), ('`hdmi-ex-dp-aux`', E['think']), ('Checkpoint, 6 questions', 6 * E['question'])]
total = today + sum(v for _, v in rows)
for label, names, _ in PARTS:
    words, code, runs = (sum(m[n][k] for n in names) for k in range(3))
    text = (f'{code} lines' if code else '') + (f', {runs} run' if runs else '')
    has(f'| {label} | {words} | {text} |'.replace('|  |', '| |'))
for label, v in rows:
    row = re.search(r'\| %s \|.*\| ([\d.]+) \|\n' % re.escape(label), BRIEF)
    check(row and abs(float(row.group(1)) - v) < 0.051, f'time row {label}: {v:.2f}')
has(f'| **Total** | | | | **{total:.1f}** |')
has(f'(135.5 today plus {total - today:.1f};')

# section 9: what goes beyond the request, and the time without it
streams = drafts['displayport'].strip().split('\n\n')[-1]
check(streams.startswith('Because the link carries packets'), 'the last DisplayPort paragraph is MST, Adaptive-Sync and HDCP')
pictures = sum(len(b.splitlines()) for d in drafts.values() for b in re.findall(r'```ascii\n(.*?)```', d, re.S)) / P['code']
beyond = [('Lab: which lanes carry the mode', E['lab']), ('Python exercise on the same sum', E['py']),
          ('Thinking question on AUX', E['think']), ('Checkpoint, 6 questions', 6 * E['question']),
          ('Sentences on MST, Adaptive-Sync and HDCP', len(streams.split()) / P['words']), ('Text pictures', pictures)]
beyond.append(('All six', sum(v for _, v in beyond)))
for label, v in beyond:
    row = re.search(r'\| %s \| ([\d.]+) \| (\d+) \|' % re.escape(label), BRIEF)
    check(bool(row) and abs(float(row.group(1)) - v) < 0.051 and int(row.group(2)) == R.in_fives(total - v),
          f'cut {label}: {v:.2f} minutes, leaving {R.in_fives(total - v)}')
shown = R.in_fives(total)
has(f'**Estimated minutes:** **{shown}**')
check(shown <= R.LONG, f'{total:.1f} minutes, stated {shown}, within the ceiling of {R.LONG}')
spread = [R.in_fives(total + d) for d in (-0.5, 0, 0.5)]
check(len(set(spread)) == 1, f'the stated time holds half a minute either way, for the edits other briefs own {spread}')
print('ALL CHECKS PASSED')
