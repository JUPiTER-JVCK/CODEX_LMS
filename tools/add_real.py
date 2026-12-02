#!/usr/bin/env python3
"""Place "See it for real" sections inside the older chapters (data/book.json).

Each section is an H2 with the id `real`: commands and steps for looking at the real thing (a live certificate, a DNS
capture, an HTTP request) with the reader's own tools, next to the practice terminal that teaches it safely. The sections
are plain content (headings, paragraphs, code, a table, a callout). No widget, no network use in the page.
Inserted right before the section whose id is named below. Running it twice changes nothing, it fails loudly when an
anchor is missing, and it verifies that removing the new blocks gives back exactly the original chapter.

usage: python3 tools/add_real.py            (writes data/book.json)
       python3 tools/add_real.py --check    (exit 1 if anything would change)
Chapters that live in chapters/*.py carry their "See it for real" section in the source instead.
"""
import copy, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data/book.json')
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
from lib import H2, H3, P, SH, UL, TABLE, CALLOUT  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real_data  # noqa: E402

IFACE = "route -n get default | awk '/interface:/ {print $2}'"

# chapter id -> (id of the heading the section goes before, blocks)
SECTIONS = {
    'dns': ('sim', [
        H2('See it for real: a lookup and its packets', 'real'),
        P('''Everything in this chapter can be checked against the real thing in a few minutes. Use `example.com` or a name you own; a handful of queries is harmless.'''),
        H3('Read a real answer'),
        SH('dig example.com'),
        P('''Find the `status:` and `flags:` in the header line, the QUESTION and ANSWER sections, the TTL (the number before `IN`), and the `SERVER:` line, which names the resolver that answered. Each is explained in *Status values and flags you will actually meet* above.'''),
        H3('Compare it with what your apps see'),
        SH('dscacheutil -q host -a name example.com'),
        P('''`dig` asks a DNS server directly. `dscacheutil` goes through the system resolver, the way Safari and `curl` do, so it also honours `/etc/hosts`. When the two disagree, that is the *Which tool sees which part* table at work.'''),
        H3('Watch the packets'),
        P('''Open two Terminal tabs. In the first, find your interface and capture DNS only (this needs `sudo`). Use the interface name the first command prints in place of `en0`:'''),
        SH(IFACE + '\nsudo tcpdump -i en0 -n -w ~/dns-real.pcap port 53'),
        P('''In the second tab run `dig example.com`, then press [[Ctrl]]+[[C]] in the first tab to stop the capture.'''),
        H3('View the file'),
        P('''Pick whichever you like:'''),
        UL('`tcpdump -n -r ~/dns-real.pcap`: one line per packet.',
           '`tshark -r ~/dns-real.pcap -Y dns -V`: every field of every DNS packet, expanded.',
           'Wireshark: `open -a Wireshark ~/dns-real.pcap`, type `dns` in the filter bar and click a packet.'),
        SH('tshark -r ~/dns-real.pcap -Y dns -T fields -e dns.id -e dns.flags.response -e dns.qry.name -e dns.a'),
        P('''The query and its reply share one transaction ID (`dns.id`). The query has `dns.flags.response` 0 and the reply 1, and the reply carries the same TTL `dig` showed. If the capture is empty you probably captured on the wrong interface (a VPN uses its own), or your DNS travels over an encrypted tunnel; try `dig @1.1.1.1 example.com` while capturing.'''),
        CALLOUT('try', 'Clean up', '''A capture records every name you looked up. Delete it when you are done: `rm ~/dns-real.pcap`.'''),
    ]),
    'http': ('sim', [
        H2('See it for real: a request and a certificate', 'real'),
        H3('The request and the response, line by line'),
        SH('curl -v https://example.com -o /dev/null'),
        P('''Lines that start with `>` are what curl sent, `<` is what came back and `*` is curl narrating (the TLS handshake is in there). Match them to *Messages in detail* above. `curl -sI https://example.com` prints only the status line and headers.'''),
        H3('The certificate the server presented'),
        SH('openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \\\n  | openssl x509 -noout -subject -issuer -dates'),
        P('''`-servername` sends the name you want (SNI) so the server picks the right certificate. For the names the certificate is valid for, pipe the same command into `openssl x509 -noout -text | grep -A1 "Alternative Name"`. [Digital Certificates and PKI](#crypto-pki) takes every field apart.'''),
        H3('In a browser'),
        UL('Chrome: click the icon at the left of the address bar, then **Connection is secure**, then **Certificate is valid**.',
           'Safari: click the padlock in the address bar, then **Show Certificate**.',
           'Firefox: click the padlock, then **Connection secure**, **More information**, **View Certificate**.',
           'Any browser: open Developer Tools, the **Network** tab, click a request and read **Headers**. It is the same request and response `curl -v` printed.'),
        H3('The handshake on the wire'),
        P('''Capture port 443 in one tab (use your interface name from `route -n get default` in place of `en0`), run `curl -sI https://example.com` in another, then stop the capture with [[Ctrl]]+[[C]]:'''),
        SH('sudo tcpdump -i en0 -n -w ~/tls-real.pcap port 443'),
        SH("tshark -r ~/tls-real.pcap -Y 'tls.handshake.type == 1' -T fields -e ip.dst -e tls.handshake.extensions_server_name"),
        P('''The name you asked for is visible in the Client Hello, in clear text, even though everything after the handshake is encrypted. In TLS 1.3 the certificate itself is encrypted too, so you will not find it in the capture; that is why the `openssl s_client` command above is how you see it. [TLS: Encryption in Transit](#tls) shows the whole handshake. Delete the file when you are done: `rm ~/tls-real.pcap`.'''),
    ]),
    'capture': ('sim', [
        H2('See it for real: one capture, three ways to read it', 'real'),
        P('''Capture something small and readable. `neverssl.com` exists to be served over plain HTTP, so a request to it is visible in full. In one tab start the capture (use your interface name in place of `en0`; the book's earlier `route` command prints it), in another run the `curl`, then stop the capture with [[Ctrl]]+[[C]]:'''),
        SH('sudo tcpdump -i en0 -n -s 0 -w ~/http-real.pcap "tcp port 80"'),
        SH('curl -s http://neverssl.com -o /dev/null'),
        P('''Now read the same file three ways. The command line is on the left and the matching Wireshark action on the right. Open the file in Wireshark with `open -a Wireshark ~/http-real.pcap`.'''),
        TABLE(['I want to see', 'Command', 'In Wireshark'], [
            ['every packet, one line each', '`tcpdump -n -r ~/http-real.pcap`', 'the packet list'],
            ['the HTTP request', '`tshark -r ~/http-real.pcap -Y http.request -T fields -e http.request.method -e http.host -e http.request.uri`', 'type `http.request` in the filter bar'],
            ['the whole conversation as text', '`tshark -r ~/http-real.pcap -q -z follow,tcp,ascii,0`', 'right-click a packet, **Follow**, **TCP Stream**'],
            ['the HTML that came back, saved as files', '`tshark -r ~/http-real.pcap -q --export-objects http,$HOME/http-objects`', '**File**, **Export Objects**, **HTTP**'],
            ['who talked to whom', '`tshark -r ~/http-real.pcap -q -z conv,tcp`', '**Statistics**, **Conversations**'],
            ['size, duration and packet count', '`capinfos ~/http-real.pcap`', '**Statistics**, **Capture File Properties**'],
        ], 'Reading one capture file'),
        P('''Try the same with `https://` instead and you will see only the handshake and encrypted records: *Wireshark and tshark* above and [TLS: Encryption in Transit](#tls) explain why. Delete the files when you are done: `rm -r ~/http-real.pcap ~/http-objects`.'''),
    ]),
}


for _cid, (_anchor, _sec) in real_data.JSON_SECTIONS.items():
    SECTIONS[_cid] = (_anchor, real_data.blocks(_sec))


def main():
    check = '--check' in sys.argv
    book = json.load(open(PATH, encoding='utf-8'))
    ch = {c['id']: c for c in book['chapters']}
    added = 0
    for cid, (anchor, new) in SECTIONS.items():
        blocks = ch[cid]['blocks']
        if any(b['t'] == 'h' and b.get('id') == 'real' for b in blocks):
            continue
        hits = [i for i, b in enumerate(blocks) if b['t'] == 'h' and b.get('id') == anchor]
        if len(hits) != 1:
            raise SystemExit(f'{cid}: heading {anchor!r}: {len(hits)} matches (need exactly 1)')
        at = hits[0]
        before = copy.deepcopy(blocks)
        line = blocks[at - 1].get('line', 0)
        for b in new:
            b['line'] = line
            for inner in b.get('blocks', []):
                inner['line'] = 1
        blocks[at:at] = new
        assert blocks[:at] + blocks[at + len(new):] == before, 'content changed'
        added += 1
        print(f'+ {cid:9} {len(new)} blocks before {anchor!r}')
    print(f'{added} section(s) added' if added else 'nothing to do')
    if check:
        sys.exit(1 if added else 0)
    if added:
        json.dump(book, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
