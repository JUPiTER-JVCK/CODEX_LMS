"""Browser tests for UI polish features: H1 (codex:page), T5 (quick-jump rail),
T6 (shared Paste button), T7 (cited RFC list), and T3 (Mac title bar scroll signal).

usage: python3 test/uipolish.py        (needs dist/ served, see test/served.py)
"""
import json, os, sys
from playwright.sync_api import sync_playwright
from served import BASE, DIST

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = []


def check(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def go(page, route):
    page.goto(BASE + route)
    page.wait_for_selector('#page h1')
    page.wait_for_timeout(350)


def test_h1_and_rail(browser):
    # 1440 px desktop: rail shown, H1 fires once per page change and not on in-page jump
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
      window.__pageEvents = [];
      document.addEventListener('codex:page', e => window.__pageEvents.push(e.detail));
    """)

    go(page, 'dns')
    ev1 = page.evaluate('() => window.__pageEvents.slice()')
    check(len(ev1) == 1 and ev1[0]['id'] == 'dns' and ev1[0]['special'] is False and isinstance(ev1[0]['num'], int),
          'H1: codex:page fires once on initial chapter load %s' % ev1)

    # In-page section jump must NOT fire codex:page
    page.evaluate('() => { location.hash = "#dns/records"; }')
    page.wait_for_timeout(300)
    ev2 = page.evaluate('() => window.__pageEvents.slice()')
    check(len(ev2) == 1, 'H1: in-page jump does not fire codex:page (%d events)' % len(ev2))

    # Switching chapter fires codex:page once
    page.evaluate('() => { location.hash = "#tcp"; }')
    page.wait_for_timeout(300)
    ev3 = page.evaluate('() => window.__pageEvents.slice()')
    check(len(ev3) == 2 and ev3[1]['id'] == 'tcp', 'H1: chapter change fires codex:page once %s' % ev3)

    # Back to dns for rail checks
    go(page, 'dns')
    info = page.evaluate("""() => {
      const rail = document.querySelector('.rail');
      const heads = [...document.querySelectorAll('#page h2.s[id]')];
      const rows = [...document.querySelectorAll('.rail-i')];
      const pageEl = document.getElementById('page');
      const mainEl = document.getElementById('main');
      const pr = pageEl.getBoundingClientRect();
      const mr = mainEl.getBoundingClientRect();
      const padL = parseFloat(getComputedStyle(pageEl).paddingLeft) || 0;
      const textLeft = pr.left + padL;
      const wantLeft = Math.round(Math.max(mr.left + 4, (mr.left + textLeft) / 2 - 13));
      const rr = rail ? rail.getBoundingClientRect() : null;
      const firstTitle = heads[0] ? (() => { const c = heads[0].cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove()); return c.textContent.trim(); })() : '';
      return {
        shown: !!(rail && rail.classList.contains('on') && rr.width > 0),
        ariaHidden: rail ? rail.getAttribute('aria-hidden') : null,
        allNoTab: rows.every(r => r.getAttribute('tabindex') === '-1'),
        headCount: heads.length,
        rowCount: rows.length,
        noOverlap: !!(rr && rr.right <= textLeft + 0.5 && rr.left >= mr.left + 4),
        railLeft: rr ? Math.round(rr.left) : null,
        wantLeft,
        firstTitle,
        thirdId: heads[2] ? heads[2].id : '',
        thirdTitle: heads[2] ? (() => { const c = heads[2].cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove()); return c.textContent.trim(); })() : '',
      };
    }""")
    check(info['shown'], 'T5: rail is shown at 1440 px on #dns')
    check(info['ariaHidden'] == 'true' and info['allNoTab'], 'T5: rail is aria-hidden and out of Tab order')
    check(info['rowCount'] == info['headCount'] and info['headCount'] >= 3,
          'T5: rail has one line per level-2 heading (%d/%d)' % (info['rowCount'], info['headCount']))
    check(info['noOverlap'], 'T5: rail never overlaps #page text or #main edge')
    check(info['railLeft'] is not None and abs(info['railLeft'] - info['wantLeft']) <= 1,
          'T5: rail is centred in empty space at 1440 px (left=%s want=%s)' % (info['railLeft'], info['wantLeft']))

    # Hover over 3rd line shows exact title without '#' and widens tick
    third = page.locator('.rail-i').nth(2)
    box = third.bounding_box()
    page.mouse.move(box['x'] + 10, box['y'] + box['height'] / 2)
    page.wait_for_timeout(150)
    hov = page.evaluate("""() => {
      const lbl = document.querySelector('.rail-lbl');
      const rows = [...document.querySelectorAll('.rail-i')];
      return {
        shown: !!(lbl && lbl.classList.contains('show')),
        text: lbl ? lbl.textContent : '',
        w2: rows[2] ? getComputedStyle(rows[2].querySelector('.rail-t')).width : '',
        w0: rows[0] ? getComputedStyle(rows[0].querySelector('.rail-t')).width : '',
      };
    }""")
    check(hov['shown'] and hov['text'] == info['thirdTitle'] and '#' not in hov['text'],
          'T5: pointer hover shows exact title without # (%r vs %r)' % (hov['text'], info['thirdTitle']))
    check(float(hov['w2'].rstrip('px') or '0') > float(hov['w0'].rstrip('px') or '0'),
          'T5: hovered line widens (%s > %s)' % (hov['w2'], hov['w0']))

    # Click lands on that heading (wait for smooth scroll and labs above it to settle)
    page.mouse.click(box['x'] + 10, box['y'] + box['height'] / 2)
    landed = None
    prev_top = None
    still = 0
    for _ in range(25):
        page.wait_for_timeout(150)
        landed = page.evaluate('id => ({ hash: location.hash, top: Math.round(document.getElementById(id).getBoundingClientRect().top) })', info['thirdId'])
        if landed['top'] == prev_top and 0 <= landed['top'] <= 120:
            still += 1
            if still >= 2:
                break
        else:
            still = 0
        prev_top = landed['top']
    check(landed and landed['hash'] == '#' + info['thirdId'] and 0 <= landed['top'] <= 120,
          'T5: click jumps to heading %s' % landed)

    # Hidden on hardware (1 section) and #contents (special page)
    go(page, 'hardware')
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'),
          'T5: rail hidden on hardware (1 section)')
    go(page, 'contents')
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'),
          'T5: rail hidden on #contents')

    # Hidden at 1100 px and 390 px
    go(page, 'dns')
    page.set_viewport_size({'width': 1100, 'height': 900})
    page.wait_for_timeout(200)
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'),
          'T5: rail hidden at 1100 px')
    page.set_viewport_size({'width': 390, 'height': 844})
    page.wait_for_timeout(200)
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'),
          'T5: rail hidden at 390 px')

    check(not errors, 'T5: no page errors %s' % errors)
    ctx.close()


def test_paste(browser):
    ctx = browser.new_context(viewport={'width': 1280, 'height': 850})
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    # Stub clipboard readText so we can deterministically test normal paste, refused paste, and shadow DOM
    page.add_init_script("""
      window.__clipVal = 'hello\\nworld';
      window.__clipFail = false;
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          readText: () => window.__clipFail ? Promise.reject(new Error('denied')) : Promise.resolve(window.__clipVal),
          writeText: () => Promise.resolve(),
        }
      });
    """)

    go(page, 'py-start')
    check(not page.evaluate('() => document.querySelector(".paste-btn")?.classList.contains("on")'),
          'T6: Paste button hidden when no field is focused')

    # 1. Normal single-line field (#q): inline inside right edge, drops line breaks, fires input once
    q = page.locator('#q')
    q.click()
    page.wait_for_timeout(120)
    btn_info = page.evaluate("""() => {
      const b = document.querySelector('.paste-btn');
      const q = document.getElementById('q');
      const br = b.getBoundingClientRect(), qr = q.getBoundingClientRect();
      return {
        on: b.classList.contains('on'),
        inside: br.left >= qr.left && br.right <= qr.right + 1 && br.top >= qr.top - 1 && br.bottom <= qr.bottom + 1,
        rightGap: Math.round((qr.right - br.right) * 10) / 10,
        padRight: parseFloat(q.style.paddingRight) || 0,
      };
    }""")
    check(btn_info['on'] and btn_info['inside'] and 2 <= btn_info['rightGap'] <= 10 and btn_info['padRight'] >= 40,
          'T6: Paste button sits inside right edge of #q with right padding %s' % btn_info)

    page.evaluate("""() => {
      window.__qInputs = 0;
      document.getElementById('q').addEventListener('input', () => { window.__qInputs++; });
    }""")
    page.locator('.paste-btn').click()
    page.wait_for_timeout(120)
    q_res = page.evaluate('() => ({ val: document.getElementById("q").value, count: window.__qInputs })')
    check(q_res['val'] == 'helloworld' and q_res['count'] == 1,
          'T6: single-line paste drops line breaks and fires input once %s' % q_res)

    # Blur hides Paste button and restores inline padding
    page.evaluate('() => document.getElementById("q").blur()')
    page.wait_for_timeout(100)
    blur_info = page.evaluate('() => ({ on: !!document.querySelector(".paste-btn")?.classList.contains("on"), pad: document.getElementById("q").style.paddingRight })')
    check(not blur_info['on'] and blur_info['pad'] == '', 'T6: blur hides Paste button and restores padding %s' % blur_info)

    # 2. Code editor textarea: paste over selection, input fires once, undo restores previous text
    page.evaluate('() => { window.__clipVal = "REPLACED"; }')
    ta = page.locator('#page textarea.ed').first
    ta.scroll_into_view_if_needed()
    ta.click()
    page.wait_for_timeout(120)
    ta_setup = page.evaluate("""() => {
      const el = document.querySelector('#page textarea.ed');
      el.value = 'alpha beta gamma';
      el.focus();
      el.setSelectionRange(6, 10);
      window.__taInputs = 0;
      el.addEventListener('input', () => { window.__taInputs++; });
      const b = document.querySelector('.paste-btn');
      const br = b.getBoundingClientRect(), tr = el.getBoundingClientRect();
      return { on: b.classList.contains('on'), above: br.bottom <= tr.top + 4 };
    }""")
    check(ta_setup['on'], 'T6: Paste button appears on code editor textarea %s' % ta_setup)
    page.locator('.paste-btn').click()
    page.wait_for_timeout(120)
    ta_after = page.evaluate("""() => {
      const el = document.querySelector('#page textarea.ed');
      const pasted = el.value;
      const count = window.__taInputs;
      document.execCommand('undo');
      return { pasted, count, afterUndo: el.value };
    }""")
    check(ta_after['pasted'] == 'alpha REPLACED gamma' and ta_after['count'] == 1,
          'T6: paste over selection in textarea replaces selection and fires input once %s' % ta_after)
    check(ta_after['afterUndo'] == 'alpha beta gamma',
          'T6: undo restores previous textarea value %s' % ta_after)

    # 3. Refused clipboard shows toast and leaves field unchanged
    page.evaluate("""() => {
      window.__clipFail = true;
      const el = document.querySelector('#page textarea.ed');
      el.value = 'keep me';
      el.focus();
    }""")
    page.wait_for_timeout(100)
    page.locator('.paste-btn').click()
    page.wait_for_timeout(150)
    refused = page.evaluate("""() => ({
      val: document.querySelector('#page textarea.ed').value,
      toast: document.getElementById('toast').textContent,
      toastOn: document.getElementById('toast').classList.contains('toast'),
    })""")
    check(refused['val'] == 'keep me' and refused['toastOn'] and 'to paste' in refused['toast'],
          'T6: refused clipboard shows hint toast and leaves field unchanged %s' % refused)

    # 4. Ineligible inputs (readonly, disabled, checkbox, range, date, file) do not show Paste
    ineligible = page.evaluate("""() => {
      const wrap = document.createElement('div');
      wrap.id = 'test-inel';
      wrap.innerHTML = '<input id="t-ro" type="text" readonly><input id="t-cb" type="checkbox"><input id="t-rg" type="range"><input id="t-dt" type="date">';
      document.body.appendChild(wrap);
      const shown = [];
      for (const id of ['t-ro', 't-cb', 't-rg', 't-dt']) {
        document.getElementById(id).focus();
        if (document.querySelector('.paste-btn')?.classList.contains('on')) shown.push(id);
      }
      wrap.remove();
      return shown;
    }""")
    check(ineligible == [], 'T6: Paste button stays hidden on readonly/checkbox/range/date %s' % ineligible)

    # 5. Shadow DOM field (Apex lab): paste via composedPath() fires input once
    page.evaluate('() => { window.__clipFail = false; window.__clipVal = "10101"; }')
    go(page, 'text')
    page.evaluate("""() => {
      const m = document.querySelector('.wmount[data-w="apex"]');
      if (m) m.scrollIntoView();
    }""")
    page.wait_for_timeout(1200)
    shadow_ok = page.evaluate("""() => {
      let inp = null;
      for (const el of document.querySelectorAll('#page *')) {
        if (el.shadowRoot) {
          const f = el.shadowRoot.querySelector('input[type="text"], input:not([type]), textarea');
          if (f && !f.disabled && !f.readOnly) { inp = f; break; }
        }
      }
      if (!inp) return { found: false };
      window.__shEl = inp;
      window.__shInputs = 0;
      inp.addEventListener('input', () => { window.__shInputs++; });
      inp.focus();
      inp.select();
      return { found: true, btnOn: !!document.querySelector('.paste-btn')?.classList.contains('on') };
    }""")
    check(shadow_ok['found'] and shadow_ok['btnOn'], 'T6: Paste button appears on Apex shadow-root input %s' % shadow_ok)
    if shadow_ok['found']:
        page.locator('.paste-btn').click()
        page.wait_for_timeout(150)
        sh_res = page.evaluate('() => ({ val: window.__shEl.value, count: window.__shInputs })')
        check(sh_res['val'] == '10101' and sh_res['count'] == 1,
              'T6: paste into Apex shadow-root input works and fires input once %s' % sh_res)

    # 6. Static check: Swift codexClipboard handler checks main frame and codex://book origin
    with open(os.path.join(ROOT, 'apple/App/WebController.swift'), encoding='utf-8') as f:
        swift = f.read()
    check('codexClipboard' in swift and 'frame.isMainFrame' in swift and 'BundleSchemeHandler.scheme' in swift and '"book"' in swift,
          'T6: WebController.swift restricts codexClipboard to codex://book main frame')

    check(not errors, 'T6: no page errors %s' % errors)
    ctx.close()


def test_rfcs(browser):
    with open(os.path.join(ROOT, 'data/rfcs.json'), encoding='utf-8') as f:
        cat = json.load(f)['rfcs']
    check(len(cat) >= 59, 'T7: data/rfcs.json has all 59 cited RFCs (%d)' % len(cat))

    for width, scheme in ((1440, 'light'), (390, 'dark')):
        ctx = browser.new_context(viewport={'width': width, 'height': 850}, color_scheme=scheme)
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))

        def rfc_nums(cid):
            go(page, cid)
            return page.evaluate("""() => {
              const box = document.querySelector('#page .rfcs');
              if (!box) return null;
              const pnav = document.querySelector('#page nav.pnav');
              const r = box.getBoundingClientRect();
              return {
                nums: [...box.querySelectorAll('.rfc-id')].map(a => ({ text: a.textContent, href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel') })),
                text: box.textContent,
                noListOrHeading: !box.querySelector('ul,ol,h1,h2,h3,h4,h5,h6'),
                beforePnav: !!(pnav && (box.compareDocumentPosition(pnav) & Node.DOCUMENT_POSITION_FOLLOWING)),
                fits: r.left >= 0 && r.right <= innerWidth + 1,
              };
            }""")

        dns = rfc_nums('dns')
        check(dns and [x['text'] for x in dns['nums']] == ['RFC 2606', 'RFC 9460'],
              'T7: dns lists cited RFCs 2606, 9460 (%dpx %s)' % (width, scheme))
        check(dns and dns['noListOrHeading'] and dns['beforePnav'] and dns['fits'],
              'T7: dns RFC box has no list/heading, precedes pnav, fits (%dpx %s)' % (width, scheme))
        check(dns and all(x['href'].startswith('https://www.rfc-editor.org/rfc/rfc') and x['target'] == '_blank' and x['rel'] == 'noopener' for x in dns['nums']),
              'T7: RFC links open rfc-editor.org in new tab (%dpx %s)' % (width, scheme))

        tcp = rfc_nums('tcp')
        check(tcp and [x['text'] for x in tcp['nums']] == ['RFC 1323', 'RFC 6298', 'RFC 9293'] and 'replaced by RFC 7323' in tcp['text'],
              'T7: tcp lists 1323 (replaced by 7323), 6298, 9293 (%dpx %s)' % (width, scheme))

        tls = rfc_nums('tls')
        tls_nums = [x['text'] for x in tls['nums']] if tls else []
        check('RFC 2021' not in tls_nums and 'RFC 2026' not in tls_nums and 'RFC 8996' in tls_nums,
              'T7: tls does not list years 2021 or 2026 %s (%dpx %s)' % (tls_nums, width, scheme))

        csv = rfc_nums('csv')
        check(csv and [x['text'] for x in csv['nums']] == ['RFC 4180'],
              'T7: csv lists exactly RFC 4180 (%dpx %s)' % (width, scheme))

        html = rfc_nums('html')
        check(html is None, 'T7: html has no RFC box (%dpx %s)' % (width, scheme))

        check(not errors, 'T7: no page errors (%dpx %s) %s' % (width, scheme, errors))
        ctx.close()


def test_bar_signal(browser):
    # App mode: sends bar quiet signals on scroll down, scroll up, top pointer, and chapter change
    ctx = browser.new_context(viewport={'width': 1100, 'height': 850})
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
      window.__app = 1;
      window.__msgs = [];
      window.webkit = {
        messageHandlers: {
          codex: { postMessage: m => window.__msgs.push(m) },
          codexClipboard: { postMessage: () => Promise.resolve('from-app') }
        }
      };
    """)

    go(page, 'dns')
    bar_msgs = lambda: [m['quiet'] for m in page.evaluate('() => window.__msgs') if m.get('type') == 'bar']

    # Scroll down to 1500 -> one quiet:true
    page.evaluate('() => window.scrollTo(0, 1500)')
    page.wait_for_timeout(150)
    page.evaluate('() => window.scrollTo(0, 1700)')
    page.wait_for_timeout(150)
    check(bar_msgs() == [True], 'T3: app scroll to 1500+ sends one quiet:true %s' % bar_msgs())

    # Scroll up 20px -> one quiet:false
    page.evaluate('() => window.scrollTo(0, 1680)')
    page.wait_for_timeout(150)
    check(bar_msgs() == [True, False], 'T3: app scroll up 20px sends one quiet:false %s' % bar_msgs())

    # Scroll down again -> quiet:true, then pointer near top (y=20) -> quiet:false
    page.evaluate('() => window.scrollTo(0, 1800)')
    page.wait_for_timeout(150)
    page.mouse.move(400, 20)
    page.wait_for_timeout(150)
    check(bar_msgs() == [True, False, True, False], 'T3: pointer within 56px of top restores bar %s' % bar_msgs())

    # Scroll down -> jump to a section inside the same chapter -> scroll down again sends quiet:true again
    page.mouse.move(400, 400)
    page.evaluate('() => window.scrollTo(0, 1950)')
    page.wait_for_timeout(150)
    page.evaluate('() => { location.hash = "#dns/resolution"; }')
    page.wait_for_timeout(600)
    check(bar_msgs() == [True, False, True, False, True, False],
          'T3: jumping to a section resets bar and sends quiet:false %s' % bar_msgs())
    page.mouse.wheel(0, 400)
    page.wait_for_timeout(300)
    check(bar_msgs() == [True, False, True, False, True, False, True],
          'T3: scrolling down again after section jump sends quiet:true again %s' % bar_msgs())

    # Opening a new chapter sends quiet:false
    page.evaluate('() => { location.hash = "#tcp"; }')
    page.wait_for_timeout(350)
    check(bar_msgs() == [True, False, True, False, True, False, True, False],
          'T3: opening a new chapter sends quiet:false %s' % bar_msgs())

    # Verify app-mode rail centring at reader widths of 950, 1150 and 1438 px
    for w in (950, 1150, 1438):
        page.set_viewport_size({'width': w, 'height': 850})
        page.wait_for_timeout(150)
        pos = page.evaluate("""() => {
          const rail = document.querySelector('.rail');
          const pageEl = document.getElementById('page');
          const mainEl = document.getElementById('main');
          const pr = pageEl.getBoundingClientRect();
          const mr = mainEl.getBoundingClientRect();
          const textLeft = pr.left + (parseFloat(getComputedStyle(pageEl).paddingLeft) || 0);
          const wantLeft = Math.round(Math.max(mr.left + 4, (mr.left + textLeft) / 2 - 13));
          const rr = rail ? rail.getBoundingClientRect() : null;
          return {
            on: !!(rail && rail.classList.contains('on')),
            left: rr ? Math.round(rr.left) : null,
            right: rr ? Math.round(rr.right) : null,
            minLeft: Math.round(mr.left + 4),
            textLeft: Math.round(textLeft),
            wantLeft,
          };
        }""")
        check(pos['on'] and pos['left'] is not None and abs(pos['left'] - pos['wantLeft']) <= 1
              and pos['left'] >= pos['minLeft'] and pos['right'] <= pos['textLeft'] + 1,
              'T5: app-mode rail centred at %d px %s' % (w, pos))

    check(not errors, 'T3 (app): no page errors %s' % errors)
    ctx.close()

    # Web mode: nothing sent and #top is unchanged after scrolling
    ctx2 = browser.new_context(viewport={'width': 1280, 'height': 850})
    page2 = ctx2.new_page()
    page2.add_init_script("""
      window.__msgs = [];
      window.webkit = { messageHandlers: { codex: { postMessage: m => window.__msgs.push(m) } } };
    """)
    go(page2, 'dns')
    before = page2.evaluate('() => { const t = document.getElementById("top"), r = t.getBoundingClientRect(), s = getComputedStyle(t); return [Math.round(r.top), Math.round(r.height), s.opacity, s.visibility]; }')
    page2.evaluate('() => window.scrollTo(0, 1500)')
    page2.wait_for_timeout(200)
    after = page2.evaluate('() => { const t = document.getElementById("top"), r = t.getBoundingClientRect(), s = getComputedStyle(t); return [Math.round(r.top), Math.round(r.height), s.opacity, s.visibility]; }')
    web_msgs = page2.evaluate('() => window.__msgs')
    check(web_msgs == [] and before == after,
          'T3: web mode sends nothing and #top is unchanged after scroll (%s vs %s)' % (before, after))
    ctx2.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        test_h1_and_rail(browser)
        test_paste(browser)
        test_rfcs(browser)
        test_bar_signal(browser)
        browser.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
