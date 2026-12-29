FIX

Chapter `hardware` at 5f103da, compared with the approved brief `docs/media/research/hardware.md`, its review and the outline.
Built and tested in a copy on port 8965, with `lead.patch` applied. The text, the figures, the project and the nine models are right, with one wrong figure in a lab (point 3). Two checks accept wrong answers, and the test does not see wrong drawings.
All changes below were applied together in the copy and tested. They are also in `proposed.patch` beside this file (chapter, labs, picture, test; `git apply` from the root, clean on 5f103da). `lead.patch` still applies after it. Every old text stands exactly once in its file. Texts are exact, with their leading spaces.

# To fix (6)

**1. `hw-ex-access`: the check accepts wrong answers.** The task says "rounded to two places". Rounding *up* (`math.ceil(x * 100) / 100`) passes all four cases, and so does rounding each of the three parts before adding. The new case gives 14.58; both wrong solutions give 14.59 and fail. The second edit puts both into the test.

`chapters/ch_found_04_hardware.py`

Old:
````text
       test((10, 7200, 4096, 125), 14.2, "a longer seek")
````
New:
````text
       test((10, 7200, 4096, 125), 14.2, "a longer seek")
       test((9, 5400, 4096, 150), 14.58, "rounded once, at the end, and to the nearest hundredth")
````

`test/hardware.py`

Old:
````text
        'prints only': ACCESS
````
New:
````text
        'rounds up': 'import math\n' + ACCESS + 'return math.ceil((seek_ms + 30000 / rpm + size_bytes / mb_per_s / 1000) * 100) / 100',
        'rounds each part': ACCESS + 'return round(round(seek_ms, 2) + round(30000 / rpm, 2) + round(size_bytes / mb_per_s / 1000, 2), 2)',
        'prints only': ACCESS
````

**2. `hw-ex-driver`: the check accepts a match with vendor and product swapped.** A solution that compares the two numbers as a set, or by their sum, passes. A device 2:1 must not get the driver for 1:2.

`chapters/ch_found_04_hardware.py`

Old:
````text
       test(1, 2, 255, table, "maker", "an exact driver needs no class")
````
New:
````text
       test(1, 2, 255, table, "maker", "an exact driver needs no class")
       test(2, 1, 3, table, "any-keyboard", "vendor and product the wrong way round")
````

`test/hardware.py`

Old:
````text
        'returns the driver': 'def
````
New:
````text
        'numbers in any order': 'def choose(v, ds):\n    return next((d["name"] for d in ds if {d.get("vendor"), d.get("product")} == {v["vendor"], v["product"]}), None) or next((d["name"] for d in ds if d.get("class") == v["class"]), None)',
        'returns the driver': 'def
````

**3. `lab-hw-link` prints a wrong figure, and the test hides it.** PCIe 5 with one lane shows 3,939 MB/s. The value is 3,938.46, so 3,938, the figure that generation 3 with four lanes shows for the same rate. The table of lane rates was rounded first. The test rounds its own value to 3,938.5 before it compares, so it agrees.

`src/ws-hardware.js`

Old:
````text
  const LANE = { 3: 984.6, 4: 1969.2, 5: 3938.5 };          // MB/s for one PCIe lane, after the line code
````
New:
````text
  const LANE = { 3: 8000 * 128 / 130 / 8, 4: 16000 * 128 / 130 / 8, 5: 32000 * 128 / 130 / 8 };   // MB/s for one PCIe lane: 128 of 130 bits are data
````

`test/hardware.py`

Old:
````text
'Ceiling of the slot or port': mb(round(ceiling, 1)),
````
New:
````text
'Ceiling of the slot or port': mb(ceiling),
````

`test/hardware.py`

Old:
````text
'Together at most': mb(round(most, 1)) if works
````
New:
````text
'Together at most': mb(most) if works
````

**4. `test/hardware.py` does not see wrong drawings.** I broke the labs in 25 ways, all about what is drawn or described. The test caught one, and that one only because the page then wrote "undefined". Slipped: digits in the ECC picture reversed, the words in the slots swapped, both channels drawn at one height, seek and wait in each other's colour, the three parts of the disk bar on top of each other, the arm short of the track, a green joint for a drive that does not work, a wrong number beside a bar, the offers of the charger 1 A too low, the gate saying "no" for "yes", the steps in reverse order, a false description for a screen reader. The new function `pictured` compares words, places, colours, legend and description in every setting. With it all 25 fail, and so do four new ones (a legend in the wrong colours and three faults of the model). The two small edits in the lab only give names to shapes.

`src/ws-hardware.js`

Old:
````text
      if (!s.found) k.cross((left + a + right) / 2, y, 7, s.fits ? '--warn' : '--bad');
````
New:
````text
      if (!s.found) k.cross((left + a + right) / 2, y, 7, s.fits ? '--warn' : '--bad', { n: 'cross' });
````

`src/ws-hardware.js`

Old:
````text
i <= s.reached && i < 5 && !(i === s.reached) ? '--ok' : '--dim', { weight: 2 });
````
New:
````text
i < s.reached ? '--ok' : '--dim', { n: 'arrow-' + name, weight: 2 });
````

`test/hardware.py`

Old:
````text
    const b = e.getBBox(), n = e.dataset.n;
````
New:
````text
    const b = e.getBBox(), n = e.dataset.n, points = (e.getAttribute('points') || '').split(' ').filter(Boolean).map(q => q.split(',').map(Number));
````

`test/hardware.py`

Old:
````text
alpha: e.getAttribute('opacity') });
  }
````
New:
````text
alpha: e.getAttribute('opacity'), points, weight: +e.getAttribute('stroke-width') });
  }
````

`test/hardware.py`

Old:
````text
off: Object.entries(selects).filter(([, s]) => s.disabled).map(([k]) => k), shapes, drawn, hit, width: svg.clientWidth,
````
New:
````text
off: Object.entries(selects).filter(([, s]) => s.disabled).map(([k]) => k), shapes, drawn, hit, width: svg.clientWidth,
    written: [...svg.querySelectorAll('text')].map(t => { const b = t.getBBox(); return [t.textContent, b.x + b.width / 2, b.y + b.height / 2, t.style.fill]; }),
    legend: Object.fromEntries([...root.querySelectorAll('.vz-legend li')].map(q => [q.textContent, q.querySelector('i').style.getPropertyValue('--k')])),
````

`test/hardware.py`

Old:
````text
def labs(page, name):
````
New:
````text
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
````

`test/hardware.py`

Old:
````text
for f in geometry(ident, got, shapes, got['width']) + got['hit']]
````
New:
````text
for f in geometry(ident, got, shapes, got['width']) + pictured(ident, setting, got, shapes) + got['hit']]
````

**5. What the pictures do not say.** `lab-hw-plug` uses green and red without a legend. The description of `lab-hw-nic` leaves out the state of the checksums, and that of `lab-hw-power` leaves out the limit of the cable, although both are drawn. The test of point 4 expects these three edits.

`src/ws-hardware.js`

Old:
````text
Power still flows.');
    });
````
New:
````text
Power still flows.');
    });
    key(p, [['var(--ok)', 'reached'], ['var(--bad)', 'it stops here'], ['var(--v3-alt)', 'power', 1]]);
````

`src/ws-hardware.js`

Old:
````text
' to the network card, and ' + plural(s.frames, 'frame')
````
New:
````text
' to the network card, ' + (s.helps ? 'with checksums not finished yet' : 'with finished checksums') + ', and ' + plural(s.frames, 'frame')
````

`src/ws-hardware.js`

Old:
````text
.join(', ') + '. The filled area is the contract, ' +
````
New:
````text
.join(', ') + '. The cable allows ' + s.limit[0] + ' amps, up to ' + s.limit[1] + ' volts. The filled area is the contract, ' +
````

**6. Words that are used and never explained.** "Ceiling" carries the whole chapter (goals, labs, project, summary) and a beginner knows it as part of a room. "Preamble", "line code" and "clock edges" appear once each and are not explained.

`chapters/ch_found_04_hardware.py`

Old:
````text
Here giga is a billion and mega a million.'),
````
New:
````text
Here giga is a billion and mega a million. The highest speed that a part can reach is called its **ceiling** in this chapter: like the ceiling of a room, nothing gets above it.'),
````

`chapters/ch_found_04_hardware.py`

Old:
````text
The sum counts 20 bytes of preamble and gap round each frame, as
````
New:
````text
The sum adds 20 bytes to each frame, 8 that announce it (the preamble) and a gap as long as 12, as
````

`src/ws-hardware.js`

Old:
````text
Ceilings are after the line code and before other overhead, so real copies are slower.
````
New:
````text
Ceilings count only the bits that are data. Commands and files take some of them, so real copies are slower.
````

`src/ws-hardware.js`

Old:
````text
4800 already counts both clock edges.
````
New:
````text
4,800 already counts both transfers of a clock tick.
````

`test/hardware.py`

Old:
````text
already counts both clock edges
````
New:
````text
already counts both transfers
````

# Smaller things (not blocking)

**a. Project.** "Change a value in a copy of the file" does not work: the program reads the fixed name. The printed solution stops with `KeyError: 4` if the reader changes the generation of the slot, which the step invites.

`chapters/ch_found_04_hardware.py`

Old:
````text
Then change a value in a copy of the file, for instance the letter of one module, and see whether the right line follows.
````
New:
````text
Then change a value in the file, for instance the letter of one module, and see whether the right line follows. Put the old value back afterwards.
````

`chapters/ch_found_04_hardware.py`

Old:
````text
and 128 of every 130 bits are data. For the external
````
New:
````text
and 128 of every 130 bits are data. Each later generation up to 5 doubles that. For the external
````

`chapters/ch_found_04_hardware.py`

Old:
````text
LANE = {3: 984.6}      # MB/s
````
New:
````text
LANE = {3: 984.6, 4: 1969.2, 5: 3938.5}      # MB/s
````

**b. `board`: stronger than the brief.** The brief does not say that every slot goes to the processor; many go through a chip on the board.

`chapters/ch_found_04_hardware.py`

Old:
````text
the fast point-to-point link between the processor and whatever is plugged in.
````
New:
````text
the fast point-to-point link to whatever is plugged in.
````

**c. `next`: the two drive speeds of the lab have no source.** The brief names it (source 20). I opened the 990 PRO sheet: 7,450 MB/s.

`chapters/ch_found_04_hardware.py`

Old:
````text
and [Keysight](https
````
New:
````text
two data sheets from Samsung for the 560 and the 7,450 MB/s in the lab ([870 EVO](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_SSD_870_EVO_Data_Sheet_Rev1.1_230509.pdf), [990 PRO](https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf)), and [Keysight](https
````

**d. `lab-hw-disk`: the word "arm" floats beside the arm.** It now stands at its middle.

`src/ws-hardware.js`

Old:
````text
k.text(pivot[0] - 2, pivot[1] - 46, 'arm', '--mute');
````
New:
````text
k.text((head[0] + pivot[0]) / 2 + 10, (head[1] + pivot[1]) / 2 - 6, 'arm', '--mute');
````

**e. Opening picture.** The caption says that a thicker line carries more. SATA (0.6 GB/s) and the network (0.125) have the same width, and the thick line to the memory ends between the two modules and touches neither. Now all six widths differ, in the right order, and the line reaches both modules.

`src/ws-9-art-hardware.js`

Old:
````text
its area of copper follows the ceiling, so the width follows the root, and the thinnest stays visible. */
````
New:
````text
the widths follow the ceilings in order, but not in proportion, so that the thinnest stays visible. */
````

`src/ws-9-art-hardware.js`

Old:
````text
Math.max(1.2, Math.sqrt(CEILING[name]) * 1.15).toFixed(1)
````
New:
````text
(1.9 * Math.pow(CEILING[name], 0.4)).toFixed(1)
````

`src/ws-9-art-hardware.js`

Old:
````text
trace('memory', 'M374 60H452', 0)
````
New:
````text
trace('memory', 'M374 60H444M444 36V78', 0)
````

# Language: the worst five

**1. `graphics`.** Three short riddles in a row; "repays the trip" and "a colleague against a specialist" are idioms.

`chapters/ch_found_04_hardware.py`

Old:
````text
Work that is large for each byte sent repays the trip. Small jobs do not. It is a colleague beside you against a specialist across town.
````
New:
````text
The trip is worth it if there is a lot of work to do on each byte. For a small job it is not. Integrated graphics is like a colleague beside you, and the card is like a specialist on the other side of town.
````

**2. `drives`.** "The wrong service behind it" says nothing to a beginner.

`chapters/ch_found_04_hardware.py`

Old:
````text
A stick that fits is not yet a stick that works, just as a wall socket can have the wrong service behind it.
````
New:
````text
A stick can fit and still not work, just as a network socket in the wall can look right and be connected to nothing.
````

**3. `package`.** "Flatter a thin machine" is an idiom.

`chapters/ch_found_04_hardware.py`

Old:
````text
A short test can therefore flatter a thin machine.
````
New:
````text
So a thin computer can do well in a short test and slow down in long work.
````

**4. `mistakes`.** "Taking X for Y" is easily read as "using X instead of Y".

`chapters/ch_found_04_hardware.py`

Old:
````text
Taking ECC inside the chip for ECC on the whole path.
````
New:
````text
Thinking that ECC inside the memory chip protects the whole path to the processor.
````

`chapters/ch_found_04_hardware.py`

Old:
````text
Taking memory for storage. Memory
````
New:
````text
Mixing up memory and storage. Memory
````

**5. `lab-hw-plug`.** "For want of" is rare English.

`chapters/ch_found_04_hardware.py`

Old:
````text
Find the one that stops for want of a driver, then refuse an accessory and compare.
````
New:
````text
Find the one that stops because it has no driver. Then refuse an accessory and compare.
````

# For the lead

**`lead.patch`.** All 37 edits were compared with section 8 of the brief and point 6 of its review. Every item of the brief is there. No edit touches a warning box, a card or an ID; `tools/restructure.py check` reports that nothing is missing. The part opener is the brief's text word for word. Beyond the brief, and needed: `ITEMS` 1644, 40 chapters with RFCs, the list in `ci.yml`, `circuits` in the reading path.

1. **Edit 23, `chapters/ch_found_03_codes.py`: change it.** "What it cannot catch" is not what the section says. "Such memory" is an ECC module, and the section says what *on-die* ECC cannot catch. New sentence:
   ````text
   [Hardware](#hardware/modules) shows where such memory sits.
   ````
2. **Edits 29 to 35, the note N.** "Note, 28 December 2026: replaced." directly under a title reads as if the whole document were replaced. This matters most in `docs/expand/PLAN.md` and the two research briefs. The wording is the brief's own, so this is your choice. Clearer:
   ````text
   Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.
   ````
3. **One old rule has no note:** `docs/restructure/PLAN.md`, heading "When Gotti fills the Hardware chapter". It is not in the brief's list. The same note can go under it.
4. The search of the whole repository found no other sentence for readers that still calls the chapter empty or unwritten. What remains stands in finished plans that carry the note, in snapshots (`phase3.json`, `baseline.json`) and in records. `docs/media/PLAN.md`, row R9, still says "empty".
5. After the merge of `hdmi`: the link to `#hdmi/displayport`, the hours of `found`, `ITEMS`, as `lead.md` says.
6. `docs/media/research/hardware-checks.py` describes the time before the build. Do not run it as a test.

**The builder's departures**

| Departure | Judgement |
| --- | --- |
| 135 minutes instead of 130 | Accept. The formula gives 133.8, and 134.3 with my changes; both round to 135. The extra words are links, analogies that the brief asks for, and sources. No padding |
| `lab-hw-disk`: 93.75 MB/s at 5,400 rpm, five seek values | Accept. The same bits pass more slowly, and the lab says so. It makes the first control change the transfer as well |
| Last project step "Compare" with answers and a program | Accept. It is the last step, says "only when your own answers are written down", and nothing earlier names a fault |
| The sentence in `rfdev-alfa` after the `lsusb` tree | Accept. At the brief's place it would cut a colon from its tree |
| Figures that rest on the brief's sources | Checked in part, see below. Everything opened supports the text |

# What was checked

**Against the brief.** ID, title, subtitle, order (after `machine`), file and `next` are kept. All 16 sections, the pictures, the USB table, three examples, nine labs, seven exercises, ten questions, both project files and 20 terms are there. All seven points "For the builder" are carried out. The chapter has no warning box, and the brief asks for none. Added: bits and bytes, what DDR means, offload in plain words, a link to `sound`. All are short and useful.

**Figures.** All printed sums were worked out again and agree: 25.6 to 102.4 GB/s, 307.2; 8.33, 4.17 and 12.70 ms, 79 a second, 52 minutes; 600, 3,938 and 7,877 MB/s; 81,274 and 1,488,095 frames, 44; 35 and 70 operations; 60, 100, 45 W; 800, 1,667 and 80 s. The printed output of the three examples was run again and agrees.

**Sources opened again** (19 of the chapter's and the brief's): Apple on M1, Mac mini memory, SSD modules, external graphics, Thunderbolt cables and accessories; USB-IF on Power Delivery, class codes and the 2024 names; Linux `pci.h`, segmentation offloads, EDAC; Seagate 2009 and 2025; Kingston DDR5; Samsung 870 EVO and 990 PRO; the NVMe overview; RFC 2544. I looked up these figures and statements in them, and they agree: 4 + 4 cores; memory that cannot be upgraded; modules specific to the model and a second Mac to restore; external graphics only with Intel; 40 and 10 Gb/s for one cable; the question for a new accessory, which may still charge; 28, 36 and 48 V up to 240 W; 128 of 130 bits; seek under 8.5 ms and 125 MB/s; 285 MB/s at 7,200 turns; USB 20Gbps and 40Gbps; 560 and 7,450 MB/s. The class codes, EDAC, segmentation, Kingston, NVMe and RFC pages answered but were not compared line by line.

**Labs.** All 449 settings at 1,100, 390 and 320 px. Every enabled control changes the evidence, and no setting prints the asked answer. Nothing is loaded from the network. Keyboard: first control, choice and Check in each lab. I looked at all nine labs in light and dark on a desktop and at 390 px, and at the opening picture in all four forms. At 390 px the opening picture scrolls sideways, as every opening picture of the book does.

**Exercises.** 19 further wrong solutions, besides the 23 of the test. After the changes these four still pass: two that cannot be told apart by the task's rules (the last of several exact drivers), one that knows only the classes 3 and 8, and two slips for reads of less than 4 KiB or part of a kilobyte. None is a likely mistake. Three other right solutions for each exercise pass.

**Project.** Done from an empty folder with only the two files out of the page and a program of my own: the four lines agree. The files hold no serial number, address or name.

**Safety.** Nothing asks the reader to open a power supply, a screen, a battery or mains equipment ("You need not open either"). No practice site is used. The Mac commands only read, and they are marked as not run in three places.

**One home.** `machine`, `computers`, `os-internals`, `net-local`, `rfdev-alfa`, `rfdev-stack`, `circuits`, `codes`, `hack-physical` and `hdmi` get at most two sentences and a link. "Package" and "frame" have their warning, and `video` does stand before this chapter. British spelling: no slip found.

**Tests, with all changes and `lead.patch`:**

| Test | Result |
| --- | --- |
| `test/hardware.py` | 0 problems, before and after the changes |
| `test/links.py`, `test/sources.py`, `test/blocks.py hardware` | 0 problems |
| `test/artviz.py`, `test/uipolish.py`, `test/paths.py` | 0 problems |
| `test/navviz.py` | 0 problems; run with `lead.patch`, before my changes |
| `tools/consistency.py` | 0 problems, after `add_v3_updates.py` and `sync_docs.py` |
| `tools/ui_style.py --check`, `tools/lint_ascii.py`, `test/restructure.py` | clean |
| Broken on purpose, old test | 1 of 25 caught (1,100 px only) |
| Broken on purpose, new test | 29 of 29 caught (1,100 px only); the unbroken lab passes |

**NOT RUN:** every Mac command; `npm test` and the full suites, as asked; Safari and Firefox; the Mac and iOS app and the terminal reader; a real screen reader. **Not opened:** all pages of intel.com, as asked, and Keysight, Western Digital, SATA-IO, Samsung's news page, Microsoft, and most of the sources that the brief lists but the chapter does not link.
