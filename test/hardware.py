"""The labs, the exercises and the project of the chapter `hardware`.

Labs: every setting of every lab is visited. The numbers, the words and the shapes of the picture are compared with the ones that this
file works out for itself, from the sums in the chapter. Every control changes the evidence in every setting in which it is enabled.
One choice of each question is right, every wrong one gets its own reply, and no setting prints the right one.
Exercises: the given and other right solutions pass, and typical wrong ones do not.
Project: done from an empty folder with nothing but the files the page offers for download.

usage: python3 test/hardware.py        (needs dist/ served, see test/served.py)
       python3 test/hardware.py --shots DIR     also stores pictures of the opening and of every lab
"""
import copy, itertools, json, math, os, re, subprocess, sys, tempfile
from decimal import ROUND_HALF_UP, Decimal
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'labs/hardware')
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
bad = []


def check(cond, msg, quiet=False):
    if cond and quiet:
        return
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


# ---------------------------------------------------------------------------------------------------------------- the same sums, once more
def num(v, digits=0):
    """Rounded as a browser does it: halves go up, on the decimal value that the number is printed with."""
    return f"{Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP):,}"


def near(text, value, digits, unit):
    """`text` is value with the unit, up to one step in the last place (halves may fall either way)."""
    m = re.fullmatch(r'([\d,]+(?:\.\d+)?) ' + re.escape(unit), text or '')
    return bool(m) and abs(float(m[1].replace(',', '')) - value) <= 0.5000001 * 10 ** -digits and len((m[1].split('.') + [''])[1]) == digits


class Near:
    """Equal to a printed value that lies within half a step of the exact one."""
    def __init__(self, value, digits, unit):
        self.args = value, digits, unit

    def __eq__(self, text):
        return near(text, *self.args)

    def __repr__(self):
        return '%s %s' % (num(*self.args[:2]), self.args[2])


def time(s):
    return Near(s * 1e6, 1, 'µs') if s < 1e-3 else Near(s * 1e3, 1, 'ms') if s < 1 else Near(s, 1, 's') if s < 600 else Near(s / 60, 0, 'minutes')


def short(ms):
    return Near(ms, 2, 'ms') if ms < 1000 else Near(ms / 1000, 2, 's')


def packets(n, word='packet'):
    return f"{n} {word}{'' if n == 1 else 's'}"


LANE = {'3': 8e9 * 128 / 130 / 8e6, '4': 16e9 * 128 / 130 / 8e6, '5': 32e9 * 128 / 130 / 8e6}      # MB/s


def channels(mt, count, place):
    slots = ['A1'] if count == '1' else ['A1', 'A2'] if place == 'same' else ['A1', 'B1']
    used = {s[0] for s in slots}
    peak = int(mt) * 8 * len(used) / 1000
    rows = {'Capacity': f'{16 * len(slots)} GB', 'Channels in use': f'{len(used)} of 2', 'Peak': Near(peak, 1, 'GB/s'), 'Time to read 16 GB at the peak': Near(16 / peak * 1000, 1, 'ms')}
    shapes = {'slot-' + s: str(int(s in slots)) for s in ('A1', 'A2', 'B1', 'B2')} | {'channel-' + c: str(int(c in used)) for c in 'AB'}
    return rows, shapes, ['One module can use' if count == '1' else 'the peak doubles' if len(used) == 2 else 'share channel A'], {'The two sit'} if count == '1' else set()


def ecc(kind, place, count):
    word, n = '10110010', int(count)
    flipped = ''.join('10'[int(b)] if i in (2, 5)[:n] else b for i, b in enumerate(word))
    held = flipped if place == 'chip' else word
    sent = word if kind == 'die' and place == 'chip' and n == 1 else held
    arriving = sent if place == 'chip' else flipped
    faults = sum(a != b for a, b in zip(word, arriving))
    two = lambda s: s[:4] + ' ' + s[4:]
    rows = {'Who checks': {'none': 'nobody', 'die': 'each memory chip, for itself', 'module': 'the processor, with the check bits'}[kind],
            'Written': two(word), 'Held in the chip': two(held), 'Arriving at the processor': two(arriving),
            'Repaired': '1 bit, inside the chip' if sent != held else '1 bit, from the check bits' if kind == 'module' and faults == 1 else 'nothing',
            'In the system’s error log': 'nothing' if kind != 'module' else '1 corrected error' if faults == 1 else '1 error that could not be corrected',
            'The program gets': 'the right bits' if not faults or (kind == 'module' and faults == 1) else 'no data: the word is known to be bad' if kind == 'module' else 'wrong bits, and nobody notices'}
    shapes = {f'bit-{r}-{i}': b for r, bits in enumerate((word, held, sent, arriving)) for i, b in enumerate(bits)}
    return rows, shapes, [], set()


def disk(rpm, seek, order, size):
    wait, rate, total = 60000 / int(rpm) / 2, 125 * int(rpm) / 7200, int(size) * 1e6
    pieces = math.ceil(total / 4096)
    trips, amount = (pieces, 4096) if order == 'random' else (1, total)
    move = amount / rate / 1000
    one = float(seek) + wait + move
    rows = {'Seek': short(float(seek)), 'Average wait, half a turn': short(wait), f"Transfer at {'125' if rpm == '7200' else '93.75'} MB/s": short(move), 'Trips of the arm': f'{trips:,}',
            'Whole job': time(trips * one / 1000), '4 KiB pieces a second': num(pieces / (trips * one) * 1000)}
    return rows, {'seek': float(seek) / one, 'wait': wait / one, 'transfer': move / one}, ['pays for a seek' if order == 'random' else 'paid once'], set()


def link(drive, socket, gen, lanes):
    own, pcie = {'box': 560, 'stick': 560, 'nvme': 7450}[drive], socket == 'm2pcie'
    ceiling = LANE[gen] * int(lanes) if pcie else 600
    fits = (drive == 'box') == (socket == 'port')
    works = (drive, socket) in {('box', 'port'), ('stick', 'm2sata'), ('nvme', 'm2pcie')}
    most = min(own, ceiling) if works else 0
    mb = lambda v: Near(v, 0, 'MB/s')
    rows = {'Does it fit?': 'yes' if fits else 'no', 'Does the computer find it?': 'yes' if works else 'no', 'Ceiling of the drive': mb(own), 'Ceiling of the slot or port': mb(ceiling),
            'Together at most': mb(most) if works else 'nothing', '100 GB take at least': time(100_000 / most) if works else 'not possible'}
    says = 'shapes do not match' if not fits else 'it does not work' if not works else 'The drive itself is the limit' if own <= ceiling else 'The slot is the limit'
    return rows, {'own': own / (4 * LANE['5']), 'link': ceiling / (4 * LANE['5']), 'most': most / (4 * LANE['5']), 'joint': 'found' if works else 'fits' if fits else 'no'}, [says], set() if pcie else {'PCIe generation', 'Lanes'}


def graphics(which, size, work, passes):
    data = int(size) * 1e9
    copy_, inside = data / (16 * LANE['4'] * 1e6), data * int(work) * int(passes) / 1e12
    card = inside / 10
    rows = {'Copy': time(copy_) if which == 'card' else 'none: same memory', 'Arithmetic': time(card if which == 'card' else inside), 'Total': time(copy_ + card if which == 'card' else inside)}
    most = max(inside, copy_ + card)
    return rows, {'copy-inside': 0, 'sums-inside': inside / most, 'copy-card': copy_ / most, 'sums-card': card / most, 'name-card': str(int(which == 'card')), 'name-inside': str(int(which == 'inside'))}, \
        ['The card wins' if copy_ + card < inside else 'The card loses', 'integrated graphics need ' if which == 'card' else 'graphics card needs '], set()


def nic(size, checksum, tso, where, speed):
    frames = -(-int(size) // 1460)
    helps, cuts = checksum == 'on', checksum == 'on' and tso == 'on'
    built = 1 if cuts else frames
    seen = built if where == 'here' else frames
    unfinished = helps and where == 'here'
    nothing = ', nothing to cut' if frames == 1 else ''
    rows = {'The system builds': packets(built), 'Cutting is done by': ('the card' if cuts else 'the system') + nothing, 'Checksums are filled in by': 'the card' if helps else 'the system',
            'On the cable': packets(frames, 'frame') + ' of 1,460 bytes of data', 'Time on the cable': time((int(size) + frames * (20 + 20 + 18 + 20)) * 8 / (float(speed) * 1e9)),
            'The capture shows': f"{packets(seen)} of {int(size) // seen:,} bytes of data, checksum {'not finished' if unfinished else 'finished'}"}
    says = 'really crossed the cable' if where == 'cable' else 'before the card acts' if unfinished else 'agrees with the cable'
    return rows, {'capture': where, 'packet': [('unfinished' if helps else 'finished')] * built, 'frame': ['finished'] * frames}, [says] + ([] if helps else ['needs checksum offload']), set() if helps else {'TCP segmentation offload'}


def usb(port, cable, device):
    rates = {'port': float(port), 'cable': float(cable), 'device': float(device)}
    least = min(rates.values())
    weak = [n for n, v in rates.items() if v == least]
    rows = {'The connection runs at': {0.48: '480 Mb/s', 5: '5 Gb/s', 10: '10 Gb/s'}[least], 'The limit is': 'all three alike' if len(weak) == 3 else 'the ' + ' and the '.join(weak), '10 GB take at least': Near(80 / least, 1, 's')}
    return rows, {n: v / 40 for n, v in rates.items()}, [f'Only a better {weak[0]} would help' if len(weak) == 1 else 'The three match' if len(weak) == 3 else 'Two parts are equally slow'], set()


def power(charger, cable, device, delivery):
    offers = {'15': [(5, 3)], '65': [(5, 3), (9, 3), (15, 3), (20, 3.25)], '140': [(5, 3), (9, 3), (15, 3), (20, 5), (28, 5)], '240': [(5, 3), (9, 3), (15, 3), (20, 5), (28, 5), (36, 5), (48, 5)]}[charger]
    limits, wants = {'3': (3, 20), '5': (5, 20), '240': (5, 48)}, int(device)

    def agree(limit, pd):
        """Most watts, and among equals the lowest voltage."""
        possible = [(min(v * min(a, limit[0]), wants), -v) for v, a in offers if v <= limit[1] and (pd or v == 5)]
        watts, volts = max(possible)
        return watts, -volts
    watts, volts = agree(limits[cable], delivery == 'yes')
    why = 'nothing: the device gets all it wants' if watts == wants else 'no Power Delivery, so it stays at 5 V' if delivery == 'no' and agree(limits[cable], True)[0] > watts else 'the cable' if agree(limits['240'], delivery == 'yes')[0] > watts else 'the charger'
    neat = lambda v: f'{Decimal(num(v, 2)).normalize():f}'
    rows = {'The charger offers': ', '.join(f'{v} V {a} A' for v, a in offers if delivery == 'yes' or v == 5), 'The cable allows': '%d A, up to %d V' % limits[cable], 'The device wants': f'{wants} W', 'Agreed by': 'Power Delivery' if delivery == 'yes' else 'the plain USB-C levels',
            'Contract': f'{volts} V × {neat(watts / volts)} A = {neat(watts)} W', 'What holds it back': why}
    return rows, {'contract': (volts / 50, watts / volts / 5.5), 'offer': [f'{v}×{a}' for v, a in offers], 'beyond': str(limits[cable][1])}, [], set()


def plug(thing, maker, gate):
    ident, says, general, use = {'keyboard': ('aaaa:0001', '03 (keyboard and mouse)', 'the system’s keyboard driver', 'It types.'), 'flash': ('bbbb:0002', '08 (mass storage)', 'the system’s storage driver', 'Its files appear.'),
                                 'webcam': ('cccc:0003', '0E (video) and 01 (audio)', 'the system’s video driver and its audio driver', 'picture and sound'), 'board': ('dddd:0004', 'FF (vendor’s own)', '', 'Its maker’s program'),
                                 'nvme': ('eeee:0005', 'NVMe storage (a PCIe class)', 'the system’s NVMe driver', 'a disk like any other')}[thing]
    inside, exact = thing == 'nvme', maker == 'yes'
    may = inside or gate == 'yes'
    driver = 'the maker’s driver for ' + ident if exact else general
    done = 1 if not may else 5 if driver else 2
    rows = {'Drivers on this computer': 'the system’s own, for common classes' + ('; the maker’s, for ' + ident if exact else ''), 'Detect': 'something is there',
            'Accessory question': 'not asked' if inside else 'allowed' if may else 'refused: it may charge, but it gets no access to your data',
            'Identify': f'vendor and product {ident}, class {says}' if may else 'not reached',
            'Match': 'not reached' if not may else 'vendor and product fit exactly, which beats the class' if exact else 'no exact driver, so the class decides' if driver else 'no driver for this exact device, and class FF has no common driver',
            'Load': 'not reached' if not may else driver or 'nothing to load'}
    shapes = {'step-' + s: 'done' if i < done else 'stopped' if i == done else 'waiting' for i, s in enumerate(('detect', 'identify', 'match', 'load', 'usable'))} | {'gate': 'none' if inside else 'open' if may else 'closed'}
    return rows, shapes, [use if done == 5 else {'keyboard': 'keyboard', 'flash': 'flash drive', 'webcam': 'webcam', 'board': 'board'}[thing] + ' has power and nothing else' if not may else 'missing driver'], {'Accessory question'} if inside else set()


# name: widget, controls in the order of the model's arguments, model, right answer, wrong answers with a piece of their reply
LABS = {
    'hw-channels': ('hwchannels', {'Memory': ('3200', '4800', '6400'), '16 GB modules': ('1', '2'), 'The two sit': ('same', 'each')}, channels,
                    '307.2 GB/s', {'38.4 GB/s': 'one channel of eight', '153.6 GB/s': 'already counts both transfers', '2,457.6 GB/s': 'That is gigabits'}),
    'hw-ecc': ('hwecc', {'Memory': ('none', 'die', 'module'), 'The fault is': ('chip', 'wires'), 'Bits that flip': ('1', '2')}, ecc,
               'Plan to replace the module', {'Nothing, every error was repaired': 'may next fail by two bits', 'Turn ECC off': 'you stop seeing them', 'Reinstall the system': 'points at a part, not software'}),
    'hw-disk': ('hwdisk', {'Turns a minute': ('5400', '7200'), 'Average seek': ('4', '6', '8.5', '10', '12'), 'Read': ('random', 'row'), 'Amount': ('1', '10', '100', '1000')}, disk,
                '11.5 ms', {'14.5 ms': 'the average is half', '9.1 ms': 'does not move the arm faster', '8.5 ms': 'still has to come round'}),
    'hw-link': ('hwlink', {'Drive': ('box', 'stick', 'nvme'), 'Goes into': ('port', 'm2sata', 'm2pcie'), 'PCIe generation': ('3', '4', '5'), 'Lanes': ('1', '2', '4')}, link,
                '1,250 MB/s', {'7,450 MB/s': 'USB is slower', '10,000 MB/s': 'Bits, not bytes', '600 MB/s': 'SATA’s ceiling'}),
    'hw-graphics': ('hwgraphics', {'Processor': ('inside', 'card'), 'Data': ('1', '2', '4', '8'), 'Operations on each byte': ('1', '10', '100', '1000'), 'Passes over the data': ('1', '10')}, graphics,
                    'At about 70', {'At about 18': 'needs more work per byte', 'Still at about 35': 'takes twice as long', 'Never': 'the copy is repaid'}),
    'hw-nic': ('hwnic', {'The program sends': ('1460', '64240'), 'Checksum offload': ('on', 'off'), 'TCP segmentation offload': ('on', 'off'), 'The capture runs': ('here', 'cable'), 'Link': ('0.1', '1', '10')}, nic,
               'The card cuts it up after the capture point', {'The network allows huge frames': 'says 1,500', 'The capture program is broken': 'recorded what the kernel', 'The server ignores the limit': 'Your computer sent this one'}),
    'hw-usb': ('hwusb', {'Port': ('0.48', '5', '10', '40'), 'Cable': ('0.48', '10', '40'), 'Device': ('0.48', '5', '10')}, usb,
               '10 seconds', {'5 seconds': 'slower than port and cable', '1.25 seconds': '200 gigabits', '40 seconds': 'That is 5 Gb/s'}),
    'hw-power': ('hwpower', {'Charger': ('15', '65', '140', '240'), 'Cable': ('3', '5', '240'), 'The device wants': ('5', '30', '96', '180'), 'Power Delivery': ('yes', 'no')}, power,
                 '45 W', {'60 W': 'a voltage this charger lacks', '75 W': 'stops at 3 A', '15 W': 'a higher voltage is on offer'}),
    'hw-plug': ('hwplug', {'Device': ('keyboard', 'flash', 'webcam', 'board', 'nvme'), 'The maker’s driver': ('no', 'yes'), 'Accessory question': ('yes', 'no')}, plug,
                'As a printer', {'As storage, from its shape': 'answers, not shape', 'As a keyboard': 'class 03', 'Not at all: the lie is detected': 'nothing to compare it with'}),
}
# printed nowhere in the lab: the answer itself. "10 seconds" and "As a printer" would be written like this:
ANSWERS = {'hw-usb': '10.0 s', 'hw-plug': 'printer', 'hw-graphics': '70'}

# sets the controls, then reads what a reader sees: the rows of the table, the words, the named shapes, and texts that collide
SET = '''(root, [values, wide]) => {
  const selects = Object.fromEntries([...root.querySelectorAll('.v3-controls select')].map(s => [s.getAttribute('aria-label'), s]));
  for (const [k, v] of Object.entries(values)) { selects[k].value = v; if (selects[k].value !== v) throw Error(k + ' has no ' + v); selects[k].dispatchEvent(new Event('change', { bubbles: true })); }
  const svg = root.querySelector('svg.hardware-picture'), frame = svg.getBoundingClientRect(), shapes = {}, drawn = {}, hit = [];
  for (const e of svg.querySelectorAll('[data-n]')) {
    const b = e.getBBox(), n = e.dataset.n, points = (e.getAttribute('points') || '').split(' ').filter(Boolean).map(q => q.split(',').map(Number));
    (shapes[n] = shapes[n] || []).push(e.dataset.v);
    (drawn[n] = drawn[n] || []).push({ x: b.x, y: b.y, w: b.width, t: b.height, fill: e.style.fill, stroke: e.style.stroke, dash: e.getAttribute('stroke-dasharray'), alpha: e.getAttribute('opacity'), points, weight: +e.getAttribute('stroke-width') });
  }
  const texts = [...svg.querySelectorAll('text')].map(t => [t.textContent, t.getBoundingClientRect()]);
  texts.forEach(([t, r], i) => {
    if (r.left < frame.left || r.right > frame.right || r.top < frame.top || r.bottom > frame.bottom) hit.push(t + ' leaves the frame');
    for (const [u, q] of texts.slice(0, i)) if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) hit.push(t + ' lies on ' + u);
  });
  const out = root.querySelector('.v3-results');
  return {
    rows: Object.fromEntries([...out.querySelectorAll('tbody tr')].map(r => [...r.children].map(c => c.textContent))),
    words: [...out.querySelectorAll('p')].map(q => q.textContent).join(' '), text: out.innerText, picture: svg.innerHTML, name: svg.getAttribute('aria-label'),
    off: Object.entries(selects).filter(([, s]) => s.disabled).map(([k]) => k), shapes, drawn, hit, width: svg.clientWidth,
    written: [...svg.querySelectorAll('text')].map(t => { const b = t.getBBox(); return [t.textContent, b.x + b.width / 2, b.y + b.height / 2, t.style.fill]; }),
    legend: Object.fromEntries([...root.querySelectorAll('.vz-legend li')].map(q => [q.textContent, q.querySelector('i').style.getPropertyValue('--k')])),
  };
}'''


def lab(page, ident):
    return page.locator('#lab-' + ident)


def geometry(ident, got, shapes, width):
    """What is drawn, against the model. Returns a list of complaints."""
    out, drawn = [], got['drawn']
    if ident in ('hw-channels', 'hw-ecc', 'hw-plug'):
        for n, v in shapes.items():
            d, s = got['shapes'].get(n), drawn.get(n, [{}])[0]
            if d != [v]:
                out.append(f'{n}: {d} instead of {v}')
            elif n[:4] in ('slot', 'chan') and (s['dash'] is None) != (v == '1'):
                out.append(f'{n}: drawn as if {"empty" if v == "1" else "in use"}')
            elif n.startswith('step') and s['fill'] != {'done': 'var(--ok)', 'stopped': 'var(--bad)', 'waiting': 'var(--code-bg)'}[v]:
                out.append(f'{n}: {s["fill"]} for {v}')
            elif n.startswith('bit') and (s['fill'] == 'var(--bad)') != (v != '10110010'[int(n[-1])]):
                out.append(f'{n}: colour {s["fill"]} for {v}')
        return out
    if ident == 'hw-nic':
        for n in ('packet', 'frame'):
            if got['shapes'].get(n) != shapes[n]:
                out.append(f'{n}: {len(got["shapes"].get(n, []))} drawn instead of {len(shapes[n])}, or in the wrong state')
            if {s['fill'] for s in drawn[n]} != {'var(--v3-third)' if shapes[n][0] == 'unfinished' else 'var(--v3-accent)'}:
                out.append(f'{n}: wrong colour')
        span = lambda n: max(s['x'] + s['w'] for s in drawn[n]) - min(s['x'] for s in drawn[n])
        if abs(span('packet') - span('frame')) > 4:
            out.append('packets and frames do not cover the same data')
        inside = drawn['capture'][0]['y'] < drawn['packet' if shapes['capture'] == 'here' else 'frame'][0]['y'] < drawn['capture'][0]['y'] + drawn['capture'][0]['t']
        return out + ([] if got['shapes']['capture'] == [shapes['capture']] and inside else ['the capture is drawn in the wrong place'])
    if ident == 'hw-power':
        s, full = drawn['contract'][0], (width - 60, 160)
        if abs(s['w'] / full[0] - shapes['contract'][0]) > 0.01 or abs(s['t'] / full[1] - shapes['contract'][1]) > 0.01:
            out.append(f'contract drawn as {s["w"] / full[0] * 50:.1f} V × {s["t"] / full[1] * 5.5:.2f} A')
        if got['shapes']['offer'] != shapes['offer'] or got['shapes']['beyond'] != [shapes['beyond']]:
            out.append(f'offers {got["shapes"]["offer"]}')
        return out
    for n, share in shapes.items():
        if isinstance(share, str):
            if got['shapes'].get(n) != [share]:
                out.append(f'{n}: {got["shapes"].get(n)} instead of {share}')
        elif abs(drawn[n][0]['w'] - share * (width - 24)) > 0.6:
            out.append(f'{n}: a bar of {drawn[n][0]["w"]:.1f} px instead of {share * (width - 24):.1f}')
    if ident == 'hw-disk' and abs(drawn['track'][0]['w'] / 2 - (66 - (float(got['shapes']['track'][0]) - 4) * 5)) > 0.6:
        out.append('the arm is over the wrong track')
    if ident == 'hw-usb':
        least = min(shapes.values())
        for n, v in shapes.items():
            if (drawn[n][0]['fill'] == 'var(--warn)') != (v == least):
                out.append(f'{n}: marked wrongly')
    return out


LEGEND = {
    'hw-channels': {'a slot with a module': 'accent', 'a channel that carries data': 'alt'},
    'hw-ecc': {'a bit as it was written': 'accent', 'a flipped bit': 'bad', 'the check bits of an ECC module': 'alt'},
    'hw-disk': {'seek: the arm moves': 'accent', 'wait: half a turn': 'alt', 'transfer: the sectors pass': 'third'},
    'hw-link': {},
    'hw-graphics': {'copying over the slot': 'alt', 'arithmetic': 'accent'},
    'hw-nic': {'checksum finished': 'accent', 'checksum not finished yet': 'third', 'the capture looks here': 'alt'},
    'hw-usb': {'the slowest part, which sets the speed': 'warn', 'a part that could do as much or more': 'accent'},
    'hw-power': {'an offer of the charger': 'alt', 'more than the cable is rated for': 'dim', 'the contract: its area is the power': 'accent'},
    'hw-plug': {'reached': 'ok', 'it stops here': 'bad', 'power': 'alt'},
}


def ink(name):
    return f"var(--{'v3-' if name in ('accent', 'alt', 'third') else ''}{name})"


def pictured(ident, setting, got, shapes):
    """The picture as a reader sees it: the words beside the right shapes, and every shape in its place and colour. The table (`rows`) has
    been compared with the model before, so the picture may be compared with the table."""
    out, width, rows, says = [], got['width'], got['rows'], got['name']
    d = {n: list(parts) for n, parts in got['drawn'].items()}

    def want(fine, words):
        if not fine:
            out.append('picture: ' + words)

    def one(n):
        want(len(d.get(n, [])) == 1, f'{len(d.get(n, []))} times {n}')
        return d[n][0]

    def close(a, b):
        return abs(a - b) <= 1

    def within(s):                                        # the words inside a shape, from the top down
        return [t for t, x, y, _ in sorted(got['written'], key=lambda q: q[2]) if s['x'] <= x <= s['x'] + s['w'] and s['y'] <= y <= s['y'] + s['t']]

    def above(s):                                         # the words in the line over a bar, from left to right
        return [t for t, x, y, _ in sorted(got['written'], key=lambda q: q[1]) if s['y'] - 20 <= y < s['y']]
    want(got['legend'] == {k: ink(v) for k, v in LEGEND[ident].items()}, f'the legend is {got["legend"]}')
    if ident == 'hw-channels':
        for c in 'AB':
            path, near_, far = one('channel-' + c), one(f'slot-{c}1'), one(f'slot-{c}2')
            on = shapes['channel-' + c] == '1'
            for s, name in ((near_, c + '1'), (far, c + '2')):
                want(within(s) == ['slot ' + name, '16 GB' if shapes['slot-' + name] == '1' else 'empty'], f'in slot {name} stands {within(s)}')
            want(close(path['x'] + path['w'], near_['x']) and near_['y'] < path['y'] < near_['y'] + near_['t'], f'channel {c} does not end at its slots')
            want(path['stroke'] == ink('alt' if on else 'dim') and (path['weight'] > 4) == on, f'channel {c} looks wrong')
            want(any(t.endswith(c) and near_['y'] - 10 < y < path['y'] for t, _, y, _ in got['written']), f'channel {c} has no name')
        want('sit in A1 and ' in says if setting[1] == '2' else 'One module sits in A1' in says, says)
        want('Both channels are' in says if rows['Channels in use'][0] == '2' else 'Only channel A is' in says, says)
    if ident == 'hw-ecc':
        for r, name in enumerate(('written', 'in the chip', 'sent', 'arriving')):
            cells = [one(f'bit-{r}-{i}') for i in range(8)]
            want([within(s) for s in cells] == [[shapes[f'bit-{r}-{i}']] for i in range(8)], f'the digits of row {r}')
            want([t for t, x, y, _ in got['written'] if x < cells[0]['x'] and cells[0]['y'] < y < cells[0]['y'] + 26] == [name], f'row {r} is not called {name}')
            want([len(within(s)) for s in d.get(f'check-{r}', [])] == [1] * (setting[0] == 'module'), 'the check bits belong to the ECC module only')
            bits = ''.join(shapes[f'bit-{r}-{i}'] for i in range(8))
            want(f'{name}: {bits[:4]} {bits[4:]}' in says, f'{name} in words: {says}')
        want(says.endswith(f"The program gets {rows['The program gets']}."), says)
    if ident == 'hw-disk':
        at = 12
        for n, colour in (('seek', 'accent'), ('wait', 'alt'), ('transfer', 'third')):
            want(close(one(n)['x'], at) and one(n)['fill'] == ink(colour), f'{n} is in the wrong place or colour')
            at += one(n)['w']
        whole = short(float(setting[1]) / shapes['seek'])
        said = above(one('seek'))
        want(len(said) == 2 and said[0] == (f"one of {rows['Trips of the arm']} trips" if setting[2] == 'random' else 'the only trip') and whole == said[1], f'over the bar stands {said}')
        track, sector, (pivot, tip) = one('track'), one('sector'), one('arm')['points']
        middle = [track['x'] + track['w'] / 2, track['y'] + track['t'] / 2]
        want(all(close(math.dist(q, middle), track['w'] / 2) for q in [tip, *sector['points']]), 'arm and sectors are not on the track')
        want(close(one('head')['x'] + one('head')['w'] / 2, tip[0]), 'the head is not at the end of the arm')
        want((max(sector['w'], sector['t']) < 20) == (setting[2] == 'random'), 'the sectors do not suit the kind of reading')
        want(('one small sector' in says) == (setting[2] == 'random'), says)
        times = [v for k, v in rows.items() if k == 'Seek' or k.startswith(('Average wait', 'Transfer at'))]
        want('takes {}, waiting {} and the transfer {}.'.format(*times) in says, says)
    if ident == 'hw-link':
        state = shapes['joint']
        want(one('joint')['stroke'] == ink({'found': 'ok', 'fits': 'warn', 'no': 'bad'}[state]) and (one('joint')['dash'] is None) == (state == 'found') and ('cross' in d) == (state != 'found'), 'the joint looks wrong')
        want([t for t, x, y, _ in sorted(got['written'], key=lambda q: q[1]) if y < 56] == [{'box': '2.5-inch'}.get(setting[0], 'M.2 stick'), {'port': 'SATA port', 'm2sata': 'slot: SATA', 'm2pcie': 'slot: PCIe'}[setting[1]]], 'the two parts have the wrong names')
        for n, name, row in (('own', 'the drive alone', 'Ceiling of the drive'), ('link', 'the slot or port', 'Ceiling of the slot or port'), ('most', 'together', 'Together at most')):
            want(close(one(n)['x'], 12) and above(one(n)) == [name, rows[row]], f'over {n} stands {above(one(n))}')
        want(f"reach {rows['Ceiling of the drive']} and the slot or port {rows['Ceiling of the slot or port']}" in says, says)
        want({'found': f"Together they reach {rows['Together at most']}", 'fits': 'fits, but', 'no': 'does not fit'}[state] in says, says)
    if ident == 'hw-graphics':
        data = int(setting[1]) * 1e9
        inside = data * int(setting[2]) * int(setting[3]) / 1e12
        for n, name, copy_, sums in (('inside', 'integrated graphics', 0, inside), ('card', 'graphics card', data / (16 * LANE['4'] * 1e6), inside / 10)):
            first, second = one('copy-' + n), one('sums-' + n)
            want(close(first['x'], 12) and close(second['x'], 12 + first['w']) and first['fill'] == ink('alt') and second['fill'] == ink('accent'), f'the bar of the {name}')
            said = above(first)
            want(len(said) == 2 and said[0] == name + (', chosen' if setting[0] == n else '') and time(copy_ + sums) == said[1], f'over the {name} stands {said}')
            want(f'need{"" if n == "inside" else "s"} {said[-1]}, ' in says, says)
    if ident == 'hw-nic':
        frames, built = rows['On the cable'].split(' of ')[0], rows['The system builds']
        for n, words in (('packet', 'the system hands over: ' + built), ('frame', 'on the cable: ' + frames)):
            want(above(d[n][0]) == [words], f'over the {n}s stands {above(d[n][0])}')
            starts = [s['x'] for s in d[n]]
            want(close(starts[0], 12) and all(a + s['w'] < b for a, s, b in zip(starts, d[n], starts[1:])), f'the {n}s lie on one another')
        words = one('card')
        words = next((t for t, x, y, _ in got['written'] if words['y'] <= y <= words['y'] + words['t']), '')
        want(('cuts' in words) == (rows['Cutting is done by'] == 'the card') and ('fills in' in words) == (rows['Checksums are filled in by'] == 'the card'), f'the card says: {words}')
        want(f'hands {built} to the network card' in says and f'{frames} cross' in says and ('before the card' if setting[3] == 'here' else 'at the cable') in says, says)
        want(('not finished' in says) == (setting[1] == 'on'), says)
    if ident == 'hw-usb':
        for n, value in zip(('port', 'cable', 'device'), setting):
            rate = {'0.48': '480 Mb/s', '5': '5 Gb/s', '10': '10 Gb/s', '40': '40 Gb/s'}[value]
            slow = shapes[n] == min(shapes.values())
            want(close(one(n)['x'], 12) and above(one(n)) == [f'the {n}' + (': slowest' if slow else ''), rate], f'over the {n} stands {above(one(n))}')
            want(f'The {n} manages {rate}' in says and (n in says.split('Slowest')[1]) == slow, says)
    if ident == 'hw-power':
        x, y = lambda v: 44 + (width - 60) * v / 50, lambda a: 178 - 160 * a / 5.5
        area, limit = one('contract'), {'3': (3, 20), '5': (5, 20), '240': (5, 48)}[setting[1]]
        want(close(area['x'], 44) and close(area['y'] + area['t'], 178) and area['fill'] == ink('accent'), 'the contract does not stand in the corner')
        for s, offer in zip(d['offer'], shapes['offer']):
            v, a = map(float, offer.split('×'))
            want(close(s['x'] + s['w'] / 2, x(v)) and close(s['y'] + s['t'] / 2, y(a)), f'the offer {offer} is drawn in the wrong place')
            want(s['fill'] == ink('alt' if setting[3] == 'yes' or v == 5 else 'dim'), f'the offer {offer} has the wrong colour')
            want(any(t in (f'{v:g}', f'{v:g} V') and close(tx, x(v)) for t, tx, ty, _ in got['written'] if ty > 178), f'no {v:g} V under its offer')
        want(all(any(t == f'{a} A' and abs(ty - y(a)) < 4 for t, _, ty, _ in got['written']) for a in range(6)), 'the scale of the amps')
        beyond = one('beyond')
        want(close(beyond['x'], x(limit[1]) + 3) and close(beyond['x'] + beyond['w'], width - 16) and beyond['y'] < y(5) and beyond['y'] + beyond['t'] > 177, 'the grey area beyond the volts of the cable')
        want(('above' in d) == (limit[0] == 3) and all(close(s['x'], 44) and close(s['y'] + s['t'], y(3) - 3) and close(s['x'] + s['w'], beyond['x']) for s in d.get('above', [])), 'the grey area above the amps of the cable')
        volts, amps = re.match(r'(\S+) V × (\S+) A', rows['Contract']).groups()
        want(f'the contract, {volts} volts times {amps} amps' in says and f'The cable allows {limit[0]} amps, up to {limit[1]} volts.' in says, says)
    if ident == 'hw-plug':
        for n in ('detect', 'identify', 'match', 'load', 'usable'):
            want(within(one('step-' + n)) == [n], f'in the box of {n} stands {within(one("step-" + n))}')
            if n != 'detect':
                want(one('arrow-' + n)['stroke'] == ink('ok' if shapes['step-' + n] == 'done' else 'dim') and close(one('arrow-' + n)['x'] + one('arrow-' + n)['w'], one('step-' + n)['x']), f'the line to {n}')
        gate = next(q for q in got['written'] if q[0].startswith('gate'))
        want(gate[0] == {'none': 'gate: not asked, it is inside the case', 'open': 'gate: may it connect? yes', 'closed': 'gate: may it connect? no'}[shapes['gate']] and gate[3] == ink('bad' if shapes['gate'] == 'closed' else 'fg'), f'the gate says: {gate}')
        want(close(one('power')['x'], 12) and close(one('power')['w'], width - 24), 'the line of the power')
        stopped = next((n for n in ('detect', 'identify', 'match', 'load', 'usable') if shapes['step-' + n] == 'stopped'), '')
        want(f'stops before "{stopped}"' in says if stopped else 'All are reached.' in says, says)
        want({'none': 'no accessory question', 'open': 'answered with yes', 'closed': 'answered with no'}[shapes['gate']] in says, says)
    return out


def labs(page, name):
    for ident, (widget, controls, model, right, wrong) in LABS.items():
        box, faults, states = lab(page, ident), [], {}
        for setting in itertools.product(*controls.values()):
            values = dict(zip(controls, setting))
            got = box.evaluate(SET, [values, 0])
            rows, shapes, says, off = model(*setting)
            for k in rows.keys() | got['rows'].keys():
                if not rows.get(k) == got['rows'].get(k):
                    faults.append(f'{setting} {k}: {got["rows"].get(k)!r} instead of {rows.get(k)!r}')
            faults += [f'{setting}: no word of "{s}" in "{got["words"]}"' for s in says if s not in got['words']]
            faults += [f'{setting}: disabled are {got["off"]}'] if set(got['off']) != off else []
            faults += [f'{setting}: {f}' for f in geometry(ident, got, shapes, got['width']) + pictured(ident, setting, got, shapes) + got['hit']]
            faults += [f'{setting}: {w}' for w in re.findall(r'NaN|undefined|Infinity|\b1 (?:frames|packets)\b|-0\b|(?<![\d.,])0\.0 \w+', got['text'] + got['name'])]
            answer = ANSWERS.get(ident, right)
            faults += [f'{setting}: the evidence prints the answer {answer}'] if re.search(r'(?<![\d.,])%s(?![\d.,])' % re.escape(answer), got['text']) else []
            states[setting] = (got['text'], got['picture'], off)
        for setting, (text, drawing, off) in states.items():
            for i, (control, options) in enumerate(controls.items()):
                for other in options:
                    twin = setting[:i] + (other,) + setting[i + 1:]
                    if other != setting[i] and control not in off and states[twin][:2] == (text, drawing):
                        faults.append(f'{setting}: {control} to {other} changes nothing')
        check(not faults, f'{name}: lab-{ident} agrees with the model in all {len(states)} settings' + (f'; {len(faults)} fault(s): {faults[:4]}' if faults else ''))


def questions(page):
    for ident, (widget, controls, model, right, wrong) in LABS.items():
        box = lab(page, ident)
        group, said = box.get_by_role('group'), box.locator('.hardware-said')
        button = group.get_by_role('button', name='Check')
        button.click()
        check('Choose' in said.inner_text(), f'{ident}: nothing chosen is not an answer', quiet=True)
        labels = [t.strip() for t in group.locator('label').all_inner_texts()]
        check(sorted(labels) == sorted([right, *wrong]), f'{ident} offers {labels}', quiet=True)
        replies = set()
        for label, reply in [*wrong.items(), (right, 'Right.')]:
            group.get_by_label(label, exact=True).check()
            check(said.inner_text() == '', f'{ident}: a new choice clears the old reply', quiet=True)
            button.click()
            text = said.inner_text()
            replies.add(text)
            check(reply in text and text.startswith('Right.') == (label == right), f'{ident}: "{label}" is answered with: {text}', quiet=True)
        check(len(replies) == 4, f'{ident}: one right answer, and a reply of its own for every wrong one')
    first = [lab(page, i).locator('.hardware-ask label').first.inner_text().strip() == LABS[i][3] for i in LABS]
    check(sum(first) <= 2, 'the right choice is not simply the first (%d of 9)' % sum(first))


def keyboard(page):
    for ident in LABS:
        box = lab(page, ident)
        select = box.locator('.v3-controls select').first
        seen = lambda: box.locator('.v3-results').inner_text() + box.locator('svg.hardware-picture').get_attribute('aria-label')
        before = seen()
        select.focus()
        page.keyboard.press('ArrowDown' if select.evaluate('s => s.selectedIndex') == 0 else 'ArrowUp')
        page.wait_for_timeout(40)
        check(seen() != before, ident + ': an arrow key moves the first control', quiet=True)
        radio = box.locator('.hardware-ask input')
        radio.first.focus()
        page.keyboard.press('ArrowDown')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        check(radio.nth(1).is_checked() and len(box.locator('.hardware-said').inner_text()) > 10, ident + ': arrow keys, Tab and Enter answer the question')


def fits(page, name):
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), name + ': the page does not scroll sideways')
    for ident in LABS:
        box = lab(page, ident)
        wide = box.evaluate("b => [...b.querySelectorAll('*')].filter(e => !e.ownerSVGElement && e.getBoundingClientRect().right > b.getBoundingClientRect().right + 1).map(e => e.tagName + '.' + e.className)")
        check(not wide, f'{name}: {ident} stays inside its frame {wide[:3]}', quiet=True)
        crossed = box.evaluate("b => { const f = b.querySelector('fieldset').getBoundingClientRect(), l = b.querySelector('legend').getBoundingClientRect(); return l.top < f.top + 4; }")
        check(not crossed, f'{name}: the question of {ident} does not lie across its frame', quiet=True)
        check(box.evaluate('b => b.getAnimations({ subtree: true }).length') == 0, f'{name}: nothing in {ident} moves by itself', quiet=True)
        label = box.locator('svg.hardware-picture').get_attribute('aria-label')
        check(len(label) > 60, f'{name}: the picture of {ident} is described in words: {label}', quiet=True)


# ---------------------------------------------------------------------------------------------------------------- the exercises
ACCESS = 'def access_ms(seek_ms, rpm, size_bytes, mb_per_s):\n    '
RIGHT = {
    'hw-ex-access': [
        ACCESS + 'return round(seek_ms + 30000 / rpm + size_bytes / mb_per_s / 1000, 2)',
        ACCESS + 'turn = 60 / rpm\n    seconds = seek_ms / 1e3 + turn / 2 + size_bytes / (mb_per_s * 10 ** 6)\n    return float(f"{seconds * 1000:.2f}")',
        'access_ms = lambda s, r, b, m: round(s + 0.5 * (60_000 / r) + (b / 1e6) / m * 1000, 2)'],
    'hw-ex-driver': [
        'def choose(device, drivers):\n    best = None\n    for d in drivers:\n        if d.get("vendor") == device["vendor"] and d.get("product") == device["product"]:\n            return d["name"]\n        if best is None and d.get("class") == device["class"]:\n            best = d["name"]\n    return best',
        'def choose(device, drivers):\n    fits = lambda d, *keys: all(k in d and d[k] == device[k] for k in keys)\n    exact = [d["name"] for d in drivers if fits(d, "vendor", "product")]\n    general = [d["name"] for d in drivers if fits(d, "class")]\n    return (exact + general + [None])[0]',
        'def choose(device, drivers):\n    def score(d):\n        if "class" in d:\n            return 1 if d["class"] == device["class"] else 0\n        return 2 if (d["vendor"], d["product"]) == (device["vendor"], device["product"]) else 0\n    best = max(drivers, key=score, default=None)\n    return best["name"] if best and score(best) else None'],
}
WRONG = {
    'hw-ex-access': {
        'always 12.7': ACCESS + 'return 12.7',
        'a whole turn': ACCESS + 'return round(seek_ms + 60000 / rpm + size_bytes / mb_per_s / 1000, 2)',
        'no transfer': ACCESS + 'return round(seek_ms + 30000 / rpm, 2)',
        'no seek': ACCESS + 'return round(8.5 + 30000 / rpm + size_bytes / mb_per_s / 1000, 2)',
        'always 7,200 turns': ACCESS + 'return round(seek_ms + 30000 / 7200 + size_bytes / mb_per_s / 1000, 2)',
        'always 4,096 bytes': ACCESS + 'return round(seek_ms + 30000 / rpm + 4096 / mb_per_s / 1000, 2)',
        'always 125 MB/s': ACCESS + 'return round(seek_ms + 30000 / rpm + size_bytes / 125 / 1000, 2)',
        'a megabyte of 2 ** 20': ACCESS + 'return round(seek_ms + 30000 / rpm + size_bytes / (mb_per_s * 2 ** 20) * 1000, 2)',
        'megabits': ACCESS + 'return round(seek_ms + 30000 / rpm + size_bytes * 8 / mb_per_s / 1000, 2)',
        'one place': ACCESS + 'return round(seek_ms + 30000 / rpm + size_bytes / mb_per_s / 1000, 1)',
        'whole milliseconds of transfer': ACCESS + 'return round(seek_ms + 30000 / rpm + size_bytes // (mb_per_s * 1000), 0)',
        'rounds up': 'import math\n' + ACCESS + 'return math.ceil((seek_ms + 30000 / rpm + size_bytes / mb_per_s / 1000) * 100) / 100',
        'rounds each part': ACCESS + 'return round(round(seek_ms, 2) + round(30000 / rpm, 2) + round(size_bytes / mb_per_s / 1000, 2), 2)',
        'prints only': ACCESS + 'print(round(seek_ms + 30000 / rpm + size_bytes / mb_per_s / 1000, 2))',
    },
    'hw-ex-driver': {
        'first match': 'def choose(v, ds):\n    for d in ds:\n        if d.get("class") == v["class"] or (d.get("vendor") == v["vendor"] and d.get("product") == v["product"]):\n            return d["name"]',
        'last match': 'def choose(v, ds):\n    r = None\n    for d in ds:\n        if d.get("class") == v["class"] or (d.get("vendor") == v["vendor"] and d.get("product") == v["product"]):\n            r = d["name"]\n    return r',
        'class only': 'def choose(v, ds):\n    return next((d["name"] for d in ds if d.get("class") == v["class"]), None)',
        'exact only': 'def choose(v, ds):\n    return next((d["name"] for d in ds if d.get("vendor") == v["vendor"] and d.get("product") == v["product"]), None)',
        'vendor alone': 'def choose(v, ds):\n    return next((d["name"] for d in ds if d.get("vendor") == v["vendor"]), None) or next((d["name"] for d in ds if d.get("class") == v["class"]), None)',
        'product alone': 'def choose(v, ds):\n    return next((d["name"] for d in ds if d.get("product") == v["product"]), None) or next((d["name"] for d in ds if d.get("class") == v["class"]), None)',
        'numbers in any order': 'def choose(v, ds):\n    return next((d["name"] for d in ds if {d.get("vendor"), d.get("product")} == {v["vendor"], v["product"]}), None) or next((d["name"] for d in ds if d.get("class") == v["class"]), None)',
        'returns the driver': 'def choose(v, ds):\n    return next((d for d in ds if d.get("vendor") == v["vendor"] and d.get("product") == v["product"]), None) or next((d for d in ds if d.get("class") == v["class"]), None)',
        'names from the example': 'def choose(v, ds):\n    if v["vendor"] == 1 and v["product"] == 2: return "maker"\n    return "any-keyboard" if v["class"] == 3 and ds else None',
        'never None': 'def choose(v, ds):\n    e = [d["name"] for d in ds if d.get("vendor") == v["vendor"] and d.get("product") == v["product"]]\n    c = [d["name"] for d in ds if d.get("class") == v["class"]]\n    return (e + c + ["none"])[0]',
        'stops one driver too early': 'def choose(v, ds):\n    e = [d["name"] for d in ds[:-1] if d.get("vendor") == v["vendor"] and d.get("product") == v["product"]]\n    c = [d["name"] for d in ds[:-1] if d.get("class") == v["class"]]\n    return (e + c + [None])[0]',
        'starts one driver too late': 'def choose(v, ds):\n    e = [d["name"] for d in ds[1:] if d.get("vendor") == v["vendor"] and d.get("product") == v["product"]]\n    c = [d["name"] for d in ds[1:] if d.get("class") == v["class"]]\n    return (e + c + [None])[0]',
    },
}


def passes(code, test):
    space = {}
    try:
        exec(code, space)
        exec(test, space)
        return True
    except Exception:
        return False


def exercises(blocks):
    seen = {b['id']: b for b in blocks if b['t'] == 'exercise'}
    for ident in RIGHT:
        x = seen[ident]
        check(passes(x['solution'], x['check']) and not passes(x['starter'], x['check']), ident + ': the given solution passes and the starter does not')
        for i, code in enumerate(RIGHT[ident]):
            check(passes(code, x['check']), f'{ident}: another right solution passes ({i + 1})')
        slipped = [name for name, code in WRONG[ident].items() if passes(code, x['check'])]
        check(not slipped, f'{ident}: {len(WRONG[ident])} wrong solutions are rejected {slipped}')


# ---------------------------------------------------------------------------------------------------------------- the project
READER = '''
import json
pc = json.load(open("practice-pc.json"))
mem, drive, ext = pc["memory"], pc["drive"], pc["external_drive"]
channel = mem["mt_s"] * 8 / 1000
print("memory: %.1f of %.1f GB/s" % (channel * len(set(mem["module_channels"])), channel * mem["board_channels"]))
print("drive: %.0f of %d MB/s" % (min(984.6 * drive["slot_lanes"], drive["rated_mb_s"]), drive["rated_mb_s"]))
def seconds(port):
    return ext["job_gb"] * 8 / min(port, ext["rated_gbit_s"])
print("external drive: %d GB in %.0f s here, %.0f s at %s Gb/s" % (ext["job_gb"], seconds(ext["port_gbit_s"]), seconds(ext["other_port_gbit_s"]), ext["other_port_gbit_s"]))
g = pc["graphics_memory_gb"]
print("graphics memory: " + ("not shown" if g is None else str(g)))
'''


def project(page, blocks):
    for step in page.locator('#hw-project details.step').all():
        step.evaluate('d => { d.open = true; }')
    whole = next(b for b in blocks if b['t'] == 'project')
    printed = next(b['code'] for b in whole['blocks'] if b['t'] == 'code' and b['lang'] == 'text')
    given = next(b['code'] for b in whole['blocks'] if b['t'] == 'code' and b['lang'] == 'python')
    titles = [b['text'] for b in whole['blocks'] if b['t'] == 'h']
    check(titles[-1] == 'Compare' and given not in json.dumps(whole['blocks'][:-6]), 'the answers stand in the last step')
    with tempfile.TemporaryDirectory() as folder:
        for name in ('practice-pc.json', 'inventory-template.json'):
            with page.expect_download() as got:
                page.get_by_role('button', name='Download ' + name).click()
            got.value.save_as(os.path.join(folder, name))
            with open(os.path.join(FILES, name), 'rb') as a, open(os.path.join(folder, name), 'rb') as b:
                check(got.value.suggested_filename == name and a.read() == b.read(), 'the page gives out ' + name)

        def run(code):
            with open(os.path.join(folder, 'inventory.py'), 'w', encoding='utf-8') as f:
                f.write(code)
            r = subprocess.run([sys.executable, '-I', 'inventory.py'], cwd=folder, capture_output=True, text=True)
            return r.stdout.strip() if r.returncode == 0 else r.stderr
        for who, code in (('a reader', READER), ('the last step', given)):
            check(run(code) == printed.strip(), f'the program of {who} prints the four lines of the page ({run(code)[-200:]})')
        path = os.path.join(folder, 'practice-pc.json')
        with open(path, encoding='utf-8') as f:
            pc = json.load(f)
        other = copy.deepcopy(pc)
        other['memory']['module_channels'], other['external_drive']['port_gbit_s'], other['graphics_memory_gb'] = ['A', 'B'], 5, 8
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(other, f)
        check(run(given) == run(READER) and 'memory: 51.2 of 51.2' in run(given) and 'in 160 s here' in run(given) and run(given).endswith('graphics memory: 8'), 'both follow a changed file')
        with open(os.path.join(folder, 'inventory-template.json'), encoding='utf-8') as f:
            form = json.load(f)
        check(list(form) == ['memory_gb', 'cores', 'storage', 'offloads', 'usb_speed'] and all(v == {'value': None, 'command': ''} for v in form.values()), 'the form is empty')
    answers = page.locator('#hw-project').inner_text()
    for figure in ('25.6 of 51.2 GB/s', '3,938 of 7,450 MB/s', '1,667 s instead of 80 s'):
        check(figure in answers, 'the answers name ' + figure)


def shots(browser):
    os.makedirs(SHOTS, exist_ok=True)
    for scheme, width in (('light', 1100), ('dark', 1100), ('light', 390), ('dark', 390)):
        ctx = browser.new_context(viewport={'width': width, 'height': 2600}, color_scheme=scheme, device_scale_factor=2, reduced_motion='reduce')
        page = ctx.new_page()
        page.goto(BASE + 'hardware')
        page.wait_for_selector('#lab-hw-plug svg text')
        page.wait_for_timeout(500)
        name = ('phone-' if width < 600 else '') + scheme
        if page.locator('main .art').count():
            page.locator('main .art').first.screenshot(path=os.path.join(SHOTS, f'picture-{name}.png'))
        for ident in LABS:
            lab(page, ident).screenshot(path=os.path.join(SHOTS, f'{ident}-{name}.png'))
        ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        errors, outside = [], []

        def opened(width, scheme):
            page = browser.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, accept_downloads=True, reduced_motion='reduce' if width < 600 else 'no-preference').new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            page.on('request', lambda r: outside.append(r.url) if not r.url.startswith((BASE.split('#')[0].rsplit('/', 1)[0], 'data:', 'blob:')) else None)
            page.goto(BASE + 'hardware')
            page.wait_for_timeout(900)
            return page
        page = opened(1100, 'light')
        for ident, (widget, *_) in LABS.items():
            check(page.locator(f'#lab-{ident}[data-w={widget}] svg.hardware-picture text').count() >= 1, f'lab-{ident} is on the page')
        if not bad:
            blocks = page.evaluate("window.__BOOK.chapters.find(c => c.id === 'hardware').blocks")
            labs(page, '1100 px')
            questions(page)
            keyboard(page)
            fits(page, '1100 px, light')
            exercises(blocks)
            project(page, blocks)
            for width, scheme in ((390, 'dark'), (390, 'light'), (320, 'light')):
                small = opened(width, scheme)
                if scheme == 'light':
                    labs(small, f'{width} px')
                fits(small, f'{width} px, {scheme}')
            check(not errors, 'no page errors %s' % errors[:3])
            check(not outside, 'nothing is loaded from outside %s' % outside[:3])
        if SHOTS:
            shots(browser)
        browser.close()
    print('\n%d problem(s)' % len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
