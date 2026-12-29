"""The DisplayPort lab, its exercises and the DisplayID record of TV, HDMI and DisplayPort.

usage: python3 test/hdmi.py [--shots DIR]        (needs dist/ served, see test/served.py)
The ten older labs of the chapter are tested in test/wave1.py.
"""
import argparse
import hashlib
import os
import re
from itertools import product
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from served import BASE, ORIGIN

ROOT = Path(__file__).resolve().parents[1]
LAB = 'lab-hdmi-dp-link'
PANEL_C = '5bcdf753ad63ecf87a2488355606f79319f7cb784fe9e6b61541817e69a35816'

# The model, written down a second time: totals with blanking times refresh, three colours, and the share of data in each code.
CLOCK = {name: 4400 * 2250 * hz / 1e6 for name, hz in (('4K30', 30), ('4K60', 60), ('4K120', 120))}
RATES = {'HBR': 2.7, 'HBR2': 5.4, 'HBR3': 8.1, 'UHBR10': 10.0}
CODING = {'8b/10b, 80% is data': 0.8, '128b/132b with error correction, 96.7% is data': 0.967}
CONTROLS = {'Mode': CLOCK, 'Bits per colour': (8, 10), 'Lanes': (1, 2, 4), 'Rate': RATES}
START = ('4K30', 8, 1, 'HBR')
QUESTION = 594 * 3 * 12 / 1000
CHOICES = {'Four lanes of HBR3': ('HBR3', 4), 'Four lanes of HBR2': ('HBR2', 4), 'Two lanes of HBR3': ('HBR3', 2), 'Two lanes of UHBR10': ('UHBR10', 2)}


def coding(rate):
    return '128b/132b with error correction, 96.7% is data' if rate == 'UHBR10' else '8b/10b, 80% is data'


def carried(rate, lanes):
    return RATES[rate] * lanes * CODING[coding(rate)]


def wanted(mode, bits, lanes, rate):
    clock, speed, share = CLOCK[mode], RATES[rate], CODING[coding(rate)]
    return [
        f'Pixel clock: {clock:g} MHz',
        f'Bits per pixel: 3 x {bits} = {3 * bits}',
        f'Needed: {clock:g} MHz x {3 * bits} bits = {clock * 3 * bits / 1000:.3f} Gbit/s',
        f'Lanes: {lanes} at {speed:g} Gbit/s',
        f'Coding: {coding(rate)}',
        f'Carried: {lanes} x {speed:g} x {share:g} = {carried(rate, lanes):.2f} Gbit/s',
    ]


def lab(page):
    box = page.locator('.wmount[data-w="hdmidplink"]').first
    expect(box.locator(f'#{LAB}-link')).to_have_count(1)
    expect(box.locator('.wave-evidence')).to_be_visible(timeout=3000)
    return box


def shown(box):
    return box.locator('.wave-evidence').inner_text().strip().split('\n')


def press(box):
    box.get_by_role('button', name='Check', exact=True).click()
    return box.locator('.wave-result').inner_text()


def check_lab(page):
    box = lab(page)
    expect(box).to_contain_text('Simplified model')
    assert shown(box) == wanted(*START), shown(box)
    answer = box.locator(f'#{LAB}-link')
    offered = [o.inner_text() for o in answer.locator('option').all()][1:]
    assert sorted(offered) == sorted(CHOICES), offered
    fits = [name for name, link in CHOICES.items() if carried(*link) >= QUESTION]
    assert fits == ['Four lanes of HBR3'], fits
    assert 'change two controls' in press(box).lower()
    answer.select_option(label=fits[0])
    box.get_by_role('combobox', name='Lanes', exact=True).select_option('4')
    box.get_by_role('combobox', name='Lanes', exact=True).select_option('2')
    assert 'change two controls' in press(box).lower(), 'one control, changed twice, is not two controls'

    now = dict(zip(CONTROLS, START))
    now['Lanes'] = 2
    for setting in product(*CONTROLS.values()):
        for label, option in zip(CONTROLS, setting):
            if now[label] == option:
                continue
            box.get_by_role('combobox', name=label, exact=True).select_option(str(option))
            now[label] = option
            assert shown(box) == wanted(*now.values()), (label, now, shown(box))
        assert shown(box) == wanted(*setting), (setting, shown(box))
        assert f'{QUESTION:g}' not in '\n'.join(shown(box)), 'the lab shows the answer'

    answer.select_option('')
    assert 'choose an answer' in press(box).lower()
    replies = {}
    for name, link in CHOICES.items():
        answer.select_option(label=name)
        replies[name] = press(box)
        good = 'ok' in box.locator('.wave-result').get_attribute('class').split()
        assert good == (name in fits), (name, replies[name])
    assert len(set(replies.values())) == len(CHOICES), replies
    right = replies.pop(fits[0])
    assert f'{QUESTION:g}' in right and f'{carried(*CHOICES[fits[0]]):g}' in right, right
    assert not any(f'{QUESTION:g}' in reply for reply in replies.values()), 'a wrong answer gives the solution away'
    for name, clue in (('Four lanes of HBR2', 'three colours of 12 bits'), ('Two lanes of HBR3', 'Halving the lanes'), ('Two lanes of UHBR10', 'coding loss')):
        assert clue in replies[name], (name, replies[name])

    assert answer.get_attribute('aria-describedby') == f'{LAB}-question'
    expect(box.locator(f'#{LAB}-question')).to_contain_text('4K60 at 12 bits per colour')
    expect(box.get_by_label('What the mode needs and what the lanes carry')).to_have_count(1)
    expect(box.get_by_role('status')).to_have_count(1)
    box.get_by_role('combobox', name='Rate', exact=True).focus()
    before = shown(box)
    page.keyboard.press('ArrowUp')
    assert shown(box) != before, 'the rate does not follow the arrow keys'
    answer.select_option(label=fits[0])
    box.get_by_role('button', name='Check', exact=True).focus()
    page.keyboard.press('Enter')
    assert box.locator('.wave-result').inner_text() == right, 'Check does not work from the keyboard'


# ------------------------------------------------------------------ exercise: right in other words, and wrong
RIGHT = {
    'rate from the unit of 0.27': '''
def dp_link(d):
    return d[1] * 0.27, d[2] % 32
def dp_fits(d, clock_mhz, bpp):
    rate, lanes = dp_link(d)
    return clock_mhz * bpp * 10 <= rate * lanes * 8 * 1000 + 1e-6
''',
    'everything in bits': '''
def dp_link(dpcd):
    speed = 1.62
    if dpcd[1] == 10: speed = 2.7
    elif dpcd[1] == 20: speed = 5.4
    elif dpcd[1] == 30: speed = 8.1
    return [speed, dpcd[2] & 31]
def dp_fits(dpcd, clock_mhz, bpp):
    speed, lanes = dp_link(dpcd)
    need = clock_mhz * 1_000_000 * bpp
    have = speed * 1_000_000_000 * lanes * 0.8
    if need > have:
        return False
    return True
''',
    'the coding put on the need': '''
def dp_link(dpcd):
    return ({6: 1.62, 10: 2.7, 20: 5.4, 30: 8.1}[dpcd[1]], int(format(dpcd[2], "08b")[3:], 2))
def dp_fits(dpcd, clock_mhz, bpp):
    rate, lanes = dp_link(dpcd)
    return not clock_mhz / 1000 * bpp / lanes > rate / 1.25
''',
    'without a call to the first function': '''
RATES = [(0x06, 1.62), (0x0A, 2.7), (0x14, 5.4), (0x1E, 8.1)]
def dp_link(dpcd):
    for code, rate in RATES:
        if dpcd[1] == code:
            return rate, dpcd[2] - dpcd[2] // 32 * 32
def dp_fits(dpcd, clock_mhz, bpp):
    return round(clock_mhz * bpp / 1000, 3) <= round(dict(RATES)[dpcd[1]] * (dpcd[2] & 0x1F) * 0.8, 3)
''',
}
RIGHT['helpers with short names'] = '''
a, b = 8, 10
def link(code):
    return {6: 1.62, 10: 2.7, 20: 5.4, 30: 8.1}[code]
def fits(need, have):
    return need <= have
def dp_link(dpcd):
    return link(dpcd[1]), dpcd[2] & 0x1F
def dp_fits(dpcd, clock_mhz, bpp):
    rate, lanes = dp_link(dpcd)
    return fits(clock_mhz * bpp / 1000, rate * lanes * a / b)
'''
FIT = 'rate * lanes * 8 / 10'
WRONG = {
    'no mask': ('dpcd[2] & 0x1F', 'dpcd[2]'),
    'a mask one bit too wide': ('0x1F', '0x3F'),
    'a mask too narrow for four lanes': ('0x1F', '0x03'),
    'the byte before': ('dpcd[1]', 'dpcd[0]'),
    'lanes counted from zero': ('dpcd[2] & 0x1F', '(dpcd[2] & 0x1F) + 1'),
    'the two values swapped': ('(RATES[dpcd[1]], dpcd[2] & 0x1F)', '(dpcd[2] & 0x1F, RATES[dpcd[1]])'),
    'one rate missing': ('0x06: 1.62, ', ''),
    'no coding': (FIT, 'rate * lanes'),
    'the coding of the UHBR rates': (FIT, 'rate * lanes * 128 / 132'),
    'the coding of FRL': (FIT, 'rate * lanes * 16 / 18'),
    'a quarter off, not a fifth': (FIT, 'rate * lanes * 0.75'),
    'the coding taken off twice': (FIT, 'rate * lanes * 0.64'),
    'always four lanes': (FIT, 'rate * 4 * 8 / 10'),
    'one lane only': (FIT, 'rate * 8 / 10'),
    'always the fastest rate': (FIT, '8.1 * lanes * 8 / 10'),
    'an exact fit refused': ('<= ' + FIT, '< ' + FIT),
    'the comparison turned round': ('<= ' + FIT, '>= ' + FIT),
    'always 24 bits': ('* bpp', '* 24'),
    'three colours counted twice': ('* bpp', '* bpp * 3'),
    'the 600 MHz limit of TMDS': ('return clock_mhz', 'return clock_mhz <= 600 and clock_mhz'),
    'the 18 Gbit/s limit of TMDS': (FIT, 'min(18 / 0.8, rate * lanes) * 8 / 10'),
    'the clock without blanking': ('clock_mhz * bpp', 'clock_mhz * bpp * (3840 * 2160) / (4400 * 2250)'),
}


def verdict(solution, cases):
    space = {}
    try:
        exec(solution, space)
        exec(cases, space)
    except Exception as err:  # a wrong answer may also stop with an error, as it would on the page
        return repr(err)
    return ''


def check_exercise(chapter):
    row = next(b for b in chapter['blocks'] if b.get('id') == 'hdmi-ex-dp-link')
    solution, cases = row['solution'], row['check']
    assert not verdict(solution, cases), verdict(solution, cases)
    assert verdict(row['starter'], cases), 'the starter passes'
    for label, text in RIGHT.items():
        assert not verdict(text, cases), f'refused a right answer ({label}): {verdict(text, cases)}'
    for label, (old, new) in WRONG.items():
        assert old in solution, (label, old)
        assert verdict(solution.replace(old, new), cases), 'accepted a wrong answer: ' + label


def check_chapter(chapter):
    assert chapter['title'] == 'TV, HDMI and DisplayPort' and 'DisplayPort' in chapter['sub']
    ids = [b['id'] for b in chapter['blocks'] if b['t'] == 'h']
    for first, then in (('what-panel-a-offers', 'displayid'), ('displayid', 'control'), ('software', 'displayport'),
                        ('displayport', 'dp-aux'), ('dp-aux', 'dp-adapters'), ('dp-adapters', 'mistakes')):
        assert ids.index(then) == ids.index(first) + 1, (first, then, ids)
    rates = next(b for b in chapter['blocks'] if b['t'] == 'table' and b['head'][0] == 'Rate name')
    assert len(rates['rows']) == 7
    for name, speed, code, data, _ in rates['rows']:
        share = {'8b/10b': 0.8, '128b/132b': 0.9671}[code]
        assert data == f'{4 * float(speed) * share:.2f}', (name, data)
    codes = next(b for b in chapter['blocks'] if b['t'] == 'table' and b['head'][0] == 'Byte at address 1')
    assert codes['rows'] == [['06', '1.62'], ['0A', '2.7'], ['14', '5.4'], ['1E', '8.1']], codes['rows']
    adapters = next(b['code'] for b in chapter['blocks'] if b['t'] == 'code' and b['lang'] == 'ascii' and 'passive' in b['code'])
    for sender, link, adapter, screen in (('DP++', 'TMDS', 'passive adapter', 'HDMI'), ('DP', 'DP', 'active adapter', 'HDMI'), ('HDMI', 'HDMI', 'active converter', 'DP')):
        assert re.search(rf'^{re.escape(sender)} +\S*--{link}-+>\S* {adapter} +\S*-->\S* {screen}$', adapters, re.M), (sender, adapters)
    wires = next(b['code'] for b in chapter['blocks'] if b['t'] == 'code' and b['lang'] == 'ascii' and 'hot plug' in b['code'])
    assert re.search(r'lanes =+>', wires) and re.search(r'<-+ AUX: both ways -+>', wires) and re.search(r'<-+ hot plug: one wire -+⟫', wires), wires
    check = next(b for b in chapter['blocks'] if b.get('id') == 'hdmi-check-dp')
    right = [[o['text'] for o in q['options'] if o['ok']] for q in check['questions']]
    assert right == [['Reads of EDID and DPCD'], ['25.92 Gbit/s'], ['From a DP++ source to an HDMI screen'],
                     ['Its clock field stops at 655.35 MHz'], ['None'], ['AV.link']], right


def check_panel_c(chapter):
    """The bytes behind the DisplayID picture: constructed, sound, and saying what the picture says."""
    dump = (ROOT / 'labs/hdmi/zxq-panel-c.bin').read_bytes()
    assert hashlib.sha256(dump).hexdigest() == PANEL_C and len(dump) == 256
    base, ext = dump[:128], dump[128:]
    assert sum(base) % 256 == 0 and sum(ext) % 256 == 0 and ext[0] == 0x70
    clocks = [int.from_bytes(base[54:56], 'little') * 10]
    at = 5
    while at < 5 + ext[2]:
        if ext[at] == 0x22:
            clocks.append(int.from_bytes(ext[at + 3:at + 6], 'little') + 1)
        at += 3 + ext[at + 2]
    assert clocks == [594000, 1188000], clocks
    listing = (ROOT / 'labs/hdmi/edid-panel-c-check.txt').read_text(encoding='utf-8')
    printed = bytes.fromhex(''.join(re.findall(r'^((?:[0-9a-f]{2} ){15}[0-9a-f]{2})$', listing, re.M)))
    assert printed == dump and 'EDID conformity: PASS' in listing
    picture = next(b['code'] for b in chapter['blocks'] if b['t'] == 'code' and b['lang'] == 'ascii' and 'panel C' in b['code'])
    for clock in clocks:
        assert f'{clock // 1000} MHz' in picture and f'{clock / 1000:.6f} MHz' in listing, clock


def layout(browser, shots):
    for scheme, width in (('light', 1280), ('dark', 1280), ('light', 390), ('dark', 390)):
        page = browser.new_page(viewport={'width': width, 'height': 1100}, color_scheme=scheme, reduced_motion='reduce')
        page.goto(BASE + 'hdmi')
        lab(page)
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth'), (scheme, width)
        pictures = page.locator('main .ascii')
        assert pictures.count() == 4, pictures.count()
        for number, picture in enumerate(pictures.all()):
            spare = picture.evaluate("""el => [el, ...el.querySelectorAll('*')].every(x => x.scrollWidth <= x.clientWidth + 1 || getComputedStyle(x).display === 'inline')""")
            assert spare, f'text picture {number + 1} is cut off at {width} px'
            if shots:
                picture.screenshot(path=shots / f'hdmi-{scheme}-{width}-picture{number + 1}.png')
        if shots:
            lab(page).screenshot(path=shots / f'hdmi-{scheme}-{width}-lab.png')
            for link in ('hdmi/displayid', 'hdmi/control', 'hdmi/displayport', 'hdmi/dp-aux', 'hdmi/dp-adapters'):
                page.goto(BASE + link)
                page.wait_for_timeout(300)
                page.screenshot(path=shots / f'hdmi-{scheme}-{width}-{link[5:]}.png')
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get('CODEX_CHROMIUM'))
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('request', lambda call: call.url.startswith((ORIGIN, 'data:', 'blob:')) or errors.append('asks for ' + call.url))
        page.goto(BASE + 'hdmi')
        chapter = page.evaluate("() => window.__BOOK.chapters.find(c => c.id === 'hdmi')")
        check_chapter(chapter)
        check_panel_c(chapter)
        check_exercise(chapter)
        check_lab(page)
        layout(browser, args.shots)
        assert not errors, errors
        browser.close()
    print('DisplayPort lab (72 settings), exercise, DisplayID record and layout passed.')


if __name__ == '__main__':
    main()
