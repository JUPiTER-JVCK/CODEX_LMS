"""Shared browser contracts for the v3 labs."""
from playwright.sync_api import sync_playwright

ORIGIN = 'http://localhost:8765/'
PAGE = ORIGIN + 'index.html#'


def output(lab, *needles):
    text = lab.locator('.v3-results').inner_text()
    for needle in needles:
        assert needle in text, (needle, text)


def keyboard(lab, name):
    button = lab.get_by_role('button', name=name, exact=True)
    button.focus()
    button.press('Space')


def run(cases, parity):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 1180, 'height': 850}, reduced_motion='reduce')
        errors, remote = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        page.on('request', lambda req: remote.append(req.url)
                if not req.url.startswith((ORIGIN, 'data:', 'blob:')) else None)
        page.goto(PAGE + cases[0][0])
        page.locator('#page h1').wait_for()
        parity(page)
        for chapter, widget, interaction in cases:
            page.set_viewport_size({'width': 1180, 'height': 850})
            page.goto(PAGE + chapter)
            lab = page.locator(f'#page [data-w="{widget}"] .v3lab')
            lab.wait_for()
            assert lab.evaluate("""el => [...el.querySelectorAll('input, textarea, select, button')].every(node =>
                node.tagName === 'BUTTON' ? !!node.textContent.trim() :
                !!(node.getAttribute('aria-label') || node.labels?.length))"""), widget
            interaction(lab, page)
            canvas = lab.locator('canvas')
            if canvas.count():
                assert canvas.evaluate("""c => {
                    const pixels = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
                    return pixels.some((value, index) => value !== pixels[index % 4]);
                }"""), widget
            page.set_viewport_size({'width': 390, 'height': 800})
            backgrounds = {}
            for theme in ('light', 'dark', 'system'):
                page.emulate_media(color_scheme='light' if theme == 'system' else theme, reduced_motion='reduce')
                page.evaluate("""theme => {
                    const root = document.documentElement;
                    if (theme === 'system') root.removeAttribute('data-theme');
                    else root.setAttribute('data-theme', theme);
                }""", theme)
                backgrounds[theme] = lab.evaluate("e => getComputedStyle(e).backgroundColor")
                layout = lab.evaluate("""e => ({
                    right: e.getBoundingClientRect().right,
                    viewport: document.documentElement.clientWidth,
                    overflow: e.scrollWidth - e.clientWidth,
                    motion: getComputedStyle(e).transitionDuration
                })""")
                assert layout['right'] <= layout['viewport'] + 1 and layout['overflow'] <= 1, (widget, theme, layout)
                assert layout['motion'] == '0s', (widget, layout)
            assert backgrounds['light'] != backgrounds['dark'], (widget, backgrounds)
            assert backgrounds['system'] == backgrounds['light'], (widget, backgrounds)
            page.evaluate("location.hash = 'contents'")
            lab.wait_for(state='detached')
            page.evaluate('id => location.hash = id', chapter)
            lab.wait_for()
            print('PASS', widget, 'interaction, accessible controls, themes, 390 px, teardown')
        assert not errors, errors
        assert not remote, remote
        browser.close()
    print(f'{len(cases)} labs; zero console errors or off-origin requests')
