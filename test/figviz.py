#!/usr/bin/env python3
"""Every figure in the book, in light and dark.

A shape with no class and no fill falls back to the SVG default black. This test fails that shape.
Text must reach 4.5 to 1 against what is painted behind it. Needs dist/ served, see test/served.py."""
import json, os, sys
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS = [c['id'] for c in json.load(open(os.path.join(ROOT, 'dist/toc.json'), encoding='utf-8'))['chapters']]
bad = 0

CHECK = '''(index) => {
  const out = [];
  const cv = document.createElement('canvas'), cx = (cv.width = cv.height = 1, cv.getContext('2d', { willReadFrequently: true }));
  const rgba = s => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const lum = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4); return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const alpha = e => { let o = 1; for (; e && e.tagName !== 'svg'; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; };
    const figures = [...document.querySelectorAll('.art, .aws-fig, .dock-fig, .wave-fig')];
  const fig = figures[index];
  const n = index;
  if (fig) {
    const svg = fig.querySelector('svg');
    if (svg) {
    svg.querySelectorAll('rect, circle, ellipse, polygon, path, line').forEach(shape => {
      const fill = getComputedStyle(shape).fill;
      const named = shape.getAttribute('class') || shape.getAttribute('fill') || shape.style.fill;
      if (!named && fill === 'rgb(0, 0, 0)') out.push('figure ' + n + ' has a shape with the default black fill');
    });
    const figBg = rgba(getComputedStyle(fig).backgroundColor);
    const pageBg = rgba(getComputedStyle(document.body).backgroundColor);
    const base = figBg[3] ? over(figBg, pageBg) : pageBg;
    svg.querySelectorAll('text').forEach(t => {
      t.scrollIntoView({ block: 'center', inline: 'nearest' });
      const r = t.getBoundingClientRect();
      if (r.width < 1 || r.height < 1) return;
      let worst = 99;
      for (const q of [0.2, 0.5, 0.8]) {
        const x = r.left + r.width * q, y = r.top + r.height * 0.55;
        if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) { worst = 0; continue; }
        let bg = base;
        for (const e of document.elementsFromPoint(x, y).reverse()) {
          if (!svg.contains(e) || ['svg', 'text', 'g'].includes(e.tagName) || !(t.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_PRECEDING)) continue;
          const fill = getComputedStyle(e).fill;
          if (fill && fill !== 'none') { const c = rgba(fill); c[3] *= alpha(e); bg = over(c, bg); }
        }
        const fg = rgba(getComputedStyle(t).fill); fg[3] *= alpha(t);
        const a = lum(over(fg, bg)), b = lum(bg);
        worst = Math.min(worst, (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05));
      }
      if (worst < 4.5) out.push('figure ' + n + ' text hard to read, ' + worst.toFixed(1) + ' to 1: ' + t.textContent);
    });
    }
  }
  return { figures: figures.length, problems: out };
}'''


def check(ok, what):
    global bad
    bad += not ok
    if not ok:
        print('FAIL', what)


def main():
    seen = 0
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page(viewport={'width': 1280, 'height': 900}, reduced_motion='reduce')
        for theme in ('light', 'dark'):
            page.goto(BASE + 'welcome')
            page.evaluate('theme => document.documentElement.setAttribute("data-theme", theme)', theme)
            for chapter in CHAPTERS:
                page.goto(BASE + chapter)
                page.wait_for_timeout(200)
                page.evaluate('theme => document.documentElement.setAttribute("data-theme", theme)', theme)
                figures = page.locator('.art, .aws-fig, .dock-fig, .wave-fig')
                count = figures.count()
                seen += count
                for index in range(count):
                    fig = figures.nth(index)
                    fig.scroll_into_view_if_needed()
                    # opening pictures pause at the first animation frame until the page marks them on
                    fig.evaluate('el => el.classList.add("on")')
                    page.wait_for_function('''index => {
                      const fig = document.querySelectorAll('.art, .aws-fig, .dock-fig, .wave-fig')[index];
                      return fig && [...fig.querySelectorAll('text')].every(t => parseFloat(getComputedStyle(t).opacity) > 0.95);
                    }''', arg=index, timeout=3000)
                    got = page.evaluate(CHECK, index)
                    for problem in got['problems']:
                        check(False, theme + ' ' + chapter + ': ' + problem)
        browser.close()
    check(seen > 0, 'the book has figures')
    print('figures checked', seen, 'problems', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
