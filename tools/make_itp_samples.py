#!/usr/bin/env python3
"""Make the Field Projects (iTERMiNAL) project files in labs/itp/<project>/ and their manifest.

Every file is made here, from fixed values and fixed seeds, for the book. Nothing is copied from elsewhere, every person,
host and secret is made up, and every network name is one reserved for examples (.example, .test, 192.0.2.0/24, 10.78/16).
The chapters embed the files (chapters/itp.py reads labs/itp/manifest.json) so the page makes no network request; the
"project kit" lab in each chapter lets a reader save them.

    python3 tools/make_itp_samples.py          (needs Pillow and cryptography; the build needs neither)

Most files are byte-for-byte reproducible. The ones that pass through zlib or SQLite may differ by a few bytes between
library versions, which is why test/itp_samples.py checks what each file *is* (its type, its fields, its checksums)
rather than comparing bytes with a fresh run.
"""
import datetime
import gzip
import hashlib
import io
import json
import os
import random
import sqlite3
import struct
import sys
import tempfile
import wave
import zipfile
import zlib
import math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'labs', 'itp')
MANIFEST = {}


def put(project, name, data, what, **extra):
    d = os.path.join(OUT, project)
    os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
    if isinstance(data, str):
        data = data.encode()
    with open(os.path.join(d, name), 'wb') as f:
        f.write(data)
    if name.endswith('.sh'):
        os.chmod(os.path.join(d, name), 0o755)
    entry = {'name': name, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'what': what}
    entry.update(extra)
    MANIFEST.setdefault(project, []).append(entry)
    print(f'{project}/{name:28} {len(data):7} bytes')
    return data


# ================================================================ P01 Byte Detective: a "recovered USB stick"
def png_bytes(w, h, pixels):
    """A PNG from a list of rows of (r, g, b). Written by hand so every chunk is ours to explain."""
    def chunk(t, body):
        return struct.pack('>I', len(body)) + t + body + struct.pack('>I', zlib.crc32(t + body) & 0xffffffff)
    raw = b''.join(b'\x00' + bytes(c for px in row for c in px) for row in pixels)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    text = b'Software\x00made for the CODEX_LMS book'
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'tEXt', text) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def sunset(w, h, seed):
    """Sky, a sun and a sea: a tiny drawing that compresses well."""
    r = random.Random(seed)
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            if y < h * 0.62:
                t = y / (h * 0.62)
                px = (int(250 - 60 * t), int(150 - 70 * t + 40 * (1 - t)), int(90 + 110 * t))
                if (x - w * 0.68) ** 2 + (y - h * 0.5) ** 2 < (h * 0.17) ** 2:
                    px = (255, 214, 102)
            else:
                wave_ = 12 if (x + 3 * y) % 11 == 0 else 0
                px = (30 + wave_, 70 + wave_, 120 + wave_ + r.randrange(4))
            row.append(px)
        rows.append(row)
    return rows


def pdf_bytes(title, lines):
    """A one-page PDF with an Info dictionary. Offsets in the xref table are computed, so the file is valid."""
    stream = 'BT /F1 14 Tf 56 760 Td 18 TL ' + ' '.join('(%s) Tj T*' % s.replace('(', r'\(').replace(')', r'\)') for s in lines) + ' ET'
    objs = [
        '<< /Type /Catalog /Pages 2 0 R >>',
        '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
        '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
        '<< /Length %d >>\nstream\n%s\nendstream' % (len(stream), stream),
        '<< /Title (%s) /Author (A. Example) /Producer (CODEX_LMS book generator) /CreationDate (D:20260314092653Z) >>' % title,
    ]
    out = b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += ('%d 0 obj\n%s\nendobj\n' % (i, o)).encode('latin-1')
    xref = len(out)
    out += ('xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1)).encode()
    out += b''.join(('%010d 00000 n \n' % o).encode() for o in offs)
    out += ('trailer\n<< /Size %d /Root 1 0 R /Info 6 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xref)).encode()
    return out


WHEN = (2026, 3, 14, 9, 26, 52)


def zip_bytes(entries):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in entries:
            zi = zipfile.ZipInfo(name, WHEN)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)
    return b.getvalue()


def wav_bytes():
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(8000)
        w.writeframes(bytes(int(128 + 90 * math.sin(2 * math.pi * 440 * i / 8000) * min(1, (4000 - i) / 800)) for i in range(4000)))
    return b.getvalue()


def sqlite_bytes():
    fd, p = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    os.remove(p)
    con = sqlite3.connect(p)
    con.execute('PRAGMA page_size=1024')
    con.execute('PRAGMA journal_mode=DELETE')
    con.execute('CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT)')
    people = [('Ada Example', 'ada@example.com', '+1 555 0100'), ('Ben Sample', 'ben@example.org', '+1 555 0101'),
              ('Cy Placeholder', 'cy@example.net', '+1 555 0102'), ('Dee Test', 'dee@corp.example', '+1 555 0103')]
    con.executemany('INSERT INTO contacts (name, email, phone) VALUES (?,?,?)', people)
    con.commit()
    con.close()
    data = open(p, 'rb').read()
    os.remove(p)
    return data


def gzip_bytes(name, data):
    b = io.BytesIO()
    with gzip.GzipFile(filename=name, mode='wb', fileobj=b, mtime=1773480412, compresslevel=9) as g:
        g.write(data)
    return b.getvalue()


def ds_store(records):
    """A .DS_Store: a buddy-allocated file holding one B-tree ("DSDB") of (filename, code, type, value) records.

    Layout (every offset below is counted from byte 4 of the file, as the format does):
      0x0000  header block (32 bytes)
      0x0020  DSDB block: root node, levels, record count, node count, page size
      0x0800  the allocator's own block: block addresses, table of contents, free lists
      0x1000  the one B-tree node (a leaf), 4096 bytes
    """
    def rec(name, code, typ, val):
        nm = name.encode('utf-16-be')
        out = struct.pack('>I', len(nm) // 2) + nm + code.encode() + typ.encode()
        if typ == 'long':
            out += struct.pack('>I', val)
        elif typ == 'shor':
            out += struct.pack('>I', val)
        elif typ == 'bool':
            out += bytes([val])
        elif typ == 'blob':
            out += struct.pack('>I', len(val)) + val
        elif typ == 'ustr':
            u = val.encode('utf-16-be')
            out += struct.pack('>I', len(u) // 2) + u
        elif typ in ('comp', 'dutc'):
            out += struct.pack('>Q', val)
        elif typ == 'type':
            out += val.encode()
        return out
    records = sorted(records, key=lambda r: (r[0].lower(), r[1]))
    leaf = struct.pack('>II', 0, len(records)) + b''.join(rec(*r) for r in records)
    assert len(leaf) <= 4096
    leaf = leaf.ljust(4096, b'\x00')
    dsdb = struct.pack('>IIIII', 2, 0, len(records), 1, 0x1000).ljust(32, b'\x00')
    addrs = [0x0800 | 11, 0x0020 | 5, 0x1000 | 12]
    root = struct.pack('>II', len(addrs), 0) + b''.join(struct.pack('>I', a) for a in addrs).ljust(256 * 4, b'\x00')
    root += struct.pack('>I', 1) + bytes([4]) + b'DSDB' + struct.pack('>I', 1)
    # free lists: one per size 2^0..2^31; the free buddies of this small file are listed so readers that check them agree
    free = {i: [] for i in range(32)}
    free[5] += [0x0040, 0x0060]
    free[7] += [0x0080]
    free[8] += [0x0100]
    free[9] += [0x0200]
    free[10] += [0x0400]
    free[13] += [0x2000]
    free[14] += [0x4000]
    for k in range(15, 31):
        free[k].append(1 << k)
    for i in range(32):
        root += struct.pack('>I', len(free[i])) + b''.join(struct.pack('>I', a) for a in free[i])
    assert len(root) <= 2048
    root = root.ljust(2048, b'\x00')
    body = bytearray(0x2000)
    body[0x0000:0x0020] = b'Bud1' + struct.pack('>III', 0x0800, 2048, 0x0800) + bytes([0x00, 0x00, 0x10, 0x0c, 0, 0, 0, 0x87, 0, 0, 0x20, 0x0b, 0, 0, 0, 0])
    body[0x0020:0x0040] = dsdb
    body[0x0800:0x1000] = root
    body[0x1000:0x2000] = leaf
    return struct.pack('>I', 1) + bytes(body)


def iloc(x, y):
    return struct.pack('>II', x, y) + b'\xff\xff\xff\xff\xff\xff\x00\x00'


def p01():
    P = 'p01-usb'
    img = png_bytes(96, 64, sunset(96, 64, 412))
    put(P, 'IMG_0412', img, 'a PNG with no extension (96 x 64 sunset)', claim='none', real='png')
    put(P, 'invoice.jpg', pdf_bytes('Invoice 2026-0412', ['Invoice 2026-0412', 'Example Supplies Ltd', 'Total due: 1,240.00 (made up)']),
        'a one-page PDF named .jpg', claim='jpeg', real='pdf')
    put(P, 'notes.txt', zip_bytes([('notes/todo.md', '# To do\n- back up the laptop\n- rotate the Wi-Fi password\n'),
                                    ('notes/meeting.md', '# Meeting 14 March\nAgreed: move the archive to the NAS.\n')]),
        'a ZIP archive named .txt', claim='text', real='zip')
    csv_ = 'account,owner,balance\n1001,Ada Example,1200.50\n1002,Ben Sample,87.10\n1003,Cy Placeholder,0.00\n'
    put(P, 'backup.tar', gzip_bytes('accounts.csv', csv_.encode()), 'gzip of a CSV, named .tar; the gzip header keeps the original name', claim='tar', real='gzip')
    put(P, 'contacts.db.bak', sqlite_bytes(), 'an SQLite database with one table of four made-up contacts', claim='backup', real='sqlite')
    put(P, 'voice-memo.m4a', wav_bytes(), 'half a second of a 440 Hz tone as an 8 kHz 8-bit WAV, named .m4a', claim='m4a', real='wav')
    hidden = zip_bytes([('keys/README.txt', 'These are not real keys. If you found this, you carved it correctly.\n'),
                        ('keys/wifi.txt', 'SSID: HomeLab-Example\nPSK: correct-horse-battery-staple (made up)\n')])
    holiday = png_bytes(96, 64, sunset(96, 64, 2026))
    put(P, 'holiday.png', holiday + hidden, 'a valid PNG with a ZIP archive appended after IEND', claim='png', real='png+zip',
        png_end=len(holiday), zip_at=len(holiday))
    scan = bytearray(png_bytes(64, 48, [[(240 - 2 * y, 240 - 2 * y, 235 - 2 * y) if (x // 8 + y // 8) % 2 else (40 + y, 40 + y, 60 + y) for x in range(64)] for y in range(48)]))
    good = scan[0x17]
    scan[0x17] = 0   # the low byte of the height: IHDR now says 64 x 0, and its CRC no longer matches
    put(P, 'scan.png', bytes(scan), 'a PNG whose IHDR height has been zeroed (offset 0x17); its stored CRC is still the original',
        claim='png', real='png (damaged)', bad_offset=0x17, good_byte=good)
    put(P, 'vault.bin', random.Random(0x17E4).randbytes(16384), '16 KiB of random bytes: no signature, near 8 bits of entropy per byte', claim='unknown', real='data')
    put(P, 'README', '﻿Read me first\r\nThe photos are from the March trip. The invoice is for the printer.\r\n'.encode('utf-16-le'),
        'text in UTF-16 little-endian with a byte-order mark', claim='none', real='utf16')
    recs = []
    names_now = ['IMG_0412', 'invoice.jpg', 'notes.txt', 'backup.tar', 'contacts.db.bak', 'voice-memo.m4a', 'holiday.png', 'scan.png', 'vault.bin', 'README']
    gone = ['passwords-OLD.xlsx', 'project-x-budget.pdf', 'tax-2025.zip']
    for i, n in enumerate(names_now + gone):
        recs.append((n, 'Iloc', 'blob', iloc(64 + 96 * (i % 5), 48 + 96 * (i // 5))))
    for n, sz in (('passwords-OLD.xlsx', 18432), ('project-x-budget.pdf', 204800), ('tax-2025.zip', 1048576)):
        recs.append((n, 'lg1S', 'comp', sz))
        recs.append((n, 'ph1S', 'comp', (sz + 4095) // 4096 * 4096))
    recs.append(('.', 'vSrn', 'long', 1))
    recs.append(('.', 'icvl', 'type', 'icnv'))
    put(P, '.DS_Store', ds_store(recs), 'a Finder .DS_Store that still lists three files no longer in the folder', claim='none', real='dsstore',
        gone=gone)


# ================================================================ P02 Certificate Autopsy: a book PKI
def _is_probable_prime(n, r):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(40):
        a = r.randrange(2, n - 2)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def fixed_rsa(seed, bits=2048):
    """An RSA key made from a seeded generator, so the same key (and, with PKCS#1 v1.5, the same certificate) comes out every time.
    Fine for a book's lab; never make a real key this way."""
    from cryptography.hazmat.primitives.asymmetric import rsa
    r = random.Random(seed)
    e = 65537

    def prime():
        while True:
            c = r.getrandbits(bits // 2) | (1 << (bits // 2 - 1)) | (1 << (bits // 2 - 2)) | 1
            if math.gcd(c - 1, e) == 1 and _is_probable_prime(c, r):
                return c
    p, q = prime(), prime()
    if p < q:
        p, q = q, p
    n, phi = p * q, (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    pub = rsa.RSAPublicNumbers(e, n)
    return rsa.RSAPrivateNumbers(p, q, d, d % (p - 1), d % (q - 1), pow(q, -1, p), pub).private_key()


def p02():
    from cryptography import x509
    from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID, AuthorityInformationAccessOID
    from cryptography.hazmat.primitives import hashes, serialization
    P = 'p02-pki'
    UTC = datetime.timezone.utc

    def name(cn, o='Example Lab PKI (book)'):
        return x509.Name([x509.NameAttribute(NameOID.COUNTRY_NAME, 'GB'), x509.NameAttribute(NameOID.ORGANIZATION_NAME, o), x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    ca_k, int_k, leaf_k, rogue_k = fixed_rsa('itp-ca'), fixed_rsa('itp-int'), fixed_rsa('itp-leaf'), fixed_rsa('itp-rogue')
    ca_n, int_n = name('Example Lab Root CA'), name('Example Lab Issuing CA 1')

    def build(subject, issuer, pub, sign_key, serial, nb, na, ca=False, pathlen=None, sans=None, issuer_pub=None, aia=True):
        b = (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(pub).serial_number(serial)
             .not_valid_before(datetime.datetime(*nb, tzinfo=UTC)).not_valid_after(datetime.datetime(*na, tzinfo=UTC)))
        b = b.add_extension(x509.BasicConstraints(ca=ca, path_length=pathlen), critical=True)
        if ca:
            b = b.add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
        else:
            b = b.add_extension(x509.KeyUsage(True, False, True, False, False, False, False, False, False), critical=True)
            b = b.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        b = b.add_extension(x509.SubjectKeyIdentifier.from_public_key(pub), critical=False)
        b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_pub or sign_key.public_key()), critical=False)
        if sans:
            b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(s) if not s[0].isdigit() else x509.IPAddress(__import__('ipaddress').ip_address(s)) for s in sans]), critical=False)
        if aia and issuer is not subject:
            b = b.add_extension(x509.AuthorityInformationAccess([
                x509.AccessDescription(AuthorityInformationAccessOID.CA_ISSUERS, x509.UniformResourceIdentifier('http://pki.example/issuing-ca-1.crt')),
                x509.AccessDescription(AuthorityInformationAccessOID.OCSP, x509.UniformResourceIdentifier('http://ocsp.pki.example'))]), critical=False)
            b = b.add_extension(x509.CRLDistributionPoints([x509.DistributionPoint([x509.UniformResourceIdentifier('http://pki.example/issuing-ca-1.crl')], None, None, None)]), critical=False)
        return b.sign(sign_key, hashes.SHA256())

    ca = build(ca_n, ca_n, ca_k.public_key(), ca_k, 0x1001, (2026, 1, 1), (2046, 1, 1), ca=True, pathlen=1, aia=False)
    inter = build(int_n, ca_n, int_k.public_key(), ca_k, 0x2001, (2026, 1, 1), (2041, 1, 1), ca=True, pathlen=0, aia=False)
    certs = [
        ('ca', ca, 'the book\'s root CA (self-signed, 20 years): trust this in the lab only'),
        ('issuing-ca', inter, 'the intermediate CA that signs the server certificates'),
        ('leaf-localhost', build(name('localhost'), int_n, leaf_k.public_key(), int_k, 0x3001, (2026, 1, 1), (2027, 12, 1), sans=['localhost', '127.0.0.1', '::1']),
         'a healthy server certificate for localhost, 127.0.0.1 and ::1'),
        ('leaf-expired', build(name('localhost'), int_n, leaf_k.public_key(), int_k, 0x3002, (2026, 1, 1), (2026, 2, 1), sans=['localhost']),
         'the same server, but its validity ended on 1 February 2026'),
        ('leaf-future', build(name('localhost'), int_n, leaf_k.public_key(), int_k, 0x3003, (2040, 1, 1), (2041, 1, 1), sans=['localhost']),
         'a certificate that is not valid until 2040'),
        ('leaf-wronghost', build(name('intranet.example'), int_n, leaf_k.public_key(), int_k, 0x3004, (2026, 1, 1), (2027, 12, 1), sans=['intranet.example', 'www.intranet.example']),
         'valid and well signed, but for intranet.example, not localhost'),
        ('selfsigned', build(name('localhost', 'Nobody You Know'), name('localhost', 'Nobody You Know'), rogue_k.public_key(), rogue_k, 0x4001, (2026, 1, 1), (2027, 12, 1), sans=['localhost'], aia=False),
         'self-signed for localhost: nothing you trust vouches for it'),
    ]
    for cid, c, what in certs:
        der = c.public_bytes(serialization.Encoding.DER)
        put(P, cid + '.der', der, what + ' (DER)', cert=cid, sha256_der=hashlib.sha256(der).hexdigest())
        put(P, cid + '.pem', c.public_bytes(serialization.Encoding.PEM), what + ' (PEM)', cert=cid)
    pem = serialization.Encoding.PEM
    put(P, 'leaf-localhost.key', leaf_k.private_bytes(pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()),
        'the private key for the localhost certificates: a lab key, published in a book, worthless by design')
    put(P, 'rogue.key', rogue_k.private_bytes(pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()), 'the private key of the self-signed certificate (lab only)')
    leaf_pem = certs[2][1].public_bytes(pem)
    put(P, 'chain-full.pem', leaf_pem + inter.public_bytes(pem), 'leaf followed by its intermediate: what a correct server sends')
    put(P, 'chain-leaf-only.pem', leaf_pem, 'the leaf alone: the "incomplete chain" mistake')
    put(P, 'serve.py', SERVE_PY, 'a 30-line Python HTTPS server for any certificate in this folder (localhost:8443)')
    put(P, 'README.md', PKI_README, 'what each file is, and the five failures you can reproduce')


SERVE_PY = '''"""Serve https://localhost:8443/ with one of the book's lab certificates. Lab use only.

    python3 serve.py                  # healthy: leaf + intermediate, trusted once you add ca.pem to a lab trust store
    python3 serve.py expired          # also: future, wronghost, selfsigned, leaf-only
"""
import http.server
import ssl
import sys

CASES = {
    'good': ('chain-full.pem', 'leaf-localhost.key'),
    'leaf-only': ('chain-leaf-only.pem', 'leaf-localhost.key'),
    'expired': ('leaf-expired.pem', 'leaf-localhost.key'),
    'future': ('leaf-future.pem', 'leaf-localhost.key'),
    'wronghost': ('leaf-wronghost.pem', 'leaf-localhost.key'),
    'selfsigned': ('selfsigned.pem', 'rogue.key'),
}
case = sys.argv[1] if len(sys.argv) > 1 else 'good'
cert, key = CASES[case]
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(cert, key)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8443), http.server.SimpleHTTPRequestHandler)
srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
print('serving', case, 'on https://localhost:8443/  (Ctrl-C to stop)')
srv.serve_forever()
'''

PKI_README = '''# The book's lab PKI

Everything here was made by `tools/make_itp_samples.py` for the Certificate Autopsy project. The keys are published,
so they protect nothing: use them only on your own machine, and never add `ca.pem` to your everyday trust store.

| Case | Serve it with | What a careful client says |
|---|---|---|
| healthy | `python3 serve.py` | trusted, if (and only if) you trust `ca.pem` for this test |
| incomplete chain | `python3 serve.py leaf-only` | cannot build a path to a trusted root (the intermediate is missing) |
| expired | `python3 serve.py expired` | the certificate's validity ended on 2026-02-01 |
| not yet valid | `python3 serve.py future` | the certificate is not valid before 2040-01-01 |
| wrong host | `python3 serve.py wronghost` | the certificate is for intranet.example, not localhost |
| untrusted | `python3 serve.py selfsigned` | self-signed by an issuer nobody trusts |

Compare with `openssl verify -CAfile ca.pem -untrusted issuing-ca.pem leaf-localhost.pem`.
'''


# ================================================================ P03 pcap by hand
def csum16(b):
    if len(b) % 2:
        b += b'\x00'
    s = sum(struct.unpack('>%dH' % (len(b) // 2), b))
    while s >> 16:
        s = (s & 0xffff) + (s >> 16)
    return (~s) & 0xffff


def ip4(s):
    return bytes(int(x) for x in s.split('.'))


class Flow:
    """Ethernet + IPv4 + UDP/TCP frames with correct checksums, for a small, explainable capture."""
    MAC = {'10.78.0.23': bytes.fromhex('02005e0a1717'), '10.78.0.1': bytes.fromhex('02005e0a0101')}
    GW = bytes.fromhex('02005e0a0101')

    def __init__(self):
        self.ipid = 0x1c40
        self.frames = []

    def mac(self, ip):
        return self.MAC.get(ip, self.GW)

    def ip(self, src, dst, proto, payload, ttl=64):
        self.ipid += 1
        h = struct.pack('>BBHHHBBH4s4s', 0x45, 0, 20 + len(payload), self.ipid, 0x4000, ttl, proto, 0, ip4(src), ip4(dst))
        h = h[:10] + struct.pack('>H', csum16(h)) + h[12:]
        return h + payload

    def eth(self, src, dst, ipb):
        return self.mac(dst) + self.mac(src) + b'\x08\x00' + ipb

    def udp(self, t, src, sp, dst, dp, data, ttl=64):
        u = struct.pack('>HHHH', sp, dp, 8 + len(data), 0) + data
        ph = ip4(src) + ip4(dst) + struct.pack('>BBH', 0, 17, len(u))
        c = csum16(ph + u) or 0xffff
        u = u[:6] + struct.pack('>H', c) + u[8:]
        self.frames.append((t, self.eth(src, dst, self.ip(src, dst, 17, u, ttl)), 'udp'))

    def tcp(self, t, src, sp, dst, dp, seq, ack, flags, data=b'', opts=b'', win=65535, ttl=64):
        off = (20 + len(opts)) // 4
        hd = struct.pack('>HHIIBBHHH', sp, dp, seq, ack, off << 4, flags, win, 0, 0) + opts + data
        ph = ip4(src) + ip4(dst) + struct.pack('>BBH', 0, 6, len(hd))
        hd = hd[:16] + struct.pack('>H', csum16(ph + hd)) + hd[18:]
        self.frames.append((t, self.eth(src, dst, self.ip(src, dst, 6, hd, ttl)), 'tcp'))


def dns_name(n):
    return b''.join(bytes([len(p)]) + p.encode() for p in n.split('.')) + b'\x00'


def p03_frames():
    f = Flow()
    C, R, S = '10.78.0.23', '10.78.0.1', '192.0.2.80'
    t0 = 1773480412.000000
    q = struct.pack('>HHHHHH', 0x5ca1, 0x0100, 1, 0, 0, 0) + dns_name('shop.example') + struct.pack('>HH', 1, 1)
    f.udp(t0 + 0.000000, C, 53122, R, 53, q)
    a = struct.pack('>HHHHHH', 0x5ca1, 0x8180, 1, 1, 0, 0) + dns_name('shop.example') + struct.pack('>HH', 1, 1) + \
        b'\xc0\x0c' + struct.pack('>HHIH', 1, 1, 300, 4) + ip4(S)
    f.udp(t0 + 0.012418, R, 53, C, 53122, a)
    cs, ss = 0x6a1f0c00, 0x0b5e7a00
    syn_opts = bytes.fromhex('020405b4') + bytes.fromhex('01030306') + bytes.fromhex('0402') + bytes.fromhex('080a') + struct.pack('>II', 1000, 0)
    f.tcp(t0 + 0.013100, C, 50311, S, 80, cs, 0, 0x02, opts=syn_opts + b'\x00\x00\x00\x00'[:0])
    sa_opts = bytes.fromhex('020405b4') + bytes.fromhex('0402') + bytes.fromhex('080a') + struct.pack('>II', 777000, 1000) + bytes.fromhex('01030307')
    f.tcp(t0 + 0.041873, S, 80, C, 50311, ss, cs + 1, 0x12, opts=sa_opts, ttl=52)
    ts = lambda a, b: bytes.fromhex('0101080a') + struct.pack('>II', a, b)
    f.tcp(t0 + 0.041990, C, 50311, S, 80, cs + 1, ss + 1, 0x10, opts=ts(1029, 777000), win=2058)
    get = b'GET /catalogue/ HTTP/1.1\r\nHost: shop.example\r\nUser-Agent: field-projects-lab/1.0\r\nAccept: */*\r\n\r\n'
    f.tcp(t0 + 0.042210, C, 50311, S, 80, cs + 1, ss + 1, 0x18, get, opts=ts(1029, 777000), win=2058)
    f.tcp(t0 + 0.070551, S, 80, C, 50311, ss + 1, cs + 1 + len(get), 0x10, opts=ts(777028, 1029), win=509, ttl=52)
    body = b'<!doctype html><title>Shop</title><h1>Catalogue</h1><p>3 books.</p>\n'
    resp = b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: %d\r\nServer: lab\r\n\r\n' % len(body) + body
    f.tcp(t0 + 0.071402, S, 80, C, 50311, ss + 1, cs + 1 + len(get), 0x18, resp, opts=ts(777029, 1029), win=509, ttl=52)
    f.tcp(t0 + 0.071520, C, 50311, S, 80, cs + 1 + len(get), ss + 1 + len(resp), 0x10, opts=ts(1058, 777029), win=2056)
    f.tcp(t0 + 0.072001, C, 50311, S, 80, cs + 1 + len(get), ss + 1 + len(resp), 0x11, opts=ts(1058, 777029), win=2056)
    f.tcp(t0 + 0.099870, S, 80, C, 50311, ss + 1 + len(resp), cs + 2 + len(get), 0x11, opts=ts(777057, 1058), win=509, ttl=52)
    f.tcp(t0 + 0.099950, C, 50311, S, 80, cs + 2 + len(get), ss + 2 + len(resp), 0x10, opts=ts(1086, 777057), win=2056)
    return f.frames


def pcap_file(frames, big=False):
    e = '>' if big else '<'
    out = struct.pack(e + 'IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)
    for t, fr, _ in frames:
        sec = int(t)
        us = int(round((t - sec) * 1e6))
        out += struct.pack(e + 'IIII', sec, us, len(fr), len(fr)) + fr
    return out


def pcapng_file(frames):
    def block(t, body):
        n = 12 + len(body)
        pad = (-len(body)) % 4
        body += b'\x00' * pad
        n += pad
        return struct.pack('<II', t, n) + body + struct.pack('<I', n)

    def opt(code, val):
        return struct.pack('<HH', code, len(val)) + val + b'\x00' * ((-len(val)) % 4)
    shb = block(0x0A0D0D0A, struct.pack('<IHHq', 0x1A2B3C4D, 1, 0, -1) + opt(4, b'CODEX_LMS book generator') + opt(0, b''))
    idb = block(1, struct.pack('<HHI', 1, 0, 65535) + opt(2, b'en0') + opt(9, b'\x06') + opt(0, b''))
    out = shb + idb
    for t, fr, _ in frames:
        ts = int(round(t * 1e6))
        out += block(6, struct.pack('<IIIII', 0, ts >> 32, ts & 0xffffffff, len(fr), len(fr)) + fr + b'\x00' * ((-len(fr)) % 4))
    return out


def p03():
    P = 'p03-pcap'
    fr = p03_frames()
    put(P, 'handshake.pcap', pcap_file(fr), 'a DNS lookup, a TCP handshake, one HTTP GET and a close: %d Ethernet frames, little-endian pcap' % len(fr), frames=len(fr))
    put(P, 'handshake-be.pcap', pcap_file(fr, big=True), 'the same capture written big-endian: the magic reads a1 b2 c3 d4', frames=len(fr))
    put(P, 'handshake.pcapng', pcapng_file(fr), 'the same capture as pcapng (section, interface and enhanced packet blocks)', frames=len(fr))


# ================================================================ main
def main():
    which = sys.argv[1:] or ['p01', 'p02', 'p03']
    global MANIFEST
    mp = os.path.join(OUT, 'manifest.json')
    if os.path.exists(mp):
        MANIFEST = json.load(open(mp))
    for p in which:
        for k in [k for k in MANIFEST if k.startswith(p + '-')]:
            del MANIFEST[k]
        globals()[p]()
    os.makedirs(OUT, exist_ok=True)
    with open(mp, 'w') as f:
        json.dump(dict(sorted(MANIFEST.items())), f, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
