"""Browser evidence and offline project for Video: Frames and Codecs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import zipfile

from playwright.sync_api import expect, sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / 'docs/media/research/video-checks.py'
LABS = {
    'motion': 'vidmotion', 'fields': 'vidfields', 'gop': 'vidgop',
    'quality': 'vidsize', 'sync': 'vidsync',
}
ANSWERS = {
    'motion': ('12 px', ('24 px', '6 px', '0 px')),
    'fields': ('10 px', ('20 px', '0 px', '500 px')),
    'gop': ('71', ('251', '70', '161')),
    'quality': ('The bit rate rises a lot. Quality stays about the same.',
                ('Same bit rate, worse picture', 'Almost no change', 'The bit rate falls')),
    'sync': ('240 ms late', ('240 ms early', '24 ms late', 'Still in step')),
}


def lab(page, name):
    return page.locator(f'#lab-video-{name}[data-w="{LABS[name]}"]')


def results(box):
    return box.locator('.v3-results')


def drawing(box):
    return box.locator('canvas').evaluate('canvas => canvas.toDataURL()')


def cells(box, cell, top, columns, rows, pictures=1):
    """The colour in the middle of every cell of the pictures drawn side by side, 12 px apart."""
    return box.locator('canvas').evaluate("""(canvas, [cell, top, columns, rows, pictures]) => {
        const ctx = canvas.getContext('2d'), scale = canvas.width / canvas.clientWidth;
        const stride = columns * cell + 12, left = Math.floor((canvas.clientWidth - (stride * pictures - 12)) / 2);
        return Array.from({ length: pictures }, (_, n) => Array.from({ length: rows }, (_, y) => Array.from({ length: columns }, (_, x) =>
            [...ctx.getImageData(Math.floor((left + n * stride + (x + .5) * cell) * scale), Math.floor((top + (y + .5) * cell) * scale), 1, 1).data])));
    }""", [cell, top, columns, rows, pictures])


def bars(box, y):
    """The inked stretches of one line of the canvas as (start, end) in CSS pixels, and the canvas width."""
    ink, scale, width = box.locator('canvas').evaluate("""(canvas, y) => {
        const scale = canvas.width / canvas.clientWidth;
        const line = canvas.getContext('2d').getImageData(0, Math.floor(y * scale), canvas.width, 1).data;
        const differs = i => [0, 1, 2, 3].some(c => Math.abs(line[4 * i + c] - line[c]) > 3);
        return [Array.from({ length: canvas.width }, (_, i) => differs(i)), scale, canvas.clientWidth];
    }""", y)
    edges = [i for i in range(1, len(ink)) if ink[i] != ink[i - 1]]
    return [(a / scale, b / scale) for a, b in zip(edges[::2], edges[1::2], strict=True)], width


def select(box, label, option):
    before, picture = results(box).inner_text(), drawing(box)
    box.get_by_label(label, exact=True).select_option(str(option))
    assert results(box).inner_text() != before, (label, option, before)
    assert drawing(box) != picture, (label, option, 'the picture did not change')


def answer(box, right, wrong):
    group = box.get_by_role('group')
    expect(group.get_by_role('radio')).to_have_count(4)
    feedback = group.get_by_role('status')
    replies = []
    for choice in (*wrong, right):
        group.get_by_role('radio', name=choice, exact=True).check()
        group.get_by_role('button', name='Check').click()
        reply = feedback.inner_text()
        assert reply and reply.startswith('Right.') == (choice == right), (choice, reply)
        replies.append(reply)
    assert len(set(replies)) == 4


def check_labs(page):
    for name in LABS:
        expect(lab(page, name).get_by_role('img').first).to_be_visible(timeout=3000)
    for name, (right, wrong) in ANSWERS.items():
        answer(lab(page, name), right, wrong)

    motion = lab(page, 'motion')
    for fps in (24, 48, 12):
        select(motion, 'Frame rate', fps)
    select(motion, 'Speed', 960)
    select(motion, 'Shutter', 1)
    expect(results(motion)).to_contain_text('Jump 80 px')
    expect(results(motion)).to_contain_text('Smear 80 px')
    select(motion, 'Shutter', .5)
    expect(results(motion)).to_contain_text('Smear 40 px')
    for fps, speed in ((12, 240), (24, 240), (12, 960), (24, 960), (48, 960)):
        motion.get_by_label('Frame rate', exact=True).select_option(str(fps))
        motion.get_by_label('Speed', exact=True).select_option(str(speed))
        jump = speed / fps
        for y, shown in ((55, fps), (156, 2)):    # the strip of one second, then the first two exposures, enlarged
            drawn, width = bars(motion, y)
            scale = (width - 32) / 960 if shown == fps else min(1.5, (width - 32) / (2 * jump))
            wanted = [(16 + i * jump * scale, 16 + (i + .5) * jump * scale) for i in range(shown)]
            assert len(drawn) == shown, (fps, speed, y, len(drawn))
            assert all(abs(a - b) <= 1.5 for d, w in zip(drawn, wanted) for a, b in zip(d, w)), (fps, speed, y, drawn[:3], wanted[:3])
    motion.get_by_label('Frame rate', exact=True).select_option('12')
    motion.get_by_role('button', name='Play').focus()
    page.keyboard.press('Enter')
    expect(motion.get_by_role('img')).to_have_attribute('aria-label', re.compile(r'^Frame [1-9]'))
    expect(motion.get_by_role('button', name='Stop')).to_be_visible()
    motion.get_by_role('button', name='Stop').click()

    fields = lab(page, 'fields')
    for offset in (1, 2, 4, 0):
        select(fields, 'Movement', offset)
    select(fields, 'Method', 'bob')
    expect(results(fields)).to_contain_text('Only the odd field captured row 11')
    select(fields, 'Method', 'blend')
    select(fields, 'Method', 'weave')
    models = runpy.run_path(str(RESEARCH))
    select(fields, 'Movement', 4)
    for method in ('bob', 'blend', 'weave'):
        select(fields, 'Method', method)
        wanted = models['field_frame'](4, method)
        wanted = wanted if method == 'bob' else (wanted,)
        for drawn, rows in zip(cells(fields, 9, 28, 32, 16, len(wanted)), wanted, strict=True):
            assert [[colour != drawn[0][31] for colour in row] for row in drawn] == [[value > 0 for value in row] for row in rows], method

    gop = lab(page, 'gop')
    for interval in (12, 24, 4):
        select(gop, 'Key frame spacing', interval)
    select(gop, 'B-frames', 'on')
    select(gop, 'Frame shown', 23)
    select(gop, 'Frame lost', 23)
    kinds = models['gop_types'](4, True)
    needed = len(models['gop_needed'](kinds, 23))
    expect(results(gop)).to_contain_text(f'Decode {needed} frames')
    expect(results(gop)).to_contain_text('Spoiled frames: 21, 22, 23')
    expect(results(gop)).to_contain_text(f"Total {sum({'I': 100, 'P': 30, 'B': 15}[kind] for kind in kinds)} bytes")
    expect(results(gop)).to_contain_text('Stored order: 0, 3, 1, 2, 4, 7, 5, 6, 8')

    quality = lab(page, 'quality')
    for mode in ('step:16', 'step:64', 'budget:150', 'budget:250', 'budget:500', 'step:4'):
        select(quality, 'Encoding rule', mode)
        rule, value = mode.split(':')
        rows = results(quality).get_by_role('row').all()[1:]
        assert len(rows) == 12
        assert [tuple(map(float, row.get_by_role('cell').all_inner_texts()[1:3])) for row in rows] == models['toy_run'](rule, int(value))
    select(quality, 'Frame shown', 8)
    expect(results(quality)).to_contain_text('Frame 8')
    select(quality, 'Encoding rule', 'step:64')
    decoded = [128] * 768
    for number in range(9):
        _, decoded, _ = models['toy_code'](models['toy_frame'](number), decoded, 64)
    for drawn, pixels in zip(cells(quality, 6, 30, 32, 24, 2), (models['toy_frame'](8), decoded), strict=True):
        assert all(abs(colour[0] - value) <= 2 for colour, value in zip(sum(drawn, []), pixels, strict=True))

    sync = lab(page, 'sync')
    for start in (-100, 0, 40, 100, -200):
        select(sync, 'Sound at start', start)
    for ppm in (200, 1000, 50):
        select(sync, 'Sound clock fast by', ppm)
    for duration in (10, 60, 1):
        select(sync, 'Elapsed time', duration)
    expect(results(sync)).to_contain_text('197 ms early')
    for start, ppm, duration, verdict in ((-200, 50, 1, 'no longer accept'), (-200, 200, 10, 'still accept'), (0, 50, 60, 'still accept'),
                                          (0, 200, 10, 'do not notice'), (-100, 50, 10, 'still accept'), (40, 50, 60, 'no longer accept')):
        for label, option in (('Sound at start', start), ('Sound clock fast by', ppm), ('Elapsed time', duration)):
            sync.get_by_label(label, exact=True).select_option(str(option))
        expect(results(sync)).to_contain_text(verdict)


def exercises(page):
    models = runpy.run_path(str(RESEARCH))
    rows = page.evaluate("""() => window.__BOOK.chapters.find(chapter => chapter.id === 'video')
        .blocks.filter(block => block.t === 'exercise' && block.type === 'py')""")
    for row in rows:
        solution, cases = row['solution'], row['check']
        exec(solution + '\n' + cases, {})
        name = solution.split('(', 1)[0].removeprefix('def ')
        for label, wrong in models['mutants']()[name].items():
            try:
                exec(cases, {name: wrong})
            except Exception:
                continue
            raise AssertionError(f'{name}: accepted {label}')
        if name == 'best_shift':
            variants = {
                'leaves out the upper bound': solution.replace('reach + 1)', 'reach)'),
                'drops the last pixel': solution.replace('start + size)', 'start + size - 1)'),
                'uses squared differences': solution.replace('abs(cur[i] - prev[i - v])', '(cur[i] - prev[i - v]) ** 2'),
                'uses the largest difference': solution.replace('sum(abs', 'max(abs'),
            }
            for label, wrong in variants.items():
                try:
                    exec(wrong + '\n' + cases, {})
                except AssertionError:
                    continue
                raise AssertionError(f'{name}: accepted {label}')


def download(page, label, path):
    with page.expect_download() as pending:
        page.get_by_role('button', name='Download ' + label, exact=True).click()
    pending.value.save_as(path)


def project(page):
    for step in page.locator('#video-project details.step').all():
        step.evaluate('step => { step.open = true; }')
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for name in ('clips.zip', 'facts.py', 'facts-solved.py', 'make.py'):
            download(page, name, folder / name)
            assert (folder / name).read_bytes() == (ROOT / 'labs/video' / name).read_bytes()
        with zipfile.ZipFile(folder / 'clips.zip') as archive:
            names = ['original.mov', *(f'{letter}.mov' for letter in 'abcde')]
            assert sorted(archive.namelist()) == sorted(f'clips/{name}' for name in names)
            archive.extractall(folder)
        clips = folder / 'clips'
        paths = [clips / name for name in names]
        assert len({hashlib.sha256(path.read_bytes()).digest() for path in paths}) == len(names)
        figures = subprocess.check_output([sys.executable, folder / 'facts-solved.py', *paths], text=True)
        findings = [json.loads(line) for line in figures.splitlines()]
        original, a, b, c, d, e = findings
        assert (original['frames'], original['keys'], original['beep']) == (72, 3, 1.000125)
        assert (a['frames'], a['fps']) == (63, 21)
        assert (b['keys'], b['to_last']) == (1, 72)
        assert (c['delay'], c['beep']) == (.5, 1.500125)
        assert d['video_bytes'] < original['video_bytes'] < a['video_bytes']
        assert e['moov_first'] and not original['moov_first'] and e['sha'] == original['sha']
        solved = runpy.run_path(str(folder / 'facts-solved.py'))
        for copy_entry in (False, True):
            repaired = solved['repair'](paths[3].read_bytes(), copy_entry)
            assert solved['solve'](repaired) == dict(c, delay=0, beep=original['beep'])


def layout(browser, shots):
    for scheme, width in (('light', 1100), ('dark', 1100), ('light', 390), ('dark', 390)):
        page = browser.new_page(viewport={'width': width, 'height': 1100},
                                color_scheme=scheme, reduced_motion='reduce')
        page.goto(BASE + 'video')
        expect(lab(page, 'motion').get_by_role('img')).to_be_visible()
        expect(lab(page, 'motion').get_by_role('button', name='Play')).to_have_count(0)
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        if not page.locator('main .art').count():
            # The lead installs the caption in placements.json when integrating the chapter.
            page.evaluate("""() => {
                const heading = document.querySelector('main h2');
                heading.before(window.__widgets.art({
                    id: 'video', cap: 'One whole picture, then mostly notes about what moved.',
                }));
            }""")
        expect(page.locator('main .art svg')).to_be_visible()
        if shots:
            page.set_viewport_size({'width': width, 'height': 1800})
            for number, picture in enumerate(page.locator('main .art, main .ascii, main .v3-video').all()):
                picture.screenshot(path=shots / f'video-{scheme}-{width}-{number:02}.png')
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get('CODEX_CHROMIUM'))
        page = browser.new_page(accept_downloads=True)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(BASE + 'video')
        check_labs(page)
        exercises(page)
        project(page)
        layout(browser, args.shots)
        assert not errors, errors
        browser.close()
    print('Video labs, offline downloads and layout passed.')


if __name__ == '__main__':
    main()
