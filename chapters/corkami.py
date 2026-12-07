"""Sample data for the File Formats and Hash Collisions chapters (and the AES-GCM section of Symmetric Encryption).

The files are in data/corkami/ (see NOTICE.md there for where each comes from). Chapters embed them as base64 in widget
arguments, so the page stays one self-contained file that makes no network request.
Not a chapter module itself: tools/chapters.py only loads chapters/ch_*.py.
"""
import base64, codecs, os, struct, zlib

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'corkami')


def raw(path):
    with open(os.path.join(HERE, path), 'rb') as f:
        return f.read()


def b64(data):
    return base64.b64encode(data if isinstance(data, bytes) else raw(data)).decode('ascii')


# ---------- the smallest valid files (corkami/pocs mini) ----------
MINI = [('png', 'mini/png.png'), ('gif', 'mini/gif89.gif'), ('jpg', 'mini/jpg.jpg'), ('bmp', 'mini/bmp.bmp'), ('zip', 'mini/zip.zip'),
        ('gz', 'mini/gzip.gz'), ('pdf', 'mini/pdf.pdf'), ('elf', 'mini/mini.elf'), ('macho', 'mini/mini.macho'), ('pe', 'mini/mini.exe'),
        ('wasm', 'mini/wasm.wasm'), ('pcap', 'mini/pcap.pcap')]


def samples(*ids):
    return [{'id': i, 'b64': b64(p)} for i, p in MINI if not ids or i in ids]


# ---------- collision pairs ----------
def pair(a, b):
    """(bytes of file 1, list of [offset, byte in file 2]) for two files of the same length."""
    x, y = raw(a), raw(b)
    assert len(x) == len(y)
    return x, [[i, y[i]] for i in range(len(x)) if x[i] != y[i]]


def trace(id, label, hash, a, b, note):
    return {'id': id, 'label': label, 'hash': hash, 'a': b64(a), 'b': b64(b), 'note': note}


def gcm():
    v = dict(line.split(': ', 1) for line in raw('gcm/zip-zip.txt').decode().splitlines() if ': ' in line)
    return {'key1': v['key1'], 'key2': v['key2'], 'adata': v['adata'], 'nonce': v['nonce'], 'ct': v['ciphertext'], 'tag': v['tag']}


# ---------- a PNG + PDF + ZIP polyglot, built here so every offset is known ----------
def _chunk(t, data):
    return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data))


def _picture():
    # 24 x 16 pixels: a dark tile with "PNG" in the book's green, two pixels per letter stroke
    g = ['........................',
         '........................',
         '.###...#...#...###......',
         '.#..#..##..#..#.........',
         '.#..#..#.#.#..#.........',
         '.###...#..##..#.##......',
         '.#.....#...#..#..#......',
         '.#.....#...#...###......',
         '........................',
         '........................',
         '..ooooooooooooooooooo...',
         '..o.................o...',
         '..o..pdf..+..zip....o...',
         '..ooooooooooooooooooo...',
         '........................',
         '........................']
    col = {'.': (34, 39, 46), '#': (134, 201, 160), 'o': (130, 182, 220), 'p': (214, 182, 118), 'd': (214, 182, 118), 'f': (214, 182, 118),
           '+': (170, 155, 224), 'z': (213, 150, 176), 'i': (213, 150, 176)}
    rows = b''.join(b'\x00' + bytes(v for c in row for v in col.get(c, col['.'])) for row in g)
    return 24, 16, zlib.compress(rows, 9)


def polyglot():
    w, h, idat = _picture()
    head = b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    base = len(head) + 8   # the PDF starts inside the next chunk's data, after its length and type
    objs = [b'<< /Type /Catalog /Pages 2 0 R >>',
            b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 120] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',
            None,
            b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    content = b'0.13 0.15 0.18 rg 0 0 240 120 re f 0.84 0.71 0.46 rg 12 12 216 96 re f 0.13 0.15 0.18 rg BT /F1 22 Tf 30 66 Td (I am a PDF too) Tj ET BT /F1 12 Tf 30 36 Td (and a PNG, and a ZIP) Tj ET'
    objs[3] = b'<< /Length %d >>\nstream\n' % len(content) + content + b'\nendstream'
    pdf, offs = b'%PDF-1.4\n', []
    for i, o in enumerate(objs):
        offs.append(base + len(pdf))
        pdf += b'%d 0 obj\n' % (i + 1) + o + b'\nendobj\n'
    png = head + _chunk(b'pdFs', pdf) + _chunk(b'IDAT', idat) + _chunk(b'IEND', b'')
    # the ZIP: one stored file after IEND, then the central directory; the end record's comment carries the PDF's xref and trailer
    name, body = b'hello.txt', b'Hello from the ZIP part of a PNG that is also a PDF.\n'
    crc, lfh_at = zlib.crc32(body), len(png)
    lfh = struct.pack('<IHHHHHIIIHH', 0x04034b50, 10, 0, 0, 0, 0, crc, len(body), len(body), len(name), 0) + name + body
    cd_at = lfh_at + len(lfh)
    cd = struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, 10, 0, 0, 0, 0, crc, len(body), len(body), len(name), 0, 0, 0, 0, 0, lfh_at) + name
    xref_at = cd_at + len(cd) + 22
    tail = (b'\nxref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % o for o in offs)
            + b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xref_at + 1))
    eocd = struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, 1, 1, len(cd), cd_at, len(tail))
    out = png + lfh + cd + eocd + tail
    assert out.index(b'%PDF-') < 1024 and out[xref_at + 1:xref_at + 5] == b'xref'
    return out


# ---------- character sets ----------
C0 = 'NUL SOH STX ETX EOT ENQ ACK BEL BS HT LF VT FF CR SO SI DLE DC1 DC2 DC3 DC4 NAK SYN ETB CAN EM SUB ESC FS GS RS US'.split()
C1 = 'PAD HOP BPH NBH IND NEL SSA ESA HTS HTJ VTS PLD PLU RI SS2 SS3 DCS PU1 PU2 STS CCH MW SPA EPA SOS SGCI SCI CSI ST OSC PM APC'.split()
CTL = {'NUL': 'null: "nothing here", and the end of a string in C', 'BEL': 'bell: made a teletype ring (printf "\\a" still beeps)', 'BS': 'backspace',
       'HT': 'horizontal tab (\\t)', 'LF': 'line feed (\\n): the end of a line on Unix and macOS', 'VT': 'vertical tab', 'FF': 'form feed: start a new page',
       'CR': 'carriage return (\\r): Windows ends lines with CR LF', 'ESC': 'escape: starts the colour and cursor sequences terminals use',
       'DEL': 'delete: all seven holes punched, to rub out a character on paper tape', 'EOT': 'end of transmission (Ctrl-D)', 'ETX': 'end of text (Ctrl-C)',
       'SUB': 'substitute (Ctrl-Z): the end of a text file on MS-DOS', 'NEL': 'next line: EBCDIC\'s own newline', 'CSI': 'control sequence introducer, the one-byte form of ESC ['}
CP437_LOW = ' ☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼'


def _ctlname(cp):
    if cp < 32:
        return C0[cp]
    if cp == 127:
        return 'DEL'
    if 0x80 <= cp < 0xa0:
        return C1[cp - 0x80]
    return None


def _table(codec):
    m = []
    for n in range(256):
        try:
            c = bytes([n]).decode(codec)
        except UnicodeDecodeError:
            m.append('')
            continue
        m.append(_ctlname(ord(c)) or c)
    return m


def charsets():
    ctl = {k: CTL.get(k, 'a control character: it does something rather than show something') for k in C0 + C1 + ['DEL']}
    ascii_ = [_ctlname(n) or chr(n) if n < 128 else '' for n in range(256)]
    cp437 = _table('cp437')
    cp437[0] = 'NUL'                                # the glyph table starts at 1; 0 shows as a blank
    for n in range(1, 32):
        cp437[n] = CP437_LOW[n]
    cp437[127] = '⌂'
    T = {
        'ascii': {'name': 'ASCII', 'map': ascii_, 'ctl': ctl,
                  'about': '**ASCII** (1963) uses 7 bits: 0 to 31 and 127 are *control* characters, 32 to 126 are printable. Bytes 128 to 255 are not ASCII at all, which is why every country invented its own upper half.'},
        'cp437': {'name': 'IBM PC (code page 437)', 'map': cp437, 'ctl': ctl,
                  'about': 'The original IBM PC (1981) drew a picture for *every* byte, controls included: smileys, card suits, arrows, and box-drawing pieces that DOS programs used for windows and menus. Still the character set of the BIOS, of many ZIP file names and of the classic Unicode box characters.'},
        'latin1': {'name': 'Latin-1 (ISO 8859-1)', 'map': _table('latin_1'), 'ctl': ctl,
                   'about': '**ISO 8859-1** (1987) fills 160 to 255 with the letters of Western European languages. 128 to 159 are a second set of controls nobody uses. Its 256 values are also the first 256 code points of Unicode.'},
        'cp1252': {'name': 'Windows-1252', 'map': _table('cp1252'), 'ctl': ctl,
                   'about': 'Microsoft replaced Latin-1\'s unused controls with printable characters: curly quotes, the euro sign, the dash. A web page labelled "ISO-8859-1" is read as Windows-1252 by every browser, because so many were really that. Five bytes stay undefined.'},
        'macroman': {'name': 'Mac OS Roman', 'map': _table('mac_roman'), 'ctl': ctl,
                     'about': 'The classic Mac (1984) put the same accented letters at *different* byte values, plus typographic symbols and an Apple logo (byte `0xF0`, a private character). A file moved between a Mac and a PC without conversion arrived garbled.'},
        'ebcdic': {'name': 'EBCDIC (code page 037)', 'map': _table('cp037'), 'ctl': ctl,
                   'about': '**EBCDIC** (1963) is IBM\'s mainframe code, still used by banks and airlines. Nothing lines up with ASCII: `A` is `0xC1`, digits are `0xF0` to `0xF9`, and the letters are not even contiguous (there are gaps after `I` and `R`, a legacy of punched cards).'},
    }
    return {'tables': T, 'order': ['ascii', 'cp437', 'latin1', 'cp1252', 'macroman', 'ebcdic'], 'pick': 'cp437'}
