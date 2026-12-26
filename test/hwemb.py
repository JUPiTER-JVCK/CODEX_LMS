"""SPI lab: all four clock modes on the teaching waveform.

usage: python3 test/hwemb.py        (needs dist/ served, see test/served.py)
"""
import sys
from playwright.sync_api import sync_playwright
from served import BASE

bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(BASE + 'hw-embedded')
        page.wait_for_timeout(800)
        lab = page.locator('.wmount[data-w="hwembspi"]')
        check(lab.count() == 1, 'the SPI lab is on the chapter')
        about = page.locator('.wmount[data-w="hwembspi"]').locator('xpath=preceding-sibling::*[1]')
        modes = {
            '3': '0xA5',
            '2': '0x52',
            '1': '0x52',
            '0': '0xA5',
        }
        select = lab.get_by_label('Clock mode')
        check(select.count() == 1, 'the SPI lab offers a clock mode')
        options = select.locator('option').all_inner_texts() if select.count() else []
        check(options == ['mode 3', 'mode 2', 'mode 1', 'mode 0'], 'the SPI lab offers all four modes: %r' % options)
        opened = lab.locator('.hwemb-result').inner_text()
        check('0x52' in opened and '0xA5' not in opened, 'the SPI lab opens on mode 2, before the reader chooses mode 3 (%s)' % opened)
        for mode, byte in modes.items():
            select.select_option(mode)
            page.wait_for_timeout(100)
            text = lab.locator('.hwemb-result').inner_text()
            check(byte in text, 'mode %s reads MOSI %s (%s)' % (mode, byte, text))
            if mode == '3':
                check('0x5A' in text and 'matches the card' in text, 'mode 3 matches the datasheet card')
            else:
                check('Wrong mode' in text, 'mode %s is the wrong mode for the card' % mode)
        notes = page.locator('.hwemb-model')
        check(notes.count() == 8, 'each of the eight labs shows one simplified-model note (%d)' % notes.count())
        browser.close()
    if bad:
        print('%d failure(s)' % len(bad))
        sys.exit(1)
    print('all ok')


if __name__ == '__main__':
    main()
