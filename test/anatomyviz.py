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
    expect(sheet.locator('.an-byte[aria-pressed=true]')).to_have_count(0)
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
    expect(sheet.locator('.an-byte[aria-pressed=true]')).to_have_count(0)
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
    sheet.get_by_text('Reading · Inside an AAC file, byte by byte', exact=True).click()
    expect(sheet.locator('.an-article')).to_contain_text('ADTS')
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
    expect(shelf.get_by_role('status')).to_contain_text('empty')
    send_file(shelf, 'one.bin', b'\x00')
    expect(sheet.locator('.an-file-summary')).to_contain_text('1 byte')
    expect(sheet.locator('.an-diagnostics')).to_contain_text('raw bytes')
    with TemporaryDirectory(prefix='anatomy-size-') as temp:
        large = Path(temp) / 'large.bin'
        with large.open('wb') as fixture:
            fixture.truncate(16 * 1024 * 1024 + 1)
        shelf.locator('input[type=file]').set_input_files(large)
        expect(shelf.get_by_role('status')).to_contain_text('16 MiB')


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


def check_unplaced_fixtures(browser, track, errors):
    # Use the existing all-format build for these fixtures. The published pilot
    # only includes the eight sound parsers and never requires the extra pack.
    with TemporaryDirectory(prefix='anatomy-fixtures-') as output:
        subprocess.run(['node', 'build.mjs'], cwd=SAMPLES.parents[1], check=True,
                       env={**os.environ, 'ANATOMY_ALL': '1', 'ANATOMY_OUT': output},
                       stdout=subprocess.DEVNULL)
        parsers = decompress((Path(output) / 'sheets.js.gz').read_bytes()).decode()
    page = browser.new_page(reduced_motion='reduce')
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
    sheet.get_by_role('button', name='Fields', exact=True).click()
    sheet.get_by_role('searchbox', name='Find a field').fill(name)
    expect(sheet.locator('.an-field-results')).to_contain_text(name)
    expect(sheet.locator('.an-field-results img')).to_have_count(0)
    page.close()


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
            check_uploads(page, shelf)
            check_keyboard(page, shelf)
            assert page.evaluate('window.anatomyPacks') == {
                'sheets': 1, 'sheets-data': 1, 'sheets-imhex': 1,
            }, 'each pack is requested once'
            page.close()

        check_unplaced_fixtures(browser, track, errors)
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=True)
            for filename, theme, width, height in (
                ('aac-light.png', 'light', 1180, 1000),
                ('aac-dark.png', 'dark', 1180, 1000),
                ('aac-phone.png', 'dark', 390, 900),
            ):
                page = browser.new_page(color_scheme=theme, viewport={'width': width, 'height': height}, reduced_motion='reduce')
                page.goto(BASE + 'sound/sound-files')
                shelf = page.locator(SHELF)
                sheet = choose(shelf, 'AAC')
                sheet.get_by_role('button', name='Next step').click()
                page.evaluate('document.fonts.ready')
                shelf.screenshot(path=args.screenshots / filename, animations='disabled')
                page.close()
        browser.close()

    assert not errors, errors
    assert not outside, outside
    print('20 shelf selections, AAC interactions, local uploads and PNG/ZIP checks passed in Chromium')


if __name__ == '__main__':
    main()
