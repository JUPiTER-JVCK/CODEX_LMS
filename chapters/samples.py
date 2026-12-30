"""The book's own sample files (data/samples/, made by tools/make_samples.py), for the File Formats, macOS tools and OSINT
chapters, and three packets built byte by byte for the header labs of the networking chapters.

Like chapters/corkami.py, chapters embed these as base64 in widget arguments, so the page makes no network request.
Not a chapter module itself: tools/chapters.py only loads chapters/ch_*.py.
"""
import base64, os, struct

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'samples')

# id: (file, parser, chip label)
FILES = {
    'photo': ('photo.jpg', 'jpg', 'photo.jpg'),
    'wav': ('chord.wav', 'wav', 'WAV'), 'mp3': ('chord.mp3', 'mp3', 'MP3'), 'mp4': ('sunrise.mp4', 'mp4', 'MP4'),
    'webp': ('desk.webp', 'webp', 'WebP'), 'tar': ('notes.tar', 'tar', 'tar'), 'docx': ('report.docx', 'docx', '.docx'),
    'bplist': ('lab.api.plist', 'bplist', 'binary plist'), 'fat': ('universal', 'fat', 'universal binary'),
    'xar': ('hello.xar', 'xar', 'xar (.pkg)'), 'icns': ('app.icns', 'icns', '.icns'),
    'deb': ('hello.deb', 'deb', 'DEB (.deb)'),
    'avif': ('desk.avif', 'avif', 'AVIF (.avif)'),
    'sqlite': ('table-page.sqlite', 'sqlite', 'SQLite page (0x0d)'),
    'flac': ('tone.flac', 'flac', 'FLAC (.flac)'),
    'ogg': ('tone.ogg', 'ogg', 'Ogg (.ogg)'),
    'aac': ('tone.aac', 'aac', 'AAC (.aac)'),
    'mkv': ('clip.mkv', 'mkv', 'Matroska (.mkv)'),
    'xz': ('note.txt.xz', 'xz', 'XZ (.xz)'),
    'sevenzip': ('note.7z', 'sevenzip', '7-Zip (.7z)'),
    'class': ('Hello.class', 'class', 'Java class (.class)'),
    'tiff': ('pages.tiff', 'tiff', 'TIFF (.tiff)'),
    'aiff': ('tone.aiff', 'aiff', 'AIFF (.aiff)'),
    'caf': ('tone.caf', 'caf', 'CAF (.caf)'),
    'rf64': ('tone.rf64', 'rf64', 'RF64 (.rf64)'),
    'iso': ('disc.iso.slice', 'iso', 'ISO 9660 (.iso slice)'),
    'dicom': ('synth.dcm', 'dicom', 'DICOM (.dcm)'),
}


def raw(name):
    with open(os.path.join(HERE, name), 'rb') as f:
        return f.read()


def b64(data):
    return base64.b64encode(data if isinstance(data, bytes) else raw(data)).decode('ascii')


def samples(*ids):
    return [{'id': i, 'kind': FILES[i][1], 'label': FILES[i][2], 'b64': b64(FILES[i][0])} for i in ids]


def jpegs():
    return {'photo': b64('photo.jpg'), 'prog': b64('desk-progressive.jpg'), 'base': b64('desk-baseline.jpg')}


# ---------- packets for the header labs ----------
def _csum(b):
    if len(b) & 1:
        b += b'\0'
    s = sum(struct.unpack('>%dH' % (len(b) // 2), b))
    while s >> 16:
        s = (s & 0xffff) + (s >> 16)
    return ~s & 0xffff


def _ip(src, dst, proto, payload, ident, ttl=64, df=True):
    h = struct.pack('>BBHHHBBH4s4s', 0x45, 0, 20 + len(payload), ident, 0x4000 if df else 0, ttl, proto, 0,
                    bytes(map(int, src.split('.'))), bytes(map(int, dst.split('.'))))
    return h[:10] + struct.pack('>H', _csum(h)) + h[12:] + payload


def _pseudo(src, dst, proto, seg):
    return bytes(map(int, src.split('.'))) + bytes(map(int, dst.split('.'))) + struct.pack('>BBH', 0, proto, len(seg))


ETH = bytes.fromhex('5254 0012 3502'.replace(' ', '')) + bytes.fromhex('a483e7123456') + b'\x08\x00'
ME, WEB, DNS = '192.168.1.23', '93.184.216.34', '192.168.1.1'


def packets():
    # a TCP SYN to port 443, with the options macOS sends: MSS, NOP, window scale, NOPs, timestamps, SACK permitted, EOL
    opts = bytes.fromhex('020405b4' '01' '030306' '0101' '080a1f3c2a5d00000000' '0402' '0000')
    tcp = struct.pack('>HHIIBBHHH', 52814, 443, 0x8c1f5e2a, 0, (20 + len(opts)) // 4 << 4, 0x02, 65535, 0, 0) + opts
    tcp = tcp[:16] + struct.pack('>H', _csum(_pseudo(ME, WEB, 6, tcp) + tcp)) + tcp[18:]
    # a DNS query for example.com, type A, recursion desired
    q = struct.pack('>HHHHHH', 0x3b1d, 0x0100, 1, 0, 0, 0) + b'\x07example\x03com\x00' + struct.pack('>HH', 1, 1)
    udp = struct.pack('>HHHH', 51234, 53, 8 + len(q), 0) + q
    udp = udp[:6] + struct.pack('>H', _csum(_pseudo(ME, DNS, 17, udp) + udp)) + udp[8:]
    # a ping: ICMP echo request, with macOS's 56 bytes of payload (a timestamp, then counting bytes)
    data = struct.pack('>II', 1773480413, 512000) + bytes(range(8, 56))
    icmp = struct.pack('>BBHHH', 8, 0, 0, 0x4d2, 0) + data
    icmp = icmp[:2] + struct.pack('>H', _csum(icmp)) + icmp[4:]
    out = [
        {'id': 'syn', 'label': 'TCP SYN to port 443', 'hex': (ETH + _ip(ME, WEB, 6, tcp, 0x1c46)).hex()},
        {'id': 'dns', 'label': 'DNS query (UDP)', 'hex': (ETH + _ip(ME, DNS, 17, udp, 0x7a10)).hex()},
        {'id': 'ping', 'label': 'ping (ICMP echo)', 'hex': (ETH + _ip(ME, WEB, 1, icmp, 0x5e21, df=False)).hex()},
    ]
    for p in out:      # every checksum in every packet must verify, as a receiver would check it
        b = bytes.fromhex(p['hex'])[14:]
        assert _csum(b[:20]) == 0
        seg, proto = b[20:], b[9]
        assert (_csum(seg) if proto == 1 else _csum(_pseudo(ME, '.'.join(map(str, b[16:20])), proto, seg) + seg)) == 0
    return out
