"""Checks for the Field Projects (iTERMiNAL) lab files, without a browser: labs/itp/, docker/itp-lab/.

The files are made by tools/make_itp_samples.py. A few pass through zlib or SQLite and can differ by some bytes between
library versions, so this checks what each file *is* rather than comparing it with a fresh run:

- the manifest's size and SHA-256 match every file, and every file is in the manifest;
- P01: each file really is the type the manifest says, whatever its name claims; scan.png has exactly one bad CRC;
- P02: openssl agrees with the chapter's six verdicts (at a fixed date, so the test does not expire with the certificates);
- P03: the captures parse, every IPv4 header checksum is right, the big-endian copy has the same frames;
- P04: the binaries have the headers the chapter reads (Mach-O, ELF, PE), and the symbols demangle;
- P05: the message parses, and every link in the kit is defanged or reserved;
- P07: the lab publishes on 127.0.0.1 only, the inner network is internal, sshd refuses agents and passwords;
- P08: the client frames lines correctly and refuses a token file others can read;
- P09: robots.txt and the shop agree with the chapter;
- P10: the shim never reads a password, setup puts it first on PATH, itp_restore and teardown undo it;
- P11: the changed files are the ones the chapter names, the planted code is inert, only one time zone has no contradiction;
- P12: the database, its log, the free page and the deleted message are what the chapter says; -readonly with immutable=1 changes nothing;
- P13: the server and the measuring tool work together, and the stored measurements show the six illnesses;
- every host name and address in every text file is reserved for examples, belongs to the lab, or is one the book names.

usage: python3 test/itp_samples.py
"""
import base64, datetime, email, hashlib, io, json, os, re, shutil, sqlite3, struct, subprocess, sys, tempfile, time, zlib
from email import policy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.join(ROOT, 'labs', 'itp')
DOCKER = os.path.join(ROOT, 'docker', 'itp-lab')
problems = []


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def rd(project, name):
    with open(os.path.join(LABS, project, name), 'rb') as f:
        return f.read()


MAN = json.load(open(os.path.join(LABS, 'manifest.json'), encoding='utf-8'))


def manifest():
    for project, entries in MAN.items():
        names = set()
        for e in entries:
            b = rd(project, e['name'])
            names.add(e['name'])
            if len(b) != e['size'] or hashlib.sha256(b).hexdigest() != e['sha256']:
                expect(False, '%s/%s: size and SHA-256 match the manifest' % (project, e['name']))
        on_disk = {os.path.relpath(os.path.join(d, f), os.path.join(LABS, project)) for d, _, fs in os.walk(os.path.join(LABS, project)) for f in fs}
        expect(names == on_disk, '%s: %d files, all in the manifest with matching size and SHA-256 (extra %s, missing %s)'
               % (project, len(names), sorted(on_disk - names)[:3], sorted(names - on_disk)[:3]))


# ---------------------------------------------------------------- P01
def kind(b):
    if b.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png+zip' if b'PK\x03\x04' in b[8:] else 'png'
    if b.startswith(b'%PDF-'): return 'pdf'
    if b.startswith(b'PK\x03\x04'): return 'zip'
    if b.startswith(b'\x1f\x8b'): return 'gzip'
    if b.startswith(b'SQLite format 3\x00'): return 'sqlite'
    if b.startswith(b'RIFF') and b[8:12] == b'WAVE': return 'wav'
    if b.startswith(b'\xff\xfe') or b.startswith(b'\xfe\xff'): return 'utf16'
    if b[4:8] == b'Bud1': return 'dsstore'
    if len(b) > 262 and b[257:262] == b'ustar': return 'tar'
    return 'data'


def p01():
    for e in MAN['p01-usb']:
        b = rd('p01-usb', e['name'])
        want = e['real'].replace(' (damaged)', '')
        expect(kind(b) == want, 'P01 %s: the bytes say %s (the name claims %s)' % (e['name'], want, e.get('claim')))
    b = rd('p01-usb', 'scan.png')
    bad, off = [], 8
    while off + 12 <= len(b):
        n, typ = struct.unpack('>I4s', b[off:off + 8])
        crc = struct.unpack('>I', b[off + 8 + n:off + 12 + n])[0]
        if zlib.crc32(b[off + 4:off + 8 + n]) & 0xffffffff != crc:
            bad.append((typ.decode('latin-1'), off))
        off += 12 + n
    expect(len(bad) == 1, 'P01 scan.png: exactly one chunk has a bad CRC %s' % bad)
    with zipfile_from(rd('p01-usb', 'notes.txt')) as z:
        expect(len(z.namelist()) >= 1, 'P01 notes.txt opens as a ZIP (%s)' % z.namelist()[:3])
    v = rd('p01-usb', 'vault.bin')
    ent = entropy(v)
    expect(ent > 7.5, 'P01 vault.bin looks random (%.2f bits per byte)' % ent)


def zipfile_from(b):
    import zipfile
    return zipfile.ZipFile(io.BytesIO(b))


def entropy(b):
    import math
    c = [0] * 256
    for x in b:
        c[x] += 1
    return -sum(n / len(b) * math.log2(n / len(b)) for n in c if n)


# ---------------------------------------------------------------- P02
def p02():
    if not shutil.which('openssl'):
        print('skip P02: no openssl')
        return
    d = os.path.join(LABS, 'p02-pki')
    when = '1780000000'   # 2026-05-28, inside every leaf's validity except the two that are meant to fail on dates

    def verify(leaf, untrusted=True, ca='ca.pem', host=None):
        cmd = ['openssl', 'verify', '-attime', when, '-CAfile', os.path.join(d, ca)]
        if untrusted:
            cmd += ['-untrusted', os.path.join(d, 'issuing-ca.pem')]
        if host:
            cmd += ['-verify_hostname', host]
        r = subprocess.run(cmd + [os.path.join(d, leaf)], capture_output=True, text=True)
        out = r.stdout + r.stderr
        m = re.search(r'error (\d+)', out)
        return 0 if r.returncode == 0 and not m else int(m.group(1)) if m else -1

    cases = [('healthy', verify('leaf-localhost.pem', host='localhost'), 0),
             ('leaf only', verify('leaf-localhost.pem', untrusted=False, host='localhost'), 20),
             ('expired', verify('leaf-expired.pem'), 10),
             ('not yet valid', verify('leaf-future.pem'), 9),
             ('wrong host', verify('leaf-wronghost.pem', host='localhost'), 62),
             ('self-signed', verify('selfsigned.pem'), 18)]
    for name, got, want in cases:
        expect(got == want, 'P02 %s: openssl verify says error %s (expected %s)' % (name, got, want))
    r = subprocess.run(['openssl', 'x509', '-in', os.path.join(d, 'leaf-wronghost.pem'), '-noout', '-ext', 'subjectAltName'], capture_output=True, text=True)
    expect('intranet.example' in r.stdout, 'P02 leaf-wronghost is for intranet.example')


# ---------------------------------------------------------------- P03
def frames(b):
    magic = b[:4]
    le = magic == b'\xd4\xc3\xb2\xa1'
    f = '<' if le else '>'
    off, out = 24, []
    while off + 16 <= len(b):
        _, _, incl, _ = struct.unpack(f + 'IIII', b[off:off + 16])
        out.append(b[off + 16:off + 16 + incl])
        off += 16 + incl
    return le, out


def csum(h):
    s = sum(struct.unpack('>%dH' % (len(h) // 2), h))
    while s >> 16:
        s = (s & 0xffff) + (s >> 16)
    return s


def p03():
    le, fr = frames(rd('p03-pcap', 'handshake.pcap'))
    be, fr2 = frames(rd('p03-pcap', 'handshake-be.pcap'))
    expect(le and not be and fr == fr2 and len(fr) == 12, 'P03: 12 frames, little- and big-endian files hold the same frames')
    ok = all(csum(p[14:14 + (p[14] & 15) * 4]) == 0xffff for p in fr if p[12:14] == b'\x08\x00')
    expect(ok, 'P03: every IPv4 header checksum is valid')
    expect(rd('p03-pcap', 'handshake.pcapng')[:4] == b'\x0a\x0d\x0d\x0a', 'P03: the pcapng copy starts with a Section Header Block')


# ---------------------------------------------------------------- P04
def p04():
    m = rd('p04-bin', 'hello-mac')
    expect(m[:4] in (b'\xca\xfe\xba\xbe', b'\xcf\xfa\xed\xfe'), 'P04 hello-mac is Mach-O (fat or 64-bit)')
    expect(rd('p04-bin', 'hello-linux')[:4] == b'\x7fELF', 'P04 hello-linux is ELF')
    pe = rd('p04-bin', 'hello.exe')
    lfa = struct.unpack('<I', pe[0x3c:0x40])[0]
    expect(pe[:2] == b'MZ' and pe[lfa:lfa + 4] == b'PE\x00\x00', 'P04 hello.exe is PE (MZ, then PE at e_lfanew)')
    sus = rd('p04-bin', 'hello-mac-suspect')
    expect(b'@rpath' in sus or b'/tmp/' in sus or b'/Users/Shared' in sus, 'P04 the suspect binary loads from a place a user can write')
    if shutil.which('c++filt'):
        syms = [l for l in rd('p04-bin', 'symbols.txt').decode().split() if l.startswith('__Z')]
        r = subprocess.run(['c++filt', '-_'] + syms, capture_output=True, text=True)
        expect(r.returncode == 0 and all(not l.startswith('__Z') for l in r.stdout.split('\n') if l), 'P04 every mangled symbol demangles %s' % r.stdout.split('\n')[:2])


# ---------------------------------------------------------------- P05
def p05():
    msg = email.message_from_bytes(rd('p05-phish', 'invoice.eml'), policy=policy.default)
    parts = [p.get_content_type() for p in msg.walk()]
    expect(msg['From'] is not None and 'text/html' in ' '.join(parts), 'P05 invoice.eml parses: %s' % parts)
    readme = rd('p05-phish', 'README.md').decode()
    expect('hxxp' in readme or '[.]' in readme, 'P05 the README writes indicators defanged')


# ---------------------------------------------------------------- P07 and the docker lab
def p07():
    cfg = rd('p07-tunnels', 'ssh_config').decode()
    bastion = cfg.split('Host itp-bastion')[1].split('\nHost ')[0]
    expect('ForwardAgent no' in bastion and 'Port 2222' in bastion and '127.0.0.1' in bastion, 'P07 ssh_config: the bastion is 127.0.0.1:2222 with ForwardAgent no')
    expect(cfg.count('ProxyJump itp-bastion') == 2 and 'ForwardAgent yes' not in cfg, 'P07 ssh_config: both internal hosts go through the bastion; nothing forwards an agent')
    comp = open(os.path.join(DOCKER, 'compose.yaml')).read()
    ports = re.findall(r'- "([^"]+:\d+:\d+)"', comp)
    expect(ports == ['127.0.0.1:2222:22'], 'itp-lab: one published port, on 127.0.0.1 (%s)' % ports)
    inner = comp.split('\n  inner:\n')[-1]
    expect('internal: true' in inner and '10.79.0.0/24' in inner, 'itp-lab: the inner network is internal, 10.79.0.0/24')
    for host in ('node', 'web', 'vnc'):
        s = open(os.path.join(DOCKER, host, 'sshd_config')).read()
        rules = dict(l.split(None, 1) for l in s.splitlines() if l.strip() and not l.startswith('#'))
        expect(rules.get('PasswordAuthentication') == 'no' and rules.get('AllowAgentForwarding') == 'no' and rules.get('GatewayPorts') == 'no' and rules.get('PermitRootLogin') == 'no',
               'itp-lab %s sshd: no passwords, no root, no agent forwarding, GatewayPorts no' % host)
        expect(not any('#' in l for l in s.splitlines() if l.strip() and not l.lstrip().startswith('#')), 'itp-lab %s sshd: no trailing comments (sshd would reject them)' % host)
    expect('listen 127.0.0.1:80;' in open(os.path.join(DOCKER, 'web', 'nginx.conf')).read(), 'itp-lab web: nginx listens on loopback only')
    expect('-localhost' in open(os.path.join(DOCKER, 'vnc', 'start.sh')).read(), 'itp-lab vnc: x11vnc listens on loopback only')


# ---------------------------------------------------------------- P08
def p08():
    from unittest.mock import patch

    sys.dont_write_bytecode = True   # leave no __pycache__ in the kit folder
    sys.path.insert(0, os.path.join(LABS, 'p08-api'))
    import itpctl
    L = itpctl.Lines()
    got = []
    for c in [b'{"id":"1","ok":tr', b'ue}\n{"event":"tab.created"}\n\n{"id"', b':"2"}\n']:
        got += L.feed(c)
    expect(got == [b'{"id":"1","ok":true}', b'{"event":"tab.created"}', b'{"id":"2"}'] and L.buf == b'', 'P08 itpctl.Lines frames split reads into whole lines')
    with tempfile.TemporaryDirectory() as t:
        tok = os.path.join(t, 'api.token')
        open(tok, 'w').write('lab\n')
        os.chmod(tok, 0o600)
        expect(itpctl.read_token(tok) == 'lab', 'P08 a 0600 token file is read')
        os.chmod(tok, 0o644)
        try:
            itpctl.read_token(tok)
            expect(False, 'P08 a 0644 token file is refused')
        except SystemExit:
            expect(True, 'P08 a 0644 token file is refused')
        with patch.dict(os.environ, {'ITERMINAL_TOKEN': 'Lab-Only-Env'}):
            expect(itpctl.credential() == 'Lab-Only-Env', 'P08 explicit environment credential works without the mirror')
            expect(itpctl.credential(io.StringIO('Lab-Only-Stdin\n')) == 'Lab-Only-Stdin',
                   'P08 stdin credential takes precedence')
    expect(itpctl.MAX_LINE == 1048576, 'P08 the client knows the 1 MiB line limit')
    ev = [json.loads(l) for l in rd('p08-api', 'events.jsonl').decode().splitlines()]
    expect(all('event' in e and 'data' in e for e in ev) and ev == sorted(ev, key=lambda e: e['received']), 'P08 events.jsonl: %d events in time order' % len(ev))
    with patch.object(itpctl, 'Client') as client:
        client.return_value.call.side_effect = [None, None, None, None, None, 'hex viewer basics', '/synthetic/smoke.png']
        import runpy
        from contextlib import redirect_stdout
        with redirect_stdout(io.StringIO()) as output:
            runpy.run_path(os.path.join(LABS, 'p08-api', 'smoke.py'), run_name='__main__')
        expect('smoke test passed' in output.getvalue() and client.return_value.call.call_count == 7,
               'P08 smoke client consumes seven synthetic replies')


# ---------------------------------------------------------------- P09
def p09():
    robots = rd('p09-shop', 'robots.txt').decode()
    expect('Disallow: /admin/' in robots and 'Crawl-delay: 1' in robots, 'P09 robots.txt disallows /admin/ and asks for 1 s')
    pods = sum(rd('p09-shop', 'catalogue/page-%d.html' % i).decode().count('class="product_pod"') for i in (1, 2))
    expect(pods == 12, 'P09 12 books on two catalogue pages')
    for d, _, fs in os.walk(os.path.join(LABS, 'p09-shop')):
        for f in fs:
            if f.endswith('.html'):
                h = open(os.path.join(d, f), encoding='utf-8').read()
                ext = [u for u in re.findall(r'href="([^"]+)"', h) if re.match(r'https?://', u)]
                if ext:
                    expect(False, 'P09 %s links off the site: %s' % (f, ext))


# ---------------------------------------------------------------- P10
def p10():
    setup = rd('p10-incident', 'setup-incident.sh').decode()
    shim = setup.split("<<'SHIM'")[1].split('\nSHIM')[0]
    expect(not re.search(r'\bread\b|stty|/dev/tty|curl|nc ', shim) and 'exec /usr/bin/sudo "$@"' in shim, 'P10 the shim reads nothing and hands over to the real sudo')
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        sh = lambda s: subprocess.run(['sh', '-c', s], env=env, capture_output=True, text=True)
        sh('sh "%s"' % os.path.join(LABS, 'p10-incident', 'setup-incident.sh'))
        r = sh('. "$HOME/lab/itp/profile"; command -v sudo; itp_restore >/dev/null; command -v sudo')
        a, b = (r.stdout.split('\n') + ['', ''])[:2]
        expect(a.startswith(home) and not b.startswith(home), 'P10 the profile puts the shim first; itp_restore puts PATH back (%s, then %s)' % (a, b))
        mode = os.stat(os.path.join(home, 'lab/itp/bin')).st_mode & 0o777
        expect(mode == 0o777, 'P10 the lab folder is world-writable, as the incident needs')
        sh('sh "%s"' % os.path.join(LABS, 'p10-incident', 'teardown.sh'))
        left = [os.path.relpath(os.path.join(d, f), home) for d, _, fs in os.walk(home) for f in fs]
        expect(not left and not os.path.exists(os.path.join(home, 'lab/itp/bin')), 'P10 teardown leaves nothing behind %s' % left)
    log = rd('p10-incident', 'auth.log').decode()
    acc = re.findall(r'Accepted (\w+) for (\S+) from (\S+)', log)
    expect(acc == [('publickey', 'ada', '10.78.0.23'), ('password', 'deploy', '203.0.113.45')], 'P10 auth.log: two accepted logins, one by password from the spraying address')


# ---------------------------------------------------------------- P11
def p11():
    P = 'p11-site'
    want = {l[66:]: l[:64] for l in rd(P, 'release.sha256').decode().splitlines()}
    files = lambda top: {os.path.relpath(os.path.join(d, f), os.path.join(LABS, P, top)) for d, _, fs in os.walk(os.path.join(LABS, P, top)) for f in fs}
    expect(files('release') == set(want) and all(hashlib.sha256(rd(P, 'release/' + n)).hexdigest() == h for n, h in want.items()), 'P11 release.sha256 lists the %d files of the release' % len(want))
    changed = {n for n in want if rd(P, 'live/' + n) != rd(P, 'release/' + n)}
    expect(changed == {'css/site.css', 'img/logo.png', 'js/cart.js'} and files('live') - set(want) == {'img/.cache.php'}, 'P11 three changed files and one new one: %s' % sorted(changed))
    js, old, logo = rd(P, 'live/js/cart.js'), rd(P, 'release/js/cart.js'), rd(P, 'live/img/logo.png')
    tail = js[len(old):].decode()
    host = base64.b64decode(re.search(r'atob\("([^"]+)"\)', tail)[1]).decode()
    expect(js.startswith(old) and '__harbourLab!==1)return' in tail and host.split('/')[2].endswith('.example'), 'P11 the added script returns at once, and its address ends in .example')
    expect(logo.startswith(rd(P, 'release/img/logo.png')) and b'exit;' in logo and b'exit(' in rd(P, 'live/img/.cache.php'), 'P11 both PHP fragments stop at once')
    if shutil.which('node'):
        with tempfile.TemporaryDirectory() as d:
            test = os.path.join(d, 't.js')
            open(test, 'w').write('let asked = 0; globalThis.window = { }; globalThis.document = { forms: { order: { addEventListener() { asked++; } } } }; globalThis.Image = class { set src(u) { asked++; } };\n' + tail + '\nif (asked) process.exit(1);\n')
            expect(subprocess.run(['node', test]).returncode == 0, 'P11 run in Node without the lab variable, the added script does nothing')
    utc = datetime.timezone.utc
    stamp = lambda text: datetime.datetime.fromisoformat(text)
    web = [(stamp(l.split()[0]), l) for l in rd(P, 'logs/web.log').decode().splitlines()]
    no, ok = (next(t for t, l in web if '.cache.php" ' + s in l) for s in ('404', '200'))
    fits = []
    for h in range(-12, 15):
        up = stamp(re.search(r'^(\S+ \S+) .*STOR /img/\.cache\.php', rd(P, 'logs/ftp.log').decode(), re.M)[1]).replace(tzinfo=datetime.timezone(datetime.timedelta(hours=h)))
        if no < up < ok:
            fits.append(h)
    expect(fits == [1], 'P11 of all time zones only UTC+1 has no contradiction %s' % fits)
    size = len(js)
    got = {l.split()[1] for _, l in web if re.search(r'cart\.js" 200 %d$' % size, l)}
    orders = [l for _, l in web if 'POST /order' in l]
    entry = next(e for e in MAN[P] if e['name'] == 'logs/web.log')
    hit = sum(l.split()[1] in got for l in orders)
    expect((len(web), len(orders), hit) == (entry['lines'], entry['orders'], entry['affected']) and 0 < hit < len(orders), 'P11 %d of %d orders were affected' % (hit, len(orders)))


# ---------------------------------------------------------------- P12
def p12():
    P = 'p12-phone'
    main_file, log = rd(P, 'messages.db'), rd(P, 'messages.db-wal')
    n = lambda a, b: int.from_bytes(main_file[a:b], 'big')
    expect(main_file.startswith(b'SQLite format 3\0') and n(16, 18) * n(28, 32) == len(main_file) and n(36, 40) >= 1 and main_file[18] == 2, 'P12 the header: %d pages of %d bytes, %d free, WAL' % (n(28, 32), n(16, 18), n(36, 40)))
    expect(int.from_bytes(log[:4], 'big') in (0x377f0682, 0x377f0683), 'P12 the second file is a write-ahead log')
    with tempfile.TemporaryDirectory() as d:
        for x in ('messages.db', 'messages.db-wal'):
            open(os.path.join(d, x), 'wb').write(rd(P, x))
        path = os.path.join(d, 'messages.db')
        db = sqlite3.connect('file:%s?mode=ro&immutable=1' % path, uri=True)
        few, ids = db.execute('SELECT count(*) FROM message').fetchone()[0], {r[0] for r in db.execute('SELECT id FROM message')}
        db.close()
        expect(open(path, 'rb').read() == main_file and open(path + '-wal', 'rb').read() == log, 'P12 reading with immutable=1 changes neither file')
        db = sqlite3.connect(path)
        last = db.execute("SELECT text, datetime(date / 1000000000 + 978307200, 'unixepoch') FROM message ORDER BY id DESC LIMIT 4").fetchall()
        many = db.execute('SELECT count(*) FROM message').fetchone()[0]
        spans = [db.execute(q).fetchone()[0] for q in ("SELECT max(datetime(start, 'unixepoch')) FROM call", "SELECT max(datetime(time / 1000000 - 11644473600, 'unixepoch')) FROM visit")]
        db.close()
        expect(many == few + 4 and last[0][1].startswith('2026-02-10'), 'P12 four messages are only in the log (%d and %d)' % (few, many))
        expect(all('2026-02' <= s < '2026-02-11' for s in spans), 'P12 no call and no page is newer than the copy %s' % spans)
    gone = [i for i in range(1, max(ids)) if i not in ids]
    expect(b'4471' in main_file and len(gone) == 61 and gone[-1] - gone[-2] > 1, 'P12 the deleted message is still in the file; its number stands alone among the missing')


# ---------------------------------------------------------------- P13
def p13():
    P = 'p13-slow'
    m = json.loads(rd(P, 'measured.json'))
    top = lambda x: max(('redirected', 'connect', 'wait', 'load'), key=x.get)
    expect([top(m[k][1]) for k in ('report', 'photo', 'old')] == ['wait', 'load', 'redirected'], 'P13 report waits, photo loads, old is sent around')
    slow = [x['total'] > 1000 for x in m['search']]
    expect(sum(slow) == 3 and max(x['total'] for x in m['till10']) > 5 * max(x['total'] for x in m['till']), 'P13 search is slow 3 times in %d, till only in company' % len(slow))
    src = rd(P, 'slow.py').decode()
    expect('("127.0.0.1", 8076)' in src and '0.0.0.0' not in src, 'P13 the server listens on this computer only')
    server = subprocess.Popen([sys.executable, 'slow.py'], cwd=os.path.join(LABS, P), stdout=subprocess.DEVNULL, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    try:
        run = lambda page: json.loads(subprocess.run([sys.executable, 'measure.py', 'http://127.0.0.1:8076/' + page, '--json'], cwd=os.path.join(LABS, P), capture_output=True, text=True, check=True).stdout)[0]
        for _ in range(40):
            time.sleep(0.1)
            try:
                run('ok'); break
            except subprocess.CalledProcessError:
                continue
        a, b = run('report'), run('old')
        expect(top(a) == 'wait' and a['bytes'] == 700 and b['redirects'] == 5 and b['status'] == 200, 'P13 measured now: report waits %d ms, old is redirected %d times' % (a['wait'], b['redirects']))
    finally:
        server.terminate()
        server.wait()


# ---------------------------------------------------------------- every file: no real third party
ALLOWED_HOSTS = {'localhost', 'example.com', 'example.net', 'example.org', 'books.toscrape.com', 'toscrape.com', 'badssl.com',
                 'schema.org', 'www.sitemaps.org', 'www.w3.org', 'www.apple.com'}
NAME = re.compile(r'\b((?:[a-z0-9-]+\.)+(?:com|net|org|io|ru|cn|xyz|top|info|biz|co|app|dev|example|test|local|invalid))\b', re.I)
IP = re.compile(r'\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b')


def reserved_ip(a, b, c, d):
    return (a == 127 or a == 0 or (a, b) in ((10, 78), (10, 79)) or (a, b, c) in ((192, 0, 2), (198, 51, 100), (203, 0, 113))
            or a == 255 or (a, b) == (169, 254) or a >= 224)


def hosts():
    bad = []
    roots = [LABS, DOCKER]
    for root in roots:
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f)
                b = open(p, 'rb').read()
                if b'\x00' in b[:4096] and not f.endswith(('.eml', '.txt')):
                    continue
                t = b.decode('utf-8', 'replace')
                t = t.replace('[.]', '.')
                for n in NAME.findall(t):
                    n = n.lower()
                    if n in ALLOWED_HOSTS or n.endswith(('.example', '.test', '.invalid', '.local', '.example.com', '.example.net', '.example.org')):
                        continue
                    if re.fullmatch(r'[a-z0-9_-]+\.(py|sh|txt|md|log|json|yaml|org)', n) and not n.endswith('.org'):
                        continue
                    bad.append((os.path.relpath(p, ROOT), n))
                for m in IP.finditer(t):
                    q = tuple(int(x) for x in m.groups())
                    if max(q) <= 255 and not reserved_ip(*q) and not re.search(r'\d\.\d+\.\d+\.\d+$', t[max(0, m.start() - 8):m.start()]):
                        ctx = t[max(0, m.start() - 12):m.end() + 4]
                        if re.search(r'version|v\d|python|\d\.\d\.\d+\.\d+\.\d', ctx, re.I):
                            continue
                        bad.append((os.path.relpath(p, ROOT), m.group(0)))
    bad = sorted(set(bad))
    expect(not bad, 'every host name and address in the lab files is reserved, the lab\'s own, or one the book names %s' % bad[:8])


def main():
    for fn in (manifest, p01, p02, p03, p04, p05, p07, p08, p09, p10, p11, p12, p13, hosts):
        print('--', fn.__name__)
        try:
            fn()
        except Exception as e:
            expect(False, '%s raised %r' % (fn.__name__, e))
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
