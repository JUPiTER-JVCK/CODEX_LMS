"""The Bluetooth Classic sections of the chapter `ble`: the SBC lab, the printed figures and the project.

Lab: this file works out every number for itself from the frame formula of the A2DP specification, and compares it with the text, the table
and the drawn bars in all 96 settings. Project: done from start to finish in an empty folder with nothing but what the page offers. Where
tshark is installed it reads the capture; elsewhere that part says SKIPPED.

usage: python3 test/ble.py        (needs dist/ served, see test/served.py)
       python3 test/ble.py --shots DIR     also stores pictures of the new parts
"""
import argparse
import io
import itertools
import math
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / 'labs/ble'
MODES = ('mono', 'dual', 'stereo', 'joint')
CONTROLS = {'Sample rate': (44.1, 48), 'Mode': MODES, 'Blocks': (8, 16), 'Bands': (4, 8), 'Bitpool': (19, 35, 53)}
QUESTION = {'136 bytes': 'Right.', '74 bytes': 'Compare dual with stereo', '75 bytes': 'joint stereo', '124 bytes': 'Samples only'}
WIDEST = 1792                                                # bits of the longest frame of the lab: dual, 16 blocks, 8 bands, bitpool 53


# ---- the model: A2DP 1.4.1, appendix B.9, and the limits of 4.3.2.6 --------------------------------------------------------------
def sbc(rate, mode, blocks, bands, bitpool):
    channels = 1 if mode == 'mono' else 2
    parts = {'Header': 32, 'Join flags': bands if mode == 'joint' else 0, 'Scale factors': 4 * bands * channels,
             'Samples': blocks * bitpool * (2 if mode == 'dual' else 1)}
    bits = sum(parts.values())
    parts['Filling up the last byte'] = -bits % 8
    length = math.ceil(bits / 8)
    ms = blocks * bands / rate
    kbit = 8 * length / ms
    return parts, length, ms, kbit, 320 if channels == 1 else 512


# the recommended settings of table 4.7: rate, mode, bitpool, bytes, kbit/s; all with 16 blocks and 8 bands
for rate, mode, pool, length, kbit in ((44.1, 'mono', 19, 46, 127), (48, 'mono', 18, 44, 132), (44.1, 'joint', 35, 83, 229), (48, 'joint', 33, 79, 237),
                                       (44.1, 'mono', 31, 70, 193), (48, 'mono', 29, 66, 198), (44.1, 'joint', 53, 119, 328), (48, 'joint', 51, 115, 345)):
    assert sbc(rate, mode, 16, 8, pool)[1] == length and round(sbc(rate, mode, 16, 8, pool)[3]) == kbit, (rate, mode, pool)
assert max(sum(sbc(*s)[0].values()) for s in itertools.product(*CONTROLS.values())) == WIDEST
assert [sbc(44.1, m, 16, 8, 31)[1] for m in ('dual', 'stereo', 'joint')] == [136, 74, 75] and 2 * 16 * 31 // 8 == 124


# ---- the lab ---------------------------------------------------------------------------------------------------------------------
# every text that is painted is noted at its canvas, so that the words in the picture can be read back
LISTEN = """(() => {
    const paint = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (text, x, y) {
        (this.canvas.said ||= []).push([text, x, y]);
        return paint.apply(this, arguments);
    };
})()"""


def painted(box):
    """The seven texts of the last drawing, each with the colour of the small box in front of it."""
    return box.locator('canvas').evaluate("""canvas => {
        const dpi = canvas.width / canvas.clientWidth, c = canvas.getContext('2d');
        return canvas.said.slice(-7).map(([text, x, y]) => [text, [...c.getImageData(Math.round((x - 9) * dpi), Math.round(y * dpi), 1, 1).data.slice(0, 3)].join()]);
    }""")


def runs(box, y):
    """The colours along one line of the picture, as [colour, first pixel, width], in CSS pixels."""
    return box.locator('canvas').evaluate("""(canvas, y) => {
        const dpi = canvas.width / canvas.clientWidth, line = canvas.getContext('2d').getImageData(0, Math.round(y * dpi), canvas.width, 1).data, out = [];
        for (let x = 0; x < canvas.width; x++) {
            const colour = [...line.slice(4 * x, 4 * x + 3)].join();
            if (out.length && out[out.length - 1][0] === colour) out[out.length - 1][2] += 1 / dpi;
            else out.push([colour, x / dpi, 1 / dpi]);
        }
        return out;
    }""", y)


def tokens(box, *names):
    """The colours behind some CSS names, as the canvas paints them."""
    return box.evaluate("""(root, names) => names.map(name => {
        const ctx = document.createElement('canvas').getContext('2d');
        ctx.fillStyle = getComputedStyle(root.querySelector('.v3lab')).getPropertyValue(name).trim();
        ctx.fillRect(0, 0, 1, 1);
        return [...ctx.getImageData(0, 0, 1, 1).data.slice(0, 3)].join();
    })""", names)


def bars(box):
    """Width of each part of the frame, then the rate bar and its limit, in shares of the full bar."""
    head, flags, scale, samples, good, bad, mark = tokens(box, '--mute', '--fg', '--v3-alt', '--v3-accent', '--ok', '--bad', '--fg')
    wide, tall = box.locator('canvas').evaluate('c => [c.clientWidth, c.clientHeight]')
    left, right, unit = 12, wide - 12, tall / 140
    size = lambda line, colour: sum(w for c, _, w in line if c == colour) / (right - left)
    frame, rate = runs(box, 29 * unit), runs(box, 101 * unit)
    limit = next(((x + w / 2 - left) / (right - left) for c, x, w in runs(box, 116 * unit) if c == mark), None)
    reach = lambda colour: max(((x + w - left) / (right - left) for c, x, w in rate if c == colour), default=0)      # the mark of the limit stands in the bar
    return [size(frame, c) for c in (head, flags, scale, samples)], reach(good), reach(bad), limit, 1.6 / (right - left)


def lab(page):
    box = page.locator('#lab-ble-sbc[data-w="blesbc"]')
    results = box.locator('.v3-results')
    expect(box.get_by_role('img')).to_be_visible()

    def choose(setting):
        for label, value in zip(CONTROLS, setting):
            box.get_by_label(label, exact=True).select_option(str(value))
        return results.inner_text(), box.locator('canvas').evaluate('c => c.toDataURL()'), box.get_by_role('img').get_attribute('aria-label')

    assert [box.get_by_label(label, exact=True).input_value() for label in CONTROLS] == ['44.1', 'joint', '16', '8', '53'], 'the setting of the text comes first'
    names = ('Header', 'Join flags', 'Scale factors', 'Samples')
    legend = [list(pair) for pair in zip(names, tokens(box, '--mute', '--fg', '--v3-alt', '--v3-accent'))]
    seen = {}
    for setting in itertools.product(*CONTROLS.values()):
        text, picture, words = seen[setting] = choose(setting)
        parts, length, ms, kbit, limit = sbc(*setting)
        rows = {row.split('\t')[0].strip(): row.split('\t')[1].strip() for row in results.get_by_role('row').all_inner_texts()[1:]}
        assert rows == {name: f'{bits:,}' for name, bits in parts.items()}, (setting, rows)
        verdict = 'within' if kbit <= limit else 'over'
        for said in (f'One frame: {length} bytes for {ms:.2f} ms of sound.', f'Bit rate: {kbit:,.0f} kbit/s.',
                     'A2DP’s limit: 320 kbit/s for mono, 512 for two channels.', f'This setting is {verdict} the limit.'):
            assert said in text, (setting, said, text)
        assert words == (f'One frame of {length} bytes: ' + ', '.join(f'{name.lower()} {parts[name]} bits' for name in names)
                         + f'. The bit rate is {kbit:,.0f} kbit/s, {verdict} the limit of {limit}.'), (setting, words)
        said = painted(box)
        assert [said[i][0] for i in (0, 5, 6)] == [f'One frame: {length} bytes', f'Bit rate: {kbit:,.0f} kbit/s, {verdict} the limit', f'limit {limit}'], (setting, said)
        assert said[1:5] == legend, (setting, said, legend)
        assert not re.search(r'\b136\b', text + words), ('the answer is shown', setting)
        drawn, good, bad, mark, slack = bars(box)
        for name, share in zip(parts, drawn):
            assert abs(share - parts[name] / WIDEST) <= slack, (setting, name, share * WIDEST, parts[name])
        shown = good if verdict == 'within' else bad
        assert abs(shown - kbit / 1400) <= slack and (good == 0 or bad == 0), (setting, good, bad, kbit)
        assert mark is not None and abs(mark - limit / 1400) <= slack, (setting, mark)
    names = list(CONTROLS)
    for setting, now in seen.items():
        for i, name in enumerate(names):
            others = [seen[setting[:i] + (v,) + setting[i + 1:]] for v in CONTROLS[name] if v != setting[i]]
            assert all(now[0] != other[0] and now[1] != other[1] for other in others), (name, 'does not change the evidence', setting)
    assert sum('is over the limit' in text for text, _, _ in seen.values()) == 34

    group = box.get_by_role('group')
    asked = re.fullmatch(r'Dual channel, ([\d.]+) kHz, (\d+) blocks, (\d+) bands, bitpool (\d+)\. How many bytes is one frame\?', group.locator('legend').inner_text())
    rate, *rest = asked.groups()
    assert sbc(float(rate), 'dual', *map(int, rest))[1] == 136, 'the right answer belongs to the question'
    expect(group.get_by_role('radio')).to_have_count(4)
    group.get_by_role('button', name='Check').click()
    expect(group.get_by_role('status')).to_have_text('Choose an answer first.')
    replies = set()
    for choice, part in QUESTION.items():
        group.get_by_role('radio', name=choice, exact=True).check()
        expect(group.get_by_role('status')).to_have_text('')
        group.get_by_role('button', name='Check').click()
        reply = group.get_by_role('status').inner_text()
        assert part in reply and reply.startswith('Right.') == (choice == '136 bytes'), (choice, reply)
        replies.add(reply)
    assert len(replies) == 4
    # and with the keyboard alone
    group.get_by_role('radio').first.focus()
    page.keyboard.press('ArrowDown')
    expect(group.get_by_role('radio').nth(1)).to_be_checked()
    page.keyboard.press('Tab')
    page.keyboard.press('Enter')
    assert group.get_by_role('status').inner_text()
    box.get_by_label('Mode', exact=True).focus()
    before = results.inner_text()
    page.keyboard.press('ArrowUp')
    assert results.inner_text() != before


# ---- the project, from an empty folder -------------------------------------------------------------------------------------------
# frame lengths that a reader could write by mistake; each must miss the end of the data or a start of a frame
WRONG = {
    'every channel has the whole bitpool': lambda pool: 4 + 8 + math.ceil((8 + 2 * 16 * pool) / 8),
    'no join flags': lambda pool: 4 + 8 + math.ceil(16 * pool / 8),
    'scale factors of one channel': lambda pool: 4 + 4 + math.ceil((8 + 16 * pool) / 8),
    'no header': lambda pool: 8 + math.ceil((8 + 16 * pool) / 8),
    'the largest bitpool of the range': lambda pool: 4 + 8 + math.ceil((8 + 16 * 53) / 8),
    'eight blocks': lambda pool: 4 + 8 + math.ceil((8 + 8 * pool) / 8),
}
RIGHT = {
    'in bits': lambda pool: (32 + 8 + 64 + 16 * pool + 7) // 8,
    'the specification': lambda pool: 4 + (4 * 8 * 2) // 8 + math.ceil((1 * 8 + 16 * pool) / 8),
    'simplified': lambda pool: 13 + 2 * pool,
}


def fits(data, count, length):
    return count * length == len(data) and all(data[i * length] == 0x9C for i in range(count))


def media_packets(pcap):
    """The bytes that Wireshark copies for each packet on the media channel: without the four bytes of direction."""
    at, found = 24, []
    while at < len(pcap):
        size = int.from_bytes(pcap[at + 8:at + 12], 'little')
        body, at = pcap[at + 20:at + 16 + size], at + 16 + size
        if body[0] == 2 and body[7:9] == b'\x42\x00':
            found.append(body)
    return found


def project(page):
    blocks = page.evaluate("window.__BOOK.chapters.find(c => c.id === 'ble').blocks")
    steps = next(b for b in blocks if b['t'] == 'project' and b['id'] == 'ble-project-a2dp')
    assert steps['time'] == 60 and sum(b['t'] == 'h' for b in steps['blocks']) == 6
    for step in page.locator('#ble-project-a2dp details.step').all():
        step.evaluate('step => { step.open = true; }')
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for name in ('a2dp-hex.txt', 'make_a2dp.py'):
            with page.expect_download() as pending:
                page.locator('#ble-project-a2dp').get_by_role('button', name='Download ' + name, exact=True).click()
            pending.value.save_as(folder / name)
            assert (folder / name).read_bytes() == (LABS / name).read_bytes()
        # the line that saves the capture, exactly as printed
        line = next(b['code'] for b in steps['blocks'] if b['t'] == 'code' and 'fromhex' in b['code'] and b['lang'] == 'sh')
        tools = folder / 'bin'
        tools.mkdir()
        (tools / 'python3').symlink_to(sys.executable)
        made = subprocess.run(['sh', '-c', line], cwd=folder, capture_output=True, text=True, env={'PATH': f'{tools}:/usr/bin:/bin'})
        assert made.returncode == 0 and not made.stdout + made.stderr, made
        pcap = (folder / 'a2dp.pcap').read_bytes()
        recipe = runpy.run_path(str(folder / 'make_a2dp.py'))
        assert pcap == recipe['capture'](), 'the recipe makes the same capture'
        subprocess.run([sys.executable, 'make_a2dp.py'], cwd=folder, check=True)
        assert (folder / 'a2dp-hex.txt').read_bytes() == (LABS / 'a2dp-hex.txt').read_bytes()

        packets = media_packets(pcap)
        assert len(packets) == 4
        for packet in packets:
            count, data = packet[21] & 15, packet[22:]
            assert (count, len(data), data[1], data[2]) == (5, 235, 0xBD, 17)
            for name, length in RIGHT.items():
                assert fits(data, count, length(data[2])), name
            for name, length in WRONG.items():
                assert not fits(data, count, length(data[2])), name
        (folder / 'frames.py').write_text(next(b['code'] for b in steps['blocks'] if b['t'] == 'code' and b.get('attrs', {}).get('name') == 'frames.py') + '\n')
        printed = next(b['code'] for b in steps['blocks'] if b['t'] == 'code' and b['lang'] == 'term' and 'frames.py' in b['code'])
        for packet in packets:
            got = subprocess.run([sys.executable, 'frames.py', packet.hex()], cwd=folder, capture_output=True, text=True, check=True).stdout
            assert got.strip() == '\n'.join(printed.splitlines()[1:]).strip(), got
        assert f'{sbc(44.1, "joint", 16, 8, 17)[3]:.1f} kbit/s' in printed and '129.5 kbit/s' in printed
        # the findings of the last step, and the rate that an earlier step gives away
        table = {row[0]: row[1] for b in steps['blocks'] if b['t'] == 'table' for row in b['rows']}
        assert table['PSMs'].startswith(f'`0x{recipe["SDP"]:04x}` for SDP, then `0x{recipe["AVDTP"]:04x}` for AVDTP twice'), table
        assert table['A media packet'] == '22 bytes up to and including the count byte, then 235 bytes: five frames of 47, each with bitpool 17', table
        assert [x.hex() for x in re.findall(b'\x07\x06\x00\x00(.{4})', pcap, re.S)] == ['3fff0235', '21150235'], 'what is offered and what is set'
        assert table['The sink offers'] == '44.1 and 48 kHz, all four modes, 4 to 16 blocks, 4 or 8 bands, bitpool 2 to 53', table
        assert table['The source sets'] == '44.1 kHz, joint stereo, 16 blocks, 8 bands, bitpool 2 to 53', table
        assert any('You should get 129.5 kbit/s.' in b.get('text', '') for b in steps['blocks'])
        # a packet that lost a byte is not called whole
        got = subprocess.run([sys.executable, 'frames.py', packets[0][:-1].hex()], cwd=folder, capture_output=True, text=True)
        assert got.returncode and not got.stdout and 'do not fill' in got.stderr, got

        if not shutil.which('tshark'):
            print('SKIPPED: tshark is not installed')
            return
        seen = subprocess.run(['tshark', '-r', 'a2dp.pcap'], cwd=folder, capture_output=True, text=True, check=True).stdout
        for want in ('Connection Request (SDP', 'Connection Request (AVDTP', 'Command - Discover', 'GetCapabilities - Audio SBC', 'bitpool: 2..53',
                     'SetConfiguration', 'JointStereo | block: 16', 'Command - Open', 'Command - Start', 'Frames=5'):
            assert want in seen, want
        assert 'Malformed' not in seen and seen.count('Connection Request (AVDTP') == 2
        tree = subprocess.run(['tshark', '-r', 'a2dp.pcap', '-V'], cwd=folder, capture_output=True, text=True, check=True).stdout
        assert tree.count('.... 0101 = Number of Frames: 5') == 4 and tree.count('Bitpool: 17') == 20


def printed(page):
    """The run block of the section prints what stands under it, and its rates are the model's."""
    blocks = page.evaluate("window.__BOOK.chapters.find(c => c.id === 'ble').blocks")
    ids = [b.get('id') for b in blocks if b['t'] == 'h']
    assert ids[ids.index('sc'):ids.index('weak') + 1] == ['sc', 'bredr', 'a2dp', 'weak'], ids
    place = [b.get('id') for b in blocks]
    section = blocks[place.index('a2dp'):place.index('weak')]
    prose = ' '.join(b['text'] for b in section if b['t'] == 'p')
    _, length, _, kbit, _ = sbc(44.1, 'joint', 16, 8, 53)
    for text in (f'a bitpool of 53 for high quality. That makes a frame of {length} bytes and a rate of {kbit:.0f} kbit/s, under a quarter of',
                 f'{44.1 * 16 * 2:,.0f}. A2DP allows at most {sbc(44.1, "mono", 16, 8, 53)[4]} kbit/s for mono and {sbc(44.1, "dual", 16, 8, 53)[4]} for two channels.'):
        assert text in prose, text
    # the two sums of the picture, worked out as they are printed
    picture = next(b['code'] for b in section if b['t'] == 'code' and 'round_up' in b['code'])
    one, two = (' '.join(x.split()).replace(' x ', ' * ') for x in re.search(r'mono, dual:(.+?)stereo, joint:(.+?)J = 1', picture, re.S).groups())
    for mode, blocks_, bands, pool in itertools.product(MODES, (4, 8, 12, 16), (4, 8), (17, 53)):
        names = {'blocks': blocks_, 'bands': bands, 'bitpool': pool, 'channels': 1 if mode == 'mono' else 2, 'J': int(mode == 'joint'), 'round_up': math.ceil}
        assert eval(one if mode in ('mono', 'dual') else two, names) == sbc(44.1, mode, blocks_, bands, pool)[1], (mode, blocks_, bands, pool)
    block = next(b for b in blocks if b['t'] == 'code' and b['lang'] == 'run' and 'def sbc(' in b['code'])
    out = io.StringIO()
    with redirect_stdout(out):
        exec(block['code'], names := {})
    for rate, (mode, joint), blocks, bands, pool in itertools.product((44.1, 48), (('mono', 0), ('stereo', 0), ('joint', 1)), (4, 8, 12, 16), (4, 8), (17, 53)):
        length, kbit = names['sbc'](rate, pool, 1 if mode == 'mono' else 2, joint, blocks, bands)
        want = sbc(rate, mode, blocks, bands, pool)
        assert length == want[1] and abs(kbit - want[3]) < 1e-9, (rate, mode, blocks, bands, pool)
    assert out.getvalue().rstrip('\n') == block['out'], out.getvalue()
    for text in out.getvalue().splitlines():
        rate, pool, mode, length, kbit = re.fullmatch(r' *([\d.]+) kHz +bitpool (\d+) +(\w+) +(\d+) bytes +([\d.]+) kbit/s', text).groups()
        want = sbc(float(rate), mode, 16, 8, int(pool))
        assert (want[1], f'{want[3]:.1f}') == (int(length), kbit) and want[3] <= want[4], text


def layout(browser, shots):
    for theme, width in (('light', 1100), ('dark', 1100), ('light', 390), ('dark', 390)):
        page = browser.new_page(color_scheme=theme, reduced_motion='reduce', viewport={'width': width, 'height': 1000})
        page.goto(BASE + 'ble')
        box = page.locator('#lab-ble-sbc')
        expect(box.get_by_role('img')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (theme, width)
        assert box.evaluate("""box => {
            const set = box.querySelector('fieldset').getBoundingClientRect(), text = box.querySelector('legend').getBoundingClientRect();
            return text.top >= set.top && text.left >= set.left && text.right <= set.right && box.scrollWidth <= box.clientWidth;
        }"""), 'the question stays inside its box'
        # the four names under the frame do not run over the edge or into each other
        names = box.locator('canvas').evaluate("""canvas => {
            const c = canvas.getContext('2d'), dpi = canvas.width / canvas.clientWidth, back = [...c.getImageData(1, 1, 1, 1).data].join();
            const row = c.getImageData(Math.round((canvas.clientWidth - 8) * dpi), Math.round(41 * canvas.clientHeight / 140 * dpi), Math.round(8 * dpi), Math.round(28 * canvas.clientHeight / 140 * dpi)).data;
            for (let i = 0; i < row.length; i += 4) if ([...row.slice(i, i + 4)].join() !== back) return false;
            return true;
        }""")
        assert names, (theme, width, 'the names under the frame reach the edge')
        inks = [[int(n) for n in ink.split(',')] for ink in tokens(box, '--mute', '--fg', '--v3-alt', '--v3-accent')]
        assert all(math.dist(a, b) > 60 for a, b in itertools.combinations(inks, 2)), (theme, 'two parts of the frame look alike', inks)
        if shots:
            for step in page.locator('#ble-project-a2dp details.step').all():
                step.evaluate('step => { step.open = true; }')
            page.set_viewport_size({'width': width, 'height': 2400})
            box.screenshot(path=shots / f'ble-{theme}-{width}-lab.png')
            page.locator('#ble-project-a2dp').screenshot(path=shots / f'ble-{theme}-{width}-project.png')
            for name in ('bredr', 'a2dp'):
                page.locator(f'[id="ble/{name}"]').scroll_into_view_if_needed()
                page.evaluate("id => document.getElementById(id).scrollIntoView()", f'ble/{name}')
                page.screenshot(path=shots / f'ble-{theme}-{width}-{name}.png')
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shots', type=Path)
    options = parser.parse_args()
    if options.shots:
        options.shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(accept_downloads=True)
        page.add_init_script(LISTEN)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(BASE + 'ble')
        printed(page)
        lab(page)
        project(page)
        layout(browser, options.shots)
        assert not errors, errors
        browser.close()
    print('Bluetooth Classic: the lab in 96 settings, the printed figures, the project and the layout passed.')


if __name__ == '__main__':
    main()
