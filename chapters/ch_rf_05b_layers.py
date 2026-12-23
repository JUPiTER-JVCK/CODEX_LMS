from rf import *
from wl import DUMP

# Part "RF & Wireless Instruments", chapter 9 of 10: BLE and IEEE 802.15.4 from chips to application, with bytes from ble-pairing, zigbee-join and thread-mle.
# Lab: rflayers (src/ws-9-rf-b.js). The channel-selection and spreading code was checked against published sample values; see test/rf.py.
B, Z, T = 'ble-pairing', 'zigbee-join', 'thread-mle'
HDRS = ', '.join('(%d, 0x%02x, %d)' % (n, frame(B, n)[14], frame(B, n)[15]) for n in range(5, 13))

blocks = [
    P('''You press “unlock” on a phone. The word is six letters long. What crosses the air is more than four times as many bytes, on a channel that nobody chose by hand, inside a packet that was numbered, checked, encrypted and acknowledged. Each of these jobs belongs to a **layer**, and each layer is a place where something can be measured, can fail, or can be attacked.
    [Bluetooth and BLE](#ble) and [Zigbee, Thread and Matter](#lowpower) explained these systems from the point of view of security. This chapter goes through the same captures from the bottom up, as a [sniffer](#rfdev-nrf) sees them, and slowly enough to reach the bits. At the end you can look at a line in Wireshark and say which layer produced it.'''),
    permission('The captures here are synthetic. With live equipment, follow only your own peripherals and your own mesh.'),
    no_hardware('All packets come from the three lab captures `ble-pairing`, `zigbee-join` and `thread-mle`.'),

    H2('Two stacks side by side', 'stacks'),
    ASCII('''
                       ⟪b:Bluetooth LE⟫                 ⟪g:Zigbee⟫                 ⟪m:Thread, Matter⟫
                  ┌───────────────────────┬───────────────────────┬───────────────────────┐
      ⟪d:meaning⟫     │ profile: lock, battery│ ZCL: on/off, lighting │ Matter clusters       │
                  ├───────────────────────┼───────────────────────┼───────────────────────┤
      ⟪d:access⟫      │ GATT and ATT          │ APS: endpoints, groups│ CoAP or Matter, UDP   │
                  ├───────────────────────┼───────────────────────┼───────────────────────┤
      ⟪d:network⟫     │ (none: one hop)       │ NWK: mesh routing     │ IPv6, 6LoWPAN, mesh   │
                  ├───────────────────────┼───────────────────────┴───────────────────────┤
      ⟪d:link⟫        │ L2CAP + link layer    │ ⟪y:IEEE 802.15.4 MAC⟫                             │
                  ├───────────────────────┼───────────────────────────────────────────────┤
      ⟪d:radio⟫       │ GFSK, 40 channels     │ ⟪y:IEEE 802.15.4 PHY⟫: O-QPSK, 16 channels        │
                  └───────────────────────┴───────────────────────────────────────────────┘
    '''),
    P('''Zigbee and Thread are identical in the two lowest rows. That is why one sniffer firmware serves both, and why a Zigbee frame and a Thread frame can sit next to each other on the same channel. They separate only at the network layer. Bluetooth shares nothing with them except the frequency band.'''),
    WIDGET('rflayers'),
    P('''Choose a system and a message size. The bars show who uses the bytes, and the line below shows how long the radio is busy. With a message of one byte, the application is the smallest part of its own packet.'''),

    H2('Bluetooth LE, the radio', 'ble-phy'),
    P('''BLE uses 40 channels, each 2 MHz wide. Three of them, 37, 38 and 39, are for advertising. They were placed at 2402, 2426 and 2480 MHz to [avoid the three usual Wi-Fi channels](#rf-physics/sharing). The other 37 carry connections. Bits are sent as [GFSK](#sdr-signals/demod): a little above the centre for a 1, a little below for a 0.
    There are four ways to send, called **PHYs**. They use the same channels and differ in speed and reach:'''),
    TABLE(['PHY', 'Symbols per second', 'Data', 'Idea'], [
        ['LE 1M', '1 million', '1 Mb/s', 'the original; every device has it'],
        ['LE 2M', '2 million', '2 Mb/s', 'half the time on air, slightly less range'],
        ['LE Coded, S=2', '1 million', '500 kb/s', 'two symbols for each bit'],
        ['LE Coded, S=8', '1 million', '125 kb/s', 'eight symbols for each bit; about four times the range outdoors at best'],
    ], 'One radio, four speeds'),
    P('''An uncoded packet has a simple shape. Everything before the PDU exists only for the radio:'''),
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
    In a coded packet the receiver learns from a small field near the beginning whether S=2 or S=8 follows. A sniffer that does not support the coded PHY sees nothing at all, not even an error. When your capture is silent, ask which PHYs your firmware knows.'''),
    H3('Check the CRC yourself', 'ble-crc'),
    P('''The last three bytes of every packet are the CRC. On advertising channels its starting value is the published `0x555555`. In a connection it is a value from `CONNECT_IND`. Here is the first packet of the lab capture, checked by hand:'''),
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
    ''' % (frame(B, 1)[14:].hex(), frame(B, 5)[14:].hex(), frame(B, 4)[32:35].hex())),
    P('''The second line is instructive. A sniffer that joins in the middle of a connection does not know the start value, so *every* packet looks damaged. The start value acts as a small extra address. It is not a secret, because it was sent openly in packet 4.'''),

    H2('Bluetooth LE, the link layer', 'ble-link'),
    P('''This layer finds partners, keeps two devices in step, repeats lost packets and encrypts. It is the layer that a sniffer shows best.'''),
    H3('Advertising data is a list', 'ble-ad'),
    P('''The payload of an advertising packet is a chain of small structures: length, type, value. By now this should look familiar. Beware of the difference, though. Here the length **includes the type byte**:'''),
    RUN('''
    data = bytes.fromhex("%s")

    TYPES = {0x01: "flags", 0x03: "16-bit services", 0x09: "complete name", 0x0A: "transmit power", 0x16: "service data", 0xFF: "manufacturer data"}

    def structures(raw):
        while raw and raw[0]:
            size = raw[0]
            if size + 1 > len(raw):
                raise ValueError("structure is cut off")
            yield raw[1], raw[2:1 + size]
            raw = raw[1 + size:]

    for kind, value in structures(data):
        shown = value.decode() if kind == 9 else value[::-1].hex() if kind == 3 else value.hex()
        print(f"{kind:#04x} {TYPES.get(kind, 'unknown'):18} {shown}")
    ''' % frame(B, 1)[22:38].hex()),
    P('''The old advertising packet has room for only 31 bytes of this. Therefore a device may offer a second helping: a scanner sends a **scan request**, and the device answers with a **scan response**. Note what this means for you. Asking is a transmission. A *passive* scanner never asks and may miss the name that a phone shows. Since Bluetooth 5, **extended advertising** puts a short pointer on channels 37 to 39 and the full data on one of the other channels. A simple sniffer sees the pointer and not the data.'''),
    H3('Sequence numbers with two bits', 'ble-seq'),
    P('''In a connection, the central device speaks at every event, and the peripheral answers after exactly 150 µs. How do both know that nothing was lost? Each data packet carries two bits. **SN** is the number of this packet, 0 or 1. **NESN** is the number that the sender expects *next* from the other side. One bit is enough, because there is never more than one packet under way in each direction. Read the real headers of the capture:'''),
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
    H3('Where next? Two hopping rules', 'ble-hop'),
    P('''Both devices calculate the next channel, and nobody announces it. Rule 1 adds a fixed step. Rule 2, introduced with Bluetooth 5, mixes the event number with a value from the access address and gives a sequence without a visible pattern. If the result is a channel that is switched off in the **channel map**, it is mapped to one that is allowed:'''),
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
    H3('When does the link give up?', 'ble-timing'),
    P('''Three numbers from `CONNECT_IND` shape the life of a connection. The **interval** is the time between events. The **latency** says how many events the peripheral may sleep through. The **supervision timeout** says how long silence is tolerated:'''),
    RUN('''
    raw = bytes.fromhex("%s")                       # interval, latency, timeout from packet 4
    interval, latency, timeout = (int.from_bytes(raw[i:i + 2], "little") for i in (0, 2, 4))
    print("interval", interval * 1.25, "ms   latency", latency, "  timeout", timeout * 10, "ms")
    print("events before the link is declared lost:", int(timeout * 10 / (interval * 1.25)))

    for name, ms, sleep in (("game controller", 7.5, 0), ("this lock", 30, 0), ("thermometer", 1000, 4)):
        print(f"{name:16} wakes every {ms * (sleep + 1):7.1f} ms, {86_400_000 / (ms * (sleep + 1)):12,.0f} times a day")
    ''' % frame(B, 4)[38:44].hex()),
    P('''An interval is a compromise between reaction time and battery life, and it is a decision of the product’s firmware. If a device “feels slow” or empties its battery in a week, look here first.'''),

    H2('Bluetooth LE, L2CAP and ATT', 'ble-att'),
    P('''Above the link layer, a tiny header of 4 bytes, **L2CAP**, says how long the message is and who should get it. Channel 4 is the attribute protocol **ATT**, 5 is signalling, and 6 is the security manager that does the pairing. If a message is longer than one packet, L2CAP continues it in the next, marked with LLID 1.
    ATT itself is astonishingly simple. The device has a numbered table, and the partner reads or writes rows by their number, the **handle**:'''),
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
    P('''This is a synthetic conversation. Read it as a story. The phone writes the value `01 "UNLOCK"`. The lock refuses, “not encrypted”. The phone pairs, encrypts and tries again, and now the lock accepts and notifies the new state. **The single most important security decision of a BLE product is that one entry in the “allowed” column.** If the firmware’s author forgot it, any phone in range can write to handle `0x0012`, and no pairing in the world helps. [Bluetooth and BLE](#ble/gatt) has the details of permissions and [the pairing itself](#ble/pairing).'''),
    P('''After encryption starts, this whole layer disappears from your view. Compare packets 16 and 17 of the capture: you see the lengths 18 and 9 and nothing else. Subtract 4 bytes of MIC and 4 of L2CAP and you still know how long the ATT messages were: 10 and 1. A command and a bare acknowledgement. **Encryption hides contents and leaves shapes.**'''),

    H2('IEEE 802.15.4, the radio', 'wpan-phy'),
    P('''The designers of this radio wanted something different: a sensor with a tiny battery should be heard by a neighbour through the noise of everything else at 2.4 GHz. They spend bandwidth to buy robustness. Four bits at a time are looked up in a table, and each group of four becomes a fixed pattern of **32 chips**. The receiver compares what it hears with all 16 patterns and takes the most similar one:'''),
    RUN('''
    import random

    ZERO = "11011001110000110101001000101110"                             # the pattern for the value 0

    def pattern(value):
        turned = ZERO[-4 * (value %% 8):] + ZERO[:-4 * (value %% 8)] if value %% 8 else ZERO
        if value >= 8:                                                     # the other eight: every second chip inverted
            turned = "".join(c if i %% 2 == 0 else "10"[int(c)] for i, c in enumerate(turned))
        return turned

    TABLE = [pattern(v) for v in range(16)]
    different = lambda a, b: sum(x != y for x, y in zip(a, b))
    print("closest pair of patterns differs in", min(different(a, b) for a in TABLE for b in TABLE if a != b), "of 32 chips")

    random.seed(15)
    message = bytes.fromhex("%s") * 50                                     # the first Zigbee frame of the capture, 50 times
    nibbles = [n for byte in message for n in (byte & 15, byte >> 4)]      # the low half goes first

    for wrong in (0.05, 0.15, 0.25, 0.35):
        heard = ["".join(c if random.random() > wrong else "10"[int(c)] for c in TABLE[n]) for n in nibbles]
        best = [min(range(16), key=lambda v: different(TABLE[v], h)) for h in heard]
        errors = sum(a != b for a, b in zip(best, nibbles))
        print(f"{wrong:4.0%%} of the chips wrong: {errors:4} of {len(nibbles)} symbols wrong")
    ''' % frame(Z, 1).hex()),
    P('''Even with every seventh chip wrong, almost every symbol survives. That is where the good sensitivity in [the noise table](#rf-physics/noise) comes from. The price is speed: 2 million chips a second carry only 250,000 bits. The trick is a form of **spread spectrum**, the same family of ideas that lets a GPS receiver work with signals far below the noise.'''),
    ASCII('''
      ┌────────────────────┬──────┬────────┬─────────────────────────────────┐
      │ ⟪d:preamble, 4 zero⟫   │ ⟪y:SFD⟫  │ ⟪b:length⟫ │ ⟪g:MAC frame⟫, at most 127 bytes    │
      │ ⟪d:bytes⟫              │ ⟪y:A7⟫   │ 1 byte │ (the last 2 are the checksum)   │
      └────────────────────┴──────┴────────┴─────────────────────────────────┘
       ⟪d:32 µs for every byte⟫
    '''),
    P('''**127 bytes** is the hard limit for everything above, and it shapes both Zigbee and Thread. The channels are 5 MHz apart, from 11 (2405 MHz) to 26 (2480 MHz). A network stays on one of them for months. There is no hopping, so the choice matters: [look for the gaps between the Wi-Fi channels](#rf-physics/coexistence).'''),

    H2('IEEE 802.15.4, the MAC', 'wpan-mac'),
    P('''A frame begins with two bytes of **frame control**, and they decide the length of everything that follows. Addresses may be absent, short (2 bytes) or long (8 bytes), and network numbers may be left out. Here is a small decoder and four real frames:'''),
    RUN('''
    TYPES = {0: "beacon", 1: "data", 2: "acknowledgement", 3: "command"}

    def mac(raw):
        control = int.from_bytes(raw[:2], "little")
        pos, out = 3, {"type": TYPES.get(control & 7, "?"), "seq": raw[2], "ack wanted": bool(control & 0x20), "secured": bool(control & 8)}
        dst, src, same_pan = control >> 10 & 3, control >> 14 & 3, control & 0x40
        def take(count):
            nonlocal pos
            value = raw[pos:pos + count][::-1].hex(); pos += count
            return value
        if dst:
            out["pan"] = take(2); out["to"] = take(2 if dst == 2 else 8)
        if src:
            if not same_pan:
                out["from pan"] = take(2)
            out["from"] = take(2 if src == 2 else 8)
        return out, pos

    for text in ("%s", "%s",
                 "%s", "%s"):
        fields, size = mac(bytes.fromhex(text))
        print(size, fields)
    ''' % tuple(frame(Z, n).hex() for n in (1, 2, 3, 5))),
    P('''Read them in order, and you see a device join. It asks everybody “which networks are here?”. The coordinator answers with a beacon. The newcomer introduces itself with its long factory address. From then on it uses a short one, because every byte costs 32 µs of battery. After joining, frames show the short address only, so note the pair *long and short address* while you can. It is sent openly in the association response, packet 4.'''),
    CALLOUT('gotcha', '“Secured: False” does not mean unencrypted', 'The last frame is a normal Zigbee data frame, and its MAC layer says that it is not secured. That is true for *this* layer. Zigbee encrypts one floor higher, in the network layer. Thread and Matter do it the other way round: the MAC is secured. Always say **which layer** you mean when you write “encrypted”.'),
    H3('Who may speak?', 'csma'),
    P('''There is no conductor. Before sending, a device waits for a short random time and then listens for 128 µs. If the channel is busy, it waits again, for longer on average. This is **CSMA/CA**, the same politeness that [Wi-Fi uses](#rf-physics/sharing), with other numbers. The acknowledgement follows 192 µs after the frame and has no address at all, only the sequence number:'''),
    RUN('''
    BYTE = 32                                                    # microseconds

    def exchange(frame_bytes):
        wait = 3.5 * 320 + 128                                   # average first backoff, then listening
        data = (6 + frame_bytes) * BYTE
        return wait, data, 192, (6 + 5) * BYTE

    for name, size in (("toggle a lamp", 48), ("largest frame", 127)):
        parts = exchange(size)
        print(f"{name:14}", [round(p) for p in parts], "=", round(sum(parts)), "us")
    print("at best", round(1e6 / sum(exchange(127))), "full frames a second,", round(1e6 / sum(exchange(127)) * 127 * 8 / 1000), "of the nominal 250 kb/s")
    '''),
    P('''In a mesh every hop repeats this. A command that travels over three routers occupies the channel three times, with the acknowledgements. Large mesh networks therefore slow down through their own traffic long before the 250 kb/s are reached.
    An acknowledgement here means only “the next hop received it”. Whether the lamp switched on is a question for the application layer, which has its own, optional confirmation. In a fault report, name the acknowledgement you mean.'''),

    H2('Zigbee above the MAC', 'zigbee-up'),
    P('''Packet 5 is a complete Zigbee message. Count the layers in it:'''),
    DUMP(Z, 5, 0, 48, '''
    61 88 03 2b 1a 00 00 4d 3c  MAC: data, network 0x1a2b, from 0x3c4d to 0x0000 (this hop)
    48 02 00 00 4d 3c 1e 29  NWK: from 0x3c4d to 0x0000 (the whole way), radius 30
    28 e8 03 00 00  security: network key, frame counter 1000
    02 00 00 00 00 4b 12 00  the sender's long address, needed for the nonce
    00  number of the network key
    31 d7 82 fd 1b de 2e 82 08 7a 3c  encrypted: 8 bytes APS and 3 bytes ZCL
    f9 d6 5d 25  MIC, 4 bytes
    36 41  MAC checksum
    '''),
    P('''There are **two pairs of addresses**. The MAC pair belongs to this hop and changes at every router. The network pair stays the same from end to end. It is the same division of labour as [Ethernet and IP](#net-local). In a mesh capture, compare them: if they differ, you are looking at a router’s relay, not at the original sender.
    What is inside the encrypted part? The **APS** header names an *endpoint* (which lamp of a double lamp), a *cluster* (which function) and a *profile*. Then the **ZCL** gives the command. Three bytes can switch a light:'''),
    ANAT('A ZCL command', [('01', 'frame control: a command for this cluster, from client to server'), ('29', 'transaction number 41, repeated in the answer'), ('02', 'command 2 of the On/Off cluster (0x0006): toggle')]),
    P('''Reports from sensors have the same frame with other numbers. A temperature is cluster `0x0402`, attribute 0, type `0x29` (signed 16 bits), in hundredths of a degree:'''),
    RUN('''
    def report(raw):
        control, transaction, command = raw[:3]
        if command != 0x0A:
            raise ValueError("not an attribute report")
        out, pos = [], 3
        while pos < len(raw):
            attribute, kind = int.from_bytes(raw[pos:pos + 2], "little"), raw[pos + 2]
            size, signed = {0x10: (1, False), 0x20: (1, False), 0x21: (2, False), 0x29: (2, True)}[kind]
            out.append((attribute, int.from_bytes(raw[pos + 3:pos + 3 + size], "little", signed=signed)))
            pos += 3 + size
        return out

    for text in ("182a0a" "0000" "29" "5c08", "182b0a" "0000" "29" "a2fe"):
        attribute, value = report(bytes.fromhex(text))[0]
        print(f"attribute {attribute}: {value / 100:.2f} C")
    '''),
    P('''The **frame counter** in the security header is the protection against [replay](#sdr-signals/security). Every device remembers the last counter from each neighbour and drops anything that is not higher. So the counter must survive a loss of power. A device whose firmware starts again from zero after a battery change is ignored by its neighbours until the count passes the old value, or worse, the neighbours’ firmware has been made tolerant to avoid the complaint. Either is worth testing in your own lab, and visible in a capture without any key.'''),

    H2('Thread: the internet in 127 bytes', 'thread-up'),
    P('''Thread carries real IPv6 packets. An IPv6 header has 40 bytes and UDP adds 8. Of the 127 bytes, 21 or more belong to the MAC with its security, so 48 bytes of header would leave little for the message. The adaptation layer **6LoWPAN** solves this by leaving out whatever the receiver can work out for itself:'''),
    TABLE(['Field of the IPv6 header', 'Normal size', 'Compressed', 'Why it can go'], [
        ['Version, traffic class, flow label', '4', '0', 'nearly always the same: 6, 0, 0'],
        ['Payload length', '2', '0', 'follows from the length of the radio frame'],
        ['Next header', '1', '0', 'the UDP part announces itself'],
        ['Hop limit', '1', '0', 'two bits are enough for 1, 64 and 255'],
        ['Source address', '16', '0', 'link-local addresses are built from the MAC address'],
        ['Destination address', '16', '0 or 1', 'the same; common multicast addresses fit into one byte'],
        ['UDP header', '8', '7', 'the length goes; the checksum stays'],
    ], 'What 6LoWPAN leaves out in the best case'),
    RUN('''
    def compress(hop_limit, src_from_mac, dst_from_mac, dst_multicast_byte, sport, dport, checksum):
        first = 0b011_11_1_00 | {1: 1, 64: 2, 255: 3}.get(hop_limit, 0)
        second = (0b0011 if src_from_mac else 0) << 4
        inline = b"" if hop_limit in (1, 64, 255) else bytes([hop_limit])
        if dst_multicast_byte is not None:
            second |= 0b1011
            inline += bytes([dst_multicast_byte])
        elif dst_from_mac:
            second |= 0b0011
        udp = bytes([0xF0]) + sport.to_bytes(2, "big") + dport.to_bytes(2, "big") + checksum
        return bytes([first, second]) + inline + udp

    small = compress(255, True, False, 0x02, 19788, 19788, bytes.fromhex("beab"))
    print("fe80::... to ff02::2, UDP 19788")
    print("uncompressed: 48 bytes, compressed:", len(small), "->", small.hex(" "))

    LINK = 127 - 9 - 6 - 4 - 2                                   # MAC header, security header, MIC, checksum
    print("room for data, uncompressed:", LINK - 1 - 48, "  compressed:", LINK - len(small))
    '''),
    P('''In our lab capture the header is sent uncompressed. The byte `41` at the beginning, the **dispatch**, says so, and it was chosen to make the packet easier to read. Look at real Thread traffic and you will usually find a first byte between `60` and `7f`: a compressed header.
    IPv6 also demands that packets of 1280 bytes can be delivered. 6LoWPAN cuts them into **fragments**, up to thirteen or more for one packet. If a single fragment is lost, the whole packet is lost. With 2 per cent loss for each frame, a packet of 13 fragments fails 23 times out of a hundred. Large messages over a weak mesh are the usual cause of “it works, but updates never finish”.'''),
    TABLE(['Above IPv6', 'Port', 'Purpose'], [
        ['MLE', 'UDP 19788', 'Thread neighbours find each other and exchange link quality; protected by the network key'],
        ['CoAP', 'UDP 5683, 61631 inside Thread', 'small requests and answers, like a tiny HTTP; Thread’s own management uses it'],
        ['Matter', 'UDP 5540', 'commands to devices, with its own encryption from end to end'],
        ['DNS-SD', 'through the border router', 'finding services'],
    ], 'Who speaks on top of Thread'),
    P('''Because the packets are IPv6, a **border router** can forward them without understanding them. That is the great difference from a Zigbee hub, which must translate every command and therefore sees everything in the clear. With Matter over Thread, the message is encrypted between phone and lamp, and once more on every radio hop. [Zigbee, Thread and Matter](#lowpower/matter) follows the keys.'''),

    H2('Which layer is it?', 'diagnose'),
    P('''Now use the layers for what they are good at, finding faults. Begin at the bottom and stop at the first “no”:'''),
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

    H2('Practice', 'practice'),
    EX('rfdev-layers-ex-ad', 'Parse advertising data', 'py',
       '''Write `ad(raw)` that returns a list of `(type, value)` pairs from advertising data. Each structure is one length byte, one type byte and `length - 1` bytes of value. A length of 0 ends the list. Raise `ValueError` if a structure runs past the end.''',
       '''
       def ad(raw):
           out, pos = [], 0
           while pos < len(raw) and raw[pos]:
               size = raw[pos]
               if pos + 1 + size > len(raw):
                   raise ValueError("structure is cut off")
               out.append((raw[pos + 1], raw[pos + 2:pos + 1 + size]))
               pos += 1 + size
           return out
       ''',
       hints=['The next structure begins `1 + length` bytes later.', 'The value is one byte shorter than the length says, because the type is counted too.'],
       why='These bytes come from strangers. A parser that trusts the length byte reads beyond the packet.',
       starter='def ad(raw):\n    return [(raw[1], raw[2:])]',
       check='''
       assert ad(bytes.fromhex("%s")) == [(1, b"\\x06"), (9, b"LabLock"), (3, b"\\x0f\\x18")]
       assert ad(bytes.fromhex("020106" "0000")) == [(1, b"\\x06")] and ad(b"") == []
       assert ad(b"\\x01\\x0a") == [(10, b"")]
       try:
           ad(bytes.fromhex("0509" "4142"))
       except ValueError:
           pass
       else:
           raise AssertionError("Reject a structure that is cut off")
       ''' % frame(B, 1)[22:38].hex()),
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
    EX('rfdev-layers-ex-fcf', 'How long is the MAC header?', 'py',
       '''Write `header_length(raw)` for the classic 802.15.4 frame format. The frame control field is the first two bytes, little-endian. Bits 10 and 11 give the destination address mode and bits 14 and 15 the source mode: 0 is none, 2 is short (2 bytes) and 3 is long (8 bytes). Each present address is preceded by a 2-byte PAN number, but the source PAN is left out when bit 6 is set. Do not forget the 2 bytes of frame control and the sequence number.''',
       '''
       def header_length(raw):
           control = raw[0] | raw[1] << 8
           size = {0: 0, 2: 2, 3: 8}
           dst, src = control >> 10 & 3, control >> 14 & 3
           total = 3
           if dst:
               total += 2 + size[dst]
           if src:
               total += size[src] + (0 if control & 0x40 else 2)
           return total
       ''',
       hints=['Start with 3 and add for each address that is present.'],
       why='Everything above the MAC begins at this offset. If it is wrong by two bytes, Zigbee looks like garbage.',
       starter='def header_length(raw):\n    return 9',
       check='''
       _z = [bytes.fromhex(h) for h in ("%s", "%s", "%s", "%s", "%s")]
       assert [header_length(f) for f in _z] == [7, 7, 17, 21, 9]
       ''' % tuple(frame(Z, n)[:12].hex() for n in range(1, 6))),
    EX('rfdev-layers-ex-shape', 'What do the lengths say?', 'think',
       '''A paired and encrypted BLE lock is idle. The sniffer shows only empty packets. Then you see, from the phone, one packet of length 18, and from the lock one of length 9, and a second later one of length 12 from the lock. Explain what probably happened, and what you cannot know. Each length includes a 4-byte MIC; L2CAP takes 4 bytes.''',
       '''Without MIC and L2CAP the ATT messages have 10, 1 and 4 bytes. Ten bytes fit a write request (opcode, 2-byte handle, 7 bytes of value). One byte fits the write response. Four bytes from the lock fit a notification with one byte of value, probably a new state. So the phone probably gave a command, the lock accepted it, and a second later it reported a change, perhaps when the motor had finished.
Not known: whether it was “lock” or “unlock”, which characteristic was written and who held the phone. The report should call this an interpretation of lengths and times, not a decoded command.''',
       hints=['Subtract 8 from each length first.', 'Which ATT messages have only one byte?'],
       why='This is honest traffic analysis: a likely story, its basis and its limits.'),
    CHECK('rfdev-layers-checkpoint', 'Layer by layer',
          Q('A sniffer joins a BLE connection in the middle, and every packet has a wrong CRC. Best explanation?', [('Strong interference', False), ('It does not know the CRC start value of this connection', True), ('The packets are encrypted', False)], 'The value was sent in CONNECT_IND.'),
          Q('Does frequency hopping keep a listener out?', [('Yes, that is its purpose', False), ('No: the sequence is calculated from openly sent values', True)], 'It protects against interference.'),
          Q('Why does a Zigbee frame contain two pairs of addresses?', [('One for this hop, one for the whole journey', True), ('One is a backup', False), ('One is encrypted', False)], 'As with Ethernet and IP.'),
          Q('How can 802.15.4 decode a symbol with several wrong chips?', [('It picks the most similar of 16 patterns', True), ('It asks for a repeat of each chip', False), ('It uses AES', False)], 'The patterns differ in many places.'),
          Q('A lamp’s hub got an 802.15.4 acknowledgement. What is certain?', [('The lamp is on', False), ('The next hop received the frame intact', True), ('The command was decrypted', False)], 'Only the application can say more.'),
          Q('Thread’s first byte after the MAC is `0x7e`. What is it?', [('A compressed IPv6 header', True), ('An uncompressed IPv6 header', False), ('A Zigbee network header', False)], '0x60 to 0x7f is the compressed form.')),

    H2('Glossary and next steps'),
    P('''You can now follow a message from chips and hops up to a command, and you can say on which layer your evidence stands. These radios are made for the distances inside a house. Next: [LoRa and LoRaWAN](#lora) sends a few bytes over kilometres and pays for the distance with time. Later, the [capstone](#rf-capstone) puts the instruments together, with a rule that is harder than any decoder: leave out what you cannot support.'''),
]

CHAPTER = chapter('rfdev-layers', 'BLE and 802.15.4, Layer by Layer',
                  'Read Bluetooth LE, Zigbee and Thread packets from the radio up: chips, CRCs, hopping, acknowledgements, addresses, attributes and compressed IPv6',
                  'rfdev-nrf', 130,
                  ['Place any BLE, Zigbee or Thread field on its layer', 'Calculate airtime for four BLE PHYs and for 802.15.4', 'Check a Bluetooth CRC, and compute both hopping rules', 'Decode advertising data, ATT messages, MAC headers and ZCL reports', 'Explain how 6LoWPAN fits IPv6 into 127 bytes', 'Find faults and threats one layer at a time'],
                  blocks, [('PDU', 'protocol data unit: the message of one layer, header and contents'), ('access address', 'the 32-bit number at the start of a BLE packet that tells connections apart'), ('LE Coded PHY', 'a slower Bluetooth LE mode with error correction and longer range'), ('SN and NESN', 'one-bit packet number and expected number in a BLE connection'),
                           ('channel map', 'the list of channels that a BLE connection may use'), ('supervision timeout', 'how long a BLE link may be silent before it counts as lost'), ('handle', 'the number of a row in a device’s attribute table'), ('chip', 'one element of a spreading pattern; 802.15.4 sends 32 for every 4 bits'),
                           ('CSMA/CA', 'listen first, wait a random time, then send'), ('APS', 'the Zigbee layer that addresses endpoints and clusters'), ('ZCL', 'Zigbee Cluster Library: the common commands and attributes'), ('6LoWPAN', 'the layer that compresses and fragments IPv6 for 802.15.4'), ('dispatch', 'the first byte of a 6LoWPAN frame, which says what follows'), ('border router', 'the device that connects a Thread mesh to other IP networks')],
                  part='rf', file='92e5-rfdev-layers.gm')
