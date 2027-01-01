from lib import *
import base64
import hashlib
import os
from wl import *

# Bluetooth and Bluetooth Low Energy, from the radio to an encrypted command. Capture: labs/wireless/ble-pairing.pcap.
# The pairing confirm function c1 and the session key are checked against the Bluetooth Core specification samples in test/wireless.py,
# the second hopping rule against its sample values in test/rf.py.
C = 'ble-pairing'
HDRS = ', '.join('(%d, 0x%02x, %d)' % (n, frame(C, n)[14], frame(C, n)[15]) for n in range(5, 13))
CLASSIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'labs', 'ble')
SPEC = 'https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/'


def shipped(name):
    with open(os.path.join(CLASSIC, name), 'rb') as f:
        data = f.read()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


blocks = [
    P('''[Capture, Monitor Mode and Injection](#rfdev-wifimon) ended with a hopping Wi-Fi adapter that could miss a single frame. Next come radios that a phone uses for watches, locks and sensors.
    **Bluetooth** is the wireless link between a phone and its watch, headphones, car, lock, thermostat and a hundred smaller things. Two quite different radios share the name. **Bluetooth Classic (BR/EDR)**, Basic Rate and Enhanced Data Rate, streams audio and files over a continuous connection. **Bluetooth Low Energy (BLE)**, added in 2010 as part of Bluetooth 4.0, is built for devices that send a few bytes now and then and must run for years on a coin cell. Most new devices, and nearly everything in the smart-home and wearable world, speak BLE, so this chapter follows BLE from the first advertisement to an encrypted command, using a capture of a made-up smart lock. [Bluetooth Classic](#ble/bredr) follows the pairing story.
    The security questions are the ones from [Wi-Fi](#wifi), in a harder setting: how does a device with **no screen and no keyboard** agree a secret with a phone, how do keys survive between visits, and how does the link detect tampering and replay?'''),
    CALLOUT('warn', 'Only test what is yours',
            'The capture in this chapter is made up. If you later look at real Bluetooth devices, use your own, in your own space. Interfering with, tracking or connecting to other people\'s devices is illegal in most places. Real BLE sniffing needs special hardware (a Bluetooth LE sniffer dongle) and, for connections, catching the connection request on air, which is why captures of other people\'s sessions are rare and are not what this chapter is about.'),

    H2('Bluetooth Classic and Low Energy: two radios, one name', 'family'),
    TABLE(['', 'Bluetooth Classic (BR/EDR)', 'Bluetooth Low Energy'], [
        ['Radio', '79 channels, 1 MHz wide, hopping about 1600 times a second', '40 channels, 2 MHz wide: 3 for advertising, 37 for data'],
        ['Use', 'continuous streams: audio, file transfer', 'short, occasional messages; sensors, locks, trackers'],
        ['Discovery', 'inquiry and paging', '**advertising** and scanning'],
        ['Key agreement', 'Secure Simple Pairing (elliptic-curve Diffie-Hellman)', 'LE legacy pairing, or **LE Secure Connections** (elliptic-curve Diffie-Hellman, P-256)'],
        ['Link encryption', 'E0 stream cipher (old) or AES-CCM (Secure Connections)', 'AES-128 CCM'],
    ], 'The two Bluetooth radios'),
    P('''A phone contains both. Inquiry asks which devices are near, and paging calls one of them. Most of this chapter is about BLE. [Classic](#ble/bredr) follows LE pairing, and its weaknesses are in [the table](#ble/weak).'''),

    H2('The BLE stack', 'stack'),
    P('''You press “unlock” on a phone. The word is six letters long. What crosses the air is more than four times as many bytes, on a channel that nobody chose by hand, inside a packet that was numbered, checked, encrypted and acknowledged. Each of these jobs belongs to a **layer**, and each layer is a place where something can be measured, can fail, or can be attacked.'''),
    P('''A BLE device is a **controller** (the radio and the link layer, usually one chip) and a **host** (everything above it, often on a phone\'s main processor) that talk through the **Host Controller Interface (HCI)**. There is no network layer: a BLE connection is one hop. Each layer has a job, and each shows up in a capture as its own protocol:'''),
    ASCII('''
      ⟪b:GAP⟫    Generic Access Profile      who is visible, who may connect, which security level is needed
      ⟪b:GATT⟫   Generic Attribute Profile   services and characteristics ("battery level", "lock state")
      ⟪b:ATT⟫    Attribute Protocol          read, write, notify on numbered attributes
      ⟪g:SMP⟫    Security Manager Protocol   pairing and key distribution  ⟪y:(L2CAP channel 6)⟫
      ⟪b:L2CAP⟫  Logical Link Control        multiplexes channels over the link; ATT is channel 4
      ──────────────────────────────  ⟪d:HCI: host to controller (some captures are taken here)⟫  ──────────
      ⟪g:LL⟫     Link Layer                  advertising, connections, channel hopping, CRC, encryption
      ⟪d:PHY⟫    Physical layer              2.4 GHz radio: LE 1M, 2M or Coded
    '''),
    P('''**LE Coded** is a slower way to send, with error correction and longer range. The next section compares the PHYs.'''),
    P('''The capture below is taken **at the link layer** (Wireshark link type 256, "Bluetooth LE Link Layer with a pseudo-header"), the way a sniffer dongle records what is on the air. The **pseudo-header** (10 bytes before the link-layer packet) is capture metadata, like Radiotap in [the Wi-Fi chapter](#wifi): the radio channel, signal strength, the access address the sniffer followed, and flags saying the packet was **dewhitened** (unscrambled: whitening mixes the bits so the radio does not see long runs of 0 or 1) and its CRC checked.'''),

    H2('The radio: four ways to send', 'ble-phy'),
    P('''BLE sends its bits as [GFSK](#sdr-signals/demod): a little above the centre of the channel for a 1, a little below for a 0. A way of doing it is a **PHY**. Bluetooth 5 and the nRF52840 have three: LE 1M, LE 2M and LE Coded (two codings). Version 7.0 of the specification has two more, one without GFSK. The three use the same 40 channels and differ in speed and reach:'''),
    TABLE(['PHY', 'Symbols per second', 'Data', 'Idea'], [
        ['LE 1M', '1 million', '1 Mb/s', 'the original; every device has it'],
        ['LE 2M', '2 million', '2 Mb/s', 'half the time on air, slightly less range'],
        ['LE Coded, S=2', '1 million', '500 kb/s', 'two symbols for each bit'],
        ['LE Coded, S=8', '1 million', '125 kb/s', 'eight symbols for each bit; about four times the range outdoors at best'],
    ], 'One radio, four speeds'),
    P('''An uncoded packet has a simple shape. Everything before the **PDU** (protocol data unit: here the header and the payload) exists only for the radio. The payload of an encrypted packet ends with a 4-byte **MIC**, a message integrity check that later sections use to catch tampering:'''),
    ASCII('''
      ┌──────────┬────────────────┬────────┬───────────────────────────┬────────┐
      │ ⟪d:preamble⟫ │ ⟪y:access address⟫ │ ⟪b:header⟫ │ ⟪g:payload⟫, 0 to 255 bytes   │ ⟪m:CRC-24⟫ │
      │ 1 byte   │ 4 bytes        │ 2      │ (4 of them MIC, encrypted)│ 3      │
      └──────────┴────────────────┴────────┴───────────────────────────┴────────┘
       ⟪d:0101 0101⟫  ⟪d:"is it for me?"⟫   └──────────── ⟪b:whitened⟫ ───────────────────┘
    '''),
    RUN('''
    def airtime_us(payload, phy):
        if phy == "1M":
            return (1 + 4 + 2 + payload + 3) * 8
        if phy == "2M":
            return (2 + 4 + 2 + payload + 3) * 4              # the 2M preamble has two bytes
        s = {"coded S=2": 2, "coded S=8": 8}[phy]
        return 80 + 256 + 16 + 24 + (2 + payload + 3) * 8 * s + 3 * s

    print("payload      1M      2M   S=2     S=8   microseconds")
    for payload in (0, 20, 100, 255):
        print(f"{payload:7}" + "".join(f"{airtime_us(payload, p):8}" for p in ("1M", "2M", "coded S=2", "coded S=8")))
    '''),
    P('''The largest packet needs 2.1 ms at 1M and 17 ms with S=8. **Range is paid for with airtime.** During those 17 ms nobody else can use the channel, and the battery feeds the transmitter eight times as long.
    A coded packet begins with a part that always takes the same time: 80 µs of preamble, 256 of access address, 16 for a small field that says whether S=2 or S=8 follows, and 24 to close this part. A sniffer that does not support the coded PHY sees nothing at all, not even an error. When your capture is silent, ask which PHYs your firmware knows.'''),

    H2('Advertising: how a device says "I am here"', 'adv'),
    P('''A BLE peripheral that wants to be found sends **advertising packets** on three fixed channels (37, 38 and 39, at 2402, 2426 and 2480 MHz, chosen to sit between [the busiest Wi-Fi channels](#rf-physics/sharing)). Every advertising packet uses the same **access address**, `0x8e89bed6`, and starts with a two-byte header: the packet type, a flag for whether the sender\'s address is random, and a length. The types that matter here:'''),
    TABLE(['PDU type', 'Name', 'What it is'], [
        ['0', '**ADV_IND**', 'a connectable device advertising to anyone'],
        ['3', '**SCAN_REQ**', 'a scanner asks for more data'],
        ['4', '**SCAN_RSP**', 'the advertiser\'s answer, with a second 31 bytes of data'],
        ['5', '**CONNECT_IND**', 'an initiator connects: this one packet carries every parameter of the link'],
    ], 'The advertising-channel packets in the capture (there are more, including the extended advertising of Bluetooth 5)'),
    P('''Packet 1 is an `ADV_IND` from the lock. Open it in the workbench below. After the 10-byte pseudo-header, the 4-byte access address and the 2-byte header, the payload is the **advertiser address** and then the **advertising data**, a list of **AD structures**, each of the form `length, type, value`:'''),
    DUMP(C, 1, 14, 24, '''
    40 16                          header: type 0 (ADV_IND), TxAdd 1 (random address), length 22
    01 00 00 10 5e c2              advertiser address, sent least significant byte first: c2:5e:10:00:00:01
    02 01 06                       AD structure: length 2, type 0x01 Flags, value 0x06 (general discoverable, no classic Bluetooth)
    08 09 4c 61 62 4c 6f 63 6b     length 8, type 0x09 Complete Local Name, "LabLock"
    03 03 0f 18                    length 3, type 0x03 Complete list of 16-bit service UUIDs: 0x180f (Battery)
    '''),
    P('''Two details deserve attention. First, **addresses go on the air least significant byte first**, so the address `c2:5e:10:00:00:01` appears as `01 00 00 10 5e c2`, which is why Wireshark shows it correctly and `hexdump` does not. Second, the address is **random**, and its top two bits say what kind:'''),
    TABLE(['Top bits', 'Type', 'Behaviour'], [
        ['**11**', 'random static', 'fixed until the device reboots (this lab\'s `c2:...` is of this kind)'],
        ['**01**', '**resolvable private address (RPA)**', 'changes about every 15 minutes, and only a device that holds the **identity resolving key (IRK)** can tell who it belongs to: the privacy feature that stops a tracker following you by your address'],
        ['**00**', 'non-resolvable private', 'random and unlinkable; used for broadcasters'],
        ['(public)', 'public address', 'a fixed, registered address with the manufacturer\'s prefix; the easiest to track'],
    ], 'BLE address types'),
    P('''A resolvable address is a 24-bit random number *prand* followed by a 24-bit hash computed from *prand* with the IRK using AES. A **bonded** phone, one that stored the lock\'s keys when they paired, recomputes the hash for every address it sees and recognises its own lock; nobody else can link two sightings. Advertising data is **always unencrypted**, so anything a device puts in its name or manufacturer data is public. Designs that put a serial number or a state ("door unlocked") in the advertisement leak it to every phone in range.'''),

    H3('Advertising data is a list', 'ble-ad'),
    P('''The chain of length, type and value may look familiar from the elements of a [Wi-Fi beacon](#rfdev-wifimon/tags). Beware of the difference, though. Here the length **includes the type byte**. The lock sends flags, a name and a service. Other types that you will meet are `0x0a` (transmit power), `0x16` (service data) and `0xff` (manufacturer data). [An exercise at the end](#ble/ble-ex-ad) has you write the parser.'''),
    P('''The old advertising packet has room for only 31 bytes of such data. Therefore a device may offer 31 bytes more: a scanner sends a **scan request**, and the device answers with a **scan response**. Note what this means for you. Asking is a transmission. A *passive* scanner never asks and may miss the name that a phone shows. Since Bluetooth 5, **extended advertising** puts a short pointer on channels 37 to 39 and the full data on one of the other channels. A simple sniffer sees the pointer and not the data.'''),

    H2('Connecting: one packet carries the whole link', 'connect'),
    P('''The **link layer** finds partners, keeps two devices in step, repeats lost packets and encrypts. It is the layer that a sniffer shows best. Packet 4 is the `CONNECT_IND` the phone sends in answer to the advertisement. After it, the two devices leave the advertising channels and follow a pre-agreed schedule on the data channels, which is why **catching this one packet is essential for sniffing a connection**: it carries everything needed to follow along.'''),
    DUMP(C, 4, 14, 38, '''
    c5 22                          header: type 5 (CONNECT_IND), TxAdd 1, RxAdd 1, length 34
    02 00 00 10 5e d2              initiator address (the phone): d2:5e:10:00:00:02
    01 00 00 10 5e c2              advertiser address (the lock): c2:5e:10:00:00:01
    1a 5d 65 50                    access address of this connection: 0x50655d1a
    19 3c 7a                       CRC initial value: 0x7a3c19 (3 bytes, least significant first)
    03                             transmit window size 3 (3.75 ms)
    05 00                          transmit window offset 5
    18 00                          connection interval 24 x 1.25 ms = 30 ms
    00 00                          peripheral latency 0
    48 00                          supervision timeout 72 x 10 ms = 720 ms
    ff ff ff ff 1f                channel map: all 37 data channels usable
    05                             hop increment 5, sleep clock accuracy 0
    '''),
    P('''Everything after this packet is a **connection event**: once per interval the two devices meet on a channel and exchange one or more packets. The **channel map** lists which of the 37 data channels the connection may use. The **supervision timeout** is how long silence is tolerated before the link counts as lost. The access address makes this connection\'s packets unmistakable and is, with the CRC initial value, the **only protection against someone injecting packets into the link before encryption starts**: both are random per connection and visible to anyone who heard the `CONNECT_IND`.'''),

    H3('Supervision timeout: when does the link give up?', 'ble-timing'),
    P('''Three numbers from `CONNECT_IND` shape the life of a connection. The **interval** is the time between events. The **latency** says how many events the peripheral may sleep through. The **supervision timeout** says how long silence is tolerated:'''),
    RUN('''
    raw = bytes.fromhex("%s")                       # interval, latency, timeout from packet 4
    interval, latency, timeout = (int.from_bytes(raw[i:i + 2], "little") for i in (0, 2, 4))
    print("interval", interval * 1.25, "ms   latency", latency, "  timeout", timeout * 10, "ms")
    print("events before the link is declared lost:", int(timeout * 10 / (interval * 1.25)))

    for name, ms, sleep in (("game controller", 7.5, 0), ("this lock", 30, 0), ("thermometer", 1000, 4)):
        print(f"{name:16} wakes every {ms * (sleep + 1):7.1f} ms, {86_400_000 / (ms * (sleep + 1)):12,.0f} times a day")
    ''' % frame(C, 4)[38:44].hex()),
    P('''An interval is a compromise between reaction time and battery life, and it is a decision of the product’s firmware. If a device “feels slow” or empties its battery in a week, look here first.'''),
    H3('Sequence numbers with two bits', 'ble-seq'),
    P('''In a connection, the **central** (here the phone) speaks at every event, and the **peripheral** (the lock) answers after exactly 150 µs, on the same channel. (The made-up capture is simpler: it has one data packet for each event, so they stand 30 ms apart, each on a new channel.) How do both know that nothing was lost? Each data packet begins with a 2-byte header: the LLID, two sequence bits, a “more data” bit and a length. **SN** is the number of this packet, 0 or 1. **NESN** is the number that the sender expects *next* from the other side. One bit is enough, because there is never more than one packet under way in each direction. Read the real headers of the capture:'''),
    RUN('''
    packets = [%s]          # number, first header byte, length

    KIND = {1: "continued or empty", 2: "start of a message", 3: "control"}
    print(" #  LLID                 SN NESN MD  length")
    for number, header, length in packets:
        print(f"{number:2}  {KIND[header & 3]:19} {header >> 3 & 1:3} {header >> 2 & 1:4} {header >> 4 & 1:2}  {length:6}")
    ''' % HDRS),
    P('''Follow the pattern: 0, then “I expect 1”; 1, then “I expect 0”. If a packet is lost, the other side repeats its old expectation, and the sender repeats the packet. An empty packet is a perfectly good answer, and most packets of an idle connection are empty.
    **MD** means “more data”: stay awake, this event is not over. **LLID** tells whether the contents are for the link layer itself (control) or for the layer above.'''),
    TABLE(['Control message', 'Meaning', 'Why a sniffer cares'], [
        ['`LL_CHANNEL_MAP_IND`', 'from event N, use only these channels', 'miss it and you lose the connection'],
        ['`LL_CONNECTION_UPDATE_IND`', 'new interval, latency and timeout', 'the same'],
        ['`LL_PHY_REQ`, `LL_PHY_UPDATE_IND`', 'change to 2M or coded', 'your firmware must know the new PHY'],
        ['`LL_LENGTH_REQ`', 'allow up to 251 bytes in a packet', 'longer packets, fewer of them'],
        ['`LL_ENC_REQ`, `LL_START_ENC_REQ`', 'switch encryption on', 'from here on you see lengths and times only'],
        ['`LL_TERMINATE_IND`', 'goodbye, with a reason', 'the difference between “ended” and “lost”'],
    ], 'Link-layer control messages to look for'),
    H3('Channel hopping: two rules', 'ble-hop'),
    P('''Both devices calculate the next channel, and nobody announces it. There are two rules. Rule 1, **channel selection algorithm #1**, adds a fixed step: `next = (last + hop) mod 37`. If the result is a channel that is switched off in the **channel map**, it is replaced by an allowed one, chosen by index. The hop increment here is 5, so the unmapped channel goes 5, 10, 15, 20, 25, 30, 35, then 40 mod 37 = 3, 8, 13, and so on. The capture starts at the third connection event (the first two, on data channels 5 and 10, are not in the file), so its first packet, 5, is on data channel 15.'''),
    P('''The pseudo-header records the **RF channel index** (the frequency, `(MHz - 2402) / 2`), which is the data channel number plus one for channels 0 to 10 and plus two above that, because the advertising channel 38 sits at RF index 12 between them. So packets 5 to 9 are on RF channels 17, 22, 27, 32 and 37, and packet 10 wraps to RF channel 4 (data channel 3). You can read this straight from the first byte of each frame in the hex view.'''),
    P('''Rule 2, introduced with Bluetooth 5, mixes the event number with a value from the access address and gives a sequence without a visible pattern. It respects the channel map too. This program calculates both:'''),
    RUN('''
    def rule1(event, hop, allowed):
        channel = (event + 1) * hop % 37
        return channel if channel in allowed else allowed[channel % len(allowed)]

    def mirror(x):                                        # reverse the bits inside each of the two bytes
        return int(f"{x >> 8:08b}"[::-1] + f"{x & 255:08b}"[::-1], 2)

    def rule2(event, address, allowed):
        ident = address >> 16 ^ address & 0xFFFF
        x = event ^ ident
        for _ in range(3):
            x = (mirror(x) * 17 + ident) & 0xFFFF
        x ^= ident
        channel = x % 37
        return channel if channel in allowed else allowed[len(allowed) * x >> 16]

    every = list(range(37))
    quiet = [c for c in every if not 11 <= c <= 20]       # keep away from a busy Wi-Fi channel 6

    print("rule 1, all channels :", [rule1(e, 5, every) for e in range(12)])
    print("rule 1, 11-20 off    :", [rule1(e, 5, quiet) for e in range(12)])
    print("rule 2, all channels :", [rule2(e, 0x50655D1A, every) for e in range(12)])
    print("rule 2, 11-20 off    :", [rule2(e, 0x50655D1A, quiet) for e in range(12)])
    '''),
    P('''Switching bad channels off is called **adaptive frequency hopping**. It is the reason why Bluetooth earphones survive next to a busy Wi-Fi network. In a capture you can see it happen: one `LL_CHANNEL_MAP_IND`, and from the announced event on, ten channels are never used again.
    Neither rule is a security feature. Everything they need is sent openly at the start of the connection, or can be worked out by watching for a while. **Hopping protects against interference, not against listeners.**'''),
    H3('Check the CRC yourself', 'ble-crc'),
    P('''The last three bytes of every packet are the **CRC-24**. It catches radio errors. It is **not** a security feature, because it is unkeyed (compare the MIC [below](#ble/encrypt)). On advertising channels its starting value is the published `0x555555`. In a connection it is a value from `CONNECT_IND`. Here is the first packet of the lab capture, checked by hand:'''),
    RUN('''
    def crc24(data, start):
        reg = start
        for byte in data:
            for i in range(8):                                   # Bluetooth sends the lowest bit first
                feedback = reg >> 23 & 1 ^ byte >> i & 1
                reg = reg << 1 & 0xFFFFFF
                if feedback:
                    reg ^= 0x00065B
        bits = f"{reg:024b}"                                     # the CRC itself goes out highest bit first
        return bytes(int(bits[i:i + 8][::-1], 2) for i in (0, 8, 16))

    advertising = bytes.fromhex("%s")
    connection = bytes.fromhex("%s")
    init = int.from_bytes(bytes.fromhex("%s"), "little")

    print(crc24(advertising[:-3], 0x555555).hex(), advertising[-3:].hex())
    print(crc24(connection[:-3], 0x555555).hex(), connection[-3:].hex(), "with the wrong start value")
    print(crc24(connection[:-3], init).hex(), connection[-3:].hex(), f"with start value {init:#08x}")
    ''' % (frame(C, 1)[14:].hex(), frame(C, 5)[14:].hex(), frame(C, 4)[32:35].hex())),
    P('''The second line is instructive. A sniffer that joins in the middle of a connection does not know the start value, so *every* packet looks damaged. The start value acts as a small extra address. It is not a secret, because it was sent openly in packet 4.'''),

    H2('Hands on: the capture', 'capture'),
    P('''The workbench below holds **`ble-pairing.pcap`**, 17 packets: advertising, connection, pairing, encryption start, and one encrypted command. Use it as you did in [the Wi-Fi chapter](#wifi). Download it and open it in Wireshark: it dissects as *Bluetooth Low Energy Link Layer*, with the SMP pairing messages decoded. (Wireshark 4.2 cannot decrypt BLE link-layer traffic itself; the encrypted packets show as opaque, and the script later in this chapter does the decryption.)'''),
    WCAP(C, [
        {'q': 'What is the advertised device name?', 'ok': ['LabLock'], 'hint': 'Packet 1, the Advertising data field.'},
        {'q': 'What connection interval (in milliseconds) does the CONNECT_IND set?', 'ok': ['30', '30 ms', '30ms'], 'hint': 'Packet 4. The field counts in units of 1.25 ms.'},
        {'q': 'What I/O capability do both devices declare in their pairing messages (a name or a number)?', 'ok': ['3', 'NoInputNoOutput', 'no input no output', 'noinputnooutput'], 'hint': 'Packets 5 and 6, "IO capability".'},
        {'q': 'The phone writes a command in packet 16. How many bytes of encrypted payload does it carry, not counting the 4-byte MIC?', 'ok': ['14'], 'hint': 'Packet 16, the Encrypted payload field; the length is in the field label list.'},
    ]),
    P('''The tshark output printed in this chapter was produced with tshark 4.2. A current install is Wireshark 5.0. On 5.0 the same list has a second column of times, prints `Central` and `Peripheral` where the list below prints `Master` and `Slave`, and prints packet 14 as `LL_CS_CAPABILITIES_REQ[Malformed Packet]`. Packet 15 stays `Unknown`. The packet numbers are the same. The paragraph after the list reads the printed 4.2 names.'''),
    TERM('''
    $ tshark -r ble-pairing.pcap
        1   0.000000 c2:5e:10:00:00:01 → Broadcast    LE LL 41 ADV_IND
        2   0.000300 d2:5e:10:00:00:02 → c2:5e:10:00:00:01 LE LL 31 SCAN_REQ
        3   0.000500 c2:5e:10:00:00:01 → Broadcast    LE LL 28 SCAN_RSP
        4   0.000900 d2:5e:10:00:00:02 → c2:5e:10:00:00:01 LE LL 53 CONNECT_IND
        5   0.030900 Master_0x50655d1a → Slave_0x50655d1a SMP 30 Sent Pairing Request: AuthReq: Bonding | Initiator Key(s): LTK | Responder Key(s): LTK
        6   0.060900 Slave_0x50655d1a → Master_0x50655d1a SMP 30 Rcvd Pairing Response: AuthReq: Bonding | Initiator Key(s): LTK | Responder Key(s): LTK
        7   0.090900 Master_0x50655d1a → Slave_0x50655d1a SMP 40 Sent Pairing Confirm
        8   0.120900 Slave_0x50655d1a → Master_0x50655d1a SMP 40 Rcvd Pairing Confirm
        9   0.150900 Master_0x50655d1a → Slave_0x50655d1a SMP 40 Sent Pairing Random
       10   0.180900 Slave_0x50655d1a → Master_0x50655d1a SMP 40 Rcvd Pairing Random
       11   0.210900 Master_0x50655d1a → Slave_0x50655d1a LE LL 42 Control Opcode: LL_ENC_REQ
       12   0.240900 Slave_0x50655d1a → Master_0x50655d1a LE LL 32 Control Opcode: LL_ENC_RSP
       13   0.270900 Slave_0x50655d1a → Master_0x50655d1a LE LL 20 Control Opcode: LL_START_ENC_REQ
       14   0.300900 Master_0x50655d1a → Slave_0x50655d1a LE LL 24 Control Opcode: Unknown
       15   0.330900 Slave_0x50655d1a → Master_0x50655d1a LE LL 24 Control Opcode: Unknown
       16   0.360900 Master_0x50655d1a → Slave_0x50655d1a LE LL 37 L2CAP Fragment Start
       17   0.390900 Slave_0x50655d1a → Master_0x50655d1a LE LL 28 L2CAP Fragment Start
    ''', sample=False),
    P('''Read the list as a story. Packets 1 to 4: advertise, scan, connect. Packets 5 to 10: **pairing** (the SMP protocol): the phone and the lock agree *how* to pair, then exchange commitments and random numbers. Packets 11 to 13: **start encryption**. Packets 14 to 17: everything is encrypted; Wireshark cannot read the control opcodes of 14 and 15 (`Unknown`) or the content of 16 and 17 without the key, so it guesses wrongly from ciphertext. Wireshark\'s master and slave names are the old terms for the **central** and **peripheral** roles.'''),

    H2('GATT and ATT: what the devices actually say', 'gatt'),
    P('''Once connected, a peripheral exposes its data as **attributes**: numbered entries (a 16-bit **handle**) with a type (a **UUID**) and a value. The **Attribute Protocol (ATT)** reads and writes them; **GATT** organises them into **services** (a group, such as *Battery Service*, UUID `0x180f`) containing **characteristics** (a value, such as *Battery Level*) with optional **descriptors**. Standard services have 16-bit UUIDs assigned by the Bluetooth SIG; anything custom (a lock\'s "command" characteristic) uses a random 128-bit UUID.
    A characteristic\'s **properties** say what may be done to it (read, write, write without response, **notify**: the device sends a new value unasked, **indicate**: the same, but the phone confirms it), and a separate **permission** says what security the link must have first: *no security*, *encrypted*, or *authenticated encryption*. That permission is the point where GATT and the security manager meet, and a very common design error is to make a "lock" or "settings" characteristic writable at the lowest level. In the capture the phone writes the value `01 "UNLOCK"` to handle `0x0012` in an ATT **Write Request** (opcode `0x12`), and the lock answers with a **Write Response** (`0x13`). On an unencrypted link, anyone in range who followed the connection could have read it; here both are encrypted.'''),

    H3('ATT: a table with numbered rows', 'ble-att'),
    P('''Above the link layer, a tiny header of 4 bytes, **L2CAP**, says how long the message is and who should get it. Channel 4 is the attribute protocol **ATT**, 5 is signalling, and 6 is the security manager that does the pairing. If a message is longer than one packet, L2CAP continues it in the next, marked with LLID 1.
    ATT itself is astonishingly simple: the partner reads or writes rows of the attribute table by their handle:'''),
    ASCII('''
      handle   type                              value                 allowed
      ⟪b:0x0010⟫   "service begins here"             Lab lock              read
      ⟪b:0x0011⟫   "characteristic described"        0x0012, write         read
      ⟪b:0x0012⟫   ⟪y:Lock command⟫                      ⟪d:(not readable)⟫        ⟪r:write, only if encrypted⟫
      ⟪b:0x0014⟫   "characteristic described"        0x0015, notify        read
      ⟪b:0x0015⟫   ⟪y:Lock state⟫                        locked                notify
      ⟪b:0x0016⟫   "send me notifications?" (2902)   0000                  read, write
    '''),
    RUN('''
    OPCODES = {0x01: "error", 0x0A: "read request", 0x0B: "read response", 0x12: "write request",
               0x13: "write response", 0x1B: "notification", 0x52: "write without answer"}
    ERRORS = {0x01: "no such handle", 0x02: "read not permitted", 0x05: "not authenticated", 0x0F: "not encrypted"}

    def att(raw):
        size, channel = int.from_bytes(raw[:2], "little"), int.from_bytes(raw[2:4], "little")
        body = raw[4:]
        if channel != 4 or size != len(body):
            raise ValueError("not one complete ATT message")
        name = OPCODES.get(body[0], hex(body[0]))
        if body[0] == 0x01:
            return name, f"handle {int.from_bytes(body[2:4], 'little'):#06x}", ERRORS.get(body[4], hex(body[4]))
        if body[0] in (0x0A, 0x12, 0x1B, 0x52):
            return name, f"handle {int.from_bytes(body[1:3], 'little'):#06x}", body[3:]
        return name, body[1:]

    for text in ("0a000400" "121200" "01554e4c4f434b", "05000400" "01" "12" "1200" "0f",
                 "0a000400" "121200" "01554e4c4f434b", "01000400" "13", "04000400" "1b1500" "00"):
        print(*att(bytes.fromhex(text)))
    '''),
    P('''This is a synthetic conversation. The phone writes the value `01 "UNLOCK"`. The lock refuses, “not encrypted”. The phone pairs, encrypts and tries again, and now the lock accepts and notifies the new state. **The single most important security decision of a BLE product is that one entry in the “allowed” column.** If the firmware’s author forgot it, any phone in range can write to handle `0x0012`, and no pairing in the world helps. How the phone pairs is the subject of [the next section](#ble/pairing).'''),

    H2('Pairing: agreeing a secret with a device that has no screen', 'pairing'),
    P('''Pairing is the **Security Manager Protocol (SMP)** exchange on L2CAP channel 6. It has three phases:'''),
    OL('**Feature exchange** (packets 5 and 6): the two sides state their **I/O capabilities** (display, keyboard, yes/no buttons, or none), whether **out-of-band (OOB)** data is available, and the security they want in the **AuthReq** bits (bonding, **MITM** protection, **Secure Connections**, keypress). The result decides the *method*.',
       '**Key generation** (packets 7 to 10 here): the devices produce a key to encrypt the link. How depends on LE legacy pairing or LE Secure Connections, below.',
       '**Key distribution**: the devices, now encrypted, hand each other the keys they will use later (a **long-term key (LTK)** to re-encrypt on reconnection, an **IRK** for private addresses, a **CSRK** for signing).'),
    DUMP(C, 5, 14, 13, '''
    02 0b                          LL header: LLID 2 (start of an L2CAP message), length 11
    07 00 06 00                   L2CAP length 7, channel 6 (Security Manager)
    01                             SMP opcode 1: Pairing Request
    03                             IO capability 3: NoInputNoOutput (no screen, no keyboard)
    00                             OOB data flag 0: no out-of-band data
    01                             AuthReq 0x01: bonding; no MITM, no Secure Connections
    10                             maximum encryption key size 16 bytes
    01 01                         keys the initiator and the responder will distribute: the encryption key
    '''),
    P('''The **method** follows from the I/O capabilities of both sides, simplified:'''),
    TABLE(['If...', 'Method', 'What the user does', 'Protects against a man in the middle?'], [
        ['either side has no input and no output', '**Just Works**', 'nothing', '**no**: nothing authenticates the other end'],
        ['one side has a keyboard, the other a display or keyboard', '**Passkey Entry**', 'types a 6-digit number shown on the other device', 'yes (an attacker would have to guess the digits)'],
        ['both have a display and a yes/no button, and both support Secure Connections', '**Numeric Comparison**', 'confirms that two 6-digit numbers match', 'yes'],
        ['both have a way to exchange data by touch or camera', '**Out of Band** (NFC, QR code, ...)', 'taps or scans', 'yes, if the OOB channel is secure'],
    ], 'Association models (a simplification of the table in the Bluetooth Core Specification, Vol 3 Part H)'),
    P('''Our lock declares **NoInputNoOutput**, so the pairing is **Just Works**. That is a design decision, not a bug: a lock with no screen cannot do better, and the capture shows exactly what that costs. Remember it: [a later section](#ble/sc) shows what *Secure Connections* adds.'''),
    CALLOUT('deep', 'LE legacy pairing, step by step',
            'Legacy pairing (Bluetooth 4.0 and 4.1) derives a 128-bit **temporary key (TK)** that depends on the method: all zeros for Just Works, the 6-digit passkey (padded) for Passkey Entry, the OOB value for OOB. Each side picks a random 128-bit number (**Mrand** from the phone, **Srand** from the lock) and first sends a **confirm value** that commits to it, `c1(TK, rand, PairingRequest, PairingResponse, address types, addresses)`, an AES-based function of the random number, the TK and the *whole feature exchange*. Only after both commitments are exchanged does each side reveal its random number (the "Pairing Random" messages), and the receiver checks that it matches the commitment. Then both compute the **short-term key (STK)** as `s1(TK, Srand, Mrand)` and encrypt the link with it. The commit-then-reveal order stops either side choosing its random number after seeing the other\'s.'),
    P('''Notice what is *in* those values: the confirm value is a function of the TK and of the pairing request and response, and the packets say so. You can test it. This script (it needs `pip3 install cryptography`) recomputes `c1` for both devices from what is in the capture and checks it against the confirm values that were sent, then uses a **key you give it** to check and decrypt the encrypted packets:'''),
    FILE('ble_check.py', open(os.path.join(LAB, 'ble_check.py')).read()),
    P('''The lab link key for this capture is `1b9b621dbefcab5b1be68611aa5eb8a0` (a made-up STK that belongs to this file; in a real pairing no one hands it to you). Run it, then change one bit of the **encrypted data** in packet 16 and run it again, and then change one bit of the **pairing request** in packet 5 and run it a third time. The `tamper.py` helper from [the Wi-Fi chapter](#wifi) flips one bit of one byte of one packet; offsets are relative to the start of the frame as stored in the file:'''),
    TERM('''
    $ python3 ble_check.py ble-pairing.pcap 1b9b621dbefcab5b1be68611aa5eb8a0
    initiator confirm value matches c1(TK, random, ...): True
    responder confirm value matches c1(TK, random, ...): True
    packet 14 (phone to lock): MIC ok, plaintext 06
    packet 15 (lock to phone): MIC ok, plaintext 06
    packet 16 (phone to lock): MIC ok, plaintext 0a00040012120001554e4c4f434b
        ATT Write Request, handle 0x0012, value b'\\x01UNLOCK'
    packet 17 (lock to phone): MIC ok, plaintext 0100040013
    $ python3 tamper.py ble-pairing.pcap bad.pcap 16 20
    packet 16: flipped the lowest bit of byte 20
    $ python3 ble_check.py bad.pcap 1b9b621dbefcab5b1be68611aa5eb8a0 | tail -3
    packet 15 (lock to phone): MIC ok, plaintext 06
    packet 16 (phone to lock): MIC FAILED
    packet 17 (lock to phone): MIC ok, plaintext 0100040013
    $ python3 tamper.py ble-pairing.pcap bad2.pcap 5 23
    packet 5: flipped the lowest bit of byte 23
    $ python3 ble_check.py bad2.pcap 1b9b621dbefcab5b1be68611aa5eb8a0 | head -2
    initiator confirm value matches c1(TK, random, ...): False
    responder confirm value matches c1(TK, random, ...): False
    ''', sample=False),
    P('''Three things the run shows. **(1)** A single flipped bit in an encrypted packet makes its 4-byte **MIC** fail; BLE link encryption is AES-CCM, and the MIC covers the (masked) header and the payload. **(2)** The pairing request is part of the key agreement: change one bit of it and *both* confirm values stop matching. Flipping a bit in transit makes the two sides\' confirm values disagree; an active attacker who rewrites the feature exchange and pairs with each side separately can still force Just Works, and a device that insists on an authenticated method is what stops that. **(3)** The packet *numbers* are not sent: each side counts the encrypted packets it has sent (a 39-bit counter) and the counter is part of the nonce, so a replayed packet decrypts to garbage and fails its MIC, which is BLE\'s replay protection. You will find all three ideas again in every later protocol.'''),

    H2('Encrypting the link', 'encrypt'),
    P('''After pairing (or on a later reconnection, using the stored long-term key) the **central** starts encryption with three link-layer control packets, shown in packets 11 to 13:'''),
    DUMP(C, 11, 14, 25, '''
    0f 17                          LL header: LLID 3 (control), NESN and SN bits set, length 23
    03                             opcode 0x03: LL_ENC_REQ
    ''' + hexs(frame(C, 11)[17:25]) + '''  Rand: all zero (with EDIV it names a long-term key; unused here)
    ''' + hexs(frame(C, 11)[25:27]) + '''                        EDIV: zero
    ''' + hexs(frame(C, 11)[27:35]) + '''  SKDm: the phone's 8 random bytes (half of the session key diversifier)
    ''' + hexs(frame(C, 11)[35:39]) + '''              IVm: the phone's 4 random bytes (half of the nonce IV)
    '''),
    OL('`LL_ENC_REQ` (central): its half of the **session key diversifier (SKDm)** and of the **IV (IVm)**.',
       '`LL_ENC_RSP` (peripheral): its halves, **SKDs** and **IVs** (m and s are for master and slave). Both sides can now compute the **session key** `SK = AES-128(LTK or STK, SKD)`, where `SKD = SKDs || SKDm`, and the 8-byte IV `IVm || IVs`.',
       '`LL_START_ENC_REQ` (peripheral), then `LL_START_ENC_RSP` from each side, both already encrypted: this proves both sides derived the same key. From then on every data packet (including the empty keep-alive packets) is encrypted.'),
    P('''Each encrypted packet uses **AES-128 in CCM mode** with a **13-byte nonce** made of a 39-bit **packet counter**, a **direction bit** (1 for central to peripheral, 0 the other way) and the 8-byte **IV**; the authenticated header is the first header byte with the changing bits (NESN, SN, MD) masked to zero; and the **MIC is 4 bytes**. Two consequences: the same key never meets the same nonce twice, because the counter increases and the IVs are fresh for each encryption start; and a captured packet cannot be replayed into the link, because the receiver\'s counter has moved on. The **session key is new every connection** even when the long-term key is reused, because of the fresh SKD.
    The 4-byte MIC is a deliberate trade-off for small packets: it gives an attacker who can guess blindly a 1 in 4 billion chance per forged packet, which is tolerable for a link that drops after a failed MIC, and not for a bulk data protocol.'''),
    P('''After encryption starts, the whole ATT layer disappears from your view. Compare packets 16 and 17 of the capture: you see the lengths 18 and 9 and nothing else. Subtract 4 bytes of MIC and 4 of L2CAP and you still know how long the ATT messages were: 10 and 1. A command and a bare acknowledgement. **Encryption hides contents and leaves shapes.**'''),
    CALLOUT('why', 'Why Just Works is not "secure by default"',
            'In Just Works the temporary key is a public constant, zero. Everything else in legacy pairing is derived from values that cross the air in clear (the two random numbers and the pairing messages), so **anyone who records the whole pairing can derive the same keys the devices do**, then read or inject on the encrypted link. And an **active** attacker who stands between the devices can pair with each separately, because nothing authenticates either end. That is what the *Protects against a man in the middle?* column in the table above means. Passkey Entry in the legacy mode is better against an active attacker but still weak against a recorder, because a 6-digit passkey has only a million possibilities; this was shown in public research in 2013. **LE Secure Connections** (below) was designed to close the recording problem. Whether a given design needs more than Just Works is a risk decision: a lock that anyone can open by recording one pairing needs authentication, a temperature sensor may not.'),

    H2('LE Secure Connections', 'sc'),
    P('''**LE Secure Connections (LESC)**, introduced in Bluetooth 4.2, replaces the legacy key generation with **elliptic-curve Diffie-Hellman on the P-256 curve** (the same curve as in the [Asymmetric Cryptography](#crypto-asymmetric) chapter) and derives the **long-term key** directly from the shared secret. Both devices send a 64-byte **public key**, they compute the same DH key, and the confirmation is done with functions based on **AES-CMAC**, a message authentication code built from AES ([Symmetric Encryption](#crypto-symmetric/modes); named `f4`, `f5`, `f6` and `g2` in the specification). The effect on the recording attacker is that the key depends on a private value that never crosses the air, so the recording is useless without it. The effect on the active attacker depends on the method: **Numeric Comparison** and **Passkey Entry** bind the exchange to values a human checks, while **Just Works in Secure Connections** still has no authentication of the other end, so it protects only against passive recording.'''),
    P('''LESC also removes the legacy key-distribution step for the LTK, and a device can require it (*Security Mode 1 Level 4*, "authenticated LE Secure Connections with a 128-bit key"). For a device with no screen, the way to get authenticated pairing is **out-of-band**: a QR code on the box or an NFC tag carries a secret that the phone reads, so the key agreement is bound to something the attacker did not see on the air.'''),
    TABLE(['LE security mode and level', 'Meaning', 'Typical use'], [
        ['Mode 1 Level 1', 'no security', 'a beacon; a read-only public sensor'],
        ['Mode 1 Level 2', 'unauthenticated encryption (Just Works, legacy or LESC)', 'protects against passive listening only'],
        ['Mode 1 Level 3', 'authenticated encryption (Passkey, Numeric Comparison or OOB), legacy allowed', 'protects against a man in the middle'],
        ['Mode 1 Level 4', 'authenticated LE Secure Connections encryption, 128-bit key', 'the level for locks and payments'],
    ], 'LE security levels (each GATT permission names the level it requires)'),

    H2('Bluetooth Classic: taking turns', 'bredr'),
    P('''Since the [first table](#ble/family), everything has been about Low Energy. Stereo music over A2DP, the subject of [the next section](#ble/a2dp), uses the other radio, Classic.'''),
    P('''A Classic network is a **piconet**: a central and the peripherals that follow its clock and hopping pattern, at most seven of them active. Time is cut into slots of 625 µs, and a packet fills up to five. For data, a peripheral sends only just after the central addresses it, so the central **polls** them: it keeps asking whether they have something to send. Think of a class where only the pupil just named may speak. The central may ask a busy device more often than a quiet one. If every device simply had its turn, that would be [round robin](#os-internals/scheduling).'''),
    P('''The data link, **ACL** (asynchronous connection-oriented), resends packets that were not acknowledged. A voice link, **SCO** (synchronous connection-oriented) or its extended form **eSCO**, has slots reserved at fixed intervals in both directions, because late speech is useless.'''),
    P('''On a [serial line](#hw-embedded/uart) a byte before each [HCI](#ble/stack) packet gives its type: `01` command (to the controller), `02` data, `03` voice, `04` event (from it). [Over USB](#hardware/usb) they normally use separate [endpoints](#rfdev-alfa/endpoints).'''),
    P('''The [pairing methods](#ble/pairing) are the same, but the controller\'s link manager runs them, not SMP in the host. It then hands the host the **link key** over HCI to store, and asks for it next time. The controller does the link encryption too. This book leaves out Apple\'s PacketLogger, a tool that records what crosses HCI, since such logs can hold Classic link keys, Low Energy long-term keys and readable data. If you ever make such a log, guard it like a password file.'''),
    P('''In L2CAP, BLE used fixed channels. A Classic program opens a channel when it needs one. It names the service it wants by a **PSM** (protocol/service multiplexer), a number much like a port number. **SDP**, the Service Discovery Protocol, is the directory of what a device offers and how to reach it. (The SDP of [WebRTC](#streaming/webrtc) is something else.) **RFCOMM** imitates serial cables, for the Serial Port Profile and hands-free commands. In Bluetooth a **profile** is the rulebook for one job: which protocols and settings both ends must use.'''),
    ASCII('''
      serial port, call commands      music (A2DP)
               ⟪b:RFCOMM⟫                    ⟪b:AVDTP⟫           ⟪b:SDP⟫
      ──────────────── ⟪b:L2CAP⟫, one channel per PSM ────────────────
      ─────────────────────────── ⟪y:HCI⟫ ────────────────────────────
      ⟪g:controller⟫: link manager (pairing), slots, hopping, radio
    '''),
    P(f'''Sources: the Bluetooth Core Specification 7.0 on the [baseband]({SPEC}Core_v7.0/out/en/br-edr-controller/baseband--bb--specification.html) (slots and links), [HCI]({SPEC}Core_v7.0/out/en/host-controller-interface/host-controller-interface--hci--functional-specification.html) (link keys), [HCI over a serial line]({SPEC}Core_v7.0/out/en/host-controller-interface/uarttransport-layer-hci-uart--specification.html) and [L2CAP]({SPEC}Core_v7.0/out/en/host/logicallinkcontrol-andadaptationprotocol-l2cap--specification.html).'''),

    H2('Music over Classic: A2DP and SBC', 'a2dp'),
    P('''**A2DP**, the Advanced Audio Distribution Profile, sends music from a source (a phone) to a sink (headphones). It uses **AVDTP**, the Audio/Video Distribution Transport Protocol, to set up a stream: discover what the other end has, ask what it can do, set one configuration, open, start. Those messages use one L2CAP channel, and the sound uses another. The sound travels on the data link, so a lost packet can be sent again. Meanwhile the sink plays the sound that it has already stored in a buffer.'''),
    P('''Every A2DP device supports **SBC**, Low Complexity Subband Coding, a [lossy codec](#sound/smaller). (Here a codec is a way to code sound, not the [chip](#sound/pc-audio) of a PC.) Other codecs, such as AAC, are optional.'''),
    P('''SBC splits the sound into 4 or 8 frequency bands, from low tones to high ones. A **block** holds one sample for each band. A **frame**, here a short piece of coded sound, holds 4 to 16 blocks. The **bitpool** is a budget of bits per block, shared so that louder bands tend to get more, and quiet ones perhaps none.'''),
    P('''Stereo has two channels, left and right. (These are neither radio channels nor L2CAP channels.) Stereo and joint stereo **share** the bitpool between the two. In dual channel **each channel gets the whole of it**. Think of two children and their pocket money: either they share one sum, or (dual channel) each child gets the full sum. In joint stereo, a band can be stored in another way: as the sum of left and right, and their difference. One flag for each band says whether this was done. (The flag of the last band is always 0.)'''),
    P('''A frame is 4 bytes of header, a 4-bit **scale factor** (the band\'s size) for each band of each channel, any join flags, and the samples. The settings alone fix its length, and so the bit rate:'''),
    ASCII('''
      frame = header + scale factors + flags and samples

      mono, dual:     4 + 4 x bands x channels / 8
                        + round_up(blocks x channels x bitpool / 8)

      stereo, joint:  4 + 4 x bands x 2 / 8
                        + round_up((J x bands + blocks x bitpool) / 8)
                      J = 1 for joint stereo, 0 for stereo

      bit rate = 8 x frame x sample rate / (bands x blocks)
    '''),
    P('''For joint stereo at 44.1 kHz the specification recommends a bitpool of 53 for high quality. That makes a frame of 119 bytes and a rate of 328 kbit/s, under a quarter of [CD sound](#sound/pcm)\'s 1,411. A2DP allows at most 320 kbit/s for mono and 512 for two channels. Here are four of the recommended settings:'''),
    RUN('''
    def sbc(rate_khz, bitpool, channels, joint, blocks=16, bands=8):
        # mono, stereo and joint only: stereo shares the bitpool, dual channel does not
        bits = joint * bands + blocks * bitpool
        frame = 4 + 4 * bands * channels // 8 + (bits + 7) // 8
        return frame, 8 * frame * rate_khz / (bands * blocks)

    settings = ((44.1, 35, 2, 1), (44.1, 53, 2, 1), (48, 51, 2, 1), (44.1, 31, 1, 0))
    for rate, pool, channels, joint in settings:
        frame, kbps = sbc(rate, pool, channels, joint)
        mode = "joint" if joint else "mono"
        print(f"{rate:4} kHz  bitpool {pool}  {mode:5}  {frame:3} bytes  {kbps:.1f} kbit/s")
    ''', out='''
    44.1 kHz  bitpool 35  joint   83 bytes  228.8 kbit/s
    44.1 kHz  bitpool 53  joint  119 bytes  328.0 kbit/s
      48 kHz  bitpool 51  joint  115 bytes  345.0 kbit/s
    44.1 kHz  bitpool 31  mono    70 bytes  192.9 kbit/s
    '''),
    WIDGET('blesbc', id='ble-sbc', title='Build an SBC frame', about='Change one setting at a time. The upper bar shows what the frame is made of, the lower one the bit rate and A2DP’s limit.'),
    P('''Several frames share one packet, and the sink can report its delay, so video can be [kept in step](#video/sync).'''),
    P('''**A call is different.** The microphone needs a voice link and a speech codec, such as mSBC, a relative of SBC, sampled at 16 kHz. [Apple warns](https://support.apple.com/en-us/102217) that sound gets worse while the microphone is in use.'''),
    P(f'''The **Video Distribution Profile** (VDP) sends video over AVDTP, with H.263 as its required codec. **LE Audio** is a separate design on the Low Energy radio, with its own codec, **LC3**, and no A2DP or SBC. In December 2026 A2DP 1.4.1, VDP 1.1 and LE Audio\'s basic profile are all [listed as adopted](https://www.bluetooth.com/specifications/specs/). The frame formula, the recommended settings and the limits are in the [A2DP specification]({SPEC}a2dp_v1-4-1_1752513648/A2DP_v1.4.1/out/en/index-en.html); mSBC is in the [Hands-Free Profile]({SPEC}hfp_v1-10_1777579152/HFP_v1.10/out/en/index-en.html), H.263 in the [VDP specification]({SPEC}vdp_v1-1_1767010666/VDP_v1.0/out/en/index-en.html), and LC3 in the [Basic Audio Profile]({SPEC}bap_v1-0-3_1782503972/BAP_v1.0.3/out/en/index-en.html).'''),

    H2('Bluetooth Classic, Mesh, and what has gone wrong', 'weak'),
    P('''Bluetooth security has had a steady stream of published weaknesses. They teach the same lessons as the sections above, so it is worth knowing their *classes*, not just the names (all of these were found by researchers, disclosed to the vendors and fixed or mitigated in updates, and no exploit steps are given here):'''),
    TABLE(['Class of problem', 'Example (public research)', 'Lesson'], [
        ['Unauthenticated pairing', 'Just Works and legacy passkey recording (2013)', 'choose the pairing method for the threat; require Secure Connections'],
        ['Negotiable key length', '**KNOB**, 2019: on Bluetooth Classic the key length could be negotiated down to 1 byte', 'a protocol must authenticate its own negotiation and enforce a minimum'],
        ['Implementation errors in the link layer', '**SweynTooth**, 2019 to 2020: crashes and bypasses in the BLE stacks of many chip vendors', 'the parser of an unauthenticated packet is attack surface; fuzz and patch'],
        ['Reconnection and bonding flaws', '**BLESA**, 2020: weak authentication when a bonded device reconnects; **BIAS**, 2020: impersonating a bonded device', 'security must hold on *reconnect*, not only on the first pairing'],
        ['Cross-transport key derivation', '**BLURtooth**, 2020: keys derived on one radio (BR/EDR or LE) could overwrite keys of the other', 'two radios in one device share a key store, so their policies must agree'],
        ['Method confusion', '2021: tricking two devices into using different pairing methods so a man in the middle is not detected', 'both sides must confirm the method they use'],
        ['Shortcuts on top of pairing', '**WhisperPair**, 2026: many headphones with Google Fast Pair answered a pairing request although nobody had put them into pairing mode, so a stranger nearby could connect', 'a convenient second way in must obey the same rule as the first; update the firmware of headphones too'],
        ['Privacy and tracking', 'fixed addresses and identifying advertising data', 'use resolvable private addresses; put nothing identifying in advertisements'],
    ], 'Published weaknesses by class'),
    P('''Two other pieces belong on the map. **Bluetooth Mesh** (a different thing from Zigbee and Thread, though used in similar lighting installations) layers a many-to-many network over BLE advertising, with separate **network keys**, **application keys** and per-device **device keys**, and replay protection by sequence number. **Bluetooth Classic** pairing uses **Secure Simple Pairing**, with the same pairing methods as above, and in **Secure Connections** mode it uses AES-CCM like BLE.'''),

    H2('What to check on a Bluetooth device', 'check'),
    UL('**Pairing method and level:** does the device require authenticated pairing, Secure Connections, and a minimum key size, or does it accept Just Works for everything?',
       '**GATT permissions:** can an unpaired or unauthenticated connection read or write anything sensitive (settings, firmware update, unlock)?',
       '**Advertising content:** does the advertisement identify the person, the device model or a secret? Does the address change (resolvable private addresses)?',
       '**Bonding and reconnection:** can a bonded phone be removed? Does reconnecting re-authenticate? Is there a factory-reset path that exposes the device?',
       '**Firmware:** are updates signed and checked, over a link that needs authentication?',
       '**Behaviour on error:** does a failed pairing or an oversize packet crash the device?'),
    P('''[Testing Wireless Security](#wltest) turns these into a checklist and a method.'''),

    H2('Practice', 'practice'),
    EX('ble-ex-ad', 'Parse the advertising data', 'py',
       '''Advertising data is a list of AD structures, each `length, type, value` where `length` counts the type byte plus the value. A length of 0 ends the list. Write `parse_ad(data)` that returns a list of `(type, value_bytes)` and raises `ValueError` if a structure runs past the end. Use it on the lock\'s advertising data, `02 01 06 08 09 4c 61 62 4c 6f 63 6b 03 03 0f 18`. Print the device name (type `0x09`) decoded as text.''',
       '''
       def parse_ad(data):
           out, i = [], 0
           while i < len(data) and data[i]:
               n = data[i]
               if i + 1 + n > len(data):
                   raise ValueError("structure is cut off")
               out.append((data[i + 1], data[i + 2:i + 1 + n]))
               i += 1 + n
           return out

       ad = bytes.fromhex("020106 08094c61624c6f636b 03030f18")
       for t, v in parse_ad(ad):
           if t == 0x09:
               print(v.decode())
       ''',
       hints=['`length` counts the type byte and the value, so the whole structure takes `length + 1` bytes: step by that. The value is one byte shorter than the length says.', 'A length of 0 ends the list (padding).', 'Compare the end of the structure with `len(data)` before you slice: a slice that runs past the end raises nothing.'],
       why='''Every BLE scanner starts with this loop. These bytes come from strangers, and a parser that trusts the length byte reads beyond the packet. Note what it shows: the name, the services and the flags are all in the clear, so anything a device advertises is public. In a security review, reading the advertisement of a real device is the first, passive, step, and the question to ask is "what here should not be public?".''',
       starter='''
       def parse_ad(data):
           return []
       ''',
       check='''
       ad = bytes.fromhex("020106 08094c61624c6f636b 03030f18")
       r = parse_ad(ad)
       assert r == [(1, b"\\x06"), (9, b"LabLock"), (3, b"\\x0f\\x18")], "Expected flags, name and service UUIDs. Got " + str(r)
       assert parse_ad(bytes.fromhex("020106 00 ffff")) == [(1, b"\\x06")], "A zero length ends the list"
       assert parse_ad(b"") == [] and parse_ad(b"\\x01\\x0a") == [(10, b"")], "A structure may have a type and no value"
       try:
           parse_ad(bytes.fromhex("0509 4142"))
       except ValueError:
           pass
       else:
           raise AssertionError("Reject a structure that is cut off")
       '''),
    EX('ble-ex-hop', 'Channel selection algorithm 1', 'py',
       '''Write `next_channel(last, hop, used)` for channel selection algorithm #1. `used` is the sorted list of usable data channels (0 to 36). The unmapped channel is `(last + hop) % 37`. If it is in `used`, that is the answer; otherwise remap it: `used[unmapped % len(used)]`. Print the first seven channels used when the first channel is 0, the hop is 5 and every channel is usable.''',
       '''
       def next_channel(last, hop, used):
           unmapped = (last + hop) % 37
           if unmapped in used:
               return unmapped
           return used[unmapped % len(used)]

       ch, seq = 0, []
       for _ in range(7):
           ch = next_channel(ch, 5, list(range(37)))
           seq.append(ch)
       print(seq)
       ''',
       hints=['Start from the last channel and add the hop increment, then wrap at 37.', 'Remapping picks from the list of used channels by index, so it only matters when the unmapped channel is excluded.'],
       why='''With all channels used the sequence is 5, 10, 15, 20, 25, 30, 35: simply `5k mod 37`. A sniffer that has caught the `CONNECT_IND` (access address, CRC initial value, hop increment, channel map) can compute exactly this and follow the link; one that missed it cannot, which is why following an existing connection is much harder than seeing advertisements.''',
       starter='''
       def next_channel(last, hop, used):
           return 0
       ''',
       check='''
       full = list(range(37))
       assert next_channel(0, 5, full) == 5 and next_channel(35, 5, full) == 3, "(35 + 5) % 37 = 3"
       used = [c for c in full if c != 5]
       assert next_channel(0, 5, used) == used[5 % 36], "Channel 5 is not used, so remap by index: used[5 % 36]"
       '''),
    EX('rfdev-layers-ex-resend', 'Repeated, or new?', 'py',
       '''A sniffer lists the SN bits of the data packets that *one* device sent in a connection. Write `resent(bits)` that returns the positions (from 0) of repeated packets. A packet is a repeat if its SN equals the SN of the packet before it.''',
       '''
       def resent(bits):
           return [i for i in range(1, len(bits)) if bits[i] == bits[i - 1]]
       ''',
       hints=['A new packet always carries the other value.'],
       why='The share of repeats is a good measure of link quality, and it needs no key. If the sniffer itself missed packets, the count is only an estimate: say so.',
       starter='def resent(bits):\n    return []',
       check='''
       assert resent([0, 1, 0, 1]) == []
       assert resent([0, 1, 1, 0, 0, 0, 1]) == [2, 4, 5]
       assert resent([]) == [] and resent([1]) == []
       '''),

    EX('ble-ex-method', 'Choose the pairing method', 'think',
       '''For each device, say which pairing method will result and whether a man in the middle would be detected: (a) a phone and a fitness band with no screen and one button; (b) a phone and a car head unit, both showing a 6-digit number and each with a Yes/No choice, both supporting Secure Connections; (c) a phone and a BLE keyboard that has keys but no display; (d) a phone and a door lock that comes with a QR code on its box.''',
       '''(a) Just Works (the band has no display and cannot confirm a number): a man in the middle is **not** detected.
(b) Numeric Comparison: the user compares the numbers; a man in the middle is detected (the numbers would differ).
(c) Passkey Entry: the phone shows a 6-digit passkey and the user types it on the keyboard; a man in the middle is detected, and with legacy pairing a recorded exchange is still weak.
(d) Out of Band: the phone scans the QR code, which carries a secret the attacker did not see on the air; this is the only option for a screen-less device that needs authenticated pairing.''',
       hints=['The deciding factor is the weaker of the two I/O capabilities, plus whether out-of-band data is available.'],
       why='''Pairing security is the **minimum** of what both ends can do. A device that cannot display or confirm anything forces Just Works for everybody who pairs with it, unless the manufacturer adds a different channel (a QR code, NFC, a button press combined with proximity) that the attacker cannot observe.'''),

    EX('rfdev-layers-ex-shape', 'What do the lengths say?', 'think',
       '''A paired and encrypted BLE lock is idle. The sniffer shows only empty packets. Then you see, from the phone, one packet of length 18, and from the lock one of length 9, and a second later one of length 12 from the lock. Explain what probably happened, and what you cannot know. Each length includes a 4-byte MIC; L2CAP takes 4 bytes.''',
       '''Without MIC and L2CAP the ATT messages have 10, 1 and 4 bytes. Ten bytes fit a write request (opcode, 2-byte handle, 7 bytes of value). One byte fits the write response. Four bytes from the lock fit a notification with one byte of value, probably a new state. So the phone probably gave a command, the lock accepted it, and a second later it reported a change, perhaps when the motor had finished.
Not known: whether it was “lock” or “unlock”, which characteristic was written and who held the phone. The report should call this an interpretation of lengths and times, not a decoded command.''',
       hints=['Subtract 8 from each length first.', 'Which ATT messages have only one byte?'],
       why='This is honest traffic analysis: a likely story, its basis and its limits.'),

    EX('ble-ex-route', 'Which way does the sound go?', 'think',
       '''Name the link, the protocol and the codec for each: (a) music to headphones; (b) a call on that headset; (c) a GPS receiver seen as a serial port; (d) LE Audio hearing aids.''',
       '''(a) The data link (ACL); AVDTP, as A2DP lays down; a codec that both ends support: SBC, or an optional one such as AAC.
(b) A voice link (SCO or eSCO) for the speech; RFCOMM for the hands-free commands; a speech codec, such as mSBC.
(c) The data link (ACL); RFCOMM, with the Serial Port Profile; no codec, because positions are data and not sound.
(d) The Low Energy radio; LE Audio\'s own profiles, not A2DP; LC3.''',
       hints=['Ask first whether late data is still useful. That decides between the data link and the voice link.', 'One of the four carries no sound, and one does not use Classic at all.'],
       why='''“Bluetooth sound” is three different paths. If music is fine and a call sounds dull, the headphones are not broken: the call takes another link and another codec.'''),

    CHECK('ble-checkpoint', 'Bluetooth checkpoint',
          Q('Why must advertising data be treated as public?', [('It is encrypted with a shared key', False), ('It is sent in clear on fixed channels to anyone who listens, before any pairing', True), ('It only reaches paired devices', False), ('It is hashed', False)],
            'Advertising happens before any connection or key exists, so every scanner in range reads it.'),
          Q('A sniffer joins a BLE connection in the middle, and every packet has a wrong CRC. Best explanation?', [('Strong interference', False), ('It does not know the CRC start value of this connection', True), ('The packets are encrypted', False)], 'The value was sent in CONNECT_IND.'),
          Q('Does frequency hopping keep a listener out?', [('Yes, that is its purpose', False), ('No: the sequence is calculated from openly sent values', True)], 'It protects against interference.'),
          Q('A lock has no display and no keyboard. Which pairing method does it get, and what does that give up?', [('Numeric Comparison; nothing', False), ('Just Works; it does not authenticate the other end, so it cannot detect a man in the middle', True), ('Passkey Entry; nothing', False), ('Out of Band; a longer key', False)],
            'With NoInputNoOutput on a side, the method is Just Works. Only a separate channel (out of band) can fix that.'),
          Q('Why does flipping one bit of the Pairing Request break the pairing in the lab?', [('The CRC fails', False), ('Flipping a bit in transit makes the two sides\' confirm values disagree; an active attacker who rewrites the feature exchange and pairs with each side separately can still force Just Works', True), ('The request is encrypted', False), ('The lock rejects unknown bits', False)],
            'Flipping a bit in transit makes the two sides\' confirm values disagree; an active attacker who rewrites the feature exchange and pairs with each side separately can still force Just Works, and a device that insists on an authenticated method is what stops that.'),
          Q('What stops an attacker replaying a recorded encrypted BLE packet into the link?', [('The access address', False), ('The packet counter in the nonce: the receiver\'s counter has moved on, so the MIC check fails', True), ('The CRC', False), ('The channel hop', False)],
            'The counter is part of the AES-CCM nonce, so a replay decrypts to garbage and its MIC fails. The CRC is not keyed and protects only against noise.'),
          Q('What does LE Secure Connections add over legacy pairing?', [('A longer advertising packet', False), ('Elliptic-curve Diffie-Hellman, so a recording of the pairing no longer gives the key', True), ('A bigger MTU', False), ('Frequency hopping', False)],
            'The Diffie-Hellman private values never cross the air, so a passive recording is not enough to derive the long-term key.')),

    CHECK('ble-classic-checkpoint', 'Classic checkpoint',
          Q('Why can a Classic HCI log expose a link key?', [('Inquiry broadcasts it', False), ('SDP publishes it', False), ('The controller hands it to the host', True), ('HCI is a radio link that anyone can hear', False)],
            'The link manager in the controller makes the key and passes it over HCI to the host, which stores it. A log of HCI records that message.'),
          Q('An SBC source keeps its settings as a song falls silent. What happens to the bit rate?', [('It falls', False), ('It stays the same', True), ('It drops to zero', False), ('It rises', False)],
            'The settings alone fix the length of a frame, and a frame always stands for the same stretch of sound. Silence takes as many bits as noise.'),
          Q('Why does music turn dull when a headset microphone opens?', [('A two-way voice mode takes over', True), ('LE Audio takes over', False), ('SDP closes the channel', False), ('The hopping stops', False)],
            'A2DP sends sound one way. For the microphone the headset changes to a voice link with a speech codec.')),

    PROJECT('ble-project-a2dp', 'Follow a music stream', 'intermediate', 60, ['Wireshark', 'HCI', 'AVDTP', 'Python'],
            P('''A phone finds a pair of headphones, agrees on a codec and starts to play. The supplied capture holds everything that crossed HCI meanwhile. It is made up: no device took part, and the address is invented. Never capture other people\'s devices.'''),
            H3('Save the capture'),
            WIDGET('wavedl', title='The capture as hex', about='A text file. One line of Python turns it into a capture file.', files=[shipped('a2dp-hex.txt')]),
            P('''In the folder with the download, save it as `a2dp.pcap`. The command prints nothing. Then open the file in Wireshark.'''),
            SH('''python3 -c "open('a2dp.pcap', 'wb').write(bytes.fromhex(open('a2dp-hex.txt').read()))"'''),
            P('''The names in this project are those of tshark 4.2. Wireshark 5.0 was **NOT RUN** and may word some of them differently.'''),
            H3('Channels and commands'),
            P('''List the PSMs that the phone opens, in order: they stand in the L2CAP connection requests. One of them appears twice. Say why. Then type `btavdtp` into the filter bar and list the AVDTP commands.'''),
            H3('What the sink offers, what the source sets'),
            P('''Compare the answer to *GetCapabilities* with the command *SetConfiguration*. For each, write down the sample rates, modes, blocks, bands (Wireshark says *subbands*) and bitpool. Both give the bitpool as a range, 2 to 53. So which bitpool does the music use? The next step finds out.'''),
            H3('Cut a media packet into frames'),
            P('''Clear the filter and choose one of the *SBC* packets at the end. In its details, find *Number of Frames*. Click it, and Wireshark marks one byte in the hex view: its lower four bits hold the 5. Everything after that byte is SBC frames. (Wireshark also calls each packet a frame; here the word means a piece of coded sound.)'''),
            P('''Right-click the packet in the list, copy it *as a Hex Stream*, and paste it into Python as `bytes.fromhex("...")`. Cut off everything up to and including the count byte. A frame begins `9c`, then a settings byte, then the bitpool. With the settings of the last step and this bitpool, compute the length of one frame. Check that five such frames fill the data exactly, and that each begins with `9c`.'''),
            H3('Work out the bit rate'),
            P('''Use the length you found and the formula of [the section on SBC](#ble/a2dp). You should get 129.5 kbit/s. Do not use the times of the packets: in this made-up file they only keep the packets in order. Why is the rate far below 328?'''),
            H3('Compare your findings'),
            TABLE(['Step', 'What the capture shows'], [
                ['PSMs', '`0x0001` for SDP, then `0x0019` for AVDTP twice: one channel for the commands, a second for the sound'],
                ['AVDTP commands', '*Discover*, *GetCapabilities*, *SetConfiguration*, *Open*, *Start*'],
                ['The sink offers', '44.1 and 48 kHz, all four modes, 4 to 16 blocks, 4 or 8 bands, bitpool 2 to 53'],
                ['The source sets', '44.1 kHz, joint stereo, 16 blocks, 8 bands, bitpool 2 to 53'],
                ['A media packet', '22 bytes up to and including the count byte, then 235 bytes: five frames of 47, each with bitpool 17'],
            ]),
            P('''The configuration allows a range, and each frame says which bitpool it uses. This source chose 17, not 53, so its frames are short and the rate is low. The program below does the last two steps. Save it as `frames.py`, and type the hex stream you copied in place of `HEXSTREAM`:'''),
            FILE('frames.py', '''
            import sys

            packet = bytes.fromhex(sys.argv[1])
            # 1 byte for the HCI type, 4 of HCI header, 4 of L2CAP, 12 of RTP, then the count byte
            count, data = packet[21] & 15, packet[22:]
            bitpool = data[2]
            # joint stereo, 16 blocks, 8 bands
            length = 4 + 4 * 8 * 2 // 8 + (8 + 16 * bitpool + 7) // 8
            if count * length != len(data) or any(data[i * length] != 0x9C for i in range(count)):
                sys.exit(f"{count} frames of {length} bytes do not fill {len(data)} bytes")
            print(f"{count} frames of {length} bytes fill {len(data)} bytes, bitpool {bitpool}")
            print(f"{8 * length * 44.1 / (8 * 16):.1f} kbit/s")
            '''),
            TERM('''
            $ python3 frames.py HEXSTREAM
            5 frames of 47 bytes fill 235 bytes, bitpool 17
            129.5 kbit/s
            ''', sample=False),
            WIDGET('wavedl', title='How the capture was made', about='This program puts the packets together and writes a2dp-hex.txt again.', files=[shipped('make_a2dp.py')]),
            P('''Optional, on your own Mac: `system_profiler SPBluetoothDataType` lists your Bluetooth devices. The command returned the Bluetooth inventory on macOS 26.7.5. Delete addresses, serial numbers and names before you share its output.''')),

    CALLOUT('tip', 'With a real sniffer', '[BLE and 802.15.4 with an nRF52840 Dongle](#rfdev-nrf) covers the boards, the firmware and the limits of a sniffer with one radio.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now calculate how long a BLE packet occupies the air, read an advertisement and a `CONNECT_IND`, follow the hops, the sequence bits and the ATT messages of a connection, follow a pairing exchange and its confirm values, explain how the link is encrypted and how replay and tampering are caught, choose and judge a pairing method, say how Classic streams music, and name the classes of Bluetooth weaknesses and what each teaches. Next: [Zigbee, Thread and Matter](#lowpower), the low-power mesh protocols that sit in smart homes. They solve the same problems with a different radio, IP networking, and a commissioning step that is even more important, because the devices are meant to stay in a house for ten years.'''),
]

terms = [
    ('BLE', 'Bluetooth Low Energy: the low-power Bluetooth radio introduced with Bluetooth 4.0'),
    ('advertising', 'a BLE device broadcasting a short packet on channels 37, 38 and 39 so others can find it; always unencrypted'),
    ('access address', 'a 32-bit value that identifies a BLE link; fixed for advertising and random for each connection'),
    ('CONNECT_IND', 'the advertising-channel packet that creates a connection and carries all its parameters'),
    ('GATT / ATT', 'the Generic Attribute Profile and Attribute Protocol: services, characteristics and their read, write and notify operations'),
    ('SMP', 'the Security Manager Protocol: BLE pairing and key distribution, on L2CAP channel 6'),
    ('Just Works', 'a pairing method with no user step and no protection against a man in the middle'),
    ('LTK / STK', 'long-term key (stored after bonding) and short-term key (from legacy pairing) used to derive the session key'),
    ('IRK / RPA', 'identity resolving key and the resolvable private address derived from it, for privacy'),
    ('LE Secure Connections', 'pairing with elliptic-curve Diffie-Hellman on P-256 (Bluetooth 4.2 and later)'),
    ('MIC (BLE)', 'the 4-byte AES-CCM tag on each encrypted link-layer packet'),
    ('bonding', 'storing the keys from pairing so the devices can re-encrypt on reconnection'),
    ('HCI', 'Host Controller Interface: the boundary between a Bluetooth host and its controller'),
    ('PDU', 'protocol data unit: the message of one layer, header and contents'),
    ('LE Coded PHY', 'a slower Bluetooth LE mode with error correction and longer range'),
    ('SN and NESN', 'one-bit packet number and expected number in a BLE connection'),
    ('channel map', 'the list of channels that a BLE connection may use'),
    ('supervision timeout', 'how long a BLE link may be silent before it counts as lost'),
    ('handle', 'the number of a row in a device’s attribute table'),
    ('piconet', 'a Bluetooth Classic network: one central and up to seven active peripherals that follow its clock and hopping pattern'),
    ('ACL link and SCO link', 'the data link of Bluetooth Classic, which repeats lost packets, and its voice link, which has slots reserved at fixed intervals (eSCO is the extended form)'),
    ('PSM', 'protocol/service multiplexer: the number that names the service when an L2CAP channel is opened, much like a port number'),
    ('SDP (Bluetooth)', 'Service Discovery Protocol: the directory of what a Bluetooth Classic device offers and how to reach it'),
    ('RFCOMM', 'the Bluetooth Classic protocol that imitates serial cables'),
    ('profile (Bluetooth)', 'the rulebook for one job: which protocols and settings both ends must use'),
    ('A2DP', 'Advanced Audio Distribution Profile: sends music from a source to a sink over Bluetooth Classic'),
    ('AVDTP', 'Audio/Video Distribution Transport Protocol: sets up the stream for A2DP and carries it'),
    ('SBC', 'Low Complexity Subband Coding: the lossy codec that every A2DP device supports'),
    ('bitpool', 'the number of bits that SBC may spend on each block; louder bands tend to get more of them'),
]

CHAPTER = chapter('ble', 'Bluetooth and Bluetooth Low Energy',
                  'The BLE radio and stack, advertising, connections and hopping, GATT and ATT, pairing methods and the confirm values, link-layer AES-CCM, LE Secure Connections, and a captured pairing and encrypted command to open in Wireshark and a hex viewer; and Bluetooth Classic, A2DP and the SBC codec',
                  'rfdev-wifimon', 145,
                  ['Calculate BLE airtime on LE 1M, LE 2M and both LE Coded codings',
                   'Read a BLE advertisement and a CONNECT_IND, check a CRC, and compute both hopping rules',
                   'Decode ATT messages, and say what stays visible after encryption',
                   'Explain pairing phases and methods, and why Just Works gives no protection against a man in the middle',
                   'Verify pairing confirm values and decrypt and authenticate link-layer packets with a given key',
                   'Explain how replay and tampering are detected, why rewriting the pairing exchange can still force Just Works, and what LE Secure Connections changes',
                   'Say how Classic shares a piconet, and what crosses HCI',
                   'Compute an SBC frame length and bit rate, and say why a call sounds different from music',
                   'Name the classes of Bluetooth weaknesses and write a checklist for a BLE device'],
                  blocks, terms, part='net', file='19b-ble.gm', section='Wireless',
                  needs=['wifi', 'crypto-symmetric', 'crypto-asymmetric'],
                  summary=[
                      'Two radios share the Bluetooth name. Classic carries music with A2DP and SBC. BLE advertises on three fixed channels, connects, and encrypts the link with AES-CCM.',
                      'Advertising data is always unencrypted. A resolvable private address changes; only a device that holds the identity resolving key can tell who it belongs to.',
                      'CONNECT_IND carries the parameters needed to follow a connection. Frequency hopping protects against interference, not against listeners.',
                      'The pairing method follows from the I/O capabilities of both sides. Just Works does not authenticate the other end, so it cannot detect a man in the middle.',
                      'A flipped bit in an encrypted packet fails the MIC. A replayed packet fails because the packet counter in the nonce has moved on.',
                      'LE Secure Connections uses elliptic-curve Diffie-Hellman, so a recording of the pairing no longer gives the key. Just Works in that mode still has no authentication of the other end.',
                  ])
