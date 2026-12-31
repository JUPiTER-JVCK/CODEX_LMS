"""Browser tests for UI polish features: H1 (codex:page), T5 (quick-jump rail),
T6 (shared Paste button), T7 (cited RFC list), T3 (Mac title bar scroll signal), and the rows of docs/ui/REVIEW.md
(contrast, sidebar titles, notes buttons, focus rings).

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
      const wantRight = Math.round(textLeft - 12);
      const rr = rail ? rail.getBoundingClientRect() : null;
      const ticks = [...document.querySelectorAll('.rail-t')];
      const allEndAt12 = ticks.length > 0 && ticks.every(t => Math.abs((textLeft - t.getBoundingClientRect().right) - 12) <= 1.5);
      const firstTitle = heads[0] ? (() => { const c = heads[0].cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove()); return c.textContent.trim(); })() : '';
      return {
        shown: !!(rail && rail.classList.contains('on') && rr.width > 0),
        ariaHidden: rail ? rail.getAttribute('aria-hidden') : null,
        allNoTab: rows.every(r => r.getAttribute('tabindex') === '-1'),
        headCount: heads.length,
        rowCount: rows.length,
        noOverlap: !!(rr && rr.right <= textLeft - 11 && rr.right - 26 >= mr.left + 4),
        railRight: rr ? Math.round(rr.right) : null,
        wantRight,
        allEndAt12,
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
    check(info['allEndAt12'] and info['railRight'] is not None and abs(info['railRight'] - info['wantRight']) <= 1,
          'T5: mirrored rail lines end 12 px before text at 1440 px (right=%s want=%s)' % (info['railRight'], info['wantRight']))

    # Hover over 3rd line shows exact title without '#' and widens tick
    third = page.locator('.rail-i').nth(2)
    box = third.bounding_box()
    page.mouse.move(box['x'] + box['width'] - 10, box['y'] + box['height'] / 2)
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

    # A3: in scripting, every label shows its whole title without ellipsis and stays inside the window
    go(page, 'scripting')
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.wait_for_timeout(200)
    row_count = page.locator('.rail-i').count()
    scripting_bad = []
    for i in range(row_count):
        rb = page.locator('.rail-i').nth(i).bounding_box()
        page.mouse.move(rb['x'] + 10, rb['y'] + rb['height'] / 2)
        page.wait_for_timeout(40)
        chk = page.evaluate("""i => {
          const lbl = document.querySelector('.rail-lbl');
          const row = document.querySelectorAll('.rail-i')[i];
          const h = document.getElementById(row.getAttribute('href').slice(1));
          const c = h.cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove());
          const want = c.textContent.trim();
          const lr = lbl.getBoundingClientRect();
          const topBar = document.getElementById('top');
          const barB = topBar && topBar.offsetHeight ? topBar.getBoundingClientRect().bottom : 0;
          const cs = getComputedStyle(lbl);
          return {
            ok: lbl.textContent === want && cs.textOverflow !== 'ellipsis'
                && lbl.scrollWidth <= lbl.clientWidth + 1 && lbl.scrollHeight <= lbl.clientHeight + 1
                && lr.top >= barB && lr.bottom <= innerHeight + 0.5 && lr.right <= innerWidth + 0.5,
            want, got: lbl.textContent, sw: lbl.scrollWidth, cw: lbl.clientWidth,
          };
        }""", i)
        if not chk['ok']:
            scripting_bad.append((i, chk))
    check(row_count >= 5 and not scripting_bad,
          'A3: every quick-jump label in scripting shows full title inside window (%d checked, bad=%s)' % (row_count, scripting_bad[:3]))

    # A3: longest title in the book (86 chars, crypto-modern/compute) not cut at 1440 px desktop
    go(page, 'crypto-modern')
    long_idx = page.evaluate("""() => [...document.querySelectorAll('.rail-i')].findIndex(r => r.getAttribute('href') === '#crypto-modern/compute')""")
    check(long_idx >= 0, 'A3: found longest heading crypto-modern/compute on rail (idx=%d)' % long_idx)
    if long_idx >= 0:
        rb = page.locator('.rail-i').nth(long_idx).bounding_box()
        page.mouse.move(rb['x'] + 10, rb['y'] + rb['height'] / 2)
        page.wait_for_timeout(120)
        long_1440 = page.evaluate("""() => {
          const lbl = document.querySelector('.rail-lbl');
          const lr = lbl.getBoundingClientRect();
          const cs = getComputedStyle(lbl);
          return {
            len: lbl.textContent.length,
            clip: cs.textOverflow === 'ellipsis' || lbl.scrollWidth > lbl.clientWidth + 1 || lbl.scrollHeight > lbl.clientHeight + 1,
            inWin: lr.left >= 0 && lr.right <= innerWidth + 0.5 && lr.top >= 0 && lr.bottom <= innerHeight + 0.5,
          };
        }""")
        check(long_1440['len'] == 86 and not long_1440['clip'] and long_1440['inWin'],
              'A3: 86-char longest title is not cut at 1440 px %s' % long_1440)

    # A4: scroll sql and react to the end -> last line is lit
    for cid in ('sql', 'react'):
        go(page, cid)
        page.evaluate('() => window.scrollTo(0, document.documentElement.scrollHeight)')
        page.wait_for_timeout(200)
        end_cur = page.evaluate("""() => {
          const rows = [...document.querySelectorAll('.rail-i')];
          return { total: rows.length, curIdx: rows.findIndex(r => r.classList.contains('cur')) };
        }""")
        check(end_cur['total'] >= 3 and end_cur['curIdx'] == end_cur['total'] - 1,
              'A4: scrolling %s to the end lights last line %s' % (cid, end_cur))

    # A4: click second-to-last line in react -> that line stays lit until reader scrolls
    go(page, 'react')
    react_count = page.locator('.rail-i').count()
    second_last = page.locator('.rail-i').nth(react_count - 2)
    sl_box = second_last.bounding_box()
    page.mouse.click(sl_box['x'] + 10, sl_box['y'] + sl_box['height'] / 2)
    page.wait_for_timeout(450)
    sl_cur = page.evaluate("""() => {
      const rows = [...document.querySelectorAll('.rail-i')];
      return { total: rows.length, curIdx: rows.findIndex(r => r.classList.contains('cur')) };
    }""")
    check(sl_cur['curIdx'] == react_count - 2,
          'A4: clicking second-to-last line in react keeps it lit %s' % sl_cur)
    # Reader scrolling to top unpins and moves active line back to 0
    page.mouse.wheel(0, -100)
    page.evaluate('() => window.scrollTo(0, 0)')
    page.wait_for_timeout(200)
    after_scroll = page.evaluate("""() => [...document.querySelectorAll('.rail-i')].findIndex(r => r.classList.contains('cur'))""")
    check(after_scroll == 0, 'A4: scrolling to top after click updates active line to 0 (got %s)' % after_scroll)

    # A5: low windows — hide rail in cheats at 300 px height, show with >= 12 px clearance at 900 px
    go(page, 'cheats')
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.wait_for_timeout(200)
    cheats_tall = page.evaluate("""() => {
      const rail = document.querySelector('.rail');
      const rr = rail.getBoundingClientRect();
      const topBar = document.getElementById('top');
      const barB = topBar && topBar.offsetHeight ? topBar.getBoundingClientRect().bottom : 0;
      return { on: rail.classList.contains('on'), topGap: Math.round(rr.top - barB), botGap: Math.round(innerHeight - rr.bottom) };
    }""")
    check(cheats_tall['on'] and cheats_tall['topGap'] >= 12 and cheats_tall['botGap'] >= 12,
          'A5: cheats rail fits with >= 12 px top/bottom clearance at 900 px %s' % cheats_tall)
    page.set_viewport_size({'width': 1440, 'height': 300})
    page.wait_for_timeout(200)
    cheats_300 = page.evaluate("""() => {
      const rail = document.querySelector('.rail');
      const on = !!(rail && rail.classList.contains('on'));
      if (!on) return { on: false };
      const rr = rail.getBoundingClientRect();
      const topBar = document.getElementById('top');
      const barB = topBar && topBar.offsetHeight ? topBar.getBoundingClientRect().bottom : 0;
      return { on: true, topGap: Math.round(rr.top - barB), botGap: Math.round(innerHeight - rr.bottom) };
    }""")
    check(not cheats_300['on'] or (cheats_300['topGap'] >= 12 and cheats_300['botGap'] >= 12),
          'A5: cheats at 300 px never slides under top bar (%s)' % cheats_300)
    page.set_viewport_size({'width': 1440, 'height': 280})
    page.wait_for_timeout(200)
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'),
          'A5: cheats rail hidden at 280 px when it cannot fit with 12 px to spare')

    # Hidden below three sections, and on #contents (special page)
    page.set_viewport_size({'width': 1440, 'height': 900})
    go(page, 'posters')
    check(page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'), 'T5: rail on at three sections')
    page.evaluate("() => { [...document.querySelectorAll('#page h2.s[id]')].slice(2).forEach(h => h.remove()); document.dispatchEvent(new CustomEvent('codex:page', {detail: {}})); }")
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'), 'T5: rail hidden below three sections')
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
    check(q_res['val'] == 'hello world' and q_res['count'] == 1,
          'A2: single-line paste joins line breaks with one space and fires input once %s' % q_res)

    # Blur hides Paste button and restores inline padding
    page.evaluate('() => document.getElementById("q").blur()')
    page.wait_for_timeout(100)
    blur_info = page.evaluate('() => ({ on: !!document.querySelector(".paste-btn")?.classList.contains("on"), pad: document.getElementById("q").style.paddingRight })')
    check(not blur_info['on'] and blur_info['pad'] == '', 'T6: blur hides Paste button and restores padding %s' % blur_info)

    # 2. Code editor textarea: inside bottom-right corner clear of resize handle; Run & Reset remain clickable; paste keeps line breaks; undo works
    page.evaluate('() => { window.__clipVal = "REPLACED"; }')
    ta = page.locator('#page textarea.ed').first
    ta.scroll_into_view_if_needed()
    ta.click()
    page.wait_for_timeout(120)
    ta_setup = page.evaluate("""() => {
      const el = document.querySelector('#page textarea.ed');
      const box = el.closest('.runbox');
      const runBtn = box ? box.querySelector('[data-act="run"], [data-jsact="run"]') : null;
      const rstBtn = box ? box.querySelector('[data-act="reset"], [data-jsact="reset"]') : null;
      el.value = 'alpha beta gamma';
      el.focus();
      el.setSelectionRange(6, 10);
      window.__taInputs = 0;
      el.addEventListener('input', () => { window.__taInputs++; });
      const b = document.querySelector('.paste-btn');
      const br = b.getBoundingClientRect(), tr = el.getBoundingClientRect();
      const overlaps = ctrl => {
        if (!ctrl) return false;
        const cr = ctrl.getBoundingClientRect();
        return br.left < cr.right && br.right > cr.left && br.top < cr.bottom && br.bottom > cr.top;
      };
      const hitAt = ctrl => {
        if (!ctrl) return false;
        const cr = ctrl.getBoundingClientRect();
        const hit = document.elementFromPoint(cr.left + cr.width / 2, cr.top + cr.height / 2);
        return hit === ctrl || ctrl.contains(hit);
      };
      return {
        on: b.classList.contains('on'),
        inside: br.left >= tr.left && br.right <= tr.right - 6 && br.top >= tr.top && br.bottom <= tr.bottom - 14,
        rightGap: Math.round(tr.right - br.right),
        botGap: Math.round(tr.bottom - br.bottom),
        runClear: !!runBtn && !overlaps(runBtn) && hitAt(runBtn),
        rstClear: !!rstBtn && !overlaps(rstBtn) && hitAt(rstBtn),
      };
    }""")
    check(ta_setup['on'] and ta_setup['inside'] and ta_setup['runClear'] and ta_setup['rstClear'],
          'A1: Paste sits inside textarea bottom-right clear of resize handle, Run and Reset %s' % ta_setup)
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

    # A2: pwd\nls -la in code editor stays on two lines; Reset can be clicked while editor has focus
    page.evaluate("""() => {
      window.__clipVal = 'pwd\\nls -la';
      const el = document.querySelector('#page textarea.ed');
      el.value = '';
      el.focus();
    }""")
    page.wait_for_timeout(100)
    page.locator('.paste-btn').click()
    page.wait_for_timeout(120)
    ed_lines = page.evaluate('() => document.querySelector("#page textarea.ed").value')
    check(ed_lines == 'pwd\nls -la', 'A2: multi-line paste in code editor keeps line breaks (%r)' % ed_lines)
    # Click Reset while editor still has focus
    rst_btn = page.locator('#page .runbox').first.locator('[data-act="reset"], [data-jsact="reset"]').first
    rst_btn.click()
    page.wait_for_timeout(120)
    after_rst = page.evaluate('() => document.querySelector("#page textarea.ed").value')
    check(after_rst != 'pwd\nls -la' and len(after_rst) > 0,
          'A1: Reset button is clickable while code editor has focus (%r)' % after_rst[:30])

    # A2: pwd\nls -la in practice terminal becomes 'pwd ls -la'
    go(page, 'zsh-basics')
    sim_inp = page.locator('#page .term-ui .in input').first
    sim_inp.scroll_into_view_if_needed()
    sim_inp.click()
    page.wait_for_timeout(120)
    page.evaluate('() => { window.__clipVal = "pwd\\nls -la"; document.querySelector("#page .term-ui .in input").value = ""; }')
    page.locator('.paste-btn').click()
    page.wait_for_timeout(120)
    sim_val = page.evaluate('() => document.querySelector("#page .term-ui .in input").value')
    check(sim_val == 'pwd ls -la', 'A2: pwd\\nls -la in practice terminal gives "pwd ls -la" (%r)' % sim_val)

    # Back to py-start for refused clipboard check
    go(page, 'py-start')
    page.locator('#page textarea.ed').first.scroll_into_view_if_needed()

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
      if (m) m.scrollIntoView({ behavior: 'instant' });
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
      inp.scrollIntoView({ behavior: 'instant', block: 'center' });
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

    # 6. A1 sweep: in every fourth chapter, focusing each eligible field overlaps no other control
    with open(os.path.join(DIST, 'toc.json'), encoding='utf-8') as f:
        sweep_chapters = [c['id'] for c in json.load(f)['chapters']][::4]
    sweep_fields = 0
    sweep_hits = []
    for cid in sweep_chapters:
        page.goto(BASE + cid)
        page.wait_for_selector('#page h1')
        page.wait_for_timeout(120)
        res = page.evaluate("""() => {
          const INPUT_TYPES = { '': 1, text: 1, search: 1, number: 1, password: 1, url: 1, email: 1 };
          const CTRL_SEL = 'button, a, select, input, label';
          const fields = [];
          function isHidden(node) {
            if (getComputedStyle(node).visibility === 'hidden') return true;
            if (node.closest && node.closest('details:not([open])')) return true;
            return false;
          }
          function deepActive() {
            let a = document.activeElement;
            while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement;
            return a;
          }
          function findFields(root) {
            for (const el of root.querySelectorAll('input, textarea')) {
              if (el.disabled || el.readOnly || isHidden(el)) continue;
              if (el.tagName === 'INPUT') {
                const t = (el.getAttribute('type') || '').trim().toLowerCase();
                if (!INPUT_TYPES[t]) continue;
              }
              const r = el.getBoundingClientRect();
              if (r.width === 0 || r.height === 0) continue;
              fields.push(el);
            }
            for (const el of root.querySelectorAll('*')) {
              if (el.shadowRoot && !isHidden(el)) findFields(el.shadowRoot);
            }
          }
          findFields(document.getElementById('page'));
          const hits = [];
          for (let fi = 0; fi < fields.length; fi++) {
            const el = fields[fi];
            el.scrollIntoView({ behavior: 'instant', block: 'center' });
            el.focus();
            if (deepActive() !== el) continue;
            const btn = document.querySelector('.paste-btn');
            if (!btn || !btn.classList.contains('on')) continue;
            const br = btn.getBoundingClientRect();
            const roots = [document];
            const rn = el.getRootNode ? el.getRootNode() : document;
            if (rn && rn !== document) roots.push(rn);
            const seen = new Set();
            for (const root of roots) {
              for (const c of root.querySelectorAll(CTRL_SEL)) {
                if (seen.has(c)) continue;
                seen.add(c);
                if (c === el || c === btn || c.contains(el) || el.contains(c) || btn.contains(c)) continue;
                if (isHidden(c)) continue;
                const cr = c.getBoundingClientRect();
                if (cr.width <= 0 || cr.height <= 0) continue;
                if (br.left < cr.right && br.right > cr.left && br.top < cr.bottom && br.bottom > cr.top) {
                  hits.push({ fi, field: el.tagName, ctrl: c.tagName, text: (c.textContent || '').trim().slice(0, 24) });
                }
              }
            }
          }
          return { count: fields.length, hits };
        }""")
        sweep_fields += res['count']
        if res['hits']:
            sweep_hits.append((cid, res['hits'][:2]))
    check(sweep_fields > 200 and not sweep_hits,
          'A1: Paste overlaps no control across every 4th chapter (%d chapters, %d fields, hits=%s)' % (len(sweep_chapters), sweep_fields, sweep_hits[:3]))

    # 7. Static check: Swift codexClipboard handler checks main frame and codex://book origin
    with open(os.path.join(ROOT, 'apple/App/WebController.swift'), encoding='utf-8') as f:
        swift = f.read()
    check('codexClipboard' in swift and 'frame.isMainFrame' in swift and 'BundleSchemeHandler.scheme' in swift and '"book"' in swift,
          'T6: WebController.swift restricts codexClipboard to codex://book main frame')

    check(not errors, 'T6: no page errors %s' % errors)
    ctx.close()


def test_rfcs(browser):
    with open(os.path.join(ROOT, 'data/rfcs.json'), encoding='utf-8') as f:
        rfcs_data = json.load(f)
    cat = rfcs_data['rfcs']
    extra = rfcs_data.get('extra', {})
    check(len(cat) >= 87, 'T7/C3: data/rfcs.json has all 87 cited + core RFCs (%d)' % len(cat))
    check(len(extra) == 15, 'C3: data/rfcs.json extra covers all 15 chapters (%d)' % len(extra))
    check(cat.get('822', {}).get('replacedBy') == 5322, 'A6: RFC 822 replacedBy points to 5322 (%s)' % cat.get('822'))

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
        check(dns and [x['text'] for x in dns['nums']] == ['RFC 1034', 'RFC 1035', 'RFC 2606', 'RFC 7858', 'RFC 8484', 'RFC 9460'],
              'T7/C3: dns lists cited + core RFCs (%s) (%dpx %s)' % ([x['text'] for x in dns['nums']] if dns else None, width, scheme))
        check(dns and dns['noListOrHeading'] and dns['beforePnav'] and dns['fits'],
              'T7: dns RFC box has no list/heading, precedes pnav, fits (%dpx %s)' % (width, scheme))
        check(dns and all(x['href'].startswith('https://www.rfc-editor.org/rfc/rfc') and x['target'] == '_blank' and x['rel'] == 'noopener' for x in dns['nums']),
              'T7: RFC links open rfc-editor.org in new tab (%dpx %s)' % (width, scheme))

        tcp = rfc_nums('tcp')
        check(tcp and [x['text'] for x in tcp['nums']] == ['RFC 1323', 'RFC 2018', 'RFC 5681', 'RFC 6298', 'RFC 7323', 'RFC 9293'] and 'replaced by RFC 7323' in tcp['text'],
              'T7/C3: tcp lists cited + core RFCs with replacedBy note (%dpx %s)' % (width, scheme))

        networks = rfc_nums('networks')
        check(networks and [x['text'] for x in networks['nums']] == ['RFC 791', 'RFC 8200'],
              'C3: networks lists cited RFC 791 + core RFC 8200 (%s) (%dpx %s)' % ([x['text'] for x in networks['nums']] if networks else None, width, scheme))

        streaming = rfc_nums('streaming')
        check(streaming and [x['text'] for x in streaming['nums']] == ['RFC %d' % n for n in (3550, 3551, 7667, 7742, 7874, 8216, 8445, 8825, 8827, 9605, 9725)],
              'C3: streaming lists its RFCs (%dpx %s)' % (width, scheme))

        ports = rfc_nums('ports')
        check(ports and [x['text'] for x in ports['nums']] == ['RFC 768', 'RFC 6335'],
              'C3: ports lists core RFCs 768, 6335 (%dpx %s)' % (width, scheme))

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

    with open(os.path.join(DIST, 'index.html'), encoding='utf-8') as f:
        built_html = f.read()
    m = built_html.split('<script id="book-data" type="application/json">', 1)
    total_with_rfcs = len([c for c in json.loads(m[1].split('</script>', 1)[0])['chapters'] if c.get('rfcs')]) if len(m) == 2 else 0
    check(total_with_rfcs == 41, 'C3: 41 chapters have an RFC list (%d)' % total_with_rfcs)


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

    # Mirrored rail checks: app mode at 950, 1240, 1790 px and web mode at 1200, 1440 px
    def check_mirrored_rail(pg, mode_label, widths):
        for w in widths:
            pg.set_viewport_size({'width': w, 'height': 900})
            expect_left = not (mode_label == 'app' and w == 950)
            for cid in ('scripting', 'crypto-modern'):
                go(pg, cid)
                pg.wait_for_timeout(120)
                rc = pg.locator('.rail-i').count()
                bad = []
                for i in range(rc):
                    rb = pg.locator('.rail-i').nth(i).bounding_box()
                    pg.mouse.move(rb['x'] + rb['width'] - 10, rb['y'] + rb['height'] / 2)
                    pg.wait_for_timeout(30)
                    st = pg.evaluate("""([i, expectLeft]) => {
                      const rail = document.querySelector('.rail');
                      const lbl = document.querySelector('.rail-lbl');
                      const pageEl = document.getElementById('page');
                      const rows = [...document.querySelectorAll('.rail-i')];
                      const ticks = [...document.querySelectorAll('.rail-t')];
                      const pr = pageEl.getBoundingClientRect();
                      const textLeft = pr.left + (parseFloat(getComputedStyle(pageEl).paddingLeft) || 0);
                      const rr = rail.getBoundingClientRect();
                      const lr = lbl.getBoundingClientRect();
                      const cs = getComputedStyle(lbl);
                      const h = document.getElementById(rows[i].getAttribute('href').slice(1));
                      const c = h.cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove());
                      const want = c.textContent.trim();
                      const ends12 = ticks.every(t => Math.abs((textLeft - t.getBoundingClientRect().right) - 12) <= 1.5);
                      const minTickLeft = Math.min(...ticks.map(t => t.getBoundingClientRect().left));
                      const maxTickRight = Math.max(...ticks.map(t => t.getBoundingClientRect().right));
                      const notCut = lbl.textContent === want && cs.textOverflow !== 'ellipsis'
                          && lbl.scrollWidth <= lbl.clientWidth + 1 && lbl.scrollHeight <= lbl.clientHeight + 1
                          && lr.left >= 0 && lr.right <= innerWidth + 0.5 && lr.top >= 0 && lr.bottom <= innerHeight + 0.5;
                      const opensLeft = !lbl.classList.contains('flip');
                      const dirOk = opensLeft === expectLeft;
                      const clearLines = opensLeft ? (lr.right <= minTickLeft - 6) : (lr.left >= maxTickRight + 10);
                      const clearText = opensLeft ? (lr.right <= textLeft - 12) : true;
                      return {
                        ok: rail.classList.contains('on') && ends12 && notCut && dirOk && clearLines && clearText,
                        ends12, notCut, dirOk, opensLeft, clearLines, clearText,
                        lr: [Math.round(lr.left), Math.round(lr.right)],
                        ticks: [Math.round(minTickLeft), Math.round(maxTickRight)],
                        textLeft: Math.round(textLeft),
                      };
                    }""", [i, expect_left])
                    if not st['ok']:
                        bad.append((i, st))
                check(rc >= 3 and not bad,
                      'T5: mirrored rail %s %d px %s (expect_left=%s, %d checked, bad=%s)' % (mode_label, w, cid, expect_left, rc, bad[:2]))

    check_mirrored_rail(page, 'app', (950, 1240, 1790))

    check(not errors, 'T3 (app): no page errors %s' % errors)
    ctx.close()

    # Web mode: nothing sent, #top unchanged after scrolling, and mirrored rail at 1200 & 1440 px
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
    check_mirrored_rail(page2, 'web', (1200, 1440))
    ctx2.close()


def test_pinned_section(browser):
    ctx = browser.new_context(viewport={'width': 1100, 'height': 850})
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
      window.__app = 1;
      window.__msgs = [];
      window.webkit = {
        messageHandlers: {
          codex: { postMessage: m => window.__msgs.push(m) }
        }
      };
    """)

    go(page, 'dns')
    sec_msgs = lambda: [m for m in page.evaluate('() => window.__msgs') if m.get('type') == 'section']
    heads = page.evaluate("""() => [...document.querySelectorAll('#page h2.s[id]')].map(h => {
      const c = h.cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove());
      return { id: h.id, title: c.textContent.trim(), top: Math.round(h.getBoundingClientRect().top + window.scrollY) };
    })""")
    check(len(heads) >= 4, 'B2: #dns has at least 4 sections (%d)' % len(heads))

    def scroll_past(idx, offset=40):
        # Scroll to the heading's live offset (re-checking once in case a lazy widget above it grew)
        for _ in range(2):
            page.evaluate("""([idx, off]) => {
              const h2 = document.querySelectorAll('#page h2.s[id]')[idx];
              const y = Math.round(h2.getBoundingClientRect().top + window.scrollY + off);
              window.scrollTo({ top: y, behavior: 'instant' });
            }""", [idx, offset])
            page.wait_for_timeout(150)

    # No section at the top of a chapter
    m_top = sec_msgs()
    check(not m_top or m_top[-1]['title'] == '', 'B2: no section at top of chapter (%s)' % m_top)

    # Scroll into section 2 (index 1) -> right title without '#'
    scroll_past(1, 40)
    m_s2 = sec_msgs()
    check(m_s2 and m_s2[-1]['title'] == heads[1]['title'] and '#' not in m_s2[-1]['title'],
          'B2: scrolling into section 2 sends its title (%s vs %r)' % (m_s2[-1] if m_s2 else None, heads[1]['title']))
    count_before_nudge = len(m_s2)
    # Small scroll inside the same section sends no duplicate
    page.evaluate('() => window.scrollTo({ top: window.scrollY + 15, behavior: "instant" })')
    page.wait_for_timeout(100)
    check(len(sec_msgs()) == count_before_nudge, 'B2: unchanged section sends no duplicate message')

    # Scroll into section 3 (index 2) -> right title
    scroll_past(2, 40)
    m_s3 = sec_msgs()
    check(m_s3 and m_s3[-1]['title'] == heads[2]['title'],
          'B2: scrolling into section 3 sends its title (%s vs %r)' % (m_s3[-1] if m_s3 else None, heads[2]['title']))

    # Scroll back into section 2 -> earlier title
    scroll_past(1, 40)
    m_back = sec_msgs()
    check(m_back and m_back[-1]['title'] == heads[1]['title'],
          'B2: scrolling back sends earlier section title (%s vs %r)' % (m_back[-1] if m_back else None, heads[1]['title']))

    # Resize in the same section sends no duplicate now that "left" is gone
    count_before_resize = len(m_back)
    page.set_viewport_size({'width': 1400, 'height': 850})
    page.wait_for_timeout(200)
    m_resized = sec_msgs()
    check(len(m_resized) == count_before_resize and all('left' not in m for m in m_resized),
          'B2: resize in same section sends no duplicate message and omits left (%d -> %d)' % (count_before_resize, len(m_resized)))

    # Metrics with no WebKit inset (viewPt == innerHeight * zoom) vs WebKit inset (viewPt - innerHeight * zoom == barPt)
    page.evaluate('() => window.__setBarMetrics(52, 850, 1)')
    page.wait_for_timeout(100)
    no_inset = page.evaluate("""() => ({
      scrollPad: parseFloat(document.documentElement.style.scrollPaddingTop) || 0,
      h2Top: Math.round(document.querySelectorAll('#page h2.s[id]')[1].getBoundingClientRect().top),
    })""")
    check(no_inset['scrollPad'] >= 70, 'B2: scroll-padding-top clears title bar + fade when WebKit does not inset (%s)' % no_inset)
    # Position section 2 at y = 30 (behind a 52pt title bar when not inset, below it when inset)
    page.evaluate("""() => {
      const h2 = document.querySelectorAll('#page h2.s[id]')[1];
      window.scrollTo({ top: window.scrollY + h2.getBoundingClientRect().top - 30, behavior: 'instant' });
    }""")
    page.wait_for_timeout(100)
    m_behind = sec_msgs()
    check(m_behind and m_behind[-1]['title'] == heads[1]['title'],
          'B2: heading at y=30 is behind 52pt bar when not inset (%s)' % (m_behind[-1] if m_behind else None))
    page.evaluate('() => window.__setBarMetrics(52, 902, 1)')
    page.wait_for_timeout(100)
    m_inset = sec_msgs()
    check(m_inset and m_inset[-1]['title'] == heads[0]['title'],
          'B2: heading at y=30 is below bar when WebKit already inset by 52pt (%s)' % (m_inset[-1] if m_inset else None))

    # Jump check with __setBarMetrics(52, innerHeight, 1) across text, scripting, and dns:
    # jumping to every reachable section names that section at once
    for cid in ('text', 'scripting', 'dns'):
        go(page, cid)
        page.evaluate('() => window.__setBarMetrics(52, window.innerHeight, 1)')
        page.wait_for_timeout(100)
        secs = page.evaluate("""() => [...document.querySelectorAll('#page h2.s[id]')].map(h => {
          const c = h.cloneNode(true); c.querySelectorAll('.anc').forEach(a => a.remove());
          return { id: h.id, title: c.textContent.trim() };
        })""")
        jump_bad = []
        tested = 0
        for s in secs:
            # Scroll heading to its jump target (scrollPaddingTop) directly and wait for any lazy widget above it
            for _ in range(2):
                page.evaluate("""id => {
                  const el = document.getElementById(id);
                  if (el) el.scrollIntoView({ behavior: 'instant' });
                }""", s['id'])
                page.wait_for_timeout(100)
            st = page.evaluate("""id => {
              const el = document.getElementById(id);
              const pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
              const top = el ? el.getBoundingClientRect().top : 9999;
              return { top: Math.round(top), pad: Math.round(pad) };
            }""", s['id'])
            # Leave out sections too close to the end of the page to reach the top
            if st['top'] > st['pad'] + 4:
                continue
            tested += 1
            cur_after_jump = sec_msgs()[-1]['title'] if sec_msgs() else ''
            if cur_after_jump != s['title']:
                jump_bad.append((s['id'], cur_after_jump, s['title'], st))
        check(tested >= 3 and not jump_bad,
              'B2: jump in %s names target section at once (%d tested, bad=%s)' % (cid, tested, jump_bad[:3]))

    # Scroll down through five sections and back up in 20 px steps: once past first heading, title is never empty
    go(page, 'dns')
    page.evaluate('() => window.__setBarMetrics(52, window.innerHeight, 1)')
    page.wait_for_timeout(100)
    sweep = page.evaluate("""async () => {
      const heads = [...document.querySelectorAll('#page h2.s[id]')];
      if (heads.length < 5) return { ok: false, reason: 'fewer than 5 headings' };
      const pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
      const cut = Math.max(52, pad) + 2;
      const lastTitle = () => {
        for (let i = window.__msgs.length - 1; i >= 0; i--) {
          if (window.__msgs[i].type === 'section') return window.__msgs[i].title;
        }
        return '';
      };
      const stepTo = y => new Promise(resolve => {
        let done = false;
        const finish = () => { if (!done) { done = true; resolve(); } };
        window.addEventListener('scroll', () => setTimeout(finish, 0), { once: true });
        window.scrollTo({ top: y, behavior: 'instant' });
        requestAnimationFrame(() => requestAnimationFrame(finish));
      });
      await stepTo(0);
      const topTitle = lastTitle();
      let seenFirst = false;
      const seenDown = new Set();
      const emptyDown = [];
      let y = 0;
      while (true) {
        y += 20;
        const maxY = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
        const clamped = Math.min(y, maxY);
        await stepTo(clamped);
        const t = lastTitle();
        const h0Top = heads[0].getBoundingClientRect().top;
        if (!seenFirst && h0Top <= cut && window.scrollY > 2) seenFirst = true;
        if (seenFirst) {
          if (!t) emptyDown.push({ y: window.scrollY, h0Top: Math.round(h0Top) });
          else seenDown.add(t);
        }
        if ((heads[4].getBoundingClientRect().top <= cut - 100 && seenDown.size >= 5) || clamped >= maxY) break;
      }
      const seenUp = new Set();
      const emptyUp = [];
      for (let uy = Math.floor(window.scrollY / 20) * 20; uy >= 0; uy -= 20) {
        await stepTo(uy);
        const t = lastTitle();
        const h0Top = heads[0].getBoundingClientRect().top;
        if (h0Top <= cut && window.scrollY > 2) {
          if (!t) emptyUp.push({ y: window.scrollY, h0Top: Math.round(h0Top) });
          else seenUp.add(t);
        }
      }
      await stepTo(0);
      const endTitle = lastTitle();
      return {
        ok: topTitle === '' && endTitle === '' && seenDown.size >= 5 && seenUp.size >= 5
            && emptyDown.length === 0 && emptyUp.length === 0,
        topTitle, endTitle,
        downCount: seenDown.size, upCount: seenUp.size,
        emptyDown: emptyDown.slice(0, 3), emptyUp: emptyUp.slice(0, 3),
      };
    }""")
    check(sweep['ok'], 'B2: 20 px scroll sweep down 5 sections and back up never leaves title empty %s' % sweep)

    # None on #contents (special page)
    go(page, 'contents')
    m_contents = sec_msgs()
    check(m_contents and m_contents[-1]['title'] == '',
          'B2: no section on #contents (%s)' % (m_contents[-1] if m_contents else None))

    # Verify headings are NOT position:sticky
    go(page, 'dns')
    sticky = page.evaluate("""() => [...document.querySelectorAll('#page h2.s')].some(h => getComputedStyle(h).position === 'sticky')""")
    check(not sticky, 'B2: h2.s headings are not position:sticky')

    check(not errors, 'B2 (app): no page errors %s' % errors)
    ctx.close()

    # Web mode: nothing sent on scroll or resize
    ctx2 = browser.new_context(viewport={'width': 1280, 'height': 850})
    page2 = ctx2.new_page()
    page2.add_init_script("""
      window.__msgs = [];
      window.webkit = { messageHandlers: { codex: { postMessage: m => window.__msgs.push(m) } } };
    """)
    go(page2, 'dns')
    page2.evaluate('() => window.scrollTo(0, 1500)')
    page2.set_viewport_size({'width': 1440, 'height': 850})
    page2.wait_for_timeout(200)
    web_msgs = page2.evaluate('() => window.__msgs')
    check(web_msgs == [], 'B2: web mode sends no section messages (%s)' % web_msgs)
    ctx2.close()

    # Static checks on Swift files for smooth title bar requirements
    with open(os.path.join(ROOT, 'apple/App/ContentView.swift'), encoding='utf-8') as f:
        cv = f.read()
    with open(os.path.join(ROOT, 'apple/App/BookStore.swift'), encoding='utf-8') as f:
        bs = f.read()
    with open(os.path.join(ROOT, 'apple/App/WebController.swift'), encoding='utf-8') as f:
        wc = f.read()
    nav_start = cv.find('ToolbarItemGroup(placement: .navigation)')
    prim_start = cv.find('ToolbarItemGroup(placement: .primaryAction)')
    fade_start = cv.find('private struct MacToolbarFade')
    nav_group = cv[nav_start:prim_start] if 0 <= nav_start < prim_start else ''
    prim_group = cv[prim_start:fade_start] if 0 <= prim_start < fade_start else ''
    check('Label("Back"' in nav_group and 'Label("Forward"' in nav_group
          and 'if !quiet' not in nav_group and '.opacity(' not in nav_group,
          'Title bar: Back and Forward stay visible and are not inside if !quiet')
    check('if !quiet' in prim_group and 'Label("Sections"' in prim_group and 'Label("Appearance"' in prim_group,
          'Title bar: Sections and Appearance keep if !quiet')
    hide_start = cv.find('private var hideToolbarBackground')
    body_start = cv.find('var body: some View', hide_start)
    hide_prop = cv[hide_start:body_start] if 0 <= hide_start < body_start else ''
    overlay_start = cv.find('private struct MacTitleBarOverlay')
    metrics_start = cv.find('private struct MacTitleBarMetricsView')
    overlay_struct = cv[overlay_start:metrics_start] if 0 <= overlay_start < metrics_start else ''
    check('reduceTransparency' in hide_prop and 'voiceOverEnabled' in hide_prop
          and 'barQuiet' not in hide_prop and 'pinnedSectionTitle' not in hide_prop
          and 'barQuiet' not in overlay_struct and 'pinnedSectionTitle' not in overlay_struct,
          'Title bar: strip and toolbar background do not depend on barQuiet or pinnedSectionTitle')
    check('.navigationSubtitle(store.pinnedSectionTitle.isEmpty ? store.currentSubtitle : store.pinnedSectionTitle)' in cv
          and all(dead not in cv for dead in ('pinnedLayout', 'titleBarTextWidth', 'detailOriginX', 'columnVisibility', 'pageTextLeft'))
          and 'pageTextLeft' not in bs,
          'Title bar: second line uses pinnedSectionTitle fallback and dead overlay layout code is removed')
    check('MacTitleBarOverlay' in cv and '.allowsHitTesting(false)' in cv and '.accessibilityHidden(true)' in cv
          and cv.count('.ignoresSafeArea(edges: [.top, .bottom])') >= 2,
          'B1/B2: ContentView.swift draws non-interactive, VoiceOver-hidden strip with full-height safe-area frame')
    sec_case_start = wc.find('case "section":')
    sec_case = wc[sec_case_start:wc.find('default:', sec_case_start)] if sec_case_start >= 0 else ''
    check('case "section":' in wc and '"left"' not in sec_case and 'setBarMetrics' in wc,
          'B2: WebController.swift handles section messages without left and sends bar metrics')


# Every HTML text on the page whose contrast with its real background is below 4.5:1. SVG text, disabled controls and faded elements are left out.
LOW_CONTRAST = r"""() => {
  const cx = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const memo = {};
  // any CSS colour, color-mix() results included, as [r, g, b, alpha]
  const col = s => {
    if (memo[s]) return memo[s];
    const rgb = s.match(/^rgba?\(([^)]+)\)$/), srgb = s.match(/^color\(srgb ([^)]+)\)$/);
    const p = (rgb || srgb) && (rgb || srgb)[1].split(/[ ,\/]+/).map(Number), k = srgb ? 255 : 1;
    if (p) return memo[s] = [p[0] * k, p[1] * k, p[2] * k, p[3] === undefined ? 1 : p[3]];
    cx.clearRect(0, 0, 1, 1); cx.fillStyle = s; cx.fillRect(0, 0, 1, 1);
    const d = cx.getImageData(0, 0, 1, 1).data;
    return memo[s] = [d[0], d[1], d[2], d[3] / 255];
  };
  const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const lum = c => {
    const f = c.slice(0, 3).map(v => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2];
  };
  const low = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const e = walk.currentNode.parentElement, text = walk.currentNode.data.trim();
    if (!text || !e || e.closest('script,style,noscript,option,svg,.skip,:disabled,[aria-disabled=true]')) continue;
    const range = document.createRange(); range.selectNodeContents(walk.currentNode);
    const box = range.getBoundingClientRect(), cs = getComputedStyle(e);
    if (box.width < 2 || box.height < 2 || cs.visibility !== 'visible') continue;
    const layers = []; let faded = false;
    for (let n = e; n; n = n.parentElement) {
      const s = getComputedStyle(n), b = col(s.backgroundColor);
      if (+s.opacity < 1) faded = true;
      if (b[3] > 0) layers.push(b);
      if (b[3] >= 1) break;
    }
    if (faded) continue;
    const bg = layers.reverse().reduce((under, b) => over(b, under), [255, 255, 255, 1]);
    const a = lum(over(col(cs.color), bg)), b = lum(bg);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    if (ratio < 4.5) low.push(ratio.toFixed(2) + ' ' + e.tagName.toLowerCase() + '.' + e.className + ' "' + text.slice(0, 24) + '"');
  }
  return low;
}"""

# the chapters of docs/ui/REVIEW.md, rows 1 to 7 and 11
CONTRAST_PAGES = ('formats itp-decode hack-blue hack-ssh sec-identity hack-spoof hack-web hack-priv hack-physical ml crypto-collisions cisco '
                  'pipes text system nmap cookies hack-osint httpclient vpn itp-cert code-hello ai-agents xml devtools cloud itp-phone capture').split()


# waits until the colour transitions have ended, at most five seconds
SETTLED = """() => Promise.race([
  Promise.allSettled(document.getAnimations().filter(a => a instanceof CSSTransition).map(a => a.finished)),
  new Promise(done => setTimeout(done, 5000)),
])"""


def test_contrast(browser):
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, color_scheme='light')
    page = ctx.new_page()
    for ch in CONTRAST_PAGES:
        go(page, ch)
        for theme in ('light', 'dark'):
            page.evaluate('t => document.documentElement.setAttribute("data-theme", t)', theme)
            page.evaluate(SETTLED)  # a fixed wait is too short on a busy machine
            low = page.evaluate(LOW_CONTRAST)
            check(not low, 'Contrast: #%s %s has no text below 4.5:1 %s' % (ch, theme, low[:4] or ''))
    ctx.close()
    # with no theme chosen the page follows the system
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page = ctx.new_page()
    for ch in ('itp-decode', 'cisco', 'pipes'):
        go(page, ch)
        low = page.evaluate(LOW_CONTRAST)
        check(not low, 'Contrast: #%s with a dark system has no text below 4.5:1 %s' % (ch, low[:4] or ''))
    ctx.close()


def test_subnav_plain(browser):
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    for ch in ('pipes', 'sdr-signals', 'sdr-decode', 'itp-magic', 'itp-api'):
        go(page, ch)
        text = page.evaluate("() => [...document.querySelectorAll('.subnav a')].map(a => a.textContent)")
        check(text and not [t for t in text if '`' in t], 'Sidebar: #%s section titles have no backticks' % ch)
    go(page, 'html')
    check('data-*' in page.inner_text('.subnav'), 'Sidebar: only backticks are removed, the * of data-* stays')
    page.close()


def test_notes_buttons(browser):
    for width in (390, 768, 1440):
        page = browser.new_page(viewport={'width': width, 'height': 900})
        go(page, 'rf-physics')
        got = page.evaluate("""() => {
          const b = s => document.querySelector('[data-notes="' + s + '"]');
          return { group: b('mark').parentElement === b('list').parentElement && !b('mark').parentElement.querySelector('.notes-where'),
                   top: Math.abs(b('mark').getBoundingClientRect().top - b('list').getBoundingClientRect().top),
                   over: document.documentElement.scrollWidth - innerWidth };
        }""")
        check(got['group'] and got['over'] <= 1 and (width == 390 or got['top'] < 2),
              'Notes: bookmark and list buttons stay together at %d px %s' % (width, got))
        page.close()


def test_paste_phone(browser):
    """On a phone the Paste button covers neither the terminal's prompt nor the text beside any other narrow field."""
    for width in (320, 390):
        page = browser.new_page(viewport={'width': width, 'height': 844})
        go(page, 'practice')
        field = page.locator('.term-ui .in input').first
        field.scroll_into_view_if_needed()
        field.focus()
        page.wait_for_timeout(200)
        got = page.evaluate("""() => {
          const term = document.querySelector('.term-ui'), inp = term.querySelector('.in input');
          const r = e => e.getBoundingClientRect(), b = r(document.querySelector('.paste-btn.on')), i = r(inp);
          const hit = (x, y) => x.left < y.right && x.right > y.left && x.top < y.bottom && x.bottom > y.top;
          return { prompt: hit(b, r(term.querySelector('.in span'))), output: hit(b, r(term.querySelector('.scr'))),
                   inside: b.left >= i.left && b.right <= i.right + 1,
                   room: Math.round(i.width - (parseFloat(getComputedStyle(inp).paddingRight) || 0)),
                   over: document.documentElement.scrollWidth - innerWidth };
        }""")
        check(not got['prompt'] and not got['output'] and got['inside'] and got['room'] >= 160 and got['over'] <= 1,
              'Paste: at %d px the button is inside the terminal input and clear of the prompt %s' % (width, got))
        page.close()
    # a narrow field with a label on its left, no room on its right and a button below
    page = browser.new_page(viewport={'width': 390, 'height': 844})
    go(page, 'practice')
    got = page.evaluate("""async () => {
      const box = document.createElement('div');
      box.style.cssText = 'position:fixed;left:0;right:0;top:300px;display:flex;flex-wrap:wrap;z-index:50';
      box.innerHTML = '<span style="flex:1">a label beside the field</span><input type="text" style="width:120px"><button style="flex:0 0 100%;height:40px">Reset</button>';
      document.body.append(box);
      box.children[1].focus({ preventScroll: true });
      await new Promise(done => setTimeout(done, 200));
      const b = document.querySelector('.paste-btn.on').getBoundingClientRect(), l = box.firstChild.getBoundingClientRect();
      return b.left < l.right && b.right > l.left && b.top < l.bottom && b.bottom > l.top;
    }""")
    check(got is False, 'Paste: the button does not cover the text beside a narrow field')
    page.close()


def test_focus_rings(browser):
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    ring = """s => { const e = document.querySelector(s), c = getComputedStyle(e), p = document.createElement('i');
      p.style.color = 'var(--accent)'; document.body.append(p); const accent = getComputedStyle(p).color; p.remove();
      return [c.outlineStyle, c.outlineWidth, c.outlineColor === accent].join(' '); }"""
    for route, field, box in (('practice', '.term-ui .in input', '.term-ui'), ('devtools', '.wl-in textarea', '.wl-in'),
                              ('c-memory', '.cmem-line[tabindex]', '.cmem-line[tabindex]')):
        go(page, route)
        page.locator(field).first.scroll_into_view_if_needed()
        page.keyboard.press('Shift')  # the ring is for the keyboard, so the page has to see a key first
        page.locator(field).first.focus()
        got = page.evaluate(ring, box)
        check(got == 'solid 2px true', 'Focus: #%s %s has the 2 px accent ring (%s)' % (route, box, got))
    page.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        test_h1_and_rail(browser)
        test_paste(browser)
        test_rfcs(browser)
        test_bar_signal(browser)
        test_pinned_section(browser)
        test_contrast(browser)
        test_subnav_plain(browser)
        test_notes_buttons(browser)
        test_focus_rings(browser)
        test_paste_phone(browser)
        browser.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
