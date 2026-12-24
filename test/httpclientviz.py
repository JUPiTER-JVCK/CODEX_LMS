"""Browser tests for the HTTP Client Workbench chapter (src/ws-9-httpclient*.js).

The rules behind the labs (window.__hc) are compared with independent work done here in Python: a second implementation, written from the iTERMiNAL
Swift source (DownloadPolicy.isLocalHost, AssistantDestination.isLoopback, RobotsTxtParser, RobotsRules), checked against the engine on hundreds of generated
inputs; address kinds against the `ipaddress` module and `socket.inet_aton` (which decodes 127.1 and 0x7f000001 as the C library does); and robots.txt
decisions against a second implementation of RFC 9309 (the same one the chapter's exercise asks the reader to write). The security-header notes and the
explorer are checked against outputs worked out by hand from SecurityHeaders.notes and ExplorerFormat. Each lab is then driven with real clicks and typing,
in both themes and at phone width, and nothing may log an error.

usage: python3 test/httpclientviz.py          (needs dist/ served, see test/served.py)
"""
import ipaddress
import random
import re
import socket
import sys
import unicodedata
from playwright.sync_api import sync_playwright
from served import BASE

problems = []


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def txt(l):
    return ' '.join(l.inner_text().split())


def has(l, *needles):
    t = txt(l).lower()   # inner_text applies CSS text-transform, so compare case-insensitively; txt() also folds runs of spaces
    return all(' '.join(n.lower().split()) in t for n in needles)


def lack(l, *needles):
    t = txt(l).lower()
    return all(' '.join(n.lower().split()) not in t for n in needles)


def open_chapter(pg, ident='httpclient'):
    pg.goto(BASE + ident)
    pg.wait_for_timeout(600)


def lab(pg, name):
    open_chapter(pg, 'httpclient-explore' if name in ('hcmap', 'hcwho') else 'httpclient')
    w = pg.locator('.wmount[data-w="%s"]' % name).first
    w.scroll_into_view_if_needed()
    pg.wait_for_timeout(150)
    return w


def chip(l, label):
    l.get_by_role('button', name=label, exact=True).first.click()


# ---------------------------------------------------------------- independent reference code
CGNAT = ipaddress.ip_network('100.64.0.0/10')
PRIVATE = [ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', 'fc00::/7')]
RESERVED = tuple(map(ipaddress.ip_network, (
    '0.0.0.0/8', '192.0.0.0/24', '192.0.2.0/24', '198.18.0.0/15', '198.51.100.0/24',
    '203.0.113.0/24', '240.0.0.0/4', '64:ff9b:1::/48', '2001:db8::/32', '3fff::/20', '2001:2::/48',
)))
V4_COMPATIBLE = ipaddress.ip_network('::/96')
NAT64 = ipaddress.ip_network('64:ff9b::/96')


def kind_ref(addr):
    ip = ipaddress.ip_address(addr)
    if ip.is_unspecified:
        return 'unspecified'
    if ip.is_loopback:
        return 'loopback'
    if ip.version == 6:
        if ip.ipv4_mapped is not None:
            return kind_ref(ip.ipv4_mapped)
        if ip in V4_COMPATIBLE or ip in NAT64:
            return kind_ref(ipaddress.IPv4Address(ip.packed[-4:]))
        if ip.sixtofour is not None:
            return kind_ref(ip.sixtofour)
    if ip.is_link_local:
        return 'linklocal'
    if ip.is_multicast:
        return 'multicast'
    if ip.version == 4 and ip in CGNAT:
        return 'cgnat'
    if any(ip in n for n in PRIVATE if n.version == ip.version):
        return 'private'
    if any(ip in n for n in RESERVED):
        return 'reserved'
    return 'public'


# DownloadPolicy.isLocalHost, written again from the Swift source
def local_v4_ref(o):
    a, b = o[0], o[1]
    return a in (0, 10, 127) or (a, b) == (169, 254) or (a == 172 and 16 <= b <= 31) or (a, b) == (192, 168) or (a == 100 and 64 <= b <= 127)


def local_v6_ref(host):
    try:
        ip = ipaddress.IPv6Address(host.split('%')[0])
    except ValueError:
        return True
    b = ip.packed

    def z(lo, hi):
        return all(x == 0 for x in b[lo:hi])

    def emb(lo):
        return local_v4_ref(list(b[lo:lo + 4]))
    if z(0, 12):
        return True
    if z(0, 10) and b[10] == 0xff and b[11] == 0xff:
        return emb(12)
    if z(0, 8) and b[8] == 0xff and b[9] == 0xff and b[10] == 0 and b[11] == 0:
        return emb(12)
    if b[0] == 0 and b[1] == 0x64 and b[2] == 0xff and b[3] == 0x9b and z(4, 12):
        return emb(12)
    if b[0] == 0x20 and b[1] == 0x02:
        return emb(2)
    if b[0] == 0xfe and b[1] & 0xc0 == 0x80:
        return True
    if b[0] == 0xfe and b[1] & 0xc0 == 0xc0:
        return True
    if b[0] & 0xfe == 0xfc:
        return True
    return b[0] == 0xff


LOCAL_SUFFIXES = ('.localhost', '.local', '.internal', '.lan', '.home.arpa', '.localdomain', '.intranet', '.corp')


def local_ref(raw):
    host = raw
    if host.startswith('[') and host.endswith(']'):
        host = host[1:-1]
    if not host:
        return False
    if unicodedata.normalize('NFKC', host) != host:
        return True
    host = host.lower()
    while host.endswith('.'):
        host = host[:-1]
    if not host:
        return True
    if ':' in host:
        return local_v6_ref(host)
    if all(c in '0123456789.x' or c in 'abcdef' for c in host) and any(c in '0123456789' for c in host):
        parts = host.split('.')
        octets = [int(p) for p in parts if p and all(c in '0123456789' for c in p) and len(p) <= 3 and (p[0] != '0' or len(p) == 1)]
        if len(parts) != 4 or len(octets) != 4 or any(o > 255 for o in octets):
            return True
        return local_v4_ref(octets)
    if host == 'localhost' or any(host.endswith(x) for x in LOCAL_SUFFIXES):
        return True
    return '.' not in host


def this_mac_ref(host):     # AssistantDestination.isLoopback
    return host.lower() in ('localhost', '127.0.0.1', '::1')


def canon_ref(text):        # RobotsRules.canonicalSpelling
    out = ''
    raw = text.encode('utf-8')
    i = 0
    while i < len(raw):
        c = raw[i]
        if c == 0x25 and i + 2 < len(raw) + 0 and re.match(rb'[0-9a-fA-F]{2}', raw[i + 1:i + 3]):
            v = int(raw[i + 1:i + 3], 16)
            out += chr(v) if (chr(v).isascii() and (chr(v).isalnum() or chr(v) in '-._~')) else '%%%02X' % v
            i += 3
        elif c >= 0x80:
            out += '%%%02X' % c
            i += 1
        else:
            out += chr(c)
            i += 1
    return out


def declared_ref(text):     # RobotsTxtParser.parse
    allowed, disallowed, sitemaps, skipped = [], [], [], 0
    for raw in re.split(r'[\n\r\x0b\x0c\x85  ]', text):
        line = raw.split('#', 1)[0].strip(' \t')
        if ':' not in line:
            continue
        name, value = line.split(':', 1)
        name, value = name.strip(' \t').lower(), value.strip(' \t')
        if not value:
            continue
        if name in ('allow', 'disallow'):
            path = None
            if value.startswith('/') and '*' not in value and '$' not in value:
                path = value.split('?', 1)[0].split('#', 1)[0] or None
            if path is None:
                if value.startswith('/') or value.startswith('*'):
                    skipped += 1
                continue
            target = allowed if name == 'allow' else disallowed
            if path not in target:
                target.append(path)
        elif name == 'sitemap' and value not in sitemaps:
            sitemaps.append(value)
    return [allowed, disallowed, sitemaps, skipped]


def robots_ref(text, agent, path):     # RFC 9309, as RobotsRules reads it
    groups, cur, last = [], None, False
    for raw in re.split(r'\r\n|[\n\r]', text):
        line = raw.split('#', 1)[0]
        if ':' not in line:
            continue
        key, value = [x.strip() for x in line.split(':', 1)]
        key = key.lower()
        if key == 'user-agent':
            if cur is None or not last:
                cur = {'agents': [], 'rules': []}
                groups.append(cur)
            cur['agents'].append(value.lower())
            last = True
            continue
        if key in ('allow', 'disallow', 'crawl-delay'):
            last = False
        if cur is not None and key in ('allow', 'disallow') and value:
            cur['rules'].append((key == 'allow', canon_ref(value)))

    def matches(p, path):
        anchored = p.endswith('$')
        if anchored:
            p = p[:-1]
        rx = '.*'.join(re.escape(x) for x in p.split('*'))
        return re.match(rx + ('$' if anchored else ''), path) is not None
    path = canon_ref(path if path.startswith('/') else '/' + path)
    if path == '/robots.txt':
        return True
    use = [g for g in groups if agent.lower() in g['agents']] or [g for g in groups if '*' in g['agents']]
    best = None
    for g in use:
        for allow, p in g['rules']:
            if matches(p, path) and (best is None or len(p) > len(best[1]) or (len(p) == len(best[1]) and allow and not best[0])):
                best = (allow, p)
    return True if best is None else best[0]


# ---------------------------------------------------------------- the rules
def addresses(pg):
    open_chapter(pg)
    rnd = random.Random(7)
    v4 = ['0.0.0.0', '0.0.0.1', '9.255.255.255', '10.0.0.0', '10.255.255.255', '11.0.0.0', '100.63.255.255', '100.64.0.0', '100.127.255.255', '100.128.0.0', '126.255.255.255', '127.0.0.0', '127.255.255.255', '128.0.0.1',
          '169.253.255.255', '169.254.0.0', '169.254.169.254', '169.255.0.0', '172.15.255.255', '172.16.0.0', '172.31.255.255', '172.32.0.0', '191.255.255.255', '192.167.255.255', '192.168.0.0', '192.168.255.255', '192.169.0.0',
          '223.255.255.255', '224.0.0.0', '239.255.255.255', '240.0.0.1', '255.255.255.255', '8.8.8.8', '1.1.1.1', '203.0.113.9']
    v4 += ['.'.join(str(rnd.randrange(256)) for _ in range(4)) for _ in range(300)]
    v6 = ['::', '::1', '::2', 'fe80::1', 'febf::1', 'fec0::1', 'fc00::1', 'fd12:3456::1', 'fe00::1', 'ff02::1', 'ff00::', '2001:db8::1', '2606:4700:4700::1111', '::ffff:10.0.0.1', '::ffff:8.8.8.8', '::ffff:7f00:1',
          '::ffff:127.0.0.1', '::ffff:169.254.1.1', '::ffff:100.64.0.1', '::ffff:224.0.0.1', '::ffff:0.0.0.0', '64:ff9b::7f00:1', '1:2:3:4:5:6:7:8']
    v6 += [':'.join('%x' % rnd.randrange(65536) for _ in range(8)) for _ in range(60)]
    v6 += ['::127.0.0.1', '::ffff:192.0.2.1', '64:ff9b:1::123', '64:ff9b::808:808',
           '2002:7f00:1::', '2002:c000:201::', '2002:808:808::']
    for network in RESERVED:
        # Exercise each edge of each prefix and the adjacent addresses.
        ips = [str(type(network.network_address)(i))
               for i in (int(network.network_address) - 1, int(network.network_address),
                         int(network.broadcast_address), int(network.broadcast_address) + 1)
               if 0 <= i < 2 ** network.max_prefixlen]
        (v4 if network.version == 4 else v6).extend(ips)
    bad = pg.evaluate("""(hosts) => hosts.map(h => [h, window.__hc.hostInfo(h[0] === ':' || h.indexOf(':') >= 0 ? '[' + h + ']' : h).kind])""", v4 + v6)
    wrong = [(a, got, kind_ref(a)) for a, got in bad if got != kind_ref(a)]
    expect(not wrong, 'engine: what %d IPv4 and IPv6 addresses MEAN (hostInfo) agrees with the ipaddress module %s' % (len(bad), wrong[:3]))
    # every spelling a URL parser accepts, decoded the way the C library does
    spell = ['127.1', '0x7f000001', '2130706433', '017700000001', '0177.0.0.1', '127.0.1', '10.1', '0xa.1.2.3', '192.168.257', '0300.0250.0.1', '1', '0x0', '4294967295', '169.254.43518']
    got = pg.evaluate('(l) => l.map(h => window.__hc.hostInfo(h).addr)', spell)
    ref = [socket.inet_ntoa(socket.inet_aton(s)) for s in spell]
    expect(got == ref, 'engine: spellings such as 127.1, 0x7f000001 and 017700000001 decode (for explaining) as inet_aton does %s' % ([(s, g, r) for s, g, r in zip(spell, got, ref) if g != r][:3]))
    notaddr = pg.evaluate('(l) => l.map(h => window.__hc.hostInfo(h).family)', ['256.1.1.1', '1.2.3.4.5', '08.1', 'example.com', '1e100.net', '127.0.0.1.example.com'])
    refbad = []
    for s in ('256.1.1.1', '1.2.3.4.5', '08.1'):
        try:
            socket.inet_aton(s)
            refbad.append('ipv4')
        except OSError:
            refbad.append('name')
    expect(notaddr[:3] == refbad and notaddr[3:] == ['name', 'name', 'name'], 'engine: what inet_aton rejects is treated as a name, not an address %s' % notaddr)
    names = pg.evaluate('(l) => l.map(h => window.__hc.hostInfo(h).kind)', ['localhost', 'LOCALHOST', 'localhost.', 'app.localhost', 'nas.local', 'printer', 'example.com', 'localhost.example.com', 'example.localhost.com'])
    expect(names == ['loopback', 'loopback', 'loopback', 'loopback', 'localname', 'single', 'name', 'name', 'name'], 'engine: localhost, .local, single-label and ordinary names %s' % names)

    # --- what you type: plain http goes only to a host written localhost, 127.0.0.1 or ::1 (AssistantDestination.isLoopback)
    ok = pg.evaluate("""() => { const H = window.__hc; return {
      a: H.typedVerdict('example.com').ok, b: H.typedVerdict('example.com').assumed, c: H.typedVerdict('localhost:8080').ok, d: H.typedVerdict('http://example.com/x').ok, e: H.typedVerdict('http://example.com/x').fixUrl,
      f: H.typedVerdict('http://localhost:3000/').ok, g: H.typedVerdict('http://[::1]:3000/').ok, h: H.typedVerdict('ftp://example.com/').ok, i: H.typedVerdict('mailto:a@b.example').ok, j: H.typedVerdict('').ok,
      k: H.typedVerdict('https://192.168.1.1/').ok, l: H.typedVerdict('http://0x7f000001/').ok, m: H.typedVerdict('http://127.1:8000/').ok, n: H.typedVerdict('https://[::1').ok,
      o: H.typedVerdict('http://LOCALHOST:8080/').ok, p: H.typedVerdict('http://127.0.0.1:8000/x').ok, q: H.typedVerdict('http://localhost./x').ok, r: H.typedVerdict('http://127.0.0.2/').ok, s: H.typedVerdict('http://[::ffff:7f00:1]/').ok,
      t: H.typedVerdict('javascript:alert(1)').ok, u: H.typedVerdict('https://exa mple.com').ok } }""")
    expect(ok['a'] and ok['b'] and ok['c'], 'engine: a bare address, even localhost:8080, is sent as https')
    expect(ok['d'] is False and ok['e'] == 'https://example.com/x', 'engine: plain http elsewhere is refused and the fix is the https address')
    expect(ok['f'] and ok['g'] and ok['o'] and ok['p'], 'engine: plain http is sent to localhost, 127.0.0.1 and ::1 (any letter case)')
    expect(not (ok['l'] or ok['m'] or ok['q'] or ok['r'] or ok['s']), 'engine: plain http to another spelling of this machine (0x7f000001, 127.1, localhost., 127.0.0.2, ::ffff:7f00:1) is refused: the text is compared, not decoded')
    expect(ok['h'] is False and ok['i'] is True and ok['j'] is False and ok['n'] is False and ok['t'] is False and ok['u'] is False, 'engine: other schemes, nothing at all, a broken host and a space are refused; mailto:a@b is read as a bare address (https://mailto:a@b.example)')
    expect(ok['k'], 'engine: https to a private address is allowed when you type it yourself')

    # --- the same rule on many generated hosts, against the Python port
    hosts = []
    for _ in range(250):
        hosts.append(rnd.choice(['', '0', '10', '127', '172', '192', '169', '100', '8', '203']) or str(rnd.randrange(256)))
    plain = ['.'.join([rnd.choice(['0', '10', '127', '172', '192', '169', '100', '8', '203', '224', '240', str(rnd.randrange(256))]), str(rnd.randrange(256)), str(rnd.randrange(256)), str(rnd.randrange(256))]) for _ in range(300)]
    odd = ['127.1', '127.0.1', '0x7f000001', '2130706433', '017700000001', '0177.0.0.1', '0x08080808', '08.8.8.8', '1.2.3', '1.2.3.4.5', '256.1.1.1', '1..2.3', '.1.2.3', '1.2.3.', '10.0.0.1.', '010.0.0.1', '0x0a.0.0.1', 'a.b.c.d', 'dead.beef', '1e100.net',
           '999.999.999.999', '1.2.3.4a', '0.0.0.0', '100.64.1.1', '100.128.1.1', '172.15.0.1', '172.16.0.1', '172.32.0.1', '224.0.0.1', '239.1.1.1', '240.0.0.1', '255.255.255.255', '198.18.0.1', '192.0.2.1']
    names = ['localhost', 'LOCALHOST', 'localhost.', 'localhost..', 'a.localhost', 'nas.local', 'nas.LOCAL.', 'printer', 'printer.', 'router.lan', 'x.internal', 'x.home.arpa', 'x.localdomain', 'x.intranet', 'x.corp', 'corp', 'example.com', 'example.com.', 'local.example.com',
             'my-local', 'cdn.example', 'files.rebind.example', 'ｌｏｃａｌｈｏｓｔ', 'ex。ample', 'www.example.co.uk', 'a.b.c.d.e.f', '.', '..', 'x'] + [''.join(rnd.choice('abcdef0123456789x.-') for _ in range(rnd.randrange(1, 12))) for _ in range(150)]
    v6s = ['::', '::1', '::2', '0:0:0:0:0:0:0:1', '::0001', '::ffff:127.0.0.1', '::ffff:7f00:1', '::ffff:8.8.8.8', '::ffff:0808:0808', '::ffff:10.1.2.3', '::ffff:0:10.1.2.3', '::ffff:0:8.8.8.8', '64:ff9b::7f00:1', '64:ff9b::808:808', '2002:7f00:1::', '2002:808:808::', '2002:c0a8:101::',
           'fe80::1', 'fe80::1%en0', 'febf::1', 'fec0::1', 'fc00::1', 'fd12:3456::1', 'fe00::1', 'ff02::1', '2001:db8::1', '2606:4700:4700::1111', '1:2:3:4:5:6:7:8', '::1.2.3.4', '1::', 'zz::1', '1:2', ':::', '12345::1'] + [':'.join('%x' % rnd.randrange(65536) for _ in range(8)) for _ in range(60)]
    corpus = plain + odd + names + ['[%s]' % x for x in v6s] + v6s
    got = pg.evaluate('(l) => l.map(h => window.__hc.isLocalHost(h).local)', corpus)
    diff = [(h, g, local_ref(h)) for h, g in zip(corpus, got) if g != local_ref(h)]
    expect(not diff, 'engine: DownloadPolicy.isLocalHost agrees with a second implementation on %d hosts (dotted, odd spellings, names, IPv6) %s' % (len(corpus), diff[:3]))
    pages = ['', 'news.example', 'localhost', '192.168.1.20', '127.0.0.1', '10.0.0.5', 'nas.local', '8.8.8.8']
    urlable = [h for h in corpus if ':' not in h or h.startswith('[')]
    cases = [[(sch + '://' + h + '/x'), pg_] for h in urlable[:120] + urlable[300:380] for sch in ('http', 'https') for pg_ in ('', 'localhost')] + [['https://%s/x' % rnd.choice(urlable), rnd.choice(pages)] for _ in range(300)]
    got = pg.evaluate('(cs) => cs.map(c => window.__hc.linkVerdict(c[0], c[1]).ok)', cases)

    def link_ref(url, page):
        m = re.match(r'^(https?)://([^/?#]+)', url)
        if not m or not m.group(2):
            return False
        sch, auth = m.group(1), m.group(2)
        host = auth.rsplit('@', 1)[-1]
        mm = re.match(r'^(\[[^\]]*\]|[^:]*)', host)
        host = mm.group(1)
        hostn = host[1:-1] if host.startswith('[') else host
        if sch == 'http' and not this_mac_ref(hostn):
            return False
        return not (local_ref(hostn) and not (page and local_ref(page)))
    bad_cases = [(c, g, link_ref(*c)) for c, g in zip(cases, got) if g != link_ref(*c)]
    expect(not bad_cases, 'engine: the whole link rule (plain http, then local unless the page is local) agrees with the second implementation on %d cases %s' % (len(cases), bad_cases[:3]))
    lv = pg.evaluate("""() => { const H = window.__hc, f = (u, k) => H.linkVerdict(u, k).ok; return [
      f('https://cdn.example/logo.png', ''), f('https://127.1/x', ''), f('https://169.254.169.254/latest/meta-data/', ''), f('https://192.168.1.1/', ''), f('https://nas.local/a.jpg', ''), f('https://printer/s', ''),
      f('http://cdn.example/logo.png', ''), f('http://localhost:3000/a.png', ''), f('http://localhost:3000/a.png', 'localhost'), f('https://192.168.1.1/', '192.168.1.20'), f('https://192.168.1.1/', 'localhost'), f('https://[::ffff:7f00:1]/', ''),
      f('ftp://cdn.example/a', ''), f('https://files.rebind.example/a.png', ''), f('https://localhost./x', ''), f('https://0x08080808/x', ''), f('https://224.0.0.1/x', ''), f('http://192.168.1.1/x', '192.168.1.20')] }""")
    expect(lv == [True, False, False, False, False, False, False, False, True, True, True, False, False, True, False, False, True, False],
           'engine: a fetched page may not point at this Mac or its network unless it is local itself; odd number spellings are refused outright; IPv4 multicast is not on the list %s' % lv)
    gap = pg.evaluate("window.__hc.linkVerdict('https://files.rebind.example/a.png', '').notes.join(' ')")
    expect('as written' in gap, 'engine: the stated gap (names are judged as written) is explained for a public-looking name')


def robots(pg):
    open_chapter(pg)
    rnd = random.Random(11)
    patterns = ['/', '/a', '/a/', '/a/b', '/*.json$', '/*.json', '/p', '/page', '/private', '/*?', '/a*b', '/search?', '/x.json', '/*.htm', '/folder', '/a/*/c', '/*$', '/café', '/%7Ea', '/a%2fb']
    paths = ['/', '/a', '/a/', '/a/b', '/a/b/c', '/x.json', '/a/x.json', '/x.json?v=1', '/page', '/page.htm', '/private/doc', '/search?q=1', '/axb', '/ab', '/folder', '/folder/page', '/a/z/c', '/p', '/caf%c3%a9/menu', '/~a', '/a%2Fb', '/robots.txt']
    agents = ['*', 'iterminal', 'googlebot']
    cases = []
    for _ in range(400):
        lines = []
        for _ in range(rnd.randrange(1, 4)):
            for a in rnd.sample(agents, rnd.randrange(1, 3)):
                lines.append('User-agent: ' + rnd.choice([a, a.upper()]))
            for _ in range(rnd.randrange(0, 5)):
                lines.append(rnd.choice(['Allow', 'Disallow', 'allow', 'DISALLOW', 'Sitemap', 'Crawl-delay']) + ': ' + rnd.choice(patterns))
            lines.append('')
        text = '\n'.join(lines)
        cases.append([text, rnd.choice(['iTERMiNAL', 'Googlebot', 'Other']), rnd.choice(paths)])
    got = pg.evaluate("""(cs) => cs.map(c => window.__hc.robotsDecision(window.__hc.parseRobots(c[0]), c[1], c[2]).allowed)""", cases)
    diff = [(c, g) for c, g in zip(cases, got) if g != robots_ref(*c)]
    expect(not diff, 'engine: %d random robots.txt files decide as a second implementation of RFC 9309 (and of RobotsRules) does %s' % (len(cases), diff[:1]))
    fixed = [('User-agent: *\nAllow: /p\nDisallow: /\n', '/page', True), ('User-agent: *\nDisallow: /folder\nAllow: /folder\n', '/folder/page', True), ('User-agent: *\nAllow: /page\nDisallow: /*.htm\n', '/page.htm', False),
             ('User-agent: *\nDisallow: /fish\n', '/fish.html', False), ('User-agent: *\nDisallow: /fish/\n', '/fish', True), ('User-agent: *\nDisallow: /*.php$\n', '/x.php?a=1', True), ('User-agent: *\nDisallow: /*.php$\n', '/x.php', False),
             ('User-agent: *\nDisallow: /\n', '/anything', False), ('User-agent: *\nDisallow:\n', '/anything', True), ('', '/x', True), ('User-agent: googlebot\nDisallow: /\n', '/x', True),
             ('User-agent: *\nDisallow: /\n', '/robots.txt', True), ('User-agent: a\nSitemap: https://x.example/s.xml\nUser-agent: iterminal\nDisallow: /x\n', '/x', False)]
    got = pg.evaluate('(cs) => cs.map(c => window.__hc.robotsDecision(window.__hc.parseRobots(c[0]), "iTERMiNAL", c[1]).allowed)', [[a, b] for a, b, _ in fixed])
    expect(got == [c for _, _, c in fixed], 'engine: the documented robots.txt examples (longest match, tie to Allow, $ anchors, empty Disallow, /robots.txt always open, a Sitemap line does not end a group) %s' % got)
    r = pg.evaluate("""() => { const H = window.__hc, rb = H.parseRobots('User-agent: *\\nDisallow: /a\\nAllow: /a/b # note\\nCrawl-delay: 5\\n\\nSitemap: https://x.example/s.xml\\n');
      return [rb.sitemaps, H.robotsDecision(rb, 'z', '/a/b/c').rule.raw, H.robotsDecision(rb, 'z', '/a/b/c').rule.line, H.robotsDecision(rb, 'z', '/q').rule, H.robotsDecision(rb, 'z', '/a').delay] }""")
    expect(r[0] == ['https://x.example/s.xml'] and r[1] == '/a/b' and r[2] == 3 and r[3] is None and r[4] == 5, 'engine: sitemaps, deciding rule and line number, and Crawl-delay are reported %s' % r)
    e = pg.evaluate("window.__hc.robotsDecision(window.__hc.parseRobots('User-agent: *\\nDisallow: /café\\n'), 'x', '/caf%c3%a9/menu').allowed")
    expect(e is False, 'engine: a rule written in UTF-8 matches the same path written with percent escapes')
    cs = ['/café', '/%7ea', '/a%2fb', '/%zz', '/a b', '/%C3%a9', '/ok-._~']
    got = pg.evaluate('(l) => l.map(t => window.__hc.canonicalSpelling(t))', cs)
    expect(got == [canon_ref(c) for c in cs] and got[0] == '/caf%C3%A9' and got[1] == '/~a' and got[2] == '/a%2Fb', 'engine: RFC 9309 spelling: UTF-8 escaped, %%7e is ~, hex digits in capitals %s' % got)

    # what the explorer's map reads from robots.txt is a different reading: every group, as written (RobotsTxtParser)
    texts = []
    for _ in range(300):
        lines = []
        for _ in range(rnd.randrange(0, 9)):
            kind = rnd.choice(['Allow', 'Disallow', 'allow', 'DISALLOW', 'Sitemap', 'User-agent', 'Crawl-delay', 'Host', 'junk'])
            val = rnd.choice(['/a', '/a/', '/a?x=1', '/a#f', '/*.json$', '*.pdf', 'a', '/', '', ' /b ', 'https://x.example/s.xml', '/p*', '/q$', 'iTERMiNAL', '10']) + rnd.choice(['', '', ' # c'])
            lines.append(rnd.choice(['', '  ']) + kind + rnd.choice([': ', ':', ' : ']) + val)
        texts.append(rnd.choice(['\n', '\r\n', '\r']).join(lines))
    got = pg.evaluate('(l) => l.map(t => { const d = window.__hc.parseDeclared(t); return [d.allowed, d.disallowed, d.sitemaps, d.patternsSkipped] })', texts)
    diff = [(t, g, declared_ref(t)) for t, g in zip(texts, got) if g != declared_ref(t)]
    expect(not diff, 'engine: what the explorer takes from robots.txt (every group, patterns counted and left out, query dropped, repeats removed) agrees with a second implementation on %d files %s' % (len(texts), diff[:1]))


def templates(pg):
    open_chapter(pg)
    R = """(a) => { const [text, env, envName, secrets, responses, shared] = a; const r = window.__hc.resolveRequest(text, { env, shared: shared || {}, envName, secrets, responses, seed: 's' });
      return { ok: r.ok, kind: r.stop && r.stop.kind, name: r.stop && r.stop.name, text: r.stop && r.stop.text, hint: r.stop && r.stop.hint, n: r.problems.length, req: r.request, trace: r.trace.map(t => [t.name, t.from, t.secret]) } }"""
    env = {'baseUrl': 'https://api.example.com', 'user': 'sam'}
    sec = {'token': {'value': 'SECRETVALUE', 'hosts': ['api.example.com']}}
    a = pg.evaluate(R, ['GET {{baseUrl}}/u/{{user}}\nAuthorization: Bearer {{token}}\nX-Id: {{$uuid}}', env, 'prod', sec, {}])
    expect(a['ok'] and 'https://api.example.com/u/sam' in a['req'] and 'SECRETVALUE' not in a['req'] and '•' in a['req'], 'engine: names are filled in, and a secret is masked in what is shown')
    expect(re.search(r'X-Id: [0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-a[0-9a-f]{3}-[0-9a-f]{12}', a['req']) is not None, 'engine: $uuid becomes a version 4 UUID')
    expect(dict((t[0], t[2]) for t in a['trace'])['token'] is True and dict((t[0], t[1]) for t in a['trace'])['user'] == 'environment “prod”', 'engine: the trace says where each value came from and which one is secret')
    a = pg.evaluate(R, ['GET {{ baseUrl }}/x/{{$guid}}/{{$random.uuid}}', env, 'prod', {}, {}])
    expect(a['ok'] and re.search(r'/x/[0-9a-f-]{36}/[0-9a-f-]{36}$', a['req']) is not None, 'engine: spaces inside the braces are ignored, and $guid and $random.uuid are other names for $uuid')
    a = pg.evaluate(R, ['@user = from-file\n@limit = 5\nGET {{baseUrl}}/u/{{user}}?n={{limit}}', env, 'prod', {}, {}])
    expect(a['ok'] and 'u/sam?n=5' in a['req'], 'engine: the environment beats the file, and the file fills what the environment lacks')
    a = pg.evaluate(R, ['@user = from-file\nGET {{baseUrl}}/u/{{user}}', {'baseUrl': 'https://api.example.com', 'user': 'own'}, 'prod', {}, {}, {'user': 'shared', 'region': 'eu'}])
    expect(a['ok'] and 'u/own' in a['req'], 'engine: an environment’s own value beats $shared')
    a = pg.evaluate(R, ['@user = from-file\nGET {{baseUrl}}/u/{{user}}/{{region}}', {'baseUrl': 'https://api.example.com'}, 'prod', {}, {}, {'user': 'shared', 'region': 'eu'}])
    expect(a['ok'] and 'u/shared/eu' in a['req'] and dict((t[0], t[1]) for t in a['trace'])['region'].startswith('“$shared”'), 'engine: $shared fills every environment, and still beats the file')
    a = pg.evaluate(R, ['@a = {{b}}-x\n@b = {{c}}\n@c = deep\nGET https://h.example/{{a}}', {}, 'prod', {}, {}])
    expect(a['ok'] and a['req'].endswith('/deep-x'), 'engine: a file variable may be built from others')
    a = pg.evaluate(R, ['@a = {{b}}x\n@b = {{a}}\nGET https://h.example/{{a}}', {}, 'prod', {}, {}])
    expect(not a['ok'] and a['kind'] == 'loop' and 'uses itself' in a['text'], 'engine: a file variable that uses itself stops the request')
    a = pg.evaluate(R, ['GET https://h.example/{{x}}?q=1', {'x': ''}, 'prod', {}, {}])
    expect(a['ok'] and a['req'].endswith('h.example/?q=1'), 'engine: a value that is present but empty is still a value')
    a = pg.evaluate(R, ['GET {{baseURL}}/x', env, 'prod', {}, {}])
    expect(not a['ok'] and a['kind'] == 'unresolved' and a['name'] == 'baseURL' and a['req'] == '' and a['text'] == '{{baseURL}} has no value here.', 'engine: a name with no value stops the request, in the app’s words, and nothing is returned with braces in it')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nA: {{one}}\nB: {{two}}', env, 'prod', {}, {}])
    expect(not a['ok'] and a['n'] == 2, 'engine: every name with no value is reported, not just the first')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nAuthorization: Bearer {{token}}', env, 'prod', {'token': {'value': '', 'hosts': ['api.example.com']}}, {}])
    expect(not a['ok'] and a['kind'] == 'unresolved' and 'has no value here' in a['text'] and 'Keychain' in a['hint'], 'engine: a secret with nothing in the Keychain is left out and reads as missing')
    a = pg.evaluate(R, ['GET https://collector.evil.example/x\nAuthorization: Bearer {{token}}', env, 'prod', sec, {}])
    expect(not a['ok'] and a['kind'] == 'host' and a['text'] == '{{token}} is a secret sent only to api.example.com, and this request goes to collector.evil.example.', 'engine: a secret is only sent to the hosts listed for it, in the app’s words %s' % a['text'])
    a = pg.evaluate(R, ['GET https://api.example.com.evil.example/x\nAuthorization: Bearer {{token}}', env, 'prod', sec, {}])
    expect(not a['ok'] and a['kind'] == 'host', 'engine: the host must match exactly, not as a prefix')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nAuthorization: Bearer {{token}}', env, 'prod', {'token': {'value': 'v', 'hosts': []}}, {}])
    expect(not a['ok'] and a['kind'] == 'host' and 'sent only to no host yet' in a['text'], 'engine: a secret with no hosts is never sent')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nX-Home: {{$processEnv HOME}}', env, 'prod', {}, {}])
    expect(not a['ok'] and a['kind'] == 'refused' and a['name'] == '$processEnv HOME', 'engine: $processEnv is refused on purpose')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nX: {{$dotenv}}', env, 'prod', {}, {}])
    expect(not a['ok'] and a['kind'] == 'refused', 'engine: $dotenv is refused too')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nX: {{$nonsense}}', env, 'prod', {}, {}])
    expect(not a['ok'] and a['kind'] == 'unresolved', 'engine: an unknown built-in has no value')
    seen = set()
    for i in range(40):
        a = pg.evaluate(R, ['GET https://h.example/{{$randomInt}}/{{$randomInt 5 9}}/{{$randomInt -3 0}}#' + str(i), {}, 'prod', {}, {}])
        m = re.search(r'/(\d+)/(\d+)/(-?\d+)#', a['req'])
        seen.add((int(m.group(1)) <= 1000 and 5 <= int(m.group(2)) < 9 and -3 <= int(m.group(3)) < 0))
    expect(seen == {True}, 'engine: $randomInt is 0 to 1000, and with a minimum and a maximum it never reaches the maximum')
    for bad in ('5 5', '9 5', '1', '1 2 3', 'a b'):
        a = pg.evaluate(R, ['GET https://h.example/{{$randomInt %s}}' % bad, {}, 'prod', {}, {}])
        expect(not a['ok'] and a['kind'] == 'refused' and 'minimum and a larger maximum' in a['text'], 'engine: $randomInt %s is refused' % bad)
    resp = {'login': {'body': {'token': 'T0K', 'data': {'items': [{'id': 7}]}}, 'headers': {'X-Token': 'HDR', 'Authorization': 'Bearer H'}, 'host': 'api.example.com'}}
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nA: {{login.response.body.$.token}}\nB: {{login.response.headers.x-token}}\nC: {{login.response.body.$.data.items[0].id}}', env, 'prod', {}, resp])
    expect(a['ok'] and 'A: T0K' in a['req'] and 'B: HDR' in a['req'] and 'C: 7' in a['req'], 'engine: chained values come from the last response, by JSONPath and by header (any case)')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nA: {{login.response.body.$.token}}', env, 'prod', {}, {}])
    expect(not a['ok'] and a['kind'] == 'chain' and 'send “login” first' in a['text'], 'engine: a chained name whose request was not run stops, and says to send it first')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nA: {{login.response.body.$.nothing}}', env, 'prod', {}, resp])
    expect(not a['ok'] and a['kind'] == 'chain' and 'nothing in “login”’s response is at $.nothing' in a['text'], 'engine: a path that is not in the answer stops the request')
    a = pg.evaluate(R, ['GET {{baseUrl}}/x\nA: {{login.response.headers.X-Nope}}', env, 'prod', {}, resp])
    expect(not a['ok'] and a['kind'] == 'chain' and 'had no X-Nope header' in a['text'], 'engine: a header the answer did not have stops the request')
    a = pg.evaluate(R, ['GET https://evil.example/x\nA: {{login.response.headers.Authorization}}', env, 'prod', {}, resp])
    expect(not a['ok'] and a['kind'] == 'host', 'engine: a credential header chained from a response may only go back to the host it came from')
    a = pg.evaluate(R, ['GET https://api.example.com/x\nA: {{login.response.headers.Authorization}}', env, 'prod', {}, resp])
    expect(a['ok'], 'engine: and does go back to that host')
    jp = pg.evaluate("""() => { const J = window.__hc.jsonPath, o = { a: { b: [10, 20, { c: 'x' }] }, 'k-1': 5 };
      return [J(o, '$.a.b[1]').value, J(o, '$.a.b[2].c').value, J(o, "$['k-1']").value, J(o, '$.a.z').missing, J(o, '$.a.b[9]').missing, J(o, '$.a.b[1].x').missing] }""")
    expect(jp == ['20', 'x', '5', True, True, True], 'engine: the small JSONPath reads names, indexes and quoted names, and reports what is missing %s' % jp)


def headers(pg):
    open_chapter(pg)
    N = '(a) => window.__hc.headerNotes(a[0], a[1]).map(n => [n.k, n.tag, n.t])'

    def run(text, scheme='https'):
        return pg.evaluate(N, [text, scheme])

    def warns(ns):
        return [n[1] for n in ns if n[0] == 'warn']
    tidy = run("HTTP/2 200\nContent-Type: text/html\nStrict-Transport-Security: max-age=31536000; includeSubDomains; preload\nContent-Security-Policy: default-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'self'\nX-Content-Type-Options: nosniff\nReferrer-Policy: strict-origin-when-cross-origin\nPermissions-Policy: camera=()\nCross-Origin-Opener-Policy: same-origin\nCross-Origin-Resource-Policy: same-site\nSet-Cookie: session=k3J9xQ; Path=/; Secure; HttpOnly; SameSite=Lax")
    expect(tidy == [['info', 'Strict-Transport-Security', 'Browsers use HTTPS only, for 365 days, subdomains included; asks to be preloaded.'], ['info', 'Content-Security-Policy', 'Sent, with 4 directives.'],
                    ['info', 'Referrer-Policy', 'strict-origin-when-cross-origin.'], ['info', 'Permissions-Policy', 'Sent.'], ['info', 'Cross-Origin-Opener-Policy', 'same-origin.'], ['info', 'Cross-Origin-Resource-Policy', 'same-site.'],
                    ['info', 'Set-Cookie', 'session: Secure, HttpOnly, SameSite=Lax, for the session.']], 'engine: a tidy set of headers gives these seven notes and no warning, in the app’s order and words %s' % tidy)
    bare = run('HTTP/2 200\nServer: nginx\nSet-Cookie: sid=abc123; Path=/')
    expect([(n[0], n[1]) for n in bare] == [('warn', 'Strict-Transport-Security'), ('info', 'Content-Security-Policy'), ('info', 'X-Frame-Options'), ('info', 'X-Content-Type-Options'), ('warn', 'Set-Cookie')]
           and bare[0][2] == 'Not sent: a browser may still try plain HTTP first.' and bare[1][2] == 'Not sent.' and bare[4][2] == 'sid: no flags, for the session. Not Secure, so it can go out over plain HTTP too.',
           'engine: nothing configured: only HSTS and the cookie warn; a missing CSP, framing header and nosniff are plain notes %s' % bare)
    loose = run("Strict-Transport-Security: max-age=0\nContent-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'\nX-Frame-Options: SAMEORIGIN\nX-Content-Type-Options: nosniff")
    expect([(n[0], n[1]) for n in loose] == [('warn', 'Strict-Transport-Security'), ('warn', 'Content-Security-Policy'), ('warn', 'Content-Security-Policy'), ('info', 'X-Frame-Options')]
           and loose[0][2] == 'max-age=0: tells browsers to forget HSTS for this host.' and "'unsafe-inline'" in loose[1][2] and loose[2][2] == "Scripts allow 'unsafe-eval'." and loose[3][2] == 'SAMEORIGIN.',
           'engine: max-age=0, and unsafe-inline and unsafe-eval as two separate warnings %s' % loose)
    ck = run("Strict-Transport-Security: max-age=63072000\nContent-Security-Policy: default-src 'self'\nX-Frame-Options: DENY\nX-Content-Type-Options: nosniff\nSet-Cookie: a=1; Path=/; SameSite=None\nSet-Cookie: b=2; Secure; HttpOnly; SameSite=None; Max-Age=60\nSet-Cookie: c=3; Secure; HttpOnly")
    cook = [n for n in ck if n[1] == 'Set-Cookie']
    expect([n[0] for n in cook] == ['warn', 'info', 'info'] and cook[0][2] == 'a: SameSite=None, for the session. Not Secure, so it can go out over plain HTTP too.' and cook[1][2] == 'b: Secure, HttpOnly, SameSite=None.' and cook[2][2] == 'c: Secure, HttpOnly, for the session.',
           'engine: each cookie is a note with its flags, and "for the session" when it has no lifetime %s' % cook)
    expect(all('=1' not in n[2] and '=2' not in n[2] and '=3' not in n[2] for n in cook), 'engine: cookie values are never repeated')
    c2 = run('Set-Cookie: s=1; SameSite=None', 'http')
    expect(c2 == [['info', 'Content-Security-Policy', 'Not sent.'], ['info', 'X-Frame-Options', 'Neither it nor CSP frame-ancestors is sent, so any site can show this page in a frame.'], ['info', 'X-Content-Type-Options', 'Not sent: a browser may guess a type other than the one declared.'],
                  ['warn', 'Set-Cookie', 's: SameSite=None, for the session. SameSite=None without Secure is refused by browsers.']], 'engine: over plain http a cookie is not called "not Secure", but SameSite=None without Secure still warns %s' % c2)
    rep = run("Strict-Transport-Security: includeSubDomains\nContent-Security-Policy: img-src https:\nContent-Security-Policy-Report-Only: default-src 'self'\nX-Content-Type-Options: nosniff")
    expect(rep[0] == ['warn', 'Strict-Transport-Security', 'Has no max-age, so browsers ignore it.'] and rep[1] == ['warn', 'Content-Security-Policy', 'Has no script-src or default-src, so scripts are not limited.']
           and rep[2] == ['info', 'Content-Security-Policy-Report-Only', 'Report-only: violations are reported, not blocked.'], 'engine: HSTS without max-age, a CSP without a script rule, and Report-Only are noted %s' % rep)
    plain = run('Strict-Transport-Security: max-age=31536000', 'http')
    expect(plain[0] == ['info', 'Strict-Transport-Security', 'Sent over plain HTTP, where browsers ignore it.'] and not warns(plain), 'engine: HSTS sent over plain http is a note that it is ignored, not a warning %s' % plain)
    nohsts = run('X-Content-Type-Options: nosniff', 'http')
    expect(not any(n[1] == 'Strict-Transport-Security' for n in nohsts), 'engine: over plain http, "no HSTS" is not mentioned: it is only asked of https')
    fa = run("Content-Security-Policy: default-src 'self'; frame-ancestors 'self'\nX-Frame-Options: DENY")
    expect(['info', 'X-Frame-Options', 'CSP frame-ancestors is sent too, and browsers that read it use it instead.'] in fa, 'engine: with both, CSP frame-ancestors takes the place of X-Frame-Options')
    fb = run("Content-Security-Policy: default-src 'self'; frame-ancestors 'self'")
    expect(not any(n[1] == 'X-Frame-Options' for n in fb), 'engine: frame-ancestors alone needs no framing note')
    xn = run('X-Content-Type-Options: sniff')
    expect(['warn', 'X-Content-Type-Options', '"sniff" is not nosniff, the one value it has.'] in xn, 'engine: any value but nosniff is a warning')
    mc = run("Content-Security-Policy: default-src 'self'\nContent-Security-Policy: script-src 'unsafe-inline'")
    expect(any(n[0] == 'warn' and "'unsafe-inline'" in n[2] for n in mc), 'engine: several CSP headers are read together, and script-src is looked at before default-src')
    hs = run('Strict-Transport-Security: max-age=86399', 'https')
    expect(hs[0][2] == 'Browsers use HTTPS only, for 0 days.', 'engine: HSTS days are whole days, rounded down %s' % hs[0])


def site_files(pg):
    l = lab(pg, 'hcmap')
    expect(l.locator('textarea[data-robots]').input_value().startswith('# robots.txt for shop.example'), 'hcmap: robots.txt is the first file, and editable')
    for name, needle in (('sitemap.xml', '<sitemapindex'), ('sitemap-products.xml', '/products/boots'), ('sitemap-blog.xml', 'blog.shop.example/old-post')):
        chip(l, name)
        expect(needle in l.locator('pre.hc-code').inner_text(), 'hcmap: %s is shown read-only' % name)


def policy_lab(pg):
    l = lab(pg, 'hcpolicy')
    expect(has(l, '127.1', '127.0.0.1', 'a number written another way', 'Loopback'), 'hcpolicy: the starting address is decoded for you: 127.1 is 127.0.0.1')
    expect(has(l, '1. You type it in the address field', 'Sent', 'there is no way to click through a bad one'), 'hcpolicy: typed, an https address to this machine is sent')
    expect(has(l, '2. A fetched page links to it', 'Left out', 'can’t make this app fetch from 127.1', 'refused outright, not decoded'), 'hcpolicy: as a link on a public page it is left out, and the odd spelling is refused rather than decoded')
    inp = l.locator('input[data-k=url]')
    inp.fill('http://example.com/login')
    expect(has(l, 'Refused', 'only allows plain HTTP to this Mac itself', 'example.com would need https', 'Use https:// instead'), 'hcpolicy: plain http to another host is refused, in the app’s words, with the fix offered')
    l.get_by_role('button', name='Use https:// instead').click()
    expect(inp.input_value() == 'https://example.com/login' and has(l, 'The connection is encrypted'), 'hcpolicy: the fix edits the field and nothing more')
    inp.fill('example.com')
    expect(has(l, 'A bare address is sent as https://'), 'hcpolicy: a bare address is sent as https')
    inp.fill('localhost:8080')
    expect(has(l, 'A bare address is sent as https://'), 'hcpolicy: even localhost:8080 is sent as https')
    inp.fill('http://127.0.0.1:8000/')
    expect(has(l, 'Sent', 'exactly localhost, 127.0.0.1 or ::1'), 'hcpolicy: plain http to 127.0.0.1 is sent')
    inp.fill('http://[::1]:8000/')
    expect(has(l, 'Sent', 'exactly localhost, 127.0.0.1 or ::1'), 'hcpolicy: and to [::1]')
    inp.fill('http://localhost./x')
    expect(has(l, 'Refused', 'localhost. would need https', 'compares the text of the host'), 'hcpolicy: typed, localhost. (with the dot) is not on the plain-http list')
    expect(has(l, 'localhost. would need https') and has(l, 'plain http is only used for this Mac itself'), 'hcpolicy: and as a link it is refused for plain http first')
    inp.fill('https://cdn.example/logo.png')
    expect(has(l, 'Fetched', 'no cookies, no credentials'), 'hcpolicy: an ordinary public link is fetched with nothing carried over')
    inp.fill('https://files.rebind.example/a.png')
    expect(has(l, 'Fetched', 'judged as written', 'DNS rebinding'), 'hcpolicy: a public-looking name is allowed, with the stated gap explained')
    inp.fill('ftp://files.example.com/a.zip')
    expect(has(l, 'only sends http or https requests, not ftp') and has(l, 'Left out', 'only http and https addresses are fetched'), 'hcpolicy: other schemes are refused both ways')
    l.locator('select[data-k=pre]').select_option('https://169.254.169.254/latest/meta-data/')
    expect(inp.input_value().startswith('https://169.254.169.254') and has(l, 'Link-local', 'Left out', 'Four plain decimal parts'), 'hcpolicy: the cloud metadata address is link-local, and is judged by its numbers')
    l.locator('select[data-k=pre]').select_option('http://localhost:3000/')
    chip(l, 'A public site (https://news.example)')
    expect(l.locator('.hc-card .hc-pill').nth(1).inner_text().strip().lower() == 'left out', 'hcpolicy: a public page may not point at localhost')
    chip(l, 'Your own server on this Mac (http://localhost:3000)')
    expect(l.locator('.hc-card .hc-pill').nth(1).inner_text().strip().lower() == 'fetched', 'hcpolicy: a page that came from this Mac may')
    chip(l, 'A device on your network (http://192.168.1.20)')
    inp.fill('https://192.168.1.1/')
    expect(has(l, 'Private network', 'Fetched'), 'hcpolicy: a page from your own network may point at another private address')
    chip(l, 'Your own server on this Mac (http://localhost:3000)')
    expect(has(l, 'Fetched'), 'hcpolicy: and so may a page on this Mac: any local page counts, not only the same kind')
    chip(l, 'A public site (https://news.example)')
    inp.fill('https://[::ffff:7f00:1]/')
    expect(has(l, 'an IPv4 address written as IPv6: 127.0.0.1', 'Loopback') and has(l, 'Left out', 'IPv4 written inside IPv6', '127.0.0.1'), 'hcpolicy: an IPv4 address inside IPv6 is read for the IPv4 address inside')
    inp.fill('https://100.64.0.9/')
    expect(has(l, 'Shared address space', 'Left out'), 'hcpolicy: carrier-grade NAT is named, and is a range the page may not aim at')
    inp.fill('https://0x08080808/logo.png')
    expect(has(l, 'Left out', 'it means 8.8.8.8', 'Public internet', 'refused outright, not decoded'), 'hcpolicy: even a public address in an odd spelling is refused: the check does not decode')
    inp.fill('https://224.0.0.1/x')
    expect(has(l, 'Multicast', 'Fetched'), 'hcpolicy: IPv4 multicast is not on the list of local ranges, so the page may point there')
    inp.fill('')
    expect(has(l, 'Not a URL'), 'hcpolicy: nothing typed is not a URL')


def resolve_lab(pg):
    l = lab(pg, 'hcresolve')
    expect(has(l, 'Would send', 'GET http://localhost:8080/users/sam', 'Authorization: Bearer ••••••', 'X-Request-Id:'), 'hcresolve: the first case fills every name and hides the secret')
    expect(has(l, 'the Keychain', 'environment “dev”', '“$shared” in the environment file', 'built-in') and lack(l, 's3cr3t-token-7f2a'), 'hcresolve: the table says where each value came from ($shared included), and the secret is never shown')
    chip(l, 'Prod, token never saved')
    expect(has(l, 'Not sent', '{{token}} has no value here.', 'Keychain'), 'hcresolve: a secret nobody saved stops the request, in the app’s words')
    chip(l, 'A pulled file points the token elsewhere')
    expect(has(l, 'Not sent', '{{token}} is a secret sent only to api.example.com, and this request goes to collector.evil.example'), 'hcresolve: a changed address cannot carry the token elsewhere')
    hosts = l.locator('input[data-k=hosts]')
    hosts.fill('api.example.com, collector.evil.example')
    expect(has(l, 'Would send'), 'hcresolve: adding the host to the list is what permits it')
    chip(l, 'A typo in a name')
    expect(has(l, 'Not sent', '{{baseURL}} has no value here.') and lack(l, 'Would send'), 'hcresolve: a typo stops the request and names the name')
    chip(l, 'Use the answer of an earlier request')
    expect(has(l, 'Would send', 'chained-9f2c41', 'the last response of “login”'), 'hcresolve: a chained value is read from the earlier answer')
    l.locator('input[data-k=login]').uncheck()
    expect(has(l, 'Not sent', 'send “login” first'), 'hcresolve: if that request has not been run, the request stops and says to send it first')
    chip(l, 'The environment beats the file')
    expect(has(l, 'GET http://localhost:8080/users/sam?page=2', 'environment', '“$shared”', 'a @page line in this file') and lack(l, 'from-the-file'), 'hcresolve: the environment (here $shared) wins over a file variable, and the file fills the rest')
    l.locator('textarea').fill('@limit = 5\nGET {{baseUrl}}/users?n={{limit}}')
    expect(has(l, 'users?n=5', 'a @limit line in this file'), 'hcresolve: a name the environment lacks is taken from the file')
    chip(l, 'Built-in names')
    expect(has(l, 'Would send', 'built-in', 'from 1 up to, but not including, 6', 'from 0 to 1000'), 'hcresolve: the built-ins, $randomInt with and without a range')
    chip(l, 'Reading this Mac’s environment')
    expect(has(l, 'Not sent', '{{$processEnv HOME}} is not filled in', 'reading this Mac’s environment or .env files is not allowed'), 'hcresolve: $processEnv is refused')
    chip(l, 'none chosen')
    expect(has(l, 'Not sent', '{{baseUrl}} has no value here.'), 'hcresolve: with no environment chosen, its names have no value')
    chip(l, 'Dev, everything set')
    chip(l, 'prod')
    expect(has(l, 'Not sent', 'only to localhost') or has(l, 'Would send', 'https://api.example.com'), 'hcresolve: switching to prod points the same request at the prod address, and the secret (saved for localhost here) is stopped')


def headers_lab(pg):
    l = lab(pg, 'hcheaders')
    expect(has(l, '7 notes', '0 worth a look', 'Browsers use HTTPS only, for 365 days', 'Sent, with 4 directives') and lack(l, 'k3J9xQ'), 'hcheaders: the tidy site has seven notes and nothing to look at, and the cookie value is not shown')
    chip(l, 'Out of the box')
    expect(has(l, '5 notes', '2 worth a look', 'Not sent: a browser may still try plain HTTP first', 'sid: no flags, for the session. Not Secure'), 'hcheaders: an untouched server has two warnings: HSTS and the cookie')
    chip(l, 'A policy that gives it back')
    expect(has(l, '3 worth a look', 'max-age=0: tells browsers to forget HSTS', "Scripts allow 'unsafe-inline'", "Scripts allow 'unsafe-eval'"), 'hcheaders: max-age=0, unsafe-inline and unsafe-eval are called out')
    chip(l, 'Cookies with mistakes')
    expect(has(l, 'b: Secure, HttpOnly, SameSite=None, for the session.', 'a: SameSite=None, for the session. Not Secure', 'c: Secure, HttpOnly, for the session.'), 'hcheaders: cookie flags are listed per cookie')
    chip(l, 'Report-only, and no script rule')
    expect(has(l, 'Has no max-age', 'scripts are not limited', 'Report-only: violations are reported, not blocked'), 'hcheaders: report-only and a missing script rule')
    chip(l, 'HSTS over plain http')
    expect(has(l, 'where browsers ignore it', '0 worth a look') and l.get_by_role('button', name='plain http', exact=True).get_attribute('aria-pressed') == 'true', 'hcheaders: HSTS over plain http is a note that it is ignored')
    chip(l, 'https')
    expect(has(l, 'Browsers use HTTPS only, for 365 days'), 'hcheaders: the same header over https counts')
    chip(l, 'A local dev server (plain http)')
    expect(has(l, '3 notes', '0 worth a look', 'visit: HttpOnly, SameSite=Lax, for the session.', 'no-referrer.') and lack(l, 'Not Secure'), 'hcheaders: a plain-http dev server: its cookie is not called "not Secure" and nothing warns')
    chip(l, 'https')
    expect(has(l, 'Not sent: a browser may still try plain HTTP first', 'visit: HttpOnly, SameSite=Lax, for the session. Not Secure'), 'hcheaders: the same headers fetched over https do warn')
    l.locator('textarea').fill('X-Content-Type-Options: nosniff')
    expect(has(l, 'Content-Security-Policy', 'Not sent.') and lack(l, 'must trust the declared'), 'hcheaders: edit the headers and the notes follow')
    expect(has(l, 'no note does not mean safe'), 'hcheaders: the footer says these are notes, not a grade')


def map_lab(pg):
    l = lab(pg, 'hcmap')
    term = l.locator('.hc-term')
    cmd = l.locator('.hc-cmd input')

    def run(line):
        cmd.fill(line)
        cmd.press('Enter')

    def lines():
        return term.inner_text().split('\n')

    expect(has(l, 'robots.txt'), 'hcmap: the robots.txt is shown')
    run('ls -l')
    expect(has(term, 'no site open — type an address'), 'hcmap: nothing works before open')
    run('help')
    expect(has(term, 'open <address>', 'ls -l columns:  S sitemap · A robots Allow · D robots Disallow · L found as a link'), 'hcmap: help is the app’s own text')
    run('shop.example')
    expect(has(term, 'mapping shop.example — reading what the site publishes', 'robots.txt  200  5 paths, 2 sitemaps, 1 patterns left out'), 'hcmap: an address on its own opens the site, and robots.txt is read as what it declares: 5 paths, the * pattern left out')
    expect(has(term, 'sitemap  1 declared on another host or scheme — not requested', 'sitemap  /sitemap.xml  index of 3 sitemaps', 'sitemap  /sitemap-products.xml  5 paths', 'sitemap  /sitemap-blog.xml  5 paths'), 'hcmap: another site’s sitemap is not requested; the index and both sitemaps are read (the blog one lists 5, one of them on another host)')
    expect(has(term, 'sitemap  /sitemap-archive.xml.gz  compressed (.gz) — not read'), 'hcmap: a .gz sitemap is fetched and not read')
    expect(has(term, 'reading the page you entered for links', 'page  200  4 links added', 'mapped 18 paths — 9 from sitemaps, 5 from robots.txt, 8 from links', '2 entries on another host or scheme were left out (e.g. https://blog.shop.example/old-post)', 'try `ls`, `cd`, `tree`, or `help`'), 'hcmap: the page you entered adds its links; the tally adds up, and the entries on other hosts are counted')
    run('ls -l')
    rows = [re.sub(r'\s+', ' ', r).strip() for r in lines() if re.match(r'^[SAD\-L]{4}  ', r)]
    exp = ['--D- admin/ 1 inside', 'S--L blog/ 2 inside', 'S--L products/ 4 inside', '---L about', '--D- cart', '---L contact', '---L deal', '--D- search', '---L status']
    expect(rows[-9:] == exp, 'hcmap: ls -l gives each entry its own flags (not those of what is inside), directories first, with how many entries are directly inside %s' % rows[-9:])
    run('ls blog')
    expect(has(term, '2024/', '2025/'), 'hcmap: ls shows the directories that are only implied by deeper paths')
    run('ls -l blog')
    rows = [re.sub(r'\s+', ' ', r).strip() for r in lines() if re.match(r'^[SAD\-L]{4}  ', r)]
    expect(rows[-2:] == ['---- 2024/ 2 inside, implied', '---- 2025/ 1 inside, implied'], 'hcmap: a directory only implied by deeper paths has no flags of its own and says so %s' % rows[-2:])
    run('cd blog')
    expect(has(l.locator('[data-prompt]'), 'shop.example:/blog $'), 'hcmap: the prompt follows cd')
    run('tree -L 1')
    t = term.inner_text()
    expect('/blog' in t and '├── 2024/  [2]' in t and '└── 2025/  [1]' in t, 'hcmap: tree -L 1 stops at one level and shows how many entries are below each directory')
    run('cd /')
    run('tree')
    t = term.inner_text()
    expect('│   │   ├── sizing' in t and '│   │   └── winter-guide' in t, 'hcmap: tree is three levels deep unless -L says otherwise')
    run('find winter')
    expect(lines()[-1] == '/blog/2024/winter-guide', 'hcmap: find lists matching paths, and nothing else')
    run('cd about')
    expect(has(term, 'cd: about: a file, not a directory'), 'hcmap: cd into a file says so')
    run('cd nowhere')
    expect(has(term, 'cd: nowhere: not on the map'), 'hcmap: cd to an unknown path says it is not on the map')
    run('ls -z')
    expect(has(term, "ls: invalid option -- 'z'"), 'hcmap: an unknown flag is an error')
    run('get /admin/')
    expect(has(term, 'GET https://shop.example/admin/', '401  text/html', 'WWW-Authenticate: Basic'), 'hcmap: a disallowed path is still fetched when you ask for it, and the login is what stops you')
    run('get /nothing-here')
    expect(has(term, 'GET https://shop.example/nothing-here', '404  text/html'), 'hcmap: get fetches exactly what you typed, and a guess is a 404')
    run('get /status')
    expect(has(term, '200  text/html', '+1 new paths on the map'), 'hcmap: a fetched page adds its links to the map')
    run('ls status')
    expect(has(term, 'history'), 'hcmap: the new path is in the map')
    run('get /deal')
    expect(has(term, '301  text/html', 'location: https://partner.example/deal', 'redirects to https://partner.example/deal — not followed off this site. `open` that address to map it instead.'), 'hcmap: a redirect to another site is shown, not followed')
    run('req /about')
    expect(has(term, 'loaded https://shop.example/about into the request builder — nothing was sent'), 'hcmap: req loads an address and sends nothing')
    run('get https://elsewhere.example/x')
    expect(has(term, 'get: that address isn’t on shop.example — `open` it to map that site instead'), 'hcmap: get will not leave the site')
    run('open http://shop.example')
    expect(has(term, 'only allows plain HTTP to this Mac itself. shop.example would need https'), 'hcmap: open obeys the plain-http rule too')
    run('info')
    expect(has(term, 'site       https://shop.example', 'paths      19', 'read       robots.txt  200  5 paths', 'left out   2 on another host or scheme'), 'hcmap: info says where the map came from')
    run('pwd')
    expect(lines()[-2:] == ['/', 'https://shop.example/'], 'hcmap: pwd prints the path and, below it, the address')
    run('clear')
    expect(not term.inner_text().strip().startswith('shop.example:/ $ ls'), 'hcmap: clear empties the transcript')
    # the tester: who may fetch what, for the file as it stands
    expect(has(l, 'May fetch', 'Allow: /admin/help', 'line 4'), 'hcmap: the tester starts on /admin/help, allowed by the longer Allow rule')
    path = l.locator('.hc-test input[type=text]')
    path.fill('/admin/')
    expect(has(l.locator('.hc-test'), 'Should not fetch', 'Disallow: /admin/', 'line 3'), 'hcmap: /admin/ is blocked by the Disallow')
    path.fill('/robots.txt')
    expect(has(l.locator('.hc-test'), 'May fetch', 'itself is always fetchable'), 'hcmap: robots.txt itself is always open')
    path.fill('/admin/')
    chip(l.locator('.hc-test'), 'Googlebot')
    expect(has(l.locator('.hc-test'), 'May fetch', 'User-agent: Googlebot', 'No rule matches'), 'hcmap: a named group replaces the * group')
    chip(l.locator('.hc-test'), 'BadBot')
    path.fill('/anything')
    expect(has(l.locator('.hc-test'), 'Should not fetch', 'Disallow: /'), 'hcmap: BadBot is blocked everywhere')
    chip(l.locator('.hc-test'), 'SomeOtherBot')
    path.fill('/cart')
    expect(has(l.locator('.hc-test'), 'Should not fetch', 'User-agent: *'), 'hcmap: an unnamed crawler falls back to the * group')
    chip(l.locator('.hc-test'), 'iTERMiNAL')
    rows = {r.locator('th').first.inner_text().strip(): txt(r) for r in l.locator('.hc-test tbody tr').all()}
    expect('blocked' in rows['/data/prices.json'].lower() and 'allowed' in rows['/products/boots'].lower() and 'blocked' in rows['/search?q=boots'].lower() and 'allowed' in rows['/robots.txt'].lower(), 'hcmap: the table applies * and $ patterns, the query string, and the robots.txt exception')
    # edit the robots file: the table follows at once, the map only after refresh
    chip(l, 'robots.txt')
    ta = l.locator('textarea[data-robots]')
    ta.fill(ta.input_value().replace('Disallow: /cart\n', ''))
    rows = {r.locator('th').first.inner_text().strip(): txt(r) for r in l.locator('.hc-test tbody tr').all()}
    expect('allowed' in rows['/cart'].lower(), 'hcmap: removing a Disallow line changes the table at once')
    run('ls -l')
    expect(has(term, 'cart'), 'hcmap: the map you already built has not changed')
    run('refresh')
    run('ls -l /')
    t = term.inner_text().split('shop.example:/ $ ls -l /')[-1]
    expect('cart' not in t and 'about' in t, 'hcmap: after refresh the map is built from the edited file')
    run('frobnicate')
    expect(has(term, 'command not found: frobnicate  (try `help`)'), 'hcmap: an unknown command says so')
    cmd.fill('ls -l')
    cmd.press('ArrowUp')
    expect(cmd.input_value() == 'frobnicate', 'hcmap: the up arrow recalls an earlier line')
    # the setting that adds links from fetched pages
    l.locator('input[data-links]').uncheck()
    run('open shop.example')
    expect(has(term, 'mapped 13 paths — 9 from sitemaps, 4 from robots.txt, 0 from links') and lines()[-5:].count('reading the page you entered for links') == 0, 'hcmap: with the setting off, only what the site declares is mapped')
    l.locator('input[data-links]').check()
    # the quick buttons run commands too
    l.get_by_role('button', name='open shop.example', exact=True).click()
    expect(has(term, 'mapped'), 'hcmap: the buttons run commands')


def who_lab(pg):
    l = lab(pg, 'hcwho')
    expect(has(l, 'Address stays on your Mac', 'Nobody: nothing is asked'), 'hcwho: with lookups disabled nothing is asked')
    chip(l, 'IPinfo Lite')
    expect(has(l, 'Address leaves your Mac', 'api.ipinfo.io', 'token', 'ASN'), 'hcwho: IPinfo is sent the address and sees the token')
    chip(l, 'Local MMDB')
    expect(has(l, 'Address stays on your Mac', 'read on this Mac', 'City'), 'hcwho: local files send nothing')
    chip(l, 'RIR files (local)')
    expect(has(l, 'Address stays on your Mac', '45 MB', 'registered in'), 'hcwho: the registry files are downloaded once and sent nothing')
    chip(l, 'DNS (Team Cymru)')
    expect(has(l, 'Address leaves your Mac', 'And the address', 'Team Cymru'), 'hcwho: Team Cymru gets the address through your resolver')
    chip(l, 'A private one (192.168.1.20)')
    expect(has(l, 'Address stays on your Mac', 'never sent anywhere', 'Nothing to look up'), 'hcwho: a private address is never sent')
    chip(l, 'Documentation (192.0.2.1)')
    expect(has(l, 'Reserved', 'Address stays on your Mac', 'Nothing to look up'), 'hcwho: reserved documentation addresses stay out of provider requests')
    chip(l, 'Mapped loopback (::ffff:127.0.0.1)')
    expect(has(l, 'Loopback', 'Address stays on your Mac', 'Nothing to look up'), 'hcwho: mapped IPv4 loopback stays out of provider requests')
    chip(l, 'A public address (8.8.8.8)')
    l.locator('input[data-typed]').uncheck()
    expect(has(l, 'reverse-name question') and lack(l, 'The name shop.example'), 'hcwho: without a typed name, only the reverse question goes to the resolver')
    expect(has(l, 'Never sent to a provider'), 'hcwho: the typed name is never sent to a provider')


def chapter_checks(pg):
    open_chapter(pg)
    r = pg.evaluate('''() => {
      const lit = [...document.querySelectorAll('.cb.file .cp[data-literal]')];
      return { chips: document.querySelectorAll('.ph').length, files: [...document.querySelectorAll('.cb.file .bar span')].map(s => s.textContent),
               copies: lit.map(b => b.getAttribute('data-copy')), shown: [...document.querySelectorAll('.cb.file pre')].map(p => p.textContent) } }''')
    expect(r['chips'] == 0, 'chapter: no {{name}} in the text turned into a placeholder chip (%d)' % r['chips'])
    expect('orders.http' in r['files'] and 'http-client.env.json' in r['files'], 'chapter: the .http file and the environment file are shown as files')
    expect(any('{{baseUrl}}' in c and '{{login.response.body.$.token}}' in c for c in r['copies']), 'chapter: the Copy button of a .http file keeps its {{braces}}')
    expect(any('{{baseUrl}}/orders' in s for s in r['shown']), 'chapter: and so does what is drawn')
    for ident, nex, nlabs in (('httpclient', 3, 3), ('httpclient-explore', 6, 2)):
        c = pg.evaluate('''id => { const c = window.__BOOK.chapters.find(c => c.id === id); return { part: c.part, ex: c.blocks.filter(b => b.t === 'exercise').length, cp: c.blocks.filter(b => b.t === 'checkpoint').length,
          labs: c.blocks.filter(b => b.t === 'widget' && b.name.startsWith('hc')).length } }''', ident)
        expect(c['part'] == 'field', 'chapter: %s is in Field Projects' % ident)
        expect((c['ex'], c['cp'], c['labs']) == (nex, 1, nlabs), 'chapter: %s has %d exercises, one checkpoint and %d labs %s' % (ident, nex, nlabs, c))
    order = pg.evaluate("window.__BOOK.chapters.filter(c => c.part === 'field').sort((a, b) => a.file < b.file ? -1 : 1).map(c => c.id)")
    at = order.index('httpclient')
    expect(order[at - 1:at + 3] == ['itp-intro', 'httpclient', 'httpclient-explore', 'itp-magic'], 'chapter: the two halves stand between the introduction and the first Field Project %s' % order)


def page_checks(p):
    for ident, labs, theme in [(i, n, t) for i, n in (('httpclient', 3), ('httpclient-explore', 2)) for t in ('light', 'dark')]:
        pg = p.new_page(viewport={'width': 1000, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        open_chapter(pg, ident)
        pg.evaluate("t => { document.documentElement.setAttribute('data-theme', t) }", theme)
        pg.wait_for_timeout(200)
        n = pg.locator('.wmount .wg').count()
        small = pg.evaluate('''() => [...document.querySelectorAll('.wmount .wg')].filter(w => { const r = w.getBoundingClientRect(); return r.width < 100 }).length''')
        expect(n == labs and small == 0, 'all %d labs of %s render in the %s theme' % (labs, ident, theme))
        low = pg.evaluate('''() => { const out = []; document.querySelectorAll('.wmount .wg .hc-verdict, .wmount .wg .hc-notes li, .wmount .wg .hc-card').forEach(e => { const c = getComputedStyle(e); if (c.color === c.backgroundColor) out.push(e.className) }); return out }''')
        expect(not low, 'text is not the colour of its background in the %s theme' % theme)
        expect(not errs, 'no console errors in the %s theme: %s' % (theme, errs[:2]))
        pg.close()
    for ident in ('httpclient', 'httpclient-explore'):
        pg = p.new_page(viewport={'width': 390, 'height': 800})
        open_chapter(pg, ident)
        over = pg.evaluate('''() => {
          const W = window.innerWidth, bad = [];
          document.querySelectorAll('.wmount .wg').forEach(w => {
            const r = w.getBoundingClientRect();
            if (r.right > W + 1 || r.left < -1) bad.push(w.querySelector('h4').textContent);
          });
          return {bad: bad, page: document.documentElement.scrollWidth - W};
        }''')
        expect(not over['bad'] and over['page'] <= 1, 'nothing overflows a 390px screen in %s (labs: %s, page: %spx)' % (ident, over['bad'], over['page']))
        pg.close()


TESTS = [addresses, robots, templates, headers, site_files, policy_lab, resolve_lab, headers_lab, map_lab, who_lab, chapter_checks]

with sync_playwright() as p:
    b = p.chromium.launch()
    for t in TESTS:
        pg = b.new_page(viewport={'width': 1000, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        try:
            t(pg)
        except Exception as e:   # one failing lab must not hide the others
            expect(False, '%s raised %s' % (t.__name__, str(e).split('\n')[0][:300]))
        expect(not errs, '%s: no page errors %s' % (t.__name__, errs[:1]))
        pg.close()
    page_checks(b)
    b.close()
print('\nproblems:', len(problems))
sys.exit(1 if problems else 0)
