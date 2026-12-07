#!/usr/bin/env python3
"""Place the file-format and packet-header material inside chapters that live in data/book.json.

  networks  an RFC-style IPv4 header figure and the hdrgrid lab, in "The Internet layer"
  capture   the hdrgrid lab on the TCP layer, after "Raw bytes: what -X shows"
  system    a new section, "What macOS files are made of": binary plists, universal binaries, xar (.pkg) and .icns,
            byte by byte with the fmtanat lab, the tools that read them, and the metadata macOS keeps outside a file

Each insertion is a run of ordinary blocks (h, p, code, table, widget) placed after an anchor found the same way as in
tools/add_labs.py. Running it twice changes nothing; it fails loudly when an anchor is missing, and it verifies that
removing the new blocks gives back exactly the original chapter. Widget data comes from chapters/samples.py, so if a
sample file changes, the widget is refreshed in place.

usage: python3 tools/add_formats.py            (writes data/book.json)
       python3 tools/add_formats.py --check    (exit 1 if anything would change)
"""
import copy, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data/book.json')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
from add_labs import locate  # noqa: E402
import samples  # noqa: E402


def ipv4_figure():
    """The IPv4 header as RFC 791 draws it: 32 bits to a row, two characters per bit, computed so every border lines up."""
    rows = [[('version', 4, ''), ('IHL', 4, ''), ('DSCP', 6, ''), ('ECN', 2, ''), ('total length', 16, '')],
            [('identification', 16, ''), ('flags', 3, ''), ('fragment offset', 13, '')],
            [('TTL', 8, 'y'), ('protocol', 8, 'c'), ('header checksum', 16, 'r')],
            [('source address', 32, 'g')],
            [('destination address', 32, 'g')],
            [('options (only when IHL > 5)', 32, 'd')]]
    L = '      '
    def cuts(row):
        out, p = set(), 0
        for _, n, _ in row:
            out.add(p)
            p += n
        return out | {32}
    def rule(above, below, left, mid_both, mid_up, mid_down, right):
        s = ''
        for b in range(33):
            up, dn = b in above, b in below
            if b == 0:
                s += left
            elif b == 32:
                s += right
            else:
                s += mid_both if up and dn else mid_up if up else mid_down if dn else '─'
            if b < 32:
                s += '─'
        return L + s
    def cells(row):
        s = '│'
        for name, n, col in row:
            w = 2 * n - 1
            pad = w - len(name)
            text = ' ' * (pad // 2) + name + ' ' * (pad - pad // 2)
            if col:
                lead = len(text) - len(text.lstrip())
                text = text[:lead] + '⟪%s:%s⟫' % (col, name) + text[lead + len(name):]
            s += text + '│'
        return L + s
    tens = L + ' ' + ''.join((str(i // 10) if i % 10 == 0 else ' ') + ' ' for i in range(32)).rstrip()
    ones = L + ' ' + ' '.join(str(i % 10) for i in range(32))
    out = [tens, ones]
    prev = set()
    for i, row in enumerate(rows):
        c = cuts(row)
        out.append(rule(prev, c, '┌' if i == 0 else '├', '┼', '┴', '┬', '┐' if i == 0 else '┤'))
        out.append(cells(row))
        prev = c
    out.append(rule(prev, set(), '└', '┴', '┴', '┬', '┘'))
    out += ['',
            L + 'one row = 32 bits = 4 bytes; five rows = the usual 20-byte header. Bit 0 is the most significant',
            L + 'bit of the first byte, and every number is big-endian ("network byte order").',
            L + 'flags: 0, DF (don\'t fragment), MF (more fragments).   protocol: 1 ICMP, 6 TCP, 17 UDP']
    return '\n'.join(out)


def P(text):
    return {'t': 'p', 'text': text}


def H(level, text, hid):
    return {'t': 'h', 'level': level, 'text': text, 'id': hid}


def W(name, **args):
    return {'t': 'widget', 'name': name, 'args': args}


def code(lang, text):
    return {'t': 'code', 'lang': lang, 'attrs': {}, 'code': text}


def table(head, rows, title=None):
    t = {'t': 'table', 'head': head, 'rows': rows}
    if title:
        t['title'] = title
    return t


PK = samples.packets()

INSERTS = [
    ('networks', ('after', 'A **router** connects two or more networks', 0), 'hdr-ipv4', [
        P('Every IP packet starts with the same header. RFC 791 drew it in 1981 as rows of 32 bits, and every RFC since has drawn '
          'headers the same way, so it is worth learning to read the picture:'),
        code('ascii', ipv4_figure()),
        W('hdrgrid', packets=PK, pick='syn', layer='ipv4',
          sub='The real bytes of a packet your Mac would send: the first packet of a connection to a web server. Click a field to '
              'see its bits. Then press "through a router" a few times: the TTL drops by one and the header checksum is '
              'rewritten, exactly as at every hop. Flip a bit and see why a damaged packet is dropped.'),
    ]),
    ('capture', ('after', 'The first byte `45` is "version 4, header length 5 words', 0), 'hdr-tcp', [
        P('The same kind of SYN, drawn field by field. Choose the TCP layer to find the ports, the sequence number and the SYN flag '
          'that the summary line showed as `[S]`, and the options (`mss 1460, wscale 6, sackOK`) that only a SYN carries. The '
          'checksum panel adds up the pseudo-header from IP too, which is why `tcpdump -vv` can say "cksum ... (correct)".'),
        W('hdrgrid', packets=PK, pick='syn', layer='tcp', title='The SYN, layer by layer'),
    ]),
    ('system', ('end-of', 'protections'), 'mac-formats', [
        H(2, 'What macOS files are made of', 'mac-formats'),
        P('Much of macOS is built from a handful of file formats, some shared with every system and some its own. Four you meet '
          'all the time: **property lists** (settings, `launchd` jobs and the `Info.plist` inside every app), **universal binaries** '
          '(almost every program), **xar** archives (every `.pkg` installer) and **.icns** icons (every app). Here is one of each, '
          'small enough to read whole; [File Formats](#formats) explains the general ideas.'),
        W('fmtanat', samples=samples.samples('bplist', 'fat', 'xar', 'icns'), title='Four macOS formats, byte by byte',
          sub='The book\'s own samples (tools/make_samples.py). Click a byte or a row to read it. Notice how often the reader '
              'starts at the end, or follows an offset: the binary plist and the universal binary are both tables of pointers.'),
        table(['Format', 'Starts with', 'Where you meet it', 'Look inside with'], [
            ['property list', '`bplist00`, or `<?xml`', '`~/Library/Preferences`, LaunchAgents, `Info.plist` in every app', '`plutil -p FILE`, `plutil -convert xml1 -o - FILE`, `defaults read`'],
            ['universal binary', '`CA FE BA BE`', '`/usr/bin`, `/Applications/*.app/Contents/MacOS`', '`file`, `lipo -archs`, `lipo -thin arm64 FILE -output OUT`'],
            ['Mach-O (one slice)', '`CF FA ED FE`', 'each slice of the above; `.dylib` libraries', '`otool -hl` (headers and load commands), `otool -L` (libraries it needs)'],
            ['xar, flat `.pkg`', '`xar!`', 'installer packages', '`pkgutil --expand Some.pkg /tmp/x`, `xar -tf Some.pkg`'],
            ['`.icns` icon', '`icns`', '`Contents/Resources` of every app', '`iconutil -c iconset app.icns`, `sips -s format png`'],
            ['disk image `.dmg`', 'a 512-byte `koly` trailer at the **end**', 'downloads', '`hdiutil imageinfo`, `hdiutil attach`'],
        ], 'macOS file formats and the tools that read them'),
        P('Some metadata is not in the file at all. macOS keeps **extended attributes** beside a file\'s bytes. Browsers and other '
          'apps set `com.apple.quarantine` on everything they download, and that flag is what makes Gatekeeper ask whether you '
          'really want to open it; `com.apple.metadata:kMDItemWhereFroms` records the address it came from. `ls -l@` shows them, '
          '`cp` keeps them, and a file rebuilt with `cat a > b` does not have them.'),
        code('sh', 'ls -l@ ~/Downloads | head                       # an @ after the permissions: the file has attributes\n'
                   'xattr -l ~/Downloads/SOMEFILE                     # list them with their values\n'
                   'mdls -name kMDItemWhereFroms ~/Downloads/SOMEFILE  # where it was downloaded from\n'
                   'file /usr/bin/* | grep -c universal                # how many of Apple\'s tools are universal binaries'),
    ]),
]


def strip(blocks, tag):
    return [b for b in blocks if b.get('_fmt') != tag]


def main():
    check = '--check' in sys.argv
    book = json.load(open(PATH, encoding='utf-8'))
    ch = {c['id']: c for c in book['chapters']}
    changed = 0
    for cid, anchor, tag, new in INSERTS:
        blocks = ch[cid]['blocks']
        have = [b for b in blocks if b.get('_fmt') == tag]
        base = strip(blocks, tag)
        at = locate(base, anchor)
        line = base[at - 1].get('line', 0)
        want = []
        for b in new:
            b = copy.deepcopy(b)
            b['line'] = line
            b['_fmt'] = tag
            want.append(b)
        if have == want and blocks[at:at + len(want)] == want:
            continue
        out = base[:at] + want + base[at:]
        assert strip(out, tag) == base, 'content changed'
        ch[cid]['blocks'] = out
        changed += 1
        print(f'+ {cid:9} {tag:12} {len(want)} block(s) after block {at - 1} ({base[at - 1]["t"]})')
    if not changed:
        print('nothing to do')
        return
    if check:
        sys.exit(f'{changed} insertion(s) missing or out of date: run python3 tools/add_formats.py')
    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(book, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
