"""Browser tests for the Field Projects (iTERMiNAL) labs (src/ws-9-itp-engine.js, src/ws-9-itp-a.js to -d.js, src/itp.add.css).

First the engine (window.__itp) is compared with Python on the book's own files: hashes, CRC-32, the codecs, Punycode,
HMAC and the PNG chunk walk. Then each lab is found in its chapter, driven with clicks and typing, and its answers are
checked against values computed here from labs/itp/. Last, every Field Projects chapter is opened in both themes and on
a 390 px screen, and the console must stay clean.

usage: python3 test/itpviz.py [case ...]          (needs dist/ served on http://localhost:8765)
"""
import base64, binascii, hashlib, hmac, json, os, re, sqlite3, sys, zlib
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.join(ROOT, 'labs', 'itp')
BASE = 'http://localhost:8765/index.html#'
CHAPTERS = ('itp-intro', 'itp-magic', 'itp-cert', 'itp-pcap', 'itp-binary', 'itp-decode', 'itp-inventory', 'itp-tunnels', 'itp-api', 'itp-extract', 'itp-triage', 'itp-site', 'itp-phone', 'itp-slow')
MAN = json.load(open(os.path.join(LABS, 'manifest.json'), encoding='utf-8'))
problems = []


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def rd(project, name):
    with open(os.path.join(LABS, project, name), 'rb') as f:
        return f.read()


def txt(l):
    return ' '.join(l.inner_text().split())


def lab(page, chapter, name, nth=0):
    if not page.url.endswith('#' + chapter):
        page.goto(BASE + chapter)
        page.wait_for_timeout(600)
    w = page.locator('.wmount[data-w="%s"]' % name).nth(nth)
    w.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    return w


def chip(l, label):
    l.get_by_role('button', name=label, exact=True).first.click()
    l.page.wait_for_timeout(120)


def u8(page, b):
    """A Python bytes value as a JS expression for a Uint8Array."""
    return "window.__itp.b64('%s')" % base64.b64encode(b).decode()


# ---------------------------------------------------------------- the engine against Python
def engine(pg):
    pg.goto(BASE + 'itp-magic'); pg.wait_for_timeout(600)
    for project, name in (('p01-usb', 'vault.bin'), ('p02-pki', 'ca.der'), ('p03-pcap', 'handshake.pcap'), ('p04-bin', 'hello.exe')):
        b = rd(project, name)
        js = pg.evaluate("([s]) => { const I = window.__itp, u = I.b64(s); return [I.hexOf(I.sha256(u)), I.hexOf(I.sha1(u)), I.crc32(u) >>> 0]; }", [base64.b64encode(b).decode()])
        expect(js == [hashlib.sha256(b).hexdigest(), hashlib.sha1(b).hexdigest(), zlib.crc32(b)], 'engine: SHA-256, SHA-1 and CRC-32 of %s match Python' % name)
    key, msg = b'lab-secret', b'header.payload'
    js = pg.evaluate("([k, m]) => window.__itp.hexOf(window.__itp.hmac256(window.__itp.enc(k), window.__itp.enc(m)))", [key.decode(), msg.decode()])
    expect(js == hmac.new(key, msg, hashlib.sha256).hexdigest(), 'engine: HMAC-SHA256 matches Python')
    sample = b'Field Projects \x00\xff lab'
    want = {'b64': base64.b64encode(sample).decode(), 'b32': base64.b32encode(sample).decode(), 'hex': sample.hex(),
            'b64url': base64.urlsafe_b64encode(sample).decode().rstrip('=')}
    for k, v in want.items():
        got = pg.evaluate("([k, s]) => { const c = window.__itp.codec[k]; return c.enc(window.__itp.b64(s)); }", [k, base64.b64encode(sample).decode()])
        expect(got.rstrip('=') == v.rstrip('='), 'engine: codec %s encodes like Python (%s)' % (k, got[:24]))
        back = pg.evaluate("([k, s]) => { const I = window.__itp, c = I.codec[k]; return I.toB64(c.dec(c.enc(I.b64(s)))); }", [k, base64.b64encode(sample).decode()])
        expect(base64.b64decode(back) == sample, 'engine: codec %s round-trips' % k)
    a85 = pg.evaluate("([s]) => window.__itp.codec.a85.enc(window.__itp.b64(s))", [base64.b64encode(sample).decode()])
    expect(a85.replace('<~', '').replace('~>', '') == base64.a85encode(sample).decode(), 'engine: Ascii85 matches Python')
    for host in ('bücher.example', 'pаyroll-example.test', 'xn--mnchen-3ya.test'):
        js = pg.evaluate("h => window.__itp.toASCII(h)", host)
        py = '.'.join(('xn--' + l.encode('punycode').decode()) if any(ord(c) > 127 for c in l) else l for l in host.split('.'))
        expect(js == py, 'engine: Punycode of %s is %s' % (host, py))
    png = rd('p01-usb', 'scan.png')
    chunks = pg.evaluate("([s]) => window.__itp.pngChunks(window.__itp.b64(s)).chunks.map(c => [c.type, c.ok])", [base64.b64encode(png).decode()])
    expect(sum(1 for c in chunks if not c[1]) == 1 and chunks[0][0] == 'IHDR', 'engine: scan.png has one chunk with a bad CRC (%s)' % chunks[:3])


# ---------------------------------------------------------------- P01
WORD = {'png': 'PNG', 'pdf': 'PDF', 'zip': 'ZIP', 'gzip': 'gzip', 'sqlite': 'SQLite', 'wav': 'WAV', 'utf16': 'UTF-16', 'dsstore': 'DS_Store', 'png+zip': 'PNG'}


def magic(pg):
    l = lab(pg, 'itp-magic', 'itpmagic')
    for e in MAN['p01-usb']:
        want = WORD.get(e['real'].replace(' (damaged)', ''))
        if not want:
            continue
        chip(l, e['name'])
        t = txt(l)
        said = t.split('THE BYTES SAY')[-1][:160] if 'THE BYTES SAY' in t else t[-200:]
        expect(want.lower() in said.lower(), 'itpmagic %s: the bytes say %s (%s)' % (e['name'], want, said[:70]))


def crc(pg):
    l = lab(pg, 'itp-magic', 'itpcrc')
    before = txt(l)
    chip(l, 'Try all 256 values')
    after = txt(l)
    expect(after != before and re.search(r'\b(match|matches|fits)\b', after, re.I) is not None, 'itpcrc: trying all 256 values finds a byte whose CRC matches')
    expect('48' in after.split('Try all 256 values')[-1], 'itpcrc: the candidate is 48, the height the CRC remembers')


def dsstore(pg):
    l = lab(pg, 'itp-magic', 'itpdsstore')
    t = txt(l)
    expect('3 of those names are not in the folder' in t, 'itpdsstore: three names the folder no longer has')


# ---------------------------------------------------------------- P02
def chain(pg):
    l = lab(pg, 'itp-cert', 'itpchain')
    for server, word in (('an expired one', 'expired'), ('one not valid yet', 'not yet'), ('a self-signed one', 'self-signed'), ('one for another name', 'name')):
        chip(l, server)
        expect(word in txt(l).lower(), 'itpchain: %s fails on %s' % (server, word))
    chip(l, 'the good certificate'); chip(l, 'only its own certificate')
    expect('21' in txt(l) or 'issuer' in txt(l).lower(), 'itpchain: a leaf without its issuing CA cannot be chained')
    chip(l, 'the issuing CA too')
    t = txt(l).lower()
    expect('trusted' in t or 'every check passes' in t, 'itpchain: the good certificate with its chain passes')


def fingerprint(pg):
    l = lab(pg, 'itp-cert', 'itpfp')
    for name in ('leaf-localhost', 'ca'):
        chip(l, name)
        fp = ':'.join('%02X' % x for x in hashlib.sha256(rd('p02-pki', name + '.der')).digest())
        expect(fp in txt(l), 'itpfp %s: the SHA-256 shown is the hash of the DER file' % name)


# ---------------------------------------------------------------- P03
def pcap(pg):
    l = lab(pg, 'itp-pcap', 'itppcap')
    frames = l.locator('button', has_text='→')
    expect(frames.count() >= 12, 'itppcap: twelve frames listed (%d)' % frames.count())
    frames.nth(1).click(); pg.wait_for_timeout(150)
    expect('192.0.2.80' in txt(l), 'itppcap: frame 2 is the DNS answer with 192.0.2.80')
    chip(l, 'handshake-be.pcap (big-endian)')
    expect('a1 b2 c3 d4' in txt(l), 'itppcap: the big-endian file reads magic a1 b2 c3 d4')


def csum(pg):
    l = lab(pg, 'itp-pcap', 'itpcsum')
    before = txt(l)
    chip(l, 'One router hop (TTL − 1)')
    expect(txt(l) != before, 'itpcsum: one router hop changes the TTL and the checksum')


# ---------------------------------------------------------------- P05
def layers(pg):
    l = lab(pg, 'itp-decode', 'itplayers')
    for step in ('Base64', 'gunzip', 'XOR (best key)', 'read as JSON'):
        chip(l, step)
    t = txt(l)
    expect('0x5a' in t.lower() and '{' in t, 'itplayers: Base64, gunzip, XOR 0x5a, then JSON (%s)' % t[-160:])
    expect('[.]' in t or 'hxxp' in t, 'itplayers: the indicators in the result are defanged')


def url(pg):
    l = lab(pg, 'itp-decode', 'itpurl')
    l.locator('button', has_text='accounts.example.com@').first.click(); pg.wait_for_timeout(120)
    t = txt(l)
    expect('accounts.example.com' in t and 'USER INFO' in t.upper(), 'itpurl: the part before @ is user info, not the host')
    chip(l, 'https://login.pаyroll-example.test/verify')
    expect('xn--' in txt(l), 'itpurl: a Cyrillic а is sent as Punycode')


# ---------------------------------------------------------------- P07, P08
def tunnel(pg):
    l = lab(pg, 'itp-tunnels', 'itptunnel')
    chip(l, '-R remote forward')
    expect('-R 9000:127.0.0.1:3000' in txt(l), 'itptunnel: -R listens on the far host and delivers to your Mac')
    chip(l, 'two')
    expect('-J bastion,bastion-2' in txt(l), 'itptunnel: two jump hosts become -J bastion,bastion-2')
    chip(l, '-D SOCKS proxy')
    expect('-D' in txt(l), 'itptunnel: -D builds a SOCKS proxy')


def agent(pg):
    l = lab(pg, 'itp-tunnels', 'itpagent')
    chip(l, 'agent forwarding (-A)')
    expect('they can use your keys' in txt(l), 'itpagent: agent forwarding lets root on the bastion use your keys')
    chip(l, 'ProxyJump (-J)')
    expect('nothing to steal' in txt(l), 'itpagent: ProxyJump leaves nothing to steal')


def wire(pg):
    l = lab(pg, 'itp-api', 'itpwire')
    send = lambda: l.get_by_role('button', name='Send', exact=True).click()
    first = l.locator('ol.itp-wire li').first
    send()
    expect('No reply' in txt(first), 'itpwire: local API initially disabled')
    l.locator('input[data-o="enabled"]').check()
    for preset, want in (
        ('ping', '"pong":true'),
        ('no token', 'Unauthorized: missing, invalid or expired credential.'),
        ('typo', 'This credential cannot use that command.'),
        ('tab.list', 'This credential cannot use that command.'),
        ('scoped tab.list', '"tabs"'),
        ('not JSON', 'Request was not valid JSON.'),
        ('subscribe', '"subscribed":["session.command.finished"]'),
    ):
        chip(l, preset); send()
        expect(want in txt(first), 'itpwire %s: %s' % (preset, want))
    l.locator('input[data-o="sharedControl"]').check()
    expect(not l.locator('input[data-o="input"]').is_checked(), 'terminal input defaults off')
    expect(not l.locator('input[data-o="browser"]').is_checked(), 'browser control defaults off')
    chip(l, 'send keys'); send()
    expect('This credential cannot use that command.' in txt(first), 'itpwire: terminal.send is refused with input off')
    chip(l, '2 MB line'); send()
    expect('1048576 bytes' in txt(first) and 'connection closed' in txt(first), 'itpwire: a 2 MB line gets one error and the connection is closed')
    chip(l, 'ping')
    count = l.locator('input[data-conns]')
    count.fill('33'); count.dispatch_event('change'); send()
    expect('No reply' in txt(first) and 'connection closed' in txt(first), 'itpwire: the 33rd connection closes silently')
    count.fill('1'); count.dispatch_event('change')
    l.locator('input[data-o="late"]').check(); send()
    expect('No reply' in txt(first) and 'connection closed' in txt(first), 'itpwire: timeout disconnects without a reply')
    l.locator('input[data-o="late"]').uncheck()
    l.locator('input[data-o="stopped"]').check(); send()
    expect('No reply' in txt(first) and 'connection closed' in txt(first), 'itpwire: Emergency Stop disconnects')
    decisions = pg.evaluate("""() => {
        const srv = window.__itp.apiServer({grant: {token: 'expired', expired: true, commands: ['ping']}});
        const scoped = window.__itp.apiServer({grant: {token: 'scoped', workspace: 'Lab', commands: ['connection.list']}});
        return [srv(JSON.stringify({token: 'expired', command: 'ping'})).reply.error,
                scoped(JSON.stringify({token: 'scoped', command: 'connection.list'})).reply.error];
    }""")
    expect(decisions == ['Unauthorized: missing, invalid or expired credential.', 'This credential cannot use that command.'],
           'itpwire: expired credentials and global commands on a scoped grant are refused')


def timeline(pg):
    l = lab(pg, 'itp-api', 'itptimeline')
    n = len(rd('p08-api', 'events.jsonl').splitlines())
    expect('%d of %d events' % (n, n) in txt(l), 'itptimeline: all %d events shown' % n)
    chip(l, 'tab')
    k = sum(1 for x in rd('p08-api', 'events.jsonl').decode().splitlines() if json.loads(x)['event'].startswith('tab.'))
    expect('%d of %d events' % (k, n) in txt(l), 'itptimeline: the tab filter leaves %d' % k)


# ---------------------------------------------------------------- P09
def select(pg):
    l = lab(pg, 'itp-extract', 'itpselect')
    chip(l, 'article.product_pod h3 a::attr(title)')
    t = txt(l)
    expect('A Field Guide to Ports' in t and 'A Field Guide t...' not in t.split('QUERY')[-1].split('TRY')[0], 'itpselect: ::attr(title) gives the full titles')
    chip(l, 'div:hover')
    expect(re.search(r'not (supported|accepted)|unsupported|cannot', txt(l), re.I) is not None, 'itpselect: :hover is refused, as Extract refuses it')


def crawl(pg):
    l = lab(pg, 'itp-extract', 'itpcrawl')
    t = txt(l)
    expect('18 pages' in t and '3 skipped' in t, 'itpcrawl: 18 pages, 3 skipped (robots and another site)')
    expect('/admin/' not in t.split('VISITED')[-1].split('SKIPPED')[0], 'itpcrawl: /admin/ is not visited while robots.txt is obeyed')
    chip(l, '1')
    expect(txt(l) != t, 'itpcrawl: depth 1 visits fewer pages')


# ---------------------------------------------------------------- P10
def path(pg):
    l = lab(pg, 'itp-triage', 'itppath')
    chip(l, 'incident'); chip(l, 'sudo')
    t = txt(l)
    expect('/Users/ada/lab/itp/bin/sudo' in t and 'Writable by others' in t, 'itppath: in the incident PATH the shim runs, and its folder is flagged')
    chip(l, 'clean')
    expect('/usr/bin/sudo' in txt(l), 'itppath: in a clean PATH /usr/bin/sudo runs')


def redact(pg):
    l = lab(pg, 'itp-triage', 'itpredact')
    ta = l.locator('textarea').first
    ta.fill('export AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY\npassword: hunter2\nhello')
    pg.wait_for_timeout(200)
    out = txt(l).split('WHAT WOULD BE SENT')[-1]
    expect('wJalrXUtnFEMI' not in out and 'hunter2' not in out and '[redacted]' in out and 'hello' in out, 'itpredact: secrets masked, ordinary text kept')


def auth(pg):
    l = lab(pg, 'itp-triage', 'itpauth')
    log = rd('p10-incident', 'auth.log').decode()
    fails = len(re.findall(r'Failed password for .* from 203\.0\.113\.45 ', log))
    chip(l, '203.0.113.45')
    t = txt(l)
    expect('FAILED PASSWORDS %d' % fails in t.upper(), 'itpauth: %d failed passwords from 203.0.113.45' % fails)
    expect('A password worked' in t, 'itpauth: it shows the password that worked')


def kit(pg):
    l = lab(pg, 'itp-magic', 'itpkit')
    with pg.expect_download() as d:
        l.get_by_role('button', name=re.compile(r'^Download all')).click()
    p = d.value.path()
    import zipfile
    z = zipfile.ZipFile(p)
    names = sorted(z.namelist())
    ok = all(hashlib.sha256(z.read(n)).hexdigest() == e['sha256'] for e in MAN['p01-usb'] for n in names if n.endswith(e['name']))
    expect(len(names) == len(MAN['p01-usb']) and ok and z.testzip() is None, 'itpkit: the ZIP holds the 11 files, CRCs good, SHA-256 as in the manifest')


# ---------------------------------------------------------------- P11 to P13
def shop(pg):
    l = lab(pg, 'itp-site', 'itpshop')
    want = {x[66:]: x[:64] for x in rd('p11-site', 'release.sha256').decode().splitlines()}
    base = os.path.join(LABS, 'p11-site', 'live')
    live = {os.path.relpath(os.path.join(d, f), base): open(os.path.join(d, f), 'rb').read() for d, _, fs in os.walk(base) for f in fs}
    state = {n: 'not in the release' if n not in want else 'as delivered' if hashlib.sha256(b).hexdigest() == want[n] else 'different' for n, b in live.items()}
    shown = {row.locator('td').nth(0).inner_text(): row.locator('td').nth(1).inner_text() for row in l.locator('tbody tr').all()}
    expect(shown == state, 'itpshop: the page finds the same differences as hashlib %s' % {k: v for k, v in shown.items() if state.get(k) != v})
    chip(l, 'js/cart.js')
    old, new = rd('p11-site', 'release/js/cart.js'), live['js/cart.js']
    expect('{:,} bytes are equal'.format(len(old)) in txt(l) and '%d bytes follow' % (len(new) - len(old)) in txt(l), 'itpshop: cart.js is as delivered, and then one line more')


def zone(pg):
    l = lab(pg, 'itp-site', 'itpzone')
    seen = {}
    for name in ('UTC', 'UTC+1', 'UTC+2', 'UTC−5'):
        chip(l, name)
        seen[name] = 'No contradiction' in txt(l)
    expect(seen == {'UTC': False, 'UTC+1': True, 'UTC+2': False, 'UTC−5': False}, 'itpzone: only UTC+1 has no contradiction %s' % seen)


def database(pg):
    l = lab(pg, 'itp-phone', 'itpdb')
    data = rd('p12-phone', 'messages.db')
    got = pg.evaluate("(b) => { const d = window.__itpsqlite(Uint8Array.from(b)); return { pages: d.pages.length, size: d.size, rows: d.pages.filter(p => p.table === 'message').reduce((n, p) => n + p.records.length, 0), free: d.pages.filter(p => p.kind === 'free').length, tables: d.tables.map(t => t.name) }; }", list(data))
    db = sqlite3.connect('file:%s?mode=ro&immutable=1' % os.path.join(LABS, 'p12-phone', 'messages.db'), uri=True)
    n, names = db.execute('SELECT count(*) FROM message').fetchone()[0], [r[0] for r in db.execute('SELECT name FROM sqlite_master')]
    db.close()
    expect(got == {'pages': len(data) // 4096, 'size': 4096, 'rows': n, 'free': int.from_bytes(data[36:40], 'big'), 'tables': names}, 'itpdb: pages, records and tables as SQLite counts them %s' % got)
    l.locator('[data-find]').fill('4471')
    pg.wait_for_timeout(200)
    expect('door code' in txt(l) and l.locator('mark').count() >= 1, 'itpdb: the deleted message is found in the free space')


def epoch(pg):
    l = lab(pg, 'itp-phone', 'itpepoch')
    for value, day, name in (('789241642000000000', '2026-01-04', 'Apple, nanoseconds'), ('1767736140', '2026-01-06', 'Unix, seconds'), ('13412198378000000', '2026-01-06', 'WebKit')):
        l.locator('input').fill(value)
        pg.wait_for_timeout(80)
        on = l.locator('tr.on')
        expect(on.count() == 1 and name in on.inner_text() and day in on.inner_text(), 'itpepoch: %s is %s in one calendar only' % (value, day))


def slow(pg):
    l = lab(pg, 'itp-slow', 'itpslow')
    right = {'report': 'The server thinks for too long', 'photo': 'Too many bytes for the line', 'old': 'Sent from address to address', 'shop': 'Many small files, one after the other', 'search': 'Usually quick, sometimes terrible', 'till': 'Only one customer at a time'}
    l.get_by_role('button', name='Too many bytes for the line').click()
    expect('Look again' in txt(l), 'itpslow: a wrong diagnosis is refused')
    for page, name in right.items():
        l.locator('[data-n="%s"]' % page).click()
        l.get_by_role('button', name=name).click()
        pg.wait_for_timeout(60)
        expect('That fits' in txt(l), 'itpslow: /%s, %s' % (page, name.lower()))
    expect('All six are diagnosed' in txt(l), 'itpslow: all six are diagnosed')


CASES = [engine, magic, crc, dsstore, chain, fingerprint, pcap, csum, layers, url, tunnel, agent, wire, timeline, select, crawl, path, redact, auth, shop, zone, database, epoch, slow, kit]


def main():
    only = set(sys.argv[1:])
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 1100, 'height': 900}, accept_downloads=True)
        pg = ctx.new_page()
        errs, requests = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in (m.location.get('url') or '') else None)
        pg.on('request', lambda r: requests.append(r.url) if not r.url.startswith(('http://localhost:8765/', 'data:', 'blob:')) else None)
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
                for chapter in ('itp-intro', 'itp-cert', 'itp-triage'):
                    pg.goto(BASE + chapter); pg.wait_for_timeout(500)
                    pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
                    n = pg.locator('.wmount .wg.itp').count()
                    expect(n >= 1, '%s in %s: the labs render (%d)' % (chapter, theme, n))
                    bg = pg.evaluate("() => getComputedStyle(document.querySelector('.wmount .wg.itp')).backgroundColor")
                    expect(bg not in ('rgba(0, 0, 0, 0)', 'transparent'), '%s in %s: the lab has a background (%s)' % (chapter, theme, bg))
            pg.set_viewport_size({'width': 390, 'height': 800})
            for chapter in CHAPTERS:
                pg.goto(BASE + chapter); pg.wait_for_timeout(700)
                over = pg.evaluate("() => { const w = document.documentElement.clientWidth; return [...document.querySelectorAll('.wmount .wg.itp')].filter(e => e.getBoundingClientRect().right > w + 1).length }")
                wide = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                expect(over == 0 and wide <= 1, '%s on a 390 px screen: no lab is wider than the screen, no sideways scroll (%d, %d px)' % (chapter, over, wide))
            expect(not requests, 'the labs make no network requests %s' % requests[:3])
        expect(not errs, 'no page errors or console errors %s' % errs[:3])
        b.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
