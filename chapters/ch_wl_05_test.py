import os
from lib import *
from wl import *

# Testing wireless security, and the Wireshark module.
# FILTERS is also read by test/wireless.py, which runs each one against the lab captures with a real tshark and compares the packet numbers.
# (capture, display filter, packets it must match, extra tshark options)
FILTERS = [
    ('wifi-wpa2', 'eapol', [6, 7, 8, 9], []),
    ('wifi-wpa2', 'wlan.fc.type_subtype == 0x0c', [13], []),
    ('wifi-wpa2', 'wlan.fc.protected == 1', [10, 11], []),
    ('ble-pairing', 'btle.advertising_header.pdu_type == 5', [4], []),
    ('ble-pairing', 'btsmp.opcode == 0x03', [7, 8], []),
    ('ble-pairing', 'btle.control_opcode == 0x03', [11], []),
    ('zigbee-join', 'zbee.sec.counter', [5, 6, 7], []),
    ('zigbee-join', 'zbee.sec.counter <= 1000', [5, 7], []),
    ('thread-mle', 'wpan.aux_sec.frame_counter == 5000', [1, 3], []),
    ('thread-mle', 'mle.aux_sec.frame_counter == 5000', [1, 3], []),
    ('matter-pase', 'matter.message.session_id == 0', [1, 2, 3, 4, 5, 6], ['-d', 'udp.port==5540,matter']),
    ('matter-pase', 'matter.message.session_id != 0', [7, 8], ['-d', 'udp.port==5540,matter']),
    ('lorawan-join', 'lorawan.mhdr.ftype == 0', [1], []),
    ('lorawan-join', 'lorawan.fhdr.fcnt <= 1', [3, 4, 6, 7], []),
]
ft = lambda cap, flt: next(x for x in FILTERS if x[0] == cap and x[1] == flt)
nums = lambda cap, flt: ', '.join(str(n) for n in ft(cap, flt)[2])

blocks = [
    P('''[Firmware on the nRF52840 Dongle](#rfdev-nrf) showed how one small radio records Bluetooth and 802.15.4. The chapters on [Wi-Fi](#wifi), [Bluetooth](#ble), [Zigbee, Thread and Matter](#lowpower) and [LoRa](#lora) took the protocols apart. This chapter is about the **work of testing**: how to plan it, what to look for in the captures, how to get from a packet on the screen to the bytes behind it, and how to write down what you found. It also adds the **Wireshark module** for these chapters: the capture workbench in each of them, a Lua plug-in that marks replays in your own Wireshark, and the ways to move a packet between hex, bits and a capture file.
    **This is a defensive course.** It teaches you to inspect, verify and report on wireless systems that you own or are authorised to test. It does not give recipes for breaking into other people\'s networks, defeating their locks or jamming their signals, and it does not need any: every check below works on your own devices and on the lab captures.'''),
    CALLOUT('danger', 'Authorisation comes first',
            'Laws on intercepting radio traffic, accessing devices and transmitting vary by country, and in many places recording or interfering with someone else\'s wireless communication is a crime even if you only "looked". Test your own equipment, or equipment you have **written permission** to test, with the scope, dates and limits agreed in advance. Radio does not stop at the wall of your house: say what you will do about traffic that is not yours (the usual answer is to discard it unread). Active tests can lock out, reset or damage devices: use spares.'),

    H2('A method that works for any wireless system', 'method'),
    TABLE(['Phase', 'Question', 'What you do (on your own or authorised systems)', 'Where this part showed it'], [
        ['**1. Scope and permission**', 'what exactly may I test, and when?', 'list devices, networks, locations and times; get it in writing; agree what happens if something breaks', ''],
        ['**2. Inventory**', 'what is out there?', 'listen passively: which networks, devices, protocols and versions, and what each advertises or announces in clear', 'advertising data (Bluetooth), beacons (Wi-Fi, Zigbee), headers in every capture'],
        ['**3. Capture**', 'what do they actually send?', 'record a join or pairing and some normal traffic with a sniffer for the right radio; keep the capture files and a note of the setup', 'the six `.pcap` files'],
        ['**4. Analyse**', 'are the protections there, and are they on?', 'check for each message: encrypted? authenticated? numbered? what is visible to a listener?', 'the field maps and hex views'],
        ['**5. Verify properties**', 'does each protection hold?', 'on your own devices, check what the design promises: does a replay work, does a tampered packet get rejected, does a downgrade get refused, is the join protected', 'the checker scripts and the tamper helper'],
        ['**6. Review configuration and design**', 'what did the maker leave weak?', 'default or shared keys, pairing method, update path, hub and cloud account, physical access', 'the checklists at the end of each chapter'],
        ['**7. Report**', 'what should be fixed first?', 'a finding per problem, with evidence, impact, a fix and a retest', 'below'],
    ], 'Phases of a wireless assessment'),

    H2('The properties to check, side by side', 'matrix'),
    P('''Every protocol in this table answers the same questions. Use this table as the checklist for a review, and the lab captures to see each answer. **AES-CMAC** is a message authentication code built from AES, as [Symmetric Encryption](#crypto-symmetric) explains.'''),
    TABLE(['Protocol', 'What proves a new device may join', 'How session keys are made', 'Packet protection', 'Replay defence'], [
        ['**Wi-Fi WPA2-Personal**', 'the passphrase, proved by the MICs of the four-way handshake (a recording allows offline guessing)', 'PMK from the passphrase and SSID (PBKDF2), then a PTK from both nonces and addresses', 'CCMP: AES-CCM, 8-byte MIC', '48-bit packet number, increasing'],
        ['**Bluetooth LE**', 'depends on the pairing method: nothing (Just Works), a passkey, a number compared by the user, or out-of-band data', 'STK or LTK, then a session key from the LTK and fresh per-connection values', 'AES-CCM, 4-byte MIC', '39-bit counter in the nonce'],
        ['**Zigbee**', 'a link key (public default, or a per-device install code) protecting the delivery of the network key', 'one **network key** for everyone; not derived per session', 'AES-CCM*, 4-byte MIC', 'per-sender frame counter'],
        ['**Thread**', 'a joining passphrase through J-PAKE over DTLS', 'one master key; MLE and MAC keys derived with HMAC-SHA-256 per key sequence number', 'AES-CCM, 4-byte MIC (MLE and MAC)', 'per-sender frame counters'],
        ['**Matter**', 'a setup passcode through SPAKE2+, then device attestation and certificates', 'fresh keys per session from SPAKE2+ (first) or a certificate-based Diffie-Hellman exchange (CASE)', 'AES-CCM, 16-byte MIC', '32-bit message counter with a window'],
        ['**LoRaWAN 1.0.x**', 'the AppKey, proved by the MIC of the Join Request', 'two session keys from the AppKey and fresh nonces, per join', 'AES-CTR-style payload encryption plus AES-CMAC, 4-byte MIC', '32-bit counter per direction'],
    ], 'The same four questions for each protocol'),

    H2('Which layer is it?', 'diagnose'),
    P('''The table above compares the protocols. The second view goes layer by layer, with Bluetooth LE and 802.15.4 as the examples, and it finds faults as well as weaknesses. Begin at the bottom and stop at the first “no”:'''),
    TABLE(['Layer', 'Question', 'Evidence in a capture', 'If not'], [
        ['Radio', 'is there energy on the channel?', 'any frame, even a damaged one', 'channel, antenna, distance, PHY'],
        ['Radio', 'do the checksums pass?', 'the share of frames with a wrong CRC', 'interference; move the device or change the channel'],
        ['Link', 'are frames acknowledged?', 'BLE: NESN changes. 802.15.4: an acknowledgement with the same number', 'partner asleep, out of range or blocked'],
        ['Link', 'does the connection live?', 'BLE: events at the interval; no `LL_TERMINATE_IND`', 'supervision timeout; read the reason'],
        ['Network', 'does it reach the destination?', 'the same NWK sequence number seen at the next hop', 'routing; a router was unplugged'],
        ['Security', 'is it accepted?', 'an answer from the application; the counter rises', 'old key, repeated counter, missing pairing'],
        ['Application', 'was it carried out?', 'a report with the new state', 'wrong endpoint, wrong cluster, firmware'],
    ], 'From the antenna to the lamp'),
    P('''The same ladder is a **threat model**. For each step ask what an attacker nearby could do there, and what stops it:'''),
    TABLE(['Layer', 'What a stranger in range can do', 'What limits the damage'], [
        ['Radio', 'disturb the channel; notice that devices exist', 'nothing prevents it: design so that a lost link is *safe*, and raise an alarm'],
        ['Link', 'read addresses, times and lengths; in BLE, follow the connection', 'changing private addresses; little else'],
        ['Network', 'record encrypted frames; replay them', 'frame counters; keys that change'],
        ['Joining', 'be there at the moment when keys are handed out', 'LE Secure Connections; install codes; keep joining closed except when needed'],
        ['Application', 'write to an unprotected characteristic or cluster', 'demand encryption and authentication for every command'],
    ], 'The same layers, seen by a defender'),
    P('''The first row surprises people. No cryptography prevents interference. An alarm sensor that says nothing when its radio is disturbed has failed at the *design* level. Good products send a regular “I am here”, and the hub complains when it stops.'''),

    H2('What you need to capture each radio', 'hardware'),
    P('''You can learn from the lab files with nothing but a laptop. To look at real equipment you need a **receiver for the right radio**, and the receiver decides what you can see:'''),
    TABLE(['Radio', 'What captures it', 'What to remember'], [
        ['Wi-Fi', 'a Wi-Fi adapter whose driver supports **monitor mode**, which delivers every frame the radio can decode on its channel, as [Capture, Monitor Mode and Injection](#rfdev-wifimon/modes) showed; Wireshark with the Radiotap link type', 'you must be on the right channel; encrypted frames stay encrypted; to decrypt you need the passphrase **and** to have caught the handshake'],
        ['Bluetooth LE', 'a sniffer dongle (a development board with sniffer firmware) and its Wireshark plug-in; link type 256', 'to follow a connection the sniffer has to catch the `CONNECT_IND`; once encrypted, you see nothing without the key'],
        ['Zigbee, Thread', 'an 802.15.4 sniffer dongle; link type 195; keys entered in Wireshark\'s preferences', 'set the radio channel (11 to 26); a joining device is the one moment keys may be exposed'],
        ['Matter', 'a capture on the IP network that carries it (Wi-Fi, Ethernet, or the Thread mesh through an 802.15.4 sniffer)', 'sessions are encrypted; with your own devices, developer builds can log keys'],
        ['LoRa, LoRaWAN', 'a LoRa-capable radio or gateway in packet-forwarder mode, or a software-defined radio, writing LoRaTap (link type 270)', 'regional frequency plans; you hear only the channels and spreading factors you listen on'],
    ], 'Capture hardware by radio'),

    CALLOUT('tip', 'Get to know the receivers', 'You have already met the three receivers of this part: a [software-defined radio](#sdr-basics), a [Wi-Fi adapter](#rfdev-alfa) in [monitor mode](#rfdev-wifimon), and an [nRF52840 dongle](#rfdev-nrf). The [capstone](#rf-capstone) uses all three in one report. The exercises run without the hardware.'),

    H2('Reading a capture in Wireshark', 'wireshark'),
    P('''The tshark output printed in this chapter was produced with tshark 4.2. A current install is Wireshark 5.0. On 5.0 a one-packet list can space the columns differently. tshark 4.2 names the Thread MLE frame counter `wpan.aux_sec.frame_counter`. tshark 5.0 names that counter `mle.aux_sec.frame_counter`. Use the name your tshark accepts. The other name matches no packet, or tshark 4.2 rejects it as unknown. The packet numbers are the same.'''),
    P('''Every capture file starts with a **link type** that tells Wireshark what the first byte of each packet is. Pick the wrong one and nothing makes sense, so it is the first thing to check (*Statistics, Capture File Properties*). The six lab files use the types below; the workbench in each chapter reads the same bytes and shows the same field boundaries:'''),
    TABLE(['Capture', 'Link type', 'First layer in each packet', 'Open it and look for'], [
        ['wifi-wpa2', '127 (Radiotap + 802.11)', 'Radiotap header, then the 802.11 frame', 'beacon, EAPOL 1 to 4, then "Protected" data'],
        ['ble-pairing', '256 (BLE LL with pseudo-header)', 'a 10-byte pseudo-header, then the link-layer packet', 'ADV_IND, CONNECT_IND, SMP pairing, LL_ENC_REQ'],
        ['zigbee-join', '195 (802.15.4 with FCS)', 'the 802.15.4 MAC header', 'beacon, association, secured NWK data'],
        ['thread-mle', '195', 'the 802.15.4 header, then 6LoWPAN and IPv6', 'MLE on UDP 19788'],
        ['matter-pase', '1 (Ethernet)', 'Ethernet, IPv6 and UDP port 5540', 'Matter after "Decode As"'],
        ['lorawan-join', '270 (LoRaTap)', 'a 15-byte LoRaTap header, then LoRaWAN', 'Join Request, Join Accept, data frames'],
    ], 'The six lab captures'),
    P('''A **display filter** narrows the packet list to what you care about. These are all verified against the lab captures; the right-hand column lists the packet numbers each one matches (you can check them with the workbench or in Wireshark):'''),
    TABLE(['Capture', 'Display filter', 'Shows', 'Matches packets'], [
        ['wifi-wpa2', '`eapol`', 'the four handshake messages', nums('wifi-wpa2', 'eapol')],
        ['wifi-wpa2', '`wlan.fc.type_subtype == 0x0c`', 'deauthentication frames', nums('wifi-wpa2', 'wlan.fc.type_subtype == 0x0c')],
        ['wifi-wpa2', '`wlan.fc.protected == 1`', 'frames whose body is encrypted', nums('wifi-wpa2', 'wlan.fc.protected == 1')],
        ['ble-pairing', '`btle.advertising_header.pdu_type == 5`', 'the connection request', nums('ble-pairing', 'btle.advertising_header.pdu_type == 5')],
        ['ble-pairing', '`btsmp.opcode == 0x03`', 'the pairing confirm values', nums('ble-pairing', 'btsmp.opcode == 0x03')],
        ['ble-pairing', '`btle.control_opcode == 0x03`', 'the encryption request', nums('ble-pairing', 'btle.control_opcode == 0x03')],
        ['zigbee-join', '`zbee.sec.counter <= 1000`', 'secured frames with a low frame counter', nums('zigbee-join', 'zbee.sec.counter <= 1000')],
        ['thread-mle', '`wpan.aux_sec.frame_counter == 5000` on tshark 4.2, or `mle.aux_sec.frame_counter == 5000` on tshark 5.0', 'messages with one particular MLE counter', nums('thread-mle', 'wpan.aux_sec.frame_counter == 5000')],
        ['matter-pase', '`matter.message.session_id == 0`', 'messages of the unsecured session (needs Decode As, port 5540)', nums('matter-pase', 'matter.message.session_id == 0')],
        ['lorawan-join', '`lorawan.fhdr.fcnt <= 1`', 'frames with a low counter', nums('lorawan-join', 'lorawan.fhdr.fcnt <= 1')],
    ], 'Display filters that work on the lab files'),

    H2('From a packet to its bytes and bits', 'bytes'),
    P('''Each packet has the same bytes however you look at them. These are the ways to get from one view to another, and the point of the section is that you can do all of them:'''),
    UL('**The bytes pane.** Select a field in the middle pane and Wireshark highlights its bytes in the hex pane under it; click bytes and the field is selected. **Right-click the bytes pane and choose "...as Bits"** to see the same bytes as ones and zeros (the workbench in each chapter has a Hex and a Bits button for the same reason). Bit fields such as Wi-Fi *Frame Control*, BLE *header* flags and LoRaWAN *FCtrl* are easiest to read in bits.',
       '**Copy a packet.** Right-click a packet, *Copy*, then *...as Hex Stream* (plain hex, good for pasting into a script) or *...as Hex + ASCII Dump*. *File, Export Packet Bytes* writes the selected bytes to a file.',
       '**Save part of a capture.** *File, Export Specified Packets* writes only the packets you choose to a new `.pcap`.',
       '**Hex on the command line.** `tshark -x` prints each packet as a hex dump, the same view as the bytes pane. Any hex viewer (such as `xxd` or `od`) reads the `.pcap` file itself, where you can see the 24-byte file header and the 16-byte header in front of each packet.',
       '**Hex back into a capture.** `text2pcap` turns a hex dump into a `.pcap` with a link type you choose, so you can build or edit packets by hand.'),
    P('''The last two are the loop you will use most: take a packet, change a byte in the hex, turn it back into a capture and see what Wireshark and your checker script make of it. Here is the loop on packet 5 of the Zigbee capture, which `text2pcap` rebuilds into a one-packet capture (link type 195):'''),
    TERM('''
    $ tshark -r zigbee-join.pcap -Y frame.number==5 -x > packet5.txt
    $ cat packet5.txt
    0000  61 88 03 2b 1a 00 00 4d 3c 48 02 00 00 4d 3c 1e   a..+...M<H...M<.
    0010  29 28 e8 03 00 00 02 00 00 00 00 4b 12 00 00 31   )(.........K...1
    0020  d7 82 fd 1b de 2e 82 08 7a 3c f9 d6 5d 25 36 41   ........z<..]%6A
    $ text2pcap -l 195 packet5.txt packet5.pcap 2>/dev/null
    $ tshark -r packet5.pcap
        1 0.000000000       0x3c4d → 0x0000       ZigBee 48 Data, Dst: 0x0000, Src: 0x3c4d
    ''', sample=False),
    P('''Edit a byte in `packet5.txt` (say the frame counter `e8` to `e9`), run `text2pcap` again and feed the result to `mesh_check.py` from [the Zigbee chapter](#lowpower): the MIC fails, for exactly the reason you saw there.'''),

    H2('Lua in Wireshark: marking replays', 'lua'),
    P('''[Wireshark Packet Analysis](#wireshark/lua-dissector) already showed that Wireshark can run **Lua** scripts, short programs that Wireshark loads when it starts. A **post-dissector** runs after every normal dissector on every packet, so it can look at the fields the other dissectors found and add its own. The script below does for any capture what the checker scripts did for the lab files: it keeps the highest counter seen from each sender, and for every packet where the counter *does not go up* it adds a **Wireless replay lab** section, an expert-info warning and a note in the Info column. It reads the counters of **Zigbee**, **Thread MLE**, **LoRaWAN** and **Matter** (and registers Matter on UDP 5540 for you).'''),
    FILE('replay_lab.lua', open(os.path.join(LAB, 'replay_lab.lua')).read()),
    P('''To use it, run `tshark -X lua_script:replay_lab.lua -r file.pcap`, or copy the file into Wireshark\'s personal plug-ins folder (*Help, About Wireshark, Folders*) and it loads at start-up. (Lua is switched off if Wireshark runs as `root`, a safety measure.) The post-dissector adds the field `replaylab.replay`, so you can filter on it, and the sender, counter and highest earlier counter are fields too. Here is it on the three captures that contain a replay, and on the Matter capture, which contains none:'''),
    TERM('''
    $ tshark -X lua_script:replay_lab.lua -r zigbee-join.pcap -Y "replaylab.replay == 1"
        7  23.260000       0x3c4d → 0x0000       ZigBee 48 Data, Dst: 0x0000, Src: 0x3c4d  [counter 1000 did not go up]
    $ tshark -X lua_script:replay_lab.lua -r thread-mle.pcap -Y "replaylab.replay == 1"
        3  12.010000 fe80::212:4b00:0:1001 → ff02::2      MLE 100   [counter 5000 did not go up]
    $ tshark -X lua_script:replay_lab.lua -r lorawan-join.pcap -Y "replaylab.replay == 1"
        7 196.000000              →              LoRaWAN 38   [counter 1 did not go up]
    $ tshark -X lua_script:replay_lab.lua -r matter-pase.pcap -Y "replaylab.replay == 1"
    ''', sample=False),
    P('''Three limits to keep in mind, because they are also limits of real detection. **It sees what is in the capture**: a replay heard before the original, or on a channel you did not listen to, looks fresh. **A counter that goes down is not always an attack**: devices that reboot and reset their counter produce the same signal, which is itself a finding (see the ABP exercise in [the LoRa chapter](#lora)). **It does not check the MIC**: it says "this packet repeats a counter", while the checker scripts say "this packet is authentic". You need both to say "a genuine message was replayed".
    Wi-Fi and Bluetooth LE have no entry in the script. The CCMP header is not encrypted, so the packet number can be read from the capture before any key is applied, and a version of the script could read it. BLE: the counter is not on the air. That is a good extension exercise.'''),

    H2('Writing a finding: evidence, impact, severity, fix', 'report'),
    P('''A finding is useful only if the person who fixes it can reproduce it and knows how bad it is. One finding has these parts:'''),
    TABLE(['Part', 'What goes in it', 'Example (from this part)'], [
        ['Title', 'what is wrong, in one line', 'Door lock accepts unauthenticated pairing'],
        ['Where', 'device, protocol and version, firmware', 'BLE lock "LabLock", LE legacy pairing, Just Works'],
        ['Evidence', 'what you captured or measured; the file, the packet numbers, the fields', '`ble-pairing.pcap` packets 5 and 6: IO capability `NoInputNoOutput`, AuthReq `0x01` (no MITM)'],
        ['Impact', 'what an attacker could do, and what they would need first', 'anyone who records one pairing can derive the link key, or pair with the phone and the lock separately; needs proximity and the pairing moment'],
        ['Severity', 'how bad, in your agreed scale, and why', 'medium for this lock: somebody must be in range at the moment of pairing, and you can pair at home and watch ([How serious is it?](#wltest/severity))'],
        ['Fix', 'the change that removes the problem, and the cheaper one that reduces it', 'require LE Secure Connections with out-of-band data (QR code on the box); at least use Passkey with a display'],
        ['Retest', 'how you will check the fix', 'repeat the pairing capture; the Pairing Request must show MITM and Secure Connections set and an authenticated method'],
    ], 'Parts of a finding'),
    P('''Write what you *observed*, not what you assume. If you could not confirm a property (a device you could not make accept a replay in your tests, say), report it as not confirmed, with what you tried.'''),

    H3('How serious is it?', 'severity'),
    P('''A finding without a judgement leaves the reader alone, and a judgement without reasons is only a colour. Ask four questions and write the answers down:'''),
    TABLE(['Question', 'Lock pairs with Just Works', 'Thermometer sends in the clear'], [
        ['What can go wrong?', 'someone who records the whole pairing can calculate the keys', 'a neighbour can read, or imitate, a temperature'],
        ['Who could do it?', 'somebody in radio range, at one particular moment, with some skill', 'anybody with a cheap receiver; imitation needs a transmitter'],
        ['What would it cost you?', 'the key to a door', 'almost nothing, unless the heating obeys the sensor'],
        ['What limits it?', 'it happens once; you can pair at home and watch', 'nothing technical'],
        ['**Result**', '**medium**: pair in a controlled place; ask for a version with a passkey', '**low**; **medium** if it controls something'],
    ], 'Two findings, judged with reasons'),
    P('''The same missing protection is harmless in one device and serious in another. **Severity belongs to the use, not to the protocol.**'''),

    H2('Where to go from here', 'next'),
    UL('Repeat each lab with **your own devices**: capture a join or a pairing of a spare device and use the same checks. The analysis steps, the filters and the checker scripts carry over.',
       'Extend the Lua module: read the CCMP packet number in Wi-Fi, or add a column for the key index of Thread frames.',
       'Read the specifications these chapters drew on (Wi-Fi Alliance and IEEE 802.11i, the Bluetooth Core Specification Vol. 3 Part H, the Zigbee, Thread, Matter and LoRaWAN specifications). They are long and precise, and every lab value in these chapters can be traced to one.',
       'Join the communities that publish careful research and coordinated disclosure on these protocols: tell the maker about a flaw and agree a time before publishing it.'),

    H2('Practice', 'practice'),
    EX('wltest-ex-pcap', 'Write a capture file', 'py',
       '''A classic `.pcap` file is a 24-byte header followed, for each packet, by a 16-byte record header and the packet bytes. Write `make_pcap(frames, linktype)` that returns the bytes of such a file: header fields little-endian: magic `0xa1b2c3d4`, version 2.4, time zone 0, accuracy 0, snap length 65535, link type; each record: timestamp seconds (use the packet\'s index), microseconds 0, captured length, original length. Test it with the 48 bytes of Zigbee packet 5 as one frame, link type 195, and print the file length.''',
       '''
       import struct

       def make_pcap(frames, linktype):
           out = struct.pack("<IHHiIII", 0xa1b2c3d4, 2, 4, 0, 0, 65535, linktype)
           for i, frame in enumerate(frames):
               out += struct.pack("<IIII", i, 0, len(frame), len(frame)) + frame
           return out

       packet5 = bytes.fromhex("6188032b1a00004d3c480200004d3c1e2928e803000002000000004b12000031d782fd1bde2e82087a3cf9d65d253641")
       print(len(make_pcap([packet5], 195)))
       ''',
       hints=['The `struct` format `"<IHHiIII"` is exactly 24 bytes: magic, major, minor, time zone, accuracy, snap length, link type.', 'Each record header is `"<IIII"`: seconds, microseconds, captured length, original length.'],
       why='''You have just written what Wireshark, `tcpdump` and the lab generator all write. Being able to produce a capture from bytes lets you build test cases (a packet with one bit changed, a replay, an out-of-order sequence) and check a dissector or a detection script against them. You can write the result to a file and open it in Wireshark.''',
       starter='''
       import struct

       def make_pcap(frames, linktype):
           return b""
       ''',
       check='''
       import struct as _s
       data = make_pcap([b"abc", b"defgh"], 195)
       assert data[:4] == b"\\xd4\\xc3\\xb2\\xa1", "A little-endian pcap starts with the bytes d4 c3 b2 a1 (the magic 0xa1b2c3d4)"
       assert _s.unpack_from("<HH", data, 4) == (2, 4) and _s.unpack_from("<I", data, 20)[0] == 195, "Version 2.4 at byte 4, link type at byte 20"
       assert len(data) == 24 + 16 + 3 + 16 + 5, "24-byte header, then a 16-byte record header and the bytes for each packet"
       assert _s.unpack_from("<I", data, 24 + 8)[0] == 3, "The captured length of the first record is 3"
       '''),
    EX('wltest-ex-filters', 'Say it as a filter', 'think',
       '''Write a Wireshark display filter for each goal, using the lab captures: (a) every Wi-Fi deauthentication frame; (b) the BLE pairing confirm messages; (c) the Matter messages that were sent in an unsecured session; (d) the LoRaWAN frames with a frame counter of 0 or 1.''',
       '''(a) `wlan.fc.type_subtype == 0x0c`: matches packet 13 of wifi-wpa2.
(b) `btsmp.opcode == 0x03`: matches packets 7 and 8 of ble-pairing.
(c) `matter.message.session_id == 0`: packets 1 to 6 of matter-pase (after Decode As, UDP port 5540, Matter).
(d) `lorawan.fhdr.fcnt <= 1`: packets 3, 4, 6 and 7 of lorawan-join. Packet 6 is a downlink with its own counter, which is also 0; add `&& lorawan.mhdr.ftype == 2` to see uplinks only.''',
       hints=['Click a field in the middle pane: the status bar shows its filter name. Right-click and "Apply as Filter" builds the expression for you.'],
       why='''A filter is a precise question about the packet list. Being able to ask it is what turns a 50,000-packet capture into the ten packets that matter.'''),
    EX('wltest-ex-finding', 'Write one finding', 'think',
       '''You tested your own Zigbee lighting network with an 802.15.4 sniffer and found: (1) a new bulb joined while you listened, and you could decrypt the network key from the join using the publicly documented default link key; (2) a recorded "toggle" command, replayed 10 minutes later, switched a bulb. Write findings for both, using the parts in the table: title, evidence, impact, severity, fix and retest.''',
       '''Finding 1. Title: network key exposed during a join by the default link key. Evidence: the capture of the join of the new bulb, the transport-key command, and the decryption with the documented default link key. Impact: an attacker within radio range at a join can read and forge all traffic on the network; needs only a sniffer and proximity at the moment of joining. Severity: high, since it breaks the network key. Fix: use install codes or per-device link keys for every device; only enable joining for a short window the owner opens; change the network key. Retest: repeat a join; the default key must no longer decrypt the transport key.
Finding 2. Title: replayed command accepted. Evidence: capture of the original toggle (frame counter N) and of the replay 10 minutes later with the same counter, followed by the bulb switching. Impact: anyone who records a command can repeat it, for example to unlock or switch something at a chosen time; needs proximity once, then no keys. Severity: medium to high, depending on what the command controls. Fix: the device must keep the highest accepted counter per sender and drop others; check that counters are stored over power cycles; update the firmware. Retest: replay the recorded frame; the bulb must not react and the counter check must log a drop.''',
       hints=['Separate what you observed (evidence) from what it means (impact), and give the cheapest effective fix as well as the best one.'],
       why='''A finding that cannot be reproduced or acted on is noise. The structure forces you to say what you saw, how bad it is and how to know it is fixed.'''),

    CHECK('wltest-checkpoint', 'Wireless testing checkpoint',
          Q('What comes before any wireless test?', [('Buying a sniffer', False), ('Written permission with an agreed scope, dates and limits, and a plan for traffic that is not yours', True), ('Disabling the device\'s encryption', False), ('Choosing the channel', False)],
            'Radio reaches neighbours; authorisation and scope are what separate a test from an offence.'),
          Q('Wireshark shows only noise for a Zigbee capture. What should you check first?', [('The monitor', False), ('The link type of the capture file and that the right keys are entered', True), ('The IP address', False), ('The battery', False)],
            'The link type decides how each packet is parsed, and encrypted payloads need the right key in the preferences.'),
          Q('What does the replay post-dissector tell you, and what does it not?', [('That a packet is authentic', False), ('That a packet repeats a counter; it does not check the MIC, so it cannot say the packet is genuine', True), ('That the key is wrong', False), ('That the network is secure', False)],
            'A repeated counter is a replay (or a reset); authenticity needs a MIC check with the key.'),
          Q('Which command turns a hex dump back into a capture file?', [('tshark -x', False), ('text2pcap', True), ('capinfos', False), ('editcap -r', False)],
            'text2pcap reads hex dumps and writes a capture with the link type you give with -l.'),
          Q('What belongs in the "Evidence" part of a finding?', [('Your opinion', False), ('The capture file, packet numbers and field values you saw, so the maker can reproduce it', True), ('The attacker\'s name', False), ('A copy of the specification', False)],
            'Evidence is observed fact, reproducible by someone else.')),

    H2('Key terms and what comes next', 'glossary-and-the-end-of-the-section'),
    P('''You have now followed Wi-Fi, Bluetooth LE, Zigbee, Thread, Matter and LoRaWAN from the first packet to the encrypted command, with captures you can open in Wireshark and a hex viewer, scripts that verify and tamper, and a method for testing real equipment safely. The properties repeat: **who may join, how keys are made, how packets are protected, and how replay is stopped**. Once you can ask those four questions of a protocol, you can read its documentation and its captures. What is still missing is a whole case. Next: the [RF Capstone](#rf-capstone) gives you evidence from three instruments and a list of what you may look at, and asks for a report.'''),
]

terms = [
    ('post-dissector', 'a Wireshark Lua plug-in that runs after the normal dissectors and may add fields to any packet'),
    ('monitor mode', 'a Wi-Fi adapter mode that delivers every frame heard on a channel, not only frames for the adapter'),
    ('sniffer', 'a receiver that records a radio protocol into a capture file'),
    ('text2pcap', 'a Wireshark tool that builds a capture file from a hex dump'),
    ('finding', 'one reported problem, with evidence, impact, severity, fix and retest'),
    ('severity', 'how much harm a weakness could do in its actual use'),
    ('coordinated disclosure', 'telling the maker about a flaw and agreeing a time before publishing it'),
]

CHAPTER = chapter('wltest', 'Testing Wireless Security',
                  'A method for wireless security testing, the properties to check in every protocol, capture hardware and link types, Wireshark filters, hex and bit views, a Lua replay detector, and how to write up and judge findings',
                  'rfdev-nrf', 60,
                  ['Plan a wireless assessment: scope, inventory, capture, analysis, verification and report',
                   'Check the same four properties (join, keys, protection, replay) in any protocol',
                   'Find faults and threats one layer at a time',
                   'Choose capture hardware and link types, and use display filters to find the packets that matter',
                   'Move between a packet, its hex and bits, and a capture file, and use a Lua post-dissector in Wireshark',
                   'Write a finding with evidence, impact, severity, fix and retest',
                   'Judge severity from use, not from protocol names'],
                  blocks, terms, part='net', file='19e-wltest.gm', section='Wireless',
                  needs=['wireshark', 'ble', 'lowpower'],
                  summary=[
                      'A wireless test starts with written permission and a written scope. Then come inventory, capture, analysis, verification, a review of the design, and a report.',
                      'Every protocol in this part answers the same four questions: who may join, how keys are made, how packets are protected, and how replay is stopped.',
                      'Walk the layers from the radio upwards and stop at the first no. That ladder finds a fault, and the same ladder is a threat model.',
                      'The link type of a capture file tells Wireshark what the first byte of each packet is. Display filters ask precise questions. Hex, bits and a capture file are three views of the same bytes.',
                      'A Lua post-dissector can mark a packet whose counter did not go up. It does not check the MIC, so it cannot say that the packet is genuine.',
                      'A finding names the evidence, the impact, a severity judged from the use, a fix and a retest. Write what you observed, not what you assume.',
                  ])
