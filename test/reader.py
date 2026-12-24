"""The four reading aids of the web reader: the key terms under the last heading, "Before this chapter", "In short" and the
opening text of each part. Each is checked in both themes and on a phone.

usage: python3 test/reader.py        (needs dist/ served, see test/served.py)
"""
import json, os, sys
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def main():
    with open(os.path.join(ROOT, 'data/parts.json'), encoding='utf-8') as f:
        parts = json.load(f)
    path = os.path.join(ROOT, 'data/part_openers.json')
    openers = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            openers = json.load(f)
    words = {p: len(openers.get(p, '').split()) for p, _ in parts}
    check(all(120 <= n <= 200 for n in words.values()), 'every part has an opening text of 120 to 200 words %s' % {p: n for p, n in words.items() if not 120 <= n <= 200})
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, scheme in ((1180, 'light'), (1180, 'dark'), (390, 'light'), (390, 'dark')):
            where = ' (%d px, %s)' % (width, scheme)
            page = browser.new_page(viewport={'width': width, 'height': 850}, color_scheme=scheme)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(BASE + 'welcome')
            book = page.evaluate('() => window.__BOOK.chapters.map(c => ({ id: c.id, title: c.title, part: c.part, needs: c.needs || [], summary: c.summary || [], terms: (c.terms || []).map(t => t.term), heads: c.blocks.filter(b => b.t === "h" && b.level === 2).map(b => [b.id, b.text]) }))')
            title = {c['id']: c['title'] for c in book}
            old = [c['id'] for c in book if any(t.startswith('Glossary') for _, t in c['heads'])]
            check(not old, 'no chapter still has a "Glossary and next steps" heading %s%s' % (old[:5], where))

            def show(cid):
                page.goto(BASE + cid)
                page.wait_for_selector('#page h1')
                page.wait_for_timeout(300)

            def fits(selector):
                return page.evaluate('s => [...document.querySelectorAll(s)].every(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.left >= 0 && r.right <= innerWidth + 1; })', selector)

            termed = next(c for c in book if c['terms'] and any(t == 'Key terms and what comes next' for _, t in c['heads']) and c['heads'][-1][1] == 'Key terms and what comes next') if any(c['terms'] and c['heads'] and c['heads'][-1][1] == 'Key terms and what comes next' for c in book) else None
            check(termed is not None, 'a chapter closes with "Key terms and what comes next"' + where)
            if termed:
                show(termed['id'])
                head = termed['id'] + '/' + termed['heads'][-1][0]
                shown = page.evaluate('h => { let e = document.getElementById(h).nextElementSibling; while (e && !e.classList.contains("keyterms")) e = e.nextElementSibling; return e ? [...e.querySelectorAll("dt")].map(d => d.textContent) : []; }', head)
                check(len(shown) == len(termed['terms']), 'the terms of %s stand under its last heading [%d of %d]%s' % (termed['id'], len(shown), len(termed['terms']), where))
                check(fits('.keyterms'), 'and fit the window' + where)

            needing = next((c for c in book if c['needs']), None)
            check(needing is not None, 'a chapter says what comes before it' + where)
            if needing:
                show(needing['id'])
                links = page.evaluate('() => [...document.querySelectorAll(".chead .before a")].map(a => [a.getAttribute("href"), a.textContent])')
                check(links == [['#' + n, title[n]] for n in needing['needs']], '%s links to the chapters before it %s%s' % (needing['id'], links, where))
                check(fits('.chead .before'), 'and the line fits the window' + where)

            summed = next((c for c in book if c['summary']), None)
            check(summed is not None, 'a chapter has an "In short" box' + where)
            if summed:
                show(summed['id'])
                got = page.evaluate('() => { const box = document.querySelector("#page .inshort"); if (!box) return null; const h = [...document.querySelectorAll("#page h2.s")].find(h => h.textContent.startsWith("Practice")); return [box.querySelectorAll("li").length, !h || !!(box.compareDocumentPosition(h) & Node.DOCUMENT_POSITION_FOLLOWING)]; }')
                check(got == [len(summed['summary']), True], '%s shows its %d sentences before the practice %s%s' % (summed['id'], len(summed['summary']), got, where))
                check(fits('#page .inshort'), 'and the box fits the window' + where)

            first = {}
            for c in book:
                first.setdefault(c['part'], c['id'])
            show('contents')
            n = page.evaluate('() => document.querySelectorAll(".toc-part .opener").length')
            check(n == len(first), 'Contents shows an opening text for each part [%d of %d]%s' % (n, len(first), where))
            check(fits('.toc-part .opener'), 'and each fits the window' + where)
            part, cid = list(first.items())[1]
            show(cid)
            got = page.evaluate('() => (document.querySelector("#page .opener") || {}).textContent || ""')
            check(bool(openers.get(part)) and openers[part][:40] in got, 'the first chapter of a part opens with it (%s)%s' % (cid, where))
            second = next(c['id'] for c in book if c['part'] == part and c['id'] != cid)
            show(second)
            check(page.evaluate('() => !document.querySelector("#page .opener")'), 'and the next one does not' + where)
            check(not errors, 'no page errors %s%s' % (errors, where))
            page.close()
        browser.close()
    print('problems:', len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
