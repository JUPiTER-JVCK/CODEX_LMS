"""Helpers for the wireless chapters: embed a lab capture (labs/wireless, built by tools/wireless_caps.py) and quote exact bytes from it.

Every hex string, offset and field value a chapter prints comes from the capture itself through these helpers, so the text cannot drift from the file.
"""
import base64, json, os, struct, textwrap
from lib import WIDGET, TERM

LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'labs', 'wireless')
_man = None


def manifest():
    global _man
    if _man is None:
        _man = {c['id']: c for c in json.load(open(os.path.join(LAB, 'manifest.json')))}
    return _man


def pcap_bytes(cid):
    return open(os.path.join(LAB, cid + '.pcap'), 'rb').read()


def frames(cid):
    u = pcap_bytes(cid); o = 24; out = []
    while o + 16 <= len(u):
        n = struct.unpack_from('<I', u, o + 8)[0]; out.append(u[o + 16:o + 16 + n]); o += 16 + n
    return out


def frame(cid, n):
    """Packet n (1-based) of capture cid, as bytes."""
    return frames(cid)[n - 1]


def field(cid, n, label_start):
    """(offset, bytes) of the first field in packet n whose label starts with label_start."""
    p = manifest()[cid]['packets'][n - 1]
    for L in p['layers']:
        for f in L['fields']:
            if f['label'].startswith(label_start):
                return f['off'], frame(cid, n)[f['off']:f['off'] + f['len']]
    raise KeyError((cid, n, label_start))


def hexs(b, sep=' '):
    return sep.join('%02x' % x for x in b)


def dump(cid, n, start=0, length=None, per=16):
    """An xxd-style dump of packet n, like the one Wireshark's bytes pane and `xxd` show."""
    b = frame(cid, n); b = b[start:start + length] if length else b[start:]
    out = []
    for i in range(0, len(b), per):
        chunk = b[i:i + per]
        hx = ' '.join('%02x' % x for x in chunk[:8]) + '  ' + ' '.join('%02x' % x for x in chunk[8:])
        out.append('%04x  %-48s  %s' % (start + i, hx.rstrip().ljust(48), ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk)))
    return '\n'.join(out)


def WCAP(cid, questions=()):
    """The capture workbench widget for capture cid. questions: [{'q':..., 'ok':[...], 'hint':..., 'contains':bool}]."""
    m = manifest()[cid]
    pk = []
    for p in m['packets']:
        pk.append({'t': p['t'], 'label': p['label'], 'summary': p['summary'], 'len': p['len'],
                   'layers': [[L['name'], L['title'], L['off'], L['len'],
                               [[f['off'], f['len'], f['label'], f.get('ws', ''), f.get('enc', 0)] for f in L['fields']]] for L in p['layers']]})
    return WIDGET('wcap', id=cid, title=m['title'], desc=m['desc'], linktype=m['linktype'],
                  pcap=base64.b64encode(pcap_bytes(cid)).decode(), packets=pk, questions=list(questions))


def DUMP(cid, n, start, length, notes):
    """A terminal block: an xxd-style dump of part of packet n, then notes explaining the bytes.
    A notes line is 'hex bytes, two or more spaces, explanation'; the explanations are lined up in a column. An indented line continues the one above."""
    import re
    lines = textwrap.dedent(notes).strip('\n').split('\n')
    rows = [re.match(r'^((?:[0-9a-f]{2} )*[0-9a-f]{2})\s{2,}(.*)$', l) for l in lines]
    w = max([len(m.group(1)) for m in rows if m] or [0]) + 2
    out = []
    for l, m in zip(lines, rows):
        out.append(m.group(1).ljust(w) + m.group(2) if m else (' ' * w + l.strip() if l.startswith(' ') else l))
    return TERM(dump(cid, n, start, length) + '\n\n' + '\n'.join(out), sample=False)
