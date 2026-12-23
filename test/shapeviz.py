"""Phase 4 reader contract. Run against a served dist like test/navviz.py."""
from playwright.sync_api import sync_playwright
from served import BASE


def check(browser, theme, width):
    page = browser.new_page(color_scheme=theme, viewport={'width': width, 'height': 840})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(BASE + 'contents')
    page.wait_for_selector('#toclist')
    parts = page.locator('.toc-part')
    assert parts.count() == page.evaluate('window.__PARTS.length')
    texts = page.locator('.toc-part .part-opener').all_text_contents()
    assert len(texts) == parts.count() and all(120 <= len(t.split()) <= 200 for t in texts)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.evaluate("location.hash = 'structures'")
    page.wait_for_selector("#page.dom-algo .part-opener")
    assert page.locator("#page .part-opener").text_content() == texts[3]
    page.evaluate("""() => {
        const c = window.__BOOK.chapters.find(c => c.id === 'formats');
        c.needs = ['welcome', 'files'];
        c.summary = ['One sentence.', 'Two sentences.', 'Three sentences.'];
        location.hash = 'formats';
    }""")
    page.wait_for_selector('#page .needs')
    assert not page.locator('#page .part-opener').count()
    assert page.locator('.goals + .needs a').evaluate_all('(a) => a.map(x => x.hash)') == ['#welcome', '#files']
    assert page.locator('.in-short + [id="formats/practice"]').count() == 1
    assert 'Three sentences.' in page.locator('.in-short').inner_text()
    closing = page.locator('[id="formats/glossary-and-next-steps"]')
    assert 'Key terms and what comes next' in closing.inner_text()
    assert page.locator('[id="formats/glossary-and-next-steps"] + dl dt').count() == page.evaluate(
        "window.__BOOK.chapters.find(c => c.id === 'formats').terms.length")
    assert page.evaluate("""Array.from(document.querySelectorAll('.needs,.in-short,.part-opener,.key-terms'))
        .every(e => e.scrollWidth <= e.clientWidth + 1)""")
    page.locator('.needs a').first.click()
    page.wait_for_selector('#page.dom-start')
    assert not page.locator('.needs,.in-short').count()
    assert not errors, errors
    page.close()
    print('ok', theme, width)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    for theme in ('light', 'dark'):
        for width in (390, 1180):
            check(browser, theme, width)
    browser.close()
