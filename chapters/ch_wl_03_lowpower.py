import os
from lib import *
from wl import *

# Networking part, section "Wireless", chapter 3 of 5. Zigbee, Thread and Matter. Captures: zigbee-join, thread-mle, matter-pase (labs/wireless).
# Every byte printed below comes from the capture through wl.py. The script mesh_check.py (labs/wireless) is run by test/wireless.py.
Z, T, M = 'zigbee-join', 'thread-mle', 'matter-pase'
zh = lambda n, a, b: hexs(frame(Z, n)[a:b])
th = lambda n, a, b: hexs(frame(T, n)[a:b])
mh = lambda n, a, b: hexs(frame(M, n)[a:b])

blocks = [
    P('''Smart-home gadgets (bulbs, sensors, plugs, locks, thermostats) mostly do not use Wi-Fi: it is power-hungry and a home with eighty devices would swamp a router. They use a **low-power mesh radio**, where each mains-powered device relays the messages of its neighbours, so the network reaches every room without a strong signal and without a battery-draining connection. This chapter covers the three protocols you will meet most: **Zigbee**, **Thread**, and **Matter**, the application layer that runs on top of Thread and Wi-Fi to make devices from different makers work together.
    All three have a security story with the same four parts as every protocol in this part of the book: **joining** (how a new device gets the network key), **keys** (what they protect and how they change), **message protection** (encryption and integrity of every packet) and **replay defence** (a recorded message must not work twice). The captures here let you watch each one.'''),
    CALLOUT('warn', 'Only test what is yours',
            'The captures in this chapter are made up. On real devices, only sniff and test your own network, in your own home or lab. A device that has joined a Zigbee, Thread or Matter network can be locked out or factory-reset by a wrong move, and you may not be able to put it back without the manufacturer\'s app. Test on spare devices.'),

    H2('Where they sit', 'stack'),
    TABLE(['Layer', 'Zigbee', 'Thread', 'Matter'], [
        ['Application', 'Zigbee Cluster Library (ZCL): "OnOff", "Level", ...', 'none: Thread is only a network', '**Matter**: data model of clusters, with commissioning and security'],
        ['Transport', 'APS (Application Support)', 'UDP (and TCP)', 'UDP, port 5540, with its own reliability layer'],
        ['Network', 'Zigbee NWK: its own routing', '**IPv6** through 6LoWPAN, mesh routing by the routers', 'IPv6, over Thread, Wi-Fi or Ethernet'],
        ['Link', 'IEEE 802.15.4 MAC', 'IEEE 802.15.4 MAC', 'whatever carries IPv6'],
        ['Radio', '2.4 GHz, 16 channels (11 to 26), 250 kbit/s', 'the same', 'the same, or Wi-Fi, or wire'],
    ], 'The stacks side by side'),
    P('''**IEEE 802.15.4** is the shared base for Zigbee and Thread. Its frames are tiny (at most 127 bytes), addresses are either 16-bit **short** addresses assigned when a device joins or 64-bit **extended** addresses burned in at manufacture, and it can encrypt and authenticate each frame with `AES-CCM*` (a CCM variant that also allows "encrypt only" and "authenticate only"), with a **security level** from 0 (none) to 7 (encrypt and a 128-bit MIC). The level we meet most is **5**: encrypt, with a 4-byte MIC. Zigbee and Thread each build their own key management on top; the link layer only provides the cipher and a **frame counter** that goes into the nonce.
    The **Zigbee** and **Thread** protocols are *not* interoperable, because the layers above 802.15.4 differ; they share a radio chip. **Matter** is not a radio protocol at all. It sits on IP, so a Matter device is a Thread device, a Wi-Fi device or an Ethernet device with Matter on top, and a **border router** connects Thread to the home\'s IP network.'''),

    H2('Zigbee', 'zigbee'),
    P('''A Zigbee network has one **coordinator** (it forms the network and is usually the **trust center**, which hands out keys), **routers** (mains-powered devices that relay) and **end devices** (battery sensors that sleep and talk to a parent router). It is identified by a 16-bit **PAN ID** and a 64-bit **extended PAN ID**, and each device gets a 16-bit network address when it joins.'''),
    H3('Joining, in the capture'),
    P('''Open the Zigbee capture below. The first four packets are the join: the new device sends a **Beacon Request** (an 802.15.4 command: "who is here?"), a router or coordinator answers with a **Beacon** that says whether joining is allowed (the *association permit* bit), and the device sends an **Association Request** and receives an **Association Response** with its new short address. These first packets are **not encrypted**: nothing yet identifies the network or the device. That is normal; the secret arrives next.'''),
    WCAP(Z, [
        {'q': 'What short (16-bit) address does the coordinator assign to the joining device? (hex)', 'ok': ['3c4d', '0x3c4d'], 'hint': 'Packet 4, the Association Response: "Assigned short address".'},
        {'q': 'What is the PAN ID of the network?', 'ok': ['1a2b', '0x1a2b'], 'hint': 'Any of packets 2 to 5.'},
        {'q': 'What frame counter does the first secured data frame (packet 5) carry?', 'ok': ['1000'], 'hint': 'The ZigBee security header in packet 5.'},
        {'q': 'Which packet is a replay of an earlier one (give its number)?', 'ok': ['7'], 'hint': 'Compare the frame counters in packets 5, 6 and 7.'},
    ]),
    DUMP(Z, 5, 0, 48, '''
    ''' + zh(5, 0, 9) + '''  802.15.4 header: frame control 0x8861 (data, ack request, short addresses), sequence 3,
                                   PAN 0x1a2b, destination 0x0000, source 0x3c4d (least significant byte first)
    ''' + zh(5, 9, 17) + '''               Zigbee NWK header: frame control 0x0248 (data, security enabled), destination 0x0000,
                                   source 0x3c4d, radius 30, NWK sequence number 41
    ''' + zh(5, 17, 18) + '''                           security control 0x28: the level field is 0 on the air (see below), key type "network key", extended nonce
    ''' + zh(5, 18, 22) + '''                  frame counter 1000 (0x03e8, least significant byte first)
    ''' + zh(5, 22, 30) + '''  source address: 00:12:4b:00:00:00:00:02 (64-bit, least significant byte first)
    ''' + zh(5, 30, 31) + '''                           key sequence number 0
    ''' + zh(5, 31, 42) + '''  11 encrypted bytes: the APS header, the ZCL header and the On/Off command
    ''' + zh(5, 42, 46) + '''                  MIC: 4 bytes of AES-CCM*, over the headers and the payload
    ''' + zh(5, 46, 48) + '''                           FCS: the 802.15.4 CRC-16 over the whole frame'''),
    P('''Three things to read from those bytes. **First**, every security-relevant fact is in clear: the key type, the counter and even the 64-bit source address; only the payload is hidden. **Second**, the **nonce** for `AES-CCM*` is built from exactly what is visible: the 64-bit source address, the 4-byte frame counter and the security-control byte, so no two frames under the same key can share a nonce as long as a sender never reuses a counter. **Third**, the security-level bits in that control byte read **0** on the air, but the receiver puts the network\'s level (5) back before decrypting, and both the nonce and the authenticated header use the restored value: the field on the air is deliberately misleading, and a decoder that trusts it would compute the wrong nonce and fail.'''),
    H3('Keys: network key, link keys, trust center'),
    P('''The **network key** is shared by every device and protects the NWK layer (the capture above). A device that has not joined does not know it, so the trust center sends it during joining, inside an APS **transport key** command, protected with a key derived from a **link key** known to the joiner. Which link key matters a great deal:'''),
    TABLE(['Link key', 'What it is', 'Consequence'], [
        ['**Well-known default** (`ZigBeeAlliance09`)', 'a key printed in the public specification, built into older and many cheaper devices', 'anyone listening during a join can decrypt the network key; the network is only as safe as the moment of joining'],
        ['**Install code** (Zigbee 3.0)', 'a per-device random code, printed on the device or box, hashed into a link key the trust center is told about', 'a join is protected by a secret that never crosses the air; the sticker must not leak'],
        ['**Dynamic link key** (Zigbee PRO 2023, Zigbee 4.0)', 'joiner and trust center agree on a fresh key with elliptic curves (SPEKE on Curve25519); the well-known key or the install code only proves who takes part', 'a recording of the join no longer gives the network key away; the device can renew its key later'],
        ['**Distributed or Touchlink**', 'networks without a trust center, and the lighting "Touchlink" commissioning by proximity', 'a different trust model, with its own published weaknesses (below)'],
    ], 'How a joiner gets the network key'),
    P('''After joining, the trust center can issue a **unique, per-device link key** (a "trust-center link key") and can change the network key by sending the new key, a **key sequence number**, and a switch command. Devices that miss the update drop off the network until they rejoin, which is why many networks never rotate it in practice.'''),
    H3('Replay, counters and the receiver'),
    P('''The receiver keeps, for every neighbour, the **highest frame counter** it has accepted. A frame with a lower or equal counter is dropped: that is the entire defence against replay. Packet 7 of the capture repeats packet 5 byte for byte 20 seconds later. Nothing in the cipher can notice: the MIC is valid, because it *is* the original. Only the counter says "I have seen this". The script at the end of the chapter prints this. Two consequences are worth stating: counters must **never go backwards** (a device that loses its counter at a power cycle, or a firmware reset that restores it, can be replayed against for a long time), and a device that does not check the counter at all accepts any recording.'''),

    H2('Thread', 'thread'),
    P('''**Thread** is a mesh network that is simply IPv6: every device has an IP address, and standard tools and protocols (UDP, DTLS, DNS-SD) apply. The 802.15.4 frames carry **6LoWPAN**, a compression scheme that squeezes the 40-byte IPv6 header into a few bytes, so that an IPv6 packet fits in a 127-byte frame. Roles are **leader** (one per network, it manages router IDs and the network data), **routers**, **router-eligible end devices (REEDs)**, **end devices**, and **border routers** that connect to Wi-Fi or Ethernet. Routers elect themselves and form a mesh; if the leader leaves, another takes over, so the mesh itself has no single point of failure.'''),
    H3('Mesh Link Establishment'),
    P('''Neighbours find each other and set up links with **MLE**, a small UDP protocol on port **19788**. In the capture, device A sends a **Link Request** to the link-local all-routers multicast address `ff02::2`, carrying a random **challenge**; neighbour B answers with a **Link Accept** that repeats the challenge as a **response** (which proves B is live and recent) and carries its own frame counters. Each MLE message is encrypted and authenticated. Open the capture:'''),
    WCAP(T, [
        {'q': 'Which UDP port does MLE use?', 'ok': ['19788'], 'hint': 'Packet 1, the UDP layer.'},
        {'q': 'What MLE frame counter does the first Link Request carry?', 'ok': ['5000'], 'hint': 'The MLE layer of packet 1.'},
        {'q': 'Which packet is an exact copy of packet 1 (replayed 12 seconds later)?', 'ok': ['3'], 'hint': 'Compare the MLE frame counter and the encrypted bytes.'},
        {'q': 'What is the 6LoWPAN dispatch byte in packet 1 (hex)? It says the IPv6 header follows uncompressed.', 'ok': ['41', '0x41'], 'hint': 'The 6LoWPAN layer, one byte after the 802.15.4 header.'},
    ]),
    DUMP(T, 1, 64, 34, '''
    ''' + th(1, 64, 65) + '''                           security suite 0: link-layer (802.15.4-style) security is used
    ''' + th(1, 65, 66) + '''                           security control 0x15: level 5 (encrypt, 4-byte MIC), key identifier mode 2
    ''' + th(1, 66, 70) + '''                  MLE frame counter 5000 (0x1388, least significant byte first)
    ''' + th(1, 70, 74) + '''                  key source: the key sequence number, here 0 (big-endian)
    ''' + th(1, 74, 75) + '''                           key index: 1 (the key sequence number plus 1)
    ''' + th(1, 75, 94) + '''  19 encrypted bytes: the MLE command (Link Request) and its TLVs
    ''' + th(1, 94, 98) + '''                  MIC: 4 bytes of AES-CCM'''),
    H3('Keys: one master key, many derived keys'),
    P('''A Thread network has one **network master key** (newer versions of the specification and most tools simply say **network key**), a 128-bit secret. It is never used directly. The keys that protect packets are *derived* from it for each **key sequence number** `n`:'''),
    ASCII('''
      ⟪b:HMAC-SHA-256⟫( ⟪y:master key⟫ ,  ⟪g:n as 4 bytes, big-endian⟫  ||  ⟪g:"Thread"⟫ )    gives 32 bytes
                                                                     │
                     first 16 bytes ──▶ ⟪b:MLE key⟫  (protects MLE messages)
                     last  16 bytes ──▶ ⟪b:MAC key⟫  (protects 802.15.4 frames)
    '''),
    P('''When an administrator rotates keys the sequence number goes up by one, and every device derives the next pair on its own. This is why the **key source** and **key index** fields are in each packet: they tell the receiver which key to use. It also means devices can accept the previous, current and next key during a rotation window without exchanging anything. (In the capture the sequence number is 0, so the lab master key `d64c15cd219990e4f0ec2ef2a70ff0bb` gives the MLE key `681b67967a62643a28983e81b6396944`. You will compute that in an exercise.)'''),
    CALLOUT('note', 'What this lab leaves out',
            'A real Thread network protects the 802.15.4 **MAC frames** with the MAC key too, so an eavesdropper sees even less. To keep the MLE layer easy to study, the lab capture leaves MAC security off and only protects the MLE messages. Wireshark can decrypt either with the same master key, once you add it in the 802.15.4 preferences with the "Thread hash" key type.'),
    H3('Joining a network: commissioning'),
    P('''A new device does not just receive the master key. Thread uses a **commissioning** step in which a **commissioner** (a phone app, or a border router) and the new **joiner** run **J-PAKE**, a *password-authenticated key exchange*, over **DTLS**, using a short **joining passphrase (PSKd)** printed on the device. J-PAKE gives a property that Matter relies on too (next section): an eavesdropper who records the whole exchange cannot try passphrases offline, because the exchange does not reveal anything to test a guess against; each guess needs a live run with the real device. If the exchange succeeds, the commissioner hands over the network credentials (master key, PAN ID, channel, network name) inside the DTLS session. The lab does not include this exchange (it would need a full DTLS implementation), so there is no capture of it; the protocol is described in the Thread specification.'''),

    H2('Matter', 'matter'),
    P('''**Matter** (from the Connectivity Standards Alliance, the group behind Zigbee) is an application layer that lets a bulb from one maker be controlled by a hub from another. A device is modelled as **endpoints** with **clusters**; a cluster is a set of **attributes** (state), **commands** and **events**. Cluster `0x0006` is *On/Off*, and its command number 2 is *Toggle*. Messages are carried in **UDP, port 5540**, over IPv6. A Matter message has two headers and a payload:'''),
    DUMP(M, 1, 62, 61, '''
    ''' + mh(1, 62, 63) + '''                           message flags 0x00: version 0, no source node ID, no destination node ID
    ''' + mh(1, 63, 65) + '''                        session ID 0: this is an UNSECURED session
    ''' + mh(1, 65, 66) + '''                           security flags 0x00: unicast session, no privacy
    ''' + mh(1, 66, 70) + '''                  message counter 0x1f2e3d40 (least significant byte first)
    ''' + mh(1, 70, 71) + '''                           exchange flags 0x05: initiator, reliable delivery requested
    ''' + mh(1, 71, 72) + '''                           protocol opcode 0x20: PBKDFParamRequest
    ''' + mh(1, 72, 74) + '''                        exchange ID 0x4b71: ties the requests and responses of one exchange together
    ''' + mh(1, 74, 76) + '''                        protocol ID 0x0000: Secure Channel
                                   bytes 76 to 122: the application payload, 47 bytes, TLV-encoded'''),
    P('''The **message header** (flags, session ID, security flags, counter) is **never encrypted**, because the receiver needs it to find the key; it is, however, **authenticated** as AAD. The **exchange header** (flags, opcode, exchange ID, protocol ID) and the payload are encrypted in a secured session. The **message counter** is both the replay-protection value and part of the nonce.
    **Reliability** is built in (UDP does not give it): a message with the *reliable* flag must be **acknowledged** by an ack in the next message of the exchange (note `ack` counters in the capture) or is retransmitted. The payload uses **TLV**, a compact tag-length-value encoding in which the first byte of each element says its type and how its tag is written, for example `0x15` begins an unnamed structure, `0x24` is a one-byte unsigned integer with a context tag, and `0x18` ends a container.'''),
    H3('Commissioning: from a number on a sticker to a secure session'),
    OL('**Discover and connect.** The phone scans a **QR code** or enters an 11-digit **manual pairing code** printed on the device; both carry a **setup passcode** (an 8-digit number), a discriminator to find the right device, and the vendor and product. The device is advertising over **Bluetooth LE** (or on the existing IP network), and the phone connects.',
       '**PASE** (Passcode-Authenticated Session Establishment). Phone and device run **SPAKE2+**, a password-authenticated key exchange, with the passcode. Messages 1 and 2 (`PBKDFParamRequest` and `Response`) negotiate the parameters, including the **salt** and the number of **PBKDF2 iterations** that stretch the passcode, then messages 3 to 5 (`Pake1`, `Pake2`, `Pake3`) are the exchange itself, and message 6 (`StatusReport`) reports success. Like J-PAKE, SPAKE2+ lets an eavesdropper who records the exchange learn nothing to test passcode guesses against offline.',
       '**Attestation.** Over the new encrypted session the device proves it is a genuine, certified product: it signs a challenge with its **device attestation certificate (DAC)**, which chains through a **product attestation intermediate (PAI)** to a **product attestation authority (PAA)** that the controller trusts. A counterfeit or unlicensed device cannot do this.',
       '**Operational credentials.** The controller installs a **root certificate** and gives the device a **node operational certificate (NOC)** that names the **fabric** (the set of controllers and devices that trust one another: a "home") and the device\'s **node ID**. A device can belong to several fabrics at once (for example Apple Home and a Google hub) and keeps keys and access rules separate for each.',
       '**CASE** (Certificate-Authenticated Session Establishment). From now on controller and device establish sessions with **Sigma**-style exchanges using their NOCs and ephemeral elliptic-curve Diffie-Hellman keys, giving fresh session keys each time, and each side knows which fabric and node it is talking to. **Access control lists** on the device then decide what each controller may do.'),
    P('''The capture covers step 2 and what follows. The first six messages are PASE and are **unsecured**: the session ID is 0 and every field is readable. Messages 7 and 8 are an encrypted `InvokeRequest` (Toggle) and its response, inside the new session, with a non-zero **session ID** in the header. Open it:'''),
    CALLOUT('danger', 'The lab Matter capture is not a real key exchange',
            'The values in messages 3 to 5 (`pA`, `pB`, `cB`, `cA`) are **random placeholders**, not the output of SPAKE2+, and the two session keys for messages 7 and 8 are **made up** and printed below. A real PASE session has no keys you can read off a page. The capture shows the *shape* of the protocol (headers, opcodes, counters, the encrypted format) and lets you check AES-CCM and tampering, nothing more. The TLV bodies are plausible but written by hand for this lab and not checked against a real device.'),
    WCAP(M, [
        {'q': 'Which UDP port carries Matter?', 'ok': ['5540'], 'hint': 'Any packet, UDP layer.'},
        {'q': 'What protocol is named in the exchange header of the first six messages?', 'ok': ['Secure Channel', 'securechannel', 'secure channel (0)', '0'], 'hint': 'The Protocol ID field.'},
        {'q': 'What session ID do messages 7 and 8 use from phone to device (decimal, packet 7)?', 'ok': ['20930', '0x51c2', '51c2'], 'hint': 'Message header of packet 7. It is 0x51c2.'},
        {'q': 'How many bytes is the MIC of an encrypted Matter message in this lab?', 'ok': ['16'], 'hint': 'The last field of packet 7.'},
    ]),
    P('''A Matter session uses **AES-128-CCM with a 16-byte MIC** (longer than Zigbee\'s and Thread\'s 4 bytes). The nonce is the security flags byte, the 4-byte message counter and the sender\'s 8-byte **node ID**; the authenticated data is the whole message header. Because the node ID is part of the nonce, the two directions never reuse one even if both counters were equal. (Real sessions also use an unrelated key for each direction, as the lab does. The lab\'s nonce uses a zero node ID because the lab has no node IDs; do not treat that detail as the real value.) Optional **privacy** encrypts the header fields that would let a passive listener track a device.
    **Group communication** (one command to many bulbs) uses **group keys** derived from an **epoch key** distributed by the admin, with the same AES-CCM, but because many devices share one group key, a group message proves "someone in the group" sent it, not which device. That is the same trade-off as the Zigbee network key.'''),

    H2('Hands on: verify, decrypt, tamper, replay', 'lab'),
    P('''The script below reads the three captures from the lab, derives or accepts the keys, decrypts, **checks every MIC**, and reports **replays** by comparing frame counters, which is what a receiver does. It needs `pip3 install cryptography`. The Zigbee network key and the Thread master key are in the capture descriptions; the Matter keys are the lab\'s made-up ones.'''),
    FILE('mesh_check.py', open(os.path.join(LAB, 'mesh_check.py')).read()),
    TERM('''
    $ python3 mesh_check.py zigbee zigbee-join.pcap 6855eef52292df7293b140bcf0047699
    packet 5: MIC ok, frame counter 1000 (fresh), plaintext 0001060004010101010102
    packet 6: MIC ok, frame counter 1001 (fresh), plaintext 0001060004010102010202
    packet 7: MIC ok, frame counter 1000 (REPLAY: counter 1000 is not above 1001), plaintext 0001060004010101010102
    $ python3 mesh_check.py thread thread-mle.pcap d64c15cd219990e4f0ec2ef2a70ff0bb
    packet 1: MIC ok, MLE counter 5000 (fresh), command 0, TLV types [0, 3, 18]
    packet 2: MIC ok, MLE counter 7000 (fresh), command 1, TLV types [4, 5, 8, 0, 18]
    packet 3: MIC ok, MLE counter 5000 (REPLAY: counter 5000 already seen), command 0, TLV types [0, 3, 18]
    $ python3 mesh_check.py matter matter-pase.pcap e1907ce5015618c1d649e4a981b269e6 91ce81b2eec3ea0c3d79d93b505fa05c
    packet 1: unsecured session, exchange opcode 0x20, readable by anyone
    packet 2: unsecured session, exchange opcode 0x21, readable by anyone
    packet 3: unsecured session, exchange opcode 0x22, readable by anyone
    packet 4: unsecured session, exchange opcode 0x23, readable by anyone
    packet 5: unsecured session, exchange opcode 0x24, readable by anyone
    packet 6: unsecured session, exchange opcode 0x40, readable by anyone
    packet 7: MIC ok with key 1, session 20930, counter 523124035, protocol 0x0001 opcode 0x08, application data 1528002801360215370024000124010624020218181824ff0c18
    packet 8: MIC ok with key 2, session 31281, counter 206940691, protocol 0x0001 opcode 0x09, application data 15280024ff0c18
    ''', sample=False),
    P('''Read the Zigbee plaintext: `00 01 0600 0401 01 01` is the APS header (a data frame to endpoint 1, cluster `0x0006` On/Off, profile `0x0104` Home Automation, from endpoint 1, APS counter 1) and `01 01 02` is the ZCL header and command (cluster-specific, sequence 1, command `0x02`: Toggle). The Matter application data decodes, with the TLV rules above, to an invoke on endpoint 1, cluster 6, command 2. Now try to cheat. The `tamper.py` helper from [the Wi-Fi chapter](#wifi) flips one bit of one byte; the offset is from the start of the frame as stored in the file:'''),
    TERM('''
    $ python3 tamper.py zigbee-join.pcap bad.pcap 7 18          # a bit of the replayed packet's frame counter: could it look "fresh"?
    packet 7: flipped the lowest bit of byte 18
    $ python3 mesh_check.py zigbee bad.pcap 6855eef52292df7293b140bcf0047699 | tail -1
    packet 7: MIC FAILED
    $ python3 tamper.py thread-mle.pcap bad.pcap 1 80           # a bit of the encrypted MLE command
    packet 1: flipped the lowest bit of byte 80
    $ python3 mesh_check.py thread bad.pcap d64c15cd219990e4f0ec2ef2a70ff0bb | head -1
    packet 1: MIC FAILED
    $ python3 tamper.py matter-pase.pcap bad.pcap 7 66          # a bit of the (unencrypted) message counter in the header
    packet 7: flipped the lowest bit of byte 66
    $ python3 mesh_check.py matter bad.pcap e1907ce5015618c1d649e4a981b269e6 91ce81b2eec3ea0c3d79d93b505fa05c | tail -2
    packet 7: MIC FAILED with every key given
    packet 8: MIC ok with key 2, session 31281, counter 206940691, protocol 0x0001 opcode 0x09, application data 15280024ff0c18
    ''', sample=False),
    P('''These three lines are the heart of replay defence. An attacker who wants a recorded message to look new would have to **raise the frame counter** (otherwise the receiver rejects it), but the counter is in the nonce and in the authenticated header, so changing it makes the MIC fail. The counter cannot be altered without the key; and without the counter check a recording works forever. Matter does the same with its message counter, which it also keeps in the always-readable header, authenticated as AAD. (In the last run only packet 7 fails: the untouched response, packet 8, still verifies under the other key.)'''),
    P('''To view the same captures in **Wireshark**: open the pcap (Download it from the widget). For **Zigbee**, add the key under *Edit, Preferences, Protocols, ZigBee, Pre-configured Keys*; the NWK payload then decrypts and the Info column reads *ZCL OnOff: Toggle*. For **Thread**, add the master key under *Edit, Preferences, Protocols, IEEE 802.15.4, Decryption Keys* with the key type "Thread hash"; the MLE messages then read *Link Request* and *Link Accept*. For **Matter**, use *Analyze, Decode As*, UDP port 5540, *Matter*; the headers are decoded, but Wireshark 4.2 cannot decrypt Matter, so use the script for that part. In every case, select a field and watch the matching bytes light up in the hex pane, then bring up *View, Show Packet Bytes* for the bit view.'''),

    H2('What has gone wrong, by class', 'weak'),
    TABLE(['Class of problem', 'Where it shows up (public research)', 'Lesson'], [
        ['A well-known key during join', 'the default Zigbee trust-center link key; sniffing a join of an older device reveals the network key', 'use install codes; treat the join as a security event'],
        ['Commissioning that trusts proximity', 'Zigbee Touchlink: devices that accept commands during a factory-reset or "steal" procedure from anyone near', 'commissioning needs authentication of the commissioner'],
        ['A network-wide shared key', 'any Zigbee device on the network key can read and forge NWK traffic; a compromised cheap sensor compromises the network', 'segment, and prefer per-device keys and group keys sparingly'],
        ['Replay and counter handling', 'devices that forget their counters on reset, or accept any counter', 'persist counters; enforce increasing counters; re-key before a counter wraps'],
        ['Weak joining secrets', 'short passphrases and passcodes (Thread PSKd, Matter passcode) are fine if the key exchange stops offline guessing, and weak if the protocol, an app or a label leaks them', 'online guessing must be rate-limited; labels are secrets'],
        ['Implementation bugs', 'parsing flaws in 802.15.4, Zigbee and Thread stacks in the field; malformed frames crashing devices', 'the parser of an unauthenticated frame is attack surface; keep devices updated'],
        ['Border and bridge trust', 'a border router or hub bridges a low-power mesh to the internet; its compromise exposes everything behind it', 'harden and update the hub; treat it as the most valuable device'],
    ], 'Published weaknesses by class (examples are described, not demonstrated)'),

    H2('What to check on a mesh network', 'check'),
    UL('**Join:** what protects the network key during a join (an install code, a passcode with a PAKE, or nothing)? Is joining enabled all the time, or only for a short window the owner opens?',
       '**Keys:** is the network key per-network and random? Can it be rotated? Does each device have its own link key and credentials?',
       '**Replay:** does a recorded command work again? Do counters survive a reboot or a factory reset?',
       '**Scope:** what can a compromised sensor do, given a shared network key or fabric? What do the access control lists allow?',
       '**Hubs and bridges:** how are the border router or hub, the phone app and the cloud account protected?',
       '**Updates:** are over-the-air updates signed, and how long are devices supported?'),
    P('''A very different radio, for devices that must reach kilometres on a battery, comes later: [LoRa and LoRaWAN](#lora).'''),

    EX('lowpower-ex-replay', 'A replay detector', 'py',
       '''A receiver keeps the highest frame counter it has accepted from each sender and drops anything not higher. Write `class Receiver` with a method `accept(sender, counter)` that returns `True` and records the counter if it is higher than any seen from that sender, and `False` otherwise. Feed it the counters from the Zigbee capture: sender `"3c4d"`, counters 1000, 1001, 1000, and print the three answers.''',
       '''
       class Receiver:
           def __init__(self):
               self.last = {}

           def accept(self, sender, counter):
               if counter > self.last.get(sender, -1):
                   self.last[sender] = counter
                   return True
               return False

       r = Receiver()
       print([r.accept("3c4d", c) for c in (1000, 1001, 1000)])
       ''',
       hints=['Keep a dictionary from sender to the highest counter.', 'A sender you have not seen before has no counter yet: treat it as -1.'],
       why='''This is all a receiver has to do, which is why a cipher alone does not stop replay: the third message has a valid MIC and is still refused. Real stacks add a small window for out-of-order delivery (as Wi-Fi and IPsec do) and must save the counters to non-volatile memory, or a reboot lets old messages back in.''',
       starter='''
       class Receiver:
           def accept(self, sender, counter):
               return True
       ''',
       check='''
       r = Receiver()
       assert r.accept("a", 5) and not r.accept("a", 5) and not r.accept("a", 4) and r.accept("a", 6), "Counters must be strictly increasing per sender"
       assert r.accept("b", 1), "Another sender has its own counter"
       '''),
    EX('lowpower-ex-thread', 'Derive the Thread keys', 'py',
       '''Compute the Thread MLE key and MAC key for key sequence number 0 from the lab master key `d64c15cd219990e4f0ec2ef2a70ff0bb`: HMAC-SHA-256 with the master key as the HMAC key and, as the message, the sequence number as 4 big-endian bytes followed by the ASCII text `Thread`. The first 16 bytes are the MLE key, the last 16 the MAC key. Print the MLE key in hex and compare it with the one in the chapter.''',
       '''
       import hmac, hashlib, struct

       master = bytes.fromhex("d64c15cd219990e4f0ec2ef2a70ff0bb")
       digest = hmac.new(master, struct.pack(">I", 0) + b"Thread", hashlib.sha256).digest()
       mle_key, mac_key = digest[:16], digest[16:]
       print(mle_key.hex())
       print(mac_key.hex())
       ''',
       hints=['`hmac.new(key, message, hashlib.sha256).digest()` gives 32 bytes.', '`struct.pack(">I", n)` is n as 4 big-endian bytes.'],
       why='''One 128-bit secret gives a fresh pair of keys for every sequence number, and the "Thread" label separates this use from any other use of the same master key. The same pattern (a key-derivation function with a label and a counter) appears in WPA2, in Matter\'s HKDF and in LoRaWAN, with different functions.''',
       starter='''
       import hmac, hashlib, struct
       master = bytes.fromhex("d64c15cd219990e4f0ec2ef2a70ff0bb")
       ''',
       check='''
       assert "681b67967a62643a28983e81b6396944" in out, "The MLE key should be 681b67967a62643a28983e81b6396944. Is the sequence number 4 bytes, big-endian? Is it HMAC-SHA-256 with the master key as the HMAC key?"
       assert "834e70b31d429fd0acc20fd0303f1eb0" in out, "The MAC key is the second half of the digest."
       '''),
    EX('lowpower-ex-compare', 'Compare the three joins', 'think',
       '''Zigbee, Thread and Matter each put a new device on a network. For each, say what secret the join depends on, whether a recording of the join lets an attacker find that secret offline, and what the new device receives. Then say which of the three is most affected by a sticker photo posted online.''',
       '''Zigbee (default key): the secret is the public default link key, so a recording of the join reveals the network key. Zigbee with an install code: the secret is the per-device code; a recording reveals nothing without it (the code gives a link key, and the network key is sent encrypted under it). The device receives the network key, then optionally a unique link key.
Thread: the secret is the joining passphrase (PSKd). J-PAKE is a password-authenticated exchange, so a recording gives nothing to test guesses on; every guess needs a live attempt. The device receives the network credentials, including the master key.
Matter: the secret is the setup passcode. SPAKE2+ has the same property. The device receives an operational certificate for a fabric (not a shared key), and later, per-session keys.
A photo of the sticker matters most when the code on it is *all* an attacker needs to commission the device or to complete the exchange: that is the case for Matter (the passcode on the QR code) and Thread (the PSKd) while joining is open, and for Zigbee install codes. It matters less once the device is joined and not in a commissioning window.''',
       hints=['Think about what an attacker holds after recording the join, and what a live attempt would cost.'],
       why='''A password-authenticated key exchange makes a short secret safe against recording, but not against someone who holds it. The sticker is a credential, so the commissioning window and the label both belong in a security review.'''),

    CHECK('lowpower-checkpoint', 'Low-power mesh checkpoint',
          Q('Why can a Zigbee receiver accept a recorded packet with a valid MIC, and what should stop it?', [('The MIC is not checked', False), ('A replay is a genuine, unmodified packet, so its MIC is valid; the receiver must compare the frame counter with the highest one it has seen', True), ('AES-CCM is broken', False), ('The key is shared', False)],
            'The MIC proves the packet is original, not that it is new. Only the counter, and the receiver\'s memory of it, defends against replay.'),
          Q('What stops an attacker from replaying a packet after raising its frame counter?', [('Nothing', False), ('The counter is in the nonce and in the authenticated header, so changing it makes the MIC fail', True), ('The channel', False), ('The PAN ID', False)],
            'Any bit of the header or counter that is part of the authenticated data or the nonce breaks the MIC if altered.'),
          Q('How does Thread get the keys that protect packets from its network master key?', [('It uses the master key directly', False), ('It derives them with HMAC-SHA-256 over the key sequence number and the text "Thread"; the first half is the MLE key and the second the MAC key', True), ('It asks the leader', False), ('It hashes the PAN ID', False)],
            'Deriving keys per sequence number lets the network rotate keys without distributing anything new.'),
          Q('Why are the first six Matter messages in the capture readable, and is that a flaw?', [('They are encrypted with a weak key', False), ('They are the PASE exchange, which sets up the keys; they carry public values and the exchange itself keeps the passcode secret', True), ('Wireshark decrypts them', False), ('They are a bug', False)],
            'PASE messages must travel before keys exist; a PAKE protocol is designed so that the public messages do not reveal the passcode. (In the lab the values are placeholders.)'),
          Q('Which of these lets an attacker who records a Zigbee join recover the network key?', [('Install code link key', False), ('The well-known default trust-center link key', True), ('A unique link key', False), ('A long PAN ID', False)],
            'The transport key is encrypted with the link key; if that key is public, so is the network key.')),

    CALLOUT('tip', 'With a real sniffer', 'An 802.15.4 sniffer hears one channel at a time. [BLE and 802.15.4 with an nRF52840 Dongle](#rfdev-nrf) explains how to choose it, and what an empty capture does not prove.'),

    H2('Glossary and next steps'),
    P('''You can now follow a Zigbee join and a Thread or Matter exchange at the byte level, derive and check the keys, show that tampering and counter changes break the MIC, explain why replay needs a counter and not a cipher, and compare how three protocols get a secret to a new device. You have read these captures from the side of security, from the key down. Next: [BLE and 802.15.4, Layer by Layer](#rfdev-layers) reads the same bytes from the radio up. After it comes a radio that reaches kilometres, [LoRa and LoRaWAN](#lora).'''),
]

terms = [
    ('802.15.4', 'the low-power radio and MAC standard under Zigbee and Thread; frames up to 127 bytes'),
    ('AES-CCM*', 'the cipher mode of 802.15.4: AES-CTR encryption plus a CBC-MAC tag, with selectable levels'),
    ('frame counter', 'a number that goes up with every protected frame; part of the nonce and the receiver\'s replay check'),
    ('trust center', 'the Zigbee device (usually the coordinator) that distributes and updates keys'),
    ('install code', 'a per-device secret on a label, used to derive a Zigbee link key for a protected join'),
    ('6LoWPAN', 'compression of IPv6 headers so that IPv6 fits in an 802.15.4 frame'),
    ('MLE', 'Mesh Link Establishment: Thread\'s neighbour-linking protocol, UDP port 19788'),
    ('J-PAKE / SPAKE2+', 'password-authenticated key exchanges: a short secret gives a strong key, and a recording gives nothing to guess against offline'),
    ('PASE / CASE', 'Matter\'s first session (from a passcode) and its operational session (from certificates)'),
    ('fabric', 'in Matter, the group of devices and controllers that trust one root certificate'),
    ('cluster', 'a group of attributes and commands in Zigbee and Matter, such as On/Off'),
    ('border router', 'a device that connects a Thread mesh to Wi-Fi or Ethernet'),
]

CHAPTER = chapter('lowpower', 'Zigbee, Thread and Matter',
                  'The 802.15.4 mesh protocols and Matter: joining, keys, AES-CCM message protection and replay defence, with three captures to open in Wireshark and a script that decrypts, tampers and detects replay',
                  'ble', 110,
                  ['Describe how Zigbee, Thread and Matter stack on 802.15.4 and IP',
                   'Follow a Zigbee join and read a secured frame field by field',
                   'Derive Thread keys from the master key and explain MLE security',
                   'Explain Matter commissioning (PASE, attestation, CASE) and its message format',
                   'Show with a script that tampering and counter changes break the MIC, and why replay needs a counter check'],
                  blocks, terms, part='net', file='19c-lowpower.gm', section='Wireless')
