import os
from lib import *
from wl import *

# Networking part, section "Wireless", chapter 4 of 5. LoRa and LoRaWAN. Capture: labs/wireless/lorawan-join.pcap (LoRaTap, link type 270).
# lora_check.py (labs/wireless) is the script the chapter runs; test/wireless.py runs it too.
L = 'lorawan-join'
lh = lambda n, a, b: hexs(frame(L, n)[15 + a:15 + b])          # bytes of the LoRaWAN PHY payload (after the 15-byte LoRaTap header)

blocks = [
    P('''[Zigbee, Thread and Matter](#lowpower) ended with radios made for the distances inside a house. Some devices need to report a few bytes now and then from somewhere a Wi-Fi router will never reach: a soil sensor in a field, a water meter in a basement, a tracker on a shipping container. They need a battery that lasts years and a range of kilometres, and they can accept very low speed. That niche is **LPWAN**, low-power wide-area networking, and its best-known open standard is **LoRaWAN**. This chapter separates the two words in that name, then follows a sensor from its **join** to its encrypted readings, and shows what the integrity check, the counters and the keys each do.'''),
    CALLOUT('warn', 'Only test what is yours',
            'The capture here is made up. LoRa radio is licence-exempt in most places but regulated: you may only transmit within the limits of your region, and you must not transmit on a network you do not own or jam anyone\'s signals. Listening for your own devices is the normal first step; the chapter needs no radio at all.'),

    H2('LoRa and LoRaWAN are two layers', 'layers'),
    TABLE(['', 'LoRa', 'LoRaWAN'], [
        ['What it is', 'a **radio modulation** (physical layer): chirp spread spectrum, developed by Semtech', 'a **network protocol** (MAC layer and above) specified by the LoRa Alliance, using LoRa radios'],
        ['Does', 'turns bits into chirps that can be heard far below the noise', 'addressing, joining, encryption, integrity, counters, scheduling, adaptive data rate'],
        ['Security', '**none**: anyone with a LoRa receiver in range hears the bits', 'AES-128 encryption and AES-CMAC integrity, with keys per network and per device'],
        ['You can use LoRa without LoRaWAN', 'yes: point-to-point links, your own protocol', 'no'],
    ], 'The two names'),
    P('''[Radio from the Ground Up: Waves, Decibels and Link Budgets](#rf-physics/modulation) already said that a chirp is a sweep that starts at different points. The starting point of the sweep is the value the chirp carries.'''),
    P('''**AES-CMAC** is a message authentication code built from AES ([Symmetric Encryption](#crypto-symmetric/modes)).'''),
    P('''The radio parameters trade **range** against **speed**. A **spreading factor (SF)** from 7 to 12 sets how long one chirp lasts. Each step up doubles the length and packs only one more bit into the chirp: at SF7 a chirp takes about 1 ms and carries 7 bits, at SF12 about 33 ms and 12 bits. A higher SF is therefore heard much further, but the same message takes far longer on the air. In a 125 kHz channel SF7 carries about 5.5 kbit/s and SF12 about 0.3 kbit/s, and a frame at SF12 occupies the channel for more than a second. That matters for security twice: devices are only allowed to transmit a small fraction of the time (in Europe around 1 percent per sub-band, the **duty cycle**), so every byte of overhead is expensive, which is why LoRaWAN uses a 4-byte MIC and a 16-bit counter on the air; and a slow, long frame is easy to record and replay.'''),

    H2('Gateways and servers: who does what in the network', 'arch'),
    ASCII('''
      ⟪g:end device⟫ ))) ⟪b:gateway⟫ ──(IP)──▶ ⟪b:network server⟫ ──▶ ⟪y:join server⟫  (holds the root key)
      (sensor)      ⟪d:forwards every frame it hears⟫      checks the MIC and the counter,      │
                    ⟪d:no keys, no decisions⟫              removes duplicates, schedules        ▼
                                                           replies                        ⟪b:application server⟫
                                                                                          decrypts the payload
    '''),
    P('''A **gateway** is a dumb relay: it forwards every LoRa frame it hears, with metadata (the capture\'s **LoRaTap** header is exactly that metadata: frequency, spreading factor, signal strength) to the **network server** over ordinary IP, and sends back what the server tells it. Many gateways may hear the same frame, so the network server removes duplicates. The **network server** checks the MIC and the frame counter and handles the network-level messages; the **application server** holds the payload key and reads the sensor data. The **join server** holds each device\'s root key and takes part in the join. In small installations all three run as one program. Devices are **class A** (send when they like; listen briefly after each send), **class B** (listen at scheduled times) or **class C** (listen all the time, for mains-powered devices).
    Because the gateway is only a relay, the **security does not depend on it**: it never holds the session keys, and frames are protected end to end between the device and the servers. A hostile gateway can drop, delay or repeat frames, but it cannot make a valid new one.'''),

    H2('A frame, byte by byte', 'frame'),
    P('''Open the capture. It has eight packets: a **join** (packets 1 and 2), three **uplinks** (3 to 5), a **downlink** acknowledging the third (6), and two frames that should not be accepted (7 and 8). The link type is **LoRaTap** (link type 270), so each packet starts with a 15-byte capture header and then holds the LoRaWAN frame itself. Select an uplink and compare the field map with the bytes below.'''),
    WCAP(L, [
        {'q': 'What DevAddr does the join assign to the device (hex, without 0x)?', 'ok': ['260b1234', '0x260b1234'], 'hint': 'Packet 3, the DevAddr field (bytes are least significant first on the air).'},
        {'q': 'What is the DevNonce in the Join Request?', 'ok': ['4a21', '0x4a21'], 'hint': 'Packet 1.'},
        {'q': 'What spreading factor does the first uplink use (a number)?', 'ok': ['7', 'sf7'], 'hint': 'The LoRaTap layer of packet 3.'},
        {'q': 'Which packet number carries a frame counter that does not go up (a replay)?', 'ok': ['7'], 'hint': 'Compare the FCnt field of packets 4 and 7.'},
    ]),
    DUMP(L, 3, 15, 23, '''
    ''' + lh(3, 0, 1) + '''                           MHDR 0x40: message type 2 (Unconfirmed Data Up), major version 0
    ''' + lh(3, 1, 5) + '''                  DevAddr 0x260b1234, sent least significant byte first
    ''' + lh(3, 5, 6) + '''                           FCtrl 0x80: ADR on (the network may adapt the data rate), ACK clear, no options
    ''' + lh(3, 6, 8) + '''                        FCnt 0: only the low 16 bits of the 32-bit frame counter are sent
    ''' + lh(3, 8, 9) + '''                           FPort 1: an application port (0 would mean MAC commands)
    ''' + lh(3, 9, 19) + '''  the payload, 10 bytes: encrypted with the AppSKey
    ''' + lh(3, 19, 23) + '''                  MIC: first 4 bytes of an AES-CMAC under the NwkSKey'''),
    P('''Look at what is and is not hidden. The **DevAddr**, the **counter** and the **port** are readable by anyone with a receiver, so a listener can see *that* device `260b1234` sent frame number 0 and how often it talks, even though the content is hidden: that is **traffic analysis**, and it is the price of a compact frame. Only the payload is encrypted. The MIC covers the whole frame and a 32-bit version of the counter that is *not* in the frame (the server fills in the upper 16 bits), so a frame cannot be moved to a different device or counter without breaking it.'''),

    H2('Joining: from a root key to session keys', 'join'),
    P('''A device can be given fixed keys in the factory (**ABP**, activation by personalisation), but the safer way is **OTAA**, over-the-air activation. Each device is made with three values: a **DevEUI** (its identity), a **JoinEUI** (which application it belongs to) and a 128-bit secret root key, the **AppKey**. The AppKey is *never* used on data; it is only used to join and to derive fresh **session keys** for every join:'''),
    ASCII('''
      device                                                        network / join server
        │  ⟪b:Join Request⟫:  JoinEUI, DevEUI, ⟪y:DevNonce⟫, MIC under the AppKey  │
        │ ────────────────────────────────────────────────────────▶ │   checks the MIC with the AppKey,
        │                                                             │   checks the DevNonce is new
        │  ⟪b:Join Accept⟫: ⟪y:JoinNonce⟫, NetID, DevAddr, ...  (encrypted)  │
        │ ◀──────────────────────────────────────────────────────── │   5 seconds later, in the receive window
        ▼                                                             ▼
      both sides compute, with AES under the AppKey:
         ⟪g:NwkSKey⟫ = AES(AppKey, 0x01 | JoinNonce | NetID | DevNonce | padding)   protects the MIC
         ⟪g:AppSKey⟫ = AES(AppKey, 0x02 | JoinNonce | NetID | DevNonce | padding)   protects the payload
    '''),
    P('''Three details are worth noting. The **Join Request is not encrypted** (it must be readable to find the right device), only authenticated with a 4-byte MIC keyed by the AppKey: a forged request fails the check. The **Join Accept is encrypted**, with an odd twist: the server uses the AES *decrypt* operation to "encrypt" it, so a device that only implements AES encryption (the cheap direction in tiny chips) can read it. And the session keys depend on two **fresh numbers**, the device\'s DevNonce and the server\'s JoinNonce, so a new join gives new keys even though the AppKey never changes. The capture shows the Join Request, and the Join Accept as an opaque 16-byte block:'''),
    DUMP(L, 2, 15, 17, '''
    ''' + lh(2, 0, 1) + '''                           MHDR 0x20: Join Accept
    ''' + lh(2, 1, 17) + '''  16 encrypted bytes: JoinNonce, NetID, DevAddr, DLSettings, RxDelay and a 4-byte MIC. Without the AppKey they are noise'''),

    H2('Protecting each frame', 'protect'),
    P('''Two separate things happen to every data frame.'''),
    OL('**Integrity (the MIC).** The sender builds a block `B0` from the direction (up or down), the **DevAddr** and the **full 32-bit frame counter**, then computes an **AES-CMAC** (the MAC from [Symmetric Encryption](#crypto-symmetric/modes)) under the **NwkSKey** over `B0` and the entire frame, and sends the first 4 bytes. The network server recomputes it. Changing any bit of the frame, or the counter the server infers, changes the MIC.',
       '**Confidentiality (the payload).** The payload is XORed with a **keystream**: AES under the **AppSKey** (or the NwkSKey on port 0) of a block made from the direction, the DevAddr, the 32-bit counter and a block number. Because the counter is in the block, the same plaintext never produces the same ciphertext twice. This is a *stream* cipher: it provides **no integrity**. Flipping a bit of the ciphertext flips the same bit of the plaintext, which the MIC exists to catch.'),
    P('''**Replay** is handled by the **frame counter**. Each side keeps a counter per direction that goes up with every frame and is never reused under one set of session keys. The server rejects any uplink whose counter is not higher than the last it accepted. On the air only 16 bits are sent, so the server rebuilds the 32-bit value and accepts it only if it is a small step forward: a counter that jumps far ahead, or goes backwards, is dropped. If a device runs out of counter (or loses it at a reset), it must join again to get new keys; with ABP a reboot that resets the counter to 0 is the classic failure.'''),

    H2('Hands on: check the join, the MICs and the replay', 'lab'),
    P('''This script follows the capture the way the servers do: it checks the Join Request MIC with the AppKey, reads the Join Accept, **derives the two session keys**, then checks every data frame\'s MIC, decrypts the payload and applies the counter rule. It needs `pip3 install cryptography`. The AppKey is a lab value, printed in the capture\'s description; on real equipment it is the secret that must never leak.'''),
    FILE('lora_check.py', open(os.path.join(LAB, 'lora_check.py')).read()),
    TERM('''
    $ python3 lora_check.py lorawan-join.pcap 30d8187803f722952d3a993dac6b3e67
    packet 1: Join Request, DevNonce 0x4a21, MIC ok
    packet 2: Join Accept, MIC ok, DevAddr 0x260b1234
        NwkSKey 8a6d477376076d92815ef976f3801878
        AppSKey 5d77bf31c247d2645e4d2bee6b9c44a8
    packet 3: uplink FCnt 0: MIC ok, fresh, port 1, payload b'temp=21.5C'
    packet 4: uplink FCnt 1: MIC ok, fresh, port 1, payload b'temp=21.7C'
    packet 5: uplink FCnt 2: MIC ok, fresh, port 1, payload b'door=open'
    packet 6: downlink FCnt 0: MIC ok, fresh, port 0, payload b''
    packet 7: uplink FCnt 1: MIC ok, REPLAY: counter 1 is not above 2, frame rejected, port 1, payload b'temp=21.7C'
    packet 8: uplink FCnt 3: MIC FAILED, frame rejected
    ''', sample=False),
    P('''Read it against the capture. Packet 7 is a **genuine, unmodified copy** of packet 4: its MIC is valid, because it *is* the original, and only the counter rule rejects it. Packet 8 has the next counter, but one payload bit was changed in transit, so its MIC fails. Two ways to break things yourself, with `tamper.py` from [the Wi-Fi chapter](#wifi) (offsets count from the start of the stored frame, so byte 15 is the MHDR and byte 21 is the low byte of FCnt):'''),
    TERM('''
    $ python3 tamper.py lorawan-join.pcap bad.pcap 3 29        # a bit of the encrypted payload of packet 3
    packet 3: flipped the lowest bit of byte 29
    $ python3 lora_check.py bad.pcap 30d8187803f722952d3a993dac6b3e67 | grep "packet 3"
    packet 3: uplink FCnt 0: MIC FAILED, frame rejected
    $ python3 tamper.py lorawan-join.pcap bad.pcap 7 21        # the frame counter of the replay, 1 becomes 0
    packet 7: flipped the lowest bit of byte 21
    $ python3 lora_check.py bad.pcap 30d8187803f722952d3a993dac6b3e67 | grep "packet 7"
    packet 7: uplink FCnt 0: MIC FAILED, frame rejected
    $ python3 tamper.py lorawan-join.pcap bad.pcap 1 30        # a bit of the DevEUI in the Join Request
    packet 1: flipped the lowest bit of byte 30
    $ python3 lora_check.py bad.pcap 30d8187803f722952d3a993dac6b3e67 | head -1
    packet 1: Join Request, DevNonce 0x4a21, MIC FAILED
    ''', sample=False),
    P('''Now see the stream-cipher point for yourself. **Wireshark** can decrypt this capture with the keys (see below), and it decrypts packet 8 *even though its MIC is bad*: the first letter of the reading changes from `t` to `u`, exactly the flipped bit, because the payload was XORed with a keystream. Only the MIC status column tells you not to trust it:'''),
    P('''The tshark output printed below was produced with tshark 4.2. The same command on tshark 5.0.1 printed the same packet numbers, MIC status, frame counters and decrypted payload.'''),
    TERM('''
    $ tshark -r lorawan-join.pcap -o 'uat:root_keys_lorawan:"02005efffeaa0002","30d8187803f722952d3a993dac6b3e67"' \\
        -o 'uat:session_keys_lorawan:"260b1234","8a6d477376076d92815ef976f3801878","5d77bf31c247d2645e4d2bee6b9c44a8"' \\
        -T fields -e frame.number -e lorawan.mic.status -e lorawan.fhdr.fcnt -e lorawan.frmpayload_decrypted 2>/dev/null
    1	1
    2	1
    3	1	0	74656d703d32312e3543
    4	1	1	74656d703d32312e3743
    5	1	2	646f6f723d6f70656e
    6	1	0
    7	1	1	74656d703d32312e3743
    8	0	3	75656d703d32312e3943
    ''', sample=False),
    P('''Frame 8 decrypts to `75 65 6d 70 ...`, which reads `uemp=21.9C`: the sender wrote `temp=21.9C` and one flipped bit turned the first byte `0x74` (`t`) into `0x75` (`u`). We only notice because we know what was sent; the receiver sees an ordinary-looking reading. **Confidentiality is not integrity.** In **Wireshark**, open the pcap (the link type is LoRaTap and it opens by itself), then set the keys in *Edit, Preferences, Protocols, LoRaWAN*: the root key (DevEUI and AppKey) to decrypt the Join Accept, and the session keys (DevAddr, NwkSKey, AppSKey) to verify MICs and decrypt data. Select a field and its bytes light up in the hex pane.'''),

    H2('LoRaWAN versions, and what has gone wrong', 'weak'),
    P('''The capture and chapter follow **LoRaWAN 1.0.x**, the most widely deployed. **Version 1.1** changed the key design: the single AppKey became a **NwkKey** and an **AppKey** (so the network operator and the application owner hold different roots), the network session key was split into several keys with separate jobs (and the MIC is checked in two parts), the **DevNonce** became a counter the server must see increase (version 1.0.4 took this over), and a **rejoin** procedure lets a device change keys without a full restart. Published weaknesses mostly fall in these classes (all found by researchers and discussed openly; no exploit steps are given here):'''),
    TABLE(['Class of problem', 'What it means', 'Lesson'], [
        ['No security below the network layer', 'LoRa itself is open: anyone nearby can record, and jam or collide with frames; the unencrypted headers expose device address, counters and timing', 'accept traffic analysis; never put identifying data in the clear; do not rely on radio secrecy'],
        ['Root-key handling', 'the AppKey sits in each device\'s flash; many fleets use one key for many devices, or a development key left in production; an extracted key exposes that device (or all of them)', 'one unique, random key per device; protect it in hardware where possible'],
        ['Static keys and counter resets (ABP)', 'fixed session keys and a counter that restarts at 0 after a reboot lead to rejected frames, or, if the server relaxes the counter check, to replays of old recordings', 'prefer OTAA; keep counters in non-volatile memory; never relax the counter check'],
        ['Join handling up to 1.0.3', 'a random 16-bit DevNonce, without a counter, makes it hard for a server to know whether a Join Request has been seen; a replayed request can force servers into issuing new sessions', 'servers should remember past DevNonces; versions 1.0.4 and 1.1 make it a counter that the device must store'],
        ['Short MIC, 4 bytes', 'a design trade-off for airtime: blind forging has a 1 in 4 billion chance per attempt, acceptable only because failed frames are discarded and attempts are slow', 'no change is needed, but never reduce checking'],
        ['Gateway and backhaul', 'many gateways forward frames to the network server as plain JSON over UDP, with nothing authenticating the gateway or protecting the metadata; a rogue or relayed gateway can drop, delay and replay frames', 'use authenticated, encrypted backhaul and protect the gateways as network equipment'],
        ['Server-side shortcuts', 'servers or integrations that skip MIC checks, accept any counter, or log keys and payloads', 'treat the network server and application server as the crown jewels'],
    ], 'Published weaknesses by class'),

    H2('What to check on a LoRaWAN deployment', 'check'),
    UL('**Activation:** OTAA or ABP? Is each device\'s root key unique and random, and where is it stored on the device?',
       '**Counters:** are counters saved across power cycles? Does the server reject a repeated or lower counter, and is there any "relax frame counter" or "disable counter check" option turned on?',
       '**Payload:** does any readable field (the DevAddr, the port, the length, a pattern of sends) reveal what you do not want known?',
       '**Gateways and backhaul:** who runs them? Is the link to the network server authenticated and encrypted?',
       '**Servers:** who can read the AppSKey or the AppKey? Are payloads or keys written to logs?',
       '**Over-the-air updates:** is firmware signed, and delivered in a way that cannot be replayed or rolled back?'),
    P('''[Testing wireless security](#wltest) collects these checklists into a method.'''),

    H2('Practice', 'practice'),
    EX('lora-ex-b0', 'Build the blocks the MIC and the keystream start from', 'py',
       '''The MIC and the payload encryption of a data frame both start from a 16-byte block built from the frame\'s header values (no AES is needed for this step). Write `b0(direction, devaddr, fcnt, length)` for the MIC: `0x49`, four zero bytes, the direction (0 uplink, 1 downlink), the DevAddr as 4 bytes least significant first, the 32-bit frame counter as 4 bytes least significant first, a zero byte, and the length of the message (the frame without its MIC). Write `a_block(direction, devaddr, fcnt, i)` for the keystream: the same, but starting with `0x01` and ending with the block number `i` (starting at 1) in place of the length. Print `b0(0, 0x260b1234, 0, 19).hex()` for the first uplink of the capture, whose message is 19 bytes long (1 MHDR, 4 DevAddr, 1 FCtrl, 2 FCnt, 1 FPort, 10 payload).''',
       '''
       import struct

       def b0(direction, devaddr, fcnt, length):
           return b"\\x49" + bytes(4) + bytes([direction]) + struct.pack("<I", devaddr) + struct.pack("<I", fcnt) + b"\\x00" + bytes([length])

       def a_block(direction, devaddr, fcnt, i):
           return b"\\x01" + bytes(4) + bytes([direction]) + struct.pack("<I", devaddr) + struct.pack("<I", fcnt) + b"\\x00" + bytes([i])

       print(b0(0, 0x260b1234, 0, 19).hex())
       ''',
       hints=['`struct.pack("<I", n)` writes a 32-bit number least significant byte first.', 'The block is 1 + 4 + 1 + 4 + 4 + 1 + 1 = 16 bytes.'],
       why='''The MIC is an AES-CMAC over `B0` followed by the frame, and the keystream is AES of the `A` blocks, so **the direction, the DevAddr and the 32-bit counter are inside both**. That is why a frame cannot be moved to another device or direction, why a changed counter breaks the MIC, and why the same plaintext never meets the same keystream twice. `lora_check.py` builds the same blocks and then applies AES.''',
       starter='''
       import struct

       def b0(direction, devaddr, fcnt, length):
           return b""

       def a_block(direction, devaddr, fcnt, i):
           return b""
       ''',
       check='''
       assert b0(0, 0x260b1234, 0, 19).hex() == "490000000000" + "34120b26" + "00000000" + "0013", "B0 should be 49 | 00 00 00 00 | 00 | 34 12 0b 26 | 00 00 00 00 | 00 | 13. Got " + b0(0, 0x260b1234, 0, 19).hex()
       assert a_block(1, 0x260b1234, 2, 1).hex() == "010000000001" + "34120b26" + "02000000" + "0001", "A1 for a downlink with counter 2"
       assert len(b0(0, 1, 1, 1)) == 16 and len(a_block(0, 1, 1, 1)) == 16, "Both blocks are 16 bytes"
       '''),
    EX('lora-ex-counter', 'Rebuild a 32-bit counter', 'py',
       '''Only the low 16 bits of the frame counter are sent. Write `extend(last, low16)` for a server whose last accepted counter is `last` (32-bit). Take the candidate that has the upper 16 bits of `last` and the received low 16 bits; if it is not above `last`, add 65536 (the sender wrapped). If the candidate is more than `16384` above `last`, return `None` (too big a jump: treat it as a replay or a bad frame). Otherwise return the candidate.''',
       '''
       def extend(last, low16, max_gap=16384):
           candidate = (last & ~0xFFFF) | low16
           if candidate <= last:
               candidate += 0x10000
           if candidate - last > max_gap:
               return None
           return candidate

       print(extend(2, 3), extend(2, 1), extend(65534, 1))
       ''',
       hints=['`last & ~0xFFFF` keeps only the upper 16 bits.', 'A repeated counter looks like a wrap of 65535 steps, which is far above the gap limit.'],
       why='''The counter rule is the whole replay defence, and these few lines are where implementations go wrong: accepting a big jump lets an attacker (or a device bug) push the server\'s counter far ahead so the real device is rejected, and accepting a repeat is a replay. The gap limit bounds how many frames a device can lose in a row.''',
       starter='''
       def extend(last, low16, max_gap=16384):
           return low16
       ''',
       check='''
       assert extend(2, 3) == 3 and extend(1, 2) == 2, "A small step forward is accepted as is"
       assert extend(2, 2) is None and extend(2, 1) is None, "A repeated or lower counter is not above last: that looks like a 65535-step jump"
       assert extend(65534, 1) == 65537, "The low 16 bits wrapped: the counter is now 65537"
       assert extend(65541, 6) == 65542, "The upper 16 bits come from last"
       '''),
    EX('lora-ex-abp', 'An ABP device reboots', 'think',
       '''A battery sensor was set up with ABP (fixed NwkSKey and AppSKey, no join). It keeps its uplink counter in RAM only. After a battery change its counter restarts at 0. (a) What does a correctly configured network server do with its first frames? (b) Many operators then enable a "reset frame counters" option on the server. What attack does that open up? (c) What is the proper fix?''',
       '''(a) The server last saw a counter far above 0, so every new frame has a counter that is not higher: it rejects them all. The sensor appears dead until its counter passes the old value, which could take years.
(b) With the check relaxed, the server accepts counter 0, 1, 2... again. An attacker who recorded frames in the sensor\'s earlier life can replay them, and each one has a valid MIC under the unchanged session keys. The server will accept old readings or old commands as new.
(c) Use OTAA, so each restart makes a join that gives new session keys (and a counter that restarts safely under them), or keep the counter in non-volatile memory and keep the counter check enabled.''',
       hints=['Think about what the session keys still protect after the reboot: they have not changed.'],
       why='''This is the standard example of a security feature (the counter) that works only if the rest of the system (storage, configuration, activation method) is built to support it. A cipher cannot fix a counter that goes backwards.'''),

    CHECK('lora-checkpoint', 'LoRa and LoRaWAN checkpoint',
          Q('What is the difference between LoRa and LoRaWAN?', [('They are the same', False), ('LoRa is the radio modulation and has no security; LoRaWAN is the network protocol on top that adds addressing, keys, encryption and integrity', True), ('LoRa is for indoor use only', False), ('LoRaWAN is the radio', False)],
            'Anyone with a LoRa receiver can hear LoRa frames; LoRaWAN\'s AES encryption and MIC are what protect the content.'),
          Q('Which parts of an uplink frame can a passive listener read without any key?', [('Only the payload', False), ('The DevAddr, the frame counter, the port and the length; only the payload is encrypted', True), ('Nothing', False), ('Only the MIC', False)],
            'The headers must be readable so the network can route and check frames; this leaks traffic patterns.'),
          Q('In the capture, packet 7 has a valid MIC but is rejected. Why?', [('Its MIC is wrong', False), ('It is a genuine copy of an earlier frame, and its counter is not higher than the last accepted', True), ('Its payload is empty', False), ('It is on the wrong frequency', False)],
            'A replay is a real frame, so the MIC verifies; only the counter shows it is old.'),
          Q('Why does flipping a bit of the encrypted payload give a predictable change in the decrypted data, and what catches it?', [('AES is weak', False), ('The payload is XORed with a keystream, so the same bit flips in the plaintext; the MIC catches it', True), ('The counter is reused', False), ('The CRC catches it', False)],
            'A stream cipher is malleable. Integrity comes from the MIC, not from the encryption.'),
          Q('Why does a new join give new session keys even though the AppKey stays the same?', [('The AppKey changes', False), ('The keys are derived from the AppKey together with fresh numbers from both sides (DevNonce and JoinNonce)', True), ('The gateway picks them', False), ('The DevAddr is the key', False)],
            'AES(AppKey, label | JoinNonce | NetID | DevNonce) differs when the nonces differ, and the AppKey itself is never used on data.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now tell LoRa from LoRaWAN, read an uplink and a join at the byte level, derive the session keys, verify a MIC, decrypt a payload, explain the counter rule and why it matters, and describe the classes of LoRaWAN weakness. The captures in the wireless chapters came ready-made. Next: [Firmware on the nRF52840 Dongle: Flash, Boot and Sniff](#rfdev-nrf) opens the small instrument that records Bluetooth and 802.15.4. After it, [Testing wireless security](#wltest) ties the wireless protocols together.'''),
]

terms = [
    ('LPWAN', 'low-power wide-area network: long range, low data rate, years on a battery'),
    ('LoRa (radio)', 'a radio modulation (chirp spread spectrum) with no security of its own'),
    ('LoRaWAN', 'the network protocol over LoRa: addressing, joining, AES encryption and integrity'),
    ('spreading factor', 'SF7 to SF12: higher means longer range and a much slower, longer frame'),
    ('duty cycle', 'the share of time a device is allowed to transmit; it limits how much a device can send'),
    ('OTAA / ABP', 'over-the-air activation (a join gives fresh keys) and activation by personalisation (fixed keys)'),
    ('AppKey', 'the 128-bit root key of a device in LoRaWAN 1.0.x; used only to join and derive session keys'),
    ('NwkSKey / AppSKey', 'session keys: the first protects integrity (the MIC), the second the application payload'),
    ('DevNonce / JoinNonce', 'fresh numbers from the device and the server that make each join\'s keys different'),
    ('FCnt', 'the frame counter; part of the MIC input and of the replay check'),
    ('MIC (LoRaWAN)', 'the 4-byte AES-CMAC tag on each LoRaWAN frame'),
    ('LoRaTap', 'the capture header that records radio metadata for a LoRa frame; Wireshark link type 270'),
]

CHAPTER = chapter('lora', 'LoRa and LoRaWAN',
                  'Long-range low-power radio: what LoRa and LoRaWAN each provide, the join and its derived keys, MIC and payload encryption, frame counters and replay, with a capture to open in Wireshark and a script that verifies it',
                  'lowpower', 70,
                  ['Separate the LoRa radio from the LoRaWAN protocol and its security',
                   'Read an uplink and a join at the byte level',
                   'Derive the session keys, verify a MIC and decrypt a payload with a script',
                   'Explain frame counters, replay and why encryption is not integrity',
                   'Name the classes of LoRaWAN weakness and what to check on a deployment'],
                  blocks, terms, part='net', file='19d-lora.gm', section='Wireless',
                  needs=['rf-physics', 'crypto-symmetric', 'lowpower'],
                  summary=[
                      'LoRa is the radio modulation and has no security of its own. LoRaWAN is the network protocol that adds addressing, keys, encryption and integrity.',
                      'A listener can read the DevAddr, the frame counter, the port and the length. Only the payload is encrypted.',
                      'OTAA derives fresh session keys from the AppKey and two nonces. The AppKey itself is never used on data.',
                      'The payload is a stream cipher, so a flipped bit changes the plaintext in a predictable way. The MIC catches that change. The frame counter catches a replay.',
                      'A new join gives new session keys even though the AppKey stays the same.',
                  ])
