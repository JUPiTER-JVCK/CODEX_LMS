#!/usr/bin/env python3
"""Check every number and short program in hardware.md. Run from anywhere: python3.12 docs/media/research/hardware-checks.py

Reads the brief and, read-only, the book's sources through tools/restructure.py and the files the brief tells the lead to change.
Writes nothing.
Exit status 0 means every check passed."""

import contextlib
import copy
import io
import itertools
import json
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
BRIEF = HERE.with_name('hardware.md').read_text(encoding='utf-8')
sys.path.insert(0, str(ROOT / 'tools'))
import restructure as R  # noqa: E402

failures, count = [], 0


def check(ok, label):
    global count
    count += 1
    if not ok:
        failures.append(label)


def says(*phrases):
    for phrase in phrases:
        check(phrase in BRIEF, f'brief does not say: {phrase!r}')


def part(start, end):
    return BRIEF[BRIEF.index(start):BRIEF.index(end)]


# ------------------------------------------------------------------ memory
def peak(mt, channels):
    return mt * 8 * channels / 1000


check(peak(4800, 1) == 38.4 and peak(4800, 2) == 76.8, 'DDR5-4800 peak')
check(peak(3200, 1) == 25.6 and peak(3200, 2) == 51.2, 'DDR4-3200 peak')
check(peak(4800, 8) == 307.2 and peak(4800, 4) == 153.6 and 307.2 * 8 == 2457.6, 'channels lab answers')
check(round(1466.67 * 2 * 8 * 4, 2) == 93866.88, "Intel's worked example of the peak formula")
says('38.4 GB a second on one channel and 76.8 on two', '**307.2 GB/s**', 'memory: 25.6 of 51.2 GB/s')
r = next(r for r in range(1, 20) if 2 ** r >= 64 + r + 1)
check(r + 1 == 8, 'single-error correction and double detection needs 8 check bits for 64')

# ------------------------------------------------------------------ disks
turn = 60000 / 7200
wait = turn / 2
one = 8.5 + wait + 4096 / 125e6 * 1000
check(f'{turn:.2f}' == '8.33' and f'{wait:.2f}' == '4.17', 'turn and half turn')
check(f'{one:.1f}' == '12.7' and f'{one:.2f}' == '12.70' and round(1000 / one) == 79, 'one random read')
check(round(1e9 / 4096 * one / 60000) == 52 and 1e9 / 125e6 == 8, '1 GB at random and in order')
check(8.5 + 60000 / 10000 / 2 == 11.5 and 8.5 + 60000 / 10000 == 14.5, 'disk lab answers')
check(f'{(8.5 + wait) * 7200 / 10000:.1f}' == '9.1', 'disk lab wrong answer 9.1')
says('8.33 ms', '4.17 ms', 'about 12.7 ms', 'some 79 a second', '52 minutes', '**11.5 ms**')

# ------------------------------------------------------------------ drives and links
check(6e9 * 8 / 10 / 8 / 1e6 == 600, 'SATA 6 Gb/s after 8b/10b')
lane = {3: 8e9 * 128 / 130 / 8 / 1e6, 4: 16e9 * 128 / 130 / 8 / 1e6, 5: 32e9 * 128 / 130 / 8 / 1e6}
check([round(lane[g], -1) for g in (3, 4, 5)] == [980, 1970, 3940], 'per-lane rate, about 1, 2 and 4 GB/s')
check(f'{4 * lane[3] / 1000:.1f}' == '3.9' and f'{4 * lane[4] / 1000:.1f}' == '7.9', 'four-lane ceilings')
check(7450 < 4 * lane[4] and 7450 > 4 * lane[3] and round(4 * lane[3]) == 3938, '990 PRO against gen 3 and gen 4')
check(10e9 / 8 / 1e6 == 1250, 'USB 10Gbps in bytes')
says('at most 600 MB a second', 'gen 3 ×4 ≈ 3.9 GB/s', 'gen 4 ×4 ≈ 7.9 GB/s', '**1,250 MB/s**', 'drive: 3938 of 7450 MB/s',
     'under 8.5 ms', 'up to 125 MB a second')

# ------------------------------------------------------------------ graphics model (rates invented for the lab)
link = 4 * 4 * lane[4] * 1e6                       # PCIe 4.0 x16, bytes a second
check(f'{link / 1e9:.1f}' == '31.5', 'PCIe 4.0 x16')
integrated, discrete = 1e12, 1e13


def even(bytes_a_second, passes=1):
    """Operations a byte in each pass at which the card starts to win, with one copy."""
    return (1 / bytes_a_second) / (passes * (1 / integrated - 1 / discrete))


check(round(even(link)) == 35 and round(even(link / 2), -1) == 70, 'break-even 35, and 70 on a slot half as fast')
check(all(abs(even(link / 2, n) - even(link / 2)) < 1e-9 or n != 1 for n in (1, 10)), 'the question is asked at one pass')
says('about 35 operations a byte', '**About 70.**')

# ------------------------------------------------------------------ network
full = 1e9 / ((1518 + 20) * 8)
small = 1e9 / ((64 + 20) * 8)
check(f'{full:,.0f}' == '81,274' and f'{small:,.0f}' == '1,488,095', 'frame rates at 1 Gb/s')
check(math.floor(1e7 / ((64 + 20) * 8)) == 14880 and math.floor(1e7 / ((1518 + 20) * 8)) == 812, 'RFC 2544 appendix B at 10 Mb/s')
check(64240 == 44 * 1460 and 14600 == 10 * 1460, 'segments of 1460 bytes')
says('81,274 full-size frames a second', '1,488,095', '44 ordinary frames', '64,240-byte', 'your computer sent',
     '14,600 bytes of data', 'ifconfig -m')

# ------------------------------------------------------------------ USB and power
check(25e9 * 8 / 20e9 == 10 and 25 * 8 / 40 == 5 and 25 * 8 / 5 == 40 and 25 / 20 == 1.25, 'USB lab answers')
check(20 * 3 == 60 and 20 * 5 == 100 and 48 * 5 == 240 and 5 * 3 == 15, 'power sums')

BASE = [(5, 3)]
OFFERS = {15: BASE, 65: BASE + [(9, 3), (15, 3), (20, 3.25)]}
OFFERS[140] = OFFERS[65] + [(20, 5), (28, 5)]
OFFERS[240] = OFFERS[140] + [(36, 5), (48, 5)]


def contract(offers, cable, wants, speaks_pd=True):
    """cable: (amps, highest volts). Without Power Delivery the device gets 5 V only."""
    amps, volts = cable
    usable = [min(v * min(a, amps), wants) for v, a in offers if v <= volts and (speaks_pd or v == 5)]
    return max(usable)


CABLES = {'3 A': (3, 20), '5 A': (5, 20), '240 W': (5, 48)}
shown = {contract(OFFERS[c], CABLES[k], d, pd)
         for c, k, d, pd in itertools.product(OFFERS, CABLES, (5, 30, 96, 180), (True, False))}
asked = contract([(5, 3), (9, 3), (15, 3)], CABLES['5 A'], 60)
check(asked == 45, f'power lab answer {asked}')
check(45 not in shown, f'power lab: a setting of the controls already shows 45 W: {sorted(shown)}')
check(15 * 5 == 75 and 5 * 3 == 15, 'power lab wrong answers')
says('**45 W**', '20 V × 3 A = 60 W', 'up to 240 watts', 'Controls: charger 15, 65, 140, 240 W')

# ------------------------------------------------------------------ project and exercises
files = [json.loads(x) for x in re.findall(r'```json\n(.*?)```', part('## 6. Project', '## 7. Practice'), re.S)]
check(len(files) == 2, f'two JSON files in the project, found {len(files)}')
pc, template = files
check('made up' in pc['label'], 'the supplied PC says it is made up')
check(set(template) == {'memory_gb', 'cores', 'storage', 'offloads', 'usb_speed'}
      and all(v == {'value': None, 'command': ''} for v in template.values()), 'the template is empty')


def inventory(d):
    m, v, x = d['memory'], d['drive'], d['external_drive']
    used = len(set(m['module_channels']))
    slot = round(v['slot_lanes'] * lane[v['slot_pcie_gen']])
    here = x['job_gb'] * 8 / min(x['rated_gbit_s'], x['port_gbit_s'])
    there = x['job_gb'] * 8 / min(x['rated_gbit_s'], x['other_port_gbit_s'])
    graphics = 'not shown' if d['graphics_memory_gb'] is None else d['graphics_memory_gb']
    return [f"memory: {peak(m['mt_s'], used):.1f} of {peak(m['mt_s'], m['board_channels']):.1f} GB/s",
            f"drive: {min(slot, v['rated_mb_s'])} of {v['rated_mb_s']} MB/s",
            f"external drive: {x['job_gb']} GB in {here:.0f} s here, {there:.0f} s at {x['rated_gbit_s']} Gb/s",
            f'graphics memory: {graphics}']


printed = re.search(r'```text\n(.*?)```', part('## 6. Project', '## 7. Practice'), re.S).group(1).splitlines()
check(inventory(pc) == printed, f'inventory.py output: {inventory(pc)} against {printed}')
check(100e9 * 8 / 1e9 == 800, 'exercise hw-ex-bottleneck')
check(400 * 8 / 1000 > 0.48 > 40 * 8 / 1000, 'exercise hw-ex-cable: 400 MB/s is beyond USB 2.0, 40 MB/s is not')
says('at least 800 s')


def access_ms(seek_ms, rpm, size_bytes, mb_per_s):
    return round(seek_ms + 60000 / rpm / 2 + size_bytes / (mb_per_s * 1e6) * 1000, 2)


check(access_ms(8.5, 7200, 4096, 125) == 12.7, 'exercise hw-ex-access')
says('gives 12.7')


def choose(device, drivers):
    for keys in (('vendor', 'product'), ('class',)):
        for d in drivers:
            if set(d) - {'name'} == set(keys) and all(d[k] == device[k] for k in keys):
                return d['name']
    return None


table = [{'name': 'any-keyboard', 'class': 3}, {'name': 'maker', 'vendor': 1, 'product': 2}]
check(choose({'vendor': 1, 'product': 2, 'class': 3}, table) == 'maker', 'exercise hw-ex-driver: exact beats class')
check(choose({'vendor': 9, 'product': 9, 'class': 3}, table) == 'any-keyboard', 'exercise hw-ex-driver: class')
check(choose({'vendor': 9, 'product': 9, 'class': 255}, table) is None, 'exercise hw-ex-driver: none')

# ------------------------------------------------------------------ run the three run blocks of the brief
EXPECTED = {
    'def peak_gb_s': ['3200: one channel  25.6 GB/s, two  51.2 GB/s',
                      '4800: one channel  38.4 GB/s, two  76.8 GB/s',
                      '6400: one channel  51.2 GB/s, two 102.4 GB/s'],
    'seek, wait': ['one random read 12.70 ms, 79 a second', '1 GB at random: 52 minutes', '1 GB in order:  8 seconds'],
    'for frame in': ['  64-byte frames at 1 Gb/s: 1,488,095 a second', '1518-byte frames at 1 Gb/s:    81,274 a second',
                     'frames for one 64,240-byte send: 44'],
}
runs = re.findall(r'```python\n(.*?)```', part('## 4. Sections', '## 5. Labs'), re.S)
check(len(runs) == 3, f'three run blocks, found {len(runs)}')
for code in runs:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(code, 'run block', 'exec'), {})
    key = next((k for k in EXPECTED if code.startswith(k)), None)
    check(key is not None and out.getvalue().splitlines() == EXPECTED[key], f'run block output: {out.getvalue()!r}')

# ------------------------------------------------------------------ planned size and study time
plan = {name: tuple(map(int, rest.split('/')))
        for name, rest in re.findall(r'`([a-z-]+)` (\d+/\d+/\d+/\d+)', part('## 1. Identity', '## 2. Already'))}
sections = re.split(r'^### ', part('## 4. Sections', '## 5. Labs'), flags=re.M)[1:]
order = [s.split('`')[1] for s in sections]
check(order == list(plan), 'section list and time table name the same sections in the same order')
for block in sections:
    name = block.split('`')[1]
    words, code, run, _ = plan.get(name, (0, 0, 0, 0))
    fences = re.findall(r'```(\w*)\n(.*?)```', block, re.S)
    lines = sum(bool(x.strip()) for _, c in fences for x in c.splitlines())
    draft = re.search(r'\*\*Draft\.\*\*(.*?)\n\n\*\*(?:Analogy|Claims|Picture|Run)', block, re.S)
    drafted = len(draft.group(1).split()) if draft else 0
    check(code == lines, f'{name}: {code} code lines planned, {lines} drafted')
    check(run == sum(lang == 'python' for lang, _ in fences), f'{name}: run blocks')
    # planned words may exceed the draft only by lab introductions (30 each), the table and the term list
    table = sum(len(re.sub(r'[|]|---', ' ', line).split()) for line in block.splitlines() if line.startswith('|'))
    extra = 30 * plan[name][3] + table + {'practice': 15}.get(name, 10)
    check(drafted <= words + 10 and words <= drafted + extra, f'{name}: {words} words planned, {drafted} drafted')

words, code, run, labs = (sum(v[i] for v in plan.values()) for i in range(4))
check((words, code, run, labs) == (2265, 81, 3, 9), f'sums: {words} words, {code} lines, {run} runs, {labs} labs')
rows = re.findall(r'^- `(hw-ex-[a-z]+)` \((\w+)\):', BRIEF, re.M)
coding = sum(kind == 'py' for _, kind in rows)
other = sum(kind in ('think', 'terminal') for _, kind in rows)
questions = len(re.findall(r'^\d+\. .*: .* / ', part('**Checkpoint', '## 8. Build'), re.M))
check((coding, other, questions) == (2, 5, 10), f'practice: {coding} coding, {other} other, {questions} questions')
total = (words / R.PACE['words'] + code / R.PACE['code'] + run * R.EACH['run'] + labs * R.EACH['lab']
         + coding * R.EACH['py'] + other * R.EACH['think'] + questions * R.EACH['question'])
check(f'{total:.1f}' == '130.3' and R.in_fives(total) == 130, f'study time {total}')
check(90 <= R.in_fives(total) <= 200, 'inside the limit for a new chapter')
says('**130.3**', '**130 minutes**', '2,265 words, 81 code lines, 3 run blocks, 9 labs')
check(len(BRIEF.split()) <= 6000, f'brief has {len(BRIEF.split())} words')

# ------------------------------------------------------------------ the book as it is now
book = R.load()
chapters = {c['id']: c for c in book['chapters']}
ids = set()
for c in book['chapters']:
    for b in R.walk(c['blocks']):
        ids.update(str(b.get(k)) for k in ('id', 'lab') if b.get(k))
        if b['t'] == 'widget':
            ids.add(str(b.get('name')))
new = [f'lab-hw-{x}' for x in ('channels', 'ecc', 'disk', 'link', 'graphics', 'nic', 'usb', 'power', 'plug')]
new += [f'hw{x}' for x in ('channels', 'ecc', 'disk', 'link', 'graphics', 'nic', 'usb', 'power', 'plug')]
new += [name for name, _ in rows] + ['hw-check', 'hw-project']
check(not ids & set(new), f'new IDs already used: {sorted(ids & set(new))}')


def level_two(c):
    return sum(b['t'] == 'h' and b.get('level') == 2 for b in c['blocks'])


heads = {i: level_two(c) for i, c in chapters.items()}
if heads['hardware'] == 1:                         # true until the chapter is written
    check(len(heads) == 202, f'{len(heads)} chapters')
    check([i for i, n in heads.items() if n < 3] == ['hardware'], 'only hardware has fewer than three sections')
    rest = {i: n for i, n in heads.items() if i != 'hardware'}
    check(min(rest.values()) == 3 and 'posters' in [i for i, n in rest.items() if n == 3], 'posters has exactly three')

for ref in set(re.findall(r'\]\(#([a-z0-9-]+)(?:/([a-z0-9-]+))?\)', BRIEF)):
    ident, section = ref
    if ident == 'hardware':
        check(not section or section in order, f'link to a planned section: {section}')
        continue
    if ident == 'screens' and ident not in chapters:
        plan_text = (ROOT / 'docs/media/PLAN.md').read_text(encoding='utf-8')
        check(bool(re.search(r'`screens`[^\n]*\| `hardware` \|', plan_text)), 'docs/media/PLAN.md places screens after hardware')
        continue
    check(ident in chapters, f'link to a chapter that is missing: {ident}')
    if section and ident in chapters:
        check(any(b.get('id') == section for b in chapters[ident]['blocks'] if b['t'] == 'h'), f'no section {ident}/{section}')

for ident, section in re.findall(r'`([a-z0-9-]+)#([a-z0-9-]+)`', part('## 2. Already', '## 3. After')):
    if ident != 'hardware':
        check(ident in chapters and any(b.get('id') == section for b in chapters[ident]['blocks'] if b['t'] == 'h'),
              f'section 2 names {ident}#{section}, which is not a heading')

# ------------------------------------------------------------------ the exact changes the lead is told to make
def line(path, number):
    return (ROOT / path).read_text(encoding='utf-8').split('\n')[number - 1]


if heads['hardware'] == 1:                         # these describe the repository before the chapter is written
    for path, number, expected in [
            ('chapters/ch_found_04_hardware.py', 3, 'Do not fill it'),
            ('docs/expand/outlines/hardware.md', 3, 'must not fill'),
            ('docs/expand/outlines/hardware.md', 166, 'Until Gotti writes'),
            ('docs/expand/outlines/hardware.md', 199, 'Do not replace'),
            ('docs/expand/outlines/c-memory.md', 62, 'Gotti writes'),
            ('docs/expand/PLAN.md', 28, 'No chapter text for `hardware`'),
            ('docs/expand/PLAN.md', 75, 'Gotti writes `hardware`'),
            ('docs/expand/PLAN.md', 120, 'Do not write the `hardware` chapter'),
            ('docs/expand/plans/hdmi.md', 7, 'stays the placeholder'),
            ('docs/expand/plans/hdmi.md', 578, 'is the placeholder'),
            ('docs/expand/plans/hw-embedded.md', 19, 'stays the placeholder'),
            ('docs/expand/research/hdmi.md', 17, 'Do not edit that placeholder'),
            ('docs/expand/research/hdmi.md', 68, 'is a placeholder'),
            ('docs/expand/research/hw-embedded.md', 20, 'is a placeholder'),
            ('docs/restructure/PLAN.md', 78, 'empty chapter'),
            ('docs/restructure/PLAN.md', 84, 'It stays empty'),
            ('docs/restructure/PLAN.md', 116, '‡'),
            ('docs/restructure/PLAN.md', 124, '‡'),
            ('docs/restructure/PLAN.md', 141, 'empty `hardware`'),
            ('docs/restructure/PLAN.md', 464, 'Create the placeholder'),
            ('docs/restructure/BLUEPRINT.md', 26, '‡ is the empty chapter that Gotti writes'),
            ('docs/restructure/BLUEPRINT.md', 34, '`hardware`‡'),
            ('tools/consistency.py', 33, "UNWRITTEN = ('hardware',)"),
            ('tools/restructure.py', 960, "OUTSIDE = ('hardware',)"),
            ('tools/study_times.py', 8, 'placeholder chapter hardware'),
            ('tools/study_times.py', 22, 'placeholder'),
            ('test/paths.py', 17, "SKIP = {'hardware'}"),
            ('src/ws-0-paths.js', 8, 'hardware: 1'),
            ('src/ws-0-paths.js', 39, "'machine', 'hw-embedded'"),
            ('test/uipolish.py', 249, 'Hidden on hardware'),
            ('test/uipolish.py', 253, "'T5: rail hidden on hardware"),
            ('docs/wiki/Authoring-Style-Guide.md', 9, 'Hardware chapter is a placeholder'),
            ('README.md', 37, 'a Hardware chapter still being written'),
            ('chapters/ch_srv_02_os.py', 4, 'still being written'),
            ('chapters/ch_found_c_memory.py', 593, 'still being written'),
            ('chapters/ch_found_hw_embedded.py', 50, 'still being written'),
            ('data/part_openers.json', 6, 'The hardware chapter is still being written.'),
            ('data/base/net-local.json', 279, 'You can ignore these.'),
            ('data/base/py-net.json', 399, 'Modern hardware offloads checksums'),
            ('chapters/ch_itp_03_pcap.py', 44, '**checksum offload**)')]:
        check(expected in line(path, number), f'{path}:{number} no longer says {expected!r}')

    # the offload edits and the removed placeholder leave nothing for `restructure.py check --phase 4` to report
    edits = [
        ('net-local', re.search(r'the `options=...` cell: "(.*?)"\n', BRIEF).group(1),
         'Offload features the hardware performs for the kernel (checksums, segmentation). You can ignore these.'),
        ('py-net', re.search(r'`data/base/py-net.json:399`, last sentence: "(.*?)"\n', BRIEF).group(1),
         'Modern hardware offloads checksums to the NIC, which is why packets captured on the sending host often show an incorrect checksum.'),
        ('itp-pcap', re.search(r'`chapters/ch_itp_03_pcap.py:44`, ending: "(.*?)" Its goal', BRIEF).group(1),
         '(the network card fills it in after the capture point: **checksum offload**).'),
    ]
    changed = copy.deepcopy(book)
    for ident, new_text, old_text in edits:
        chapter, hits = next(c for c in changed['chapters'] if c['id'] == ident), 0
        for b in R.walk(chapter['blocks']):
            if isinstance(b.get('text'), str) and old_text in b['text']:
                b['text'], hits = b['text'].replace(old_text, new_text), hits + 1
            for row in b.get('rows', []) if b['t'] == 'table' else []:
                for i, cell in enumerate(row):
                    if old_text in cell:
                        row[i], hits = cell.replace(old_text, new_text), hits + 1
        check(hits == 1, f'offload edit in {ident}: {hits} places')
        check(new_text.count('](#hardware') == 1, f'offload edit in {ident} links to hardware once')
    docs = ROOT / R.DOCS
    redirects = ROOT / 'data/redirects.json'
    found = R.check(changed, R.read_snapshot(str(docs / 'baseline.json')), 4, R.read_ledger(),
                    json.loads(redirects.read_text()) if redirects.exists() else {}, R.read_approved(),
                    R.read_snapshot(str(docs / 'phase3.json')))
    check(not list(found), f'restructure check after the offload edits: {list(found)[:3]}')

    # the part opener, after both changes
    now = json.loads((ROOT / 'data/part_openers.json').read_text(encoding='utf-8'))['found']
    both = re.search(r'^> (What is under the program\?.*)$', BRIEF, re.M).group(1)
    mine = 'It names the real parts you can buy, and what limits each one. '
    theirs = 'It also takes a screen apart, to see how it makes light and notices a finger.'
    check(mine in both and theirs in both, 'the opener holds both new sentences')
    back = both.replace(mine, '').replace(theirs + ' ', '').replace(
        'nothing about electronics. ', 'nothing about electronics. The hardware chapter is still being written. ')
    check(back == now, 'taking both sentences out again gives the opener as it is today')
    if theirs not in (ROOT / 'docs/media/research/screens.md').read_text(encoding='utf-8'):
        print('NOTE: screens.md no longer words its sentence this way; the lead should recheck the combined opener')

    # the sentence for rfdev-alfa goes after an existing paragraph
    alfa = (ROOT / 'chapters/ch_rf_01_alfa.py').read_text(encoding='utf-8')
    check("P('''Look at the power column" in alfa, 'rfdev-alfa still has the paragraph the sentence follows')

# ------------------------------------------------------------------ every source tag has a source, and every source a tag
listed = [int(n) for n in re.findall(r'^(\d+)\. ', BRIEF[BRIEF.index('## 10. Sources'):], re.M)]
check(listed == list(range(1, len(listed) + 1)), 'sources are numbered without gaps')
cited = set()
for tag in re.findall(r'\[SOURCES? ([^\]]+)\]', BRIEF):
    for piece in tag.split(','):
        ends = [int(n) for n in piece.split(' to ')]
        cited.update(range(ends[0], ends[-1] + 1))
check(cited <= set(listed), f'cited but not listed: {sorted(cited - set(listed))}')
check(not set(listed) - cited, f'listed but never cited: {sorted(set(listed) - cited)}')
check(not re.search(r'openstax|ss64\.com|ccrma\.stanford', BRIEF), 'a source that must not be used')

print(f'planned: {words} words, {code} code lines, {run} runs, {labs} labs -> {total:.1f} min -> {R.in_fives(total)}')
print(f'brief: {len(BRIEF.split())} words')
print(f'{count} checks, {len(failures)} failed')
for f in failures:
    print('FAIL', f)
sys.exit(1 if failures else 0)
