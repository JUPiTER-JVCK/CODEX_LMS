"""Wave 1 labs: Docker labs have controls; the other chapters still use the shared card.

usage: python3 test/wave1.py        (needs dist/ served, see test/served.py)
"""
from playwright.sync_api import sync_playwright
from served import BASE

OTHER = {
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

DOCKER = [
    ('dockdigest', 'lab-dock-digest'),
    ('dockorder', 'lab-dock-order'),
    ('dockstop', 'lab-dock-stop'),
    ('dockcache', 'lab-dock-cache'),
    ('dockstage', 'lab-dock-stage'),
    ('dockvolume', 'lab-dock-volume'),
    ('docknet', 'lab-dock-net'),
    ('dockcompose', 'lab-dock-compose'),
    ('dockscan', 'lab-dock-scan'),
]

bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def mount(page, widget):
    return page.locator('.wmount[data-w="%s"]' % widget).first


def evidence(lab):
    return lab.locator('.dock-evidence').inner_text()


def result(lab):
    return lab.locator('.dock-result').inner_text()


def press(lab, name):
    lab.get_by_role('button', name=name, exact=True).click()


def choose(lab, label, value):
    lab.locator('label', has_text=label).locator('select').select_option(value)


def fill(lab, field_id, value):
    lab.locator('#' + field_id).fill(value)


def pick(lab, field_id, value):
    lab.locator('#' + field_id).select_option(value)


def check_lab(lab):
    press(lab, 'Check')
    return result(lab)


def changed(lab, before, action, what):
    action()
    after = evidence(lab)
    check(after != before and after.strip(), '%s changes the evidence' % what)
    return after


def wrong_choice(lab, field_id, value, needle, what):
    pick(lab, field_id, value)
    text = check_lab(lab)
    check(needle in text, '%s (%s)' % (what, text[:120]))


def right_then_wrong(page):
    page.goto(BASE + 'docker')
    page.wait_for_timeout(700)

    lab = mount(page, 'dockdigest')
    check(lab.count() == 1, 'lab-dock-digest is on #docker')
    before = evidence(lab)
    changed(lab, before, lambda: press(lab, 'The publisher moved the tag'), 'moving the tag')
    check('Warning' in evidence(lab), 'the moved tag shows a warning')
    press(lab, 'Pull')
    check('Got: D2' in evidence(lab), 'a tag pull after the move gets D2')
    choose(lab, 'Pull by', 'digest')
    press(lab, 'Pull')
    check('Asked: hello@D1' in evidence(lab) and 'Got: D1' in evidence(lab), 'a digest pull after the move still gets D1 (%s)' % evidence(lab).replace('\n', ' | '))
    choose(lab, 'Image', 'legacy:1')
    press(lab, 'Pull')
    check('needs emulation' in evidence(lab), 'legacy:1 on arm64 needs emulation')
    text = check_lab(lab)
    check('empty' in text.lower() or 'Choose' in text, 'digest Check before answers does not pass (%s)' % text[:80])
    pick(lab, 'lab-dock-digest-what-to-pull', 'digest')
    pick(lab, 'lab-dock-digest-why-the-tag', 'moves')
    pick(lab, 'lab-dock-digest-legacy-on-arm64', 'emu')
    text = check_lab(lab)
    check('earlier digest' in text, 'digest right answers pass (%s)' % text[:100])
    pick(lab, 'lab-dock-digest-what-to-pull', 'tag')
    text = check_lab(lab)
    check('A tag can move' in text, 'pulling the tag again has its own message')
    pick(lab, 'lab-dock-digest-what-to-pull', 'latest')
    pick(lab, 'lab-dock-digest-what-to-pull', 'digest')
    # restore right pull, then wrong latest alone
    pick(lab, 'lab-dock-digest-what-to-pull', 'latest')
    text = check_lab(lab)
    check('another tag' in text, 'pulling latest has its own message')
    pick(lab, 'lab-dock-digest-what-to-pull', 'digest')
    pick(lab, 'lab-dock-digest-why-the-tag', 'label')
    text = check_lab(lab)
    check('digest names the bytes' in text, 'calling the digest a label has its own message')
    pick(lab, 'lab-dock-digest-why-the-tag', 'deleted')
    text = check_lab(lab)
    check('bytes behind the tag changed' in text, 'calling the warning a deletion has its own message')
    pick(lab, 'lab-dock-digest-why-the-tag', 'moves')
    pick(lab, 'lab-dock-digest-legacy-on-arm64', 'script')
    text = check_lab(lab)
    check('interpreter inside an amd64 image' in text, 'a native script has its own message')
    pick(lab, 'lab-dock-digest-legacy-on-arm64', 'fail')
    text = check_lab(lab)
    check('does not mark the pull as failed' in text, 'a failed pull has its own message')

    lab = mount(page, 'dockorder')
    before = evidence(lab)
    changed(lab, before, lambda: press(lab, 'Move down'), 'moving a Dockerfile line')
    # rebuild the careful order: lock file before COPY . ., exec start, slim, both ignores
    # start lines: FROM, COPY ., RUN, COPY requirements, CMD shell
    # move COPY requirements above COPY .
    # After one Move down from pick 0, selection moved. Reset by reloading the chapter for a clean lab.
    page.goto(BASE + 'docker')
    page.wait_for_timeout(500)
    lab = mount(page, 'dockorder')
    before = evidence(lab)
    want = [
        'FROM python:3.13',
        'COPY requirements.txt .',
        'RUN pip install -r requirements.txt',
        'COPY . .',
        'CMD ["python", "app.py"]',
    ]
    choose(lab, 'Base', 'slim')
    choose(lab, 'Start command', 'exec')
    lab.locator('label', has_text='Ignore .git').locator('input').check()
    lab.locator('label', has_text='Ignore .env').locator('input').check()
    for target, line in enumerate(want):
        for _ in range(6):
            shown = [btn.inner_text().split('. ', 1)[1] for btn in lab.locator('.dock-card').all()]
            if shown[target] == line:
                break
            at = shown.index(line)
            lab.get_by_role('button', name='%d. %s' % (at + 1, line)).click()
            press(lab, 'Move up' if at > target else 'Move down')
    after = evidence(lab)
    check(after != before and 'Context still sent: app files' in after and '.git' not in after.split('Context still sent:')[1].split('\n')[0] and 'Context size:' not in after, 'the careful Dockerfile leaves the app files and does not print the total (%s)' % after[:80])
    check('Those 40 include .git' in lab.locator('.dock-note').inner_text(), 'the context note says the starting 40 includes .git and .env')
    fill(lab, 'lab-dock-order-base', 'slim')
    fill(lab, 'lab-dock-order-ignore-path', '.env')
    fill(lab, 'lab-dock-order-start-command', 'exec form')
    fill(lab, 'lab-dock-order-context-size', '9')
    text = check_lab(lab)
    check('Context 9' in text, 'order right answers pass (%s)' % text[:120])
    fill(lab, 'lab-dock-order-base', 'alpine')
    text = check_lab(lab)
    check('Alpine uses musl' in text, 'Alpine as the careful base has its own message')
    fill(lab, 'lab-dock-order-base', 'slim')
    fill(lab, 'lab-dock-order-ignore-path', '.git')
    text = check_lab(lab)
    check('not the secret' in text and 'still in the context' not in text, 'typing .git has its own message and does not claim .env is still in the context')
    fill(lab, 'lab-dock-order-ignore-path', '.git and .env')
    text = check_lab(lab)
    check('one path' in text and 'still in the context' not in text, 'typing both ignore paths has its own message')
    fill(lab, 'lab-dock-order-ignore-path', '.env')
    fill(lab, 'lab-dock-order-start-command', 'shell form')
    text = check_lab(lab)
    check('exec form' in text, 'shell form has its own message')
    fill(lab, 'lab-dock-order-start-command', 'exec')
    fill(lab, 'lab-dock-order-context-size', '9 MB')
    text = check_lab(lab)
    check('units are a model' in text, 'calling the size megabytes has its own message')

    lab = mount(page, 'dockstop')
    before = evidence(lab)
    choose(lab, 'Scenario', 'nohandler')
    changed(lab, before, lambda: press(lab, 'Send stop'), 'sending stop with no handler')
    check('brackets are already there' in evidence(lab), 'the no-handler card says the brackets are already there')
    choose(lab, 'Scenario', 'handler')
    press(lab, 'Send stop')
    check('without that wait' in evidence(lab), 'the handler card returns without the wait')
    pick(lab, 'lab-dock-stop-why-labapi-waits', 'pid1')
    pick(lab, 'lab-dock-stop-what-to-change', 'handler')
    text = check_lab(lab)
    check('Process 1 ignored SIGTERM' in text, 'stop right answers pass (%s)' % text[:100])
    pick(lab, 'lab-dock-stop-why-labapi-waits', 'shell')
    text = check_lab(lab)
    check('brackets are already there' in text, 'the missing-brackets choice has its own message')
    pick(lab, 'lab-dock-stop-why-labapi-waits', 'always')
    text = check_lab(lab)
    check('handler scenario' in text, 'the always-waits choice has its own message')
    pick(lab, 'lab-dock-stop-why-labapi-waits', 'pid1')
    pick(lab, 'lab-dock-stop-what-to-change', 'brackets')
    text = check_lab(lab)
    check('wait is still there' in text, 'changing only the brackets has its own message')
    pick(lab, 'lab-dock-stop-what-to-change', 'copy')
    text = check_lab(lab)
    check('already names the form' in text, 'copying the scenario name has its own message')

    lab = mount(page, 'dockcache')
    before = evidence(lab)
    choose(lab, 'Dockerfile order', 'careful')
    changed(lab, before, lambda: press(lab, 'Rebuild'), 'rebuilding the careful order')
    press(lab, 'Change app.py')
    press(lab, 'Rebuild')
    check('COPY app RUN' in evidence(lab) and 'RUN pip CACHED' in evidence(lab) and 'Teaching seconds:' not in evidence(lab), 'careful rebuild after app.py marks the app copy and does not print the total')
    choose(lab, 'Dockerfile order', 'careless')
    press(lab, 'Change app.py')
    press(lab, 'Rebuild')
    before = evidence(lab)
    check('install weight 40' in before, 'a careless rebuild shows the install weight')
    lab.locator('label', has_text='Cache mount on the install').locator('input').check()
    press(lab, 'Rebuild')
    check(evidence(lab) != before and 'install weight 8' in evidence(lab), 'the cache mount changes the install weight')
    page.reload()
    page.wait_for_timeout(500)
    lab = mount(page, 'dockcache')
    choose(lab, 'Dockerfile order', 'careful')
    press(lab, 'Change app.py')
    press(lab, 'Rebuild')
    fill(lab, 'lab-dock-cache-teaching-seconds', '1')
    fill(lab, 'lab-dock-cache-first-changed-step', 'COPY app')
    text = check_lab(lab)
    check('teaching seconds were 1' in text, 'cache right answers pass (%s)' % text[:100])
    fill(lab, 'lab-dock-cache-teaching-seconds', '40')
    text = check_lab(lab)
    check('teaching weights' in text, 'treating 40 as the careful time has its own message')
    fill(lab, 'lab-dock-cache-teaching-seconds', '1')
    fill(lab, 'lab-dock-cache-first-changed-step', 'RUN pip')
    text = check_lab(lab)
    check('first changed step' in text, 'naming the install as the first changed step has its own message')

    lab = mount(page, 'dockstage')
    before = evidence(lab)
    check('needs emulation' not in before and 'image arm64' in before, 'the stage lab opens with matching architectures')
    check(lab.locator('label', has_text='Image architecture').locator('select').input_value() == 'arm64', 'the image architecture control matches the opening listing')
    lab.locator('input[type="range"]').fill('0')
    after = evidence(lab)
    check(after != before and 'binary' in after, 'the stage slider changes the evidence')
    choose(lab, 'Image architecture', 'amd64')
    check('needs emulation' in evidence(lab), 'an amd64 image on arm64 needs emulation')
    lab.locator('label', has_text='Python script').locator('input').check()
    check('platform line is unchanged' in evidence(lab), 'the script toggle leaves emulation on screen')
    pick(lab, 'lab-dock-stage-what-was-left-out', 'compiler')
    pick(lab, 'lab-dock-stage-architecture-mismatch', 'emu')
    text = check_lab(lab)
    check('kept the binary' in text, 'stage right answers pass (%s)' % text[:100])
    pick(lab, 'lab-dock-stage-what-was-left-out', 'nothing')
    text = check_lab(lab)
    check('left out' in text, 'saying the small image left nothing out has its own message')
    pick(lab, 'lab-dock-stage-what-was-left-out', 'binary')
    text = check_lab(lab)
    check('holds the binary' in text, 'saying the small image kept the compiler has its own message')
    pick(lab, 'lab-dock-stage-what-was-left-out', 'compiler')
    pick(lab, 'lab-dock-stage-architecture-mismatch', 'script')
    text = check_lab(lab)
    check('script toggle does not change' in text, 'a script skipping emulation has its own message')
    pick(lab, 'lab-dock-stage-architecture-mismatch', 'host')
    text = check_lab(lab)
    check('host stays as it is' in text, 'rebuilding the host has its own message')

    lab = mount(page, 'dockvolume')
    before = evidence(lab)
    choose(lab, 'Mount', 'volume')
    press(lab, 'Store a row')
    changed(lab, before, lambda: press(lab, 'Remove the container'), 'removing a container with a named volume')
    check('named volume still has the row' in evidence(lab), 'the named volume keeps the row')
    choose(lab, 'Mount', 'bind')
    lab.locator('label', has_text='Mac host and a database').locator('input').check()
    check('Linux virtual machine' in evidence(lab), 'the Mac bind note is on screen')
    fill(lab, 'lab-dock-volume-store-that-survives', 'named volume')
    pick(lab, 'lab-dock-volume-database-on-a-mac', 'volume')
    text = check_lab(lab)
    check('named volume kept the row' in text, 'volume right answers pass (%s)' % text[:100])
    fill(lab, 'lab-dock-volume-store-that-survives', 'writable layer')
    text = check_lab(lab)
    check('writable layer went with the container' in text, 'the writable layer has its own message')
    fill(lab, 'lab-dock-volume-store-that-survives', 'bind')
    text = check_lab(lab)
    check('host folder' in text, 'naming the bind as the surviving store has its own message')
    fill(lab, 'lab-dock-volume-store-that-survives', 'named volume')
    pick(lab, 'lab-dock-volume-database-on-a-mac', 'bind')
    text = check_lab(lab)
    check('Linux virtual machine' in text, 'a bind for a Mac database has its own message')
    pick(lab, 'lab-dock-volume-database-on-a-mac', 'layer')
    text = check_lab(lab)
    check('writable layer went with the container' in text, 'the writable layer as the database home has its own message')

    lab = mount(page, 'docknet')
    before = evidence(lab)
    changed(lab, before, lambda: press(lab, 'Connect'), 'connecting from web to db')
    choose(lab, 'Target', 'localhost:5432')
    press(lab, 'Connect')
    check('refused on loopback' in evidence(lab), 'localhost from web is refused')
    choose(lab, 'Target', 'registry:5000')
    choose(lab, 'Publish', 'all')
    press(lab, 'Connect')
    check('AirPlay' in evidence(lab), 'host port 5000 shows the AirPlay line')
    choose(lab, 'Publish', 'mac')
    press(lab, 'Connect')
    check('publish you chose' in evidence(lab), 'the Mac registry publish succeeds')
    fill(lab, 'lab-dock-net-target-from-web', 'db:5432')
    fill(lab, 'lab-dock-net-registry-publish', '127.0.0.1:5001:5000')
    text = check_lab(lab)
    check('database is db' in text, 'net right answers pass (%s)' % text[:100])
    fill(lab, 'lab-dock-net-target-from-web', 'localhost:5432')
    text = check_lab(lab)
    check('localhost is web' in text, 'localhost as the database target has its own message')
    fill(lab, 'lab-dock-net-target-from-web', 'db')
    fill(lab, 'lab-dock-net-registry-publish', '5000:5000')
    text = check_lab(lab)
    check('Use 5001' in text, 'publishing the registry on 5000 has its own message')

    lab = mount(page, 'dockcompose')
    before = evidence(lab)
    check('healthy at step 3' not in lab.inner_text(), 'compose does not print the healthy step before the timeline is used')
    changed(lab, before, lambda: press(lab, 'Step'), 'stepping the compose timeline')
    for _ in range(3):
        press(lab, 'Step')
    check('connection refused' in evidence(lab), 'short depends_on starts web too early')
    choose(lab, 'depends_on', 'healthy')
    for _ in range(4):
        press(lab, 'Step')
    check('web started and connected' in evidence(lab), 'service_healthy waits for the database')
    choose(lab, 'Password', 'secret')
    press(lab, 'docker compose down')
    check('volume is kept' in evidence(lab), 'down keeps the volume')
    press(lab, 'docker compose down -v')
    check('volume is gone' in evidence(lab), 'down -v deletes the volume')
    fill(lab, 'lab-dock-compose-depends-on', 'service_healthy')
    fill(lab, 'lab-dock-compose-secret', 'secret file')
    pick(lab, 'lab-dock-compose-what-down-does', 'keeps')
    text = check_lab(lab)
    check('down keeps the volume' in text, 'compose right answers pass (%s)' % text[:100])
    fill(lab, 'lab-dock-compose-depends-on', 'short')
    text = check_lab(lab)
    check('started before the database was healthy' in text, 'short depends_on has its own message')
    fill(lab, 'lab-dock-compose-depends-on', 'healthy')
    fill(lab, 'lab-dock-compose-secret', 'environment')
    text = check_lab(lab)
    check('container environment' in text, 'a password in the environment has its own message')
    fill(lab, 'lab-dock-compose-secret', 'secret')
    pick(lab, 'lab-dock-compose-what-down-does', 'deletes')
    text = check_lab(lab)
    check('down keeps it' in text, 'saying down deletes the volume has its own message')
    pick(lab, 'lab-dock-compose-what-down-does', 'same')
    text = check_lab(lab)
    check('different volume lines' in text, 'saying down and down -v match has its own message')

    lab = mount(page, 'dockscan')
    before = evidence(lab)
    check('0.77.0' not in before and '0.77.0' not in lab.locator('.dock-note').inner_text() and 'marked unsafe' in before, 'the scan lab does not name the safe release before the version is changed')
    lab.locator('label', has_text='Also check USER and ports').locator('input').check()
    after = evidence(lab)
    check(after != before and 'USER root' in after, 'the USER review changes the scan card')
    choose(lab, 'Severity', 'critical')
    check('FIXTURE-LIB-1' in evidence(lab) and 'FIXTURE-BASE-1' not in evidence(lab), 'the severity filter hides the other findings')
    choose(lab, 'Scanner version', '0.77.0')
    check('not marked unsafe' in evidence(lab), 'the recorded scanner is the version the listing does not mark unsafe')
    pick(lab, 'lab-dock-scan-safe-to-ship', 'no')
    pick(lab, 'lab-dock-scan-what-to-check-next', 'user')
    fill(lab, 'lab-dock-scan-safe-scanner-version', '0.77.0')
    text = check_lab(lab)
    check('not safe to ship' in text, 'scan right answers pass (%s)' % text[:100])
    pick(lab, 'lab-dock-scan-safe-to-ship', 'count')
    text = check_lab(lab)
    check('not a configuration review' in text, 'trusting the finding count has its own message')
    pick(lab, 'lab-dock-scan-safe-to-ship', 'copy')
    text = check_lab(lab)
    check('already shows the user' in text, 'copying USER root has its own message')
    pick(lab, 'lab-dock-scan-safe-to-ship', 'no')
    pick(lab, 'lab-dock-scan-what-to-check-next', 'filter')
    text = check_lab(lab)
    check('filter hides findings' in text, 'checking only the filter has its own message')
    pick(lab, 'lab-dock-scan-what-to-check-next', 'old')
    text = check_lab(lab)
    check('scanner versions are unsafe' in text, 'installing an unsafe scanner has its own message')
    pick(lab, 'lab-dock-scan-what-to-check-next', 'user')
    fill(lab, 'lab-dock-scan-safe-scanner-version', '0.69.4')
    text = check_lab(lab)
    check('unsafe' in text, 'typing an unsafe scanner version has its own message')

    # choice position is not always first, and the right option is not the longest
    page.goto(BASE + 'docker')
    page.wait_for_timeout(400)
    first_right = 0
    choices = 0
    longest_right = 0
    for widget, _ident in DOCKER:
        lab = mount(page, widget)
        for sel in lab.locator('.dock-form select').all():
            opts = sel.locator('option').all()
            labels = [o.inner_text() for o in opts if o.get_attribute('value')]
            if len(labels) < 2:
                continue
            choices += 1
            # the right option is the one whose value the lab treats as correct; read data from the option order by checking length later
    check(choices == 11, 'docker labs have 11 choice questions (%d)' % choices)
    # positions: inspect option values against the known correct values in a fixed order
    expect_pos = {
        'lab-dock-digest-what-to-pull': ('digest', 1),
        'lab-dock-digest-why-the-tag': ('moves', 2),
        'lab-dock-digest-legacy-on-arm64': ('emu', 1),
        'lab-dock-stage-what-was-left-out': ('compiler', 1),
        'lab-dock-stage-architecture-mismatch': ('emu', 2),
        'lab-dock-volume-database-on-a-mac': ('volume', 2),
        'lab-dock-compose-what-down-does': ('keeps', 1),
        'lab-dock-scan-safe-to-ship': ('no', 2),
        'lab-dock-scan-what-to-check-next': ('user', 0),
        'lab-dock-stop-why-labapi-waits': ('pid1', 1),
        'lab-dock-stop-what-to-change': ('handler', 2),
    }
    positions = set()
    for field_id, (value, pos) in expect_pos.items():
        sel = page.locator('#' + field_id)
        values = [o.get_attribute('value') for o in sel.locator('option').all() if o.get_attribute('value')]
        texts = [o.inner_text() for o in sel.locator('option').all() if o.get_attribute('value')]
        check(values[pos] == value, '%s keeps the right option at position %d' % (field_id, pos))
        positions.add(pos)
        right = texts[pos]
        check(all(len(right) <= len(t) or right == t for t in texts) and any(len(t) > len(right) for t in texts),
              '%s right option is not the longest (%s)' % (field_id, right))
    check(positions == {0, 1, 2}, 'correct options use more than the first position')
    check(page.locator('text=Move the cards').count() == 0, 'docker does not tell the reader to move cards that are not controls')
    check('Function(' not in open(__file__.replace('test/wave1.py', 'src/ws-docker.js'), encoding='utf-8').read(),
          'docker labs are not built with Function()')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1280, 'height': 900})
        right_then_wrong(page)
        for chapter, ids in OTHER.items():
            page.goto(BASE + chapter)
            page.wait_for_timeout(700)
            for ident in ids:
                field = page.locator('[id^="%s-"]' % ident).first
                check(field.count() == 1, '%s is on #%s' % (ident, chapter))
                if field.count() != 1:
                    continue
                button = page.locator('[id^="%s-"]' % ident).first.locator('xpath=ancestor::*[.//button[normalize-space()="Check"]][1]').get_by_role('button', name='Check')
                check(button.count() >= 1, '%s has a Check button' % ident)
                if button.count():
                    button.first.click()
                    result_el = button.first.locator('xpath=following::p[contains(@class,"wave-result")][1]')
                    text = result_el.inner_text() if result_el.count() else ''
                    check(bool(text) and 'Answer, then press Check' not in text, '%s Check writes a result under the button (%s)' % (ident, text[:80]))
        browser.close()
    if bad:
        raise SystemExit('%d failed' % len(bad))


if __name__ == '__main__':
    main()
