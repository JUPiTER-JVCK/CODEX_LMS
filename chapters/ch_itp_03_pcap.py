from lib import *
from itp import *

# Field Projects P03. Chapter file 43p-4-itp-03-pcap.gm. Files: labs/itp/p03-pcap (12 Ethernet frames, three containers).
# Labs: itpkit (a), itppcap, itpcsum (src/ws-9-itp-b.js). Timings read from the capture with tshark when the chapter was written.
# Facts: docs/itp-facts.md (#HEX Structure: pcap/pcapng dissector, checksums not checked).

PJ = 'p03-pcap'

blocks = [
    P('''[P02](#itp-cert) named the check that failed on a certificate. One layer down are the packets that connection is made of.
    “The shop page is slow, but only sometimes.” Before anyone argues about whose fault it is, someone has to look at what actually crossed the wire. This project gives you a short capture of one page load: a DNS lookup, a TCP handshake, one HTTP request and its reply, and the close. Twelve frames, about a kilobyte.
    You will read it the slow way, field by field and byte by byte, until a capture is no longer a wall of hex but a conversation you can follow, time, and argue from.'''),
    about('#HEX → Structure on a .pcap or .pcapng (Ethernet, ARP, IPv4, IPv6, TCP with options, UDP, ICMP)', 'the Inspector for multi-byte fields in either byte order', 'Bytes → Hashes & Checksums'),
    danger('Capture only traffic on networks you own or have written permission to capture. On a shared network a capture records other people’s traffic, and in many places that is illegal without consent. This project’s capture is made by the book: every address in it is reserved for documentation (`192.0.2.80`) or belongs to the lab (`10.78.0.0/16`), and `shop.example` cannot exist.'),

    kit(PJ, 'One conversation in three containers: classic pcap little-endian, classic pcap big-endian, and pcapng. The frames are identical in all three.'),
    toolbox([
        ['Open a capture as a tree', '#HEX → Structure (pcap, pcapng; up to 4 VLAN tags)', 'Wireshark; `tshark -V`'],
        ['Read one field’s bytes', 'pick a node in Structure: the bytes are selected', 'Wireshark’s byte pane'],
        ['Read a number in either byte order', 'the Inspector with its Little-endian / Big-endian picker', '`xxd`, `python3 -c "import struct"`'],
        ['List frames with times', '—', '`tshark -r f.pcap`'],
        ['Check checksums', 'not done by #HEX: work them out (this chapter’s lab)', '`tshark -o ip.check_checksum:TRUE`'],
    ]),

    H2('The pcap format: a file with records', 'files'),
    P('A classic **pcap** file is a 24-byte header, then one record per frame with a 16-byte record header of its own. The 24-byte file header starts with the magic number `A1 B2 C3 D4`, written in the byte order of the machine that wrote the file, so it says how to read every number in the file header and the record headers; **pcapng**, Wireshark’s default since 2012, is a list of typed blocks instead and carries exactly the same frames here ([What is inside a .pcap file](#wireshark/pcap-format) compares the two).'),
    SH('xxd -l 24 handshake.pcap ; xxd -l 24 handshake-be.pcap'),
    P('''Compare the two dumps: the same values with their bytes reversed, except the 2-byte version numbers and the 4-byte fields, which reverse in their own widths. Reading a capture by hand starts with that first word.'''),
    P("#HEX opens both kinds and lets you look at everything, but it refuses to save a changed capture. Work on a copy all the same, and keep the original with its hash."),

    H2('DNS, handshake, HTTP: Twelve frames, one conversation', 'read'),
    WIDGET('itppcap', project=PJ),
    P('''Follow it as a story, using the Time column (seconds since the first frame):'''),
    OL('**DNS.** Your Mac (`10.78.0.23`) asks the resolver (`10.78.0.1`) for `shop.example` over UDP port 53, and gets `192.0.2.80` back 12.4 ms later. The name in a DNS packet is a list of length-prefixed labels (`04 shop 07 example 00`), and the answer refers back to it with a two-byte **pointer** (`C0 0C`: offset 12 in the DNS message).',
       '**Handshake.** SYN, SYN-ACK, ACK. The SYN-ACK comes back 28.8 ms after the SYN: that is one **round trip** to the server, and the best estimate you will get of network delay. The options in the SYN (MSS 1460, window scale, SACK, timestamps) are each a few bytes after the 20-byte TCP header.',
       '**Request.** One segment of 97 bytes: `GET /catalogue/ HTTP/1.1` and its headers, with PSH and ACK set.',
       '**Response.** The server acknowledges at once, and sends 160 bytes of `HTTP/1.1 200 OK` about 29 ms after the request: so the server spent almost no time thinking, and the rest was the network.',
       '**Close.** FIN from each side, each acknowledged.'),
    CALLOUT('why', 'Why the round trip is the number that matters',
            'If the handshake takes 29 ms and the first byte of the reply comes 29 ms after the request, the server answered instantly and the wait was distance. If the handshake takes 29 ms and the reply takes 900 ms, the time is inside the server. One capture settles the argument “is it the network or the app?” in a minute.'),

    H2('The IPv4 checksum', 'csum'),
    P('''Every IPv4 header carries a 16-bit checksum of itself. It is simple enough to work out by hand, and worth doing once: you will understand why every router must recompute it (it lowers the TTL), and why captured outgoing packets often show a “wrong” checksum (the network card fills it in after the capture point: **checksum offload**, more in [Hardware](#hardware/adapter)).'''),
    WIDGET('itpcsum', project=PJ),
    CALLOUT('note', 'Neither #HEX nor Wireshark checks it by default',
            'iTERMiNAL’s packet dissector shows the checksum field but does not validate it. Wireshark turned IP, TCP and UDP checksum validation off by default because offloading made so many good packets look bad. When you need it, `tshark -o ip.check_checksum:TRUE -o tcp.check_checksum:TRUE` turns it on.'),
    H2('Practice', 'practice'),

    PROJECT('itp-pcap-pr', 'What happened on the wire?', 'intermediate', 75, ['pcap', 'Ethernet', 'IPv4', 'TCP', 'DNS', 'timing'],
            H3('1. Question and scope'),
            P('''“How long did each phase of loading `/catalogue/` take, and was the delay in the network or the server?” Scope: the capture file only.'''),
            H3('2. Collect'),
            P('''Record the SHA-256 of all three files. Confirm they hold the same frames: `tshark -r handshake.pcap -T fields -e frame.len` and the same for the other two give identical lists.'''),
            H3('3. Read the file headers'),
            P('''In #HEX, open `handshake.pcap` and then `handshake-be.pcap`. Read the magic number, version, snap length and link type with the Inspector, switching byte order. Write down how you knew which order to use.'''),
            H3('4. Read frame 1 by hand'),
            P('''Without the tree, using only the hex: find the destination MAC, the EtherType (`08 00`), the IPv4 header length, the protocol (`11` = UDP), the addresses, the ports and the DNS name. Then check yourself against Structure.'''),
            H3('5. Time the phases'),
            P('''From the frame times: DNS answer time, the handshake round trip, the time from request to first byte of the reply, and the total. Put them in a small table.'''),
            H3('6. Check one checksum'),
            P('''Work out the IPv4 checksum of frame 3 by hand (the lab shows the method) and compare it with the field.'''),
            H3('7. Report'),
            P('''The answer: where the time went, with the numbers. Include what a capture this small cannot tell you: whether this load is typical, and anything that happened inside the server.''')),

    EX('itp-pcap-ex1', 'Phase times with tshark', 'terminal',
       'Print each frame’s number, time since the first frame and summary, and then only the frames with SYN set.',
       'tshark -r handshake.pcap -T fields -e frame.number -e frame.time_relative -e _ws.col.Info\ntshark -r handshake.pcap -Y "tcp.flags.syn==1"',
       hints=['`-T fields -e …` chooses columns; `-Y` is a display filter.'],
       why='The two SYN frames give you the handshake round trip directly: subtract their times.'),
    EX('itp-pcap-ex2', 'Read the magic number in Python', 'py',
       'Write `byte_order(head)` that returns `"little"` or `"big"` for the first four bytes of a pcap file, or `"not pcap"`, and print it for the three samples.',
       '''
       import struct

       def byte_order(head):
           if struct.unpack("<I", head)[0] == 0xA1B2C3D4:
               return "little"
           if struct.unpack(">I", head)[0] == 0xA1B2C3D4:
               return "big"
           return "not pcap"

       for h in ("d4c3b2a1", "a1b2c3d4", "0a0d0d0a"):
           print(h, byte_order(bytes.fromhex(h)))
       ''',
       starter='''
       import struct

       def byte_order(head):
           # read head as a little-endian ("<I") and a big-endian (">I") number: which equals 0xA1B2C3D4?
           return "not pcap"

       for h in ("d4c3b2a1", "a1b2c3d4", "0a0d0d0a"):
           print(h, byte_order(bytes.fromhex(h)))
       ''',
       check='''
       assert byte_order(bytes.fromhex("d4c3b2a1")) == "little", "d4 c3 b2 a1 is 0xA1B2C3D4 read little-endian"
       assert byte_order(bytes.fromhex("a1b2c3d4")) == "big"
       assert byte_order(bytes.fromhex("0a0d0d0a")) == "not pcap", "pcapng starts 0a 0d 0d 0a: a different format"
       assert out.split() == ["d4c3b2a1", "little", "a1b2c3d4", "big", "0a0d0d0a", "not", "pcap"], "Print one line per sample. Got: " + repr(out)
       ''',
       hints=['`struct.unpack("<I", b)[0]` reads four bytes little-endian; `">I"` big-endian.'],
       why='Every later number in a classic pcap file is read in the same order as its magic number. The third sample is pcapng, whose first block type is chosen to look broken if line endings were mangled.'),

    CHECK('itp-pcap-check', 'Check your understanding',
          Q('The SYN leaves at 13.1 ms and the SYN-ACK arrives at 41.9 ms. What is 28.8 ms?',
            [('The server’s processing time', False), ('One network round trip to the server', True), ('The DNS lookup time', False), ('The time to send the page', False)],
            'A SYN-ACK is sent by the TCP stack at once, so its delay is almost all network.'),
          Q('Why do two pcap files with the same frames start with different bytes?',
            [('One is corrupt', False), ('They were written by machines with different byte orders; the magic number shows which', True), ('One is pcapng', False), ('One is compressed', False)],
            'The magic number A1B2C3D4 is written in the writer’s byte order, and every other header number follows it.'),
          Q('Your capture of outgoing packets shows bad IPv4 checksums on every frame. Most likely?',
            [('The network card is faulty', False), ('Checksum offload: the card fills the checksum in after the capture point', True), ('Someone is tampering with the packets', False), ('The capture file is truncated', False)],
            'Captures taken on the sending host see packets before the card finishes them. Check a capture taken elsewhere, or the receiving side.'),
          Q('In the DNS answer, the name is replaced by `C0 0C`. What is that?',
            [('An error code', False), ('A pointer to the name at offset 12 of the DNS message', True), ('The TTL', False), ('A compressed IP address', False)],
            'The top two bits set (C0) mark a pointer; the remaining 14 bits are the offset, which is where the question’s name starts.')),


    H2('See it for real: capture your own', 'real'),
    P('''On your own Mac and your own network, capture one request to a site you run (or to `localhost`), then read it with the same eyes.'''),
    SH("sudo tcpdump -i lo0 -w mine.pcap 'tcp port 8000'   # in one window; Ctrl-C when done"),
    SH('python3 -m http.server 8000 --bind 127.0.0.1   # in another; then: curl -s http://127.0.0.1:8000/ > /dev/null'),
    SH('tshark -r mine.pcap'),
    P('''On loopback (`lo0`) the link type is BSD loopback, not Ethernet: the first four bytes of each frame are the address family. #HEX → Structure reads that too.'''),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [P04: What will this program load and do?](#itp-binary) reads another structured file, an executable, without running it. To look captures up again, [Wireshark Packet Analysis](#wireshark) covers filters, streams and statistics.'''),]

terms = [
    ('pcapng', 'the newer capture format made of typed blocks, with room for comments and several interfaces'),
    ('MSS', 'maximum segment size: the largest TCP payload a host will accept in one segment, announced in the SYN'),
    ('checksum offload', 'the network card computing checksums, so a capture on the sending host shows them unfinished'),
    ('DNS name compression', 'replacing a repeated name in a DNS message with a two-byte pointer to its first appearance'),
]

CHAPTER = chapter('itp-pcap', 'P03: What Happened on the Wire?',
                  'Read a short capture field by field and byte by byte: the pcap and pcapng containers, Ethernet, IPv4, UDP, DNS and TCP, the timing of each phase, and the IPv4 checksum worked by hand',
                  'itp-cert', 75,
                  ['Read a pcap file header and records, in either byte order, and say how pcapng differs',
                   'Find every field of a DNS query and a TCP segment in the raw bytes of a frame',
                   'Time DNS, the handshake round trip and the server’s reply from a capture, and say whether delay is network or server',
                   'Compute an IPv4 header checksum and explain checksum offload'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-03-pcap.gm', section=SECTION,
                  needs=['wireshark', 'tcp', 'dns'],
                  summary=[
                      'A classic pcap file is a 24-byte header, then one record per frame. The magic number’s byte order tells you how to read every later number.',
                      'Twelve frames hold one page load: DNS, the TCP handshake, one request and its reply, and the close.',
                      'The handshake round trip is the best estimate of network delay. If the first byte of the reply takes much longer than that round trip, the wait was inside the server.',
                      'A capture of outgoing packets often shows unfinished checksums, because the network card fills them in after the capture point.',
                  ])
