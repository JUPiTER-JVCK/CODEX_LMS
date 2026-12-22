from rf import *

# Part "RF & Wireless Instruments", chapter 2 of 6. Capture: labs/wireless/wifi-beacons.pcap (tools/wireless_caps.py).
# test/wireless.py runs every `$ command` transcript in this file with a real tshark.
C = 'wifi-beacons'

blocks = [
    P('''“Supports monitor mode and injection” is printed on many adapter boxes. It sounds like a property of the hardware. For the adapter in the [previous chapter](#rfdev-alfa) the answer has changed from one Linux release to another while the hardware stayed the same.
    In this chapter you read a small capture as an instrument reading, decide what it proves, and learn how to test a capability without claiming more than you saw. The frames themselves were introduced in [Wi-Fi: 802.11 and Its Security](#wifi).'''),
    permission('**Injection transmits.** Deauthentication, jamming and injection against networks you do not own can break interception, computer-misuse and interference laws. This course gives no injection steps. Test injection only on your own equipment, in a shielded or isolated room, within your country’s radio rules.'),
    no_hardware('The capture has six beacons and is small enough to read completely.'),

    H2('Three modes that sound alike', 'modes'),
    TABLE(['Mode', 'What reaches you', 'What you transmit'], [
        ['**Managed**', 'traffic for your own connection', 'normal traffic, with acknowledgements'],
        ['**Monitor**', 'every frame the radio can decode on its channel', 'nothing, if you only capture'],
        ['**Active monitor**', 'as monitor', 'the radio also acknowledges frames sent to its address'],
    ], 'What each mode means'),
    P('''**Injection** is separate again: a program hands the kernel a complete 802.11 frame to transmit. Four different questions follow. Is the mode offered? Do frames arrive? Does an injected frame leave? Does the radio acknowledge? One “yes” does not answer the others. This adapter declares active monitor, and the author of `hcxdumptool` warns against trusting that declaration [CR].'''),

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

    H2('Capability belongs to a kernel', 'regression'),
    P('''In December 2025 users reported that monitor mode with the `mt7921u` driver failed on Linux 6.18 [CR]. Discussion on the public lists traced capture and injection failures to a change in `mac80211` (commit `0a44dfc07074`, “simplify non-chanctx drivers”). A **channel context** is how mac80211 records which channel a radio is using, and monitor mode lost track of it for drivers such as this one [CR].'''),
    TABLE(['Question', 'What the sources say'], [
        ['When did the change arrive?', 'they disagree: one vulnerability record says Linux 6.9, a driver developer’s issue lists 6.13 and later'],
        ['Is it fixed?', 'a patch was in its fifth revision in June 2026; its state in your kernel is unknown until you check'],
        ['Does injection work?', 'a distributor reported failure on 6.17 and recommended passive monitoring only'],
        ['Will it work for you?', '[LD]: test your exact kernel and firmware'],
    ], 'Community reports [CR]; neither Alfa nor MediaTek has confirmed them here'),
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
       why='A decoder that assumes 8 bytes works on the capture in the Wi-Fi chapter and fails on this one. Trust the length field, but check it.',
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
    CHECK('rfdev-wifimon-checkpoint', 'Capture and claims',
          Q('Who writes the signal strength in a Radiotap header?', [('The access point', False), ('The capturing receiver', True), ('Wireshark, when it opens the file', False)], 'It is metadata from your own radio, so it changes when you move.'),
          Q('Why might injection work on one Linux release and fail on the next?', [('The antenna wears out', False), ('The path through mac80211 and the driver changed', True), ('Wi-Fi 6 forbids it', False)], 'Capability is a property of hardware, firmware and kernel together.'),
          Q('Your capture contains a neighbour’s network. What do you do?', [('Report it as a finding', False), ('Leave it out and discard its data', True), ('Test its password', False)], 'It is outside the scope.'),
          Q('Your 6 GHz capture is empty. What do you check first?', [('Whether this computer is allowed and able to listen there', True), ('Whether the access point is broken', False), ('Whether 6 GHz exists', False)], 'Test the instrument before the network.')),

    H2('Glossary and next steps'),
    P('''Wi-Fi adapters give you frames and hide the radio signal. [SDR Fundamentals](#sdr-basics) goes one level down, to the samples.'''),
]

CHAPTER = chapter('rfdev-wifimon', 'Capture, Monitor Mode and Injection: Capabilities and Limits',
                  'Read a beacon capture as an instrument reading, test what an adapter really does on your kernel, and write claims that survive review',
                  'rfdev-alfa', 75,
                  ['Tell managed, monitor and active monitor mode and injection apart', 'Read frequency and signal from a Radiotap header', 'Explain why capture and injection depend on the kernel', 'Write a capture report with versions, hashes, scope and limits'],
                  blocks, [('active monitor', 'a monitor mode in which the radio also acknowledges frames sent to its address'), ('channel context', 'mac80211’s record of the channel a radio is using; often written chanctx'), ('Radiotap', 'receiver notes such as frequency and signal, stored in front of each captured frame'),
                           ('injection', 'handing the kernel a complete 802.11 frame to transmit'), ('regression', 'something that used to work and was broken by a later change')],
                  part='rf', file='92b-rfdev-wifimon.gm')
