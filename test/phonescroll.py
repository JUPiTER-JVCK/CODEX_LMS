#!/usr/bin/env python3
"""No chapter scrolls sideways on a phone.

Opens every chapter at 360 px and at 390 px and fails when the page is wider than the screen.
Needs dist/ served, see test/served.py.
"""
import json, os, sys
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS = [c['id'] for c in json.load(open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8'))['chapters']]
bad = []

with sync_playwright() as play:
    browser = play.chromium.launch()
    for width in (360, 390):
        context = browser.new_context(viewport={'width': width, 'height': 800}, reduced_motion='reduce')
        page = context.new_page()
        for chapter in CHAPTERS:
            page.goto(BASE + chapter)
            page.wait_for_timeout(200)
            over = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            if over > 1:
                bad.append('%s at %d px scrolls sideways by %d px' % (chapter, width, over))
                print('FAIL', bad[-1])
            else:
                print('ok  ', chapter, width)
        context.close()
    browser.close()

if bad:
    raise SystemExit('%d phone scroll checks failed' % len(bad))
print('no chapter scrolls sideways at 360 or 390 px')
