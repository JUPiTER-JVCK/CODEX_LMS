from lib import *
import os
from wl import *

# Networking part, section "Wireless", chapter 2 of 5. Bluetooth and Bluetooth Low Energy. Capture: labs/wireless/ble-pairing.pcap.
# The pairing confirm function c1 and the session key are checked against the Bluetooth Core specification samples in test/wireless.py.
C = 'ble-pairing'

blocks = [
    P('''**Bluetooth** is the wireless link between a phone and its watch, headphones, car, lock, thermostat and a hundred smaller things. Two quite different radios share the name. **Bluetooth Classic (BR/EDR)** streams audio and files over a continuous connection. **Bluetooth Low Energy (BLE)**, added in 2010 as part of Bluetooth 4.0, is built for devices that send a few bytes now and then and must run for years on a coin cell. Most new devices, and nearly everything in the smart-home and wearable world, speak BLE, so this chapter follows BLE from the first advertisement to an encrypted command, using a capture of a made-up smart lock.
    The security questions are the ones from [the Wi-Fi chapter](#wifi), in a harder setting: how does a device with **no screen and no keyboard** agree a secret with a phone, how do keys survive between visits, and how does the link detect tampering and replay?'''),
    CALLOUT('warn', 'Only test what is yours',
            'The capture in this chapter is made up. If you later look at real Bluetooth devices, use your own, in your own space. Interfering with, tracking or connecting to other people\'s devices is illegal in most places. Real BLE sniffing needs special hardware (a Bluetooth LE sniffer dongle) and, for connections, catching the connection request on air, which is why captures of other people\'s sessions are rare and are not what this chapter is about.'),

    H2('Two radios, one name', 'family'),
    TABLE(['', 'Bluetooth Classic (BR/EDR)', 'Bluetooth Low Energy'], [
        ['Radio', '79 channels, 1 MHz wide, hopping about 1600 times a second', '40 channels, 2 MHz wide: 3 for advertising, 37 for data'],
        ['Use', 'continuous streams: audio, file transfer', 'short, occasional messages; sensors, locks, trackers'],
        ['Discovery', 'inquiry and paging', '**advertising** and scanning'],
        ['Key agreement', 'Secure Simple Pairing (elliptic-curve Diffie-Hellman)', 'LE legacy pairing, or **LE Secure Connections** (elliptic-curve Diffie-Hellman, P-256)'],
        ['Link encryption', 'E0 stream cipher (old) or AES-CCM (Secure Connections)', 'AES-128 CCM'],
    ], 'The two Bluetooth radios'),
    P('''A phone contains both. The rest of this chapter is about BLE; the Classic security story is similar in shape (pair, derive a link key, encrypt the link) and appears in the weaknesses table at the end.'''),

    H2('The BLE stack', 'stack'),
    P('''A BLE device is a **controller** (the radio and the link layer, usually one chip) and a **host** (everything above it, often on a phone\'s main processor) that talk through the **Host Controller Interface (HCI)**. Each layer has a job, and each shows up in a capture as its own protocol:'''),
    ASCII('''
      ⟪b:GAP⟫   Generic Access Profile      who is visible, who may connect, which security level is needed
      ⟪b:GATT⟫  Generic Attribute Profile    services and characteristics ("battery level", "lock state")
      ⟪b:ATT⟫   Attribute Protocol           read, write, notify on numbered attributes
      ⟪g:SMP⟫   Security Manager Protocol    pairing and key distribution          ⟪y:(L2CAP channel 6)⟫
      ⟪b:L2CAP⟫ Logical Link Control         multiplexes channels over the link; ATT is channel 4
      ──────────────────────────────  ⟪d:HCI: host to controller (some captures are taken here)⟫  ──────────
      ⟪g:LL⟫    Link Layer                   advertising, connections, channel hopping, CRC, encryption
      ⟪d:PHY⟫   Physical layer               2.4 GHz radio: LE 1M, 2M or Coded
    '''),
    P('''The capture below is taken **at the link layer** (Wireshark link type 256, "Bluetooth LE Link Layer with a pseudo-header"), the way a sniffer dongle records what is on the air. The **pseudo-header** (10 bytes before the link-layer packet) is capture metadata, like Radiotap in [the Wi-Fi chapter](#wifi): the radio channel, signal strength, the access address the sniffer followed, and flags saying the packet was dewhitened and its CRC checked.'''),

    H2('Advertising: how a device says "I am here"', 'adv'),
    P('''A BLE peripheral that wants to be found sends **advertising packets** on three fixed channels (37, 38 and 39, at 2402, 2426 and 2480 MHz, chosen to sit between the busiest Wi-Fi channels). Every advertising packet uses the same **access address**, `0x8e89bed6`, and starts with a two-byte header: the packet type, a flag for whether the sender\'s address is random, and a length. The types that matter here:'''),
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
    P('''A resolvable address is a 24-bit random number *prand* followed by a 24-bit hash computed from *prand* with the IRK using AES. A bonded phone recomputes the hash for every address it sees and recognises its own lock; nobody else can link two sightings. Advertising data is **always unencrypted**, so anything a device puts in its name or manufacturer data is public. Designs that put a serial number or a state ("door unlocked") in the advertisement leak it to every phone in range.'''),

    H2('Connecting: one packet carries the whole link', 'connect'),
    P('''Packet 4 is the `CONNECT_IND` the phone sends in answer to the advertisement. After it, the two devices leave the advertising channels and follow a pre-agreed schedule on the data channels, which is why **catching this one packet is essential for sniffing a connection**: it carries everything needed to follow along.'''),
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
    P('''Everything after this packet is a **connection event**: once per interval the two devices meet on a channel and exchange one or more packets. The channel is chosen by **channel selection algorithm #1**: `next = (last + hop) mod 37`, and if that channel is marked unused in the channel map, it is replaced by a used one chosen by index. The hop increment here is 5, so the unmapped channel goes 5, 10, 15, 20, 25, 30, 35, then 40 mod 37 = 3, 8, 13, and so on. The capture starts at the third connection event (the first two, on data channels 5 and 10, are not in the file), so its first packet, 5, is on data channel 15. The pseudo-header records the **RF channel index** (the frequency, `(MHz - 2402) / 2`), which is the data channel number plus one for channels 0 to 10 and plus two above that, because the advertising channel 38 sits at RF index 12 between them. So packets 5 to 9 are on RF channels 17, 22, 27, 32 and 37, and packet 10 wraps to RF channel 4 (data channel 3). You can read this straight from the first byte of each frame in the hex view. The access address makes this connection\'s packets unmistakable and is, with the CRC initial value, the **only protection against someone injecting packets into the link before encryption starts**: both are random per connection and visible to anyone who heard the `CONNECT_IND`.
    Each data packet then carries a 2-byte header (the LLID, sequence bits **NESN** and **SN** for acknowledgement and retransmission, a "more data" bit, and a length), a payload, and a **CRC-24**. The CRC catches radio errors; it is **not** a security feature, because it is unkeyed (compare the MIC below).'''),

    H2('Hands on: the capture', 'capture'),
    P('''The workbench below holds **`ble-pairing.pcap`**, 17 packets: advertising, connection, pairing, encryption start, and one encrypted command. Use it as you did in [the Wi-Fi chapter](#wifi). Download it and open it in Wireshark: it dissects as *Bluetooth Low Energy Link Layer*, with the SMP pairing messages decoded. (Wireshark 4.2 cannot decrypt BLE link-layer traffic itself; the encrypted packets show as opaque, and the script later in this chapter does the decryption.)'''),
    WCAP(C, [
        {'q': 'What is the advertised device name?', 'ok': ['LabLock'], 'hint': 'Packet 1, the Advertising data field.'},
        {'q': 'What connection interval (in milliseconds) does the CONNECT_IND set?', 'ok': ['30', '30 ms', '30ms'], 'hint': 'Packet 4. The field counts in units of 1.25 ms.'},
        {'q': 'What I/O capability do both devices declare in their pairing messages (a name or a number)?', 'ok': ['3', 'NoInputNoOutput', 'no input no output', 'noinputnooutput'], 'hint': 'Packets 5 and 6, "IO capability".'},
        {'q': 'The phone writes a command in packet 16. How many bytes of encrypted payload does it carry, not counting the 4-byte MIC?', 'ok': ['14'], 'hint': 'Packet 16, the Encrypted payload field; the length is in the field label list.'},
    ]),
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
    A characteristic\'s **properties** say what may be done to it (read, write, write without response, notify, indicate), and a separate **permission** says what security the link must have first: *no security*, *encrypted*, or *authenticated encryption*. That permission is the point where GATT and the security manager meet, and a very common design error is to make a "lock" or "settings" characteristic writable at the lowest level. In the capture the phone writes the value `01 "UNLOCK"` to handle `0x0012` in an ATT **Write Request** (opcode `0x12`), and the lock answers with a **Write Response** (`0x13`). On an unencrypted link, anyone in range who followed the connection could have read it; here both are encrypted.'''),

    H2('Pairing: agreeing a secret with a device that has no screen', 'pairing'),
    P('''Pairing is the **Security Manager Protocol (SMP)** exchange on L2CAP channel 6. It has three phases:'''),
    OL('**Feature exchange** (packets 5 and 6): the two sides state their **I/O capabilities** (display, keyboard, yes/no buttons, or none), whether **out-of-band (OOB)** data is available, and the security they want in the **AuthReq** bits (bonding, **MITM** protection, **Secure Connections**, keypress). The result decides the *method*.',
       '**Key generation** (packets 7 to 10 here): the devices produce a key to encrypt the link. How depends on LE legacy pairing or LE Secure Connections, below.',
       '**Key distribution**: the devices, now encrypted, hand each other the keys they will use later (a **long-term key** to re-encrypt on reconnection, an **IRK** for private addresses, a **CSRK** for signing).'),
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
    P('''Our lock declares **NoInputNoOutput**, so the pairing is **Just Works**. That is a design decision, not a bug: a lock with no screen cannot do better, and the capture shows exactly what that costs. Mark it in your head now and see below what *Secure Connections* adds.'''),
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
    P('''Three things the run shows. **(1)** A single flipped bit in an encrypted packet makes its 4-byte **MIC** fail; BLE link encryption is AES-CCM, and the MIC covers the (masked) header and the payload. **(2)** The pairing request is part of the key agreement: change one bit of it and *both* confirm values stop matching. This is the **downgrade protection** of pairing: an attacker who rewrites the feature exchange (for example, to claim weaker I/O capabilities) breaks the commitments, and the pairing fails instead of silently succeeding at a weaker level. **(3)** The packet *numbers* are not sent: each side counts the encrypted packets it has sent (a 39-bit counter) and the counter is part of the nonce, so a replayed packet decrypts to garbage and fails its MIC, which is BLE\'s replay protection. You will find all three ideas again in every later protocol.'''),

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
       '`LL_ENC_RSP` (peripheral): its halves, **SKDs** and **IVs**. Both sides can now compute the **session key** `SK = AES-128(LTK or STK, SKD)`, where `SKD = SKDs || SKDm`, and the 8-byte IV `IVm || IVs`.',
       '`LL_START_ENC_REQ` (peripheral), then `LL_START_ENC_RSP` from each side, both already encrypted: this proves both sides derived the same key. From then on every data packet (including the empty keep-alive packets) is encrypted.'),
    P('''Each encrypted packet uses **AES-128 in CCM mode** with a **13-byte nonce** made of a 39-bit **packet counter**, a **direction bit** (1 for central to peripheral, 0 the other way) and the 8-byte **IV**; the authenticated header is the first header byte with the changing bits (NESN, SN, MD) masked to zero; and the **MIC is 4 bytes**. Two consequences: the same key never meets the same nonce twice, because the counter increases and the IVs are fresh for each encryption start; and a captured packet cannot be replayed into the link, because the receiver\'s counter has moved on. The **session key is new every connection** even when the long-term key is reused, because of the fresh SKD.
    The 4-byte MIC is a deliberate trade-off for small packets: it gives an attacker who can guess blindly a 1 in 4 billion chance per forged packet, which is tolerable for a link that drops after a failed MIC, and not for a bulk data protocol.'''),
    CALLOUT('why', 'Why Just Works is not "secure by default"',
            'In Just Works the temporary key is a public constant, zero. Everything else in legacy pairing is derived from values that cross the air in clear (the two random numbers and the pairing messages), so **anyone who records the whole pairing can derive the same keys the devices do**, then read or inject on the encrypted link. And an **active** attacker who stands between the devices can pair with each separately, because nothing authenticates either end. That is what the *Protects against a man in the middle?* column in the table above means. Passkey Entry in the legacy mode is better against an active attacker but still weak against a recorder, because a 6-digit passkey has only a million possibilities; this was shown in public research in 2013. **LE Secure Connections** (below) was designed to close the recording problem. Whether a given design needs more than Just Works is a risk decision: a lock that anyone can open by recording one pairing needs authentication, a temperature sensor may not.'),

    H2('LE Secure Connections', 'sc'),
    P('''**LE Secure Connections (LESC)**, introduced in Bluetooth 4.2, replaces the legacy key generation with **elliptic-curve Diffie-Hellman on the P-256 curve** (the same curve as in the [Asymmetric Cryptography](#crypto-asymmetric) chapter) and derives the **long-term key** directly from the shared secret. Both devices send a 64-byte **public key**, they compute the same DH key, and the confirmation is done with AES-CMAC based functions (named `f4`, `f5`, `f6` and `g2` in the specification). The effect on the recording attacker is that the key depends on a private value that never crosses the air, so the recording is useless without it. The effect on the active attacker depends on the method: **Numeric Comparison** and **Passkey Entry** bind the exchange to values a human checks, while **Just Works in Secure Connections** still has no authentication of the other end, so it protects only against passive recording.'''),
    P('''LESC also removes the legacy key-distribution step for the LTK, and a device can require it (*Security Mode 1 Level 4*, "authenticated LE Secure Connections with a 128-bit key"). For a device with no screen, the way to get authenticated pairing is **out-of-band**: a QR code on the box or an NFC tag carries a secret that the phone reads, so the key agreement is bound to something the attacker did not see on the air.'''),
    TABLE(['LE security mode and level', 'Meaning', 'Typical use'], [
        ['Mode 1 Level 1', 'no security', 'a beacon; a read-only public sensor'],
        ['Mode 1 Level 2', 'unauthenticated encryption (Just Works, legacy or LESC)', 'protects against passive listening only'],
        ['Mode 1 Level 3', 'authenticated encryption (Passkey, Numeric Comparison or OOB), legacy allowed', 'protects against a man in the middle'],
        ['Mode 1 Level 4', 'authenticated LE Secure Connections encryption, 128-bit key', 'the level for locks and payments'],
    ], 'LE security levels (each GATT permission names the level it requires)'),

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
    P('''Two other pieces belong on the map. **Bluetooth Mesh** (a different thing from Zigbee and Thread, though used in similar lighting installations) layers a many-to-many network over BLE advertising, with separate **network keys**, **application keys** and per-device **device keys**, and replay protection by sequence number. **Bluetooth Classic** pairing uses **Secure Simple Pairing**, with the same association models as above, and in **Secure Connections** mode it uses AES-CCM like BLE.'''),

    H2('What to check on a Bluetooth device', 'check'),
    UL('**Pairing method and level:** does the device require authenticated pairing, Secure Connections, and a minimum key size, or does it accept Just Works for everything?',
       '**GATT permissions:** can an unpaired or unauthenticated connection read or write anything sensitive (settings, firmware update, unlock)?',
       '**Advertising content:** does the advertisement identify the person, the device model or a secret? Does the address change (resolvable private addresses)?',
       '**Bonding and reconnection:** can a bonded phone be removed? Does reconnecting re-authenticate? Is there a factory-reset path that exposes the device?',
       '**Firmware:** are updates signed and checked, over a link that needs authentication?',
       '**Behaviour on error:** does a failed pairing or an oversize packet crash the device?'),
    P('''[The testing chapter](#wltest) at the end of this section turns these into a checklist and a method. Next: the low-power mesh protocols that sit in smart homes, [Zigbee, Thread and Matter](#lowpower), which solve the same problems with a different radio, IP networking, and a commissioning step that is even more important, because the devices are meant to stay in a house for ten years.'''),

    EX('ble-ex-ad', 'Parse the advertising data', 'py',
       '''Advertising data is a list of AD structures, each `length, type, value` where `length` counts the type byte plus the value. Write `parse_ad(data)` that returns a list of `(type, value_bytes)` and use it on the lock\'s advertising data, `02 01 06 08 09 4c 61 62 4c 6f 63 6b 03 03 0f 18`. Print the device name (type `0x09`) decoded as text.''',
       '''
       def parse_ad(data):
           out, i = [], 0
           while i < len(data) and data[i]:
               n = data[i]
               out.append((data[i + 1], data[i + 2:i + 1 + n]))
               i += 1 + n
           return out

       ad = bytes.fromhex("020106 08094c61624c6f636b 03030f18")
       for t, v in parse_ad(ad):
           if t == 0x09:
               print(v.decode())
       ''',
       hints=['`length` counts the type byte and the value, so the whole structure takes `length + 1` bytes: step by that.', 'A length of 0 ends the list (padding).'],
       why='''Every BLE scanner starts with this loop. Note what it shows: the name, the services and the flags are all in the clear, so anything a device advertises is public. In a security review, reading the advertisement of a real device is the first, passive, step, and the question to ask is "what here should not be public?".''',
       starter='''
       def parse_ad(data):
           return []
       ''',
       check='''
       ad = bytes.fromhex("020106 08094c61624c6f636b 03030f18")
       r = parse_ad(ad)
       assert r == [(1, b"\\x06"), (9, b"LabLock"), (3, b"\\x0f\\x18")], "Expected flags, name and service UUIDs. Got " + str(r)
       assert parse_ad(bytes.fromhex("020106 00 ffff")) == [(1, b"\\x06")], "A zero length ends the list"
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
    EX('ble-ex-method', 'Choose the pairing method', 'think',
       '''For each device, say which pairing method will result and whether a man in the middle would be detected: (a) a phone and a fitness band with no screen and one button; (b) a phone and a car head unit, both showing a 6-digit number and each with a Yes/No choice, both supporting Secure Connections; (c) a phone and a BLE keyboard that has keys but no display; (d) a phone and a door lock that comes with a QR code on its box.''',
       '''(a) Just Works (the band has no display and cannot confirm a number): a man in the middle is **not** detected.
(b) Numeric Comparison: the user compares the numbers; a man in the middle is detected (the numbers would differ).
(c) Passkey Entry: the phone shows a 6-digit passkey and the user types it on the keyboard; a man in the middle is detected, and with legacy pairing a recorded exchange is still weak.
(d) Out of Band: the phone scans the QR code, which carries a secret the attacker did not see on the air; this is the only option for a screen-less device that needs authenticated pairing.''',
       hints=['The deciding factor is the weaker of the two I/O capabilities, plus whether out-of-band data is available.'],
       why='''Pairing security is the **minimum** of what both ends can do. A device that cannot display or confirm anything forces Just Works for everybody who pairs with it, unless the manufacturer adds a different channel (a QR code, NFC, a button press combined with proximity) that the attacker cannot observe.'''),

    CHECK('ble-checkpoint', 'Bluetooth checkpoint',
          Q('Why must advertising data be treated as public?', [('It is encrypted with a shared key', False), ('It is sent in clear on fixed channels to anyone who listens, before any pairing', True), ('It only reaches paired devices', False), ('It is hashed', False)],
            'Advertising happens before any connection or key exists, so every scanner in range reads it.'),
          Q('A lock has no display and no keyboard. Which pairing method does it get, and what does that give up?', [('Numeric Comparison; nothing', False), ('Just Works; it does not authenticate the other end, so it cannot detect a man in the middle', True), ('Passkey Entry; nothing', False), ('Out of Band; a longer key', False)],
            'With NoInputNoOutput on a side, the method is Just Works. Only a separate channel (out of band) can fix that.'),
          Q('Why does flipping one bit of the Pairing Request break the pairing in the lab?', [('The CRC fails', False), ('The pairing messages are inputs to the confirm values, so an altered feature exchange makes the commitments mismatch: downgrade protection', True), ('The request is encrypted', False), ('The lock rejects unknown bits', False)],
            'The confirm value c1 takes the Pairing Request and Response as inputs. A man in the middle that edits them cannot make both sides\' confirm values agree.'),
          Q('What stops an attacker replaying a recorded encrypted BLE packet into the link?', [('The access address', False), ('The packet counter in the nonce: the receiver\'s counter has moved on, so the MIC check fails', True), ('The CRC', False), ('The channel hop', False)],
            'The counter is part of the AES-CCM nonce, so a replay decrypts to garbage and its MIC fails. The CRC is not keyed and protects only against noise.'),
          Q('What does LE Secure Connections add over legacy pairing?', [('A longer advertising packet', False), ('Elliptic-curve Diffie-Hellman, so a recording of the pairing no longer gives the key', True), ('A bigger MTU', False), ('Frequency hopping', False)],
            'The Diffie-Hellman private values never cross the air, so a passive recording is not enough to derive the long-term key.')),

    CALLOUT('tip', 'With a real sniffer', '[BLE and 802.15.4 with an nRF52840 Dongle](#rfdev-nrf) covers the boards, the firmware and the limits of a sniffer with one radio.'),

    H2('Glossary and next steps'),
    P('''You can now read a BLE advertisement and a `CONNECT_IND`, follow a pairing exchange and its confirm values, explain how the link is encrypted and how replay and tampering are caught, choose and judge a pairing method, and name the classes of Bluetooth weaknesses and what each teaches. Next: [Zigbee, Thread and Matter](#lowpower).'''),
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
]

CHAPTER = chapter('ble', 'Bluetooth and Bluetooth Low Energy',
                  'BLE advertising, connections and the stack, GATT, pairing methods and the confirm values, link-layer AES-CCM, LE Secure Connections, and a captured pairing and encrypted command to open in Wireshark and a hex viewer',
                  'wifi', 100,
                  ['Read a BLE advertisement and a CONNECT_IND, and follow channel hopping',
                   'Explain pairing phases and methods, and why Just Works gives no protection against a man in the middle',
                   'Verify pairing confirm values and decrypt and authenticate link-layer packets with a given key',
                   'Explain how replay, tampering and downgrade are detected, and what LE Secure Connections changes',
                   'Name the classes of Bluetooth weaknesses and write a checklist for a BLE device'],
                  blocks, terms, part='net', file='19b-ble.gm', section='Wireless')
