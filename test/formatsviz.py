"""Tests for the File Formats and Hash Collisions material (src/ws-9-fmt-a.js, src/ws-9-fmt-b.js, chapters/corkami.py).

First, without a browser: every sample pair in data/corkami/coll really collides (MD5 or SHA-1 equal, the files different,
SHA-256 different), the AES-GCM sample decrypts under both keys if the `cryptography` package is installed, and the
polyglot that chapters/corkami.py builds is a valid ZIP and has %PDF- in its first kilobyte.
Then, in the page: each lab is found in its chapter, driven with clicks and typing, and its answers are checked against
values computed here; both themes, a phone-width screen and the console are checked too.

usage: python3 test/formatsviz.py [lab ...]          (needs dist/ served on http://localhost:8765)
"""
import hashlib, io, os, sys, zipfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import corkami  # noqa: E402

BASE = 'http://localhost:8765/index.html#'
problems = []
CHAPTERS = ('formats', 'crypto-collisions', 'crypto-symmetric', 'wireshark')


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def txt(l):
    return ' '.join(l.inner_text().split())


def lab(page, chapter, name, nth=0):
    page.goto(BASE + chapter)
    page.wait_for_timeout(500)
    w = page.locator('.wmount[data-w="%s"]' % name).nth(nth)
    w.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    return w


def chip(l, label):
    l.get_by_role('button', name=label, exact=True).first.click()


# ---------- files ----------
PAIRS = [('wang1.bin', 'wang2.bin', 'md5'), ('fastcoll-1.bin', 'fastcoll-2.bin', 'md5'), ('unicoll-1.bin', 'unicoll-2.bin', 'md5'),
         ('cpc-yes.bin', 'cpc-no.bin', 'md5'), ('uc-png-1.bin', 'uc-png-2.bin', 'md5'), ('md5-1.png', 'md5-2.png', 'md5'),
         ('md5-1.pdf', 'md5-2.pdf', 'md5'), ('shattered-1.bin', 'shattered-2.bin', 'sha1'), ('shambles-1.bin', 'shambles-2.bin', 'sha1')]


def files():
    for a, b, alg in PAIRS:
        x, y = corkami.raw('coll/' + a), corkami.raw('coll/' + b)
        same = getattr(hashlib, alg)(x).digest() == getattr(hashlib, alg)(y).digest()
        expect(x != y and same and hashlib.sha256(x).digest() != hashlib.sha256(y).digest(),
               '%s / %s: different files, one %s, different SHA-256' % (a, b, alg.upper()))
    poly = corkami.polyglot()
    z = zipfile.ZipFile(io.BytesIO(poly))
    expect(poly.startswith(b'\x89PNG\r\n\x1a\n') and b'%PDF-' in poly[:1024] and z.namelist() == ['hello.txt'] and poly.rstrip().endswith(b'%%EOF'),
           'polyglot: PNG signature, %PDF- in the first 1 KB, a ZIP with hello.txt, ends in %%EOF')
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        print('skip gcm: pip install cryptography to check the AES-GCM sample outside the browser')
        return
    g = corkami.gcm()
    outs = [AESGCM(bytes.fromhex(g[k])).decrypt(bytes.fromhex(g['nonce']), bytes.fromhex(g['ct'] + g['tag']), bytes.fromhex(g['adata'])) for k in ('key1', 'key2')]
    readme = [zipfile.ZipFile(io.BytesIO(o)).read('README.txt').strip() for o in outs]
    expect(readme == [b'Good', b'Evil'], 'gcm sample: both keys verify; the two ZIPs say %s' % readme)


# ---------- File Formats ----------
def ppmlab(pg):
    l = lab(pg, 'formats', 'ppmlab')
    chip(l, '3 × 2 colours')
    expect('3 x 2 pixels, 18 numbers' in txt(l), 'ppmlab: the 3 x 2 preset has 18 numbers')
    pg.wait_for_timeout(100)
    px = pg.evaluate("""c => { const x = c.getContext('2d').getImageData(0, 0, 3, 2).data; return [x[0], x[1], x[2], x[8], x[9], x[10]] }""",
                     l.locator('canvas').element_handle())
    expect(px == [255, 0, 0, 0, 0, 255], 'ppmlab: the first pixel is red and the third blue (%s)' % px)
    l.locator('[data-src]').fill('P3\n1 1\n255\n0 255 0')
    px = pg.evaluate("c => [...c.getContext('2d').getImageData(0, 0, 1, 1).data].slice(0, 3)", l.locator('canvas').element_handle())
    expect(px == [0, 255, 0], 'ppmlab: an edited file redraws (green %s)' % px)
    l.locator('[data-src]').fill('P3\n2 2\n255\n1 2 3')
    expect('needs 12 numbers' in txt(l), 'ppmlab: too few numbers is explained')


def charsets(pg):
    l = lab(pg, 'formats', 'charsets')
    l.locator('[data-b="233"]').click()
    t = txt(l.locator('[data-det]'))
    expect('Θ' in t and 'é' in t and 'È' in t, 'charsets: byte 0xE9 is Θ, é and È in the different tables')
    chip(l, 'Windows-1252')
    l.locator('[data-txt]').fill('café')
    expect('63 61 66 e9' in txt(l.locator('[data-enc]')) and '63 61 66 c3 a9' in txt(l.locator('[data-enc]')), 'charsets: café is 63 61 66 e9 in Windows-1252, c3 a9 at the end in UTF-8')
    chip(l, 'EBCDIC (code page 037)')
    l.locator('[data-txt]').fill('A')
    expect('c1' in txt(l.locator('[data-enc]')).split('UTF-8')[0], 'charsets: A is 0xC1 in EBCDIC')
    l.locator('[data-txt]').fill('€')
    expect('cannot be written' in txt(l.locator('[data-enc]')), 'charsets: the euro sign has no EBCDIC 037 byte')


def magicid(pg):
    l = lab(pg, 'formats', 'magicid')
    expect(int(l.locator('[data-count]').inner_text()) >= 7, 'magicid: the polymock carries many signatures (%s)' % l.locator('[data-count]').inner_text())
    for label, want in (('PNG', 'PNG'), ('Mach-O', 'Mach-O'), ('WebAssembly', 'WebAssembly'), ('pcap', 'pcap')):
        chip(l, label)
        expect(want in l.locator('[data-first]').inner_text(), 'magicid: the %s sample is identified as %s (%s)' % (label, want, l.locator('[data-first]').inner_text()))
    l.locator('[data-hexin]').fill('25 50 44 46 2d 31 2e 37')
    expect('PDF' in l.locator('[data-first]').inner_text(), 'magicid: typed hex %PDF-1.7 is a PDF')


def fmtanat(pg):
    l = lab(pg, 'formats', 'fmtanat')
    expect('84 bytes' in txt(l.locator('[data-kind]')), 'fmtanat: the PNG is 84 bytes')
    l.locator('[data-o="12"]').first.click()
    expect('IHDR' in txt(l.locator('[data-det]')), 'fmtanat: byte 12 belongs to the IHDR chunk type (%s)' % txt(l.locator('[data-det]'))[:80])
    w = pg.evaluate("i => [i.naturalWidth, i.naturalHeight]", l.locator('[data-prev] img').element_handle())
    expect(w == [13, 7], 'fmtanat: the browser decodes the PNG as 13 x 7 (%s)' % w)
    chip(l, 'ZIP')
    expect('zip.txt' in txt(l.locator('[data-prev]')), 'fmtanat: the ZIP lists zip.txt')
    chip(l, 'PDF')
    expect(l.locator('[data-prev] svg').count() == 1 and 'trailer' in txt(l.locator('[data-prev]')), 'fmtanat: the PDF page is drawn after following the trailer')
    chip(l, 'WebAssembly')
    pg.wait_for_timeout(300)
    expect('hello()' in txt(l.locator('[data-prev]')) and 'refused' not in txt(l.locator('[data-prev]')), 'fmtanat: the wasm module runs (%s)' % txt(l.locator('[data-prev]'))[:80])
    chip(l, 'gzip')
    pg.wait_for_timeout(300)
    expect('gunzip' in txt(l.locator('[data-prev]')) and '…' not in txt(l.locator('[data-prev]')), 'fmtanat: gzip decompresses in the page')
    for label in ('ELF', 'PE (.exe)', 'GIF', 'JPEG', 'BMP', 'pcap'):
        chip(l, label)
        expect(l.locator('[data-o]').count() > 20, 'fmtanat: %s renders a hex view' % label)
    t = lab(pg, 'wireshark', 'fmtanat')
    expect('98 bytes' in txt(t.locator('[data-kind]')), 'fmtanat in Wireshark: the pcap sample is 98 bytes')


def polyglot(pg):
    l = lab(pg, 'formats', 'polyglot')
    expect('valid PNG, a valid PDF and a valid ZIP' in txt(l), 'polyglot: the intro names the three formats')
    w = pg.evaluate("i => [i.naturalWidth, i.naturalHeight]", l.locator('[data-view] img').element_handle())
    expect(w == [24, 16], 'polyglot: Chromium decodes it as a 24 x 16 PNG (%s)' % w)
    chip(l, 'Open it as PDF')
    expect('I am a PDF too' in txt(l.locator('[data-view]')), 'polyglot: the PDF view draws its page text')
    chip(l, 'Open it as ZIP')
    expect('hello.txt' in txt(l.locator('[data-view]')), 'polyglot: the ZIP view lists hello.txt')
    expect(l.locator('[data-dl]').get_attribute('href').startswith('blob:'), 'polyglot: the download link is ready')


# ---------- Hash Collisions ----------
def mdtrace(pg):
    l = lab(pg, 'crypto-collisions', 'mdtrace')
    for label, alg, a, b in (('Wang 2004 (MD5)', 'md5', 'wang1.bin', 'wang2.bin'), ('SHAttered 2017 (SHA-1)', 'sha1', 'shattered-1.bin', 'shattered-2.bin'),
                             ('Chosen prefix (MD5)', 'md5', 'cpc-yes.bin', 'cpc-no.bin')):
        chip(l, label)
        d = getattr(hashlib, alg)(corkami.raw('coll/' + a)).hexdigest()
        v = l.locator('[data-final]')
        expect(v.get_attribute('data-final') == 'collide' and d in txt(v), '%s: the page computes the shared digest %s' % (label, d[:12]))
    chip(l, 'UniColl (MD5)')
    l.locator('[data-suf]').fill('any suffix')
    d = hashlib.md5(corkami.raw('coll/unicoll-1.bin') + b'any suffix').hexdigest()
    expect(l.locator('[data-final]').get_attribute('data-final') == 'collide' and d in txt(l.locator('[data-final]')), 'mdtrace: a common suffix keeps the collision (%s)' % d[:12])
    l.locator('tr[data-blk="0"]').click()
    expect(l.locator('.fm-mask i.d').count() == 1, 'mdtrace: UniColl block 0 differs in exactly one byte (%d)' % l.locator('.fm-mask i.d').count())


def collswitch(pg):
    l = lab(pg, 'crypto-collisions', 'collswitch', 0)
    expect(l.locator('[data-eq="md5"]').inner_text() == 'identical' and l.locator('[data-eq="sha256"]').inner_text() == 'different', 'collswitch PNG: MD5 identical, SHA-256 different')
    s1 = l.locator('[data-shows]').get_attribute('src')
    sz1 = pg.evaluate("i => [i.naturalWidth, i.naturalHeight]", l.locator('[data-shows]').element_handle())
    chip(l, 'Show md5-2.png')
    pg.wait_for_timeout(150)
    s2 = l.locator('[data-shows]').get_attribute('src')
    expect(s1 != s2 and sz1[0] > 0, 'collswitch PNG: the two files show different images (%s)' % sz1)
    expect('0x171' in txt(l) or '0171' in txt(l), 'collswitch PNG: the second file reads the cOLL length 0x171')
    p = lab(pg, 'crypto-collisions', 'collswitch', 1)
    expect(p.locator('[data-eq="md5"]').inner_text() == 'identical', 'collswitch PDF: MD5 identical')
    t1 = txt(p.locator('[data-path]'))
    chip(p, 'Show md5-2.pdf')
    t2 = txt(p.locator('[data-path]'))
    expect('/Pages 3 0 R' in t1 and '/Pages 2 0 R' in t2, 'collswitch PDF: the catalogs point at different page trees')


def gcmtwokeys(pg):
    l = lab(pg, 'crypto-symmetric', 'gcmtwokeys')
    pg.wait_for_timeout(400)
    for label, word in (('key "Now?"', 'Good'), ('key "L4t3r!!!"', 'Evil')):
        chip(l, label)
        pg.wait_for_timeout(400)
        expect(l.locator('[data-res]').get_attribute('data-res') == 'ok' and word in txt(l.locator('[data-files]')), 'gcmtwokeys: %s verifies and README.txt says %s' % (label, word))
    chip(l, 'key "password"')
    pg.wait_for_timeout(400)
    expect(l.locator('[data-res]').get_attribute('data-res') == 'fail', 'gcmtwokeys: any other key fails the tag check')


CASES = [ppmlab, charsets, magicid, fmtanat, polyglot, mdtrace, collswitch, gcmtwokeys]


def main():
    only = set(sys.argv[1:])
    if not only:
        print('-- files'); files()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 1100, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in (m.location.get('url') or '') else None)
        for fn in CASES:
            if only and fn.__name__ not in only:
                continue
            print('--', fn.__name__)
            try:
                fn(pg)
            except Exception as e:  # a timeout or a failed locator is a failed test, not a crash
                expect(False, '%s raised %s' % (fn.__name__, str(e).splitlines()[0][:200]))
        if not only:
            for theme in ('dark', 'light'):
                for chapter in ('formats', 'crypto-collisions'):
                    pg.goto(BASE + chapter); pg.wait_for_timeout(400)
                    pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
                    n = pg.locator('.wmount .wg.fm').count()
                    expect(n >= 3, '%s in %s: the labs render (%d)' % (chapter, theme, n))
                    bg = pg.evaluate("() => getComputedStyle(document.querySelector('.wmount .wg.fm')).backgroundColor")
                    expect(bg not in ('rgba(0, 0, 0, 0)', 'transparent'), '%s in %s: the lab has a background (%s)' % (chapter, theme, bg))
            pg.set_viewport_size({'width': 390, 'height': 800})
            for chapter in CHAPTERS:
                pg.goto(BASE + chapter); pg.wait_for_timeout(600)
                over = pg.evaluate("() => { const w = document.documentElement.clientWidth; return [...document.querySelectorAll('.wmount .wg.fm')].filter(e => e.getBoundingClientRect().right > w + 1).length }")
                expect(over == 0, '%s on a 390 px screen: no lab is wider than the screen (%d wider)' % (chapter, over))
                wide = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                expect(wide <= 1, '%s on a 390 px screen: the page does not scroll sideways (%d px)' % (chapter, wide))
        expect(not errs, 'no page errors or console errors %s' % errs[:3])
        b.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
