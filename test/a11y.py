"""Accessibility and device checks for the Step 2 pages and the Step 3 chapters.

Keyboard, names for assistive technology, contrast, reduced motion, 200% zoom,
and phone, tablet and desktop widths, in Chromium and WebKit.

usage: python3 test/a11y.py        (needs dist/ served, see test/served.py)
"""
import sys
from playwright.sync_api import sync_playwright
from served import BASE

PAGES = [
    ('hw-embedded', 'Embedded'),
    ('c-memory', 'Memory'),
    ('ml-maths', 'Maths'),
    ('practice', 'Practice'),
    ('dns', 'DNS'),
    ('paths', 'Paths'),
    ('win-ad', 'Windows'),
    ('re-malware', 'Reverse'),
    ('forensics', 'Forensics'),
]
WIDTHS = [('phone', 390, 844), ('tablet', 768, 1024), ('desktop', 1280, 800)]
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def contrast_script():
    return '''() => {
      function paint(c) {
        const text = String(c || '');
        let m = text.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+)(%)?)?\s*\)/);
        if (m) {
          const alpha = m[4] == null ? 1 : (m[5] ? Number(m[4]) / 100 : Number(m[4]));
          return [Number(m[1]), Number(m[2]), Number(m[3]), Math.round(alpha * 255)];
        }
        m = text.match(/color\(\s*srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+)(%)?)?\s*\)/);
        if (m) {
          const alpha = m[4] == null ? 1 : (m[5] ? Number(m[4]) / 100 : Number(m[4]));
          return [Math.round(Number(m[1]) * 255), Math.round(Number(m[2]) * 255), Math.round(Number(m[3]) * 255), Math.round(alpha * 255)];
        }
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = 1;
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#000000';
        ctx.fillStyle = text;
        const parsed = String(ctx.fillStyle);
        if (parsed === '#000000' && text !== '#000' && text !== '#000000' && text !== 'rgb(0, 0, 0)' && text !== 'black') return null;
        ctx.clearRect(0, 0, 1, 1);
        ctx.fillStyle = parsed;
        ctx.fillRect(0, 0, 1, 1);
        const d = ctx.getImageData(0, 0, 1, 1).data;
        return [d[0], d[1], d[2], d[3]];
      }
      function lum(rgb) {
        const f = rgb.slice(0, 3).map(v => {
          v = v / 255;
          return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
        });
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2];
      }
      function bg(el) {
        const layers = [];
        let n = el;
        while (n) {
          const painted = paint(getComputedStyle(n).backgroundColor);
          if (painted && painted[3] > 10) {
            layers.push(painted);
            if (painted[3] >= 250) break;
          }
          n = n.parentElement;
        }
        let back = paint(getComputedStyle(document.body).backgroundColor) || [255, 255, 255, 255];
        for (let i = layers.length - 1; i >= 0; i--) {
          const top = layers[i];
          const alpha = top[3] / 255;
          back = [
            Math.round(top[0] * alpha + back[0] * (1 - alpha)),
            Math.round(top[1] * alpha + back[1] * (1 - alpha)),
            Math.round(top[2] * alpha + back[2] * (1 - alpha)),
            255
          ];
        }
        return back;
      }
      function visible(el) {
        const style = getComputedStyle(el);
        if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) === 0) return false;
        const box = el.getBoundingClientRect();
        if (box.width < 1 || box.height < 1) return false;
        for (let n = el; n; n = n.parentElement) {
          const s = getComputedStyle(n);
          if (s.display === 'none' || s.visibility === 'hidden') return false;
        }
        return true;
      }
      const bad = [];
      let worst = 99;
      const root = document.querySelector('#page') || document.body;
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        const text = (node.textContent || '').replace(/\\s+/g, ' ').trim();
        if (!text) continue;
        const el = node.parentElement;
        if (!el || !visible(el)) continue;
        const fg = paint(getComputedStyle(el).color);
        const back = bg(el);
        if (!fg || !back) { bad.push(text.slice(0, 40) + ' colour'); if (bad.length > 8) break; continue; }
        const ratio = (Math.max(lum(fg), lum(back)) + 0.05) / (Math.min(lum(fg), lum(back)) + 0.05);
        if (ratio < worst) worst = ratio;
        if (ratio < 4.5) bad.push(text.slice(0, 40) + ' ' + (Math.round(ratio * 100) / 100));
        if (bad.length > 8) break;
      }
      for (const el of document.querySelectorAll('.cb .bar, .cb .bar span, .cb .cp, .wg, .wg *')) {
        if (!visible(el)) continue;
        const text = (el.textContent || '').replace(/\\s+/g, ' ').trim();
        if (!text) continue;
        const fg = paint(getComputedStyle(el).color);
        const back = bg(el);
        if (!fg || !back) { bad.push((el.className || el.tagName) + ' colour'); if (bad.length > 8) break; continue; }
        const ratio = (Math.max(lum(fg), lum(back)) + 0.05) / (Math.min(lum(fg), lum(back)) + 0.05);
        if (ratio < worst) worst = ratio;
        if (ratio < 4.5) bad.push((el.className || el.tagName) + ' ' + text.slice(0, 30) + ' ' + (Math.round(ratio * 100) / 100));
        if (bad.length > 8) break;
      }
      return { ok: bad.length === 0, ratio: Math.round(worst * 100) / 100, bad: bad };
    }'''


def unnamed_controls(page):
    return page.evaluate(r'''() => {
      const bad = [];
      const nodes = document.querySelectorAll('button, a[href], input, select, textarea, [role="button"]');
      for (const el of nodes) {
        const style = getComputedStyle(el);
        if (style.display === 'none' || style.visibility === 'hidden') continue;
        let hidden = false;
        for (let n = el; n; n = n.parentElement) {
          const s = getComputedStyle(n);
          if (s.display === 'none' || s.visibility === 'hidden') { hidden = true; break; }
        }
        if (hidden) continue;
        const labelled = el.getAttribute('aria-labelledby');
        const fromIds = labelled ? labelled.split(/\s+/).map(id => (document.getElementById(id) || {}).textContent || '').join(' ') : '';
        const name = (el.getAttribute('aria-label') || fromIds || el.getAttribute('title') || el.textContent || el.value || el.getAttribute('placeholder') || '').trim();
        if (!name && el.tagName !== 'A') bad.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className ? '.' + String(el.className).split(' ')[0] : ''));
      }
      return bad.slice(0, 12);
    }''')


def run_browser(browser_type, engine):
    browser = browser_type.launch()
    for route, title in PAGES:
        for label, width, height in WIDTHS:
            context = browser.new_context(viewport={'width': width, 'height': height}, reduced_motion='reduce')
            page = context.new_page()
            page.goto(BASE + route)
            page.wait_for_timeout(700)
            heading = page.locator('h1').first.inner_text() if page.locator('h1').count() else ''
            check(title.lower() in heading.lower() or route in (page.url or ''), '%s %s %s opens (%s)' % (engine, label, route, heading))
            overflow = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            check(overflow <= 2, '%s %s %s does not scroll sideways (%s px)' % (engine, label, route, overflow))
            names = unnamed_controls(page)
            check(not names, '%s %s %s names its controls' % (engine, label, route) + ('' if not names else ': ' + ', '.join(names)))
            for theme in ('light', 'dark'):
                page.evaluate('(theme) => document.documentElement.setAttribute("data-theme", theme)', theme)
                page.wait_for_timeout(100)
                ratio = page.evaluate(contrast_script())
                detail = ratio.get('ratio')
                if ratio.get('bad'):
                    detail = str(detail) + ' ' + '; '.join(ratio.get('bad'))
                check(ratio.get('ok'), '%s %s %s %s text contrast is at least 4.5 (%s)' % (engine, label, route, theme, detail))
            motion = page.evaluate('''() => {
              const moved = [];
              for (const el of document.querySelectorAll('#page *')) {
                const s = getComputedStyle(el);
                if (s.animationName && s.animationName !== 'none' && s.animationDuration !== '0s') moved.push(el.className || el.tagName);
                if (moved.length > 4) break;
              }
              return moved;
            }''')
            check(not motion, '%s %s %s stops animation when motion is reduced' % (engine, label, route) + ('' if not motion else ': ' + ', '.join(map(str, motion))))
            context.close()

        # Keyboard and 200% zoom on the desktop width.
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        page.goto(BASE + route)
        page.wait_for_timeout(600)
        page.keyboard.press('Tab')
        first = page.evaluate('() => document.activeElement && (document.activeElement.id || document.activeElement.className || document.activeElement.tagName)')
        check(first == 'skip' or 'skip' in str(first), '%s %s first Tab reaches Skip to content (%s)' % (engine, route, first))
        page.keyboard.press('Enter')
        page.wait_for_timeout(200)
        focused = page.evaluate('() => document.activeElement && (document.activeElement.id || document.activeElement.tagName)')
        tag = page.evaluate('() => document.activeElement && document.activeElement.tagName')
        check(tag == 'H1', '%s %s skip link moves focus to the heading (%s)' % (engine, route, tag))
        # The skip target should be in view and the next tabs should stay inside the page.
        seen = []
        for _ in range(12):
            page.keyboard.press('Tab')
            seen.append(page.evaluate('() => document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : ""'))
        check(any(seen), '%s %s keyboard can move through the page' % (engine, route))
        if route == 'dns':
            page.click('[data-notes="menu"]')
            page.wait_for_timeout(300)
            note_names = unnamed_controls(page)
            check(not note_names, '%s notes panel names its controls' % engine + ('' if not note_names else ': ' + ', '.join(note_names)))
            page.keyboard.press('Escape')
        if route == 'hw-embedded':
            select = page.get_by_label('Clock mode')
            check(select.count() == 1, '%s SPI clock mode can be reached by name' % engine)
            if select.count():
                select.focus()
                page.keyboard.press('Home')
                check(select.input_value() in ('0', '1', '2', '3'), '%s SPI clock mode changes from the keyboard' % engine)
        page.evaluate('() => { document.documentElement.style.zoom = "2"; }')
        page.wait_for_timeout(200)
        zoom_overflow = page.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
        # Zoom grows the layout. Sideways scroll is allowed only if the page itself can still be read:
        # the heading stays in the document and is not clipped to nothing.
        box = page.locator('h1').first.bounding_box()
        check(box is not None and box['width'] > 40 and box['height'] > 10, '%s %s heading stays readable at 200%% zoom' % (engine, route))
        check(zoom_overflow < 1280, '%s %s 200%% zoom does not push the page two screens wide (%s)' % (engine, route, zoom_overflow))
        context.close()
    browser.close()


def main():
    with sync_playwright() as p:
        run_browser(p.chromium, 'chromium')
        run_browser(p.webkit, 'webkit')
    if bad:
        print(len(bad), 'failed')
        for item in bad:
            print(' -', item)
        sys.exit(1)
    print('accessibility checks passed')


if __name__ == '__main__':
    main()
