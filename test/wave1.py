"""Wave 1 labs: Docker labs have controls; the other chapters still use the shared card.

usage: python3 test/wave1.py        (needs dist/ served, see test/served.py)
"""
import hashlib
import os
import re
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]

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
    box = lab.locator('.dock-evidence, .wave-evidence').first
    return box.inner_text()


def result(lab):
    box = lab.locator('.dock-result, .wave-result').first
    return box.inner_text()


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
        'FROM python:3.13-slim',
        'COPY requirements.txt .',
        'RUN pip install -r requirements.txt',
        'COPY . .',
        'CMD ["python", "app.py"]',
    ]
    choose(lab, 'Base', 'slim')
    check('FROM python:3.13-slim' in evidence(lab) and 'FROM python:3.13\n' not in evidence(lab), 'choosing slim changes the FROM line')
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
    pick(lab, 'lab-dock-order-start-command', 'exec')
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
    pick(lab, 'lab-dock-order-start-command', 'shell')
    text = check_lab(lab)
    check('exec form' in text, 'shell form has its own message')
    pick(lab, 'lab-dock-order-start-command', 'exec')
    fill(lab, 'lab-dock-order-context-size', '9 MB')
    text = check_lab(lab)
    check('units are a model' in text, 'calling the size megabytes has its own message')

    def arrange(lab, lines):
        for target, line in enumerate(lines):
            for _ in range(8):
                shown = [btn.inner_text().split('. ', 1)[1] for btn in lab.locator('.dock-card').all()]
                if shown[target] == line:
                    break
                at = shown.index(line)
                lab.get_by_role('button', name='%d. %s' % (at + 1, line)).click()
                press(lab, 'Move up' if at > target else 'Move down')

    page.reload()
    page.wait_for_timeout(400)
    lab = mount(page, 'dockorder')
    choose(lab, 'Base', 'slim')
    choose(lab, 'Start command', 'exec')
    lab.locator('label', has_text='Ignore .git').locator('input').check()
    lab.locator('label', has_text='Ignore .env').locator('input').check()
    arrange(lab, [
        'FROM python:3.13-slim',
        'COPY requirements.txt .',
        'COPY . .',
        'RUN pip install -r requirements.txt',
        'CMD ["python", "app.py"]',
    ])
    fill(lab, 'lab-dock-order-base', 'slim')
    fill(lab, 'lab-dock-order-ignore-path', '.env')
    pick(lab, 'lab-dock-order-start-command', 'exec')
    fill(lab, 'lab-dock-order-context-size', '9')
    text = check_lab(lab)
    check('source change reruns the install' in text, 'COPY . . before RUN pip is refused (%s)' % text[:140])
    arrange(lab, [
        'FROM python:3.13-slim',
        'RUN pip install -r requirements.txt',
        'COPY requirements.txt .',
        'COPY . .',
        'CMD ["python", "app.py"]',
    ])
    text = check_lab(lab)
    check('install runs before its file exists' in text, 'RUN pip before COPY requirements is refused (%s)' % text[:140])
    check_btn = lab.get_by_role('button', name='Check', exact=True)
    check(check_btn.get_attribute('class') == 'btn', 'Docker Check is the blue main button (%s)' % check_btn.get_attribute('class'))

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
    check('Mount: writable layer' in evidence(lab), 'the default mount is named writable layer')
    check('hidden' not in evidence(lab), 'the hidden-files sentence is absent on the writable layer')
    choose(lab, 'Mount', 'bind')
    check('hidden' in evidence(lab), 'the hidden-files sentence appears for a bind mount')
    choose(lab, 'Mount', 'layer')
    before = evidence(lab)
    choose(lab, 'Mount', 'volume')
    press(lab, 'Store a row')
    changed(lab, before, lambda: press(lab, 'Remove the container'), 'removing a container with a named volume')
    check('named volume still has the row' in evidence(lab), 'the named volume keeps the row')
    choose(lab, 'Mount', 'bind')
    lab.locator('label', has_text='Mac host and a database').locator('input').check()
    check('Linux virtual machine' in evidence(lab), 'the Mac bind note is on screen')
    choose(lab, 'Mount', 'volume')
    pick(lab, 'lab-dock-volume-store-that-survives', 'volume')
    pick(lab, 'lab-dock-volume-database-on-a-mac', 'volume')
    text = check_lab(lab)
    check('named volume kept the row' in text, 'volume right answers pass (%s)' % text[:100])
    pick(lab, 'lab-dock-volume-store-that-survives', 'layer')
    text = check_lab(lab)
    check('writable layer went with the container' in text, 'the writable layer has its own message')
    pick(lab, 'lab-dock-volume-store-that-survives', 'tmpfs')
    text = check_lab(lab)
    check('tmpfs mount lives in memory' in text, 'naming tmpfs as the surviving store has its own message')
    pick(lab, 'lab-dock-volume-store-that-survives', 'volume')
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
    pick(lab, 'lab-dock-compose-depends-on', 'healthy')
    pick(lab, 'lab-dock-compose-secret', 'secret')
    pick(lab, 'lab-dock-compose-what-down-does', 'keeps')
    text = check_lab(lab)
    check('down keeps the volume' in text, 'compose right answers pass (%s)' % text[:100])
    pick(lab, 'lab-dock-compose-depends-on', 'short')
    text = check_lab(lab)
    check('started before the database was healthy' in text, 'short depends_on has its own message')
    pick(lab, 'lab-dock-compose-depends-on', 'healthy')
    pick(lab, 'lab-dock-compose-secret', 'environment')
    text = check_lab(lab)
    check('container environment' in text, 'a password in the environment has its own message')
    pick(lab, 'lab-dock-compose-secret', 'secret')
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
    check(choices == 15, 'docker labs have 15 choice questions (%d)' % choices)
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
        'lab-dock-order-start-command': ('exec', 1),
        'lab-dock-volume-store-that-survives': ('volume', 0),
        'lab-dock-compose-depends-on': ('healthy', 2),
        'lab-dock-compose-secret': ('secret', 1),
    }
    positions = set()
    for field_id, (value, pos) in expect_pos.items():
        sel = page.locator('#' + field_id)
        values = [o.get_attribute('value') for o in sel.locator('option').all() if o.get_attribute('value')]
        texts = [o.inner_text() for o in sel.locator('option').all() if o.get_attribute('value')]
        check(values[pos] == value, '%s keeps the right option at position %d' % (field_id, pos))
        positions.add(pos)
        right = texts[pos]
        check(any(len(t) > len(right) for t in texts),
              '%s right option is not the longest (%s)' % (field_id, right))
    check(positions == {0, 1, 2}, 'correct options use more than the first position')
    check(page.locator('text=Move the cards').count() == 0, 'docker does not tell the reader to move cards that are not controls')
    check('Function(' not in open(__file__.replace('test/wave1.py', 'src/ws-docker.js'), encoding='utf-8').read(),
          'docker labs are not built with Function()')


def wave_lab(page, widget):
    lab = mount(page, widget)
    check(lab.count() == 1, widget + ' is on the page')
    return lab


def refused(lab, needle, what):
    text = check_lab(lab)
    check(needle in text, what + ' (%s)' % text[:160])
    return text


def other_labs(page):
    page.goto(BASE + 'cloud')
    page.wait_for_timeout(700)

    lab = wave_lab(page, 'cloudpatch')
    refused(lab, 'Mark who patches', 'cloud patch refuses Check before the models are marked')
    for model in ('IaaS', 'PaaS', 'SaaS'):
        choose(lab, 'Model', {'IaaS': 'iaas', 'PaaS': 'paas', 'SaaS': 'saas'}[model])
        choose(lab, 'Who patches the OS', 'provider' if model != 'IaaS' else 'you')
        press(lab, 'Mark this model')
    pick(lab, 'lab-cloud-patch-iaas', 'you')
    pick(lab, 'lab-cloud-patch-paas', 'provider')
    pick(lab, 'lab-cloud-patch-saas', 'provider')
    text = check_lab(lab)
    check('provider' in text and 'IaaS leaves' in text, 'cloud patch right answers pass (%s)' % text[:120])
    pick(lab, 'lab-cloud-patch-iaas', 'provider')
    refused(lab, 'IaaS box is wrong', 'cloud patch refuses provider for IaaS')
    pick(lab, 'lab-cloud-patch-iaas', 'you')
    pick(lab, 'lab-cloud-patch-saas', 'you')
    refused(lab, 'SaaS box is wrong', 'cloud patch refuses you for SaaS')

    lab = wave_lab(page, 'cloudaddr')
    fill(lab, 'lab-cloud-addresses-usable', '4091')
    refused(lab, 'Read the reserved list', 'cloud addresses refuses Check before both providers are read')
    choose(lab, 'Provider', 'google')
    choose(lab, 'Provider', 'aws')
    fill(lab, 'lab-cloud-addresses-usable', '4096')
    refused(lab, '4,096 is the size', 'cloud addresses refuses 4096')
    fill(lab, 'lab-cloud-addresses-usable', '4092')
    refused(lab, 'reserve five', 'cloud addresses refuses 4092 for AWS')
    fill(lab, 'lab-cloud-addresses-usable', '4091')
    text = check_lab(lab)
    check('4091' in text, 'cloud addresses accepts 4091 for AWS (%s)' % text[:100])
    choose(lab, 'Provider', 'google')
    fill(lab, 'lab-cloud-addresses-usable', '4091')
    refused(lab, 'reserves four', 'cloud addresses refuses 4091 for Google Cloud')

    lab = wave_lab(page, 'clouddeny')
    refused(lab, 'Try Add deny', 'cloud deny refuses Check before Add deny')
    for control in ('aws', 'azure', 'google'):
        choose(lab, 'Control', control)
        press(lab, 'Add deny')
    pick(lab, 'lab-cloud-deny-aws', 'refused')
    pick(lab, 'lab-cloud-deny-azure', 'accepted')
    pick(lab, 'lab-cloud-deny-google', 'accepted')
    pick(lab, 'lab-cloud-deny-stateful', 'yes')
    text = check_lab(lab)
    check('refused the deny' in text, 'cloud deny right answers pass (%s)' % text[:100])
    pick(lab, 'lab-cloud-deny-aws', 'accepted')
    refused(lab, 'AWS security-group card', 'cloud deny refuses an AWS deny')
    pick(lab, 'lab-cloud-deny-aws', 'refused')
    pick(lab, 'lab-cloud-deny-azure', 'refused')
    refused(lab, 'Azure card', 'cloud deny refuses saying Azure cannot deny')

    lab = wave_lab(page, 'cloudzone')
    refused(lab, 'Fail zone A', 'cloud zone refuses Check before a zone fails')
    press(lab, 'Fail zone A')
    choose(lab, 'Placement', 'split')
    press(lab, 'Fail zone A')
    pick(lab, 'lab-cloud-zone-same-zone', 'no')
    pick(lab, 'lab-cloud-zone-split-zone', 'yes')
    text = check_lab(lab)
    check('disappear together' in text, 'cloud zone right answers pass (%s)' % text[:100])
    pick(lab, 'lab-cloud-zone-same-zone', 'yes')
    refused(lab, 'copies left after the failure', 'cloud zone refuses calling one zone redundant')
    pick(lab, 'lab-cloud-zone-same-zone', 'no')
    pick(lab, 'lab-cloud-zone-split-zone', 'no')
    refused(lab, 'copies left after the failure', 'cloud zone refuses saying the split placement dies')

    lab = wave_lab(page, 'cloudrecover')
    refused(lab, 'every mark', 'cloud recovery refuses Check before the timeline is read')
    for _ in range(3):
        press(lab, 'Next mark')
    fill(lab, 'lab-cloud-recovery-last-backup', '60')
    fill(lab, 'lab-cloud-recovery-recovery-point', '35')
    fill(lab, 'lab-cloud-recovery-recovery-time', '40')
    text = check_lab(lab)
    check('35 minutes' in text, 'cloud recovery right answers pass (%s)' % text[:100])
    fill(lab, 'lab-cloud-recovery-recovery-point', '95')
    refused(lab, 'failure minute is not the amount of data lost', 'cloud recovery refuses 95 as the gap')
    fill(lab, 'lab-cloud-recovery-recovery-point', '40')
    fill(lab, 'lab-cloud-recovery-recovery-time', '35')
    refused(lab, 'swapped', 'cloud recovery refuses swapped objectives')

    lab = wave_lab(page, 'cloudscale')
    fill(lab, 'lab-cloud-scale-copies', '2')
    refused(lab, 'below the line and above', 'cloud scale refuses Check before both loads')
    choose(lab, 'Load', 'above')
    choose(lab, 'Load', 'below')
    fill(lab, 'lab-cloud-scale-copies', '2')
    text = check_lab(lab)
    check('keeps 2' in text, 'cloud scale right answer below the line (%s)' % text[:100])
    fill(lab, 'lab-cloud-scale-copies', '5')
    refused(lab, 'maximum is 4', 'cloud scale refuses a count above 4')
    fill(lab, 'lab-cloud-scale-copies', '1')
    refused(lab, 'Set the load, then read the count', 'cloud scale refuses a count of 1')

    lab = wave_lab(page, 'cloudmatch')
    refused(lab, 'both ideas', 'cloud match refuses Check before both ideas')
    choose(lab, 'Idea', 'zone')
    choose(lab, 'Idea', 'object')
    fill(lab, 'lab-cloud-match-aws', 'S3')
    fill(lab, 'lab-cloud-match-azure', 'Blob Storage')
    fill(lab, 'lab-cloud-match-google', 'Cloud Storage')
    text = check_lab(lab)
    check('match the row' in text, 'cloud match right object names pass (%s)' % text[:100])
    fill(lab, 'lab-cloud-match-aws', 'Cloud Storage')
    refused(lab, 'Google Cloud name', 'cloud match refuses Cloud Storage as the AWS name')
    fill(lab, 'lab-cloud-match-aws', 'S3')
    fill(lab, 'lab-cloud-match-google', 'GCS')
    text = check_lab(lab)
    check('Google’s own name is Cloud Storage' in text, 'cloud match accepts GCS (%s)' % text[:140])
    fill(lab, 'lab-cloud-match-google', 'Google Cloud Storage')
    text = check_lab(lab)
    check('Google’s own name is Cloud Storage' in text, 'cloud match accepts Google Cloud Storage (%s)' % text[:140])
    fill(lab, 'lab-cloud-match-google', 'Cloud Storage')
    fill(lab, 'lab-cloud-match-aws', 'S3')
    fill(lab, 'lab-cloud-match-azure', 'S3')
    fill(lab, 'lab-cloud-match-google', 'S3')
    refused(lab, 'do not match', 'cloud match refuses one name in all three boxes')

    lab = wave_lab(page, 'clouddesign')
    refused(lab, 'Fail one zone', 'cloud designs refuses Check before a zone fails')
    press(lab, 'Fail one zone')
    choose(lab, 'Design', 'd')
    press(lab, 'Fail one zone')
    pick(lab, 'lab-cloud-designs-still-serves', 'd')
    pick(lab, 'lab-cloud-designs-gives-up', 'copy')
    text = check_lab(lab)
    check('Design D still serves' in text, 'cloud designs right answers pass (%s)' % text[:120])
    pick(lab, 'lab-cloud-designs-still-serves', 'c')
    refused(lab, 'whether a copy remains', 'cloud designs refuses the cheaper design')
    pick(lab, 'lab-cloud-designs-still-serves', 'neither')
    refused(lab, 'zone that did not fail', 'cloud designs refuses neither')

    page.goto(BASE + 'hdmi')
    page.wait_for_timeout(700)

    lab = wave_lab(page, 'hdmilimit')
    refused(lab, 'Convert the television clock', 'hdmi limit refuses Check before convert')
    press(lab, 'Convert the television clock')
    pick(lab, 'lab-hdmi-limit-narrowest', 'tv')
    fill(lab, 'lab-hdmi-limit-television-rate', '9.0')
    text = check_lab(lab)
    check('narrowest limit' in text, 'hdmi limit right answers pass (%s)' % text[:100])
    pick(lab, 'lab-hdmi-limit-narrowest', 'cable')
    refused(lab, 'not the lowest limit', 'hdmi limit refuses the cable as narrowest')
    pick(lab, 'lab-hdmi-limit-narrowest', 'both')
    refused(lab, 'lower of the two', 'hdmi limit refuses both as the narrowest')
    pick(lab, 'lab-hdmi-limit-narrowest', 'tv')
    fill(lab, 'lab-hdmi-limit-television-rate', '11.944')
    refused(lab, 'visible pixels only', 'hdmi limit refuses the payload as the television rate')

    lab = wave_lab(page, 'hdmipanel')
    refused(lab, 'both panel cards', 'hdmi panel refuses Check before both cards')
    press(lab, 'Turn the pixel black')
    choose(lab, 'Panel', 'oled')
    pick(lab, 'lab-hdmi-panel-lcd-black', 'backlight')
    pick(lab, 'lab-hdmi-panel-oled-black', 'off')
    pick(lab, 'lab-hdmi-panel-led-name', 'lcd')
    text = check_lab(lab)
    check('OLED black pixel' in text, 'hdmi panel right answers pass (%s)' % text[:100])
    pick(lab, 'lab-hdmi-panel-led-name', 'oled')
    refused(lab, 'shop name', 'hdmi panel refuses LED as emissive')
    pick(lab, 'lab-hdmi-panel-led-name', 'lcd')
    pick(lab, 'lab-hdmi-panel-lcd-black', 'own')
    refused(lab, 'LCD pixel makes the light', 'hdmi panel refuses an LCD that makes its own light')

    lab = wave_lab(page, 'hdmichroma')
    refused(lab, 'both chroma cards', 'hdmi chroma refuses Check before both cards')
    choose(lab, 'Chroma', '420')
    fill(lab, 'lab-hdmi-chroma-clock-420', '297')
    fill(lab, 'lab-hdmi-chroma-rate-420', '8.91')
    text = check_lab(lab)
    check('297 MHz' in text, 'hdmi chroma right answers pass (%s)' % text[:100])
    fill(lab, 'lab-hdmi-chroma-clock-420', '594')
    refused(lab, 'full-sample clock', 'hdmi chroma refuses 594 for 4:2:0')
    fill(lab, 'lab-hdmi-chroma-clock-420', '297')

    lab = wave_lab(page, 'hdmirate')
    refused(lab, '60 Hz and at 30 Hz', 'hdmi rate refuses Check before both refresh rates')
    choose(lab, 'Refresh', '30')
    fill(lab, 'lab-hdmi-rate-clock-60', '594000000')
    fill(lab, 'lab-hdmi-rate-rate-60', '17.82')
    fill(lab, 'lab-hdmi-rate-rate-30', '8.91')
    text = check_lab(lab)
    check('17.82' in text, 'hdmi rate right answers pass (%s)' % text[:100])
    fill(lab, 'lab-hdmi-rate-rate-60', '11.944')
    refused(lab, 'TMDS rate', 'hdmi rate refuses the payload')
    fill(lab, 'lab-hdmi-rate-rate-60', '17.82')
    fill(lab, 'lab-hdmi-rate-clock-60', '497664000')
    refused(lab, 'visible frame', 'hdmi rate refuses the visible-size clock')

    lab = wave_lab(page, 'hdmicable')
    refused(lab, 'fits the mode and a cable that refuses', 'hdmi cable refuses Check before a fitting and a refusal')
    choose(lab, 'Mode', '4k60')
    choose(lab, 'Cable', 'premium')
    fill(lab, 'lab-hdmi-cable-cable-4k60', 'Premium High Speed')
    pick(lab, 'lab-hdmi-cable-version', 'no')
    pick(lab, 'lab-hdmi-cable-frl-label', 'frl')
    text = check_lab(lab)
    check('Premium High Speed' in text, 'hdmi cable right answers pass (%s)' % text[:100])
    fill(lab, 'lab-hdmi-cable-cable-4k60', 'High Speed')
    refused(lab, 'stops at 10.2', 'hdmi cable refuses High Speed for 4K60')
    fill(lab, 'lab-hdmi-cable-cable-4k60', 'Premium High Speed')
    pick(lab, 'lab-hdmi-cable-version', 'yes')
    refused(lab, 'does not promise every feature', 'hdmi cable refuses HDMI 2.1 as a 4K120 promise')

    lab = wave_lab(page, 'hdmiedid')
    refused(lab, 'Open the dump', 'hdmi edid refuses Check before the dump is open')
    press(lab, 'Open the dump')
    pick(lab, 'lab-hdmi-edid-zero-remainder', 'sum')
    fill(lab, 'lab-hdmi-edid-base-checksum', '0x36')
    fill(lab, 'lab-hdmi-edid-extension-checksum', '0x77')
    fill(lab, 'lab-hdmi-edid-preferred', '3840x2160 at 30 Hz')
    text = check_lab(lab)
    check('0x36' in text, 'hdmi edid right answers pass (%s)' % text[:120])
    pick(lab, 'lab-hdmi-edid-zero-remainder', 'omit')
    refused(lab, 'including the checksum byte', 'hdmi edid refuses a sum that leaves the checksum out')
    pick(lab, 'lab-hdmi-edid-zero-remainder', 'mode')
    refused(lab, 'does not list a mode', 'hdmi edid refuses a zero remainder as 4K120')

    lab = wave_lab(page, 'hdmirange')
    refused(lab, 'Read the video lists', 'hdmi range refuses Check before the lists')
    press(lab, 'Read the video lists')
    pick(lab, 'lab-hdmi-range-means-4k120', 'no')
    text = check_lab(lab)
    check('not a mode list' in text, 'hdmi range right answer passes (%s)' % text[:100])
    pick(lab, 'lab-hdmi-range-means-4k120', 'yes')
    refused(lab, 'list of modes', 'hdmi range refuses 120 Hz as 4K120')
    pick(lab, 'lab-hdmi-range-means-4k120', 'hdr')
    refused(lab, 'HDR block', 'hdmi range refuses HDR as 4K120')

    lab = wave_lab(page, 'hdmireturn')
    refused(lab, 'both return modes', 'hdmi return refuses Check before the controls')
    press(lab, 'Send the picture')
    choose(lab, 'Return audio', 'arc')
    choose(lab, 'Return audio', 'earc')
    pick(lab, 'lab-hdmi-return-cec', 'optional')
    pick(lab, 'lab-hdmi-return-earc-cable', 'ultra')
    pick(lab, 'lab-hdmi-return-arc-earc', 'no')
    text = check_lab(lab)
    check('CEC is optional' in text, 'hdmi return right answers pass (%s)' % text[:100])
    pick(lab, 'lab-hdmi-return-earc-cable', 'any')
    refused(lab, 'which cables the chapter certifies', 'hdmi return refuses any cable for eARC')
    pick(lab, 'lab-hdmi-return-earc-cable', 'ultra')
    pick(lab, 'lab-hdmi-return-cec', 'required')
    refused(lab, 'treats CEC as required', 'hdmi return refuses CEC as required')

    lab = wave_lab(page, 'hdmifrl')
    refused(lab, '8 bits and at 10 bits', 'hdmi frl refuses Check before both bit depths')
    choose(lab, 'Bits', '10')
    fill(lab, 'lab-hdmi-frl-frl-8', '32.076')
    fill(lab, 'lab-hdmi-frl-frl-10', '40.095')
    pick(lab, 'lab-hdmi-frl-fit', 'no')
    text = check_lab(lab)
    check('32.076' in text, 'hdmi frl right answers pass (%s)' % text[:100])
    pick(lab, 'lab-hdmi-frl-fit', 'under')
    refused(lab, 'proof of a fit', 'hdmi frl refuses 40.095 as proof of a fit')
    pick(lab, 'lab-hdmi-frl-fit', 'tmds')
    refused(lab, 'TMDS rate', 'hdmi frl refuses a TMDS fit')

    lab = wave_lab(page, 'hdmisettings')
    refused(lab, 'Open the notes', 'hdmi settings refuses Check before the notes')
    press(lab, 'Open the notes')
    pick(lab, 'lab-hdmi-settings-input-signal-plus', 'setting')
    pick(lab, 'lab-hdmi-settings-missing-mode', 'setting')
    pick(lab, 'lab-hdmi-settings-dumps', 'no')
    text = check_lab(lab)
    check('input setting' in text, 'hdmi settings right answers pass (%s)' % text[:100])
    pick(lab, 'lab-hdmi-settings-input-signal-plus', 'cable')
    refused(lab, 'does not name the cable', 'hdmi settings refuses Input Signal Plus as a cable rating')
    pick(lab, 'lab-hdmi-settings-input-signal-plus', 'setting')
    pick(lab, 'lab-hdmi-settings-missing-mode', 'panel')
    refused(lab, 'before you name the panel', 'hdmi settings refuses the panel type')

    page.goto(BASE + 'devtools')
    page.wait_for_timeout(700)

    lab = wave_lab(page, 'devconsoles')
    refused(lab, 'i = 4', 'devtools consoles refuses Check before the loop step')
    for _ in range(4):
        press(lab, 'Step the loop')
    pick(lab, 'lab-devtools-consoles-cause', 'loop')
    pick(lab, 'lab-devtools-consoles-change', 'bound')
    text = check_lab(lab)
    check('past the last device' in text, 'devtools consoles right answers pass (%s)' % text[:100])
    pick(lab, 'lab-devtools-consoles-cause', 'summary')
    refused(lab, 'loop bound', 'devtools consoles refuses render never runs')
    pick(lab, 'lab-devtools-consoles-cause', 'line')
    refused(lab, 'loop bound is the cause', 'devtools consoles refuses the error line as the cause')

    lab = wave_lab(page, 'devcors')
    refused(lab, 'response headers', 'devtools cors refuses Check before the headers')
    press(lab, 'Show the response headers')
    pick(lab, 'lab-devtools-cors-why', 'hidden')
    pick(lab, 'lab-devtools-cors-must-send', 'header')
    text = check_lab(lab)
    check('hid the body' in text, 'devtools cors right answers pass (%s)' % text[:100])
    pick(lab, 'lab-devtools-cors-why', 'silent')
    refused(lab, 'shows 200', 'devtools cors refuses saying the server did not answer')
    pick(lab, 'lab-devtools-cors-why', 'read')
    refused(lab, 'not permission', 'devtools cors refuses 200 as permission')

    lab = wave_lab(page, 'devedit')
    refused(lab, 'Edit the heading', 'devtools edit refuses Check before edit and reload')
    press(lab, 'Edit the heading')
    press(lab, 'Reload')
    fill(lab, 'lab-devtools-edit-before-reload', 'Lab router')
    fill(lab, 'lab-devtools-edit-after-reload', 'Router status')
    text = check_lab(lab)
    check('gone after' in text, 'devtools edit right answers pass (%s)' % text[:100])
    fill(lab, 'lab-devtools-edit-after-reload', 'Lab router')
    refused(lab, 'original heading', 'devtools edit refuses an edit that survives reload')
    fill(lab, 'lab-devtools-edit-after-reload', 'Router status')
    fill(lab, 'lab-devtools-edit-before-reload', 'Router status')
    refused(lab, 'still shows the edit', 'devtools edit refuses the original heading before reload')

    lab = wave_lab(page, 'devsummary')
    refused(lab, 'fixed loop', 'devtools summary refuses Check before the steps')
    for _ in range(4):
        press(lab, 'Step i')
    press(lab, 'Run i < list.length')
    fill(lab, 'lab-devtools-summary-length', '4')
    pick(lab, 'lab-devtools-summary-item', 'undefined')
    fill(lab, 'lab-devtools-summary-summary', '3 of 4 online')
    text = check_lab(lab)
    check('3 of 4 online' in text, 'devtools summary right answers pass (%s)' % text[:100])
    fill(lab, 'lab-devtools-summary-length', '3')
    refused(lab, 'Count the devices', 'devtools summary refuses length 3')
    fill(lab, 'lab-devtools-summary-length', '4')
    pick(lab, 'lab-devtools-summary-item', 'printer')
    refused(lab, 'no item 4', 'devtools summary refuses printer as list[4]')
    pick(lab, 'lab-devtools-summary-item', 'undefined')
    fill(lab, 'lab-devtools-summary-summary', '3 of 4')
    refused(lab, 'summary box is short', 'devtools summary refuses the short summary')

    lab = wave_lab(page, 'devcache')
    refused(lab, 'first load and the reload', 'devtools cache refuses Check before both rows')
    press(lab, 'First load')
    press(lab, 'Reload')
    pick(lab, 'lab-devtools-cache-second-response', 'reval')
    pick(lab, 'lab-devtools-cache-did-it-fail', 'no')
    text = check_lab(lab)
    check('revalidation' in text, 'devtools cache right answers pass (%s)' % text[:100])
    pick(lab, 'lab-devtools-cache-second-response', 'fail')
    refused(lab, 'not a failed download', 'devtools cache refuses 304 as a failed download')
    pick(lab, 'lab-devtools-cache-second-response', 'again')
    refused(lab, 'no body', 'devtools cache refuses a full second download')

    lab = wave_lab(page, 'devhar')
    refused(lab, 'sanitised note', 'devtools har refuses Check before the note')
    press(lab, 'Open the sanitised note')
    pick(lab, 'lab-devtools-har-what-next', 'check')
    pick(lab, 'lab-devtools-har-why-not-enough', 'secrets')
    text = check_lab(lab)
    check('Do not publish' in text, 'devtools har right answers pass (%s)' % text[:100])
    pick(lab, 'lab-devtools-har-what-next', 'publish')
    refused(lab, 'not safe to publish', 'devtools har refuses publishing a sanitised HAR')
    pick(lab, 'lab-devtools-har-what-next', 'copy')
    refused(lab, 'safe to share', 'devtools har refuses copying the header names')

    lab = wave_lab(page, 'devcookie')
    refused(lab, 'cookie list', 'devtools cookie refuses Check before both views')
    press(lab, 'Show document.cookie')
    press(lab, 'Show the cookie list')
    fill(lab, 'lab-devtools-cookie-document-cookie', 'lab=ok')
    fill(lab, 'lab-devtools-cookie-cookie-list', 'both')
    pick(lab, 'lab-devtools-cookie-missing', 'yes')
    text = check_lab(lab)
    check('HttpOnly' in text, 'devtools cookie right answers pass (%s)' % text[:100])
    fill(lab, 'lab-devtools-cookie-document-cookie', 'both')
    refused(lab, 'scripts can read', 'devtools cookie refuses HttpOnly in document.cookie')
    fill(lab, 'lab-devtools-cookie-document-cookie', 'lab=ok')
    pick(lab, 'lab-devtools-cookie-missing', 'no')
    refused(lab, 'can still be stored', 'devtools cookie refuses treating a missing cookie as absent')
    pick(lab, 'lab-devtools-cookie-missing', 'yes')
    fill(lab, 'lab-devtools-cookie-cookie-list', 'session=hidden')
    refused(lab, 'names only the HttpOnly cookie', 'devtools cookie refuses a list that drops lab=ok')
    fill(lab, 'lab-devtools-cookie-cookie-list', 'lab=ok\nsession=hidden HttpOnly')
    text = check_lab(lab)
    check('HttpOnly' in text, 'devtools cookie accepts the full cookie list (%s)' % text[:100])

    lab = wave_lab(page, 'devstores')
    refused(lab, 'IndexedDB and the cache', 'devtools stores refuses Check before both stores')
    press(lab, 'Open IndexedDB')
    press(lab, 'Open the cache')
    pick(lab, 'lab-devtools-stores-where-pi', 'idb')
    pick(lab, 'lab-devtools-stores-what-next', 'unreg')
    text = check_lab(lab)
    check('IndexedDB' in text, 'devtools stores right answers pass (%s)' % text[:100])
    pick(lab, 'lab-devtools-stores-where-pi', 'local')
    refused(lab, 'not Local Storage', 'devtools stores refuses Local Storage')
    pick(lab, 'lab-devtools-stores-where-pi', 'cache')
    refused(lab, 'cached-app', 'devtools stores refuses the cache as the home of pi')

    lab = wave_lab(page, 'devlong')
    refused(lab, 'Run the observer', 'devtools long task refuses Check before the observer')
    press(lab, 'Run the observer')
    fill(lab, 'lab-devtools-longtask-duration', '30')
    pick(lab, 'lab-devtools-longtask-safari-line', 'notproof')
    text = check_lab(lab)
    check('30 ms' in text, 'devtools long task right answers pass (%s)' % text[:100])
    fill(lab, 'lab-devtools-longtask-duration', '50')
    refused(lab, 'long-task line', 'devtools long task refuses 50 as the overage')
    fill(lab, 'lab-devtools-longtask-duration', '80')
    refused(lab, 'observer duration', 'devtools long task refuses 80 as the overage')
    fill(lab, 'lab-devtools-longtask-duration', '30')
    pick(lab, 'lab-devtools-longtask-safari-line', 'proof')
    refused(lab, 'missing observer report', 'devtools long task refuses the Safari line as proof')
    pick(lab, 'lab-devtools-longtask-safari-line', 'short')
    refused(lab, 'task as short', 'devtools long task refuses 80 as under 50')


BANNED = [
    'The April 2023 date is not taught here',
    'This chapter keeps the object, the key and the slash sentence',
    'That is the only DisplayPort sentence here',
    'This chapter stops there',
    'until they are sent',
    'Do not claim a Safari line that was not sent',
    'the Safari 26.6.2 brief recording',
]
PROJECTS = ('dock-project', 'cloud-pr-lose-a-zone', 'devtools-project', 'hdmi-project')


def chapter_text(chapter):
    parts = []

    def walk(blocks):
        for block in blocks or []:
            if isinstance(block, dict):
                if isinstance(block.get('text'), str):
                    parts.append(block['text'])
                if isinstance(block.get('code'), str):
                    parts.append(block['code'])
                walk(block.get('blocks'))
                for item in block.get('items') or []:
                    if isinstance(item, str):
                        parts.append(item)
    walk(chapter.get('blocks'))
    return '\n'.join(parts)


def projects_and_phrases(page):
    page.goto(BASE + 'hdmi')
    page.wait_for_timeout(400)
    book = page.evaluate('() => window.__BOOK.chapters')
    by_id = {chapter['id']: chapter for chapter in book}
    found = {}

    def walk(blocks):
        for block in blocks or []:
            if block.get('t') == 'project':
                found[block['id']] = block
            walk(block.get('blocks'))
    for chapter_id in ('docker', 'cloud', 'devtools', 'hdmi'):
        chapter = by_id[chapter_id]
        walk(chapter.get('blocks'))
        text = chapter_text(chapter)
        for phrase in BANNED:
            check(phrase not in text, chapter_id + ' does not contain: ' + phrase)
        if chapter_id == 'devtools':
            safari_https = 'The HTTPS cases remain NOT RUN because Safari rejected the test certificate.'
            check(safari_https in text, 'devtools identifies the untested Safari HTTPS cases')
            check('NOT RUN' not in text.replace(safari_https, '', 1), 'devtools has no other NOT RUN entries')
    for project_id in PROJECTS:
        project = found.get(project_id)
        steps = [block for block in (project or {}).get('blocks') or [] if block.get('t') == 'h' and block.get('level') == 3]
        check(project is not None and len(steps) >= 3, project_id + ' has at least 3 steps (%d)' % len(steps))


def hidden_answers(page):
    page.goto(BASE + 'hdmi')
    page.wait_for_timeout(500)
    lab = wave_lab(page, 'hdmilimit')
    press(lab, 'Convert the television clock')
    shown = evidence(lab)
    check('9.0' not in shown and '17.82' not in shown, 'hdmi limit shows inputs only (%s)' % shown[:120])
    lab = wave_lab(page, 'hdmichroma')
    choose(lab, 'Chroma', '420')
    shown = evidence(lab)
    check('297' not in shown and '8.91' not in shown and 'lists VIC 97' not in shown and 'does not name VIC 97' not in shown, 'hdmi chroma shows inputs only (%s)' % shown[:120])
    lab = wave_lab(page, 'hdmirate')
    shown = evidence(lab)
    check('594000000' not in shown and '17.82' not in shown, 'hdmi rate shows inputs only (%s)' % shown[:120])
    lab = wave_lab(page, 'hdmifrl')
    shown = evidence(lab)
    check('32.076' not in shown and '40.095' not in shown, 'hdmi frl shows inputs only (%s)' % shown[:120])
    page.goto(BASE + 'cloud')
    page.wait_for_timeout(500)
    lab = wave_lab(page, 'cloudscale')
    shown = evidence(lab)
    check('Copies running' not in shown and 'stays at the desired' not in shown and 'rises to the maximum' not in shown, 'cloud scale hides the copy count (%s)' % shown[:120])
    page.goto(BASE + 'devtools')
    page.wait_for_timeout(500)
    lab = wave_lab(page, 'devlong')
    press(lab, 'Run the observer')
    shown = evidence(lab)
    check('30' not in shown, 'devtools long task hides the overage (%s)' % shown[:120])


NEW_CHOICES = {
    'hdmi': [
        ('hdmipanel', 'lab-hdmi-panel-lcd-black', 'backlight', ('own', 'off'), 1),
        ('hdmipanel', 'lab-hdmi-panel-oled-black', 'off', ('backlight', 'same'), 2),
        ('hdmipanel', 'lab-hdmi-panel-led-name', 'lcd', ('oled', 'lamps'), 0),
        ('hdmicable', 'lab-hdmi-cable-version', 'no', ('yes', 'ultra'), 1),
        ('hdmicable', 'lab-hdmi-cable-frl-label', 'frl', ('tmds', 'payload'), 0),
        ('hdmireturn', 'lab-hdmi-return-cec', 'optional', ('required', 'oled'), 2),
        ('hdmireturn', 'lab-hdmi-return-earc-cable', 'ultra', ('any', 'high'), 1),
        ('hdmireturn', 'lab-hdmi-return-arc-earc', 'no', ('yes', 'cable'), 0),
        ('hdmisettings', 'lab-hdmi-settings-input-signal-plus', 'setting', ('cable', 'panel'), 0),
        ('hdmisettings', 'lab-hdmi-settings-dumps', 'no', ('yes', 'plus'), 1),
    ],
    'cloud': [
        ('cloudpatch', 'lab-cloud-patch-iaas', 'you', ('provider', 'nobody'), 1),
        ('cloudpatch', 'lab-cloud-patch-paas', 'provider', ('you', 'nobody'), 0),
        ('cloudpatch', 'lab-cloud-patch-saas', 'provider', ('you', 'nobody'), 2),
        ('clouddeny', 'lab-cloud-deny-aws', 'refused', ('accepted', 'stateless'), 1),
        ('clouddeny', 'lab-cloud-deny-azure', 'accepted', ('refused', 'stateless'), 0),
        ('clouddeny', 'lab-cloud-deny-google', 'accepted', ('refused', 'stateless'), 2),
        ('clouddeny', 'lab-cloud-deny-stateful', 'yes', ('no', 'mixed'), 1),
        ('cloudzone', 'lab-cloud-zone-same-zone', 'no', ('yes', 'both'), 0),
        ('cloudzone', 'lab-cloud-zone-split-zone', 'yes', ('no', 'same'), 2),
    ],
    'devtools': [
        ('devsummary', 'lab-devtools-summary-item', 'undefined', ('printer', 'device'), 1),
        ('devcookie', 'lab-devtools-cookie-missing', 'yes', ('no', 'script'), 2),
    ],
    'docker': [
        ('dockorder', 'lab-dock-order-start-command', 'exec', ('shell', 'cmd'), 1),
        ('dockvolume', 'lab-dock-volume-store-that-survives', 'volume', ('layer', 'tmpfs'), 0),
        ('dockcompose', 'lab-dock-compose-depends-on', 'healthy', ('short', 'started'), 2),
        ('dockcompose', 'lab-dock-compose-secret', 'secret', ('environment', 'image'), 1),
    ],
}


def option_values(page, field_id):
    sel = page.locator('#' + field_id)
    return [o.get_attribute('value') for o in sel.locator('option').all() if o.get_attribute('value')]


def choice_and_round_tests(page):
    positions = set()
    for chapter, rows in NEW_CHOICES.items():
        page.goto(BASE + chapter)
        page.wait_for_timeout(500)
        for widget, field_id, right, wrongs, pos in rows:
            values = option_values(page, field_id)
            check(len(values) >= 3, field_id + ' has a right option and at least two wrong options (%s)' % values)
            check(right in values and all(w in values for w in wrongs), field_id + ' keeps the listed options')
            check(values[pos] == right, '%s keeps the right option at position %d' % (field_id, pos))
            positions.add(pos)
            wrong_seen = [v for v in values if v != right]
            check(len(wrong_seen) >= 2, field_id + ' offers at least two wrong options')
    check(positions == {0, 1, 2}, 'new choice answers use more than one position')

    page.goto(BASE + 'hdmi')
    page.wait_for_timeout(500)
    lab = wave_lab(page, 'hdmirate')
    choose(lab, 'Refresh', '60')
    choose(lab, 'Refresh', '30')
    fill(lab, 'lab-hdmi-rate-clock-60', '594000000')
    fill(lab, 'lab-hdmi-rate-rate-60', '17.8')
    fill(lab, 'lab-hdmi-rate-rate-30', '8.9')
    text = check_lab(lab)
    check('17.82' in text, 'hdmi rate accepts 17.8 and 8.9 (%s)' % text[:120])
    fill(lab, 'lab-hdmi-rate-rate-60', '17.7')
    refused(lab, 'TMDS rate', 'hdmi rate refuses 17.7')

    lab = wave_lab(page, 'hdmifrl')
    choose(lab, 'Bits', '8')
    choose(lab, 'Bits', '10')
    fill(lab, 'lab-hdmi-frl-frl-8', '32.08')
    fill(lab, 'lab-hdmi-frl-frl-10', '40.1')
    pick(lab, 'lab-hdmi-frl-fit', 'no')
    text = check_lab(lab)
    check('32.076' in text, 'hdmi frl accepts 32.08 and 40.1 (%s)' % text[:120])
    fill(lab, 'lab-hdmi-frl-frl-8', '32.0')
    refused(lab, 'FRL figure', 'hdmi frl refuses 32.0')

    book = page.evaluate('() => window.__BOOK.chapters')
    hdmi = next(chapter for chapter in book if chapter['id'] == 'hdmi')
    order = []

    def walk(blocks):
        for block in blocks or []:
            order.append(block)
            walk(block.get('blocks'))
    walk(hdmi.get('blocks'))

    def index_of(pred):
        for i, block in enumerate(order):
            if pred(block):
                return i
        return -1

    rate_lab = index_of(lambda b: b.get('t') == 'widget' and (b.get('args') or {}).get('id') == 'lab-hdmi-rate')
    rate_run = index_of(lambda b: b.get('t') == 'code' and '594000000' in (b.get('out') or ''))
    chroma_lab = index_of(lambda b: b.get('t') == 'widget' and (b.get('args') or {}).get('id') == 'lab-hdmi-chroma')
    chroma_run = index_of(lambda b: b.get('t') == 'code' and (b.get('out') or '').startswith('297'))
    frl_lab = index_of(lambda b: b.get('t') == 'widget' and (b.get('args') or {}).get('id') == 'lab-hdmi-frl')
    frl_run = index_of(lambda b: b.get('t') == 'code' and '32.076' in (b.get('out') or ''))
    check(0 <= rate_lab < rate_run, 'hdmi rate lab comes before the run that prints the rates')
    check(0 <= chroma_lab < chroma_run, 'hdmi chroma lab comes before the run that prints the half')
    check(0 <= frl_lab < frl_run, 'hdmi frl lab comes before the run that prints the figures')
    for lab_at, answer in ((rate_lab, '17.82'), (chroma_lab, '8.91'), (frl_lab, '32.076')):
        before = order[lab_at - 1] if lab_at > 0 else {}
        text = before.get('text') or ''
        check(answer not in text, 'hdmi lab is not preceded by its answer %s' % answer)

    page.goto(BASE + 'devtools')
    page.wait_for_timeout(500)
    label = page.locator('label[for="lab-devtools-longtask-duration"]').inner_text()
    check('over the 50 ms line' in label, 'devtools long task asks for the milliseconds over 50 (%s)' % label)
    dev = next(chapter for chapter in page.evaluate('() => window.__BOOK.chapters') if chapter['id'] == 'devtools')
    blocks = []

    def walk_dev(items):
        for block in items or []:
            blocks.append(block)
            walk_dev(block.get('blocks'))
    walk_dev(dev.get('blocks'))
    long_at = next(i for i, block in enumerate(blocks) if block.get('t') == 'widget' and (block.get('args') or {}).get('id') == 'lab-devtools-longtask')
    before = blocks[long_at - 1].get('text') or ''
    check('80' not in before and '30' not in before, 'devtools long task is not preceded by its answer')


PROJECT_CHAPTER = {
    'dock-project': 'docker',
    'cloud-pr-lose-a-zone': 'cloud',
    'devtools-project': 'devtools',
    'hdmi-project': 'hdmi',
}


def repository_copies():
    copies = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [name for name in dirnames if name not in {'.git', 'dist', 'node_modules', 'data'}]
        for name in filenames:
            path = Path(dirpath) / name
            data = path.read_bytes()
            copies.setdefault(hashlib.sha256(data).hexdigest(), []).append(data)
    return copies


def project_downloads(browser):
    copies = repository_copies()
    context = browser.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 900})
    page = context.new_page()
    for project_id, chapter in PROJECT_CHAPTER.items():
        page.goto(BASE + chapter)
        page.wait_for_timeout(500)
        book = page.evaluate('() => window.__BOOK.chapters')
        chapter_data = next(item for item in book if item['id'] == chapter)
        project = None

        def walk(blocks):
            nonlocal project
            for block in blocks or []:
                if block.get('t') == 'project' and block.get('id') == project_id:
                    project = block
                walk(block.get('blocks'))
        walk(chapter_data.get('blocks'))
        widgets = [block for block in (project or {}).get('blocks') or [] if block.get('t') == 'widget' and block.get('name') == 'wavedl']
        check(len(widgets) == 1, project_id + ' has a download widget')
        files = ((widgets[0].get('args') or {}).get('files') if widgets else None) or []
        check(len(files) > 0, project_id + ' lists files to download')
        mount = page.locator('.wmount[data-w="wavedl"]').first
        check(mount.count() == 1, chapter + ' shows the download widget')
        lines = mount.locator('p.wave-dl')
        check(lines.count() == len(files), project_id + ' prints one download line per file (%d)' % lines.count())
        for index, file in enumerate(files):
            line = lines.nth(index)
            name = file['name']
            button = line.get_by_role('button', name='Download ' + name, exact=True)
            check(button.count() == 1, project_id + ' has a download button for ' + name)
            printed = line.inner_text()
            match = re.search(r'SHA-256 ([0-9a-f]{64})', printed)
            check(match is not None and match.group(1) == file['sha'], project_id + ' prints the SHA-256 of ' + name)
            download = None
            for _attempt in range(2):
                page.wait_for_timeout(400)
                try:
                    with page.expect_download(timeout=8000) as pending:
                        button.click()
                    download = pending.value
                    break
                except Exception:
                    download = None
            check(download is not None, name + ' starts a download')
            if download is None:
                continue
            data = Path(download.path()).read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            check(digest == file['sha'] and (match is None or digest == match.group(1)),
                  name + ' download matches its printed SHA-256')
            check(data in copies.get(digest, []), name + ' download matches the repository copy')
            check(download.suggested_filename == name, name + ' keeps its download name')
    context.close()


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        return


def picker_without_api(browser):
    folder = ROOT / 'labs' / 'devtools-project'
    handler = lambda *args, **kwargs: QuietHandler(*args, directory=str(folder), **kwargs)
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = 'http://127.0.0.1:%d/' % server.server_address[1]
    context = browser.new_context()
    context.add_init_script('''
      try { delete Window.prototype.showOpenFilePicker; } catch (error) {}
      try { delete window.showOpenFilePicker; } catch (error) {}
      Object.defineProperty(window, 'showOpenFilePicker', { configurable: true, get() { return undefined; } });
    ''')
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + 'picker.html')
    check(page.evaluate('() => typeof window.showOpenFilePicker') != 'function',
          'showOpenFilePicker is removed before picker.html runs')
    page.click('#open')
    page.wait_for_timeout(400)
    check(any('showOpenFilePicker' in error and 'not a function' in error for error in errors),
          'picker.html throws when showOpenFilePicker is removed (%s)' % errors)
    errors.clear()
    page.goto(origin + 'picker-fixed.html')
    with page.expect_file_chooser(timeout=3000) as pending:
        page.click('#open')
    check(pending.value is not None, 'picker-fixed.html opens a file chooser when showOpenFilePicker is removed')
    context.close()
    server.shutdown()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1280, 'height': 900})
        right_then_wrong(page)
        other_labs(page)
        projects_and_phrases(page)
        hidden_answers(page)
        choice_and_round_tests(page)
        project_downloads(browser)
        picker_without_api(browser)
        for path in ('src/ws-cloud.js', 'src/ws-hdmi.js', 'src/ws-devtools.js', 'src/ws-docker.js'):
            check('Function(' not in open(path, encoding='utf-8').read(), path + ' is not built with Function()')
        browser.close()
    if bad:
        raise SystemExit('%d failed' % len(bad))


if __name__ == '__main__':
    main()
