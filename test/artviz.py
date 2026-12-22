#!/usr/bin/env python3
"""The opening pictures of the chapters (widget art; scenes in src/ws-9-art-*.js, captions in data/placements.json).
Needs the built page on http://localhost:8765. Every caption has a scene and the other way round; in both themes a scene draws without
broken numbers, its text stays inside the frame, off other text and readable against what is painted behind it (4.5 to 1); each picture
stands before the first heading of its chapter in the colour of its part; nothing moves for readers who asked for less motion, or while
the picture is out of sight. --shots DIR stores the pictures, twelve to a sheet."""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPS = json.load(open(os.path.join(ROOT, 'data/placements.json'), encoding='utf-8'))['art']
PARTS = {c['id']: c['part'] for c in json.load(open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8'))['chapters']}
COLOUR = {'start': 'found', 'proj': 'found', 'rf': 'net'}  # parts that share the colour of another one, as in src/engine.js
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
bad = 0


def check(ok, what):
    global bad
    bad += not ok
    if not ok:
        print('FAIL', what)


DRAW = '''([caps, parts]) => {
  const old = document.querySelector('#artsheet'); if (old) old.remove();
  const sheet = document.createElement('main'), out = []; sheet.id = 'artsheet';
  sheet.style.cssText = 'position:absolute;left:0;top:0;z-index:99;width:1560px;display:grid;grid-template-columns:1fr 1fr;gap:10px;background:var(--bg)';
  document.body.append(sheet);
  for (const [id, cap] of Object.entries(caps)) {
    const d = document.createElement('div'); d.className = 'dom-' + parts[id];
    const f = window.__widgets.art({ id, cap }); f.classList.add('on'); d.append(f); sheet.append(d);
    const svg = f.querySelector('svg'), s = svg.getBoundingClientRect(), seen = [];
    if (/NaN|undefined|Infinity/.test(f.innerHTML)) out.push(id + ': a number is broken');
    if (svg.querySelectorAll('*').length < 12) out.push(id + ': hardly anything drawn');
    if (f.querySelector('figcaption').textContent !== cap || svg.getAttribute('aria-label') !== cap) out.push(id + ': caption');
    for (const t of svg.querySelectorAll('text')) {
      const r = t.getBoundingClientRect();
      if (r.left < s.left - 1 || r.right > s.right + 1 || r.top < s.top - 1 || r.bottom > s.bottom + 1) out.push(id + ': text outside the frame: ' + t.textContent);
      if (parseFloat(getComputedStyle(t).fontSize) < 11) out.push(id + ': text too small: ' + t.textContent);
      for (const q of seen) { const w = Math.min(r.right, q.r.right) - Math.max(r.left, q.r.left), h = Math.min(r.bottom, q.r.bottom) - Math.max(r.top, q.r.top); if (w > 2 && h > 5) out.push(id + ': "' + t.textContent + '" lies on "' + q.t + '"'); }
      seen.push({ r, t: t.textContent });
    }
  }
  return out;
}'''

# contrast of every text against the shapes that lie behind it, mixed the way the browser paints them
CONTRAST = '''([caps, parts]) => {
  const out = [], cv = document.createElement('canvas'), cx = (cv.width = cv.height = 1, cv.getContext('2d', { willReadFrequently: true }));
  const rgba = s => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const lum = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4); return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const alpha = e => { let o = 1; for (; e && e.tagName !== 'svg'; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; };
  const sheet = document.createElement('main'); sheet.style.cssText = 'position:fixed;left:0;top:0;width:760px;z-index:9999;background:var(--bg)'; document.body.append(sheet);
  for (const [id, cap] of Object.entries(caps)) {
    const d = document.createElement('div'); d.className = 'dom-' + parts[id];
    const f = window.__widgets.art({ id, cap }); f.classList.add('on'); f.style.margin = '0'; d.append(f); sheet.replaceChildren(d);
    const svg = f.querySelector('svg'), base = rgba(getComputedStyle(f).backgroundColor);
    for (const t of svg.querySelectorAll('text')) {
      const r = t.getBoundingClientRect(); let worst = 99;
      for (const q of [0.12, 0.5, 0.88]) {
        let bg = base;
        for (const e of document.elementsFromPoint(r.left + r.width * q, r.top + r.height * 0.55).reverse()) {
          if (!svg.contains(e) || ['svg', 'text', 'g'].includes(e.tagName) || !(t.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_PRECEDING)) continue;
          const fill = getComputedStyle(e).fill; if (fill !== 'none') { const c = rgba(fill); c[3] *= alpha(e); bg = over(c, bg); }
        }
        const fg = rgba(getComputedStyle(t).fill); fg[3] *= alpha(t); const a = lum(over(fg, bg)), b = lum(bg);
        worst = Math.min(worst, (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05));
      }
      if (worst < 4.5) out.push(id + ': hard to read, ' + worst.toFixed(1) + ' to 1: ' + t.textContent);
    }
  }
  sheet.remove(); return out;
}'''

with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ('light', 'dark'):
        ctx = b.new_context(viewport={'width': 1560, 'height': 1000}, color_scheme=scheme, reduced_motion='reduce')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://localhost:8765/index.html#ai-transformer')
        pg.wait_for_selector('.art')
        scenes = pg.evaluate('Object.keys(window.__art.SC)')
        check(sorted(scenes) == sorted(CAPS), 'scenes and captions differ: ' + ', '.join(sorted(set(scenes) ^ set(CAPS))))
        for line in pg.evaluate(DRAW, [CAPS, PARTS]) + pg.evaluate(CONTRAST, [CAPS, PARTS]):
            check(False, scheme + ': ' + line)
        moving = pg.evaluate("document.getAnimations().filter(a => a.effect.target.closest('.art')).length")
        check(moving == 0, scheme + ': %d animations although the reader asked for less motion' % moving)
        for k in range(0, len(CAPS) if SHOTS else 0, 12):
            pg.evaluate(DRAW, [dict(list(CAPS.items())[k:k + 12]), PARTS])
            pg.locator('#artsheet').screenshot(path=os.path.join(SHOTS, 'art-%s-%02d.png' % (scheme, k // 12 + 1)))
        check(not errs, 'page errors: ' + '; '.join(errs))
        ctx.close()
    # in the chapters: one picture, after the introduction, and quiet while nobody sees it
    pg = b.new_page(viewport={'width': 1100, 'height': 900})
    # one chapter of every part that has pictures
    firsts = {}
    for ident in CAPS:
        firsts.setdefault(PARTS[ident], ident)
    for ident, colour in [(i, '--c-' + COLOUR.get(p, p)) for p, i in firsts.items()] + [('itp-triage', '--c-found')]:
        pg.goto('http://localhost:8765/index.html#' + ident)
        pg.wait_for_function("id => location.hash === '#' + id && document.querySelectorAll('main .art').length === 1", arg=ident)
        where = pg.evaluate("(() => { const a = document.querySelector('main .art'), h = document.querySelector('main h2'); return a.compareDocumentPosition(h) & Node.DOCUMENT_POSITION_FOLLOWING ? 'before' : 'after'; })()")
        check(where == 'before', ident + ': the picture is not before the first heading')
        same = pg.evaluate("c => getComputedStyle(document.querySelector('main .art')).getPropertyValue('--a').trim() === getComputedStyle(document.documentElement).getPropertyValue(c).trim()", colour)
        check(same, ident + ': the picture does not have the colour of its part')
    pg.goto('http://localhost:8765/index.html#ai-rag')
    pg.wait_for_selector('main .art')
    pg.locator('main .art').scroll_into_view_if_needed()
    pg.wait_for_function("document.querySelector('main .art').classList.contains('on')")
    pg.evaluate('window.scrollTo(0, document.body.scrollHeight)')
    pg.wait_for_function("!document.querySelector('main .art').classList.contains('on')")
    pg.set_viewport_size({'width': 390, 'height': 800})
    pg.goto('http://localhost:8765/index.html#ai-agents')
    pg.wait_for_selector('main .art')
    check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'a picture makes the page wider than a phone')
    check(pg.evaluate("Math.min(...[...document.querySelectorAll('main .art text')].map(t => t.getBoundingClientRect().height)) >= 10"), 'the labels are too small on a phone')
    b.close()
print(len(CAPS), 'opening pictures; problems:', bad)
sys.exit(1 if bad else 0)
