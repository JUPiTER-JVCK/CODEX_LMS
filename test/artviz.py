#!/usr/bin/env python3
"""The opening pictures of the data, AI, security and project chapters (widget art; scenes in src/ws-9-art-*.js, captions in
data/placements.json).
Needs the built page on http://localhost:8765. Every caption has a scene and the other way round; in both themes a scene draws without
broken numbers, its text stays inside the frame and off other text; each picture stands before the first heading of its chapter;
nothing moves for readers who asked for less motion, or while the picture is out of sight. --shots DIR stores a sheet per theme."""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPS = json.load(open(os.path.join(ROOT, 'data/placements.json'), encoding='utf-8'))['art']
PARTS = {c['id']: c['part'] for c in json.load(open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8'))['chapters']}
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
    const d = document.createElement('div'); d.className = 'dom-' + (parts[id] === 'proj' ? 'found' : parts[id]);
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
        for line in pg.evaluate(DRAW, [CAPS, PARTS]):
            check(False, scheme + ': ' + line)
        moving = pg.evaluate("document.getAnimations().filter(a => a.effect.target.closest('.art')).length")
        check(moving == 0, scheme + ': %d animations although the reader asked for less motion' % moving)
        if SHOTS:
            pg.locator('#artsheet').screenshot(path=os.path.join(SHOTS, 'art-%s.png' % scheme))
        check(not errs, 'page errors: ' + '; '.join(errs))
        ctx.close()
    # in the chapters: one picture, after the introduction, and quiet while nobody sees it
    pg = b.new_page(viewport={'width': 1100, 'height': 900})
    for ident, colour in (('sql', '--c-data'), ('ai-rag', '--c-ai'), ('crypto', '--c-sec'), ('defend', '--c-sec'), ('pr-siem', '--c-found'), ('itp-triage', '--c-found')):
        pg.goto('http://localhost:8765/index.html#' + ident)
        pg.wait_for_function("id => location.hash === '#' + id && document.querySelectorAll('main .art').length === 1", arg=ident)
        where = pg.evaluate("(() => { const a = document.querySelector('main .art'), h = document.querySelector('main h2'); return a.compareDocumentPosition(h) & Node.DOCUMENT_POSITION_FOLLOWING ? 'before' : 'after'; })()")
        check(where == 'before', ident + ': the picture is not before the first heading')
        same = pg.evaluate("c => { const probe = document.createElement('i'); probe.style.color = 'var(' + c + ')'; document.body.append(probe); const want = getComputedStyle(probe).color; probe.remove(); return getComputedStyle(document.querySelector('main .art .a')).fill === want; }", colour)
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
    b.close()
print(len(CAPS), 'opening pictures; problems:', bad)
sys.exit(1 if bad else 0)
