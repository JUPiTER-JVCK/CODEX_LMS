"""Browser tests for the labs of the data, AI, security and project chapters (src/ws-9-nn.js, -gpt, -stats, -rag, -ai-d,
-secviz, -poster, -polybuild, -diffuse, -projects, -climate). The SQL workbench has test/sqlviz.py, the Apex labs test/apexviz.py.

Each lab is found in its chapter, driven with clicks and sliders, and its answer is compared with one computed here or known
from theory. Then every chapter is opened in both themes and on a 390 px screen; the console must stay clean and nothing may
be requested from outside.

usage: python3 test/studioviz.py [case ...]      (needs dist/ served on http://localhost:8765)
"""
import io, json, math, os, re, sys, tempfile, zipfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://localhost:8765/index.html#'
problems = []


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok:
        problems.append(text)


def lab(page, chapter, name, nth=0):
    if not page.url.endswith('#' + chapter):
        page.goto(BASE + chapter)
        page.wait_for_timeout(500)
    w = page.locator('.wmount[data-w="%s"]' % name).nth(nth)
    w.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    return w


def press(l, name, times=1):
    for _ in range(times):
        l.get_by_role('button', name=name, exact=True).first.click()
    l.page.wait_for_timeout(80)


def slide(l, name, value):
    l.get_by_label(name, exact=True).first.evaluate('(e, v) => { e.value = v; e.dispatchEvent(new Event("input", {bubbles: true})); }', str(value))
    l.page.wait_for_timeout(80)


def tile(l, name):
    return l.locator('.vz-tile').filter(has_text=name).first.locator('b').inner_text()


def number(text):
    m = re.search(r'-?\d*\.?\d+', text.replace(',', '').replace('−', '-'))
    return float(m[0]) if m else 0.0


# ---------------------------------------------------------------- data
def statistics(p):
    clt = lab(p, 'stats', 'statsim', 0)
    slide(clt, 'Sample size', 25)
    press(clt, 'Take 1,000', 3)
    spread, theory = number(tile(clt, 'pread')), number(clt.locator('.vz-tile b').last.inner_text())
    expect(abs(spread / theory - 1) < 0.08, 'averages of 25: the spread %.2f is close to the predicted %.2f' % (spread, theory))
    ci = lab(p, 'stats', 'statsim', 1)
    ci.get_by_role('button', name=re.compile('^(Bell|Normal|Even|Uniform)')).first.click()
    slide(ci, 'Sample size', 60)
    press(ci, 'Run 50', 20)
    miss = float(re.search(r'\(([\d.]+)%\)', tile(ci, 'miss'))[1])
    expect(3 <= miss <= 8, '1,000 intervals of 95%%: %.1f%% miss the truth' % miss)
    ab = lab(p, 'stats', 'statsim', 2)
    slide(ab, 'B is better by', 0)
    press(ab, 'Run 1,000', 2)
    once = number(tile(ab, 'Called significant'))
    ab.get_by_label('Look after every tenth').check()
    press(ab, 'Run 1,000', 2)
    peeked = number(tile(ab, 'Called significant'))
    expect(2 <= once <= 9 and peeked > 2 * once, 'no real difference: %.1f%% false alarms, and %.1f%% when somebody looks ten times' % (once, peeked))


def network(p):
    line = lab(p, 'ml-linear', 'nnplay')
    press(line, 'One pass', 30)
    expect(number(tile(line, 'Held-out points right')) >= 95, 'two groups: a straight line separates them')
    line.get_by_role('button', name='Ring').click()
    press(line, 'One pass', 40)
    expect(number(tile(line, 'Held-out points right')) < 85, 'a ring: a straight line cannot')
    ring = lab(p, 'ml-neural', 'nnplay')
    press(ring, 'Train')
    p.wait_for_timeout(6000)
    press(ring, 'Pause')
    expect(number(tile(ring, 'Held-out points right')) >= 93, 'three neurons solve the ring: ' + tile(ring, 'Held-out points right'))


def digits(p):
    l = lab(p, 'ml-neural', 'digits')
    p.wait_for_timeout(1500)
    expect(l.locator('canvas').count() >= 2, 'the pad and the pictures of the layers are drawn')
    box = l.locator('canvas').first.bounding_box()
    x, y, w, h = box['x'], box['y'], box['width'], box['height']
    p.mouse.move(x + w * .5, y + h * .15); p.mouse.down(); p.mouse.move(x + w * .5, y + h * .85, steps=14); p.mouse.up()
    p.wait_for_timeout(500)
    say = l.locator('.vz-note[role=status]').first.inner_text()
    expect('1' in say, 'a vertical stroke is read as a one: ' + say[:80])


def climate(p):
    l = lab(p, 'pr-climate', 'stripes')
    data = json.load(open(os.path.join(ROOT, 'labs/projects/climate/years.json'), encoding='utf-8'))
    press(l, 'Last 50 years')
    shown = number(tile(l, 'Per decade'))
    args = json.loads(p.locator('.wmount[data-w="stripes"]').get_attribute('data-args') or '{}') or None
    st = (args or {}).get('stations', [None])[0]
    if st:
        last = max(i for i, v in enumerate(st['t']) if v is not None)
        pts = [(i, v) for i, v in enumerate(st['t']) if v is not None and i > last - 50]
        mx, my = (sum(c) / len(pts) for c in zip(*pts))
        slope = 10 * sum((a - mx) * (b - my) for a, b in pts) / sum((a - mx) ** 2 for a, _ in pts)
        expect(abs(slope - shown) < 0.02, 'the trend per decade is the least-squares slope: %.3f and %.2f' % (slope, shown))
    expect(len(data) == 6, 'six stations')
    press(l, 'Fool me: the coldest 15 years')
    expect(number(tile(l, 'Per decade')) < shown, 'a chosen stretch of 15 years shows less than the last 50')


# ---------------------------------------------------------------- AI
def transformer(p):
    l = lab(p, 'ai-transformer', 'tinygpt')
    p.wait_for_function("() => { const b = document.querySelector('.wmount[data-w=tinygpt] .gp-strip'); return b && b.childElementCount > 2 }", timeout=20000)
    before = l.locator('.gp-strip button').count()
    press(l, 'Add one token', 3)
    p.wait_for_timeout(500)
    expect(l.locator('.gp-strip button').count() == before + 3, 'three tokens were added')
    slide(l, 'Temperature', 0)
    first = l.locator('.gp-next li code').first.inner_text()
    text = l.locator('textarea').input_value()
    press(l, 'Add one token')
    p.wait_for_timeout(300)
    expect(l.locator('textarea').input_value().startswith(text) and len(first) > 0, 'at temperature 0 the text only grows at its end')
    shares = [number(t) for t in l.locator('.gp-next li b').all_inner_texts()]
    expect(shares == sorted(shares, reverse=True) and sum(shares) <= 101, 'the next tokens are sorted, and their shares do not exceed 100%')
    loss = lab(p, 'ai-transformer', 'gptloss')
    p.wait_for_timeout(500)
    end = number(tile(loss, 'Loss, unseen text'))
    said = loss.locator('.gp-said').inner_text()
    slide(loss, 'Step', 0)
    start = number(tile(loss, 'Loss, unseen text'))
    expect(start > 5 and end < 3.2 and abs(int(tile(loss, 'Same as choosing')[5:]) / math.exp(start) - 1) < 0.01, 'the loss falls from %.2f to %.2f' % (start, end))
    expect('steps' in said and len(said) > 60, 'the model’s own words are shown for the last step')


def memory(p):
    l = lab(p, 'ai-inference', 'llmfit')
    r = p.evaluate("() => { const f = window.__llmfit('8', 4.5, 8192, 1, 100); return [f.weights, f.kv, f.speed]; }")
    expect(abs(r[0] - 8e9 * 4.5 / 8) < 1 and r[1] > 0 and abs(r[2] - 100e9 / (r[0] + r[1])) < 0.01, 'eight billion weights at 4.5 bits are 4.5 GB; the speed is bandwidth divided by what is read')
    small = tile(l, 'Memory needed')
    slide(l, 'Context', 17)
    slide(l, 'Chats at once', 32)
    expect(number(tile(l, 'Memory needed')) > number(small) and 'does not fit' in tile(l, 'Speed limit'), 'long contexts for 32 people do not fit into the first machine')


def retrieval(p):
    l = lab(p, 'ai-rag', 'ragbench')
    p.wait_for_function("() => document.querySelector('.wmount[data-w=ragbench] table')", timeout=10000)
    rows = [r.locator('td, th').all_inner_texts() for r in l.locator('table tbody tr').all()]
    hits = {r[0]: number(r[1]) for r in rows}
    quiet = {r[0]: r[4] for r in rows}
    expect(hits['Meaning'] > hits['Both'] > hits['Words'] and quiet['Words'] == 'yes', 'here the meaning finds most and only the words know when to be quiet: %s' % hits)
    l.locator('.rg-own').fill('battery lasts minutes')
    p.wait_for_timeout(200)
    expect('Not available' in l.inner_text(), 'for a question of your own only the words are compared')
    c = lab(p, 'ai-rag', 'chunker')
    press(c, 'Paragraphs')
    expect(number(tile(c, 'Pieces')) == 4 and number(tile(c, 'whole answer')) >= 1, 'cut at paragraphs, the answer stays in one of four pieces')
    press(c, 'Every n words')
    slide(c, 'Overlap', 0)
    whole = {}
    for n in (10, 120):
        slide(c, 'Piece size', n)
        whole[n] = number(tile(c, 'whole answer'))
    expect(whole[10] == 0 and whole[120] >= 1, 'pieces of ten words never hold the answer, pieces of 120 do')


def injection(p):
    l = lab(p, 'ai-security', 'injectlab')
    r = p.evaluate("""() => { const { play, ATTACKS, DEFENCES } = window.__inject, leaks = on => Object.keys(ATTACKS).filter(a => play(a, new Set(on)).leak);
      return { none: leaks([]), model: leaks(DEFENCES.filter(d => d[2] === 'model').map(d => d[0])), code: leaks(['allow', 'render']) }; }""")
    expect(len(r['none']) == 4 and r['model'] and not r['code'], 'without defences all four attacks succeed, with the model’s own only %s, with two rules in code none' % r['model'])
    for name in ('Let send_mail reach only', 'Do not load pictures'):
        l.get_by_label(re.compile(name)).check()
    p.wait_for_timeout(100)
    expect(tile(l, 'Attacks that get through').startswith('0'), 'the tile says the same: ' + tile(l, 'Attacks that get through'))


def sequences(p):
    for chapter in ('ai-mcp', 'sec-identity', 'pr-ca'):
        l = lab(p, chapter, 'seqview')
        for _ in range(3):
            l.get_by_label('Next step').click()
        expect(len(l.inner_text()) > 150 and l.locator('svg, .sq, .nv-seq').count() >= 1, chapter + ': the messages can be stepped through')


def diffusion(p):
    l = lab(p, 'ai-images', 'diffuse')
    l.locator('select').first.select_option('0')
    slide(l, 'Guidance', 3)
    slide(l, 'Steps', 12)
    press(l, 'Generate')
    p.wait_for_timeout(5000)
    a, b = (int(x) for x in re.findall(r'\d+', tile(l, 'First group')))
    expect(a > 9 * max(1, b) or b == 0, 'with the prompt “first group” the points land there: %d and %d' % (a, b))


# ---------------------------------------------------------------- security
def threats(p):
    l = lab(p, 'sec-threat', 'threatlab')
    before = int(number(tile(l, 'Open threats')))
    boxes = l.locator('.tm-controls input[type=checkbox]')
    for i in range(boxes.count()):
        boxes.nth(i).check()
    after = int(number(tile(l, 'Open threats')))
    expect(before > 10 and after < before / 3, 'the controls close most of %d threats, %d remain' % (before, after))


def detection(p):
    l = lab(p, 'sec-detect', 'detectlab')
    l.locator('select').nth(0).select_option('count')
    slide(l, 'Alert at', 8)
    l.locator('select').nth(1).select_option('120')
    for name in ('Ignore the monitoring host', 'Also alert when an account logs in'):
        l.get_by_label(re.compile(name)).check()
    p.wait_for_timeout(150)
    expect(tile(l, 'Attacks caught').startswith('3') and tile(l, 'False alarms today') == '0', 'the rule from the chapter catches all three without a false alarm')
    slide(l, 'Alert at', 1)
    expect(number(tile(l, 'False alarms today')) >= 10, 'alerting at the first failure means %s false alarms on one day' % tile(l, 'False alarms today'))


def polyglots(p):
    l = lab(p, 'sec-files', 'polybuild')
    files = {f.split('.')[0]: list(open(os.path.join(ROOT, 'data/polylab', f), 'rb').read()) for f in sorted(os.listdir(os.path.join(ROOT, 'data/polylab')))}
    made = p.evaluate("""files => { const F = Object.fromEntries(Object.entries(files).map(([k, v]) => [k, Uint8Array.from(v)])), out = [];
      for (const h of Object.keys(window.__poly.HOST)) for (const how of ['inside', 'after']) { const r = window.__poly.build(F, h, 'zip', how, true); out.push([h, how, r.error || null, r.error ? null : Array.from(r.bytes)]); } return out; }""", files)
    good = 0
    for host, how, error, data in made:
        if error:
            continue
        z = zipfile.ZipFile(io.BytesIO(bytes(data)))
        good += z.testzip() is None and bytes(data)[:2] == bytes(files[host])[:2]
    expect(good >= 8, '%d polyglots open as a ZIP in Python and still begin like their host' % good)
    l.get_by_role('button', name=re.compile('Defend')).click()
    p.wait_for_timeout(800)
    expect('guest is gone' in l.inner_text(), 'decoding and saving the picture again removes the guest')


def posters(p):
    index = json.load(open(os.path.join(ROOT, 'data/posters/index.json'), encoding='utf-8'))
    l = lab(p, 'posters', 'poster')
    p.wait_for_timeout(500)
    expect(l.locator('.po-tile').count() == len(index), 'the gallery shows all %d posters' % len(index))
    l.locator('.po-search').fill('zip')
    p.wait_for_timeout(200)
    some = l.locator('.po-tile:visible').count()
    expect(0 < some < len(index), 'the search narrows them down to %d' % some)
    l.locator('.po-tile:visible').first.click()
    p.wait_for_timeout(600)
    view = p.locator('dialog.po-view[open]')
    w = view.locator('.po-stage img').evaluate('e => e.naturalWidth')
    expect(w > 500, 'a poster opens in the viewer (%d px wide)' % w)
    view.get_by_role('button', name='Zoom in').click()
    view.get_by_role('button', name='Close').click()
    expect(p.locator('dialog.po-view[open]').count() == 0, 'and closes again')
    links = p.evaluate("() => [...document.querySelectorAll('.wmount[data-w=poster] .po-credit a')].map(a => a.href)")
    expect(all(u.startswith('https://github.com/corkami/pics') for u in links), 'every credit leads to the original')


# ---------------------------------------------------------------- projects
def finder(p):
    l = lab(p, 'pr-map', 'projfinder')
    all_text = l.locator('.vz-note[role=status]').inner_text()
    total = p.evaluate("() => { let n = 0; const walk = b => b.forEach(x => { if (x.t === 'project') n++; if (x.blocks) walk(x.blocks); }); window.__BOOK.chapters.forEach(c => walk(c.blocks)); return n; }")
    expect(str(total) in all_text, 'the finder knows all %d projects: %s' % (total, all_text))
    l.locator('select').first.select_option('sec')
    slide(l, 'At most', 60)
    p.wait_for_timeout(150)
    cards = l.locator('.pf-card')
    mins = [int(re.search(r'(\d+) min', t)[1]) for t in l.locator('.pf-meta').all_inner_texts()]
    expect(cards.count() > 0 and max(mins) <= 60, 'filtered: %d security projects of at most an hour' % cards.count())
    href = cards.first.get_attribute('href')
    p.goto(BASE + href.lstrip('#'))
    p.wait_for_timeout(500)
    expect(p.locator('[id="%s"]' % href.split('/')[-1]).count() == 1, 'a card leads to its project')


def filedrawing(p):
    l = lab(p, 'pr-poster', 'fileposter')
    press(l, 'Draw')
    p.wait_for_function("() => document.querySelector('.fp-out img')", timeout=40000)
    expect('behind the end' in l.inner_text(), 'the poster program runs in the page and finds what hides behind the picture')
    with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as f:
        z = zipfile.ZipFile(f, 'w'); z.writestr('hello.txt', 'hello'); z.close()
    l.locator('input[type=file]').set_input_files(f.name)
    p.wait_for_timeout(2500)
    expect('.zip' in l.locator('.vz-note[role=status]').inner_text(), 'a file of one’s own is drawn too')
    os.unlink(f.name)


def pages(p):
    """The small web pages of the projects run inside the book."""
    for chapter, needle in (('pr-game', 'canvas'),):
        p.goto(BASE + chapter)
        p.wait_for_timeout(800)
        box = p.locator('.wmount[data-w="weblab"]').first
        box.scroll_into_view_if_needed()
        p.wait_for_timeout(1500)
        frame = next((f for f in p.frames if f != p.main_frame and f.query_selector(needle)), None)
        expect(frame is not None, chapter + ': the page of the project runs in the editor')
    p.goto(BASE + 'pr-watch')
    p.wait_for_timeout(500)
    shot = p.locator('.pf-shot img').first
    shot.scroll_into_view_if_needed()
    p.wait_for_timeout(300)
    expect(shot.evaluate('e => e.complete && e.naturalWidth > 600') and len(shot.get_attribute('alt') or '') > 20, 'the screenshot of the dashboard is there and described')


CASES = [statistics, network, digits, climate, transformer, memory, retrieval, injection, sequences, diffusion, threats, detection, polyglots, posters, finder, filedrawing, pages]
CHAPTERS = ['stats', 'ml-linear', 'ml-neural', 'pr-climate', 'ai-transformer', 'ai-inference', 'ai-rag', 'ai-security', 'ai-mcp', 'ai-images', 'sec-threat', 'sec-detect', 'sec-files', 'posters', 'pr-map', 'pr-poster', 'pr-game', 'pr-watch', 'pr-digits', 'sql-analytics']


def main():
    only = set(sys.argv[1:])
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_context(viewport={'width': 1180, 'height': 950}, reduced_motion='reduce').new_page()
        errors, outside = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'favicon' not in (m.location.get('url') or '') else None)
        page.on('request', lambda r: outside.append(r.url) if not r.url.startswith(('http://localhost:8765/', 'data:', 'blob:', 'about:')) else None)
        for case in CASES:
            if only and case.__name__ not in only:
                continue
            print('--', case.__name__)
            try:
                case(page)
            except Exception as e:       # a timeout or a missing element is a failed test, not a crash
                expect(False, '%s raised %s' % (case.__name__, str(e).splitlines()[0][:200]))
        if not only:
            print('-- themes and widths')
            for scheme, width in (('dark', 1180), ('light', 390)):
                q = b.new_context(viewport={'width': width, 'height': 850}, color_scheme=scheme, reduced_motion='reduce').new_page()
                q.on('pageerror', lambda e: errors.append(str(e)))
                bad = []
                for chapter in CHAPTERS:
                    q.goto(BASE + chapter)
                    q.wait_for_timeout(500)
                    r = q.evaluate("""() => { const w = document.documentElement.clientWidth; return [document.documentElement.scrollWidth - w,
                      [...document.querySelectorAll('.wmount .wg')].filter(e => e.getBoundingClientRect().right > w + 1).length, document.querySelectorAll('.wmount .wg').length]; }""")
                    if r[0] > 1 or r[1] or not r[2]:
                        bad.append((chapter, r))
                expect(not bad, '%d chapters, %s, %d px: nothing is wider than the screen %s' % (len(CHAPTERS), scheme, width, bad))
        expect(not errors, 'no page or console errors %s' % errors[:3])
        expect(not outside, 'no requests to the outside %s' % outside[:3])
        b.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
