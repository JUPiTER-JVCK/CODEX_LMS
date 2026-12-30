#!/usr/bin/env python3
"""Make the book's own sample files in data/samples/ (everything there is drawn or written by this script).

The File Formats chapter, the macOS tools chapter and the OSINT chapter take them apart byte by byte. They are made once
and committed, so building the book needs neither Pillow nor ffmpeg. Run this again only to change them:

    python3 tools/make_samples.py          (needs Pillow; ffmpeg with libmp3lame and libx264 for the MP3 and MP4)

Every value that could vary between runs (times, names, ids) is fixed, so the output only changes when this script does,
except for the MP3 and MP4, whose encoders may differ slightly between ffmpeg versions.
"""
import base64, gzip, hashlib, lzma, io, os, plistlib, sqlite3, struct, subprocess, sys, tarfile, tempfile, uuid, wave, zipfile, zlib, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'samples')

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

WHEN = (2026, 3, 14, 9, 26, 53)
EXIF_WHEN = '2026:03:14 09:26:53'


def put(name, data):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(data)
    print(f'{name:16} {len(data):6} bytes')


# ---------------------------------------------------------------- the desk scene
def font(size):
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def scene(w=480, h=320):
    """A desk: a window, a monitor with a sticky note on it, a mug and a plant. Drawn at 480 x 320."""
    im = Image.new('RGB', (w, h), (222, 214, 198))
    d = ImageDraw.Draw(im)
    for y in range(0, 200):                                   # wall, a soft vertical gradient
        c = int(232 - y * 0.12)
        d.line([(0, y), (w, y)], fill=(c, c - 8, c - 22))
    d.rectangle([24, 24, 168, 150], fill=(150, 196, 232), outline=(250, 250, 250), width=6)   # window
    d.line([(96, 24), (96, 150)], fill=(250, 250, 250), width=5)
    d.line([(24, 87), (168, 87)], fill=(250, 250, 250), width=5)
    d.ellipse([110, 36, 146, 72], fill=(255, 226, 120))                                       # the sun
    d.polygon([(24, 150), (70, 112), (110, 150)], fill=(98, 160, 110))                         # a hill
    d.rectangle([0, 200, w, h], fill=(150, 104, 70))                                           # desk
    for x in range(0, w, 40):
        d.line([(x, 200), (x + 30, h)], fill=(140, 96, 64), width=2)
    d.rectangle([190, 40, 380, 172], fill=(40, 44, 52), outline=(20, 22, 26), width=6)        # monitor
    d.rectangle([200, 50, 370, 162], fill=(28, 32, 40))
    f = font(13)
    for i, line in enumerate(['$ ls -l photo.jpg', '-rw-r--r--  8.1K', '$ exiftool photo.jpg', 'GPS Position: 51 deg', '$ _']):
        d.text((208, 58 + i * 19), line, fill=(134, 201, 160), font=f)
    d.rectangle([266, 172, 304, 200], fill=(60, 64, 72))                                       # stand
    d.rectangle([236, 196, 334, 206], fill=(60, 64, 72))
    d.polygon([(330, 60), (392, 56), (396, 112), (334, 116)], fill=(255, 236, 120))            # the sticky note
    fs = font(15)
    d.text((340, 66), 'wifi:', fill=(40, 40, 40), font=fs)
    d.text((340, 86), 'Tr0ub4dor', fill=(200, 30, 30), font=font(12))
    d.rectangle([400, 186, 446, 244], fill=(236, 112, 84), outline=(200, 90, 66), width=3)    # mug
    d.arc([434, 198, 464, 230], -90, 90, fill=(200, 90, 66), width=6)
    d.ellipse([400, 180, 446, 194], fill=(90, 56, 40))
    d.rectangle([40, 214, 92, 262], fill=(196, 120, 90))                                       # plant pot
    for k, (dx, dy) in enumerate([(-30, -60), (-10, -76), (10, -70), (26, -52), (-24, -36), (22, -30)]):
        d.ellipse([66 + dx - 12, 214 + dy - 22, 66 + dx + 12, 214 + dy + 22], fill=(70 + k * 8, 150 + k * 6, 90))
    d.rectangle([110, 236, 206, 252], fill=(240, 240, 236))                                    # keyboard
    return im


def jpeg_bytes(im, **kw):
    b = io.BytesIO()
    im.save(b, 'JPEG', **kw)
    return b.getvalue()


def strip_app0(j):
    """SOI + everything after the JFIF APP0 segment Pillow writes."""
    assert j[:4] == b'\xff\xd8\xff\xe0'
    n = struct.unpack('>H', j[4:6])[0]
    return j[4 + n:]


# ---------------------------------------------------------------- EXIF (a TIFF structure inside APP1), built by hand
TYPES = {'BYTE': (1, 1), 'ASCII': (2, 1), 'SHORT': (3, 2), 'LONG': (4, 4), 'RATIONAL': (5, 8), 'UNDEFINED': (7, 1)}


def pack_val(t, v):
    if t == 'ASCII':
        return v.encode() + b'\0'
    if t == 'BYTE':
        return bytes(v)
    if t == 'UNDEFINED':
        return v
    if t == 'SHORT':
        return b''.join(struct.pack('>H', x) for x in v)
    if t == 'LONG':
        return b''.join(struct.pack('>I', x) for x in v)
    if t == 'RATIONAL':
        return b''.join(struct.pack('>II', a, b) for a, b in v)


def count_of(t, v):
    return len(pack_val(t, v)) // TYPES[t][1]


def build_tiff(ifds, thumb):
    """ifds: {'ifd0': [...], 'exif': [...], 'gps': [...], 'ifd1': [...]} of (tag, type, value). Big-endian ('MM'), as an
    iPhone writes it. Pointers between IFDs are filled in here; values over 4 bytes go after each IFD."""
    order = ['ifd0', 'exif', 'gps', 'ifd1']
    # first pass: sizes
    def ifd_size(entries):
        extra = sum((len(pack_val(t, v)) + 1) & ~1 for _, t, v in entries if len(pack_val(t, v)) > 4)
        return 2 + 12 * len(entries) + 4 + extra
    # pointer tags get placeholder values, then real ones
    ifds['ifd0'] += [(0x8769, 'LONG', [0]), (0x8825, 'LONG', [0])]
    ifds['ifd1'] += [(0x0201, 'LONG', [0]), (0x0202, 'LONG', [len(thumb)])]
    for k in order:
        ifds[k].sort(key=lambda e: e[0])
    at, pos = 8, {}
    for k in order:
        pos[k] = at
        at += ifd_size(ifds[k])
    thumb_at = at
    def setv(k, tag, val):
        ifds[k] = [(t, ty, [val] if t == tag else v) for t, ty, v in ifds[k]]
    setv('ifd0', 0x8769, pos['exif'])
    setv('ifd0', 0x8825, pos['gps'])
    setv('ifd1', 0x0201, thumb_at)
    out = bytearray(b'MM\x00\x2a' + struct.pack('>I', 8))
    for k in order:
        entries = ifds[k]
        assert len(out) == pos[k]
        data_at = pos[k] + 2 + 12 * len(entries) + 4
        head, tail = bytearray(struct.pack('>H', len(entries))), bytearray()
        for tag, t, v in entries:
            raw = pack_val(t, v)
            head += struct.pack('>HHI', tag, TYPES[t][0], count_of(t, v))
            if len(raw) <= 4:
                head += raw.ljust(4, b'\0')
            else:
                head += struct.pack('>I', data_at + len(tail))
                tail += raw + (b'\0' if len(raw) & 1 else b'')
        nxt = pos['ifd1'] if k == 'ifd0' else 0       # IFD0 links to IFD1 (the thumbnail); the sub-IFDs end their chain
        head += struct.pack('>I', nxt)
        out += head + tail
    assert len(out) == thumb_at
    return bytes(out + thumb)


def dms(x):
    x = abs(x)
    d = int(x)
    m = int((x - d) * 60)
    s = round(((x - d) * 60 - m) * 60 * 100)
    return [(d, 1), (m, 1), (s, 100)]


def photo():
    full = scene()
    crop = full.crop((360, 150, 480, 270)).resize((160, 160), Image.LANCZOS)   # cropped to the mug: the note is gone
    main = jpeg_bytes(crop, quality=82, optimize=True)
    thumb = jpeg_bytes(full.resize((160, 107), Image.LANCZOS), quality=70)
    lat, lon = 51.47788, -0.00147                       # Greenwich Park, by the Royal Observatory: a public place
    ifds = {
        'ifd0': [(0x010f, 'ASCII', 'Codex'), (0x0110, 'ASCII', 'Lab Camera 1'), (0x0112, 'SHORT', [1]),
                 (0x011a, 'RATIONAL', [(72, 1)]), (0x011b, 'RATIONAL', [(72, 1)]), (0x0128, 'SHORT', [2]),
                 (0x0131, 'ASCII', 'Codex Photos 2.1'), (0x0132, 'ASCII', EXIF_WHEN)],
        'exif': [(0x829a, 'RATIONAL', [(1, 120)]), (0x829d, 'RATIONAL', [(18, 10)]), (0x8827, 'SHORT', [100]),
                 (0x9000, 'UNDEFINED', b'0232'), (0x9003, 'ASCII', EXIF_WHEN), (0x9011, 'ASCII', '+00:00'),
                 (0xa002, 'LONG', [160]), (0xa003, 'LONG', [160]),
                 (0xa431, 'ASCII', 'CX0042-7781'), (0xa434, 'ASCII', 'Lab Camera 1 back camera 4.2mm f/1.8')],
        'gps': [(0x0000, 'BYTE', [2, 3, 0, 0]), (0x0001, 'ASCII', 'N'), (0x0002, 'RATIONAL', dms(lat)),
                (0x0003, 'ASCII', 'W'), (0x0004, 'RATIONAL', dms(lon)), (0x0005, 'BYTE', [0]), (0x0006, 'RATIONAL', [(4630, 100)])],
        'ifd1': [(0x0103, 'SHORT', [6]), (0x011a, 'RATIONAL', [(72, 1)]), (0x011b, 'RATIONAL', [(72, 1)]), (0x0128, 'SHORT', [2])],
    }
    tiff = build_tiff(ifds, thumb)
    app1 = b'Exif\0\0' + tiff
    xmp = ('<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>\n'
           '<x:xmpmeta xmlns:x="adobe:ns:meta/">\n <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n'
           '  <rdf:Description rdf:about=""\n    xmlns:dc="http://purl.org/dc/elements/1.1/"\n'
           '    xmlns:xmp="http://ns.adobe.com/xap/1.0/"\n    xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/">\n'
           '   <dc:creator><rdf:Seq><rdf:li>A. Example</rdf:li></rdf:Seq></dc:creator>\n'
           '   <xmp:CreatorTool>Codex Photos 2.1</xmp:CreatorTool>\n'
           '   <xmp:Rating>4</xmp:Rating>\n'
           '   <photoshop:City>London</photoshop:City>\n'
           '  </rdf:Description>\n </rdf:RDF>\n</x:xmpmeta>\n<?xpacket end="r"?>').encode()
    app1x = b'http://ns.adobe.com/xap/1.0/\0' + xmp
    seg = lambda m, body: b'\xff' + bytes([m]) + struct.pack('>H', len(body) + 2) + body
    out = b'\xff\xd8' + seg(0xe1, app1) + seg(0xe1, app1x) + strip_app0(main)
    # check it with an independent reader
    im = Image.open(io.BytesIO(out))
    ex = im.getexif()
    assert ex[0x010f] == 'Codex' and ex.get_ifd(0x8825)[1] == 'N', ex
    return out, full


def progressive(full):
    im = full.resize((240, 160), Image.LANCZOS)
    p = jpeg_bytes(im, quality=80, progressive=True, optimize=True)
    b = jpeg_bytes(im, quality=80, optimize=True)
    return p, b


# ---------------------------------------------------------------- audio
def tone_samples(rate=8000, secs=0.25):
    n = int(rate * secs)
    out = []
    for i in range(n):
        t = i / rate
        env = min(1, i / 200) * min(1, (n - i) / 400)
        v = 0.55 * math.sin(2 * math.pi * 440 * t) + 0.3 * math.sin(2 * math.pi * 660 * t) + 0.12 * math.sin(2 * math.pi * 1320 * t)
        out.append(int(max(-1, min(1, v * env)) * 26000))
    return rate, out


def wav():
    rate, s = tone_samples()
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b''.join(struct.pack('<h', x) for x in s))
    data = b.getvalue()
    # add a LIST/INFO chunk (title and artist), the WAV way of carrying metadata
    def sub(t, v):
        v = v.encode() + b'\0'
        v += b'\0' * (len(v) & 1)
        return t + struct.pack('<I', len(v)) + v
    info = b'INFO' + sub(b'INAM', 'A major-ish chord') + sub(b'IART', 'Codex')
    lst = b'LIST' + struct.pack('<I', len(info)) + info
    body = data[12:36] + lst + data[36:]
    return b'RIFF' + struct.pack('<I', 4 + len(body)) + b'WAVE' + body


def ffmpeg(args, ext):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'out' + ext)
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'] + args + ['-fflags', '+bitexact', '-flags', '+bitexact', out], check=True, cwd=d)
        return open(out, 'rb').read()


def mp3():
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, 'in.wav')
        open(w, 'wb').write(wav())
        return ffmpeg(['-i', w, '-ac', '1', '-ar', '16000', '-c:a', 'libmp3lame', '-b:a', '24k',
                       '-metadata', 'title=A major-ish chord', '-metadata', 'artist=Codex', '-id3v2_version', '3', '-write_id3v1', '1'], '.mp3')


def mp4(full):
    with tempfile.TemporaryDirectory() as d:
        for k in range(8):                                   # eight frames: the sun moves across the window
            im = full.copy()
            dr = ImageDraw.Draw(im)
            dr.rectangle([30, 30, 162, 82], fill=(150, 196, 232))
            dr.line([(96, 24), (96, 87)], fill=(250, 250, 250), width=5)
            x = 34 + k * 14
            dr.ellipse([x, 36, x + 36, 72], fill=(255, 226, 120))
            im.crop((0, 0, 240, 160)).resize((96, 64), Image.LANCZOS).save(os.path.join(d, 'f%d.png' % k))
        return ffmpeg(['-framerate', '8', '-i', os.path.join(d, 'f%d.png'), '-c:v', 'libx264', '-preset', 'veryslow', '-crf', '30',
                       '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-metadata', 'title=Sunrise over the lab',
                       '-x264-params', 'no-info=1'], '.mp4')


def webp(full):
    b = io.BytesIO()
    full.crop((0, 0, 240, 160)).resize((96, 64), Image.LANCZOS).save(b, 'WEBP', quality=70, method=6)
    return b.getvalue()


# ---------------------------------------------------------------- archives and documents
def tar():
    files = [('notes/hello.txt', b'Hello from inside a tar archive.\n'), ('notes/todo.txt', b'1. read the header\n2. skip to the next 512\n')]
    b = io.BytesIO()
    old = tarfile.RECORDSIZE
    tarfile.RECORDSIZE = tarfile.BLOCKSIZE         # no padding to 10 KiB: the archive ends after its two zero blocks
    try:
        with tarfile.open(fileobj=b, mode='w', format=tarfile.USTAR_FORMAT) as t:
            for name, data in files:
                ti = tarfile.TarInfo(name)
                ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), 1773480413, 0o644, 501, 20, 'ada', 'staff'
                t.addfile(ti, io.BytesIO(data))
    finally:
        tarfile.RECORDSIZE = old
    return b.getvalue()


def docx():
    parts = [
        ('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
         '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
         '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'),
        ('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
         '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
         '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'),
        ('word/document.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
         '<w:body><w:p><w:r><w:rPr><w:b/></w:rPr><w:t>Quarterly report</w:t></w:r></w:p>'
         '<w:p><w:r><w:t xml:space="preserve">A .docx file is a ZIP of XML files. </w:t></w:r><w:r><w:rPr><w:i/></w:rPr><w:t>Rename it to .zip and look.</w:t></w:r></w:p></w:body></w:document>'),
        ('docProps/core.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
         'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
         '<dc:title>Quarterly report</dc:title><dc:creator>Ada Example</dc:creator><cp:lastModifiedBy>B. Example</cp:lastModifiedBy>'
         '<dcterms:created xsi:type="dcterms:W3CDTF">2026-03-14T09:26:53Z</dcterms:created></cp:coreProperties>'),
    ]
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, text in parts:
            zi = zipfile.ZipInfo(name, WHEN)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 0
            z.writestr(zi, text.encode(), compresslevel=9)
    return b.getvalue()


# ---------------------------------------------------------------- macOS
def bplist():
    job = {'Label': 'lab.api', 'ProgramArguments': ['/opt/homebrew/bin/python3', '/Users/learner/lab/api_server.py'],
           'RunAtLoad': True, 'KeepAlive': True, 'StandardOutPath': '/Users/learner/lab/api.log'}
    return plistlib.dumps(job, fmt=plistlib.FMT_BINARY, sort_keys=False)


def fat():
    """A universal ("fat") Mach-O with two slices. Slice 1 is corkami's 32-bit x86 program (data/corkami/mini/mini.macho);
    slice 2 is a 64-bit arm64 header with no load commands, enough to show what lipo lists but not a program."""
    x86 = open(os.path.join(ROOT, 'data', 'corkami', 'mini', 'mini.macho'), 'rb').read()
    arm = struct.pack('<IiiIIII I', 0xfeedfacf, 0x0100000c, 0, 2, 0, 0, 0x00200000, 0)
    align = 5                                              # 2^5; real files align slices to 4 KiB or 16 KiB pages
    off1 = 8 + 2 * 20
    off1 = (off1 + (1 << align) - 1) & ~((1 << align) - 1)
    off2 = (off1 + len(x86) + (1 << align) - 1) & ~((1 << align) - 1)
    head = struct.pack('>II', 0xcafebabe, 2) + struct.pack('>iiIII', 7, 3, off1, len(x86), align) + struct.pack('>iiIII', 0x0100000c, 0, off2, len(arm), align)
    out = head.ljust(off1, b'\0') + x86
    return out.ljust(off2, b'\0') + arm


def xar():
    """A xar archive, the container a macOS flat .pkg installer uses: header, zlib-compressed XML table of contents, heap."""
    data = b'Hello from inside a xar archive.\n'
    sha = hashlib.sha1(data).hexdigest()
    toc = ('<?xml version="1.0" encoding="UTF-8"?>\n<xar>\n <toc>\n  <checksum style="sha1">\n   <offset>0</offset>\n   <size>20</size>\n  </checksum>\n'
           '  <creation-time>2026-03-14T09:26:53</creation-time>\n  <file id="1">\n   <data>\n    <length>%d</length>\n    <offset>20</offset>\n'
           '    <size>%d</size>\n    <encoding style="application/octet-stream"/>\n    <extracted-checksum style="sha1">%s</extracted-checksum>\n'
           '    <archived-checksum style="sha1">%s</archived-checksum>\n   </data>\n   <mode>0644</mode>\n   <uid>501</uid>\n   <user>ada</user>\n'
           '   <gid>20</gid>\n   <group>staff</group>\n   <type>file</type>\n   <name>hello.txt</name>\n  </file>\n </toc>\n</xar>\n') % (len(data), len(data), sha, sha)
    z = zlib.compress(toc.encode(), 9)
    head = struct.pack('>IHHQQI', 0x78617221, 28, 1, len(z), len(toc), 1)
    return head + z + hashlib.sha1(z).digest() + data


def icns():
    def icon(n):
        im = Image.new('RGBA', (n * 4, n * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([2, 2, n * 4 - 3, n * 4 - 3], radius=n, fill=(34, 39, 46), outline=(134, 201, 160), width=max(2, n // 4))
        s = n * 4
        d.line([(s * .25, s * .32), (s * .45, s * .5), (s * .25, s * .68)], fill=(134, 201, 160), width=max(3, n // 3))
        d.line([(s * .5, s * .7), (s * .75, s * .7)], fill=(214, 182, 118), width=max(3, n // 3))
        im = im.resize((n, n), Image.LANCZOS)
        b = io.BytesIO()
        im.save(b, 'PNG', optimize=True)
        return b.getvalue()
    body = b''
    for t, n in ((b'icp4', 16), (b'icp5', 32)):
        p = icon(n)
        body += t + struct.pack('>I', 8 + len(p)) + p
    return b'icns' + struct.pack('>I', 8 + len(body)) + body


def deb():
    """A minimal 576-byte Debian binary package (.deb): Unix ar archive with debian-binary, control.tar.gz (odd size, pad byte at 353) and data.tar.gz."""
    mtime = 1773480413  # 2026-03-14 09:26:53 UTC, same as notes.tar
    control = (
        b'Package: hello-codex\n'
        b'Version: 1.0\n'
        b'Architecture: all\n'
        b'Maintainer: Codex Lab <lab@example.com>\n'
        b'Description: Minimal Debian package\n'
        b' Installs one text file.\n'
    )
    readme = b'Hello from inside a Debian package.\n'

    def targz(entries):
        raw = io.BytesIO()
        old = tarfile.RECORDSIZE
        tarfile.RECORDSIZE = tarfile.BLOCKSIZE
        try:
            with tarfile.open(fileobj=raw, mode='w', format=tarfile.USTAR_FORMAT) as t:
                for name, data, mode in entries:
                    ti = tarfile.TarInfo(name)
                    ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), mtime, mode, 0, 0, 'root', 'root'
                    t.addfile(ti, io.BytesIO(data))
        finally:
            tarfile.RECORDSIZE = old
        gz = io.BytesIO()
        with gzip.GzipFile(filename='', mode='wb', fileobj=gz, compresslevel=9, mtime=0) as g:
            g.write(raw.getvalue())
        return gz.getvalue()

    def member(name, data, mode=0o100644):
        hdr = (
            f'{name:<16}'
            + f'{mtime:<12}'
            + f'{"0":<6}'
            + f'{"0":<6}'
            + f'{mode:o}'.ljust(8)
            + f'{len(data):<10}'
            + '`\n'
        ).encode('ascii')
        assert len(hdr) == 60
        return hdr + data + (b'\n' if len(data) & 1 else b'')

    return (
        b'!<arch>\n'
        + member('debian-binary', b'2.0\n')
        + member('control.tar.gz', targz([('./control', control, 0o644)]))
        + member('data.tar.gz', targz([('./usr/share/doc/hello-codex/README.txt', readme, 0o644)]))
    )


def avif():
    im = scene().resize((48, 32), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format='AVIF', quality=50, speed=10)
    return buf.getvalue()


def sqlite_page():
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 't.sqlite')
        con = sqlite3.connect(p)
        con.execute('PRAGMA page_size=512')
        con.execute('PRAGMA journal_mode=DELETE')
        con.execute('CREATE TABLE items (name TEXT, qty INTEGER)')
        con.executemany('INSERT INTO items VALUES (?, ?)', [('bolt', 12), ('nut', 24), ('washer', 300)])
        con.commit()
        con.close()
        return open(p, 'rb').read()[512:1024]



# ---------- Format Explorer samples (J6a: posters#explorer) ----------

def crc8_flac(data: bytes) -> int:
    c = 0
    for byte in data:
        c ^= byte
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


def crc16_flac(data: bytes) -> int:
    c = 0
    for byte in data:
        c ^= byte << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x8005) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def make_flac() -> bytes:
    """Native FLAC: fLaC + STREAMINFO (not last) + VORBIS_COMMENT (last) + 1 CONSTANT frame (16 zero samples, 8 kHz mono 16-bit)."""
    block_size = 16
    sample_rate = 8000
    channels = 1
    bps = 16
    total_samples = block_size
    pcm_raw = b'\x00\x00' * block_size
    md5 = hashlib.md5(pcm_raw).digest()

    # Audio frame: sync 0xFFF8 (fixed blocksize), 0x68 (bs=16? use 0x00/0x60 code 6 + 8-bit bs-1? No: bs code 6 = 8-bit (bs-1) at end)
    # Byte 0-1: 0xFF 0xF8 (14-bit sync 0x3FFE, reserved 0, blocking 0 fixed)
    # Byte 2: bs_code=0x6 (get 8-bit bs-1), sr_code=0x4 (8000 Hz? check RFC 9639: 0x4=8000 Hz!)
    # Byte 3: ch_assign=0x0 (1 channel), bps_code=0x4 (16-bit), reserved=0 -> 0x08
    # Byte 4: UTF-8 frame number 0 -> 0x00
    # Byte 5: bs-1 = 15 -> 0x0F
    hdr_wo_crc = bytes([0xFF, 0xF8, 0x64, 0x08, 0x00, 0x0F])
    frame_hdr = hdr_wo_crc + bytes([crc8_flac(hdr_wo_crc)])
    # Subframe: 0x00 (zero pad 0, type 000000 CONSTANT, wasted_bits=0) + 16-bit sample 0x0000
    subframe = b'\x00\x00\x00'
    frame_wo_crc = frame_hdr + subframe
    frame = frame_wo_crc + struct.pack('>H', crc16_flac(frame_wo_crc))

    # STREAMINFO (34 bytes)
    # min/max block size (16b each), min/max frame size (24b each)
    min_fs = max_fs = len(frame)
    sr_ch_bps_tot = (
        (sample_rate << 44)
        | ((channels - 1) << 41)
        | ((bps - 1) << 36)
        | total_samples
    )
    streaminfo = struct.pack(
        '>HH', block_size, block_size
    ) + min_fs.to_bytes(3, 'big') + max_fs.to_bytes(3, 'big') + sr_ch_bps_tot.to_bytes(8, 'big') + md5
    assert len(streaminfo) == 34

    # VORBIS_COMMENT: vendor="codex", 1 comment "TITLE=Test tone"
    vendor = b'codex'
    comment = b'TITLE=Test tone'
    vc = (
        struct.pack('<I', len(vendor)) + vendor
        + struct.pack('<I', 1)
        + struct.pack('<I', len(comment)) + comment
    )

    out = b'fLaC'
    out += bytes([0x00]) + len(streaminfo).to_bytes(3, 'big') + streaminfo  # type 0, not last
    out += bytes([0x84]) + len(vc).to_bytes(3, 'big') + vc                  # type 4, last
    out += frame
    return out


def ogg_crc(data: bytes) -> int:
    c = 0
    for byte in data:
        c ^= byte << 24
        for _ in range(8):
            c = ((c << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if c & 0x80000000 else (c << 1) & 0xFFFFFFFF
    return c


def ogg_page(payload: bytes, header_type: int, granule: int, serial: int, seq_no: int) -> bytes:
    # Single packet lacing
    segs = []
    rem = len(payload)
    while rem >= 255:
        segs.append(255)
        rem -= 255
    segs.append(rem)
    seg_table = bytes(segs)
    hdr = struct.pack('<4sBBQIIIB', b'OggS', 0, header_type, granule, serial, seq_no, 0, len(seg_table)) + seg_table
    page = hdr + payload
    crc = ogg_crc(page)
    return page[:22] + struct.pack('<I', crc) + page[26:]


def make_ogg() -> bytes:
    """RFC 3533 Ogg stream with 3 pages wrapping an Ogg Opus header pair (OpusHead + OpusTags) and 1 silent packet."""
    serial = 0x20260314
    opus_head = struct.pack('<8sBBHIhB', b'OpusHead', 1, 1, 312, 48000, 0, 0)
    vendor = b'codex'
    comment = b'TITLE=Test'
    opus_tags = (
        b'OpusTags'
        + struct.pack('<I', len(vendor)) + vendor
        + struct.pack('<I', 1)
        + struct.pack('<I', len(comment)) + comment
    )
    # 1 minimal Opus packet (TOC byte 0xB8 = config 23, CELT WB 20 ms mono + 2 zero bytes)
    opus_pkt = b'\xB8\x00\x00'
    return (
        ogg_page(opus_head, 0x02, 0, serial, 0)       # bos
        + ogg_page(opus_tags, 0x00, 0, serial, 1)     # header
        + ogg_page(opus_pkt, 0x04, 960, serial, 2)    # eos (960 samples @ 48 kHz = 20 ms)
    )


def adts_frame(payload: bytes, mpeg2=False, profile=1, sr_idx=4, ch_cfg=1) -> bytes:
    """7-byte ADTS header (protection_absent=1, VBR 0x7FF, 1 RDB) + payload."""
    frame_len = 7 + len(payload)
    # 56 bits:
    # sync(12)=0xFFF, ID(1), layer(2)=0, prot_abs(1)=1
    # profile(2), sr_idx(4), priv(1)=0, ch_cfg(3)
    # orig(1)=0, home(1)=0, cpy_bit(1)=0, cpy_start(1)=0
    # frame_len(13), fullness(11)=0x7FF, num_rdb(2)=0
    bits = 0
    fields = [
        (0xFFF, 12),
        (1 if mpeg2 else 0, 1),
        (0, 2),
        (1, 1),
        (profile, 2),
        (sr_idx, 4),
        (0, 1),
        (ch_cfg, 3),
        (0, 1),
        (0, 1),
        (0, 1),
        (0, 1),
        (frame_len, 13),
        (0x7FF, 11),
        (0, 2),
    ]
    for val, w in fields:
        bits = (bits << w) | val
    return bits.to_bytes(7, 'big') + payload


def make_aac() -> bytes:
    """Two valid silent ADTS AAC-LC frames (44.1 kHz, mono, no CRC, VBR)."""
    # 6-byte silent AAC-LC mono raw_data_block (decoded cleanly by ffmpeg)
    f0 = adts_frame(bytes.fromhex('00C800802380'))
    f1 = adts_frame(bytes.fromhex('00C800802380'))
    return f0 + f1


def ebml_vint(n: int) -> bytes:
    """Minimal big-endian EBML VINT for element data size."""
    for width in range(1, 9):
        max_val = (1 << (7 * width)) - 2
        if n <= max_val:
            val = n | (1 << (7 * width))
            return val.to_bytes(width, 'big')
    raise ValueError(n)


def ebml_elem(eid: bytes, data: bytes) -> bytes:
    return eid + ebml_vint(len(data)) + data


def make_mkv() -> bytes:
    """Minimal RFC 9559 Matroska file: EBML Header + Segment (Info, Tracks, Cluster with 1 SimpleBlock)."""
    ebml_hdr = ebml_elem(
        b'\x1A\x45\xDF\xA3',
        ebml_elem(b'\x42\x86', b'\x01')          # EBMLVersion = 1
        + ebml_elem(b'\x42\xF7', b'\x01')        # EBMLReadVersion = 1
        + ebml_elem(b'\x42\xF2', b'\x04')        # EBMLMaxIDLength = 4
        + ebml_elem(b'\x42\xF3', b'\x08')        # EBMLMaxSizeLength = 8
        + ebml_elem(b'\x42\x82', b'matroska')    # DocType
        + ebml_elem(b'\x42\x87', b'\x04')        # DocTypeVersion = 4
        + ebml_elem(b'\x42\x85', b'\x02'),       # DocTypeReadVersion = 2
    )
    info = ebml_elem(
        b'\x15\x49\xA9\x66',
        ebml_elem(b'\x2A\xD7\xB1', struct.pack('>I', 1000000)[1:])  # TimestampScale = 1,000,000 ns (1 ms)
        + ebml_elem(b'\x4D\x80', b'codex')                          # MuxingApp
        + ebml_elem(b'\x57\x41', b'make_samples'),                  # WritingApp
    )
    audio = ebml_elem(
        b'\xE1',
        ebml_elem(b'\xB5', struct.pack('>f', 8000.0))  # SamplingFrequency = 8000 Hz
        + ebml_elem(b'\x9F', b'\x01')                  # Channels = 1
        + ebml_elem(b'\x62\x64', b'\x10'),             # BitDepth = 16
    )
    track = ebml_elem(
        b'\xAE',
        ebml_elem(b'\xD7', b'\x01')                     # TrackNumber = 1
        + ebml_elem(b'\x73\xC5', b'\x01')               # TrackUID = 1
        + ebml_elem(b'\x83', b'\x02')                   # TrackType = 2 (audio)
        + ebml_elem(b'\x86', b'A_PCM/INT/LIT')          # CodecID
        + audio,
    )
    tracks = ebml_elem(b'\x16\x54\xAE\x6B', track)
    # SimpleBlock: track 1 (0x81), relative ts 0 (0x0000), flags 0x80 (keyframe), 4 bytes PCM silence
    simple_block = ebml_elem(b'\xA3', b'\x81\x00\x00\x80\x00\x00\x00\x00')
    cluster = ebml_elem(
        b'\x1F\x43\xB6\x75',
        ebml_elem(b'\xE7', b'\x00')  # Timestamp = 0
        + simple_block,
    )
    segment = ebml_elem(b'\x18\x53\x80\x67', info + tracks + cluster)
    return ebml_hdr + segment


def make_xz() -> bytes:
    """Deterministic .xz file using Python stdlib lzma with CRC-64 check (same check default as xz CLI)."""
    return lzma.compress(b'hello from codex\n', format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=0)


def sz_num(n: int) -> bytes:
    """7z variable-length UINT64 encoding."""
    if n < 0x80:
        return bytes([n])
    for extra in range(1, 9):
        if extra < 8 and n < (1 << (7 * extra + (8 - extra))):
            first_mask = 0xFF & (0xFF << (8 - extra))
            low_bits = 8 - extra
            first = first_mask | (n >> (8 * extra))
            return bytes([first]) + (n & ((1 << (8 * extra)) - 1)).to_bytes(extra, 'little')
    return b'\xFF' + n.to_bytes(8, 'little')


def make_7z() -> bytes:
    """Minimal uncompressed 7z archive (Copy coder 0x00) holding note.txt = 'hello from codex\\n'."""
    payload = b'hello from codex\n'
    name_utf16 = 'note.txt\x00'.encode('utf-16-le')
    payload_crc = zlib.crc32(payload) & 0xFFFFFFFF

    # Uncompressed kHeader (0x01)
    # kMainStreamsInfo (0x04):
    #   kPackInfo (0x06): PackPos=0, NumPackStreams=1, kSize(0x09)=len(payload), kEnd(0x00)
    #   kUnPackInfo (0x07): kFolder(0x0B), NumFolders=1, External=0,
    #                       NumCoders=1, coder_flags=0x01 (idLen=1, simple), id=0x00 (Copy),
    #                       kCodersUnPackSize(0x0C)=len(payload), kEnd(0x00)
    #   kEnd(0x00)
    # kFilesInfo (0x05):
    #   NumFiles=1
    #   kName(0x11): size=1+len(name_utf16), external=0, name_utf16
    #   kCRC? optional; include kDigest(0x0A) in PackInfo or omit -> let's put CRC in kSubStreamsInfo kCRC(0x0A)
    #   kEnd(0x00)
    # kEnd(0x00)
    pack_info = b'\x06' + sz_num(0) + sz_num(1) + b'\x09' + sz_num(len(payload)) + b'\x00'
    folder = b'\x01' + b'\x01' + b'\x00'  # 1 coder, flags=0x01 (1-byte ID), ID=0x00 (Copy)
    unpack_info = (
        b'\x07'
        + b'\x0B' + sz_num(1) + b'\x00' + folder
        + b'\x0C' + sz_num(len(payload))
        + b'\x00'
    )
    substreams = (
        b'\x08'
        + b'\x0A' + b'\x01' + struct.pack('<I', payload_crc)  # AllAreDefined=1, CRC of 1 file
        + b'\x00'
    )
    streams_info = b'\x04' + pack_info + unpack_info + substreams + b'\x00'
    names_prop = b'\x11' + sz_num(1 + len(name_utf16)) + b'\x00' + name_utf16
    files_info = b'\x05' + sz_num(1) + names_prop + b'\x00'
    header = b'\x01' + streams_info + files_info + b'\x00'

    next_off = len(payload)
    next_size = len(header)
    next_crc = zlib.crc32(header) & 0xFFFFFFFF
    start_hdr = struct.pack('<QQI', next_off, next_size, next_crc)
    start_crc = zlib.crc32(start_hdr) & 0xFFFFFFFF
    sig_hdr = b"7z\xBC\xAF\x27\x1C" + bytes([0, 4]) + struct.pack('<I', start_crc) + start_hdr
    assert len(sig_hdr) == 32
    return sig_hdr + payload + header



def make_java_class() -> bytes:
    """Verified 164-byte Hello.class compiled from:
        class Hello { static int add(int a, int b) { return a + b; } }
    with: javac -g:none --release 21 Hello.java
    Embedded as base64 so regenerating samples does not require a JDK.
    """
    return base64.b64decode(
        'yv66vgAAAEEADAoAAgADBwAEDAAFAAYBABBqYXZhL2xhbmcvT2JqZWN0AQAGPGluaXQ+'
        'AQADKClWBwAIAQAFSGVsbG8BAARDb2RlAQADYWRkAQAFKElJKUkAIAAHAAIAAAAAAAIAAA'
        'AFAAYAAQAJAAAAEQABAAEAAAAFKrcAAbEAAAAAAAgACgALAAEACQAAABAAAgACAAAABBob'
        'YKwAAAAAAAA='
    )


def make_tiff() -> bytes:
    """Minimal 2-page little-endian TIFF 6.0 (2x2 RGB uncompressed per page, NextIFD chained)."""
    # Page 1: red/green/blue/white; Page 2: black/grey/grey/white
    p1_pixels = bytes([
        255, 0, 0,   0, 255, 0,
        0, 0, 255,   255, 255, 255,
    ])
    p2_pixels = bytes([
        0, 0, 0,     85, 85, 85,
        170, 170, 170, 255, 255, 255,
    ])
    bps = struct.pack('<HHH', 8, 8, 8)  # 6 bytes (>4, stored out of line)
    desc1 = b'Page 1\x00'
    desc2 = b'Page 2\x00'

    def ifd_entries(w, h, strip_off, strip_len, bps_off, desc_off, desc_len):
        # Must be sorted ascending by tag number!
        tags = [
            (256, 3, 1, struct.pack('<HH', w, 0)),           # ImageWidth SHORT
            (257, 3, 1, struct.pack('<HH', h, 0)),           # ImageLength SHORT
            (258, 3, 3, struct.pack('<I', bps_off)),         # BitsPerSample SHORT[3]
            (259, 3, 1, struct.pack('<HH', 1, 0)),           # Compression = 1 (uncompressed)
            (262, 3, 1, struct.pack('<HH', 2, 0)),           # PhotometricInterpretation = 2 (RGB)
            (270, 2, desc_len, struct.pack('<I', desc_off)), # ImageDescription ASCII
            (273, 4, 1, struct.pack('<I', strip_off)),       # StripOffsets LONG
            (277, 3, 1, struct.pack('<HH', 3, 0)),           # SamplesPerPixel = 3
            (278, 3, 1, struct.pack('<HH', h, 0)),           # RowsPerStrip = h
            (279, 4, 1, struct.pack('<I', strip_len)),       # StripByteCounts LONG
        ]
        out = struct.pack('<H', len(tags))
        for tag, typ, cnt, val in tags:
            out += struct.pack('<HHI4s', tag, typ, cnt, val)
        return out

    # Layout:
    # 0..8:   TIFF header (II, 42, ifd0_off=8)
    # 8..134: IFD0 (2 + 10*12 + 4 = 126 bytes)
    # 134..260: IFD1 (126 bytes)
    # 260..266: bps (6 bytes)
    # 266..273: desc1 (7 bytes)
    # 273..280: desc2 (7 bytes)
    # 280..292: p1_pixels (12 bytes)
    # 292..304: p2_pixels (12 bytes)
    ifd0_off = 8
    ifd_size = 2 + 10 * 12 + 4
    ifd1_off = ifd0_off + ifd_size
    bps_off = ifd1_off + ifd_size
    desc1_off = bps_off + len(bps)
    desc2_off = desc1_off + len(desc1)
    p1_off = desc2_off + len(desc2)
    p2_off = p1_off + len(p1_pixels)

    hdr = struct.pack('<2sHI', b'II', 42, ifd0_off)
    ifd0 = ifd_entries(2, 2, p1_off, len(p1_pixels), bps_off, desc1_off, len(desc1)) + struct.pack('<I', ifd1_off)
    ifd1 = ifd_entries(2, 2, p2_off, len(p2_pixels), bps_off, desc2_off, len(desc2)) + struct.pack('<I', 0)
    data = hdr + ifd0 + ifd1 + bps + desc1 + desc2 + p1_pixels + p2_pixels
    assert len(data) == p2_off + len(p2_pixels)
    return data



# ---------- J6b samples (Format Explorer, group 2) ----------

def float80_be(val: int) -> bytes:
    """Encode a positive integer (e.g. 8000) as 80-bit big-endian IEEE 754 extended float."""
    assert val > 0
    exp = val.bit_length() - 1
    mant = val << (63 - exp)
    return struct.pack('>HQ', 0x3FFF + exp, mant)


def make_aiff() -> bytes:
    """Minimal AIFF: FORM/AIFF + COMM (1 ch, 16 frames, 16-bit, 8000 Hz) + SSND (16 silent frames)."""
    num_ch = 1
    num_frames = 16
    bps = 16
    sample_rate = 8000
    comm_data = struct.pack('>hIh', num_ch, num_frames, bps) + float80_be(sample_rate)
    assert len(comm_data) == 18
    pcm = b'\x00\x00' * num_frames
    ssnd_data = struct.pack('>II', 0, 0) + pcm
    body = (
        b'AIFF'
        + b'COMM' + struct.pack('>I', len(comm_data)) + comm_data
        + b'SSND' + struct.pack('>I', len(ssnd_data)) + ssnd_data
    )
    return b'FORM' + struct.pack('>I', len(body)) + body


def make_caf() -> bytes:
    """Minimal CAF: caff v1 + desc (8000 Hz lpcm 16-bit mono BE) + data (editCount=0, 16 silent frames)."""
    hdr = struct.pack('>4sHH', b'caff', 1, 0)
    desc_data = struct.pack('>d4sIIIII', 8000.0, b'lpcm', 0, 2, 1, 1, 16)
    assert len(desc_data) == 32
    desc = struct.pack('>4sq', b'desc', len(desc_data)) + desc_data
    pcm = b'\x00\x00' * 16
    data_payload = struct.pack('>I', 0) + pcm
    data_chunk = struct.pack('>4sq', b'data', len(data_payload)) + data_payload
    return hdr + desc + data_chunk


def make_rf64() -> bytes:
    """Minimal RF64/WAVE: RF64 size=0xFFFFFFFF + ds64 + fmt (PCM 8 kHz mono 16-bit) + data size=0xFFFFFFFF."""
    sample_rate = 8000
    num_ch = 1
    bps = 16
    block_align = num_ch * (bps // 8)
    byte_rate = sample_rate * block_align
    num_frames = 16
    pcm = b'\x00\x00' * num_frames
    fmt_data = struct.pack('<HHIIHH', 1, num_ch, sample_rate, byte_rate, block_align, bps)
    riff_size = 4 + (8 + 28) + (8 + len(fmt_data)) + (8 + len(pcm))
    ds64_data = struct.pack('<QQQI', riff_size, len(pcm), num_frames, 0)
    return (
        b'RF64' + struct.pack('<I', 0xFFFFFFFF) + b'WAVE'
        + b'ds64' + struct.pack('<I', len(ds64_data)) + ds64_data
        + b'fmt ' + struct.pack('<I', len(fmt_data)) + fmt_data
        + b'data' + struct.pack('<I', 0xFFFFFFFF) + pcm
    )


def _iso_both16(v: int) -> bytes:
    return struct.pack('<H', v) + struct.pack('>H', v)


def _iso_both32(v: int) -> bytes:
    return struct.pack('<I', v) + struct.pack('>I', v)


def _iso_date17(y='2026', mo='01', d='01', h='00', mi='00', s='00', hs='00', tz=0) -> bytes:
    return f'{y}{mo}{d}{h}{mi}{s}{hs}'.encode('ascii') + struct.pack('b', tz)


def _iso_date7() -> bytes:
    return struct.pack('BBBBBBb', 2026 - 1900, 1, 1, 0, 0, 0, 0)


def _iso_dir_record(lba: int, length: int, flags: int, ident: bytes) -> bytes:
    pad = b'\x00' if len(ident) % 2 == 0 else b''
    rec_len = 33 + len(ident) + len(pad)
    return (
        struct.pack('<BB', rec_len, 0)
        + _iso_both32(lba)
        + _iso_both32(length)
        + _iso_date7()
        + struct.pack('<BBB', flags, 0, 0)
        + _iso_both16(1)
        + struct.pack('<B', len(ident))
        + ident
        + pad
    )


def make_iso_full() -> bytes:
    """Minimal real ISO 9660 image (22 sectors = 45,056 bytes) with L/M path tables and one file HI.TXT."""
    S = 2048
    total_sectors = 22
    file_data = b'hello from codex\n'
    l_path_table = struct.pack('<BBIHBB', 1, 0, 20, 1, 0, 0)
    m_path_table = struct.pack('>BBIHBB', 1, 0, 20, 1, 0, 0)
    assert len(l_path_table) == 10 and len(m_path_table) == 10

    root_rec = _iso_dir_record(20, S, 0x02, b'\x00')
    root_dir = (
        root_rec
        + _iso_dir_record(20, S, 0x02, b'\x01')
        + _iso_dir_record(21, len(file_data), 0x00, b'HI.TXT;1')
    )
    root_dir = root_dir.ljust(S, b'\x00')

    pvd = bytearray(S)
    pvd[0] = 1
    pvd[1:6] = b'CD001'
    pvd[6] = 1
    pvd[8:40] = b'CODEX'.ljust(32, b' ')
    pvd[40:72] = b'CODEX_DEMO'.ljust(32, b' ')
    pvd[80:88] = _iso_both32(total_sectors)
    pvd[120:124] = _iso_both16(1)
    pvd[124:128] = _iso_both16(1)
    pvd[128:132] = _iso_both16(S)
    pvd[132:140] = _iso_both32(len(l_path_table))
    pvd[140:144] = struct.pack('<I', 18)
    pvd[144:148] = struct.pack('<I', 0)
    pvd[148:152] = struct.pack('>I', 19)
    pvd[152:156] = struct.pack('>I', 0)
    pvd[156:190] = root_rec
    pvd[190:318] = b' '.ljust(128, b' ')
    pvd[318:446] = b'CODEX'.ljust(128, b' ')
    pvd[446:574] = b'make_samples'.ljust(128, b' ')
    pvd[574:702] = b' '.ljust(128, b' ')
    pvd[702:739] = b' '.ljust(37, b' ')
    pvd[739:776] = b' '.ljust(37, b' ')
    pvd[776:813] = b' '.ljust(37, b' ')
    pvd[813:830] = _iso_date17()
    pvd[830:847] = _iso_date17()
    pvd[847:864] = b'0' * 16 + b'\x00'
    pvd[864:881] = b'0' * 16 + b'\x00'
    pvd[881] = 1

    vdst = bytearray(S)
    vdst[0] = 255
    vdst[1:6] = b'CD001'
    vdst[6] = 1

    img = (
        b'\x00' * (16 * S)
        + bytes(pvd)
        + bytes(vdst)
        + l_path_table.ljust(S, b'\x00')
        + m_path_table.ljust(S, b'\x00')
        + root_dir
        + file_data.ljust(S, b'\x00')
    )
    assert len(img) == total_sectors * S
    return img


def make_iso_slice() -> bytes:
    """Slice of make_iso_full() from sector 16 (offset 32,768) through sector 21 (12,288 bytes)."""
    return make_iso_full()[16 * 2048:]


def _dcm_elem(group: int, elem: int, vr: bytes, val: bytes) -> bytes:
    """Explicit VR Little Endian DICOM data element (even-length padding)."""
    if vr in (b'UI',):
        if len(val) % 2:
            val += b'\x00'
    elif vr in (b'OB', b'OW', b'OF', b'OD', b'OL', b'OV', b'SQ', b'UC', b'UN', b'UR', b'UT'):
        if len(val) % 2:
            val += b'\x00'
        return struct.pack('<HH2sHI', group, elem, vr, 0, len(val)) + val
    else:
        if len(val) % 2:
            val += b' '
    return struct.pack('<HH2sH', group, elem, vr, len(val)) + val


def _dcm_uuid_uid(label: str) -> bytes:
    """Deterministic 2.25.<int> UUID-derived DICOM UID (PS3.5 B.2)."""
    u = uuid.uuid5(uuid.NAMESPACE_URL, f'codex-lms:j6b:dicom:{label}')
    return f'2.25.{u.int}'.encode('ascii')


def make_dicom() -> bytes:
    """Minimal DICOM PS3.10 file with invented patient EXAMPLE^ADA (CODEX-0001), 2.25. UIDs, and 4x4 8-bit greyscale pixels."""
    preamble = b'\x00' * 128 + b'DICM'
    sop_uid = _dcm_uuid_uid('sop-instance')
    study_uid = _dcm_uuid_uid('study-instance')
    series_uid = _dcm_uuid_uid('series-instance')
    impl_uid = _dcm_uuid_uid('impl-class')

    meta_body = (
        _dcm_elem(0x0002, 0x0001, b'OB', b'\x00\x01')
        + _dcm_elem(0x0002, 0x0002, b'UI', b'1.2.840.10008.5.1.4.1.1.7')
        + _dcm_elem(0x0002, 0x0003, b'UI', sop_uid)
        + _dcm_elem(0x0002, 0x0010, b'UI', b'1.2.840.10008.1.2.1')
        + _dcm_elem(0x0002, 0x0012, b'UI', impl_uid)
    )
    meta = _dcm_elem(0x0002, 0x0000, b'UL', struct.pack('<I', len(meta_body))) + meta_body

    pixels = bytes([i * 16 for i in range(16)])

    dataset = (
        _dcm_elem(0x0008, 0x0016, b'UI', b'1.2.840.10008.5.1.4.1.1.7')
        + _dcm_elem(0x0008, 0x0018, b'UI', sop_uid)
        + _dcm_elem(0x0008, 0x0020, b'DA', b'20260101')
        + _dcm_elem(0x0008, 0x0060, b'CS', b'OT')
        + _dcm_elem(0x0010, 0x0010, b'PN', b'EXAMPLE^ADA')
        + _dcm_elem(0x0010, 0x0020, b'LO', b'CODEX-0001')
        + _dcm_elem(0x0020, 0x000D, b'UI', study_uid)
        + _dcm_elem(0x0020, 0x000E, b'UI', series_uid)
        + _dcm_elem(0x0028, 0x0002, b'US', struct.pack('<H', 1))
        + _dcm_elem(0x0028, 0x0004, b'CS', b'MONOCHROME2')
        + _dcm_elem(0x0028, 0x0010, b'US', struct.pack('<H', 4))
        + _dcm_elem(0x0028, 0x0011, b'US', struct.pack('<H', 4))
        + _dcm_elem(0x0028, 0x0100, b'US', struct.pack('<H', 8))
        + _dcm_elem(0x0028, 0x0101, b'US', struct.pack('<H', 8))
        + _dcm_elem(0x0028, 0x0102, b'US', struct.pack('<H', 7))
        + _dcm_elem(0x0028, 0x0103, b'US', struct.pack('<H', 0))
        + _dcm_elem(0x7FE0, 0x0010, b'OB', pixels)
    )
    return preamble + meta + dataset


def main():
    p, full = photo()
    put('photo.jpg', p)
    prog, base = progressive(full)
    put('desk-progressive.jpg', prog)
    put('desk-baseline.jpg', base)
    put('chord.wav', wav())
    put('chord.mp3', mp3())
    put('sunrise.mp4', mp4(full))
    put('desk.webp', webp(full))
    put('desk.avif', avif())
    put('notes.tar', tar())
    put('report.docx', docx())
    put('lab.api.plist', bplist())
    put('universal', fat())
    put('hello.xar', xar())
    put('app.icns', icns())
    put('hello.deb', deb())
    put('table-page.sqlite', sqlite_page())
    put('tone.flac', make_flac())
    put('tone.ogg', make_ogg())
    put('tone.aac', make_aac())
    put('clip.mkv', make_mkv())
    put('note.txt.xz', make_xz())
    put('note.7z', make_7z())
    put('Hello.class', make_java_class())
    put('pages.tiff', make_tiff())
    put('tone.aiff', make_aiff())
    put('tone.caf', make_caf())
    put('tone.rf64', make_rf64())
    put('disc.iso.slice', make_iso_slice())
    put('synth.dcm', make_dicom())


if __name__ == '__main__':
    main()
