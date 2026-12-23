from rf import *

# Part "RF & Wireless Instruments", chapter 4 of 10. Capture: labs/wireless/wifi-beacons.pcap (tools/wireless_caps.py).
# test/wireless.py runs every `$ command` transcript in this file with a real tshark.
C = 'wifi-beacons'
CAP24 = pcap_bytes(C)[:24].hex()

blocks = [
    P('''“Supports monitor mode and injection” is printed on many adapter boxes. It sounds like a property of the hardware. For the adapter that you [took apart](#rfdev-alfa) the answer has changed from one Linux release to another while the hardware stayed the same.
    In this chapter you read a small capture as an instrument reading, first with tools and then byte by byte. You take apart the Radiotap header, the 802.11 header and the tags of a beacon, work out how much a hopping receiver must miss, and learn how to test a capability without claiming more than you saw. The frames themselves were introduced in [Wi-Fi: 802.11 and Its Security](#wifi).'''),
    permission('**Injection transmits.** Deauthentication, jamming and injection against networks you do not own can break interception, computer-misuse and interference laws. This course gives no injection steps. Test injection only on your own equipment, in a shielded or isolated room, within your country’s radio rules.'),
    no_hardware('The capture has six beacons and is small enough to read completely.'),

    H2('Three modes that sound alike', 'modes'),
    TABLE(['Mode', 'What reaches you', 'What you transmit'], [
        ['**Managed**', 'traffic for your own connection', 'normal traffic, with acknowledgements'],
        ['**Monitor**', 'every frame the radio can decode on its channel', 'nothing, if you only capture'],
        ['**Active monitor**', 'as monitor', 'the radio also acknowledges frames sent to its address'],
    ], 'What each mode means'),
    P('''**Injection** is separate again: a program hands the kernel a complete 802.11 frame to transmit. Four different questions follow. Is the mode offered? Do frames arrive? Does an injected frame leave? Does the radio acknowledge? One “yes” does not answer the others. This adapter declares active monitor, and the author of `hcxdumptool` warns against trusting that declaration [CR].'''),

    H3('Why acknowledgements cannot wait for you', 'timing'),
    P('''The last row of the table needs explaining, because it is the reason that “monitor” and “active monitor” are two features and not one. When a Wi-Fi station receives a frame addressed to it, it must answer with an acknowledgement after a pause called **SIFS**: 10 µs at 2.4 GHz and 16 µs at 5 and 6 GHz. If the answer is late, the sender assumes a loss and repeats the frame.'''),
    ASCII('''
      sender    ⟪b:█████████ data █████████⟫                     ⟪b:███ next ███⟫
      receiver                          ⟪g:██ ACK ██⟫
                                   ⟪y:│SIFS│⟫       ⟪d:│ longer pause, then a random delay │⟫
                                    ⟪y:16 µs⟫

      ⟪r:a trip over USB to your program and back takes hundreds of microseconds⟫
    '''),
    P('''No program on the computer can meet that deadline. The answer has to come from the chip or its firmware. In normal monitor mode the chip receives everything and answers nothing, which makes it a quiet listener. In active monitor mode the driver asks the firmware to keep answering for its own address. Whether that works is a question about the firmware, and `iw list` only shows what the driver believes.'''),
    H3('How one interface becomes two', 'virtual'),
    P('''mac80211 allows several **virtual interfaces** on one radio, for example a managed one for your connection and a monitor one beside it. This is convenient and has a catch. One radio has one tuner. If the managed interface is connected on channel 36, the monitor interface sees channel 36, whatever you asked for. And the chip still filters for the benefit of the connection, so you may receive much less than a dedicated monitor would. For evidence, use a spare adapter with **one** interface in monitor mode.'''),

    H2('Radiotap: the instrument’s own notes', 'radiotap'),
    P('''A frame on the air does not say how strong it was or which channel you were on. The capturing driver adds that in front, as a **Radiotap** header.'''),
    ASCII('''
      ⟪y:added by your receiver⟫      ⟪b:sent by the access point⟫
     ┌──────────────────┬──────────────────┬─────────────────────────┐
     │ ⟪y:Radiotap⟫         │ ⟪b:802.11 header⟫    │ ⟪b:beacon body⟫             │
     │ frequency, dBm   │ addresses, type  │ SSID, security (RSN)    │
     └──────────────────┴──────────────────┴─────────────────────────┘
    '''),
    P('''Open the capture. Select packet 3, then **Antenna signal** and the **RSN** tag.'''),
    WCAP(C, questions=[
        {'q': 'What is the BSSID of the 6 GHz access point?', 'ok': ['02:1a:11:00:00:03'], 'hint': 'Packet 3. In a beacon, address 2 and address 3 are both the access point. The bytes are in the hex view.'},
        {'q': 'How many different BSSIDs are in the capture?', 'ok': ['4', 'four'], 'hint': 'Six packets, but two access points appear twice.'},
        {'q': 'What signal, in dBm, does packet 5 have?', 'ok': ['-44', '-44 dBm', '44'], 'hint': 'It is the last field of the Radiotap header.'},
        {'q': 'Which SSID requires protected management frames?', 'ok': ['LabNet-6'], 'hint': 'The RSN tag says “PMF required”.'}]),
    P('''The same reading in a terminal. The columns are packet, BSSID, frequency in MHz and signal in dBm:'''),
    TERM('''
    $ tshark -r wifi-beacons.pcap -Y "wlan.fc.type_subtype == 8" -T fields -e frame.number -e wlan.bssid -e wlan_radio.frequency -e wlan_radio.signal_dbm
    1	02:1a:11:00:00:01	2437	-41
    2	02:1a:11:00:00:02	5180	-52
    3	02:1a:11:00:00:03	5955	-63
    4	02:99:99:00:00:09	2437	-78
    5	02:1a:11:00:00:01	2437	-44
    6	02:1a:11:00:00:03	5955	-66
    $ tshark -r wifi-beacons.pcap -Y "wlan.rsn.capabilities.mfpr == 1" -T fields -e frame.number -e wlan.bssid
    3	02:1a:11:00:00:03
    6	02:1a:11:00:00:03
    ''', sample=False),
    CALLOUT('why', 'One radio did not see this at one moment', 'Three different frequencies appear. A single radio listens to one channel at a time, so a capture like this comes from a receiver that hops. Any beacon sent on 5180 MHz while the radio was on 2437 MHz is missing, and nothing in the file says so. An absent frame is weak evidence.'),
    CMD('tshark beacons', 'sec-pcap', 'wireshark', 'List the access points in a saved capture: address, frequency, signal and security.', 'tshark -r FILE -Y "wlan.fc.type_subtype == 8" -T fields -e wlan.bssid -e wlan_radio.frequency -e wlan_radio.signal_dbm',
        ['Type and subtype 8 selects beacons. Print the BSSID rather than the SSID when you compare with an asset list, because anybody can use any SSID.', '**Platform.** macOS, Linux and Windows, wherever Wireshark runs. It reads a file, so no adapter is involved.'],
        flags=[('-r FILE', 'read a saved capture'), ('-Y FILTER', 'keep only matching packets'), ('-e FIELD', 'print this field')],
        examples=[('ex', 'One line for each access point', 'tshark -r wifi-beacons.pcap -Y "wlan.fc.type_subtype == 8" -T fields -e wlan.bssid | sort | uniq -c'), ('ex', 'Networks that require PMF', 'tshark -r wifi-beacons.pcap -Y "wlan.rsn.capabilities.mfpr == 1"')],
        gotchas=['Signal strength is only comparable between readings from the same adapter, antenna and position.'],
        notes=['Offline. A capture of a shared building contains other people’s networks: keep only the BSSIDs on your asset list.'], see=['tshark -T fields', 'iw set type monitor'], tags=['wifi', 'beacon', 'monitor', 'rf']),

    H2('Radiotap, byte by byte', 'tapbytes'),
    P('''Tools hide the header from you. Open it once by hand, and you will understand most of the odd readings that you meet later. These are the first 15 bytes of packet 1:'''),
    ANAT('The Radiotap header of packet 1', [('00 00', 'version 0, and one byte of padding'), ('0f 00', '**length 15**, little-endian: the 802.11 frame starts at byte 15'), ('2e 00 00 00', '**present flags**: a bit for each field that follows'), ('00', 'flags: no checksum at the end of the frame'), ('02', 'rate: 2 × 500 kb/s = 1 Mb/s'), ('85 09', 'channel frequency 0x0985 = 2437 MHz'), ('a0 00', 'channel properties: 2.4 GHz'), ('d7', '**antenna signal**: −41 dBm')]),
    P('''The clever part is the **present** word. Radiotap has dozens of possible fields, and no driver fills all of them. Each bit says whether one field is there. `0x2e` is `0010 1110`, so bits 1, 2, 3 and 5 are set. Bit 0 (a timestamp), bit 4 and bit 6 (noise) are not, and those fields simply do not exist in the packet. The fields that do exist follow in the order of their bits.'''),
    TABLE(['Bit', 'Field', 'Size', 'Aligned to', 'Meaning'], [
        ['0', 'TSFT', '8', '8', 'the radio’s microsecond clock when the frame began'],
        ['1', 'Flags', '1', '1', 'checksum present? checksum bad? short preamble?'],
        ['2', 'Rate', '1', '1', 'in units of 500 kb/s; only for old, slow rates'],
        ['3', 'Channel', '2 + 2', '2', 'frequency in MHz, then property bits'],
        ['5', 'Antenna signal', '1', '1', 'signed, in dBm'],
        ['6', 'Antenna noise', '1', '1', 'signed, in dBm; many drivers leave it out'],
        ['11', 'Antenna', '1', '1', 'which antenna; 0 is the first'],
        ['14', 'RX flags', '2', '2', 'reception problems'],
        ['19', 'MCS', '3', '1', 'rate information for 802.11n'],
        ['20', 'A-MPDU status', '8', '4', 'this frame was part of an aggregate'],
        ['21', 'VHT', '12', '2', 'rate information for 802.11ac'],
        ['23', 'HE', '12', '2', 'rate information for 802.11ax'],
        ['31', '(another word follows)', '', '', 'the present flags continue for 32 more bits'],
    ], 'The Radiotap fields you will meet most often'),
    P('''Two traps hide in this table. The first is **alignment**: a 2-byte field starts at an even position, counted from the start of the header, and a gap is filled with a padding byte. In packet 1 the rate ends at byte 9 and the channel begins at byte 10, so no padding was needed. Take the rate away, and the channel still begins at 10, after one byte of padding. The second is the **sign**: `d7` is 215 as a plain number and −41 as a signed one.'''),
    RUN('''
    FIELDS = {0: ("tsft", 8, 8), 1: ("flags", 1, 1), 2: ("rate", 1, 1), 3: ("channel", 4, 2), 4: ("fhss", 2, 1),
              5: ("signal", 1, 1), 6: ("noise", 1, 1), 11: ("antenna", 1, 1)}

    def radiotap(raw):
        size = int.from_bytes(raw[2:4], "little")
        present = int.from_bytes(raw[4:8], "little")
        if present >> 31:
            raise ValueError("more present words: not handled in this small version")
        pos, out = 8, {}
        for bit in range(31):
            if present >> bit & 1:
                if bit not in FIELDS:
                    break                                  # unknown size, so nothing after it can be found
                name, length, align = FIELDS[bit]
                pos += -pos %% align
                out[name] = raw[pos:pos + length]
                pos += length
        return size, out

    for hexa in ("%s", "%s"):
        size, f = radiotap(bytes.fromhex(hexa))
        print("length", size, "|", int.from_bytes(f["channel"][:2], "little"), "MHz |",
              int.from_bytes(f["signal"], "big", signed=True), "dBm |", f["rate"][0] / 2, "Mb/s")
    ''' % (frame(C, 1)[:15].hex(), frame(C, 3)[:15].hex())),
    P('''Look at the `break`. If the parser meets a bit whose size it does not know, it cannot find any later field, because everything after it would shift. A careful parser stops and says so. A careless one goes on and prints confident nonsense.'''),
    CALLOUT('why', 'What a dBm reading is worth', 'The number comes from the chip’s own estimate, made during the first microseconds of the frame, and passed through [firmware and driver](#rfdev-stack/traffic). Two adapters side by side can differ by 5 dB or more. Differences between readings of *one* adapter are useful. Absolute comparisons between adapters are not, unless you calibrated them against each other.'),

    H2('The 802.11 header, byte by byte', 'machdr'),
    P('''After the 15 bytes of Radiotap, the real frame begins. This is the header of the same beacon, 24 bytes:'''),
    ANAT('The 802.11 header of packet 1', [('80 00', 'frame control: type 0 (management), subtype 8 (beacon), no flags'), ('00 00', 'duration: 0 µs, nothing is reserved'), ('ff ff ff ff ff ff', 'address 1, the receiver: everybody'), ('02 1a 11 00 00 01', 'address 2, the transmitter'), ('02 1a 11 00 00 01', 'address 3: the BSSID'), ('a0 00', 'sequence control: number 10, fragment 0')]),
    P('''**Sequence control** packs two numbers into 16 bits. The low four bits are the fragment number and the high twelve are the **sequence number**, which the transmitter increases by one for each frame. That small counter is a free diagnostic tool. If you see 10, 11, 12, 15 from one station, you missed two frames. If two sources with the same address use two unrelated counters, there are probably two transmitters, which is how you found the forged frame in [Wi-Fi: 802.11 and Its Security](#wifi/capture).'''),
    P('''**Duration** is a reservation. It tells everybody how many microseconds the exchange will still take, acknowledgement included, and stations that hear it stay silent for that time. A sniffer sees the reservation even when it cannot decode the fast frame that follows.'''),
    TABLE(['Type', 'Subtype', 'First byte', 'Name', 'Usually encrypted?'], [
        ['0 management', '0 / 1', '`00` / `10`', 'association request / response', 'no'],
        ['0', '4 / 5', '`40` / `50`', 'probe request / response', 'no'],
        ['0', '8', '`80`', 'beacon', 'no'],
        ['0', '10 / 12', '`a0` / `c0`', 'disassociation / deauthentication', 'yes, if PMF is used'],
        ['0', '11', '`b0`', 'authentication', 'no'],
        ['0', '13', '`d0`', 'action', 'partly, if PMF is used'],
        ['1 control', '11 / 12 / 13', '`b4` / `c4` / `d4`', 'RTS / CTS / acknowledgement', 'never'],
        ['1', '8 / 9', '`84` / `94`', 'block acknowledgement request / answer', 'never'],
        ['2 data', '0 / 8', '`08` / `88`', 'data / QoS data', 'yes'],
        ['2', '4 / 12', '`48` / `c8`', 'null data: no contents, only the power-saving flag', 'nothing to encrypt'],
    ], 'Frame types by their first byte'),
    P('''This table shows what a passive listener learns even from a perfectly protected network: which stations exist, which vendor made them (unless the address is random), when they sleep, how much they send and when. Encryption protects contents, not the fact of communication. [Capture and Traffic Analysis](#capture/metadata) called this metadata.'''),

    H2('The tags of a beacon', 'tags'),
    P('''The body of a beacon begins with 12 fixed bytes: an 8-byte clock, the beacon interval and the capability bits. After that comes a list of **information elements**, also called tags. Each one has a number, a length and that many bytes of value. A real access point sends twenty or more:'''),
    TABLE(['Number', 'Element', 'What an analyst reads from it'], [
        ['0', 'SSID', 'the name; length 0 means “hidden”, which hides nothing useful'],
        ['1, 50', 'supported rates', 'whether very old devices are still allowed'],
        ['3', 'channel (2.4 GHz)', 'the real channel, even when you hear the beacon on the neighbouring one'],
        ['5', 'traffic map (TIM)', 'which sleeping stations have waiting data'],
        ['7', 'country', 'the country rules the access point follows'],
        ['11', 'load', 'number of stations and how busy the channel is, in the access point’s opinion'],
        ['45, 61', '802.11n', 'width and the secondary channel'],
        ['48', '**RSN**', 'ciphers, authentication and management frame protection'],
        ['191, 192', '802.11ac', 'channels of 80 MHz and more'],
        ['201', 'reduced neighbour report', 'other radios of the same access point, 6 GHz included'],
        ['221', 'vendor-specific', 'WPS, vendor extensions; the first three bytes name the vendor'],
        ['255', 'extension', 'one more number follows: 35 is 802.11ax, 36 its operation details'],
    ], 'Information elements worth knowing'),
    P('''The list is a chain. To find element 48, you must walk over all the elements before it, jumping by each length. This parser reads the real beacon from packet 3:'''),
    RUN('''
    beacon = bytes.fromhex("%s")

    CIPHER = {2: "TKIP", 4: "CCMP-128", 8: "GCMP-128", 9: "GCMP-256"}
    AKM = {1: "802.1X", 2: "PSK", 6: "PSK-SHA256", 8: "SAE", 24: "SAE (group-dependent hash)"}

    def elements(body):
        while len(body) >= 2:
            number, size = body[0], body[1]
            if 2 + size > len(body):
                raise ValueError("element runs past the end")
            yield number, body[2:2 + size]
            body = body[2 + size:]

    def suites(raw):
        count = int.from_bytes(raw[:2], "little")
        return [raw[2 + 4 * i + 3] for i in range(count)], raw[2 + 4 * count:]

    tap = int.from_bytes(beacon[2:4], "little")
    body = beacon[tap + 24 + 12:]
    for number, value in elements(body):
        if number == 0:
            print("SSID    :", value.decode())
        if number == 48:
            pairwise, rest = suites(value[6:])
            akms, rest = suites(rest)
            caps = int.from_bytes(rest[:2], "little")
            print("group   :", CIPHER[value[5]])
            print("pairwise:", ", ".join(CIPHER[x] for x in pairwise))
            print("login   :", ", ".join(AKM[x] for x in akms))
            print("PMF     :", "required" if caps & 0x40 else "capable" if caps & 0x80 else "off")
    ''' % frame(C, 3).hex()),
    P('''That is a complete security audit of one access point in thirty lines, made from a frame that it sends to everybody about ten times a second. Nothing was transmitted and nothing was broken into. Compare it with packet 2, where the login list has two entries, PSK and SAE. This is **transition mode**: new devices use WPA3, old ones still use WPA2, and the network is only as strong as [the weaker of the two](#wifi/wpa3).'''),
    TERM('''
    $ tshark -r wifi-beacons.pcap -Y "wlan.bssid == 02:1a:11:00:00:02" -T fields -e wlan.ssid -e wlan.rsn.akms.type
    4c61624e65742d35	2,8
    ''', sample=False),
    P('''The first column is the SSID in hex, as some versions of tshark print it, because an SSID is allowed to hold any 32 bytes and not only text. `4c 61 62 4e 65 74 2d 35` is `LabNet-5`. The second column lists the login types: 2 is PSK and 8 is SAE.'''),

    H2('Ignore what is not yours', 'scope'),
    P('''Packet 4 is `NextDoor`. Your radio could not avoid hearing it. Your report can avoid naming it. Compare every BSSID with a list of authorised assets, and discard the rest before you analyse anything.'''),
    RUN('''
    allowed = {"02:1a:11:00:00:01", "02:1a:11:00:00:02", "02:1a:11:00:00:03"}
    heard = [("02:1a:11:00:00:01", -41), ("02:1a:11:00:00:02", -52),
             ("02:1a:11:00:00:03", -63), ("02:99:99:00:00:09", -78)]

    mine = [(bssid, dbm) for bssid, dbm in heard if bssid in allowed]
    for bssid, dbm in mine:
        print(bssid, dbm, "dBm")
    print("discarded:", len(heard) - len(mine))
    '''),

    H2('How much does a hopping receiver miss?', 'hopping'),
    P('''One radio hears one channel. To survey a band, the tool changes channel every fraction of a second. This is a **sampling** problem, like an opinion poll, and you can calculate its weakness instead of guessing.
    Suppose 24 channels and 250 ms on each. One round takes 6 seconds. On any single channel you listen 4 per cent of the time. An access point beacons about ten times a second, so you hear it two or three times in every visit, and you will find every access point in range. But a single frame, such as a sensor reporting once a minute, is heard with a chance of 4 per cent.'''),
    RUN('''
    def seen(channels, dwell_ms, events, minutes=5):
        # chance of catching at least one of `events` single frames spread over the time
        share = 1 / channels
        return 1 - (1 - share) ** events

    print("channels  share of time  one frame  ten frames  one hundred")
    for channels in (1, 3, 13, 24, 60):
        row = [seen(channels, 250, n) for n in (1, 10, 100)]
        print(f"{channels:8} {1 / channels:13.1%} {row[0]:10.0%} {row[1]:11.0%} {row[2]:12.0%}")

    beacons = 250 / 102.4
    print(f"beacons in one 250 ms visit: {beacons:.1f}")
    '''),
    P('''Two rules follow. **Survey by hopping, then investigate on a fixed channel.** Hopping answers “what exists here?”. It cannot answer “what happened?”. And never use a hopping capture as proof that something did *not* happen. If a four-way handshake or a deauthentication matters to your case, the receiver must have been sitting on that channel all the time.'''),
    TABLE(['Reason a frame is missing', 'Can you see it in the file?', 'What helps'], [
        ['Tuned to another channel', 'no', 'a fixed channel; more receivers'],
        ['Too weak, or sent too fast for your position', 'partly: you see the acknowledgement but not the data', 'move closer; read the sequence numbers'],
        ['Collision at your antenna', 'partly: gaps in the sequence numbers', 'a second position'],
        ['Sent with more streams or a newer standard than your receiver has', 'no', 'a receiver at least as modern as the network'],
        ['Dropped by the driver, USB or a full buffer', 'partly: tcpdump reports “packets dropped by kernel”', 'a capture filter; a faster disk; a better port'],
        ['Removed by your own filter', 'no', 'save everything first and filter a copy'],
    ], 'Six ways to miss a frame'),
    H3('Measure your own loss', 'loss'),
    P('''Sequence numbers turn “it seems complete” into a figure. Take the numbers from one transmitter, look at the gaps, and remember that the counter returns to 0 after 4095:'''),
    RUN('''
    def missing(numbers):
        lost = 0
        for a, b in zip(numbers, numbers[1:]):
            step = (b - a) % 4096
            if step == 0:
                continue                       # a retry repeats the number
            lost += step - 1
        return lost

    heard = [4090, 4091, 4093, 4093, 4094, 1, 2, 3, 6]
    lost = missing(heard)
    total = len(set(heard)) + lost
    print("heard", len(set(heard)), "lost", lost, "of", total, f"= {lost / total:.0%} loss")
    '''),
    P('''Real stations keep separate counters for the priority classes of data frames, so count beacons, or one class at a time. A capture that states “loss about 4 per cent on the access point’s beacons” is far more useful than one that says nothing.'''),

    H2('Capability belongs to a kernel', 'regression'),
    P('''In December 2025 users reported that monitor mode with the `mt7921u` driver failed on Linux 6.18 [CR]. Discussion on the public lists traced capture and injection failures to a change in `mac80211` (commit `0a44dfc07074`, “simplify non-chanctx drivers”). A **channel context** is how mac80211 records which channel a radio is using, and monitor mode lost track of it for drivers such as this one [CR].'''),
    TABLE(['Question', 'What the sources say'], [
        ['When did the change arrive?', 'they disagree: one vulnerability record says Linux 6.9, a driver developer’s issue lists 6.13 and later'],
        ['Is it fixed?', 'yes, from Linux 7.2 on: there the injection path in [`tx.c`](https://github.com/torvalds/linux/blob/v7.2/net/mac80211/tx.c) looks for a channel context itself when the monitor interface has none. The long-term kernels 6.12 and 6.18 did not have this on 22 December 2026 [DS: Linux source]'],
        ['Does injection work?', 'a distributor reported failure on 6.17 and recommended passive monitoring only. In July 2026 [a tester reported success](https://ratatoskr.run/linux-wireless/2026/07/17196754) with this very adapter, on a 6.19 kernel with the repair added by hand'],
        ['Will it work for you?', '[LD]: test your exact kernel and firmware'],
    ], 'Community reports [CR], unless another source is named; neither Alfa nor MediaTek has confirmed them'),
    P('''Do not memorise the version numbers. They will be out of date. Keep the habit: every capability claim names the kernel, the firmware build and the date of the test.'''),
    ASCII('''
      ⟪d:declared⟫       iw lists the mode                    ⟪d:read-only⟫
          │
          ▼
      ⟪b:receives⟫       your own beacons arrive, and        ⟪d:passive⟫
          │          their count is plausible
          ▼
      ⟪g:repeatable⟫     a second capture agrees             ⟪d:passive⟫
          │
          ▼
      ⟪r:transmits⟫      isolated lab, own equipment only    ⟪r:active⟫
    '''),
    P('''An access point usually sends a beacon every 102.4 ms, a little under ten a second. If you sit on your own access point’s channel for 60 seconds, expect up to about 586. Receiving 500 is a working receiver in a busy room. Receiving none, next to the access point, is a finding about your instrument.'''),
    CMD('iw set type monitor', 'net-rf', 'Linux', 'Put a spare Wi-Fi interface into monitor mode on one channel, for passive capture.', 'sudo iw dev IFACE set type monitor',
        ['Take the interface down, change its type, bring it up and choose one channel. `wlan1` stands for the spare adapter: use the name `iw dev` prints, not the interface that carries your connection.',
         '**Platform.** Linux only. macOS offers monitor capture on its built-in Wi-Fi through its own tools, not for this adapter. In a virtual machine, pass the USB device through.'],
        examples=[('ex', 'Listen on channel 36', 'sudo ip link set wlan1 down\nsudo iw dev wlan1 set type monitor\nsudo ip link set wlan1 up\nsudo iw dev wlan1 set channel 36\niw dev wlan1 info'),
                  ('ex', 'Capture 60 seconds and hash the file', 'sudo tcpdump -i wlan1 -w beacons.pcap -G 60 -W 1 "type mgt subtype beacon"\nsha256sum beacons.pcap'),
                  ('ex', 'Put it back', 'sudo ip link set wlan1 down\nsudo iw dev wlan1 set type managed\nsudo ip link set wlan1 up')],
        gotchas=['NetworkManager may take the interface back. Tell it to ignore the spare adapter first.', 'The commands can succeed while no frames arrive. On affected kernels that is the reported fault.'],
        notes=['**Authorisation.** Capture only your own network, or one you have written permission to monitor. Capturing is passive; do not add injection.'], see=['iw list', 'iw reg get', 'tshark beacons', 'tcpdump'], tags=['sudo', 'wifi', 'monitor', 'capture', 'alfa', 'rf']),
    CMD('hcxdumptool -L', 'net-rf', 'Linux', 'List Wi-Fi interfaces and the modes their drivers claim.', 'hcxdumptool -L',
        ['Used here only for its inventory: which interfaces exist and whether monitor and active monitor are claimed.', '**Platform.** Linux. Flags have changed between releases, so check `hcxdumptool --help` first.'],
        examples=[('ex', 'Inventory only', 'hcxdumptool -L')],
        gotchas=['The tool warns that a claimed active monitor mode is not to be trusted.'],
        notes=['**Authorisation.** Listing is read-only. Without `-L` this program can transmit and provoke other devices. That is outside this course: do not run it near networks you do not own.'], see=['iw list'], tags=['wifi', 'monitor', 'rf']),

    H2('The file and its filters', 'files'),
    P('''A capture file does not say “Wi-Fi” in words. Its header contains a number, the **link type**, that tells the reader how to interpret the first byte of every packet. Choosing the wrong one gives a file full of nonsense, and knowing them explains several mysteries:'''),
    TABLE(['Link type', 'Name', 'First bytes of each packet', 'You get it from'], [
        ['1', 'Ethernet', 'destination address', 'a normal interface, Wi-Fi included'],
        ['105', '802.11', 'frame control', 'some drivers; no signal information'],
        ['**127**', '802.11 with Radiotap', 'Radiotap version, then its length', 'a monitor interface on Linux'],
        ['195 / 230', '802.15.4 with / without checksum', 'frame control', 'Zigbee and Thread sniffers'],
        ['256', 'Bluetooth LE with radio information', 'radio channel', 'Bluetooth sniffers'],
        ['270', 'LoRaTap', 'version, then its length', 'LoRa receivers'],
    ], 'Link types used by the captures in this book'),
    RUN('''
    header = bytes.fromhex("%s")

    magic = header[:4].hex()
    order = "little" if magic == "d4c3b2a1" else "big"
    major, minor = (int.from_bytes(header[i:i + 2], order) for i in (4, 6))
    limit = int.from_bytes(header[16:20], order)
    link = int.from_bytes(header[20:24], order)
    print("pcap", f"{major}.{minor}", "| byte order:", order)
    print("snapshot length:", limit)
    print("link type:", link, "(802.11 with Radiotap)" if link == 127 else "")
    ''' % CAP24),
    P('''The **snapshot length** is worth a glance too. If somebody captured with a small limit to save space, every longer packet was cut, and the missing part cannot be recovered. [Capture and Traffic Analysis](#capture/files) covers files in general.'''),
    H3('Capture filters for 802.11', 'capfilters'),
    P('''Two filter languages are in use, and they are easy to confuse. A **capture filter** (BPF) runs in the kernel before the file is written, and what it rejects is gone. A **display filter** runs in Wireshark on a finished file and loses nothing.'''),
    TABLE(['You want', 'Capture filter (tcpdump, dumpcap)', 'Display filter (Wireshark, tshark)'], [
        ['Beacons', '`type mgt subtype beacon`', '`wlan.fc.type_subtype == 8`'],
        ['Everything except beacons', '`not type mgt subtype beacon`', '`!(wlan.fc.type_subtype == 8)`'],
        ['One access point', '`wlan addr3 02:1a:11:00:00:01`', '`wlan.bssid == 02:1a:11:00:00:01`'],
        ['One transmitter', '`wlan addr2 02:1a:11:00:00:01`', '`wlan.ta == 02:1a:11:00:00:01`'],
        ['The four-way handshake', '`ether proto 0x888e`', '`eapol`'],
        ['Protected frames', '`wlan[1] & 0x40 != 0`', '`wlan.fc.protected == 1`'],
        ['Retries', '`wlan[1] & 0x08 != 0`', '`wlan.fc.retry == 1`'],
    ], 'The same question in two languages'),
    P('''`wlan[1]` means “byte 1 of the 802.11 header”, the flags byte of frame control. The filter compiler knows about Radiotap and reads its length first, so the offset is right even though Radiotap varies. For lab work, capture everything on your own channel and filter afterwards. For a capture near other people’s networks, use a capture filter for *your* BSSID, so that their traffic is never written to your disk. The technical choice is also a privacy choice.'''),
    TERM('''
    $ tshark -r wifi-beacons.pcap -Y "wlan.ta == 02:1a:11:00:00:01" -T fields -e frame.number -e wlan.seq -e radiotap.dbm_antsignal
    1	10	-41
    5	11	-44
    ''', sample=False),
    P('''Sequence numbers 10 and 11: the two beacons are neighbours. From this access point, this file has lost nothing in between.'''),

    H2('What injection is, technically', 'injection'),
    P('''You should understand the feature even though this course does not use it, because you must be able to judge claims about it. A program writes a buffer to the monitor interface: a small Radiotap header (this time with *requests*, such as a rate) followed by a complete 802.11 frame. The path is the reverse of receiving:'''),
    ASCII('''
      program ──▶ packet socket ──▶ ⟪b:mac80211⟫ ──▶ ⟪g:mt7921u⟫ ──▶ ⟪y:firmware⟫ ──▶ air
                                       │            │             │
                                 ⟪d:which channel⟫  ⟪d:builds the⟫   ⟪d:may refuse, rewrite⟫
                                 ⟪d:context?⟫       ⟪d:descriptor⟫   ⟪d:or delay the frame⟫
    '''),
    P('''Each arrow can fail silently. The write to the socket succeeds as soon as mac80211 has accepted the frame, so a program’s message “sent 100 packets” proves nothing about the air. The only valid test is a **second receiver**, on the same channel, in a shielded or isolated place, that counts what arrived. The regression described above broke the second arrow.
    Defenders meet the other side of it: forged management frames. The answer is [protected management frames](#wifi/pmf), which make a receiver ignore a deauthentication that does not carry a valid integrity code. That is why the audit above looks at the PMF bits first.'''),
    TABLE(['Legitimate use', 'Why it needs injection', 'Where it belongs'], [
        ['Testing whether your access point ignores forged management frames', 'it must receive one', 'your own equipment, isolated, with written permission'],
        ['Driver development', 'to exercise the transmit path', 'a laboratory, often with cables and attenuators instead of antennas'],
        ['Measuring range or loss with a pair of your own radios', 'to send known test frames', 'your own channel, at legal power'],
    ], 'When somebody really needs it'),

    H2('The access point nobody can see', 'case'),
    P('''Your team installs a 6 GHz access point. The adapter hears nothing. Someone writes “AP faulty” in the ticket. Work through the possibilities in the order that costs least, and write down the evidence at each step:'''),
    TABLE(['Check', 'Evidence', 'If it fails'], [
        ['May this computer listen there?', '`iw reg get`, `iw list`', 'a country or driver limit; the access point is untested'],
        ['Is the driver healthy?', 'kernel version, firmware lines in `dmesg`', 'record the versions and test another kernel'],
        ['Does the receiver work at all?', 'beacons from a known 2.4 GHz access point', 'an instrument fault'],
        ['Is it on the right channel, near enough?', '`iw dev`, distance', 'move or retune'],
        ['Does a different receiver hear it?', 'a second capture', 'now the access point is a reasonable suspect'],
    ], 'From cheap checks to expensive conclusions'),

    H2('A report somebody can repeat', 'blueprint'),
    OL('**Observe.** Save `uname -r`, `lsusb`, `iw list`, `iw reg get` and the firmware lines.', '**Capture.** One channel, a fixed time, passive. Hash the file at once.', '**Decode.** Record the tshark version and the filter.', '**Interpret.** Keep only authorised BSSIDs.', '**Validate.** Repeat with another adapter or kernel and compare the counts.', '**Report.** Scope, permission, versions, hashes, findings and limits.'),
    TABLE(['Symptom', 'Likely cause', 'Next step'], [
        ['No Wi-Fi interface', 'firmware missing', 'install your distribution’s firmware package [CR]'],
        ['Interface resets under active use', 'driver or USB trouble', 'stay passive; try another port or cable [CR]'],
        ['Monitor mode set, no frames', 'wrong channel, or the kernel fault', 'test a known access point, then another kernel [CR] [LD]'],
        ['6 GHz channels disabled', 'regulatory domain', 'accept the limit and report it [LD]'],
    ], 'When it goes wrong'),

    H2('Practice', 'practice'),
    EX('rfdev-wifimon-ex-pmf', 'Read the PMF bits', 'py',
       '''The last two bytes of the RSN tag are a little-endian number. Bit 7 (`0x80`) means *capable* of protected management frames and bit 6 (`0x40`) means *required*. Write `pmf(caps)` that returns `"required"`, `"capable"` or `"off"`. Required wins. Print the result for `0x0080` and `0x00c0`.''',
       '''
       def pmf(caps):
           if caps & 0x40:
               return "required"
           return "capable" if caps & 0x80 else "off"

       print(pmf(0x0080), pmf(0x00c0))
       ''',
       hints=['Use `&` to test one bit, and test the stronger claim first.'],
       why='“Capable” still allows a client without protection. Only “required” supports the statement that every client is protected.',
       starter='def pmf(caps):\n    return "off"',
       check='''
       assert pmf(0x0080) == "capable"
       assert pmf(0x00c0) == "required"
       assert pmf(0x0000) == "off"
       assert pmf(0x000c) == "off", "Other bits have other meanings"
       '''),
    EX('rfdev-wifimon-ex-radiotap', 'Find the end of the Radiotap header', 'py',
       '''Radiotap headers vary in length. Bytes 2 and 3 hold the length, little-endian. Write `split_radiotap(packet)` that returns `(header, frame)`. Raise `ValueError` if the packet has fewer than 4 bytes or is shorter than the length it declares.''',
       '''
       def split_radiotap(packet):
           if len(packet) < 4:
               raise ValueError("too short")
           size = int.from_bytes(packet[2:4], "little")
           if size < 4 or size > len(packet):
               raise ValueError("bad length")
           return packet[:size], packet[size:]

       header, frame = split_radiotap(bytes.fromhex("%s"))
       print(len(header), hex(frame[0]))
       ''' % frame(C, 1)[:39].hex(),
       hints=['`int.from_bytes(packet[2:4], "little")` reads the length.'],
       why='A decoder that assumes 8 bytes works on the capture in [the Wi-Fi chapter](#wifi) and fails on this one. Trust the length field, but check it.',
       starter='def split_radiotap(packet):\n    return packet[:8], packet[8:]',
       check='''
       assert split_radiotap(bytes([0, 0, 8, 0, 0, 0, 0, 0, 0x80])) == (bytes([0, 0, 8, 0, 0, 0, 0, 0]), b"\\x80")
       h, f = split_radiotap(bytes([0, 0, 15, 0]) + bytes(11) + b"\\x80\\x00")
       assert len(h) == 15 and f == b"\\x80\\x00"
       for bad in (b"", b"\\0\\0", bytes([0, 0, 99, 0, 1]), bytes([0, 0, 0, 0, 1])):
           try:
               split_radiotap(bad)
           except ValueError:
               continue
           raise AssertionError("Raise ValueError for " + repr(bad))
       '''),
    EX('rfdev-wifimon-ex-claim', 'Rewrite the sales sentence', 'think',
       '''Your adapter lists monitor mode on Linux 6.12.28. In 60 seconds you received 540 beacons from your own access point. You did not test injection. Replace “supports monitor mode and injection” with sentences you can defend.''',
       '''On Linux 6.12.28, with the firmware build recorded in the attached dmesg output, the adapter received 540 beacons from lab-ap-2g in 60 seconds in monitor mode (about 586 were expected). Injection was not tested. The result applies to this kernel and firmware only.''',
       hints=['Name the build, the count and the thing you did not do.'],
       why='A reader can repeat this, and can see at once that a kernel upgrade makes it out of date.'),
    EX('rfdev-wifimon-ex-elements', 'Find one element', 'py',
       '''Write `element(body, number)` for a list of information elements: one byte number, one byte length, then the value. Return the value of the first element with that number, or `None`. Raise `ValueError` if an element runs past the end.''',
       '''
       def element(body, number):
           pos = 0
           while pos + 2 <= len(body):
               kind, size = body[pos], body[pos + 1]
               if pos + 2 + size > len(body):
                   raise ValueError("element runs past the end")
               if kind == number:
                   return body[pos + 2:pos + 2 + size]
               pos += 2 + size
           return None
       ''',
       hints=['Check the length before you compare the number, so that a damaged element is never returned.'],
       why='Searching the bytes for `30` instead of walking the chain finds a `30` inside somebody’s SSID sooner or later.',
       starter='def element(body, number):\n    at = body.find(bytes([number]))\n    return body[at + 2:] if at >= 0 else None',
       check='''
       _b = bytes.fromhex("0003" "304142" "030106" "3002" "0100")
       assert element(_b, 0) == b"0AB" and element(_b, 3) == b"\\x06"
       assert element(_b, 48) == b"\\x01\\x00", "The SSID contains the byte 0x30 too"
       assert element(_b, 7) is None
       try:
           element(bytes.fromhex("0005" "4142"), 0)
       except ValueError:
           pass
       else:
           raise AssertionError("Reject an element that is cut off")
       '''),
    EX('rfdev-wifimon-ex-loss', 'Count what you missed', 'py',
       '''Write `loss(numbers)` for the sequence numbers of one transmitter in the order received. The counter goes from 0 to 4095 and starts again. A repeated number is a retry. Return `(received, missing)`, where `received` counts different frames.''',
       '''
       def loss(numbers):
           if not numbers:
               return (0, 0)
           received, missing = 1, 0
           for a, b in zip(numbers, numbers[1:]):
               step = (b - a) % 4096
               if step:
                   received += 1
                   missing += step - 1
           return (received, missing)
       ''',
       hints=['`(b - a) % 4096` handles the return to zero.', 'A step of 1 means nothing was missed.'],
       why='With this figure beside your result, a reader can judge whether an absent frame means anything.',
       starter='def loss(numbers):\n    return (len(numbers), 0)',
       check='''
       assert loss([10, 11, 12]) == (3, 0)
       assert loss([10, 10, 13]) == (2, 2)
       assert loss([4094, 4095, 0, 2]) == (4, 1)
       assert loss([]) == (0, 0) and loss([7]) == (1, 0)
       '''),
    EX('rfdev-wifimon-ex-type', 'Name a frame from its first byte', 'py',
       '''Write `frame_type(first)` for the first byte of an 802.11 header. Return a pair: the type as `"management"`, `"control"`, `"data"` or `"extension"`, and the subtype as a number. Bits 2 and 3 are the type and bits 4 to 7 the subtype.''',
       '''
       def frame_type(first):
           names = ("management", "control", "data", "extension")
           return names[first >> 2 & 3], first >> 4
       ''',
       hints=['Shift right by two and keep two bits with `& 3`.'],
       why='The type sits in the middle of the byte, which is why the hex values in the table look irregular.',
       starter='def frame_type(first):\n    return "management", first',
       check='''
       assert frame_type(0x80) == ("management", 8)
       assert frame_type(0xD4) == ("control", 13)
       assert frame_type(0x88) == ("data", 8)
       assert frame_type(0xC0) == ("management", 12)
       '''),

    CHECK('rfdev-wifimon-checkpoint', 'Capture and claims',
          Q('Who writes the signal strength in a Radiotap header?', [('The access point', False), ('The capturing receiver', True), ('Wireshark, when it opens the file', False)], 'It is metadata from your own radio, so it changes when you move.'),
          Q('Why might injection work on one Linux release and fail on the next?', [('The antenna wears out', False), ('The path through mac80211 and the driver changed', True), ('Wi-Fi 6 forbids it', False)], 'Capability is a property of hardware, firmware and kernel together.'),
          Q('A Radiotap parser meets a present bit that it does not know. What should it do?', [('Skip one byte and go on', False), ('Stop reading fields, because it cannot know where the next one starts', True), ('Report a signal of 0 dBm', False)], 'The size of an unknown field is unknown.'),
          Q('You hop over 24 channels and see no deauthentication frame. What may you conclude?', [('None was sent', False), ('Very little: you listened to each channel about 4 per cent of the time', True), ('PMF is enabled', False)], 'Hopping finds things that repeat. It cannot exclude single events.'),
          Q('Why must the acknowledgement come from the chip and not from your program?', [('It is due after 10 or 16 microseconds', True), ('Programs may not send frames', False), ('It is encrypted', False)], 'A trip over USB takes far longer.'),
          Q('A beacon lists login types PSK and SAE. What does that mean?', [('WPA3 only', False), ('Transition mode: WPA2 clients are still accepted', True), ('No password', False)], 'The weaker method is still available.'),
          Q('Your capture contains a neighbour’s network. What do you do?', [('Report it as a finding', False), ('Leave it out and discard its data', True), ('Test its password', False)], 'It is outside the scope.'),
          Q('Your 6 GHz capture is empty. What do you check first?', [('Whether this computer is allowed and able to listen there', True), ('Whether the access point is broken', False), ('Whether 6 GHz exists', False)], 'Test the instrument before the network.')),

    H2('Glossary and next steps'),
    P('''You know what a Wi-Fi adapter hears, what it misses and what it only claims. Next: [Bluetooth and Bluetooth Low Energy](#ble) moves to devices with a tiny battery, no screen and no keyboard for a password. A Wi-Fi adapter hides the radio signal below its frames. [SDR Fundamentals](#sdr-basics) shows that level, the samples.'''),
]

CHAPTER = chapter('rfdev-wifimon', 'Capture, Monitor Mode and Injection: Capabilities and Limits',
                  'Read a beacon capture as an instrument reading, test what an adapter really does on your kernel, and write claims that survive review',
                  'rfdev-stack', 120,
                  ['Tell managed, monitor and active monitor mode and injection apart', 'Decode a Radiotap header, an 802.11 header and the tags of a beacon by hand', 'Calculate what a hopping receiver misses, and measure loss from sequence numbers', 'Choose between capture and display filters', 'Explain why capture and injection depend on the kernel', 'Write a capture report with versions, hashes, scope and limits'],
                  blocks, [('active monitor', 'a monitor mode in which the radio also acknowledges frames sent to its address'), ('channel context', 'mac80211’s record of the channel a radio is using; often written chanctx'), ('Radiotap', 'receiver notes such as frequency and signal, stored in front of each captured frame'),
                           ('injection', 'handing the kernel a complete 802.11 frame to transmit'), ('regression', 'something that used to work and was broken by a later change'), ('information element', 'a numbered field with a length in a management frame; also called a tag'), ('sequence number', 'a 12-bit counter in each 802.11 frame, increased by the transmitter'),
                           ('SIFS', 'the shortest pause in Wi-Fi, 10 or 16 µs, before an acknowledgement'), ('link type', 'the number in a capture file that says how each packet begins'), ('snapshot length', 'the largest number of bytes stored for each packet'), ('dwell time', 'how long a hopping receiver stays on one channel'), ('transition mode', 'a network that accepts both WPA2 and WPA3 clients')],
                  part='rf', file='92b-rfdev-wifimon.gm')
