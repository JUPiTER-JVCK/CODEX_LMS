"""Wave 1 labs: each new lab is on its chapter, and Check reports under the button.

usage: python3 test/wave1.py        (needs dist/ served, see test/served.py)
"""
from playwright.sync_api import sync_playwright
from served import BASE

LABS = {
    'docker': [
        'lab-dock-digest', 'lab-dock-order', 'lab-dock-stop', 'lab-dock-cache', 'lab-dock-stage',
        'lab-dock-volume', 'lab-dock-net', 'lab-dock-compose', 'lab-dock-scan',
    ],
    'cloud': [
        'lab-cloud-patch', 'lab-cloud-deny', 'lab-cloud-zone', 'lab-cloud-recovery', 'lab-cloud-scale',
        'lab-cloud-match', 'lab-cloud-addresses', 'lab-cloud-designs',
    ],
    'devtools': [
        'lab-devtools-consoles', 'lab-devtools-cors', 'lab-devtools-edit', 'lab-devtools-summary',
        'lab-devtools-cache', 'lab-devtools-har', 'lab-devtools-cookie', 'lab-devtools-stores',
        'lab-devtools-longtask',
    ],
    'hdmi': [
        'lab-hdmi-limit', 'lab-hdmi-panel', 'lab-hdmi-chroma', 'lab-hdmi-rate', 'lab-hdmi-frl',
        'lab-hdmi-cable', 'lab-hdmi-edid', 'lab-hdmi-range', 'lab-hdmi-return', 'lab-hdmi-settings',
    ],
}

bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1280, 'height': 900})
        for chapter, ids in LABS.items():
            page.goto(BASE + chapter)
            page.wait_for_timeout(700)
            for ident in ids:
                lab = page.locator('.wmount[data-w="wavelab"]').filter(has=page.locator('#' + ident + '-digest-before-the-move, select, input')).locator('xpath=ancestor::*[contains(@class,"wmount")]')
                mount = page.locator('[id="%s-digest-before-the-move"]' % ident)
                # each field id is prefixed with the lab id
                field = page.locator('[id^="%s-"]' % ident).first
                check(field.count() == 1, '%s is on #%s' % (ident, chapter))
                if field.count() != 1:
                    continue
                card = field.locator('xpath=ancestor::*[contains(@class,"wave") or contains(@class,"viz")][1]')
                button = page.locator('[id^="%s-"]' % ident).first.locator('xpath=ancestor::*[.//button[normalize-space()="Check"]][1]').get_by_role('button', name='Check')
                check(button.count() >= 1, '%s has a Check button' % ident)
                if button.count():
                    button.first.click()
                    result = button.first.locator('xpath=following::p[contains(@class,"wave-result")][1]')
                    text = result.inner_text() if result.count() else ''
                    check(bool(text) and 'Answer, then press Check' not in text, '%s Check writes a result under the button (%s)' % (ident, text[:80]))
        # a why question is a choice, and a wrong choice has its own message
        page.goto(BASE + 'docker')
        page.wait_for_timeout(500)
        page.locator('#lab-dock-stop-why-labapi-waits').select_option('shell')
        page.locator('#lab-dock-stop-why-labapi-waits').locator('xpath=ancestor::*[.//button[normalize-space()="Check"]][1]').get_by_role('button', name='Check').click()
        msg = page.locator('#lab-dock-stop-why-labapi-waits').locator('xpath=ancestor::*[.//p[contains(@class,"wave-result")]][1]').locator('.wave-result').inner_text()
        check('brackets are already there' in msg, 'the stop lab refuses the missing-brackets choice with its own message')
        browser.close()
    if bad:
        raise SystemExit('%d failed' % len(bad))


if __name__ == '__main__':
    main()
