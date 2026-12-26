"""Search that tolerates one missing, extra or substituted letter, or one swap of two neighbouring letters,
and the phone search placeholder.

A one-letter typo of an existing command must still find that command. A swap such as wireshakr or gerp
must still find Wireshark or grep. Exact search of the same name still ranks that command first, and the
result list stays at most 12. On a narrow phone the placeholder must fit; the accessible name stays the
longer one.

If the built page does not yet call the matcher, this test fails: the lead must apply the engine
change in docs/expand/notes/2g-lead.md and rebuild.

usage: python3 test/searchtypo.py        (needs dist/ served, see test/served.py)
"""
import sys
from playwright.sync_api import sync_playwright
from served import BASE

bad = []

LONG_PLACEHOLDER = 'Search commands and topics'
SHORT_PLACEHOLDER = 'Search'
ARIA = 'Search the book (press / to focus)'
LEAD = 'the lead must apply the engine.js change in docs/expand/notes/2g-lead.md and rebuild dist/'


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def hits(page):
    return page.locator('#results a[role=option]')


def search(page, query):
    page.locator('#q').fill(query)
    page.wait_for_timeout(250)
    return hits(page)


def placeholder_fits(page):
    return page.evaluate('''() => {
      const q = document.querySelector('#q');
      const cs = getComputedStyle(q);
      const span = document.createElement('span');
      span.style.cssText = 'position:absolute;left:-9999px;top:0;white-space:pre;font-family:' + cs.fontFamily
        + ';font-size:' + cs.fontSize + ';font-weight:' + cs.fontWeight;
      span.textContent = q.getAttribute('placeholder') || '';
      document.body.appendChild(span);
      const textW = span.getBoundingClientRect().width;
      span.remove();
      const inner = q.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      return { textW: textW, inner: inner, fits: textW <= inner + 0.5, placeholder: q.getAttribute('placeholder') };
    }''')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        page = browser.new_page(viewport={'width': 1180, 'height': 850})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(BASE + 'welcome')
        page.wait_for_selector('#q')
        page.wait_for_timeout(400)

        ranked = page.evaluate('() => typeof window.__searchRank === "function"')
        check(ranked, 'the built page defines the typo matcher' + ('' if ranked else '; ' + LEAD))

        exact = search(page, 'tcpdump')
        check(exact.count() >= 1 and 'tcpdump' in exact.first.inner_text().lower(),
              'exact search still finds the tcpdump command')
        check(exact.count() <= 12, 'exact search still keeps at most 12 results (%d)' % exact.count())

        typo = search(page, 'tcpdmp')
        texts = [typo.nth(i).inner_text() for i in range(typo.count())]
        found = any('tcpdump' in t.lower() for t in texts)
        check(found, 'one missing letter in tcpdump (tcpdmp) still finds the command'
              + ('' if found else '; ' + LEAD + '. Hits: ' + repr(texts[:5])))
        check(typo.count() <= 12, 'typo search still keeps at most 12 results (%d)' % typo.count())

        extra = search(page, 'tcpdumpp')
        extra_texts = [extra.nth(i).inner_text() for i in range(extra.count())]
        extra_found = any('tcpdump' in t.lower() for t in extra_texts)
        check(extra_found, 'one extra letter in tcpdump (tcpdumpp) still finds the command'
              + ('' if extra_found else '; ' + LEAD))

        swapped = search(page, 'chmox')
        swapped_texts = [swapped.nth(i).inner_text() for i in range(swapped.count())]
        swapped_found = any('chmod' in t.lower() for t in swapped_texts)
        check(swapped_found, 'one substituted letter in chmod (chmox) still finds the command'
              + ('' if swapped_found else '; ' + LEAD))

        chapter = search(page, 'cryptograpy')
        chapter_texts = [chapter.nth(i).inner_text() for i in range(chapter.count())]
        chapter_found = any('cryptography' in t.lower() for t in chapter_texts)
        check(chapter_found, 'one missing letter in Cryptography (cryptograpy) still finds that chapter'
              + ('' if chapter_found else '; ' + LEAD))

        shark = search(page, 'wireshakr')
        shark_texts = [shark.nth(i).inner_text() for i in range(shark.count())]
        shark_found = any('wireshark' in t.lower() for t in shark_texts)
        check(shark_found, 'a swap of neighbouring letters in Wireshark (wireshakr) still finds Wireshark'
              + ('' if shark_found else '; ' + LEAD + '. Hits: ' + repr(shark_texts[:5])))
        check(shark.count() <= 12, 'wireshakr still keeps at most 12 results (%d)' % shark.count())

        gerp = search(page, 'gerp')
        gerp_texts = [gerp.nth(i).inner_text() for i in range(gerp.count())]
        gerp_found = any(t.lower().split('\n')[0].startswith('grep') or t.lower().startswith('grep')
                         for t in gerp_texts)
        check(gerp_found, 'a swap of neighbouring letters in grep (gerp) still finds grep in the first 12'
              + ('' if gerp_found else '; ' + LEAD + '. Hits: ' + repr(gerp_texts[:12])))
        check(gerp.count() <= 12, 'gerp still keeps at most 12 results (%d)' % gerp.count())

        # nmp is a substring of snmpwalk and one missing letter from nmap. Exact hits stay first.
        mixed = search(page, 'nmp')
        mixed_titles = [mixed.nth(i).inner_text().split('\n')[0].lower() for i in range(mixed.count())]
        check(mixed_titles and 'nmp' in mixed_titles[0],
              'an exact substring hit ranks above a typo hit (%s)' % (mixed_titles[:4],))
        check(any(t.startswith('nmap') for t in mixed_titles),
              'nmp still recovers nmap by one missing letter' + ('' if any(t.startswith('nmap') for t in mixed_titles) else '; ' + LEAD))

        page.locator('#q').fill('hashing')
        page.wait_for_timeout(250)
        first = hits(page).first.inner_text() if hits(page).count() else ''
        check('hash' in first.lower(), 'exact hashing still ranks a hashing hit first (%s)' % first[:80])

        page.locator('#q').fill('tcpdump')
        page.wait_for_timeout(250)
        page.locator('#q').press('ArrowDown')
        active = page.locator('#results a.on')
        check(active.count() == 1, 'ArrowDown still highlights a search result')
        page.locator('#q').press('Escape')
        check(page.locator('#results').is_hidden(), 'Escape still closes the results')

        desk = placeholder_fits(page)
        check(page.locator('#q').get_attribute('placeholder') == LONG_PLACEHOLDER,
              'a wide window keeps the long placeholder')
        check(page.locator('#q').get_attribute('aria-label') == ARIA, 'the accessible name stays the longer one')
        check(not errors, 'no page errors ' + str(errors))
        page.close()

        phone = browser.new_page(viewport={'width': 390, 'height': 844})
        phone_errors = []
        phone.on('pageerror', lambda e: phone_errors.append(str(e)))
        phone.goto(BASE + 'welcome')
        phone.wait_for_selector('#q')
        phone.evaluate('() => document.fonts.ready')
        phone.wait_for_timeout(500)
        ph = phone.locator('#q').get_attribute('placeholder')
        fit = placeholder_fits(phone)
        check(ph == SHORT_PLACEHOLDER, 'at 390 px the placeholder is the short text (%r)' % ph
              + ('' if ph == SHORT_PLACEHOLDER else '; rebuild dist/ so src/ws-0-search.js is in the page'))
        check(fit['fits'], 'the phone placeholder fits in the search field (text %.1f px, field %.1f px)'
              % (fit['textW'], fit['inner']))
        check(phone.locator('#q').get_attribute('aria-label') == ARIA,
              'the phone accessible name stays the longer one')
        check(not phone_errors, 'no page errors on the phone ' + str(phone_errors))
        phone.close()

        narrow = browser.new_page(viewport={'width': 320, 'height': 700})
        narrow.goto(BASE + 'welcome')
        narrow.wait_for_selector('#q')
        narrow.evaluate('() => document.fonts.ready')
        narrow.wait_for_timeout(400)
        nfit = placeholder_fits(narrow)
        check(nfit['fits'] and narrow.locator('#q').get_attribute('placeholder') == SHORT_PLACEHOLDER,
              'at 320 px the short placeholder still fits')
        narrow.close()

        browser.close()
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
