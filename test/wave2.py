#!/usr/bin/env python3
"""Wave 2 chapters: each lab shows its control result at once, and each download matches the shipped file.
Needs dist/ served, see test/served.py."""
import hashlib
import re
from pathlib import Path

from playwright.sync_api import sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]
bad = []


def check(ok, what):
    if not ok:
        bad.append(what)
        print('FAIL', what)


def mount(page, name):
    return page.locator('.wmount[data-w="%s"]' % name)


def evidence(lab):
    return lab.locator('.wave-evidence').inner_text()


def result(lab):
    return lab.locator('.wave-result').inner_text()


def choose(lab, label, value):
    lab.locator('label', has_text=label).locator('select').first.select_option(value)


def pick(lab, field_id, value):
    lab.locator('#' + field_id).select_option(value)


def press(lab, name):
    lab.get_by_role('button', name=name, exact=True).click()


def downloads(page, folder, names):
    widgets = page.locator('.wmount[data-w="wavedl"]')
    found = {}
    for index in range(widgets.count()):
        widget = widgets.nth(index)
        for name in names:
            line = widget.locator('p.wave-dl', has_text=name)
            if line.count():
                found[name] = line.first
    for name in names:
        check(name in found, 'download line for ' + name)
        if name not in found:
            continue
        data = (ROOT / 'labs' / folder / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        printed = found[name].inner_text()
        match = re.search(r'SHA-256 ([0-9a-f]{64})', printed)
        check(match is not None and match.group(1) == digest, 'printed hash matches ' + name)
        with page.expect_download() as pending:
            found[name].get_by_role('button', name='Download ' + name, exact=True).click()
        got = Path(pending.value.path()).read_bytes()
        check(got == data, 'download bytes match ' + name)
        check(pending.value.suggested_filename == name, 'download name is ' + name)


def gcp(page):
    page.goto(BASE + 'gcp')
    page.wait_for_timeout(500)
    for name in ('gcpbadgefig', 'gcprunfig'):
        check(mount(page, name).locator('.wave-fig.art').count() == 1, name + ' has the art class')
    folder = mount(page, 'gcpfolder')
    choose(folder, 'Folder', 'sales')
    check('shop-sales' in evidence(folder) and 'do not inherit' in evidence(folder), 'folder lab shows the grant at once')
    pick(folder, 'lab-gcp-folder-answer', 'yes')
    press(folder, 'Check')
    check('folder' in result(folder).lower(), 'folder lab rejects a grant on every project')
    pick(folder, 'lab-gcp-folder-answer', 'no')
    press(folder, 'Check')
    check('inherit' in result(folder).lower(), 'folder lab accepts the folder limit')

    config = mount(page, 'gcpconfig')
    press(config, 'Activate codex-notes')
    check('codex-notes-project' in evidence(config), 'config lab shows the active project at once')
    pick(config, 'lab-gcp-config-answer', 'active')
    press(config, 'Check')
    check('active configuration' in result(config), 'config lab accepts the active project')

    leftover = mount(page, 'gcpleftover')
    choose(leftover, 'Delete list', 'full')
    check('source-build' in evidence(leftover), 'leftover lab shows the build record at once')
    pick(leftover, 'lab-gcp-leftover-answer', 'build')
    press(leftover, 'Check')
    check('source-build' in result(leftover), 'leftover lab accepts the build record')
    downloads(page, 'gcp', [
        'gcp-local-service.py', 'gcp-port-service.py', 'gcp-inventory.json',
        'gcp-leftovers.py', 'gcp-project-recorded.txt',
    ])


def cloudflare(page):
    page.goto(BASE + 'cloudflare')
    page.wait_for_timeout(500)
    for name in ('cfcachefig', 'cftunnelfig'):
        check(mount(page, name).locator('.wave-fig.art').count() == 1, name + ' has the art class')
    ns = mount(page, 'cfns')
    choose(ns, 'Lookup', 'ns')
    check('hera.ns.cloudflare.com.' in evidence(ns), 'nameserver lab shows the NS answer at once')
    pick(ns, 'lab-cf-ns-answer', 'no')
    press(ns, 'Check')
    check('own zone' in result(ns), 'nameserver lab accepts the zone limit')

    rate = mount(page, 'cfrate')
    choose(rate, 'Limit', '3')
    for _ in range(4):
        press(rate, 'Send the next request')
    check('Request 4: block' in evidence(rate), 'rate lab shows the blocked request at once')
    pick(rate, 'lab-cf-rate-answer', '4')
    press(rate, 'Check')
    check('Request 4' in result(rate), 'rate lab accepts request 4')

    cache = mount(page, 'cfcache')
    choose(cache, 'Response', 'second')
    check('HIT' in evidence(cache) and 'no new line' in evidence(cache), 'cache lab shows the HIT at once')
    pick(cache, 'lab-cf-cache-answer', 'cache')
    press(cache, 'Check')
    check('cache' in result(cache).lower(), 'cache lab accepts the cache')
    downloads(page, 'cloudflare', [
        'cloudflare-worker.mjs', 'cloudflare-origin.py', 'wrangler.toml',
        'cloudflare-project-recorded.txt', 'cloudflare-stores.toml', 'cloudflare-stores.mjs',
    ])


def foundry(page):
    page.goto(BASE + 'foundry')
    page.wait_for_timeout(500)
    for name in ('foundrydeployfig', 'foundrysheetfig'):
        check(mount(page, name).locator('.wave-fig.art').count() == 1, name + ' has the art class')
    load = mount(page, 'foundryload')
    choose(load, 'State', 'down')
    check('not answered until the model is loaded' in evidence(load), 'load lab shows the downloaded state at once')
    pick(load, 'lab-foundry-load-answer', 'no')
    press(load, 'Check')
    check('Load it first' in result(load), 'load lab accepts loading first')

    score = mount(page, 'foundryscore')
    press(score, 'Mark 15 cases pass')
    check('Passes on this sheet: 15' in evidence(score), 'score lab shows the pass count at once')
    pick(score, 'lab-foundry-score-answer', 'yes')
    press(score, 'Check')
    check('15 is at least 14' in result(score), 'score lab accepts 15 against 14')

    compare = mount(page, 'foundrycompare')
    choose(compare, 'Model', 'small')
    check('Run 2: 14 (scorer print; 13 after first-eight hand check)' in evidence(compare), 'compare lab shows both scores at once')
    pick(compare, 'lab-foundry-compare-answer', 'no')
    press(compare, 'Check')
    check('Both runs' in result(compare), 'compare lab accepts that both runs must meet the mark')
    downloads(page, 'foundry', [
        'foundry-pass-mark.txt', 'foundry-cases.json', 'foundry-eval.py',
        'foundry-score.py', 'foundry-recorded-scores.txt',
    ])


def main():
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page()
        gcp(page)
        cloudflare(page)
        foundry(page)
        browser.close()
    if bad:
        raise SystemExit('%d Wave 2 checks failed' % len(bad))
    print('all Wave 2 checks passed')


if __name__ == '__main__':
    main()
