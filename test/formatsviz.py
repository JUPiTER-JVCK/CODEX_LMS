"""Tests for the File Formats and Hash Collisions material (src/ws-9-fmt-a.js to -d.js, src/ws-9-net-hdr.js, chapters/corkami.py,
chapters/samples.py).

First, without a browser: every sample pair in data/corkami/coll really collides (MD5 or SHA-1 equal, the files different,
SHA-256 different), the AES-GCM sample decrypts under both keys if the `cryptography` package is installed, and the
polyglot that chapters/corkami.py builds is a valid ZIP and has %PDF- in its first kilobyte, the book's own samples in
data/samples open with Python's own readers (wave, tarfile, zipfile, plistlib), and the header-lab packets have valid checksums.
Then, in the page: each lab is found in its chapter, driven with clicks and typing, and its answers are checked against
values computed here; both themes, a phone-width screen and the console are checked too.

usage: python3 test/formatsviz.py [lab ...]          (needs dist/ served, see test/served.py)
"""
import hashlib, io, os, plistlib, re, struct, sys, tarfile, wave, zipfile
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import corkami  # noqa: E402
import samples  # noqa: E402

problems = []
CHAPTERS = ('formats', 'images', 'db-engine', 'posters', 'crypto-collisions', 'crypto-symmetric', 'wireshark', 'networks', 'capture', 'system', 'hack-osint')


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
    sample_files()
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        print('skip gcm: pip install cryptography to check the AES-GCM sample outside the browser')
        return
    g = corkami.gcm()
    outs = [AESGCM(bytes.fromhex(g[k])).decrypt(bytes.fromhex(g['nonce']), bytes.fromhex(g['ct'] + g['tag']), bytes.fromhex(g['adata'])) for k in ('key1', 'key2')]
    readme = [zipfile.ZipFile(io.BytesIO(o)).read('README.txt').strip() for o in outs]
    expect(readme == [b'Good', b'Evil'], 'gcm sample: both keys verify; the two ZIPs say %s' % readme)


def sample_files():
    """The book's own samples are real files: the readers in Python's standard library agree with what the labs show."""
    with wave.open(os.path.join(samples.HERE, 'chord.wav')) as w:
        expect((w.getframerate(), w.getsampwidth(), w.getnchannels(), w.getnframes()) == (8000, 2, 1, 2000), 'chord.wav: 8000 Hz, 16-bit mono, 2000 samples')
    with tarfile.open(os.path.join(samples.HERE, 'notes.tar')) as t:
        expect(t.getnames() == ['notes/hello.txt', 'notes/todo.txt'], 'notes.tar: two files (%s)' % t.getnames())
    z = zipfile.ZipFile(os.path.join(samples.HERE, 'report.docx'))
    expect('word/document.xml' in z.namelist() and b'Ada Example' in z.read('docProps/core.xml'), 'report.docx: a ZIP with word/document.xml, and core.xml names the author')
    pl = plistlib.loads(samples.raw('lab.api.plist'))
    expect(samples.raw('lab.api.plist').startswith(b'bplist00') and pl.get('Label') == 'lab.api' and pl.get('KeepAlive') is True, 'lab.api.plist: a binary plist plistlib reads (%s)' % pl.get('Label'))
    fat = samples.raw('universal')
    n = struct.unpack('>I', fat[4:8])[0]
    archs = [struct.unpack('>IIIII', fat[8 + 20 * i:28 + 20 * i]) for i in range(n)]
    expect(fat[:4] == b'\xca\xfe\xba\xbe' and n == 2 and all(fat[a[2]:a[2] + 4] in (b'\xce\xfa\xed\xfe', b'\xcf\xfa\xed\xfe') for a in archs),
           'universal: a fat header with 2 slices, each a Mach-O')
    x = samples.raw('hello.xar')
    expect(x[:4] == b'xar!', 'hello.xar: starts with xar!')
    deb_raw = samples.raw('hello.deb')
    expect(deb_raw[:8] == b'!<arch>\n' and len(deb_raw) == 576, 'hello.deb: starts with !<arch>\\n and is 576 bytes')
    pos, deb_members = 8, []
    while pos + 60 <= len(deb_raw):
        name = deb_raw[pos:pos + 16].decode('ascii').rstrip()
        sz = int(deb_raw[pos + 48:pos + 58].decode('ascii').strip())
        assert deb_raw[pos + 58:pos + 60] == b'`\n'
        deb_members.append((name, pos, deb_raw[pos + 60:pos + 60 + sz]))
        pos += 60 + sz + (sz & 1)
    expect([m[0] for m in deb_members] == ['debian-binary', 'control.tar.gz', 'data.tar.gz'], 'hello.deb: three ar members in deb(5) order')
    expect(deb_members[0][2] == b'2.0\n' and deb_raw[353:354] == b'\n', 'hello.deb: debian-binary is 2.0\\n and offset 353 holds the 0x0A pad byte')
    with tarfile.open(fileobj=io.BytesIO(deb_members[1][2]), mode='r:gz') as t:
        expect('./control' in t.getnames() and b'Package: hello-codex' in t.extractfile('./control').read(), 'hello.deb: control.tar.gz holds ./control')
    with tarfile.open(fileobj=io.BytesIO(deb_members[2][2]), mode='r:gz') as t:
        expect('./usr/share/doc/hello-codex/README.txt' in t.getnames() and t.extractfile('./usr/share/doc/hello-codex/README.txt').read() == b'Hello from inside a Debian package.\n',
               'hello.deb: data.tar.gz holds README.txt')
    avif_raw = samples.raw('desk.avif')
    expect(len(avif_raw) >= 32 and avif_raw[4:8] == b'ftyp' and avif_raw[8:12] == b'avif' and b'mif1' in avif_raw[16:struct.unpack('>I', avif_raw[:4])[0]],
           'desk.avif: ftyp at offset 4, brand avif at offset 8 and mif1 in compatible brands')
    sq_raw = samples.raw('table-page.sqlite')
    expect(len(sq_raw) == 512 and sq_raw[0] == 0x0d and struct.unpack('>H', sq_raw[3:5])[0] == 3,
           'table-page.sqlite: 512 bytes, page type 0x0d, cell count 3')
    ic = samples.raw('app.icns')
    expect(ic[:4] == b'icns' and struct.unpack('>I', ic[4:8])[0] == len(ic), 'app.icns: the length field is the file size')
    ph = samples.raw('photo.jpg')
    expect(ph[:2] == b'\xff\xd8' and ph[6:12] == b'Exif\0\0' and b'http://ns.adobe.com/xap/1.0/' in ph, 'photo.jpg: Exif first, XMP too')
    for name in ('desk-progressive.jpg', 'desk-baseline.jpg'):
        d = samples.raw(name)
        expect((b'\xff\xc2' in d) == ('progressive' in name), '%s: %s' % (name, 'SOF2' if 'progressive' in name else 'SOF0'))
    pk = samples.packets()   # asserts every checksum itself
    expect([p['id'] for p in pk] == ['syn', 'dns', 'ping'], 'packets: three packets, every checksum valid')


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


def everyday(pg):
    l = lab(pg, 'formats', 'fmtanat', 1)
    p = l.locator('[data-prev]')
    expect('4096 bytes' in txt(l.locator('[data-kind]')) and p.locator('svg').count() == 2 and p.locator('audio').count() == 1,
           'everyday: the WAV has its waveform, a zoom and a player')
    expect('(little-endian)' in txt(p) and '00 00 = 0' not in txt(p), 'everyday: the WAV caption reads a real sample (%s)' % txt(p)[-120:])
    l.locator('[data-o="8"]').first.click()
    expect('WAVE' in txt(l.locator('[data-det]')), 'everyday: byte 8 is the WAVE form type')
    hb = pg.evaluate("e => [e.scrollHeight > e.clientHeight, e.clientHeight]", l.locator('.fm-hex').element_handle())
    expect(hb[0] and hb[1] <= 540, 'everyday: a 4 KB file scrolls inside a capped hex box (%s)' % hb)
    chip(l, 'MP3')
    expect('10 frames' in txt(p) and p.locator('audio').count() == 1, 'everyday: the MP3 has 10 frames between its tags')
    chip(l, 'MP4')
    expect('moov' in txt(p) and 'stsz' in txt(p) and p.locator('video').count() == 1, 'everyday: the MP4 box tree includes moov and the sample sizes')
    chip(l, 'WebP')
    pg.wait_for_timeout(200)
    wh = pg.evaluate("i => [i.naturalWidth, i.naturalHeight]", p.locator('img').element_handle())
    expect(wh == [96, 64], 'everyday: the browser decodes the WebP as 96 x 64 (%s)' % wh)
    chip(l, 'tar')
    expect('notes/hello.txt' in txt(p) and 'notes/todo.txt' in txt(p), 'everyday: tar -tvf lists both files')
    chip(l, '.docx')
    pg.wait_for_timeout(300)
    expect('Quarterly report' in txt(p) and 'Ada Example' in txt(p), 'everyday: the .docx text and author are read from its XML')


def macos(pg):
    l = lab(pg, 'formats', 'fmtanat', 3)
    p = l.locator('[data-prev]')
    expect('<string>lab.api</string>' in txt(p), 'macos: the binary plist converts to XML with Label lab.api')
    chip(l, 'universal binary')
    expect('nfat_arch 2' in txt(p) and 'arm64' in txt(p) and 'i386' in txt(p), 'macos: lipo -detailed_info shows two slices')
    chip(l, 'xar (.pkg)')
    pg.wait_for_timeout(400)
    l.get_by_text('All fields as a table').click()
    expect('matches SHA-1 of the TOC' in txt(l), 'macos: the xar TOC checksum is verified in the page')
    chip(l, '.icns')
    pg.wait_for_timeout(200)
    wh = p.locator('img').evaluate_all("a => a.map(i => i.naturalWidth)")
    expect(wh == [16, 32], 'macos: the .icns holds 16 and 32 pixel PNGs (%s)' % wh)


def deb(pg):
    pg.goto(BASE + 'formats')
    pg.wait_for_timeout(500)
    has_widget = pg.locator('.wmount[data-w="fmtanat"]').count() >= 5
    has_parser = pg.evaluate("() => !!(window.__fmt && typeof window.__fmt.P.deb === 'function')")
    expect(has_widget and has_parser, 'deb: fifth fmtanat lab and P.deb parser exist')
    if not (has_widget and has_parser):
        return
    l = pg.locator('.wmount[data-w="fmtanat"]').nth(4)
    l.scroll_into_view_if_needed()
    pg.wait_for_timeout(500)
    expect('576 bytes' in txt(l.locator('[data-kind]')) and '31 fields' in txt(l.locator('[data-kind]')),
           'deb: kind banner shows 576 bytes and 31 fields (%s)' % txt(l.locator('[data-kind]')))
    l.get_by_text('All fields as a table').click()
    tbl_text = txt(l.locator('[data-tbl]'))
    expect('!<arch>\\n' in tbl_text and 'debian-binary' in tbl_text and 'control.tar.gz' in tbl_text and 'data.tar.gz' in tbl_text and '2.0\\n' in tbl_text,
           'deb: table shows !<arch>\\n, all three members and 2.0\\n')
    res = pg.evaluate("""() => {
      const ch = window.__BOOK.chapters.find(c => c.id === 'formats');
      const ws = ch.blocks.filter(b => b.t === 'widget' && b.name === 'fmtanat');
      const bin = atob(ws[4].args.samples[0].b64);
      const u = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      const P = window.__fmt.P.deb;
      const check = (parsed, len, full) => {
        let prev = 0;
        for (const f of parsed.fields) {
          if (f.o < 0 || f.n < 0 || f.o + f.n > len || f.o < prev) return false;
          if (full && f.o !== prev) return false;
          prev = f.o + f.n;
        }
        return !full || prev === len;
      };
      const renderText = (parsed, data) => {
        const el = document.createElement('div');
        document.body.appendChild(el);
        parsed.render(el, data);
        const t = el.innerText;
        el.remove();
        return t;
      };
      const good = P(u);
      const empty = P(new Uint8Array(0));
      const halfU = u.subarray(0, 288);
      const half = P(halfU);
      const ffU = new Uint8Array(u);
      ffU.set([0xff, 0xff, 0xff, 0xff], 120);
      const ff = P(ffU);
      const bigU = new Uint8Array(u);
      '9999999999'.split('').forEach((c, i) => { bigU[120 + i] = c.charCodeAt(0); });
      const big = P(bigU);
      return {
        len: u.length,
        sig: good.fields[0],
        names: good.fields.filter(f => f.name.endsWith(': name')).map(f => [f.o, f.val]),
        ver: good.fields[7],
        pad: good.fields[19],
        crcs: good.fields.filter(f => f.name.endsWith('CRC-32')).map(f => f.val),
        isizes: good.fields.filter(f => f.name.endsWith('uncompressed size')).map(f => f.val),
        goodOk: good.fields.length === 31 && check(good, u.length, true),
        emptyOk: empty.fields.length === 0 && check(empty, 0, true),
        emptyText: renderText(empty, new Uint8Array(0)),
        emptyKind: empty.kind,
        halfOk: half.fields.length === 15 && check(half, halfU.length, false),
        halfText: renderText(half, halfU),
        halfKind: half.kind,
        ffOk: ff.fields.length < 31 && check(ff, ffU.length, false),
        ffText: renderText(ff, ffU),
        ffKind: ff.kind,
        bigOk: big.fields.length < 31 && check(big, bigU.length, false),
        bigText: renderText(big, bigU),
        bigKind: big.kind,
      };
    }""")
    expect(res['sig']['o'] == 0 and res['sig']['n'] == 8 and res['sig']['val'] == '!<arch>\\n', 'deb: signature is !<arch> and newline in 8 bytes at offset 0')
    expect(res['names'] == [[8, 'debian-binary'], [72, 'control.tar.gz'], [354, 'data.tar.gz']], 'deb: members appear in order at offsets 8, 72 and 354 (%s)' % res['names'])
    expect(res['ver']['o'] == 68 and '2.0' in res['ver']['val'], 'deb: debian-binary holds 2.0 at offset 68')
    expect(res['pad']['o'] == 353 and res['pad']['n'] == 1 and '0x0A' in res['pad']['val'], 'deb: odd control.tar.gz gets 0x0A pad byte at offset 353')
    expect(res['crcs'] == ['87d34f8b', '984fe57c'] and res['isizes'] == ['2048 bytes', '2048 bytes'], 'deb: gzip CRC-32 and ISIZE values match (%s)' % res['crcs'])
    expect(res['goodOk'], 'deb: all 31 fields lie in bounds, non-overlapping, covering all 576 bytes')
    expect(res['emptyOk'] and '!<arch>' in res['emptyText'] and 'invalid' in res['emptyKind'],
           'deb: empty file returns 0 fields and visible !<arch> error (%r)' % res['emptyText'])
    expect(res['halfOk'] and 'truncated' in res['halfText'] and '156 of 221' in res['halfText'] and 'truncated' in res['halfKind'],
           'deb: half file returns 15 safe fields and visible truncation error (%r)' % res['halfText'])
    expect(res['ffOk'] and 'Invalid size' in res['ffText'] and 'invalid' in res['ffKind'],
           'deb: FF FF FF FF size field stops safely with visible error (%r)' % res['ffText'])
    expect(res['bigOk'] and 'truncated' in res['bigText'] and 'truncated' in res['bigKind'],
           'deb: 9999999999 ASCII size field clamps safely with visible error (%r)' % res['bigText'])
    prev = txt(l.locator('[data-prev]'))
    for want in ('ar tv hello.deb', 'debian-binary', 'control.tar.gz', 'data.tar.gz',
                 'Package: hello-codex', './usr/share/doc/hello-codex/README.txt', 'Hello from inside a Debian package.'):
        expect(want in prev, 'deb: preview shows %r' % want)
    l.locator('tr[data-row="7"]').focus()
    pg.keyboard.press('Enter')
    expect('2.0\\n' in txt(l.locator('[data-det]')), 'deb: Enter on table row 7 shows 2.0\\n')
    l.locator('tr[data-row="19"]').focus()
    pg.keyboard.press(' ')
    expect('353' in txt(l.locator('[data-det]')) and '0x0A' in txt(l.locator('[data-det]')), 'deb: Space on table row 19 shows offset 353 and 0x0A')
    pg.set_viewport_size({'width': 390, 'height': 800})
    pg.wait_for_timeout(200)
    wide = pg.evaluate("""() => {
      const w = document.documentElement.clientWidth;
      const el = document.querySelectorAll('.wmount[data-w="fmtanat"]')[4];
      return [el.getBoundingClientRect().right - w, document.documentElement.scrollWidth - w];
    }""")
    expect(wide[0] <= 1 and wide[1] <= 1, 'deb: fits in 390 px without horizontal scroll (%s)' % wide)
    pg.set_viewport_size({'width': 1100, 'height': 900})
    ctx2 = pg.context.browser.new_context()
    p2 = ctx2.new_page()
    ext = []
    p2.on('request', lambda r: ext.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    p2.goto('file://' + os.path.join(ROOT, 'dist', 'index.html') + '#formats')
    p2.wait_for_timeout(600)
    l2 = p2.locator('.wmount[data-w="fmtanat"]').nth(4)
    expect(not ext and '576 bytes' in txt(l2.locator('[data-kind]')) and 'Package: hello-codex' in txt(l2.locator('[data-prev]')),
           'deb: works offline from file:// with zero network requests (%s)' % ext)
    ctx2.close()


def avif(pg):
    pg.goto(BASE + 'images')
    pg.wait_for_timeout(500)
    has_widget = pg.locator('.wmount[data-w="fmtanat"]').count() >= 1
    has_parser = pg.evaluate("() => !!(window.__fmt && typeof window.__fmt.P.avif === 'function')")
    expect(has_widget and has_parser, 'avif: fmtanat lab in images and P.avif parser exist')
    if not (has_widget and has_parser):
        return
    l = pg.locator('.wmount[data-w="fmtanat"]').nth(0)
    expect('Click any byte.' in txt(l.locator('[data-det]')), 'avif: opens unselected (unlike SQLite)')
    l.scroll_into_view_if_needed()
    pg.wait_for_timeout(500)
    expect('632 bytes' in txt(l.locator('[data-kind]')) and '35 fields' in txt(l.locator('[data-kind]')),
           'avif: kind banner shows 632 bytes and 35 fields (%s)' % txt(l.locator('[data-kind]')))
    l.get_by_text('All fields as a table').click()
    tbl_text = txt(l.locator('[data-tbl]'))
    for want in ('ftyp', 'avif', 'meta', 'pitm', 'iloc', 'iinf', 'av01', '48 x 32 px', 'mdat'):
        expect(want in tbl_text, 'avif: table shows %r' % want)
    res = pg.evaluate("""() => {
      const ch = window.__BOOK.chapters.find(c => c.id === 'images');
      const ws = ch.blocks.filter(b => b.t === 'widget' && b.name === 'fmtanat');
      const bin = atob(ws[0].args.samples[0].b64);
      const u = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      const P = window.__fmt.P.avif;
      const check = (parsed, len, full) => {
        let prev = 0;
        for (const f of parsed.fields) {
          if (f.o < 0 || f.n < 0 || f.o + f.n > len || f.o < prev) return false;
          if (full && f.o !== prev) return false;
          prev = f.o + f.n;
        }
        return !full || prev === len;
      };
      const renderText = (parsed, data) => {
        const el = document.createElement('div');
        document.body.appendChild(el);
        parsed.render(el, data);
        const t = el.innerText;
        el.remove();
        return t;
      };
      const good = P(u);
      const empty = P(new Uint8Array(0));
      const halfU = u.subarray(0, 316);
      const half = P(halfU);
      const ffU = new Uint8Array(u);
      ffU.set([0xff, 0xff, 0xff, 0xff], 32);
      const ff = P(ffU);
      const smallU = new Uint8Array(u);
      smallU.set([0x00, 0x00, 0x00, 0x04], 32);
      const small = P(smallU);
      const bigBadU = new Uint8Array(u);
      bigBadU.set([0x00, 0x00, 0x00, 0x01], 32);
      bigBadU.set([0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x08], 40);
      const bigBad = P(bigBadU);
      const infeBadU = new Uint8Array(u);
      infeBadU.set([0x00, 0x00, 0x00, 0x0c], 135);
      const infeBad = P(infeBadU);
      const imgEl = document.querySelectorAll('.wmount[data-w="fmtanat"]')[0].querySelector('img');
      const ilocOff = good.fields.find(f => f.name === 'item 1 offset');
      const ilocLen = good.fields.find(f => f.name === 'item 1 length');
      const mdatData = good.fields.find(f => f.name === 'AV1 coded image');
      const ispe = good.fields.find(f => f.name === 'prop 1: ispe');
      const av01 = good.fields.find(f => f.name === 'item type');
      return {
        goodOk: good.fields.length === 35 && check(good, u.length, true),
        ilocOk: ilocOff && ilocLen && mdatData && Number(ilocOff.val) === mdatData.o && Number(ilocLen.val) === mdatData.n && Number(ilocOff.val) + Number(ilocLen.val) === u.length,
        ispeOk: ispe && ispe.val === '48 x 32 px',
        av01Ok: av01 && av01.val === 'av01',
        imgOk: !!(imgEl && imgEl.classList.contains('fm-pix') && imgEl.complete && imgEl.naturalWidth === 48 && imgEl.naturalHeight === 32),
        emptyOk: empty.fields.length === 0 && check(empty, 0, true),
        emptyText: renderText(empty, new Uint8Array(0)),
        emptyKind: empty.kind,
        halfOk: half.fields.length > 0 && check(half, halfU.length, false),
        halfText: renderText(half, halfU),
        halfKind: half.kind,
        ffOk: ff.fields.length > 0 && check(ff, ffU.length, false),
        ffText: renderText(ff, ffU),
        ffKind: ff.kind,
        smallOk: small.fields.length > 0 && check(small, smallU.length, false),
        smallText: renderText(small, smallU),
        smallKind: small.kind,
        bigBadOk: bigBad.fields.length > 0 && check(bigBad, bigBadU.length, false),
        bigBadText: renderText(bigBad, bigBadU),
        bigBadKind: bigBad.kind,
        infeBadOk: infeBad.fields.length > 0 && check(infeBad, infeBadU.length, false),
        infeBadText: renderText(infeBad, infeBadU),
        infeBadKind: infeBad.kind,
      };
    }""")
    expect(res['goodOk'], 'avif: all 35 fields lie in bounds, non-overlapping, covering all 632 bytes')
    expect(res['ilocOk'], 'avif: iloc offset and length point cleanly inside mdat')
    expect(res['ispeOk'] and res['av01Ok'], 'avif: ispe is 48 x 32 px and item type is av01')
    expect(res['imgOk'], 'avif: preview uses .fm-pix and decodes 48x32')
    expect(res['emptyOk'] and '8 bytes' in res['emptyText'] and 'invalid' in res['emptyKind'],
           'avif: empty file returns 0 fields and visible error (%r)' % res['emptyText'])
    expect(res['halfOk'] and 'truncated' in res['halfText'] and 'truncated' in res['halfKind'],
           'avif: half file returns safe fields and visible truncation error (%r)' % res['halfText'])
    expect(res['ffOk'] and 'truncated' in res['ffText'] and 'truncated' in res['ffKind'],
           'avif: FF FF FF FF box size stops safely with visible error (%r)' % res['ffText'])
    expect(res['smallOk'] and 'Invalid box size' in res['smallText'] and 'invalid' in res['smallKind'],
           'avif: box size < 8 stops safely with visible error (%r)' % res['smallText'])
    expect(res['bigBadOk'] and 'Invalid box size' in res['bigBadText'] and 'invalid' in res['bigBadKind'],
           'avif: 64-bit box size < 16 stops safely with visible error (%r)' % res['bigBadText'])
    expect(res['infeBadOk'] and 'Invalid infe box size' in res['infeBadText'] and 'invalid' in res['infeBadKind'],
           'avif: infe box size < 20 stops safely with visible error (%r)' % res['infeBadText'])
    l.locator('tr[data-row="2"]').focus()
    pg.keyboard.press('Enter')
    expect('avif' in txt(l.locator('[data-det]')), 'avif: Enter on table row 2 shows major brand avif')
    l.locator('tr[data-row="22"]').focus()
    pg.keyboard.press(' ')
    expect('av01' in txt(l.locator('[data-det]')), 'avif: Space on table row 22 shows item type av01')
    pg.set_viewport_size({'width': 390, 'height': 800})
    pg.wait_for_timeout(200)
    wide = pg.evaluate("""() => {
      const w = document.documentElement.clientWidth;
      const el = document.querySelectorAll('.wmount[data-w="fmtanat"]')[0];
      return [el.getBoundingClientRect().right - w, document.documentElement.scrollWidth - w];
    }""")
    expect(wide[0] <= 1 and wide[1] <= 1, 'avif: fits in 390 px without horizontal scroll (%s)' % wide)
    pg.set_viewport_size({'width': 1100, 'height': 900})
    ctx2 = pg.context.browser.new_context()
    p2 = ctx2.new_page()
    ext = []
    p2.on('request', lambda r: ext.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    p2.goto('file://' + os.path.join(ROOT, 'dist', 'index.html') + '#images')
    p2.wait_for_timeout(600)
    l2 = p2.locator('.wmount[data-w="fmtanat"]').nth(0)
    expect(not ext and '632 bytes' in txt(l2.locator('[data-kind]')),
           'avif: works offline from file:// with zero network requests (%s)' % ext)
    ctx2.close()


def sqlite(pg):
    pg.goto('about:blank')
    pg.goto(BASE + 'db-engine')
    pg.wait_for_timeout(600)
    win_y0 = pg.evaluate("() => window.scrollY")
    has_widget = pg.locator('.wmount[data-w="fmtanat"]').count() >= 1
    has_parser = pg.evaluate("() => !!(window.__fmt && typeof window.__fmt.P.sqlite === 'function')")
    expect(has_widget and has_parser, 'sqlite: fmtanat lab in db-engine and P.sqlite parser exist')
    if not (has_widget and has_parser):
        return
    init = pg.evaluate("""() => {
      const el = document.querySelectorAll('.wmount[data-w="fmtanat"]')[0];
      const det = el.querySelector('[data-det]').innerText;
      const hb = el.querySelector('.fm-hex');
      const on = hb && hb.querySelector('.fm-hx i.on');
      if (!hb || !on) return { det, scrollY: window.scrollY, hasOn: false };
      const hr = hb.getBoundingClientRect();
      const or = on.getBoundingClientRect();
      return {
        det,
        scrollY: window.scrollY,
        hasOn: true,
        hexTop: hb.scrollTop,
        visible: or.top >= hr.top && or.bottom <= hr.bottom,
        off: on.getAttribute('data-o'),
      };
    }""")
    expect(win_y0 == 0 and init['scrollY'] == 0, 'sqlite: initial selection does not scroll the page (%s -> %s)' % (win_y0, init['scrollY']))
    expect('row 3: payload size' in init['det'] and '480' in init['det'],
           'sqlite: opens with row 3: payload size selected (%r)' % init['det'])
    expect(init.get('hasOn') and init.get('off') == '480' and init.get('hexTop', 0) > 0 and init.get('visible'),
           'sqlite: hex panel scrolls to show offset 480 (%s)' % init)
    l = pg.locator('.wmount[data-w="fmtanat"]').nth(0)
    l.scroll_into_view_if_needed()
    pg.wait_for_timeout(500)
    expect('512 bytes' in txt(l.locator('[data-kind]')) and '24 fields' in txt(l.locator('[data-kind]')),
           'sqlite: kind banner shows 512 bytes and 24 fields (%s)' % txt(l.locator('[data-kind]')))
    l.get_by_text('All fields as a table').click()
    tbl_text = txt(l.locator('[data-tbl]'))
    for want in ('0x0d', '502', '493', '480', 'washer', 'nut', 'bolt', '300', '24', '12'):
        expect(want in tbl_text, 'sqlite: table shows %r' % want)
    res = pg.evaluate("""() => {
      const ch = window.__BOOK.chapters.find(c => c.id === 'db-engine');
      const ws = ch.blocks.filter(b => b.t === 'widget' && b.name === 'fmtanat');
      const bin = atob(ws[0].args.samples[0].b64);
      const u = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      const P = window.__fmt.P.sqlite;
      const check = (parsed, len, full) => {
        let prev = 0;
        for (const f of parsed.fields) {
          if (f.o < 0 || f.n < 0 || f.o + f.n > len || f.o < prev) return false;
          if (full && f.o !== prev) return false;
          prev = f.o + f.n;
        }
        return !full || prev === len;
      };
      const renderText = (parsed, data) => {
        const el = document.createElement('div');
        document.body.appendChild(el);
        parsed.render(el, data);
        const t = el.innerText;
        el.remove();
        return t;
      };
      const good = P(u);
      const empty = P(new Uint8Array(0));
      const badTypeU = new Uint8Array(u); badTypeU[0] = 0x02;
      const badType = P(badTypeU);
      const halfU = u.subarray(0, 256);
      const half = P(halfU);
      const ffU = new Uint8Array(u); ffU.set([0xff, 0xff], 3);
      const ff = P(ffU);
      const resStU = new Uint8Array(u); resStU[483] = 10;
      const resSt = P(resStU);
      const ovlU = new Uint8Array(u); ovlU[497] = 2;
      const ovl = P(ovlU);
      const ptrs = good.fields.filter(f => f.name.startsWith('cell pointer ')).map(f => Number(f.val));
      return {
        goodOk: good.fields.length === 24 && check(good, u.length, true),
        ptrs: ptrs,
        goodPrev: renderText(good, u),
        emptyOk: empty.fields.length === 0 && check(empty, 0, true),
        emptyText: renderText(empty, new Uint8Array(0)),
        emptyKind: empty.kind,
        badTypeOk: badType.fields.length === 0 && check(badType, badTypeU.length, false),
        badTypeText: renderText(badType, badTypeU),
        badTypeKind: badType.kind,
        halfOk: half.fields.length > 0 && check(half, halfU.length, false),
        halfText: renderText(half, halfU),
        halfKind: half.kind,
        ffOk: ff.fields.length > 0 && check(ff, ffU.length, false),
        ffText: renderText(ff, ffU),
        ffKind: ff.kind,
        resStOk: resSt.fields.length > 0 && check(resSt, resStU.length, false),
        resStText: renderText(resSt, resStU),
        resStKind: resSt.kind,
        ovlOk: ovl.fields.length > 0 && check(ovl, ovlU.length, false),
        ovlText: renderText(ovl, ovlU),
        ovlKind: ovl.kind,
      };
    }""")
    expect(res['goodOk'], 'sqlite: all 24 fields lie in bounds, non-overlapping, covering all 512 bytes')
    expect(res['ptrs'] == [502, 493, 480], 'sqlite: cell pointers are [502, 493, 480] (%s)' % res['ptrs'])
    for want in ('bolt', '12', 'nut', '24', 'washer', '300'):
        expect(want in res['goodPrev'], 'sqlite: preview shows %r' % want)
    expect(res['emptyOk'] and '8-byte' in res['emptyText'] and 'invalid' in res['emptyKind'],
           'sqlite: empty file returns 0 fields and visible error (%r)' % res['emptyText'])
    expect(res['badTypeOk'] and '0x02' in res['badTypeText'] and 'invalid' in res['badTypeKind'],
           'sqlite: wrong page type 0x02 stops safely with visible error (%r)' % res['badTypeText'])
    expect(res['halfOk'] and 'outside valid page bounds' in res['halfText'] and 'truncated' in res['halfKind'],
           'sqlite: half file stops safely with visible error (%r)' % res['halfText'])
    expect(res['ffOk'] and 'truncated' in res['ffText'] and 'truncated' in res['ffKind'],
           'sqlite: FF FF cell count clamps safely with visible error (%r)' % res['ffText'])
    expect(res['resStOk'] and 'reserved serial type 10' in res['resStText'] and 'invalid' in res['resStKind'],
           'sqlite: reserved serial type 10 stops safely without overlap (%r)' % res['resStText'])
    expect(res['ovlOk'] and 'overlaps' in res['ovlText'] and 'invalid' in res['ovlKind'],
           'sqlite: column extending past next cell stops safely without overlap (%r)' % res['ovlText'])
    l.locator('tr[data-row="5"]').focus()
    pg.keyboard.press('Enter')
    expect('502' in txt(l.locator('[data-det]')), 'sqlite: Enter on table row 5 shows pointer 502')
    l.locator('tr[data-row="12"]').focus()
    pg.keyboard.press(' ')
    expect('washer' in txt(l.locator('[data-det]')), 'sqlite: Space on table row 12 shows washer')
    pg.set_viewport_size({'width': 390, 'height': 800})
    pg.wait_for_timeout(200)
    wide = pg.evaluate("""() => {
      const w = document.documentElement.clientWidth;
      const el = document.querySelectorAll('.wmount[data-w="fmtanat"]')[0];
      return [el.getBoundingClientRect().right - w, document.documentElement.scrollWidth - w];
    }""")
    expect(wide[0] <= 1 and wide[1] <= 1, 'sqlite: fits in 390 px without horizontal scroll (%s)' % wide)
    pg.set_viewport_size({'width': 1100, 'height': 900})
    ctx2 = pg.context.browser.new_context()
    p2 = ctx2.new_page()
    ext = []
    p2.on('request', lambda r: ext.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    p2.goto('file://' + os.path.join(ROOT, 'dist', 'index.html') + '#db-engine')
    p2.wait_for_timeout(600)
    l2 = p2.locator('.wmount[data-w="fmtanat"]').nth(0)
    expect(not ext and '512 bytes' in txt(l2.locator('[data-kind]')) and 'washer' in txt(l2.locator('[data-prev]')),
           'sqlite: works offline from file:// with zero network requests (%s)' % ext)
    ctx2.close()


def exifmap(pg):
    for chapter in ('formats', 'hack-osint'):
        l = lab(pg, chapter, 'exifmap')
        t = txt(l)
        expect('51.47788' in t and 'CX0042-7781' in t, 'exifmap in %s: the location and the serial number are found' % chapter)
    l.locator('tr[data-e]').filter(has_text=re.compile(r'^GPSLatitude\s*51')).click()
    expect('RATIONAL' in txt(l.locator('[data-det]')), 'exifmap: an entry breaks down into tag, type, count and value')
    l.locator('[data-or="6"]').click()
    expect('00 06' in txt(l.locator('[data-onote]')), 'exifmap: orientation 6 patches the two bytes to 00 06')
    l.locator('[data-strip]').click()
    pg.wait_for_timeout(200)
    expect('with no Exif' in txt(l.locator('[data-sres]')), 'exifmap: stripping APP1 leaves no Exif')


def jpegdct(pg):
    l = lab(pg, 'images', 'jpegdct')
    pg.wait_for_timeout(300)
    nz = lambda: int(l.locator('[data-stat] b').first.inner_text().replace(',', ''))
    a = nz()
    expect(l.locator('table.qz').count() == 1 and 'Quality 50' in txt(l.locator('[data-stat]')), 'jpegdct: quality 50 and the five block tables')
    expect(l.locator('table.qz td.nz').count() > 3, 'jpegdct: the default block has detail in it (%d coefficients)' % l.locator('table.qz td.nz').count())
    l.locator('[data-q]').fill('10')
    b = nz()
    l.locator('[data-q]').fill('95')
    c = nz()
    expect(b < a < c, 'jpegdct: fewer non-zero numbers at quality 10, more at 95 (%d, %d, %d)' % (b, a, c))
    l.get_by_role('button', name='full-size colour (4:4:4)').click()
    expect(nz() > c, 'jpegdct: full-size colour keeps more numbers')


def jpegscans(pg):
    l = lab(pg, 'images', 'jpegscans')
    pg.wait_for_timeout(300)
    n = l.locator('tr[data-row]').count()
    expect(n >= 6, 'jpegscans: the progressive file has %d scans' % n)
    l.locator('[data-k]').fill(str(n))
    pg.wait_for_timeout(400)
    wh = l.locator('img').evaluate_all("a => a.map(i => i.complete && i.naturalWidth)")
    expect(len(wh) == 2 and all(w == 240 for w in wh), 'jpegscans: both pictures decode (%s)' % wh)
    expect(('%d of %d' % (n, n)) in txt(l.locator('[data-kv]')), 'jpegscans: the slider reaches the last scan')


def hdrgrid(pg):
    l = lab(pg, 'networks', 'hdrgrid')
    ok = lambda: l.locator('.hg-res.ok').count() == 1
    ttl = lambda: txt(l.locator('[data-k]').filter(has_text='TTL').first)
    expect(ok() and '64' in ttl(), 'hdrgrid: the SYN leaves with TTL 64 and a valid header checksum')
    l.get_by_role('button', name='through a router: TTL - 1').click()
    l.get_by_role('button', name='through a router: TTL - 1').click()
    expect(ok() and '62' in ttl(), 'hdrgrid: two hops later TTL is 62 and the rewritten checksum still verifies (%s)' % ttl())
    flips = l.locator('.wg.hg').evaluate('el => el.hdrAllowedFlips()')
    expect(len(flips) > 0, 'hdrgrid: the IPv4 header has allowed flips (%d)' % len(flips))
    failed = []
    for at, bit in flips:
        l.get_by_role('button', name='reset').click()
        flipped = l.locator('.wg.hg').evaluate('(el, pair) => el.hdrFlip(pair[0], pair[1])', [at, bit])
        broke = l.locator('.hg-res.bad').count() == 1
        l.get_by_role('button', name='recompute the checksum').click()
        if not (flipped and broke and ok()):
            failed.append('byte %s bit %s' % (at, bit))
    expect(not failed, 'hdrgrid: every allowed flip breaks the checksum and recomputing repairs it (%s)' % (', '.join(failed[:6]) or 'all %d' % len(flips)))
    l.get_by_role('button', name='reset').click()
    length = l.locator('.wg.hg').evaluate('''el => {
      const before = el.hdrAllowedFlips().length;
      const refused = el.hdrFlip(0, 2) === false && el.hdrFlip(0, 0) === false;
      return refused && el.hdrAllowedFlips().length === before;
    }''')
    expect(length, 'hdrgrid: a flip that would make the header shorter than 5 words is refused')
    l.locator('[data-pk="dns"]').click()
    l.locator('[data-lay="udp"]').click()
    expect(ok() and 'pseudo-header' in txt(l.locator('[data-sum]')), 'hdrgrid: the DNS query\'s UDP checksum, with the pseudo-header, verifies')
    t = lab(pg, 'capture', 'hdrgrid')
    expect(t.locator('[data-lay="tcp"].on').count() == 1 and 'SACK permitted' in txt(t), 'hdrgrid in capture: opens on TCP and decodes the options')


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


def explorer(pg):
    pg.goto('about:blank')
    pg.goto(BASE + 'posters')
    pg.wait_for_timeout(800)
    expected = [
        ('flac', 90, 24, '0x0E85', 'Signature'),
        ('ogg', 141, 41, 'OpusHead', 'Capture pattern'),
        ('aac', 26, 8, '13 bytes', 'Sync word'),
        ('mkv', 145, 74, 'matroska', 'EBML'),
        ('xz', 76, 25, '0x0E700A32', 'Signature'),
        ('sevenzip', 101, 35, '0xAA6EBA66', 'Signature'),
        ('class', 164, 71, 'iload_0', 'Magic'),
        ('tiff', 304, 92, 'Page 2', 'Byte order'),
        ('aiff', 86, 14, 'AIFF', 'Signature'),
        ('caf', 100, 16, 'caff', 'Signature'),
        ('rf64', 112, 20, 'ds64', 'Signature'),
        ('iso', 45056, 85, 'CD001', 'Standard identifier'),
        ('dicom', 696, 96, 'DICM', 'DICOM prefix'),
    ]
    n_widgets = pg.locator('.wmount[data-w="fmtanat"]').count()
    expect(n_widgets == 13, 'explorer: posters has 13 fmtanat labs (got %d)' % n_widgets)
    if n_widgets != 13:
        return
    # Wait for anatomy pack to finish unpacking
    pg.wait_for_function("() => !!(window.__fmtAnatomy && window.__fmtAnatomy.flac && window.__fmtAnatomy.dicom)", timeout=10000)
    pg.wait_for_timeout(400)
    for idx, (fid, nbytes, nfields, needle, init_sel) in enumerate(expected):
        l = pg.locator('.wmount[data-w="fmtanat"]').nth(idx)
        kind_txt = txt(l.locator('[data-kind]'))
        expect(('%d bytes' % nbytes) in kind_txt and ('%d fields' % nfields) in kind_txt,
               'explorer %s: banner shows %d bytes and %d fields (%s)' % (fid, nbytes, nfields, kind_txt))
        det_txt = txt(l.locator('[data-det]'))
        expect(init_sel in det_txt, 'explorer %s: opens on %r (%s)' % (fid, init_sel, det_txt[:60]))
        if fid == 'iso':
            # Verify folded system area (32,768 zeros not drawn) and hex starts at 0x8000
            hex_info = pg.evaluate("""el => {
              const blk = el.querySelector('.fm-blk')?.textContent || '';
              const firstOff = el.querySelector('.fm-r:not(.fm-hd) .fm-o')?.textContent || '';
              const nodeCount = el.querySelectorAll('.fm-hx i[data-o]').length;
              return { blk, firstOff, nodeCount };
            }""", l.element_handle())
            expect('32,768 zero bytes' in hex_info['blk'] and hex_info['firstOff'] == '8000' and hex_info['nodeCount'] == 12288,
                   'explorer iso: folds 0x0000-0x7FFF and draws from 0x8000 (%s)' % hex_info)
        l.get_by_text('All fields as a table').click()
        tbl_txt = txt(l.locator('[data-tbl]'))
        expect(needle in tbl_txt, 'explorer %s: table contains %r' % (fid, needle))
        # Keyboard activation on first row (for ISO this is "System area", which is folded out)
        first_row = l.locator('tr[data-row="0"]')
        first_row.focus()
        first_row.press('Enter')
        expect(len(txt(l.locator('[data-det]'))) > 0, 'explorer %s: Enter selects row 0' % fid)
    # Bounds, overlap and malformed-input checks across all 13 parsers
    mal_ok = pg.evaluate("""() => {
      const ch = window.__BOOK.chapters.find(c => c.id === 'posters');
      const ws = ch.blocks.filter(b => b.t === 'widget' && b.name === 'fmtanat');
      const patches = {
        flac: b => { b[5]=b[6]=b[7]=0xff; },
        ogg: b => { b[26]=0xff; b[27]=b[28]=b[29]=b[30]=0xff; },
        aac: b => { b[3]=b[4]=b[5]=b[6]=0xff; },
        mkv: b => { b[4]=b[5]=b[6]=b[7]=0xff; },
        xz: b => { b[b.length-8]=b[b.length-7]=b[b.length-6]=b[b.length-5]=0xff; },
        sevenzip: b => { b[20]=b[21]=b[22]=b[23]=0xff; },
        class: b => { b[111]=b[112]=b[113]=b[114]=0xff; },
        tiff: b => { b[4]=b[5]=b[6]=b[7]=0xff; },
        aiff: b => { b[4]=b[5]=b[6]=b[7]=0xff; },
        caf: b => { b[12]=b[13]=b[14]=b[15]=0xff; },
        rf64: b => { b[4]=b[5]=b[6]=b[7]=0xff; },
        iso: b => { b[132]=b[133]=b[134]=b[135]=0xff; },
        dicom: b => { b[140]=b[141]=b[142]=b[143]=0xff; },
      };
      const errs = [];
      for (const w of ws) {
        const s = w.args.samples[0];
        const bin = atob(s.b64);
        const u = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
        const fn = window.__fmtAnatomy[s.id];
        if (!fn) { errs.push(s.id + ': missing'); continue; }
        const maxLen = res => s.id === 'iso' && res.hexFrom ? u.length + res.hexFrom : u.length;
        const checkFields = (res, len, tag) => {
          let prev = 0;
          for (const f of res.fields) {
            if (f.o < 0 || f.n <= 0 || f.o + f.n > len || f.o < prev) {
              errs.push(s.id + ':' + tag + ' bad field ' + JSON.stringify({o:f.o,n:f.n,prev,len}));
              return;
            }
            prev = f.o + f.n;
          }
        };
        const rv = fn(u);
        checkFields(rv, maxLen(rv), 'valid');
        checkFields(fn(new Uint8Array(0)), 0, 'empty');
        const rh = fn(u.slice(0, u.length >> 1));
        checkFields(rh, s.id === 'iso' && rh.hexFrom ? (u.length >> 1) + rh.hexFrom : (u.length >> 1), 'half');
        const bad = u.slice();
        patches[s.id](bad);
        const rb = fn(bad);
        checkFields(rb, s.id === 'iso' && rb.hexFrom ? bad.length + rb.hexFrom : bad.length, 'ffffffff');
      }
      return errs;
    }""")
    expect(not mal_ok, 'explorer malformed/bounds/overlap checks: %s' % mal_ok[:4])
    # Offline file:// check for posters explorer
    file_url = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'dist', 'index.html')) + '#posters/explorer'
    pg.goto(file_url)
    pg.wait_for_function("() => !!(window.__fmtAnatomy && window.__fmtAnatomy.flac && window.__fmtAnatomy.dicom)", timeout=10000)
    pg.wait_for_timeout(300)
    expect('90 bytes' in txt(pg.locator('.wmount[data-w="fmtanat"]').first.locator('[data-kind]')),
           'explorer works offline from file://')


def contrast(pg):
    modes = [
        ('system-dark', 'dark', None),
        ('system-light', 'light', None),
        ('manual-dark', 'light', 'dark'),
        ('manual-light', 'dark', 'light'),
    ]
    pg.goto(BASE + 'formats')
    pg.wait_for_timeout(400)
    for label, scheme, attr in modes:
        pg.emulate_media(color_scheme=scheme)
        pg.evaluate("""t => {
          if (t === null) document.documentElement.removeAttribute('data-theme');
          else document.documentElement.setAttribute('data-theme', t);
        }""", attr)
        pg.wait_for_timeout(120)
        res = pg.evaluate("""() => {
          const lum = ([r,g,b]) => {
            const f = v => { v /= 255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
            return 0.2126*f(r) + 0.7152*f(g) + 0.0722*f(b);
          };
          const cr = (a, b) => { const la=lum(a), lb=lum(b); return (Math.max(la,lb)+0.05)/(Math.min(la,lb)+0.05); };
          const parse = s => {
            const c = document.createElement('canvas'); c.width = c.height = 1;
            const x = c.getContext('2d'); x.clearRect(0,0,1,1); x.fillStyle = s; x.fillRect(0,0,1,1);
            return [...x.getImageData(0,0,1,1).data];
          };
          const blend = (fg, bg) => {
            const a = fg[3]/255;
            return [Math.round(fg[0]*a + bg[0]*(1-a)), Math.round(fg[1]*a + bg[1]*(1-a)), Math.round(fg[2]*a + bg[2]*(1-a))];
          };
          const hex = document.querySelector('.fm-hex');
          const base = parse(getComputedStyle(hex).backgroundColor);
          const fails = [];
          let minNorm = 99, minSel = 99, count = 0;
          for (const g of ['mg','ln','ty','da','ck','pt','me','cd','pd']) {
            const el = document.querySelector('.fm-hx i.g-' + g);
            if (!el) continue;
            count++;
            const hadOn = el.classList.contains('on');
            el.classList.remove('on');
            const bg1 = blend(parse(getComputedStyle(el).backgroundColor), base);
            const r1 = cr(parse(getComputedStyle(el).color), bg1);
            minNorm = Math.min(minNorm, r1);
            if (r1 < 4.5) fails.push('g-' + g + ' normal ' + r1.toFixed(2) + ':1');
            el.classList.add('on');
            const bg2 = blend(parse(getComputedStyle(el).backgroundColor), base);
            const r2 = cr(parse(getComputedStyle(el).color), bg2);
            minSel = Math.min(minSel, r2);
            if (r2 < 4.5) fails.push('g-' + g + ' .on ' + r2.toFixed(2) + ':1');
            if (!hadOn) el.classList.remove('on');
          }
          return { count, minNorm: +minNorm.toFixed(2), minSel: +minSel.toFixed(2), fails };
        }""")
        expect(res['count'] >= 5 and not res['fails'],
               'contrast %s: %d groups, min normal=%.2f:1, min .on=%.2f:1, fails=%s'
               % (label, res['count'], res['minNorm'], res['minSel'], res['fails']))
    pg.emulate_media(color_scheme='light')
    pg.evaluate("() => document.documentElement.removeAttribute('data-theme')")


def hexalign(pg):
    for vw in (1280, 390):
        pg.set_viewport_size({'width': vw, 'height': 900})
        for chapter in ('posters', 'formats', 'crypto-collisions'):
            pg.goto(BASE + chapter)
            pg.wait_for_selector('.fm-hex > .fm-hd', timeout=15000)
            pg.wait_for_timeout(400)
            res = pg.evaluate("""() => {
              const hexes = [...document.querySelectorAll('.fm-hex')];
              const bad = [];
              let checked = 0;
              for (let hIdx = 0; hIdx < hexes.length; hIdx++) {
                const hex = hexes[hIdx];
                const hd = hex.querySelector(':scope > .fm-hd');
                if (!hd) continue;
                const hdCells = [...hd.querySelectorAll('.fm-hx i')];
                const cols = hdCells.length;
                if (cols < 8) {
                  bad.push(`hex#${hIdx} hd cols=${cols}`);
                  continue;
                }
                const rows = [...hex.querySelectorAll(':scope > .fm-r')].filter(r => r !== hd);
                const row = rows.find(r => r.querySelectorAll('.fm-hx i').length >= cols);
                if (!row) continue;
                checked++;
                const hdW = hd.getBoundingClientRect().width;
                const rowW = row.getBoundingClientRect().width;
                if (hdW + 0.5 < rowW) {
                  bad.push(`hex#${hIdx} width: hd=${hdW.toFixed(1)} < row=${rowW.toFixed(1)}`);
                }
                const bCells = [...row.querySelectorAll('.fm-hx i')];
                let maxOff = 0, worst = -1;
                for (let i = 0; i < cols; i++) {
                  const hr = hdCells[i].getBoundingClientRect();
                  const br = bCells[i].getBoundingClientRect();
                  const off = Math.abs((hr.left + hr.width / 2) - (br.left + br.width / 2));
                  if (off > maxOff) { maxOff = off; worst = i; }
                }
                if (maxOff > 2) {
                  bad.push(`hex#${hIdx} col ${worst.toString(16).toUpperCase()} off=${maxOff.toFixed(1)}px`);
                }
              }
              return { checked, bad };
            }""")
            expect(res['checked'] >= 1 and not res['bad'],
                   'hexalign %s @%dpx: %d hex views checked, bad=%s'
                   % (chapter, vw, res['checked'], res['bad'][:5]))


CASES = [ppmlab, charsets, magicid, fmtanat, everyday, macos, deb, avif, sqlite, explorer, contrast, hexalign, exifmap, jpegdct, jpegscans, hdrgrid, polyglot, mdtrace, collswitch, gcmtwokeys]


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
