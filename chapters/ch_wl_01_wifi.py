from lib import *
from wl import *

# Wi-Fi (802.11) and how it is secured. Uses the capture labs/wireless/wifi-wpa2.pcap
# (built by tools/wireless_caps.py and checked against tshark by test/wireless.py).
C = 'wifi-wpa2'
HDR = frame(C, 1)[8:32]      # the 802.11 header of the beacon, behind 8 bytes of Radiotap
assert int.from_bytes(HDR[22:], 'little') == 100 << 4

blocks = [
    P('''[RF Decoding and Spectrum Measurements](#sdr-decode) ended with finished fields and cautious claims. A chip can now do the receiving and hand you a complete frame. If you arrived from Networking instead, the same change appears from the other side: those networks could all have run over a cable you can point at. **Wireless** removes the cable and keeps everything else: addresses, frames, protocols. What changes is who can hear. A frame sent through the air is delivered to everybody in range, so the question every wireless protocol has to answer is *how do we keep the people who can hear us from reading, changing or imitating what we say?*
    This chapter takes the most familiar wireless network, **Wi-Fi (IEEE 802.11)**, and follows one device from "there is a network here" to "my data is encrypted". From here on a finished frame arrives, and the question is what it reveals. The chapter comes with a real capture file you can download and open in Wireshark and in a hex viewer, so every claim below is something you can check byte by byte. The next chapters take the adapter, the driver and the capture itself. Later, [Bluetooth](#ble), [Zigbee, Thread and Matter](#lowpower) and [LoRa](#lora) ask the same security questions of other radios, and [Testing Wireless Security](#wltest) pulls the testing methods together.'''),
    CALLOUT('warn', 'Only test what is yours',
            'Everything in these chapters runs on **capture files that come with the book** or on equipment you own. Listening to, joining or interfering with someone else\'s wireless network is illegal in most places, even if it is "open". [Rules, Law and Your Lab](#hack-rules) explains scope and authorisation; [Testing Wireless Security](#wltest) shows what a proper wireless assessment looks like.'),

    H2('Radio bands and channels: the air is a shared cable', 'air'),
    P('''Wi-Fi works in **unlicensed radio bands**: 2.4 GHz (channels 1 to 13 in most of the world, 1 to 11 in the United States), 5 GHz, and since Wi-Fi 6E also 6 GHz. [How Networks Work](#networks/wi-fi-in-one-section) draws the channels to scale. The channel numbers at 2.4 GHz are 5 MHz apart, and a signal is about 20 MHz wide, so a network on channel 3 or 4 disturbs its neighbours on both sides. Channels 1, 6 and 11 sit far enough apart that they do not overlap at 20 MHz width. Where channels 1 to 13 are allowed, channels 1, 5, 9 and 13 also do not overlap at that width. Every device in range on a channel shares it, and only one can transmit at a time, so Wi-Fi uses **CSMA/CA** ("listen, wait for a gap, then send") instead of Ethernet\'s wired collision detection. The practical consequences matter for security:'''),
    UL('**Anyone in range hears every frame.** Encryption is the only thing that separates "heard" from "read".',
       '**Range is not a boundary.** A good antenna reads a network from far beyond the building, so "they would have to be outside" is not a control.',
       '**Anyone can transmit.** A radio does not check who it is talking to: a device can claim any address, which is why Wi-Fi has to authenticate management frames as well as data.',
       '**You cannot see an attacker arrive.** There is no port to unplug and no switch log; defence has to come from cryptography and from watching the air.'),
    TABLE(['Name', 'Standard', 'Bands', 'Worth knowing'], [
        ['Wi-Fi 4', '802.11n', '2.4 and 5 GHz', 'the oldest still common; WPA2 is the usual security'],
        ['Wi-Fi 5', '802.11ac', '5 GHz', 'wide channels, widely deployed'],
        ['Wi-Fi 6 / 6E', '802.11ax', '2.4 and 5 GHz (6E adds 6 GHz)', 'WPA3 is mandatory for 6 GHz'],
        ['Wi-Fi 7', '802.11be', '2.4, 5 and 6 GHz', 'multi-link operation; WPA3 required for certification'],
    ], 'The Wi-Fi generations (security requirements are set by the Wi-Fi Alliance certification, not by the radio standard)'),

    H2('Frames, and the three kinds you will meet', 'frames'),
    P('''An 802.11 **frame** is the unit on the air. Its first two bytes, the **Frame Control** field, say what kind of frame it is, and everything after depends on that. There are three families:'''),
    TABLE(['Family', 'Examples', 'What it does'], [
        ['**Management**', 'Beacon, Probe Request/Response, Authentication, Association Request/Response, Deauthentication, Disassociation', 'finds, joins and leaves networks; historically **not authenticated**'],
        ['**Control**', 'RTS, CTS, Acknowledgement', 'coordinates who may transmit; very short'],
        ['**Data**', 'Data, QoS Data, Null', 'carries your traffic (this is what gets encrypted)'],
    ], 'The three frame families'),
    P('''A data or management frame starts with a header of 24 bytes, a few more if the optional fields are there. Open the capture in the workbench below and click the first packet (the **Beacon**) to see it laid out:'''),
    TABLE(['Field', 'Bytes', 'Holds'], [
        ['Frame Control', '2', 'type, subtype and flags'],
        ['Duration', '2', 'how long the air is reserved, in microseconds'],
        ['Address 1', '6', 'the receiver: who the frame is for'],
        ['Address 2', '6', 'the transmitter: who sent it over the air'],
        ['Address 3', '6', 'the BSSID, the original source or the final destination'],
        ['Sequence Control', '2', 'the number of the frame and of its fragment'],
        ['Address 4', '6', 'only between two access points that relay for each other (WDS)'],
        ['QoS Control', '2', 'only in QoS data frames: their priority'],
        ['Frame body', 'variable', 'the contents'],
        ['FCS', '4', 'a checksum, often removed before you see the frame'],
    ], 'An 802.11 frame, field by field'),
    P('''The **BSSID** is the access point\'s radio address and identifies one network cell; the **SSID** is the human name ("LabNet") carried inside beacons. Several access points can share one SSID and still have different BSSIDs, which is how roaming works. Which of Address 1, 2 and 3 holds what depends on two bits in Frame Control, **To DS** and **From DS**: a frame going from a client to the access point has To DS set, one coming back has From DS set.'''),
    P('''The capture carries a **Radiotap** header in front of every frame. That header is not sent over the air; it is metadata the capturing radio adds (signal strength, channel, rate). Here it is the minimum 8 bytes, `00 00 08 00 00 00 00 00`: version 0, a length of 8, and no optional fields. Wireshark reads the length (the little-endian 16-bit number at offset 2) and knows the real 802.11 frame starts 8 bytes in. The same idea, a capture-only header before the real protocol, comes back in [the BLE chapter](#ble) (a "phdr") and [the LoRa chapter](#lora) (LoRaTap).'''),
    CALLOUT('try', 'Read a Frame Control field by hand',
            'The first Beacon in the capture starts, after the 8 Radiotap bytes, with `80 00`. Write the bits of the first byte: `1000 0000`. Reading from the left, bits 7 to 4 are the **subtype** (`1000` = 8, Beacon) and bits 3 to 2 are the **type** (`00` = management). Bits 1 to 0 are the protocol version (0). The second byte holds the flags; `00` means: not To DS, not From DS, not retried, **not protected**. A beacon is always in the clear. The first two exercises at the end of the chapter have you write that decoder.'),

    H3('The header of a beacon, byte by byte', 'machdr'),
    P('''After the 8 bytes of Radiotap, the real frame begins. These are the 24 header bytes of packet 1:'''),
    ANAT('The 802.11 header of packet 1', [(hexs(HDR[0:2]), 'frame control: type 0 (management), subtype 8 (beacon), no flags'), (hexs(HDR[2:4]), 'duration: 0 µs, nothing is reserved'), (hexs(HDR[4:10]), 'address 1, the receiver: everybody'), (hexs(HDR[10:16]), 'address 2, the transmitter'), (hexs(HDR[16:22]), 'address 3: the BSSID'), (hexs(HDR[22:24]), 'sequence control, little-endian: number 100, fragment 0')]),
    P('''**Sequence control** packs two numbers into 16 bits. The low four bits are the fragment number and the high twelve are the **sequence number**, which the transmitter increases by one for each frame. Real stations keep separate counters for the priority classes of data frames, so compare beacons, or one class at a time. That small counter is a free diagnostic tool. If you see 10, 11, 12, 15 from one station, you missed two frames. If two sources with the same address use two unrelated counters, there are probably two transmitters, which is how you will find a forged frame [below](#wifi/pmf).'''),
    P('''**Duration** is a reservation. It tells everybody how many microseconds the exchange will still take, acknowledgement included, and stations that hear it stay silent for that time. A sniffer sees the reservation even when it cannot decode the fast frame that follows.'''),
    P('''The first byte alone already names the frame. PMF in the last column is the protection of management frames, which has [a section of its own](#wifi/pmf):'''),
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
    P('''This table shows what a passive listener learns even from a perfectly protected network: which stations exist, which vendor made them (unless the address is random), when they sleep, how much they send and when. Encryption protects contents, not the fact of communication. What stays visible is called **metadata**.'''),

    H2('Hands on: open the capture', 'capture'),
    P('''The workbench below holds **`wifi-wpa2.pcap`**, 13 frames from a made-up network named `LabNet` at made-up addresses. It is a real capture file in the real format: **Download .pcap** gives you the same bytes, which open in Wireshark on your Mac or Linux machine, and **Copy packet as hex** gives you one frame to feed to `xxd -r -p` or any hex editor. Click a field on the left and its bytes light up on the right; click a byte and the field it belongs to is selected. The **Bits** button shows every byte as eight binary digits, which is the form Frame Control flags and Key Information are defined in.'''),
    WCAP(C, [
        {'q': 'What is the network name (SSID) in the beacon?', 'ok': ['LabNet'], 'hint': 'Select packet 1 and open the "Tag: SSID" field.'},
        {'q': 'Which channel does the beacon say the network uses?', 'ok': ['6', 'channel 6'], 'hint': 'Look for the DS parameter set tag.'},
        {'q': 'The frame control of packet 13 is c0 00. What is the subtype (name it in one word)?', 'ok': ['deauthentication', 'deauth'], 'hint': 'c0 is 1100 0000: the subtype is the top four bits, 12.'},
        {'q': 'Which packet number is the deauthentication that does not belong to the access point\'s own sequence counter?', 'ok': ['13'], 'hint': 'Compare the "Sequence control" fields of the access point\'s frames (the transmitter 02:00:5e:10:00:01). One of them jumps.'},
    ]),
    P('''The tshark output printed in this chapter was produced with tshark 4.2. A current install is Wireshark 5.0. On 5.0 the packet list adds a second time, the gap from the packet before, starting with packet 2. The packet numbers and the frames are the same.'''),
    TERM('''
    $ tshark -r wifi-wpa2.pcap
        1   0.000000 02:00:5e:10:00:01 → Broadcast    802.11 87 Beacon frame, SN=100, FN=0, Flags=........, BI=100, SSID="LabNet"
        2   0.050000 02:00:5e:10:00:02 → 02:00:5e:10:00:01 802.11 38 Authentication, SN=1, FN=0, Flags=........
        3   0.100000 02:00:5e:10:00:01 → 02:00:5e:10:00:02 802.11 38 Authentication, SN=101, FN=0, Flags=........
        4   0.150000 02:00:5e:10:00:02 → 02:00:5e:10:00:01 802.11 76 Association Request, SN=2, FN=0, Flags=........, SSID="LabNet"
        5   0.200000 02:00:5e:10:00:01 → 02:00:5e:10:00:02 802.11 48 Association Response, SN=102, FN=0, Flags=........
        6   0.210000 02:00:5e:10:00:01 → 02:00:5e:10:00:02 EAPOL 139 Key (Message 1 of 4)
        7   0.220000 02:00:5e:10:00:02 → 02:00:5e:10:00:01 EAPOL 161 Key (Message 2 of 4)
        8   0.230000 02:00:5e:10:00:01 → 02:00:5e:10:00:02 EAPOL 195 Key (Message 3 of 4)
        9   0.240000 02:00:5e:10:00:02 → 02:00:5e:10:00:01 EAPOL 139 Key (Message 4 of 4)
       10   0.440000 02:00:5e:10:00:02 → 02:00:5e:10:00:01 802.11 109 QoS Data, SN=5, FN=0, Flags=.p.....T
       11   0.450000 02:00:5e:10:00:01 → 02:00:5e:10:00:02 802.11 95 QoS Data, SN=105, FN=0, Flags=.p....F.
       12   0.540000 02:00:5e:10:00:01 → Broadcast    802.11 87 Beacon frame, SN=106, FN=0, Flags=........, BI=100, SSID="LabNet"
       13   0.840000 02:00:5e:10:00:01 → 02:00:5e:10:00:02 802.11 34 Deauthentication, SN=2305, FN=0, Flags=........
    ''', sample=False),
    P('''That is the whole life of a connection in 13 lines. Packets 1 to 5 are **joining**: a beacon (the network announces itself), then the client and access point exchange **Authentication** and **Association** frames. Packets 6 to 9 are the **four-way handshake** that sets up the keys. Packets 10 and 11 are **encrypted data** (the `p` in `Flags=.p.....T` is the Protected bit). Packet 13 is a deauthentication. The next sections take them in order.'''),

    H2('Joining: scan, authenticate, associate', 'join'),
    P('''A client finds networks in two ways: it listens for **beacons**, which an access point sends about every 100 time units (a time unit is 1.024 ms, so 102.4 ms) on its channel, or it sends a **Probe Request** and the access point answers. A beacon is the network\'s business card, and in this capture packet 1 carries:'''),
    UL('a **timestamp** and **beacon interval** (the access point\'s clock; clients use it to stay in sync),',
       'a **capability** field whose *Privacy* bit says "you must encrypt" (it is set here),',
       'the **SSID**, **supported rates** and **channel**, and',
       'an **RSN information element** (Robust Security Network, the WPA2 and WPA3 advertisement) that lists exactly which ciphers and key-management methods the network accepts.'),
    P('''Look at that last element, because it is the one that decides your security. In packet 1 it is these 22 bytes:'''),
    TERM('''
    ''' + hexs(field(C, 1, 'Tag: RSN')[1]) + '''
    30 14                          element ID 48 (RSN), length 20
    01 00                          version 1
    00 0f ac 04                    group (broadcast) cipher: OUI 00-0F-AC, type 4 = CCMP
    01 00  00 0f ac 04             one pairwise cipher: CCMP
    01 00  00 0f ac 02             one key-management method (AKM): type 2 = PSK, a passphrase
    80 00                          RSN capabilities 0x0080: bit 7 = management frame protection capable
    ''', sample=False),
    P('''Bit 7 of those capabilities means the access point can protect management frames. That protection is called **PMF** (protected management frames). The later section on management frames says what happens when the bit is only *capable* and not *required*.'''),
    P('''Authentication in Wi-Fi is the part that confuses everyone, because on a WPA2 network the **Authentication frames are not a password check**. WPA2-Personal still uses Open System authentication; WPA3-Personal uses SAE, authentication algorithm 3. Open System is a two-frame formality inherited from the original 802.11 and kept so that old and new devices share one join procedure. On WPA2 the real authentication happens afterwards. The order is:'''),
    ASCII('''
      client                                          access point
        │  ⟪d:Probe Request (optional): "any networks here?"⟫ ─────▶│
        │◀──── ⟪d:Beacon / Probe Response⟫  SSID, channel, RSN element│
        │                                                          │
        │ ───── ⟪b:Authentication⟫ (Open System, seq 1) ──────────▶│     packets 2 and 3
        │◀──── ⟪b:Authentication⟫ (Open System, seq 2) ───────────│     "I will talk to you"
        │ ───── ⟪b:Association Request⟫ (my RSN choices) ─────────▶│     packet 4
        │◀──── ⟪b:Association Response⟫ (status 0, AID 1) ────────│     packet 5
        │                                                          │
        │◀═══ ⟪g:four-way handshake (EAPOL-Key messages 1 to 4)⟫ ═══▶│     packets 6 to 9
        │◀═══ ⟪g:encrypted data (CCMP)⟫ ═══════════════════════════▶│     packets 10, 11
    '''),
    P('''The **Association Request** repeats the RSN element with the client\'s *choices* (one cipher, one key-management method), which is how the two agree. If you open packet 4 in the workbench you will see the same 22 bytes as in the beacon; a mismatch is why a client "sees the network but cannot join it". The Association Response in the drawing carries status 0, success, and **AID** 1: the association identifier the access point gives this client.'''),

    H2('WPA2-Personal: from a passphrase to a key for every frame', 'wpa2'),
    P('''Everything about WPA2-Personal rests on one shared secret, the **passphrase**. The passphrase is never sent. Instead both sides turn it into a 256-bit **pairwise master key (PMK)** with a deliberately slow function, and then the **four-way handshake** proves each side knows the PMK and mixes in fresh randomness to make this session\'s keys:'''),
    ASCII('''
      passphrase "Lab-Only-Passphrase-1"  +  SSID "LabNet"
            │
            ▼  ⟪b:PBKDF2⟫ (HMAC-SHA1, 4096 iterations, 256 bits)       the SSID is the salt
      ⟪g:PMK⟫  pairwise master key, 32 bytes             (the same for everyone who knows the passphrase)
            │
            ▼  ⟪b:PRF-384⟫(PMK, "Pairwise key expansion", both MACs, ANonce, SNonce)
      ⟪g:PTK⟫  pairwise transient key, 48 bytes           (new for every association)
            ├── ⟪y:KCK⟫  16 bytes   proves knowledge: the MIC on each EAPOL-Key message
            ├── ⟪y:KEK⟫  16 bytes   wraps the group key sent to the client
            └── ⟪y:TK⟫   16 bytes   the temporary key that encrypts and authenticates data frames
    '''),
    P('''The four messages are ordinary data frames carrying an **EAPOL-Key** payload (EtherType `0x888e`). **EAPOL** is the Extensible Authentication Protocol over LAN: a way to carry authentication messages inside ordinary data frames. Open packets 6 to 9 in the workbench and compare the fields:'''),
    TABLE(['Msg', 'From', 'Key Information', 'What it carries', 'Why'], [
        ['1', 'AP to client', '`' + hexs(field(C, 6, 'Key information')[1]) + '` (0x008a): pairwise, **ack**', 'the **ANonce** (a random number from the access point); MIC all zero', 'gives the client what it needs to compute the PTK'],
        ['2', 'client to AP', '`' + hexs(field(C, 7, 'Key information')[1]) + '` (0x010a): pairwise, **MIC**', 'the **SNonce** and the client\'s RSN element; a **MIC** under the KCK', 'proves the client knows the PMK, and lets the AP compute the same PTK'],
        ['3', 'AP to client', '`' + hexs(field(C, 8, 'Key information')[1]) + '` (0x13ca): install, ack, MIC, secure, **encrypted key data**', 'the **group key (GTK)**, encrypted with the KEK; a MIC', 'proves the AP knows the PMK; delivers the broadcast key; "install the keys now"'],
        ['4', 'client to AP', '`' + hexs(field(C, 9, 'Key information')[1]) + '` (0x030a): MIC, secure', 'a MIC only', 'confirms the keys are installed; from here data frames are encrypted'],
    ], 'The four-way handshake in packets 6 to 9'),
    P('''Two things to notice. First, the **MIC** (Message Integrity Check) is an HMAC under the KCK, which only someone holding the PMK can compute, so a correct MIC in message 2 proves the *client* knows the passphrase without ever sending it, and a correct MIC in message 3 proves the *access point* does. Second, the **nonces are sent in the clear**: they are not secret, they only have to be fresh, because they make the PTK different every time.
    This script rebuilds the keys from the capture and recomputes the MIC of message 2 using the lab passphrase, using only Python\'s standard library:'''),
    FILE('wpa_keys.py', '''
    """Rebuild the WPA2 keys for the lab capture and check the handshake's MIC. Standard library only."""
    import hashlib, hmac, struct, sys

    PASSPHRASE, SSID = "Lab-Only-Passphrase-1", b"LabNet"

    def frames(path):
        data = open(path, "rb").read(); off = 24
        while off + 16 <= len(data):
            n = struct.unpack_from("<I", data, off + 8)[0]
            yield data[off + 16: off + 16 + n]; off += 16 + n

    def prf(key, label, data, nbytes):
        out, i = b"", 0
        while len(out) < nbytes:
            out += hmac.new(key, label + b"\\0" + data + bytes([i]), hashlib.sha1).digest(); i += 1
        return out[:nbytes]

    pk = list(frames(sys.argv[1]))
    m1, m2 = pk[5], pk[6]                       # EAPOL messages 1 and 2 of the four-way handshake
    sta, ap = m1[12:18], m1[18:24]              # receiver and transmitter address of message 1
    anonce, snonce = m1[57:89], m2[57:89]       # the two nonces, in the clear
    mic_seen = m2[121:137]

    pmk = hashlib.pbkdf2_hmac("sha1", PASSPHRASE.encode(), SSID, 4096, 32)
    ptk = prf(pmk, b"Pairwise key expansion", min(ap, sta) + max(ap, sta) + min(anonce, snonce) + max(anonce, snonce), 48)
    kck, kek, tk = ptk[:16], ptk[16:32], ptk[32:]

    eapol = bytearray(m2[40:]); eapol[81:97] = bytes(16)        # the MIC is computed with its own field set to zero
    mic_calc = hmac.new(kck, bytes(eapol), hashlib.sha1).digest()[:16]

    print("PMK  ", pmk.hex())
    print("KCK  ", kck.hex())
    print("KEK  ", kek.hex())
    print("TK   ", tk.hex())
    print("MIC in the capture ", mic_seen.hex())
    print("MIC we computed    ", mic_calc.hex())
    print("handshake proves knowledge of the passphrase:", hmac.compare_digest(mic_seen, mic_calc))
    '''),
    TERM('''
    $ python3 wpa_keys.py wifi-wpa2.pcap
    PMK   8fc3e49793842784b9beba61d8825e06c50d395bb9da90514df5b8de670a4dd7
    KCK   f80aa76676152e121ccc7edea860ad39
    KEK   56c9c3a5347fca30ad5396322c38df7c
    TK    8c9cd5c3516e88c56a71faa8cb7d636e
    MIC in the capture  345d18f96cc2fd3eb85606485d2d9058
    MIC we computed     345d18f96cc2fd3eb85606485d2d9058
    handshake proves knowledge of the passphrase: True
    ''', sample=False),
    CALLOUT('why', 'Why the passphrase has to be long',
            'The handshake is a **commitment to the passphrase that anyone in range can record**. A listener cannot read data from it, but a recorded handshake lets anyone test guesses *offline*, at their own speed, with no further contact with the network: each guess costs one PBKDF2 run and one MIC comparison, exactly what the script above does for one candidate. That is why a short or common passphrase fails against an attacker who captured a handshake once, and why the 4096 PBKDF2 iterations (a brake, not a wall) do not rescue weak ones. A random passphrase of 16 or more characters, or a per-user credential (802.1X, below), removes the problem; **WPA3-Personal removes it by design**.'),

    H2('CCMP: protecting every data frame', 'ccmp'),
    P('''Once the TK is installed, each data frame is encrypted and authenticated with **CCMP** (Counter mode with CBC-MAC Protocol), which is AES-128 in **CCM** mode, the same AEAD family as GCM from the [Symmetric Encryption](#crypto-symmetric) chapter. Three inputs make each frame unique, and you can find all of them in packet 10:'''),
    TABLE(['Input', 'Where it comes from', 'In packet 10'], [
        ['**Packet number (PN)**', 'a 48-bit counter that goes up by one for every frame under this key', 'the **CCMP header**, ' + hexs(field(C, 10, 'CCMP header')[1]) + ': PN0 PN1, a reserved byte, `20` (Ext IV set, key ID 0), PN2 to PN5; here PN = 1'],
        ['**Transmitter address and priority**', 'the 802.11 header and the QoS field', 'Address 2 = 02:00:5e:10:00:02, priority (TID) 0'],
        ['**Additional authenticated data (AAD)**', 'the 802.11 header, with the fields that may legitimately change (retry, power-save, sequence number) masked', 'covers the addresses and frame control: you cannot redirect the frame without breaking the tag'],
    ], 'What CCMP uses to encrypt packet 10'),
    P('''The **nonce** is `priority (1 byte) | transmitter address (6) | PN (6)`, 13 bytes. The same TK may never meet the same nonce twice, because that would reuse the keystream (the failure shown in the [Symmetric Encryption](#crypto-symmetric) chapter). The PN is why: it only goes up, and the key is replaced before it could wrap. The receiver also keeps the highest PN it has accepted and **drops any frame whose PN is not higher**, which is **replay protection**: recording a valid encrypted frame and playing it back later does nothing.
    The 8-byte **MIC** at the end authenticates the header and the payload. Change any bit, in the header or the ciphertext, and the tag no longer verifies. Try it on the capture:'''),
    FILE('tamper.py', '''
    """Copy a capture, flipping one bit of one packet, to see what integrity protection does. usage: tamper.py in.pcap out.pcap PACKET OFFSET"""
    import struct, sys

    src, dst, want, offset = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    data = bytearray(open(src, "rb").read()); off, n = 24, 1
    while off + 16 <= len(data):
        size = struct.unpack_from("<I", data, off + 8)[0]
        if n == want:
            data[off + 16 + offset] ^= 0x01
            print("packet %d: flipped the lowest bit of byte %d" % (n, offset))
        off += 16 + size; n += 1
    open(dst, "wb").write(data)
    '''),
    P('''First tell Wireshark the passphrase: **Edit, Preferences, Protocols, IEEE 802.11**, tick *Enable decryption*, then **Edit** next to *Decryption keys* and add a key of type `wpa-pwd` with the value `Lab-Only-Passphrase-1:LabNet` (passphrase, a colon, the SSID). Wireshark needs the handshake in the capture, because it derives the PTK the same way the script did. With `tshark` the same setting is one option. Packets 10 and 11 become readable UDP; flip one bit of the ciphertext and they do not:'''),
    TERM('''
    $ tshark -r wifi-wpa2.pcap -Y udp | wc -l
    0
    $ tshark -r wifi-wpa2.pcap -o wlan.enable_decryption:TRUE -o 'uat:80211_keys:"wpa-pwd","Lab-Only-Passphrase-1:LabNet"' -Y udp -T fields -e frame.number -e ip.src -e ip.dst -e udp.dstport
    10	192.168.50.20	192.168.50.1	5000
    11	192.168.50.1	192.168.50.20	40001
    $ python3 tamper.py wifi-wpa2.pcap tampered.pcap 10 60
    packet 10: flipped the lowest bit of byte 60
    $ tshark -r tampered.pcap -o wlan.enable_decryption:TRUE -o 'uat:80211_keys:"wpa-pwd","Lab-Only-Passphrase-1:LabNet"' -Y udp -T fields -e frame.number -e ip.src -e ip.dst -e udp.dstport
    11	192.168.50.1	192.168.50.20	40001
    ''', sample=False),
    P('''Without the key there is no UDP to see at all (0 lines). With it, two frames decrypt. After one flipped bit the tag fails, Wireshark leaves packet 10 as opaque data, and only packet 11 is left. The same single-bit edit works in the workbench\'s copy of the hex if you want to do it by hand: byte 60 is inside the ciphertext, so find the **Encrypted data** field of packet 10, note its offset, and change one hex digit in an editor such as `hexfiend`, `xxd -r`, or the Python above.'''),

    H2('WPA3: SAE, management frame protection and OWE', 'wpa3'),
    P('''**WPA3** (2018) changes the parts of WPA2 that aged badly, without changing the data encryption (WPA3-Personal still uses CCMP, and Wi-Fi 7 devices add the faster GCMP-256; WPA3-Enterprise has a stronger mode, below). Its main pieces:'''),
    TABLE(['Piece', 'Replaces', 'What it fixes'], [
        ['**SAE** (Simultaneous Authentication of Equals), a password-authenticated key exchange from the "Dragonfly" family', 'PBKDF2 as the *source of the PMK*', 'SAE produces the PMK; the four-way handshake then derives the session keys from that PMK. There is no recorded value that lets you test a password offline: every guess needs a live exchange with the real network. It also gives **forward secrecy**: recording traffic and learning the password later does not decrypt it'],
        ['**Protected Management Frames (PMF)**, 802.11w, now mandatory', 'unprotected deauthentication and disassociation', 'forged "go away" frames are rejected (below)'],
        ['**OWE** (Opportunistic Wireless Encryption), "Wi-Fi Enhanced Open"', 'open networks with no encryption at all', 'an unauthenticated Diffie-Hellman exchange gives every client its own keys: passive listening stops working, though it does *not* prove who the access point is'],
        ['**WPA3-Enterprise 192-bit mode**', 'the 128-bit enterprise suite', 'a fixed set of stronger algorithms (GCMP-256 and SHA-384 based key derivation) for high-assurance networks'],
    ], 'What WPA3 changes'),
    P('''SAE is a **password-authenticated key exchange**: both sides turn the password into a point on an elliptic curve and then run a Diffie-Hellman exchange whose result depends on that point, so that only a party that knows the password ends up with the same key, and an observer learns nothing it can test a guess against. On the wire it is two pairs of Authentication frames: a **Commit** (a scalar and a curve point) and a **Confirm** (a proof of the shared key). The original method for mapping the password to a point ("hunting and pecking") leaked timing information; the **hash-to-element (H2E)** method that replaced it does not.'''),
    CALLOUT('note', 'What this chapter\'s capture does not contain',
            'The capture is WPA2 only. A valid SAE exchange needs the whole elliptic-curve computation, and invented numbers would teach the wrong thing. To see real SAE frames, capture your own WPA3 access point or open one of the [sample captures](https://wiki.wireshark.org/SampleCaptures) on the Wireshark wiki. The exact computation is in clause 12.4 of the standard, IEEE 802.11.'),
    CALLOUT('gotcha', 'WPA3 transition mode',
            'Most home routers offer a **WPA2/WPA3 transition mode** so old devices still work. A network in transition mode accepts WPA2, so an attacker who can offer the WPA2 variant of the network can still push a client down to it, and a captured WPA2 handshake can still be tested offline. The 2019 "Dragonblood" research also found downgrade and side-channel flaws in early SAE implementations; vendors patched them. Use WPA3-only where every device supports it.'),

    H2('Management frame protection and the deauthentication problem', 'pmf'),
    P('''Look again at packet 13. A **Deauthentication** frame says "you are no longer connected" and the receiver obeys it. In the original design this frame is **unauthenticated**: its source address is just a field, and any radio can write any value in it. Forging deauthentication frames is the oldest wireless nuisance, and it is also what attackers use to force a client to reconnect so that a handshake can be recorded.
    **PMF** fixes it by treating deauthentication, disassociation and certain **action frames** as **robust management frames**. An action frame is a management frame that carries an action. Some action frames, such as spectrum and radio-measurement frames, carry a request or a report. Public Action frames can be sent before association. After the handshake the robust frames are encrypted and authenticated with the same CCMP machinery as data, and a receiver ignores an unprotected one. That is why the beacon\'s RSN capabilities in this capture say *management frame protection capable* (the `80 00` at the end of the RSN element): the access point supports it, but because it is only *capable*, not *required* (`0x0040` would also be set), a client that does not use PMF can still be kicked off by a forged frame, as packet 13 does.'''),
    P('''Even without PMF a defender can spot a forgery. Management frames and each QoS traffic identifier keep their own sequence counters, so a gap is meaningful only inside one of those counters. A forger does not know the real counter, so its frames jump:'''),
    TERM('''
    $ tshark -r wifi-wpa2.pcap -Y 'wlan.sa == 02:00:5e:10:00:01' -T fields -e frame.number -e wlan.seq -e wlan.fc.type_subtype
    1	100	0x0008
    3	101	0x000b
    5	102	0x0001
    6	103	0x0020
    8	104	0x0020
    11	105	0x0028
    12	106	0x0008
    13	2305	0x000c
    ''', sample=False),
    P('''In this capture, frames 1 to 12 form an unbroken 100 to 106, including the QoS data frame in packet 11. A real access point would normally keep that QoS frame on its own counter. The missing numbers are the client\'s frames, which have their own counter. Frame 13 says 2305. Both come from the same transmitter address, but they cannot both be the access point. This is a real detection technique used by wireless intrusion detection systems, and the question in the workbench asks you to apply it. The subtype `0x000c` is 12, Deauthentication.'''),

    H2('Enterprise Wi-Fi: 802.1X and EAP', 'enterprise'),
    P('''A shared passphrase has a structural problem: everyone who knows it can derive the same PMK, so anyone who leaves keeps the ability to decrypt, and one person\'s leak is everyone\'s. **WPA2/WPA3-Enterprise** replaces the passphrase with a per-user (or per-device) login using **802.1X**, introduced in the [Network Security Fundamentals](#netsec) chapter. On a wired network the switch port stays closed until the login succeeds. On Wi-Fi the access point takes the part of that switch. It becomes a relay (the *authenticator*) between the client (the *supplicant*) and a **RADIUS** server (the *authentication server*), and they run an **EAP** method inside:'''),
    TABLE(['EAP method', 'Client proves identity with', 'Server proves identity with', 'Notes'], [
        ['**EAP-TLS**', 'a client certificate', 'a server certificate', 'the strongest and the most work to deploy: no password to steal or guess'],
        ['**PEAP** (MSCHAPv2 inside)', 'a username and password', 'a server certificate', 'very common; only as safe as the client\'s habit of **validating the server certificate**'],
        ['**EAP-TTLS**', 'a password or other inner method', 'a server certificate', 'similar to PEAP'],
    ], 'Common EAP methods'),
    P('''On success the RADIUS server and the client independently derive the same **master session key (MSK)**; the server sends it to the access point, and the first 32 bytes become the PMK. After that the four-way handshake from the previous sections runs unchanged, with that PMK. Each user ends up with a different PMK and different keys, so leaving the company does not leak anything and one client cannot decrypt another\'s traffic.
    The attack that remains is the **evil twin**: an access point that copies the SSID and offers EAP. If a client does not check the server certificate (or the user taps "trust" on a warning), it sends its credentials to the attacker. The defence is configuration, not cryptography: pin the expected server certificate and CA on every device (managed profiles do this), prefer EAP-TLS, and never prompt users to decide.'''),

    H2('Threats and the controls that answer them', 'threats'),
    TABLE(['Weakness', 'What goes wrong', 'Control'], [
        ['Open network', 'every frame readable by anyone in range', 'WPA3-Personal; OWE for guest networks; a VPN as a second layer'],
        ['Weak passphrase', 'a recorded handshake lets an attacker test guesses offline', 'a long random passphrase, WPA3 SAE, or 802.1X'],
        ['Unprotected management frames', 'forged deauthentication disconnects clients; helps other attacks', 'PMF required, plus wireless intrusion detection'],
        ['Evil twin or rogue access point', 'a client joins the wrong network and hands over credentials or traffic', 'EAP-TLS or certificate pinning; wired-side detection of unknown access points'],
        ['WPS PIN', 'the 8-digit PIN is checkable in two halves, so it falls to a short online search', 'turn WPS off'],
        ['Key reinstallation (KRACK, 2017)', 'a flaw in the handshake let an attacker make a client reuse a nonce', 'patch clients and access points (it was fixed in software)'],
        ['Transition mode downgrade', 'a WPA3 client can be pushed to WPA2', 'WPA3-only networks'],
    ], 'Wi-Fi weaknesses and what answers them'),
    P('''All of these can be **checked without attacking anyone**: read your own access point\'s beacon, check whether its RSN element advertises PMF as *required* and the AKM as SAE or 802.1X, and look at your own captures. [Testing Wireless Security](#wltest), later in this part, turns that into a repeatable assessment. [Bluetooth and Bluetooth Low Energy](#ble) moves from the 100 metres of Wi-Fi to the 10 metres of Bluetooth, where the problem is the same but the answers are different: a different pairing model, a link layer with its own key hierarchy, and devices with no screen at all.'''),

    H2('Practice', 'practice'),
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
    EX('wifi-ex-fc', 'Decode a Frame Control field', 'py',
       '''Write `decode_fc(b0, b1)` that takes the two bytes of an 802.11 Frame Control field and returns a dict with `type` (`"management"`, `"control"` or `"data"`), `subtype` (the number 0 to 15), `to_ds`, `from_ds`, `retry` and `protected` (all booleans). Print the result for a beacon (`0x80, 0x00`) and for the QoS data frame in packet 10 (`0x88, 0x41`).''',
       '''
       def decode_fc(b0, b1):
           return {
               "type": ["management", "control", "data", "extension"][(b0 >> 2) & 3],
               "subtype": b0 >> 4,
               "to_ds": bool(b1 & 0x01),
               "from_ds": bool(b1 & 0x02),
               "retry": bool(b1 & 0x08),
               "protected": bool(b1 & 0x40),
           }

       print(decode_fc(0x80, 0x00))
       print(decode_fc(0x88, 0x41))
       ''',
       hints=['The first byte holds, from the least significant bit: protocol version (2 bits), type (2 bits), subtype (4 bits).', 'The second byte\'s flags from the least significant bit: To DS, From DS, More Fragments, Retry, Power Management, More Data, Protected, Order.'],
       why='''Beacon: type 0 (management), subtype 8. QoS data to the access point: type 2 (data), subtype 8 (QoS Data), To DS set, **Protected** set. A decoder like this is the first step of any wireless intrusion detector: it needs the type and subtype to pick what to read next, and the Protected flag to know whether the body is ciphertext.''',
       starter='''
       def decode_fc(b0, b1):
           return {}
       ''',
       check='''
       b = decode_fc(0x80, 0x00)
       assert b["type"] == "management" and b["subtype"] == 8, "0x80 is a management frame, subtype 8 (beacon). Got " + str(b)
       assert not b["protected"] and not b["to_ds"] and not b["from_ds"], "A beacon has no flags set"
       d = decode_fc(0x88, 0x41)
       assert d["type"] == "data" and d["subtype"] == 8, "0x88 is a data frame, subtype 8 (QoS Data). Got " + str(d)
       assert d["to_ds"] and d["protected"] and not d["from_ds"], "0x41 = To DS (0x01) + Protected (0x40). Got " + str(d)
       assert decode_fc(0xc0, 0x00)["subtype"] == 12, "0xc0 is subtype 12, deauthentication"
       assert decode_fc(0x88, 0x08)["retry"] is True, "0x08 is the Retry flag"
       '''),
    EX('wifi-ex-replay', 'Reject replayed frames', 'py',
       '''A receiver keeps the highest CCMP packet number (PN) it has accepted. Write `accept(last_pn, pn)` that returns `True` only if `pn` is higher than `last_pn`, and write `pn_from_header(h)` that reads the PN out of the 8-byte CCMP header: the bytes are `PN0 PN1 reserved keyid/ExtIV PN2 PN3 PN4 PN5`, and PN5 is the most significant. Use the header from packet 10, `01 00 00 20 00 00 00 00`, and print `pn_from_header(...)`, then the result of `accept(1, 1)`.''',
       '''
       def pn_from_header(h):
           return h[0] | h[1] << 8 | h[4] << 16 | h[5] << 24 | h[6] << 32 | h[7] << 40

       def accept(last_pn, pn):
           return pn > last_pn

       hdr = bytes.fromhex("01000020 00000000")
       print(pn_from_header(hdr))
       print(accept(1, 1))
       ''',
       hints=['PN0 and PN1 come first in the header, then two bytes that are not part of the PN, then PN2 to PN5.', 'A replayed frame has the same PN as one already seen, so "higher" must be strictly higher.'],
       why='''The first frame has PN 1, and playing the same frame again (`accept(1, 1)`) is rejected, because the counter did not go up. This is the whole of CCMP\'s replay protection: a counter that only goes up, authenticated along with the frame so an attacker cannot lower it. The same idea returns in the protocols of the later chapters: BLE counts packets, Zigbee and Thread keep a frame counter, Matter a message counter, LoRaWAN a frame counter FCnt.''',
       starter='''
       def pn_from_header(h):
           return 0

       def accept(last_pn, pn):
           return True
       ''',
       check='''
       h = bytes.fromhex("01000020 00000000")
       assert pn_from_header(h) == 1, "Packet 10's PN is 1. Got " + str(pn_from_header(h))
       assert pn_from_header(bytes.fromhex("0200 0020 00000001")) == 2 + (1 << 40), "PN5 is the most significant byte: that header is 2 + 2**40"
       assert accept(1, 2) is True and accept(5, 5) is False and accept(5, 4) is False, "Only a strictly higher PN is accepted"
       '''),
    EX('wifi-ex-capture', 'Find the forged frame with tshark', 'terminal',
       '''Using only `tshark` and `wifi-wpa2.pcap`: (1) list the frame number, transmitter and sequence number of every frame sent by the access point (`02:00:5e:10:00:01`); (2) count the Deauthentication frames (subtype 12); (3) print the frame number of the one whose sequence number is not close to its neighbours. The display filter for a subtype is `wlan.fc.type_subtype == 0x000c`.''',
       '''tshark -r wifi-wpa2.pcap -Y 'wlan.sa == 02:00:5e:10:00:01' -T fields -e frame.number -e wlan.sa -e wlan.seq
tshark -r wifi-wpa2.pcap -Y 'wlan.fc.type_subtype == 0x000c' | wc -l
tshark -r wifi-wpa2.pcap -Y 'wlan.fc.type_subtype == 0x000c' -T fields -e frame.number -e wlan.seq''',
       hints=['`-T fields -e name` prints just the fields you ask for, tab separated.', 'In the Wireshark window the same question is the filter `wlan.fc.type_subtype == 0x000c`; add a column for `wlan.seq` to see the jump.'],
       why='''One deauthentication, frame 13, sequence number 2305 against a run of 100 to 106. In a real investigation you would also compare the signal strength from the Radiotap header (a forger is usually at a different distance than the real access point) and check whether the network requires PMF, which would have made the frame harmless.'''),

    CHECK('wifi-checkpoint', 'Wi-Fi checkpoint',
          Q('In a WPA2-Personal join, what do the Open System Authentication frames prove?', [('That the client knows the passphrase', False), ('Nothing about identity: the real authentication is the handshake that follows', True), ('That the access point is genuine', False), ('That the channel is free', False)],
            'WPA2-Personal still uses Open System authentication, algorithm 0, which is a formality. The passphrase is proved only by the MICs in the four-way handshake. WPA3-Personal uses SAE, authentication algorithm 3, and those Authentication frames are the password check.'),
          Q('Why can an attacker who recorded a WPA2-Personal handshake test passphrase guesses without touching the network again?', [('Because the passphrase is sent in clear', False), ('Because the handshake contains the nonces and a MIC computed from the passphrase-derived key, so each guess can be checked locally', True), ('Because the SSID is secret', False), ('Because CCMP is weak', False)],
            'PMK = PBKDF2(passphrase, SSID). With both nonces and the MACs the PTK follows, and the MIC then confirms or rejects the guess. SAE removes the offline check.'),
          Q('Which feature makes a forged deauthentication frame harmless?', [('A longer SSID', False), ('Protected Management Frames, required on the network', True), ('Hiding the SSID', False), ('Changing channel', False)],
            'With PMF, deauthentication is encrypted and authenticated, and an unprotected one is ignored. "Capable" is not enough: the network has to require it.'),
          Q('What stops an attacker replaying a recorded encrypted data frame later?', [('Nothing', False), ('The packet number: the receiver drops any frame whose PN is not higher than the last accepted one, and the PN is authenticated', True), ('The SSID', False), ('The beacon interval', False)],
            'CCMP numbers every frame and authenticates the number. A replay repeats an old PN and is dropped.'),
          Q('An enterprise network uses PEAP and the phones are set to "trust any certificate". What is the risk?', [('None, the password is hashed', False), ('An evil twin with the same SSID can collect the credentials', True), ('The network will be slow', False), ('The handshake will fail', False)],
            'The server certificate is what proves the network is real. Without checking it the client sends its login to whoever asks.')),

    CALLOUT('tip', 'With a real adapter', '[Know Your Wi-Fi Adapter](#rfdev-alfa) and [Capture, Monitor Mode and Injection](#rfdev-wifimon) show how to check what an adapter, its driver and your country setting allow before you trust an empty capture.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now read an 802.11 frame header and Frame Control, follow a join from beacon to encrypted data, derive the WPA2 keys from a passphrase and verify a handshake MIC, explain what CCMP uses to encrypt each frame and what stops replays, say what WPA3, PMF, OWE and 802.1X change, and spot a forged deauthentication from the sequence numbers. Your capture came from a file. You know what the frames say. Next: [Know Your Wi-Fi Adapter: Alfa AWUS036AXML](#rfdev-alfa) takes one adapter apart, so you can find out which of those frames it lets you see. Later, [Bluetooth and Bluetooth Low Energy](#ble) takes the questions of this chapter, who may connect and how do we get keys, to a radio designed for small devices.'''),
]

terms = [
    ('802.11', 'the IEEE standard family for Wi-Fi'),
    ('beacon', 'a management frame an access point sends about every 102 ms to announce a network'),
    ('RSN element', 'the information element listing a network\'s ciphers and key-management methods (WPA2 and WPA3)'),
    ('PMK / PTK', 'pairwise master key (from the passphrase or 802.1X) / pairwise transient key (new for every association)'),
    ('four-way handshake', 'the four EAPOL-Key messages that prove both sides know the PMK and derive the PTK'),
    ('KCK, KEK, TK', 'the PTK parts: key confirmation (the MIC), key encryption (wraps the group key) and temporal key (encrypts data)'),
    ('MIC', 'message integrity check: a keyed hash that proves a message came from someone holding the key and was not altered'),
    ('CCMP', 'the AES-CCM based protocol that encrypts and authenticates Wi-Fi data frames'),
    ('PN', 'packet number: the 48-bit counter in CCMP that is part of the nonce and prevents replay'),
    ('SAE', 'Simultaneous Authentication of Equals: WPA3\'s password-based key exchange, resistant to offline guessing'),
    ('PMF (802.11w)', 'protected management frames: authenticated and encrypted deauthentication and disassociation'),
    ('OWE', 'Opportunistic Wireless Encryption: unauthenticated Diffie-Hellman for open networks (Wi-Fi Enhanced Open)'),
    ('evil twin', 'a rogue access point imitating a real network\'s name to capture clients or credentials'),
    ('sequence number (802.11)', 'a 12-bit counter in each 802.11 frame, increased by the transmitter'),
    ('Radiotap', 'the capture-only header added before an 802.11 frame with channel, signal strength and rate'),
]

CHAPTER = chapter('wifi', 'Wi-Fi: 802.11 and Its Security',
                  'Frames and Frame Control, joining a network, the WPA2 four-way handshake and CCMP, WPA3 (SAE, PMF, OWE), 802.1X, and a real capture to open in Wireshark and a hex viewer',
                  'troubleshoot', 105,
                  ['Read an 802.11 frame header and Frame Control field, and follow a client from beacon to encrypted data',
                   'Derive the WPA2 keys from a passphrase, verify a handshake MIC, and say why a recorded handshake allows offline guessing',
                   'Explain how CCMP encrypts each frame, what the packet number is for, and how a single flipped bit is detected',
                   'Say what WPA3 (SAE, PMF, OWE) and 802.1X change, and why transition mode and unvalidated server certificates weaken them',
                   'Open the lab capture in Wireshark with decryption, and spot a forged deauthentication from sequence numbers'],
                  blocks, terms, part='net', file='19a-wifi.gm', section='Wireless',
                  needs=['crypto-symmetric', 'crypto-hashing', 'wireshark'],
                  summary=[
                      'Wi-Fi sends frames through the air, so anyone in range can hear them. Encryption is what separates heard from read.',
                      'A client finds a network from a beacon, joins with Authentication and Association, and then runs the four-way handshake that proves both sides know the key.',
                      'WPA2 turns a passphrase into a PMK with PBKDF2. A recorded handshake lets anyone test guesses offline. CCMP encrypts each data frame and drops a replayed packet number.',
                      'WPA3 uses SAE to produce the PMK, so a guess needs a live exchange. PMF, when required, makes a forged deauthentication harmless. OWE encrypts open networks without proving who the access point is.',
                      '802.1X replaces the shared passphrase with a per-user login. The access point relays that login to a RADIUS server. An unchecked server certificate lets an evil twin collect credentials.',
                  ])
