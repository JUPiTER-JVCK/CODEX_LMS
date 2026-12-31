"""Check the file-anatomy sound shelf in Chromium with dist/ served (see served.py)."""
import argparse
from gzip import decompress
from io import BytesIO
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright
from served import BASE, ORIGIN

FORMATS = ['WAV', 'RF64 / BW64', 'AIFF', 'CAF', 'FLAC', 'MP3', 'AAC', 'Ogg']
SAMPLES = Path(__file__).resolve().parents[1] / 'packages/anatomy/vendor/samples'
SHELF = '.an-shelf[data-shelf="sound#sound-files"]'


def send_file(shelf, name, data):
    shelf.locator('input[type=file]').set_input_files({
        'name': name, 'mimeType': 'application/octet-stream', 'buffer': data,
    })


def choose(shelf, name):
    shelf.get_by_role('button', name=name, exact=True).click()
    sheet = shelf.locator('.an-sheet')
    expect(sheet.get_by_role('heading', name=name, exact=True)).to_be_visible()
    return sheet


def check_layout(page, shelf):
    assert shelf.evaluate("""el => {
        const {left, right} = el.getBoundingClientRect();
        return left >= 0 && right <= innerWidth + 1 &&
            el.scrollWidth <= el.clientWidth + 1 &&
            document.documentElement.scrollWidth <= innerWidth + 1;
    }"""), 'the shelf and page fit the viewport'
    assert shelf.get_by_role('button', name=re.compile(r'^$')).count() == 0, 'buttons have names'
    assert page.locator('.an-sheet').count() == 1, 'only one sheet is open'


def check_aac(page, shelf, width):
    sheet = choose(shelf, 'AAC')
    expect(sheet.locator('.an-file-summary')).to_contain_text('766 bytes · 20 fields · 5 regions')
    expect(sheet.locator('.an-tour')).to_contain_text('Step 1 of 6')
    assert sheet.locator('.an-byte-row').first.get_by_role('button').count() == (8 if width < 600 else 16)
    expect(sheet.locator('.an-byte[data-offset="0"]')).to_have_attribute('aria-pressed', 'true')
    expect(sheet.locator('.an-inspector')).to_contain_text('Sync word')
    sheet.locator('.an-byte[data-offset="2"]').click()
    expect(sheet.locator('.an-inspector')).to_contain_text('Profile and sample rate')
    expect(sheet.locator('.an-inspector')).to_contain_text('AAC LC, 22050 Hz')
    expect(sheet.locator('.an-tour')).to_contain_text('Step 2 of 6')
    expect(sheet.locator('.an-region[aria-pressed=true]')).to_have_count(1)
    sheet.get_by_role('button', name='Structure map', exact=True).click()
    expect(sheet.locator('.an-map svg')).to_be_visible()
    expect(sheet.locator('.an-map [aria-current=true]')).to_have_count(1)
    sheet.get_by_role('button', name='Bytes', exact=True).click()
    offset = sheet.get_by_role('textbox', name='Go to byte')
    offset.fill('0x110')
    offset.press('Enter')
    expect(sheet.locator('.an-byte[data-offset="272"]')).to_have_attribute('aria-pressed', 'true')
    offset.fill('2')
    offset.press('Enter')
    expect(sheet.locator('.an-byte[data-offset="2"]')).to_have_attribute('aria-pressed', 'true')

    sheet.get_by_role('button', name='Next step').click()
    expect(sheet.locator('.an-tour')).to_contain_text('Step 3 of 6')
    select = sheet.get_by_label('Sample', exact=True)
    select.select_option('mono-8khz')
    expect(sheet.locator('.an-tour')).to_contain_text('Step 1')
    expect(sheet.locator('.an-byte[data-offset="0"]')).to_have_attribute('aria-pressed', 'true')
    select.select_option('sample')
    expect(sheet.locator('.an-file-summary')).to_contain_text('766 bytes')

    assert page.evaluate("""() => {
        dispatchEvent(new Event('beforeprint'));
        const article = document.querySelector('.an-article');
        const pattern = document.querySelector('.an-pattern-code');
        const ready = article?.textContent.includes('ADTS') && pattern?.textContent.trim();
        dispatchEvent(new Event('afterprint'));
        return Boolean(ready);
    }"""), 'reading and bundled pattern text are ready at print time'
    expect(sheet.locator('.an-reference > details[open]')).to_have_count(0)
    sheet.get_by_text('Questions and answers · 9', exact=True).click()
    expect(sheet.locator('.an-faq dt')).to_have_count(9)
    sheet.get_by_text('Reading · 1', exact=True).click()
    expect(sheet.locator('.an-reading-article summary').first).to_have_text('Inside an AAC file, byte by byte')
    expect(sheet.locator('.an-article')).to_contain_text('ADTS')
    sheet.get_by_text('Web references · 4 (need the internet)', exact=True).click()
    expect(sheet.locator('.an-web-references li')).to_have_count(4)
    expect(sheet.locator('.an-web-references li').filter(has_text='ADTS')).to_contain_text('wiki.multimedia.cx')
    expect(sheet.locator('.an-web-references li').filter(has_text='juejin.cn')).to_contain_text('(in Chinese)')
    sheet.get_by_text('Samples to download · 4', exact=True).click()
    with page.expect_download() as pending:
        sheet.get_by_role('button', name='Download sample.aac', exact=True).click()
    download = pending.value
    assert download.suggested_filename == 'sample.aac'
    assert download.path().read_bytes() == (SAMPLES / 'aac/sample.aac').read_bytes()

    assert page.evaluate("window.anatomyPacks['sheets-imhex'] ?? 0") == 0
    sheet.get_by_text('Patterns', exact=True).click()
    sheet.get_by_text('ImHex · patterns/adts.hexpat', exact=True).click()
    expect(sheet.get_by_role('link', name='Pattern source')).to_have_attribute('href', re.compile('adts'))
    expect(sheet.locator('.an-pattern-code').last).to_contain_text('ADTS')
    sheet.get_by_role('button', name='Full licence text').click()
    expect(sheet.get_by_text(re.compile(r'GNU GENERAL PUBLIC LICENSE')).last).to_be_visible()


def show_view(sheet, name):
    sheet.get_by_role('button', name=name, exact=True).click()


def check_colours(sheet):
    colours = sheet.evaluate("""el => {
        const ctx = document.createElement('canvas').getContext('2d');
        const lum = css => {
            ctx.fillStyle = css;
            const hex = ctx.fillStyle.slice(1).match(/../g);
            if (!hex || hex.length !== 3) throw Error(css);
            return hex.map(n => parseInt(n, 16) / 255)
                .map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4)
                .reduce((l, c, i) => l + c * [.2126, .7152, .0722][i], 0);
        };
        const kinds = ['sig', 'hdr', 'len', 'dat', 'chk', 'str', 'gap'];
        const ratio = (c1, c2) => {
            const a = lum(c1), b = lum(c2);
            return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
        };
        const pairs = [];
        for (const k of kinds) {
            for (const sel of [false, true]) {
                const test = document.createElement('button');
                test.className = 'an-byte k-' + k;
                if (sel) test.setAttribute('aria-pressed', 'true');
                el.append(test);
                const {color, backgroundColor} = getComputedStyle(test);
                test.remove();
                pairs.push([backgroundColor, ratio(color, backgroundColor), k + (sel ? ':selected' : '')]);
            }
        }
        const regions = [...el.querySelectorAll('.an-region')].map(e => getComputedStyle(e).backgroundColor);
        return {pairs, regions};
    }""")
    assert all(r >= 4.5 for _, r, _ in colours['pairs']), colours
    unselected = [bg for bg, _, tag in colours['pairs'] if ':selected' not in tag]
    assert len(set(unselected)) == 7, colours
    assert all(a != b for a, b in zip(colours['regions'], colours['regions'][1:])), colours
    return min(r for _, r, _ in colours['pairs'])


def check_views(page, shelf, width):
    sheet = choose(shelf, 'AAC')
    desk_list = sheet.locator('.an-inspector-column .an-field-list')
    if width > 700:
        expect(desk_list.get_by_role('searchbox')).to_be_visible()
        desk_list.get_by_role('searchbox').fill('profile')
        desk_list.get_by_role('button', name=re.compile('Profile and sample rate')).first.click()
        expect(sheet.locator('.an-inspector')).to_contain_text('AAC LC, 22050 Hz')
        desk_list.get_by_role('searchbox').fill('')
    else:
        show_view(sheet, 'Fields')
        expect(sheet.locator('.an-view-surface .an-field-list')).to_be_visible()

    show_view(sheet, 'Structure map')
    svg = sheet.locator('.an-map svg')
    expect(sheet.get_by_role('button', name='Selected region', exact=True)).to_have_attribute('aria-pressed', 'true')
    assert svg.evaluate("""el => {
        const r = el.getBoundingClientRect(), p = el.parentElement.getBoundingClientRect();
        return el.parentElement.scrollLeft === 0 && r.left >= p.left && r.right <= p.right && r.bottom <= p.bottom;
    }"""), 'the selected region fits from its left edge'
    expect(svg.locator('[data-g]')).to_have_count(1)
    overflows = svg.evaluate("""el => {
        const bad = [];
        for (const g of el.querySelectorAll('.mn')) {
            const rect = g.querySelector('rect');
            if (!rect) continue;
            const maxX = +rect.getAttribute('width') - 6;
            for (const t of g.querySelectorAll('text')) {
                const x = +t.getAttribute('x') || 0;
                const end = x + t.getComputedTextLength();
                if (end > maxX + 1) bad.push({text: t.textContent, end, maxX});
            }
        }
        return bad;
    }""")
    assert not overflows, f'structure map text overflows its box: {overflows}'
    first_field_label = svg.locator('[data-f="1"]:not([data-g])').get_attribute('aria-label')
    assert first_field_label and 'Profile and sample rate' in first_field_label and 'AAC LC, 22050 Hz' in first_field_label, first_field_label
    show_view(sheet, 'Full map')
    expect(svg.locator('[data-g]')).to_have_count(5)
    show_view(sheet, 'Rotate')
    expect(svg).to_have_attribute('data-dir', 'v')
    fitted = int(svg.get_attribute('width'))
    show_view(sheet, 'Zoom in')
    assert int(svg.get_attribute('width')) > fitted
    show_view(sheet, 'Zoom out')
    show_view(sheet, 'Fit')
    assert int(svg.get_attribute('width')) == fitted
    show_view(sheet, 'Selected region')
    svg.locator('[data-f="1"]:not([data-g])').click()
    expect(sheet.locator('.an-inspector')).to_contain_text('Profile and sample rate')

    show_view(sheet, 'Byte map')
    canvas = sheet.locator('.an-byte-map canvas')
    box = canvas.bounding_box()
    x, y = page.evaluate('window.__anatomy.d2xy(32, 2)')
    canvas.click(position={'x': (x + .5) * box['width'] / 32, 'y': (y + .5) * box['height'] / 32})
    expect(sheet.locator('.an-byte-map .an-viz-value')).to_contain_text('Byte 0x2')
    show_view(sheet, 'Entropy')
    expect(sheet.locator('.an-byte-map .an-viz-value')).to_contain_text('bits per byte')
    show_view(sheet, 'Entropy graph')
    graph = sheet.locator('.an-entropy-chart svg')
    graph.click(position={'x': 100, 'y': 40})
    expect(sheet.locator('.an-entropy .an-viz-value')).to_contain_text('bits per byte')
    before = sheet.locator('.an-entropy .an-viz-value').inner_text()
    graph.press('ArrowRight')
    assert sheet.locator('.an-entropy .an-viz-value').inner_text() != before
    show_view(sheet, 'Block sizes')
    sheet.locator('.an-block-chart .bsr').filter(has_text='Frame 2').click()
    expect(sheet.get_by_role('button', name='Frame 2', exact=True)).to_have_attribute('aria-pressed', 'true')
    show_view(sheet, 'Treemap')
    sheet.locator('.an-block-chart .btc').filter(has_text='Frame 3').click()
    expect(sheet.get_by_role('button', name='Frame 3', exact=True)).to_have_attribute('aria-pressed', 'true')
    show_view(sheet, 'Strings')
    expect(sheet.get_by_role('searchbox', name='Find a string')).to_be_visible()
    expect(sheet.locator('.an-strings')).to_contain_text('No printable strings found.')
    sheet.get_by_label('Sample', exact=True).select_option('id3v2')
    show_view(sheet, 'Strings')
    search = sheet.get_by_role('searchbox', name='Find a string')
    search.fill('00000000001')
    found = sheet.locator('.an-string')
    expect(found).to_have_count(1)
    offset = int(found.get_attribute('data-offset'))
    found.click()
    show_view(sheet, 'Bytes')
    expect(sheet.locator(f'.an-byte[data-offset="{offset}"]')).to_have_attribute('aria-pressed', 'true')
    expect(sheet.get_by_role('button', name='Pixels', exact=True)).to_have_count(0)
    check_layout(page, shelf)


def check_uploads(page, shelf):
    wav = (SAMPLES / 'wav/tone.wav').read_bytes()
    send_file(shelf, 'recording.wav', wav)
    sheet = shelf.locator('.an-sheet')
    expect(sheet.get_by_role('heading', name='WAV', exact=True)).to_be_visible()
    expect(sheet.locator('.an-file-summary')).to_contain_text('recording.wav')
    send_file(shelf, '<img src=x onerror=…>.wav', wav + b'appended bytes')
    expect(sheet.locator('.an-file-summary')).to_contain_text('<img src=x onerror=…>.wav')
    expect(sheet.locator('.an-file-summary img')).to_have_count(0)
    expect(sheet.locator('.an-diagnostics')).to_contain_text('Unexpected value: RIFF size')
    send_file(shelf, 'cut.wav', wav[:-1])
    expect(sheet.locator('.an-diagnostics')).to_contain_text(re.compile(r'missing|ends|expected|past the end', re.I))
    send_file(shelf, 'empty.bin', b'')
    expect(shelf.locator('.an-status')).to_contain_text('empty')
    send_file(shelf, 'one.bin', b'\x00')
    expect(sheet.locator('.an-file-summary')).to_contain_text('1 byte')
    expect(sheet.locator('.an-diagnostics')).to_contain_text('raw bytes')
    with TemporaryDirectory(prefix='anatomy-size-') as temp:
        large = Path(temp) / 'large.bin'
        with large.open('wb') as fixture:
            fixture.truncate(16 * 1024 * 1024 + 1)
        shelf.locator('input[type=file]').set_input_files(large)
        expect(shelf.locator('.an-status')).to_contain_text('16 MiB')


def check_keyboard(page, shelf):
    shelf.get_by_role('button', name='Expand', exact=True).press('Enter')
    expect(shelf.get_by_role('dialog')).to_be_visible()
    page.keyboard.press('Escape')
    expect(shelf.get_by_role('button', name='Expand', exact=True)).to_be_focused()
    sheet = choose(shelf, 'AAC')
    byte = sheet.locator('.an-byte[data-offset="0"]')
    byte.focus()
    byte.press('ArrowRight')
    page.keyboard.press('ArrowRight')
    expect(sheet.locator('.an-byte[data-offset="2"]')).to_be_focused()
    expect(sheet.locator('.an-inspector')).to_contain_text('Profile and sample rate')
    assert page.evaluate("window.__anatomyOpen('wav')")
    expect(sheet.get_by_role('heading', name='WAV', exact=True)).to_be_visible()


def check_unplaced_fixtures(browser, track, errors, screenshots):
    # Use the existing all-format build for these fixtures. The published pilot
    # only includes the eight sound parsers and never requires the extra pack.
    with TemporaryDirectory(prefix='anatomy-fixtures-') as output:
        subprocess.run(['node', 'build.mjs'], cwd=SAMPLES.parents[1], check=True,
                       env={**os.environ, 'ANATOMY_ALL': '1', 'ANATOMY_OUT': output},
                       stdout=subprocess.DEVNULL)
        parsers = decompress((Path(output) / 'sheets.js.gz').read_bytes()).decode()
    page = browser.new_page(reduced_motion='reduce', color_scheme='dark', viewport={'width': 1180, 'height': 1000})
    page.on('request', track)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(BASE + 'sound/sound-files')
    page.evaluate('code => { const pack = window.__pack; window.__pack = name => name === "sheets" ? Promise.resolve(code) : pack(name); }', parsers)
    shelf = page.locator(SHELF)
    sheet = choose(shelf, 'AAC')
    png = (SAMPLES / 'png/sample.png').read_bytes()
    send_file(shelf, 'tail.png', png + b'appended bytes')
    expect(sheet.locator('.an-diagnostics')).to_contain_text('Extra data after the end of the format')
    zip_sample = (SAMPLES / 'zip/sample.zip').read_bytes()
    send_file(shelf, 'cut.zip', zip_sample[:-1])
    expect(sheet.locator('.an-diagnostics')).to_contain_text(re.compile(r'missing|ends|expected|past the end', re.I))
    name = '<img src=x onerror=…>'
    buffer = BytesIO()
    with ZipFile(buffer, 'w') as archive:
        archive.writestr(name, b'fixture')
    send_file(shelf, 'filename.zip', buffer.getvalue())
    sheet.get_by_role('searchbox', name='Find a field').fill(name)
    expect(sheet.locator('.an-field-results')).to_contain_text(name)
    expect(sheet.locator('.an-field-results img')).to_have_count(0)
    send_file(shelf, 'pixels.bmp', (SAMPLES / 'bmp/sample.bmp').read_bytes())
    show_view(sheet, 'Pixels')
    canvas = sheet.locator('.an-pixels canvas')
    canvas.click()
    expect(sheet.locator('.an-pixels .an-viz-value')).to_contain_text('Pixel (')
    expect(sheet.locator('.an-image-marker')).to_be_visible()
    if screenshots:
        sheet.locator('.an-pixels').screenshot(path=screenshots / 'bmp-pixels-dark.png', animations='disabled')
    show_view(sheet, 'Bytes')
    assert sheet.locator('.an-byte[aria-pressed=true]').count() > 0
    page.close()


def capture_views(browser, directory):
    for theme, width, captures in (
        ('dark', 1180, [
            ('bytes', ['Bytes']), ('structure-region', ['Structure map']),
            ('structure-full', ['Structure map', 'Full map']),
            ('structure-rotated', ['Structure map', 'Full map', 'Rotate']),
            ('byte-class', ['Byte map', 'Byte class']), ('byte-entropy', ['Byte map', 'Entropy']),
            ('entropy-graph', ['Entropy graph']), ('block-bars', ['Block sizes', 'Bars']),
            ('block-treemap', ['Block sizes', 'Treemap']), ('strings', ['Strings']),
        ]),
        ('light', 1180, [('ribbon-and-bytes', ['Bytes'])]),
        ('dark', 390, [('phone-bytes', ['Bytes']), ('phone-fields', ['Fields'])]),
    ):
        page = browser.new_page(color_scheme=theme, viewport={'width': width, 'height': 1000}, reduced_motion='reduce')
        page.goto(BASE + 'sound/sound-files')
        shelf = page.locator(SHELF)
        sheet = choose(shelf, 'AAC')
        sheet.get_by_role('button', name='Next step').click()
        page.evaluate('document.fonts.ready')
        for filename, buttons in captures:
            if filename == 'strings':
                sheet.get_by_label('Sample', exact=True).select_option('id3v2')
            for name in buttons:
                show_view(sheet, name)
            shelf.screenshot(path=directory / f'aac-{filename}-{theme}.png', animations='disabled')
        page.close()


def check_sheet_links(browser, track, errors):
    """Click the six cross-format links that previously fell back to Welcome (C3)."""
    cases = [
        ('sound#sound-files', 'WAV', 'RF64 / BW64'),
        ('sound#sound-files', 'RF64 / BW64', 'WAV'),
        ('images#picture-files', 'JPEG', 'TIFF'),
        ('images#picture-files', 'AVIF', 'HEIC'),
        ('file-reference#archives', 'ISO 9660', 'its own section'),
        ('file-reference#games', 'Minecraft NBT', 'Minecraft region'),
    ]
    expected_title = {'its own section': 'UDF'}
    page = browser.new_page(viewport={'width': 1280, 'height': 800}, reduced_motion='reduce')
    page.on('request', track)
    page.on('pageerror', lambda error: errors.append(str(error)))
    for shelf_id, source_name, link_label in cases:
        page.goto(BASE + shelf_id.replace('#', '/'))
        shelf = page.locator(f'.an-shelf[data-shelf="{shelf_id}"]')
        expect(shelf).to_have_count(1)
        sheet = choose(shelf, source_name)
        spec_det = sheet.locator('.an-reference > details').filter(has_text='Structure, specification and limits')
        spec_det.locator('summary').click()
        spec_det.get_by_role('button', name=link_label, exact=True).click()
        want = expected_title.get(link_label, link_label)
        expect(page.locator('.an-sheet-title').filter(has_text=re.compile(f'^{re.escape(want)}$'))).to_be_visible(timeout=5000)
        assert not page.url.endswith('#contents'), f'{source_name} -> {link_label} fell back to Welcome'
    page.close()


def check_index_jumps(browser, track, errors):
    """Jump from #file-reference/find to one format per shelf at 1280 and 390 px (C4)."""
    samples = [
        ('sound#sound-files', 'WAV'),
        ('images#picture-files', 'PNG'),
        ('video#video-files', 'MP4'),
        ('codes#codec-files', 'XZ'),
        ('file-reference#archives', 'ZIP'),
        ('file-reference#documents', 'PDF'),
        ('file-reference#data', 'Safetensors'),
        ('file-reference#programs', 'ELF'),
        ('file-reference#fonts', 'TrueType'),
        ('file-reference#models', 'STL'),
        ('file-reference#games', 'Doom WAD'),
    ]
    for width, height in ((1280, 800), (390, 844)):
        page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
        page.on('request', track)
        page.on('pageerror', lambda error: errors.append(str(error)))
        for shelf_id, name in samples:
            page.goto(BASE + 'file-reference/find')
            idx = page.locator('.an-index')
            expect(idx).to_have_count(1)
            idx.get_by_role('button', name=name, exact=True).click()
            title = page.locator(f'.an-shelf[data-shelf="{shelf_id}"] .an-sheet-title')
            expect(title).to_have_text(name, timeout=5000)
            # Wait for scroll position to settle (two consecutive checks 250ms apart)
            page.wait_for_timeout(400)
            prev_y = None
            for _ in range(10):
                y = page.evaluate('() => scrollY')
                if prev_y is not None and abs(y - prev_y) <= 1:
                    break
                prev_y = y
                page.wait_for_timeout(200)
            info = page.evaluate("""(sel) => {
                const t = document.querySelector(sel);
                const topBar = document.getElementById('top');
                const barBottom = topBar ? topBar.getBoundingClientRect().bottom : 0;
                const r = t.getBoundingClientRect();
                return {top: Math.round(r.top), bottom: Math.round(r.bottom), barBottom: Math.round(barBottom),
                        vh: innerHeight, focused: document.activeElement === t};
            }""", f'.an-shelf[data-shelf="{shelf_id}"] .an-sheet-title')
            assert info['top'] >= info['barBottom'] - 1 and info['top'] <= info['barBottom'] + 80, \
                f'{width}px jump to {name} ({shelf_id}) missed top below bar: {info}'
            assert info['focused'], f'{width}px jump to {name} ({shelf_id}) did not focus title: {info}'
        page.close()


def check_pattern_index(browser, track, errors):
    """Verify pattern coverage, filtering, keyboard access and offline behaviour."""
    import json

    root = Path(__file__).resolve().parents[1]
    anatomy = root / 'packages/anatomy'
    topics = json.loads((anatomy / 'imhex.json').read_text())
    all_files = {file for files in topics.values() for file in files}
    sheet_files = {
        file
        for path in [anatomy / 'formats.json', *anatomy.glob('own/*.json')]
        for sheet in (json.loads(path.read_text()).values() if path.name == 'formats.json'
                      else [json.loads(path.read_text())])
        for file in sheet.get('imhex', ())
    }
    categories = {'Images': (25, 5), 'Video': (7, 5), 'Sound': (9, 9),
                  'Codecs': (10, 3), 'File formats': (88, 143)}
    for width in (1280, 390):
        context = browser.new_context(viewport={'width': width, 'height': 844},
                                      reduced_motion='reduce', accept_downloads=True)
        page = context.new_page()
        page.on('request', track)
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(BASE + 'file-reference/find')
        index = page.locator('.an-index')
        sheet_buttons = index.locator('.an-sheet-choices button')
        pattern_buttons = index.locator('.an-pattern-choices button')
        expect(sheet_buttons).to_have_count(135)
        expect(pattern_buttons).to_have_count(165)
        expect(index.locator('.an-index-count')).to_have_text('135 formats · 165 more as ImHex patterns')
        pattern_files = set()
        for topic in pattern_buttons.evaluate_all('buttons => buttons.map(button => button.dataset.topic)'):
            pattern_files.update(topics[topic])
        assert len(sheet_files) == 82 and len(pattern_files) == 230
        assert sheet_files.isdisjoint(pattern_files)
        assert sheet_files | pattern_files == all_files and len(all_files) == 312

        page.evaluate("""() => {
            const unpack = window.__pack;
            window.imhexCalls = 0;
            window.__pack = name => {
                if (name === 'sheets-imhex') window.imhexCalls++;
                return unpack(name);
            };
        }""")
        filters = index.get_by_role('group', name='Format categories')
        search = index.get_by_role('searchbox', name='Search formats')
        for name, (sheets, patterns) in categories.items():
            control = filters.get_by_role('button', name=name, exact=True)
            expect(control).to_have_attribute('aria-pressed', 'false')
            control.focus()
            page.keyboard.press('Space')
            expect(control).to_have_attribute('aria-pressed', 'true')
            expect(sheet_buttons).to_have_count(sheets)
            expect(pattern_buttons).to_have_count(patterns)
            if name in ('Sound', 'Codecs'):
                expect(sheet_buttons.get_by_text('FLAC', exact=True)).to_be_visible()
                search.fill('FLAC')
                expect(sheet_buttons).to_have_count(1)
                expect(pattern_buttons).to_have_count(0)
                search.clear()
        filters.get_by_role('button', name='All', exact=True).click()
        expect(sheet_buttons).to_have_count(135)
        expect(pattern_buttons).to_have_count(165)
        assert page.evaluate('window.imhexCalls') == 0

        search.fill('APE')
        ape = pattern_buttons.get_by_text('APE (ImHex pattern)', exact=True)
        ape.focus()
        page.keyboard.press('Enter')
        panel = index.locator('.an-index-pattern')
        expect(panel.get_by_role('heading', name='APE', exact=True)).to_be_focused()
        ape_file, = topics['Audio/APE']
        expect(panel.locator('summary')).to_have_text('ImHex · ' + ape_file)
        expect(panel.locator('code')).not_to_be_empty()
        expect(panel.get_by_role('link', name='Pattern source')).to_have_attribute('href', re.compile(re.escape(ape_file) + '$'))
        expect(panel).to_contain_text('GPL-2.0')
        licence = panel.get_by_role('button', name='Full licence text')
        licence.focus()
        page.keyboard.press('Enter')
        expect(licence).to_have_attribute('aria-expanded', 'true')
        expect(panel.locator('.an-licence')).to_be_visible()
        filename = ape_file.rsplit('/', 1)[1]
        with page.expect_download() as download:
            panel.get_by_role('button', name='Download ' + filename).click()
        assert download.value.suggested_filename == filename
        assert Path(download.value.path()).read_text() == panel.locator('code').text_content()

        search.fill('Final Fantasy X')
        pattern_buttons.get_by_text('Final Fantasy X (ImHex pattern)', exact=True).click()
        expect(panel.get_by_role('heading', name='Final Fantasy X', exact=True)).to_be_focused()
        expect(panel.get_by_role('heading', name='APE', exact=True)).to_have_count(0)
        expect(panel.locator('summary')).to_have_count(28)
        assert page.evaluate('window.imhexCalls') == 1
        search.fill('no such format xyz')
        expect(index).to_contain_text('No format matches')
        context.close()

    page = browser.new_page(viewport={'width': 320, 'height': 844}, reduced_motion='reduce')
    page.on('request', track)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(BASE + 'file-reference/find')
    index = page.locator('.an-index')
    expect(index.locator('.an-pattern-choices button')).to_have_count(165)
    check_layout_without_sheet = '() => document.documentElement.scrollWidth <= innerWidth'
    assert page.evaluate(check_layout_without_sheet)
    page.evaluate("""() => {
        const unpack = window.__pack;
        window.__pack = name => name === 'sheets-imhex'
            ? Promise.reject(new Error('Pack omitted from this copy.')) : unpack(name);
    }""")
    index.get_by_role('searchbox').fill('APE')
    index.get_by_role('button', name='APE (ImHex pattern)', exact=True).click()
    expect(index.locator('.an-index-pattern')).to_contain_text('The pattern is unavailable.')
    assert page.evaluate(check_layout_without_sheet)
    index.get_by_role('searchbox').fill('WAV')
    index.get_by_role('button', name='WAV', exact=True).click()
    expect(page.locator('.an-sheet-title')).to_have_text('WAV')
    page.close()


def check_format_counts_sync(browser, track, errors):
    """Verify file-reference caption, opening picture and text all match the format count in placement.json."""
    import json as _json
    root = Path(__file__).resolve().parents[1]
    placement = _json.loads((root / 'packages/anatomy/placement.json').read_text(encoding='utf-8'))
    total = sum(len(grp) for info in placement.values() for grp in info['groups'].values())
    ch_total = sum(len(grp) for shelf, info in placement.items() if shelf.startswith('file-reference#') for grp in info['groups'].values())
    placements_data = _json.loads((root / 'data/placements.json').read_text(encoding='utf-8'))
    cap_src = placements_data.get('art', {}).get('file-reference', '')
    assert f'{total} file formats' in cap_src, f'data/placements.json caption mismatch: {cap_src!r} (expected {total})'
    page = browser.new_page(viewport={'width': 1280, 'height': 800}, reduced_motion='reduce')
    page.on('request', track)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(BASE + 'file-reference')
    expect(page.locator('.an-index')).to_have_count(1)
    info = page.evaluate("""() => {
        const art = document.querySelector('.ch-art, figure.art, .art-wrap');
        const svgText = art ? art.innerText : '';
        const cap = document.querySelector('.ch-art figcaption, figure.art figcaption, .art-cap')?.innerText || '';
        const body = document.querySelector('main, #content, .ch-body')?.innerText || document.body.innerText;
        return {svgText, cap, body};
    }""")
    assert f'{total} formats mapped byte by byte' in info['svgText'], f'opening picture missing {total}: {info["svgText"]!r}'
    assert f'File reference ({ch_total})' in info['svgText'], f'opening picture legend missing {ch_total}: {info["svgText"]!r}'
    assert f'{total} file formats' in info['cap'] or f'{total} file formats' in info['body'], f'caption/text missing {total}'
    assert f'any of the {total} formats' in info['body'], f'chapter intro missing {total}'
    page.close()


def check_320px_all_formats(browser, track, errors):
    """Open all 135 formats at 320 px with every section open and assert no horizontal overflow or stray backticks (C5, A2)."""
    import json as _json
    placement_path = Path(__file__).resolve().parents[1] / 'packages/anatomy/placement.json'
    placement = _json.loads(placement_path.read_text(encoding='utf-8'))
    pairs = [(shelf, fid) for shelf, info in placement.items() for grp in info['groups'].values() for fid in grp]
    assert len(pairs) == 135, f'expected 135 placed formats, got {len(pairs)}'
    page = browser.new_page(viewport={'width': 320, 'height': 640}, reduced_motion='reduce')
    page.on('request', track)
    page.on('pageerror', lambda error: errors.append(str(error)))
    last_shelf = None
    bad = []
    bad_ticks = []
    for shelf_id, fid in pairs:
        if shelf_id != last_shelf:
            page.goto(BASE + shelf_id.replace('#', '/'))
            expect(page.locator(f'.an-shelf[data-shelf="{shelf_id}"]')).to_have_count(1)
            page.evaluate("() => { window.scrollTo(0, 0); }")
            last_shelf = shelf_id
        info = page.evaluate("""async ([shelfId, fid]) => {
            const s = document.querySelector('.an-shelf[data-shelf="' + shelfId + '"]');
            await s.openSheet(fid);
            for (const d of s.querySelectorAll('details')) {
                d.open = true;
                d.preparePrint?.();
            }
            const sw = s.scrollWidth, cw = s.clientWidth;
            const dsw = document.documentElement.scrollWidth, dcw = document.documentElement.clientWidth;
            const ticks = [];
            const sh = s.querySelector('.an-sheet');
            if (sh) {
                const walker = document.createTreeWalker(sh, NodeFilter.SHOW_TEXT);
                let node;
                while ((node = walker.nextNode())) {
                    if (!node.nodeValue.includes('`')) continue;
                    const p = node.parentElement;
                    if (p?.closest('.an-byte-grid, .an-pattern, .an-pattern-code, .an-preview, .an-strings, .an-article pre')) continue;
                    if (p?.tagName === 'CODE' && (node.nodeValue === '`' || node.nodeValue === '`\\\\n')) continue;
                    if (p?.classList.contains('an-field-value') && node.nodeValue === '`\\\\n') continue;
                    ticks.push((p?.className || p?.tagName || '') + ': ' + node.nodeValue.trim().slice(0, 80));
                }
            }
            return {sw, cw, dsw, dcw, ticks};
        }""", [shelf_id, fid])
        if info['sw'] > info['cw'] + 1 or info['dsw'] > info['dcw'] + 1:
            bad.append((shelf_id, fid, info))
        if info['ticks']:
            bad_ticks.append((shelf_id, fid, info['ticks'][:3]))
    page.close()
    assert not bad, f'320px overflow with all sections open: {bad[:5]}'
    assert not bad_ticks, f'literal backtick outside bytes and patterns: {bad_ticks[:5]}'


def check_own_sheets(browser, track, errors):
    """Verify all 39 Wave A, B, C and D own sheets: credit, no draft markers, warnings, ImHex, Zstd 2nd sample and layout."""
    import base64
    import json as _json
    own_dir = Path(__file__).resolve().parents[1] / 'packages/anatomy/own'
    cases = [
        # Wave A (9)
        ('sound#sound-files', 'midi', 'MIDI', True),
        ('images#picture-files', 'qoi', 'QOI', True),
        ('images#picture-files', 'jp2', 'JPEG 2000', False),
        ('codes#codec-files', 'bz2', 'BZIP2', False),
        ('codes#codec-files', 'lz4', 'LZ4', True),
        ('codes#codec-files', 'zstd', 'Zstandard', True),
        ('file-reference#archives', 'cab', 'CAB', True),
        ('file-reference#archives', 'cpio', 'CPIO', True),
        ('file-reference#archives', 'zim', 'ZIM', True),
        # Wave B (11)
        ('file-reference#documents', 'rtf', 'RTF', False),
        ('file-reference#documents', 'eps', 'EPS', False),
        ('file-reference#fonts', 'ttf', 'TrueType', True),
        ('file-reference#fonts', 'otf', 'OpenType', False),
        ('file-reference#fonts', 'woff', 'WOFF', False),
        ('file-reference#fonts', 'woff2', 'WOFF2', False),
        ('file-reference#programs', 'pyc', 'PYC', True),
        ('file-reference#programs', 'dex', 'DEX', True),
        ('file-reference#programs', 'rpm', 'RPM', True),
        ('file-reference#programs', 'hex', 'Intel HEX', True),
        ('file-reference#programs', 'uf2', 'UF2', True),
        # Wave C (8)
        ('file-reference#data', 'asn1', 'ASN.1', False),
        ('file-reference#data', 'protobuf', 'Protocol Buffers', True),
        ('file-reference#data', 'bson', 'BSON', True),
        ('file-reference#data', 'msgpack', 'MessagePack', True),
        ('file-reference#data', 'bencode', 'Bencode', True),
        ('file-reference#data', 'bplist', 'Binary plist', True),
        ('file-reference#data', 'pickle', 'Pickle', True),
        ('file-reference#data', 'openssh', 'OpenSSH key', True),
        # Wave D (11)
        ('file-reference#disks', 'mbr', 'MBR', True),
        ('file-reference#disks', 'vhd', 'VHD', True),
        ('file-reference#disks', 'fat32', 'FAT32', True),
        ('file-reference#disks', 'exfat', 'exFAT', True),
        ('file-reference#disks', 'ext4', 'ext4', True),
        ('file-reference#disks', 'ntfs', 'NTFS', True),
        ('file-reference#disks', 'apfs', 'APFS', True),
        ('file-reference#disks', 'evtx', 'EVTX', True),
        ('file-reference#disks', 'lnk', 'LNK', True),
        ('file-reference#disks', 'dsstore', '.DS_Store', True),
        ('file-reference#disks', 'thumbcache', 'thumbcache', True),
    ]
    for theme, width, height in (('light', 1280, 800), ('dark', 390, 844), ('dark', 320, 640)):
        page = browser.new_page(color_scheme=theme, viewport={'width': width, 'height': height}, reduced_motion='reduce')
        page.on('request', track)
        page.on('pageerror', lambda error: errors.append(str(error)))
        # Verify Fonts and Disks shelves default credit before opening a sheet (all-own shelves)
        page.goto(BASE + 'file-reference/fonts')
        expect(page.locator('.an-shelf[data-shelf="file-reference#fonts"] .an-credit')).to_have_text('Sheets made for this book.')
        page.goto(BASE + 'file-reference/disks')
        expect(page.locator('.an-shelf[data-shelf="file-reference#disks"] .an-credit')).to_have_text('Sheets made for this book.')
        for shelf_id, key, name, has_imhex in cases:
            page.goto(BASE + shelf_id.replace('#', '/'))
            shelf = page.locator(f'.an-shelf[data-shelf="{shelf_id}"]')
            expect(shelf).to_have_count(1)
            sheet = choose(shelf, name)
            page.evaluate("""(sel) => {
                const s = document.querySelector(sel);
                for (const d of s.querySelectorAll('details')) { d.open = true; d.preparePrint?.(); }
            }""", f'.an-shelf[data-shelf="{shelf_id}"]')
            info = page.evaluate("""(sel) => {
                const s = document.querySelector(sel);
                const sh = s.querySelector('.an-sheet');
                const txt = sh.innerText;
                return {
                    credit: s.querySelector('.an-credit').innerText,
                    hasBad: /\\[TESTED\\]|\\[SOURCE\\b|\\bresearch\\b/i.test(txt),
                    hasRawNote: /raw bytes/i.test(txt),
                    hasNoRun: /read it, do not run it/i.test(txt),
                    hasNoFlash: /do not flash it/i.test(txt),
                    hasNeverUse: /never use/i.test(txt),
                    patterns: s.querySelectorAll('.an-pattern-item').length,
                    sw: s.scrollWidth, cw: s.clientWidth,
                    dsw: document.documentElement.scrollWidth, dcw: document.documentElement.clientWidth,
                };
            }""", f'.an-shelf[data-shelf="{shelf_id}"]')
            assert info['credit'] == 'Sheet made for this book.', f'{key}: {info["credit"]}'
            assert not info['hasBad'], f'{key} contains draft marker'
            assert info['hasRawNote'], f'{key} missing raw-byte note'
            if key in ('pyc', 'dex', 'rpm', 'uf2', 'pickle'):
                assert info['hasNoRun'], f'{key} missing do-not-run note'
            if key == 'uf2':
                assert info['hasNoFlash'], f'{key} missing do-not-flash note'
            if key == 'openssh':
                assert info['hasNeverUse'], f'{key} missing never-use warning'
            assert (info['patterns'] > 0) == has_imhex, f'{key} patterns={info["patterns"]} expected={has_imhex}'
            assert info['sw'] <= info['cw'] + 1 and info['dsw'] <= info['dcw'] + 1, f'{key} ({width}px) overflow {info}'
            if theme == 'light' and key == 'zstd':
                select = sheet.get_by_label('Sample', exact=True)
                expect(select.locator('option[value="compressed"]')).to_have_text('Compressed block (24 text bytes)')
                select.select_option('compressed')
                expect(sheet.locator('.an-sample-note')).to_contain_text('23-byte single-segment Zstandard frame')
                expect(sheet.locator('.an-file-summary')).to_contain_text('23 bytes')
            if theme == 'light' and key == 'qoi':
                raw = base64.b64decode(_json.loads((own_dir / 'qoi.json').read_text())['samples'][0]['b64'])
                send_file(shelf, 'user.qoi', raw)
                expect(shelf.locator('.an-status')).to_contain_text('raw bytes')
        page.close()



def check_all_samples_tour_step1(browser, track, errors):
    """Open all samples across all 135 formats and verify every tour opens at Step 1 without scrolling or moving focus (Finding 33)."""
    import json as _json
    placement_path = Path(__file__).resolve().parents[1] / 'packages/anatomy/placement.json'
    placement = _json.loads(placement_path.read_text(encoding='utf-8'))
    pairs = [(shelf, fid) for shelf, info in placement.items() for grp in info['groups'].values() for fid in grp]
    page = browser.new_page(viewport={'width': 1280, 'height': 800}, reduced_motion='reduce')
    page.on('request', track)
    page.on('pageerror', lambda error: errors.append(str(error)))
    last_chapter = None
    total_samples = 0
    total_tours = 0
    bad = []
    for shelf_id, fid in pairs:
        chapter = shelf_id.split('#')[0]
        if chapter != last_chapter:
            page.goto(BASE + chapter)
            expect(page.locator(f'.an-shelf[data-shelf="{shelf_id}"]')).to_have_count(1)
            page.evaluate("() => { window.scrollTo(0, 0); }")
            last_chapter = chapter
        res = page.evaluate("""async ([shelfId, fid]) => {
            const s = document.querySelector('.an-shelf[data-shelf="' + shelfId + '"]');
            const sentinel = s.querySelector('.an-choices button');
            sentinel?.focus({preventScroll: true});
            const yBeforeOpen = window.scrollY;
            await s.openSheet(fid);
            const yAfterOpen = window.scrollY;
            const focusAfterOpen = document.activeElement === sentinel;
            const issues = [];
            if (Math.abs(yAfterOpen - yBeforeOpen) > 1) {
                issues.push({sample: 'initial', err: 'scroll changed on open: ' + yBeforeOpen + ' -> ' + yAfterOpen});
            }
            if (!focusAfterOpen) {
                issues.push({sample: 'initial', err: 'focus moved on open to ' + (document.activeElement?.className || document.activeElement?.tagName)});
            }
            const select = s.querySelector('.an-sample-tools select');
            const options = select ? [...select.options].map(o => o.value) : ['sample'];
            let samplesChecked = 0;
            let toursChecked = 0;
            function inspect(sampleId) {
                samplesChecked++;
                const tour = s.querySelector('.an-tour');
                if (tour) {
                    toursChecked++;
                    const txt = tour.innerText;
                    if (!txt.includes('Step 1 of')) {
                        issues.push({sample: sampleId, err: 'tour did not open at Step 1: ' + txt.slice(0, 80)});
                    }
                    const pressed = s.querySelector('.an-byte[aria-pressed="true"]');
                    if (!pressed) {
                        issues.push({sample: sampleId, err: 'no byte selected on Step 1'});
                    }
                }
            }
            inspect(options[0]);
            if (select && options.length > 1) {
                select.focus({preventScroll: true});
                for (let i = 1; i < options.length; i++) {
                    const yBefore = window.scrollY;
                    select.value = options[i];
                    select.dispatchEvent(new Event('change', {bubbles: true}));
                    if (Math.abs(window.scrollY - yBefore) > 1) {
                        issues.push({sample: options[i], err: 'scroll changed on sample switch'});
                    }
                    if (document.activeElement !== select) {
                        issues.push({sample: options[i], err: 'focus moved on sample switch'});
                    }
                    inspect(options[i]);
                }
            }
            return {samplesChecked, toursChecked, issues};
        }""", [shelf_id, fid])
        total_samples += res['samplesChecked']
        total_tours += res['toursChecked']
        for issue in res['issues']:
            bad.append((fid, issue))
    page.close()
    assert not bad, f'Tour step-1 / scroll / focus failures ({len(bad)}): {bad[:10]}'
    assert total_samples >= 472, f'expected at least 472 samples, checked {total_samples}'
    print(f'all {total_samples} samples ({total_tours} with tours) across 135 formats open at Step 1 without scrolling or moving focus')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    errors, outside = [], []
    allowed = urlsplit(ORIGIN).netloc

    def track(request):
        url = urlsplit(request.url)
        if url.scheme in ('http', 'https') and url.netloc != allowed:
            outside.append(request.url)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for theme, width in (('light', 1180), ('dark', 390)):
            page = browser.new_page(color_scheme=theme, viewport={'width': width, 'height': 960}, reduced_motion='reduce')
            page.on('request', track)
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(BASE + 'sound/sound-files')
            shelf = page.locator(SHELF)
            expect(shelf, 'the sound pilot is present').to_have_count(1, timeout=3500)
            page.evaluate("""() => {
                const load = window.__pack;
                window.anatomyPacks = {};
                window.__pack = name => {
                    if (name.startsWith('sheets')) window.anatomyPacks[name] = (window.anatomyPacks[name] ?? 0) + 1;
                    return load(name);
                };
            }""")
            assert page.evaluate('typeof window.__anatomy') == 'undefined', 'packs are loaded on selection'
            for name in FORMATS + ['WAV', 'AAC']:
                choose(shelf, name)
                check_layout(page, shelf)
            check_aac(page, shelf, width)
            print(f'{theme}: minimum byte text contrast {check_colours(shelf.locator(".an-sheet")):.2f}:1')
            check_views(page, shelf, width)
            check_uploads(page, shelf)
            check_keyboard(page, shelf)
            mp3 = choose(shelf, 'MP3')
            expect(mp3.locator('.an-reference > details > summary').filter(has_text=re.compile(r'^Reading'))).to_have_count(0)
            # Manual opposite theme toggle check (4-case contrast: system light/dark + manual light/dark)
            manual = 'dark' if theme == 'light' else 'light'
            page.evaluate('m => document.documentElement.setAttribute("data-theme", m)', manual)
            print(f'manual-{manual} (from system-{theme}): minimum byte text contrast {check_colours(shelf.locator(".an-sheet")):.2f}:1')
            page.evaluate('() => document.documentElement.removeAttribute("data-theme")')
            assert page.evaluate('window.anatomyPacks') == {
                'sheets': 1, 'sheets-data': 1, 'sheets-imhex': 1,
            }, 'each pack is requested once'
            page.close()

        check_sheet_links(browser, track, errors)
        check_pattern_index(browser, track, errors)
        check_index_jumps(browser, track, errors)
        check_format_counts_sync(browser, track, errors)
        check_320px_all_formats(browser, track, errors)
        check_own_sheets(browser, track, errors)
        check_all_samples_tour_step1(browser, track, errors)
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=True)
        check_unplaced_fixtures(browser, track, errors, args.screenshots)
        if args.screenshots:
            capture_views(browser, args.screenshots)
        browser.close()

    assert not errors, errors
    assert not outside, outside
    print('20 shelf selections, AAC views, local uploads, PNG/ZIP checks, BMP pixels, cross-links, pattern index, index jumps, 135x320px and Wave A+B+C+D passed in Chromium')


if __name__ == '__main__':
    main()
