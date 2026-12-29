"""Check the streaming models, media downloads and local project."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from itertools import product
from pathlib import Path
import runpy
import tempfile
from threading import Thread
from urllib.request import ProxyHandler, build_opener
import zipfile

from playwright.sync_api import expect, sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'docs/media/research/streaming-checks.py'
LABS = {
    'buffer': ('strbuffer', '50 s', ('10 s', '12.5 s', 'Never')),
    'abr': ('strabr', '3', ('6', '1', '5.6')),
    'live': ('strlive', '32 s', ('12 s', '10 s', '42 s')),
    'jitter': ('strjitter', '80 ms', ('50 ms', '55 ms', '110 ms')),
}


# wrong answers of the build review, besides those of the brief: each replaces a function of the solution
WRONG = {
    'summary': ("""def summary(text):
    seconds = [float(x[8:].split(",")[0]) for x in text.splitlines() if x.startswith("#EXTINF:")]
    return len(seconds), sum(seconds), all(int(d + 0.5) <= 6 for d in seconds), "#EXT-X-ENDLIST" not in text
""",),
    'choose': ("""def choose(variants, throughput, share):
    fitting = [v for v in variants if v[0] <= 0.8 * throughput]
    return (max(fitting) if fitting else min(variants))[1]
""",),
    'lost': ("""def lost(n):
    at = {(x - n[0] + 32768) % 65536 - 32768 for x in n}
    return max(at) + 1 - sum(1 for a in at if a >= 0)
""", """def lost(n):
    at, last = {0}, 0
    for a, b in zip(n, n[1:]):
        last += (b - a + 32768) % 65536 - 32768
        at.add(last)
    return last + 1 - sum(1 for a in at if 0 <= a <= last)
"""),
}


def lab(page, name):
    return page.locator(f'#lab-streaming-{name}[data-w="{LABS[name][0]}"]')


def evidence(box):
    return box.locator('.v3-results')


def select(box, label, option):
    before = evidence(box).inner_text()
    box.get_by_label(label, exact=True).select_option(str(option))
    assert evidence(box).inner_text() != before, (label, option, before)


def answer(box, right, wrong):
    group = box.get_by_role('group')
    expect(group.get_by_role('radio')).to_have_count(4)
    seen = set()
    for choice in (*wrong, right):
        group.get_by_role('radio', name=choice, exact=True).check()
        group.get_by_role('button', name='Check').click()
        reply = group.get_by_role('status').inner_text()
        assert reply and reply.startswith('Right.') == (choice == right), (choice, reply)
        seen.add(reply)
    assert len(seen) == 4


def models(page, spec):
    for name, (_, right, wrong) in LABS.items():
        expect(lab(page, name).get_by_role('img')).to_be_visible(timeout=3000)
        answer(lab(page, name), right, wrong)

    buffer = lab(page, 'buffer')
    labels = ('Film rate', 'Link rate', 'Play after storing', 'Ten-second dip')
    for setting in product((2, 3, 6), (2, 4, 8), (2, 5, 10), ('on', 'off')):
        for label, option in zip(labels, setting):
            buffer.get_by_label(label, exact=True).select_option(str(option))
        begun, stalls, stopped, trace = spec['buffer_lab'](*setting[:3], setting[3] == 'on')
        shown = evidence(buffer).inner_text()
        assert f'Playback starts in second {begun + 1}.' in shown, (setting, shown)
        assert f'Stalls: {stalls}. Seconds without a picture: {stopped}.' in shown, (setting, shown)
        rows = evidence(buffer).get_by_role('row').all_inner_texts()[1:]
        assert [abs(float(row.split()[1]) - trace[10 * i + 9]) < 0.011 for i, row in enumerate(rows)] == [True] * 6, (setting, rows)

    abr = lab(page, 'abr')
    for rule in ('share:80', 'share:150', 'pin:1', 'pin:3', 'pin:6', 'share:50'):
        select(abr, 'Rendition rule', rule)
        mode, value = rule.split(':')
        expected = spec['abr_lab'](share=int(value) / 100) if mode == 'share' else spec['abr_lab'](pin=int(value))
        table = evidence(abr).get_by_role('row').all()[1:]
        assert len(table) == 6
        for row, result in zip(table, expected):
            actual = tuple(float(cell) for cell in row.get_by_role('cell').all_inner_texts()[1:])
            assert all(abs(a - b) < 0.006 for a, b in zip(actual, result)), (actual, result)

    live = lab(page, 'live')
    for segment in (4, 6, 2):
        select(live, 'Segment length', segment)
        for parts in ('on', 'off'):
            select(live, 'Partial segments', parts)
            low, high, fetches, keyframes = spec['live_lab'](segment, parts == 'on')
            for phrase in (f'{low} to {high} s behind', f'{fetches:g} fetches', f'at least {keyframes:g} key frames'):
                expect(evidence(live)).to_contain_text(phrase)

    jitter = lab(page, 'jitter')
    for wait in (75, 100, 130, 50):
        select(jitter, 'Playout delay', wait)
        late, mean = spec['jitter_lab'](wait)
        expect(evidence(jitter)).to_contain_text(f'Late packets: {late}. Mean wait of packets in time: {mean:.2f} ms.')

    for name in LABS:
        box = lab(page, name)
        first = box.get_by_role('radio').first
        first.focus()
        page.keyboard.press('ArrowDown')
        expect(box.get_by_role('radio').nth(1)).to_be_checked()
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        assert box.get_by_role('status').inner_text()


def exercises(page, spec):
    blocks = page.evaluate("""() => window.__BOOK.chapters.find(chapter => chapter.id === 'streaming')
        .blocks.filter(block => block.t === 'exercise' && block.type === 'py')""")
    assert len(blocks) == 3
    for block in blocks:
        solution, checks = block['solution'], block['check']
        exec(solution + '\n' + checks, {})
        for name, variants in spec['WRONG'].items():
            if f'def {name}(' not in solution:
                continue
            for variant in (*variants, *WRONG.get(name, ())):
                try:
                    exec(solution + '\n' + variant + '\n' + checks, {})
                except (AssertionError, ValueError, IndexError):
                    continue
                raise AssertionError(f'{name}: wrong solution passed: {variant}')


@contextmanager
def serve(handler, folder):
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(handler, directory=str(folder))) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/'
        finally:
            server.shutdown()
            worker.join()


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def project(page):
    for step in page.locator('#streaming-project details.step').all():
        step.evaluate('step => { step.open = true; }')
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for name in ('stream.zip', 'make.py', 'check_stream-solved.py'):
            with page.expect_download() as pending:
                page.get_by_role('button', name='Download ' + name, exact=True).click()
            pending.value.save_as(folder / name)
            assert (folder / name).read_bytes() == (ROOT / 'labs/streaming' / name).read_bytes()

        with zipfile.ZipFile(folder / 'stream.zip') as archive:
            assert all(name.startswith('stream/') for name in archive.namelist())
            archive.extractall(folder)
        stream = folder / 'stream'
        for name in ('check_stream.py', 'live.py'):
            assert (stream / name).read_bytes() == (ROOT / 'labs/streaming' / name).read_bytes()

        starter = runpy.run_path(str(stream / 'check_stream.py'))
        with serve(Quiet, stream) as url:
            solved = runpy.run_path(str(folder / 'check_stream-solved.py'))
            report = solved['inspect_stream'](url + 'master.m3u8')
            assert [item['name'] for item in report] == ['low', 'mid', 'high']
            low, mid, high = report
            assert [row['key'] for row in low['segments']] == [True, False, False, True, False, False]
            assert [row['status'] for row in mid['segments']] == [200, 200, 200, 200, 404, 200]
            assert high['declared_peak'] == high['average'] < high['peak']
            assert all(item['peak'] == item['declared_peak'] for item in (low, mid))
            assert not starter['first_video']((stream / 'low/seg2.ts').read_bytes()) & 0x40

        live = runpy.run_path(str(stream / 'live.py'))
        first = live['playlist'](6)
        later = live['playlist'](14)
        assert '#EXT-X-MEDIA-SEQUENCE:0' in first
        assert '#EXT-X-MEDIA-SEQUENCE:4' in later and '#EXT-X-DISCONTINUITY\n' in later
        with serve(live['Live'], stream) as url:
            opener = build_opener(ProxyHandler({}))
            with opener.open(url + 'live.m3u8', timeout=3) as response:
                assert response.headers.get_content_type() == 'application/vnd.apple.mpegurl'
                assert '#EXT-X-ENDLIST' not in response.read().decode()


def layout(browser, shots):
    for theme, width in (('light', 1100), ('dark', 1100), ('light', 390), ('dark', 390)):
        page = browser.new_page(color_scheme=theme, reduced_motion='reduce',
                                viewport={'width': width, 'height': 1000})
        page.goto(BASE + 'streaming')
        expect(lab(page, 'buffer').get_by_role('img')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if not page.locator('main .art').count():
            page.evaluate("""() => {
                const heading = document.querySelector('main h2');
                heading.before(window.__widgets.art({
                    id: 'streaming',
                    cap: 'A list of short pieces on a server, and a player that keeps a few seconds in hand. While there is something in hand, the picture moves.',
                }));
            }""")
        expect(page.locator('main .art svg')).to_be_visible()
        assert page.evaluate("document.querySelectorAll('main .v3-streaming audio, main .v3-streaming video').length === 0")
        if shots:
            page.set_viewport_size({'width': width, 'height': 1800})
            for i, figure in enumerate(page.locator('main .art, main .ascii, main .v3-streaming').all()):
                figure.screenshot(path=shots / f'streaming-{theme}-{width}-{i:02}.png')
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shots', type=Path)
    options = parser.parse_args()
    if options.shots:
        options.shots.mkdir(parents=True, exist_ok=True)
    spec = runpy.run_path(str(SPEC))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(accept_downloads=True)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(BASE + 'streaming')
        models(page, spec)
        exercises(page, spec)
        project(page)
        layout(browser, options.shots)
        assert not errors, errors
        browser.close()
    print('Streaming labs, local HTTP project and layout passed.')


if __name__ == '__main__':
    main()
