#!/usr/bin/env python3
"""Make the book's own sample files in data/samples/ (everything there is drawn or written by this script).

The File Formats chapter, the macOS tools chapter and the OSINT chapter take them apart byte by byte. They are made once
and committed, so building the book needs neither Pillow nor ffmpeg. Run this again only to change them:

    python3 tools/make_samples.py          (needs Pillow; ffmpeg with libmp3lame and libx264 for the MP3 and MP4)

Every value that could vary between runs (times, names, ids) is fixed, so the output only changes when this script does,
except for the MP3 and MP4, whose encoders may differ slightly between ffmpeg versions.
"""
import gzip, hashlib, io, os, plistlib, sqlite3, struct, subprocess, sys, tarfile, tempfile, wave, zipfile, zlib, math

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


if __name__ == '__main__':
    main()
