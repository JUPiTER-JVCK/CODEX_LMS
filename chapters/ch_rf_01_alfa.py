from rf import *

# Fixture: labs/rf/adapter_reports.json. Lab: rfadapter (src/ws-9-rf.js).
R = data('adapter_reports.json')['reports']
LS = R[0]['lsusb']

blocks = [
    P('''[Wi-Fi: 802.11 and Its Security](#wifi) showed what the frames say. You plug in a USB Wi-Fi adapter, capture for a minute and see nothing. Is the network silent, is the adapter on the wrong channel, or can this kernel not capture at all? You can only answer if you know your instrument.
    This chapter takes one Wi-Fi adapter, an **Alfa AWUS036AXML**, apart from the antenna to the USB plug: what the radio does, how it gets its speed, which channels it can use, how the computer recognises it, and which of the claims on its box can be shown to be true. [Radio from the Ground Up](#rf-physics) covered the waves. The previous chapter explains the protocol. The next chapter, [Firmware, Drivers and the Kernel](#rfdev-stack), follows the same adapter into its firmware and the Linux kernel.'''),
    permission(),
    no_hardware('The adapter reports below are written in the shape of real tool output.'),

    H2('Evidence labels: how sure is each fact?', 'evidence'),
    P('''You know the labels [DS], [VM], [CR] and [LD] from [Radio from the Ground Up](#rf-physics). Here they decide what you may claim about this adapter. The sources were read in December 2026. A [DS] line can go in a report with its source. A [CR] or [LD] line needs your own test first.'''),
    TABLE(['Fact about the AWUS036AXML', 'Evidence'], [
        ['MediaTek MT7921AUN chip; 802.11a/b/g/n/ac/ax, two streams; Bluetooth 5.2', '[DS] Alfa product page'],
        ['20 and 40 MHz channels at 2.4 GHz; 20, 40 and 80 MHz at 5 and 6 GHz', '[DS] Alfa product page'],
        ['USB-C, two RP-SMA antenna connectors, Windows and Linux', '[DS] Alfa product page'],
        ['“3000 Mbps”', '[VM]; Alfa itself says 800 to 1200 Mbps is more usual'],
        ['USB ID `0e8d:7961`; driver `mt7921u`, in Linux since 5.18; 6.12 or later recommended', '[CR] the USB-WiFi adapter list'],
        ['6 GHz is usable', '[LD] depends on the kernel’s country rules'],
        ['Monitor capture and injection work', '[CR] [LD] depends on the kernel; see [the regression](#rfdev-wifimon/regression) two chapters on'],
    ], 'What is known, and how'),

    H2('Inside the case', 'inside'),
    P('''Alfa publishes the chip name, the bands and the connectors [DS]. It does not publish a circuit diagram, and neither does MediaTek. The picture below is therefore the *general* structure of a two-stream USB Wi-Fi adapter, with the published facts marked on it. It is good enough to reason with.'''),
    ASCII('''
                    ┌────────────────────┐    ┌──────────────────────────────────────────────┐
      ⟪y:antenna 1⟫ ──▶ │ ⟪b:front end⟫          │    │ ⟪g:MT7921AUN⟫, one chip                          │
                    │ switch, low-noise  │    │ ⟪b:radio⟫ ─▶ ⟪b:ADC⟫ ─▶ ⟪b:baseband (PHY)⟫ ─▶ ⟪b:MAC⟫        │
      ⟪y:antenna 2⟫ ──▶ │ amplifier, power   │◀──▶│                                              │ ──USB──▶ computer
                    │ amplifier, filters │    │ ⟪y:microcontroller that runs the firmware⟫       │
                    │                    │    │ ⟪d:Bluetooth 5.2 shares the package⟫             │
                    └────────────────────┘    └──────────────────────────────────────────────┘
    '''),
    TABLE(['Stage', 'Its job', 'What goes wrong there'], [
        ['Antennas, 5 dBi, two RP-SMA [DS]', 'catch and launch waves', 'loose connector, wrong connector, both sticks parallel to the target'],
        ['Front end', 'switch between send and receive; amplify; reject other bands', 'overload next to a transmitter'],
        ['Radio', 'shift the channel down to low frequency', 'tuned to a different channel from the one you think'],
        ['ADC and baseband (PHY)', 'samples to symbols to bits; error correction', 'a damaged frame is dropped here, and you are never told'],
        ['MAC', 'timing, acknowledgements, retries, address filter, encryption', 'in managed mode it hides frames for other stations'],
        ['Microcontroller and firmware', 'scanning, power saving, rate choice, talking to the driver', 'wrong or missing firmware; a crash that needs a reset'],
        ['USB', 'move frames and commands to the computer', 'a slow port, a bad cable, too little power'],
    ], 'Seven places where a frame can be lost before your software sees it'),
    P('''Compare that with the [SDR](#sdr-basics) you have already met, where only the first three rows are hardware. Here **five of the seven are out of your reach**. That is the price of a finished product, and it is the reason to be careful with the sentence “the adapter received nothing”.'''),

    H2('OFDM and link rates: how Wi-Fi 6 gets its speed', 'phy'),
    P('''“802.11ax, two streams, 80 MHz” is a formula in disguise. Take it apart, and every speed on the box can be checked.
    Wi-Fi does not send one fast signal. It splits the channel into many narrow **subcarriers** and sends a slow stream on each, at the same time. This is **OFDM**. Slow streams are easy to protect from multipath: each symbol is long, and a short pause, the **guard interval**, lets the echoes die away before the next one. Wi-Fi 6 made the subcarriers four times narrower (78.125 kHz) and the symbols four times longer (12.8 µs) than Wi-Fi 5.'''),
    ASCII('''
      one 20 MHz channel, 242 usable subcarriers of 78.125 kHz

      ⟪d:│⟫⟪b:▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌⟫⟪d: · ⟫⟪b:▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌⟫⟪d:│⟫   frequency ──▶
       ⟪d:edge kept empty        centre kept empty        edge kept empty⟫

      time ──▶   ⟪y:│pause│⟫⟪b:       symbol 12.8 µs       ⟫⟪y:│pause│⟫⟪b:       symbol 12.8 µs       ⟫
                  ⟪y:0.8 µs⟫                              ⟪y:0.8 µs⟫
    '''),
    P('''Now count. In each symbol, every data subcarrier carries a few bits (the constellation decides how many), some of those bits are spent on error correction (the **coding rate**), and each antenna stream does this independently:'''),
    TEXT('''
    rate = data subcarriers × bits per subcarrier × coding rate × streams / (symbol + guard interval)
    '''),
    RUN('''
    tones = {20: 234, 40: 468, 80: 980, 160: 1960}
    mcs = {0: ("BPSK", 1, 1/2), 4: ("16-QAM", 4, 3/4), 7: ("64-QAM", 6, 5/6),
           9: ("256-QAM", 8, 5/6), 11: ("1024-QAM", 10, 5/6)}

    def rate_mbps(width, index, streams, guard=0.8):
        name, bits, coding = mcs[index]
        return tones[width] * bits * coding * streams / (12.8 + guard)

    print("MCS  modulation   20 MHz   40 MHz   80 MHz   (two streams, Mb/s)")
    for index, (name, bits, coding) in mcs.items():
        print(f"{index:3}  {name:10}" + "".join(f"{rate_mbps(w, index, 2):9.1f}" for w in (20, 40, 80)))
    '''),
    P('''The number in the first column is the **MCS**, the modulation and coding scheme. The sender chooses it again and again, frame by frame, from what recently got through. Remember the constellation picture in [Radio from the Ground Up](#rf-physics/modulation): MCS 11 needs an SNR around 35 dB, which means the same room and little else on the channel. One wall later you are at MCS 7 or below.'''),
    H3('Where “3000 Mbps” comes from', 'marketing'),
    P('''The box promises 3000. The best number in the table is 1201. Where is the rest? Add the best case of each band:'''),
    RUN('''
    best = {"2.4 GHz, 40 MHz": 468 * 10 * 5 / 6 * 2 / 13.6,
            "5 GHz, 80 MHz": 980 * 10 * 5 / 6 * 2 / 13.6,
            "6 GHz, 80 MHz": 980 * 10 * 5 / 6 * 2 / 13.6}
    for band, mbps in best.items():
        print(f"{band:16} {mbps:7.0f} Mb/s")
    print(f"{'added up':16} {sum(best.values()):7.0f} Mb/s")
    '''),
    P('''The three best cases add up to about 2975, which rounds to 3000 rather well. That is our arithmetic, not a statement by Alfa, but it is how such numbers are usually made. A client uses **one band at a time**, so the sum describes no connection that you can have. Then subtract headers, pauses, acknowledgements and the other direction, and real transfers reach perhaps 60 to 70 per cent of the link rate. Alfa’s own remark that 800 to 1200 Mbps is more usual [DS] fits this well.'''),
    CALLOUT('why', 'Why an analyst should care about MCS', 'A sniffer must decode a frame with *its own* antenna at *its own* position. If a laptop and an access point one metre apart talk at MCS 11 and you sit two rooms away, you hear that they talk and fail to decode what they say. Beacons and handshakes are sent at slow, robust rates, so you still see those. **A capture with every beacon and hardly any data is normal**, and it does not mean that nobody is using the network.'),
    H3('Sharing a channel between several clients', 'ofdma'),
    P('''Older Wi-Fi gave the whole channel to one station at a time, even for a 60-byte message. A **station** here is a client device on the network. Wi-Fi 6 can divide one transmission between several stations. This is **OFDMA**, and each piece is a **resource unit** (RU):'''),
    TABLE(['RU size (subcarriers)', 'Of which carry data', 'Fit in 20 MHz', 'Good for'], [
        ['26', '24', '9', 'sensors, voice, short messages'],
        ['52', '48', '4', 'small web requests'],
        ['106', '102', '2', 'ordinary traffic'],
        ['242', '234', '1', 'one station takes the whole 20 MHz'],
        ['484 / 996', '468 / 980', 'needs 40 / 80 MHz', 'large downloads'],
    ], 'Resource units in 802.11ax'),
    P('''For capture this has a consequence. In an **uplink** OFDMA transmission, several stations send at the same moment, each on its own slice, after a trigger from the access point. A sniffer that does not know the assignment may decode only some of them. Modern Wi-Fi is becoming harder to observe completely, even with permission and good equipment.'''),

    H2('Channels and bands', 'channels'),
    P('''Channel numbers are a shorthand for centre frequencies, and each band has its own starting point. The rules are simple enough to compute, and it is worth doing, because **the same number means different frequencies in different bands**. Channel 1 exists at 2412 MHz and again at 5955 MHz.'''),
    RUN('''
    def centre(band, channel):
        if band == 2:
            return 2484 if channel == 14 else 2407 + 5 * channel
        return {5: 5000, 6: 5950}[band] + 5 * channel

    for band, channels in ((2, (1, 6, 11, 13)), (5, (36, 52, 100, 149)), (6, (1, 5, 37, 229))):
        for channel in channels:
            print(f"band {band}  channel {channel:3} = {centre(band, channel)} MHz")
    '''),
    TABLE(['Band', 'Width per channel here', 'What is special'], [
        ['2.4 GHz', '20 or 40 MHz [DS]', 'long range; at 20 MHz width, channels 1, 6 and 11 do not overlap, and where channels 1 to 13 are allowed, 1, 5, 9 and 13 also do not overlap; shared with Bluetooth, Zigbee and microwave ovens'],
        ['5 GHz', '20, 40 or 80 MHz [DS]', 'much more room; some channels are shared with radar and need **DFS**: listen first, and leave if radar appears'],
        ['6 GHz', '20, 40 or 80 MHz [DS]', 'the newest and cleanest; WPA3 is mandatory; strict power rules; often switched off by [the country table](#rfdev-alfa/regdomain)'],
    ], 'Three bands with three characters'),
    P('''Why some 2.4 GHz channels overlap, and which ones do not, is in [Wi-Fi](#wifi/air): the numbers are 5 MHz apart and a signal is about 20 MHz wide.'''),
    P('''Wide channels are made by bonding neighbours. One of the 20 MHz pieces is the **primary channel**: beacons and handshakes travel there. If you set a monitor interface to the wrong 20 MHz piece of an 80 MHz network, you miss the beacons, so take the primary channel from a scan and not from the centre frequency of the wide channel.
    At 6 GHz there are up to 59 channels of 20 MHz, and listening on each in turn is slow. So 802.11ax marks every fourth one, starting with channel 5, as a **preferred scanning channel** (PSC), where access points are encouraged to put their primary. An access point with several bands also mentions its 6 GHz sibling in its 2.4 and 5 GHz beacons. If 6 GHz is disabled on your computer, those mentions may be the only evidence of it that you can collect.'''),
    TABLE(['Limit', '2.4 GHz', '5 GHz', '6 GHz', 'Evidence'], [
        ['Highest transmit power', '18 dBm', '16 dBm', '15 dBm', '[DS]'],
        ['In milliwatts', '63', '40', '32', 'computed'],
        ['With the 5 dBi antenna', '23 dBm', '21 dBm', '20 dBm', 'computed; the legal limit where you live may be lower'],
    ], 'What the adapter can send'),
    CALLOUT('gotcha', '“Long range” adapters hear further than they can speak', 'A better antenna improves both directions. A stronger amplifier improves only one. The access point must also hear *you*, and a phone sends perhaps 15 dBm. When you see somebody else’s access point at −80 dBm, it does not follow that it could hear your adapter. For passive work this does not matter at all: receiving needs no transmit power.'),

    H2('From the socket to a network interface', 'stack'),
    P('''Several pieces of software must cooperate before you see an interface. When something is missing, find the lowest layer that is broken and stop there. A **channel context** is how the kernel records which channel a radio is using; [Capture, Monitor Mode and Injection](#rfdev-wifimon/regression) uses that record.'''),
    ASCII('''
      ⟪d:your tools⟫     iw, tcpdump, Wireshark
           │  ⟪d:nl80211⟫
      ⟪b:cfg80211⟫       the country rules: which channels, how much power
           │
      ⟪b:mac80211⟫       802.11 frames, monitor mode, channel contexts
           │
      ⟪g:mt7921u⟫        the driver for this chip family on USB
           │  ⟪d:USB⟫
      ⟪y:firmware⟫       two files loaded into the chip when it starts
           │
      ⟪y:MT7921AUN⟫      the radio, and two antennas
    '''),
    P('''The driver loads two firmware files from `mediatek/` in the Linux firmware collection [DS]: `WIFI_MT7961_patch_mcu_1_2_hdr.bin` and `WIFI_RAM_CODE_MT7961_1.bin`. If they are missing, the USB device appears and the network interface does not. The Bluetooth half of the chip has its own firmware and driver, which this course has not verified.'''),

    P('''This is the short version. [Firmware, Drivers and the Kernel](#rfdev-stack) opens each box, and shows how to find out which one has failed.'''),

    H2('Read the USB ID first', 'usb'),
    ANAT('One line of lsusb', [('Bus 002 Device 003:', 'where it is plugged in; changes when you replug it'), ('ID 0e8d:7961', 'vendor and product: MediaTek, MT7921 family'), ('MediaTek Inc. Wireless_Device', 'a description from a table or the device; not proof of a model')]),
    P('''The ID names the **chip family**. Alfa uses MediaTek’s standard ID, and so do other makers, so `0e8d:7961` does not prove that you hold an AWUS036AXML. Read the label too. This matters when you follow a guide, because Alfa’s names are easy to confuse:'''),
    TABLE(['Label', 'Chip', 'Linux driver', 'Evidence'], [
        ['AWUS036AXML', 'MT7921AUN', '`mt7921u`, in the kernel', '[DS]'],
        ['AWUS036AXM', 'MT7921AUN', '`mt7921u`, in the kernel', '[CR]'],
        ['AWUS036ACH', 'RTL8812AU (Realtek)', 'separate `rtl8812au` driver', '[CR]'],
        ['AWUS036AX, AXER', 'RTL8832BU (Realtek)', 'limited', '[CR]'],
        ['AWUS036AXMLE', 'not verified', 'check with `lsusb`', 'no primary source found'],
    ], 'Similar names, different radios'),
    CMD('lsusb', 'net-rf', 'Linux', 'List USB devices, with the vendor and product ID that identifies each chip family.', 'lsusb [-d VENDOR:PRODUCT] [-t] [-v]',
        ['`lsusb` reads what each USB device says about itself. `-d 0e8d:7961` shows only the MT7921 family, and `-t` shows which driver has claimed each device and how fast its port runs.',
         '**Platform.** Linux. On macOS use `ioreg -p IOUSB -w0`; inside a Linux virtual machine, pass the USB device through to the guest first.'],
        flags=[('-d VENDOR:PRODUCT', 'only this ID'), ('-t', 'a tree with drivers and speeds'), ('-v', 'every descriptor; use sudo for all of it')],
        examples=[('ex', 'Find the adapter', 'lsusb -d 0e8d:7961', LS), ('ex', 'See which driver owns it', 'lsusb -t')],
        gotchas=['An ID identifies the chip family, not the product on the label. Several MT7921 adapters share this one.'],
        notes=['Read-only. It transmits nothing.'], see=['dmesg', 'iw list'], tags=['usb', 'alfa', 'rf']),
    CMD('dmesg', 'net-rf', 'Linux', 'Read the kernel’s messages: which driver took a device, and which firmware it loaded.', 'sudo dmesg [-w] [-T] | grep -i PATTERN',
        ['The kernel logs each step when you plug something in. For this adapter you want the two firmware lines from `mt7921u`, because a later claim about the radio is only reproducible with the firmware build beside it.',
         '**Platform.** Linux; most distributions require `sudo`. macOS also has a `dmesg`, but nothing about this driver will be in it.'],
        flags=[('-w', 'keep printing as new messages arrive'), ('-T', 'readable times')],
        examples=[('ex', 'Firmware and build time', 'sudo dmesg | grep -i mt7921u', '\n'.join(R[2]['dmesg'])), ('ex', 'Watch while you plug the adapter in', 'sudo dmesg -w')],
        gotchas=['No firmware line usually means that the firmware package is missing or older than the driver.'],
        notes=['Read-only. The sample output is synthetic.'], see=['lsusb', 'iw list', 'journalctl'], tags=['sudo', 'kernel', 'firmware', 'rf']),

    H2('What happens in the first second', 'enumeration'),
    P('''Between plugging in and the line in `lsusb`, the computer interviews the device. The interview is called **enumeration**, and it always follows the same script:'''),
    ASCII('''
      computer (host)                                       adapter (device)
        │                                                        │
        │◀──────── ⟪d:a resistor or link training says "present"⟫ ───────│
        │── ⟪b:reset⟫ ──────────────────────────────────────────────▶│  answers at address 0
        │── ⟪b:GET_DESCRIPTOR (device)⟫ ────────────────────────────▶│
        │◀──────────────── ⟪g:18 bytes: who I am⟫ ───────────────────│  ⟪y:0e8d:7961 is in here⟫
        │── ⟪b:SET_ADDRESS⟫ ────────────────────────────────────────▶│  gets its own number
        │── ⟪b:GET_DESCRIPTOR (configuration)⟫ ─────────────────────▶│
        │◀──────────────── ⟪g:interfaces and endpoints⟫ ─────────────│  what I can do
        │── ⟪b:SET_CONFIGURATION⟫ ──────────────────────────────────▶│  ready
        │                                                        │
        ⟪d:now the kernel looks for drivers, one for each interface⟫
    '''),
    P('''No driver for Wi-Fi has been involved so far. Every USB device can be interviewed by every computer. That is why `lsusb` can list an adapter that no driver supports, and why a line in `lsusb` proves so little.
    The first answer, the **device descriptor**, is always 18 bytes. Here is one built for this adapter’s ID. It is synthetic, but the layout comes from the USB specification:'''),
    ANAT('A USB device descriptor, 18 bytes', [('12 01', 'length 18, type 1 (device)'), ('10 03', 'USB 3.1, little-endian: 0x0310'), ('ef 02 01', 'class: “look at each interface group separately”'), ('09', 'control packet size (2 to the power 9 at USB 3)'), ('8d 0e', '**vendor 0x0e8d**, MediaTek'), ('61 79', '**product 0x7961**'), ('00 01', 'device release 1.00'), ('01 02 03', 'numbers of the text strings: maker, product, serial'), ('01', 'one configuration')]),
    RUN('''
    import struct

    raw = bytes.fromhex("1201" "1003" "ef0201" "09" "8d0e" "6179" "0001" "010203" "01")
    size, kind, usb, dclass, sub, proto, packet, vid, pid, release, s1, s2, s3, configs = \\
        struct.unpack("<BBHBBBBHHHBBBB", raw)

    print("length ", size, "of", len(raw))
    print("USB    ", f"{usb >> 8}.{usb >> 4 & 15}")
    print("ID     ", f"{vid:04x}:{pid:04x}")
    print("class  ", f"{dclass:02x}/{sub:02x}/{proto:02x}")
    '''),
    P('''Notice the bytes `8d 0e`. USB sends the low byte first, so the vendor number appears backwards in a dump. It is the same little-endian habit that you met in [Radiotap](#wifi/frames) and will meet again in [Bluetooth](#ble).'''),
    H3('One stick, two devices', 'composite'),
    P('''The adapter also contains Bluetooth 5.2 [DS]. A USB device can hold several **interfaces**, and each may get a different driver. The Linux `mt7921u` driver does not claim every interface of `0e8d:7961`. Its table asks for an interface whose class, subclass and protocol are all `ff`, meaning “vendor-specific” [DS: Linux source]. In the lab reports the driver writes its messages with the name `2-1:1.3`:'''),
    ANAT('A kernel name for a USB interface', [('2-1', 'bus 2, port 1'), (':1', 'configuration 1'), ('.3', 'interface number 3: the Wi-Fi half')]),
    P('''So lower interface numbers belong to something else, here the Bluetooth half, which Linux normally gives to its generic Bluetooth USB driver. One half can work while the other fails. If somebody says “the adapter is broken”, ask *which interface*.'''),
    H3('Endpoints: the pipes', 'endpoints'),
    P('''Each interface has **endpoints**, one-way pipes with a number and a type. A Wi-Fi adapter uses **bulk** pipes: they carry as much as the bus has free, they are checked and repeated, and they have no guaranteed timing. The Linux driver family `mt76` names them by purpose [DS: Linux source]:'''),
    TABLE(['Direction', 'Pipes', 'Carries'], [
        ['Device to computer', '2: received packets; answers to commands', 'frames from the air, and replies from the firmware'],
        ['Computer to device', '1: commands', 'orders to the firmware, and the firmware itself'],
        ['Computer to device', '4 or more: best effort, background, video, voice', 'frames to send, sorted into the four Wi-Fi priority classes'],
    ], 'How mt76 uses USB pipes'),
    P('''“No guaranteed timing” is the important phrase. A frame that must be answered within 16 millionths of a second cannot wait for a trip over USB to the computer and back. Acknowledgements must therefore be made *inside* the adapter. **Active monitor** is a monitor mode in which the radio also acknowledges frames sent to its own address. That is why such a mode depends on chip and firmware and cannot simply be added in software. [Capture, Monitor Mode and Injection](#rfdev-wifimon/timing) is the home of that timing.'''),

    H2('USB speed and power: the port matters', 'port'),
    P('''The same plug can hide very different connections, and two numbers decide whether the adapter is comfortable: speed and power.'''),
    TABLE(['Connection', 'Signalling rate', 'Usable, roughly', 'Power at 5 V'], [
        ['USB 2.0 High Speed', '480 Mb/s', 'up to about 350 to 400 Mb/s', '500 mA = 2.5 W'],
        ['USB 3 SuperSpeed', '5 Gb/s', 'up to about 3 Gb/s or more', '900 mA = 4.5 W'],
        ['The adapter needs', '1201 Mb/s at best', '', '**2.7 W maximum** [DS]'],
    ], 'What the port offers and what the adapter wants'),
    P('''Look at the power column. At full load the adapter may ask for more than a plain USB 2.0 port must supply. An unpowered hub that shares one port between four devices is worse. The symptom is not a polite message. It is a device that vanishes and comes back while transmitting. Check the speed that was really negotiated. In the tree below, `If 3` is the interface number:'''),
    SH('''
    lsusb -t                      # look for 480M or 5000M on the adapter's line
    # /:  Bus 02.Port 1: Dev 1, Class=root_hub, Driver=xhci_hcd/4p, 5000M
    #     |__ Port 1: Dev 3, If 3, Class=Vendor Specific Class, Driver=mt7921u, 5000M
    '''),
    P('The connector shapes and names such as “USB 5Gbps” are explained in [Hardware](#hardware/usb).'),
    CALLOUT('gotcha', 'USB 3 can deafen a 2.4 GHz radio', 'USB 3 signals at 5 Gb/s, and the noise of that signalling is spread around 2.5 GHz, next to the band you are trying to hear. Intel published measurements of this effect. If your 2.4 GHz captures are poor and 5 GHz is fine, move the adapter away from the computer with a good USB extension cable. You may also force it on to a USB 2 cable as an experiment: slower, but quieter.'),

    H2('Managed, AP, monitor: what the kernel says it can do', 'modes'),
    P('''`iw list` prints the modes the driver offers. **Managed** joins a network, **AP** runs one, and **monitor** receives frames that are not addressed to you. The same adapter gives different answers on different kernels: the community list has monitor from 5.18 and AP from 5.19 [CR].'''),
    WIDGET('rfadapter', reports=R),
    P('''Try *It offers monitor mode* and then *It captures frames in monitor mode* on Linux 6.18. The first is supported by the output. The second is not contradicted, but nothing on the screen shows it either. Most wrong conclusions about adapters come from treating those two as the same claim.'''),
    CMD('iw list', 'net-rf', 'Linux', 'Print what each Wi-Fi radio and its driver declare: modes, bands, channels and limits.', 'iw list',
        ['Look for `Supported interface modes`, then for the bands and the channels marked `disabled` or `no IR`. Save the whole output with the kernel version from `uname -r`; it is evidence.',
         '**Platform.** Linux only. macOS has no `iw`, and Alfa lists only Windows and Linux for this adapter.'],
        examples=[('ex', 'The declared modes', 'iw list | grep -A 8 "Supported interface modes"', '\tSupported interface modes:\n\t\t * managed\n\t\t * AP\n\t\t * monitor'), ('ex', 'Keep the evidence', '{ uname -r; iw list; } > adapter-report.txt')],
        gotchas=['A listed mode is a declaration by the driver. It does not prove that frames arrive, or that injection works.'],
        notes=['Read-only. The sample output is shortened and synthetic.'], see=['iw reg get', 'iw set type monitor', 'lsusb'], tags=['wifi', 'monitor', 'alfa', 'rf']),

    H2('The regulatory domain: the country decides, not the box', 'regdomain'),
    P('''Radio rules differ by country, so the kernel keeps a **regulatory domain**: a table of allowed channels and power. A channel can be `disabled`, or marked **no-IR** (*no initiating radiation*), which means you may listen but must not transmit until you have heard an access point there. In one user’s report, an adapter that supports 6 GHz still had it disabled under country `DE` [CR].
    So “I found no 6 GHz network” has at least four explanations: the country table, the driver, the antenna’s distance from the access point, or no network. Read the table before you walk around the building. Setting a false country is not a fix: it can make your equipment transmit illegally.'''),
    CMD('iw reg get', 'net-rf', 'Linux', 'Show the regulatory domain in force: allowed frequencies, power and flags.', 'iw reg get',
        ['Each line is a frequency range, a maximum channel width, a power limit and flags. `NO-IR` permits listening only. Country `00` is the cautious worldwide default.', '**Platform.** Linux only.'],
        examples=[('ex', 'Which rules apply now?', 'iw reg get'), ('ex', 'Only the 6 GHz ranges', 'iw reg get | grep -E "59[0-9][0-9]|6[0-9]{3}|71[0-9][0-9]"')],
        gotchas=['Do not set a country you are not in to unlock channels. The limits exist because other services use those frequencies.'],
        notes=['Reading the domain changes nothing and transmits nothing.'], see=['iw list'], tags=['wifi', '6ghz', 'regulatory', 'rf']),

    H2('Read your own link', 'link'),
    P('''The safest radio experiment there is: connect to your **own** access point in normal managed mode and ask the driver how it is going. One command shows most of what this chapter has explained:'''),
    CMD('iw dev link', 'net-rf', 'Linux', 'Show the current Wi-Fi connection: access point, channel, signal and the data rate in use.', 'iw dev IFACE link',
        ['The rate lines describe the *last* frame in each direction, not an average. Run the command several times. `HE-MCS` means 802.11ax, `HE-NSS` is the number of streams and `HE-GI 0` is the 0.8 µs guard interval.',
         '**Platform.** Linux. On macOS hold Option and click the Wi-Fi icon; on Windows use `netsh wlan show interfaces`.'],
        examples=[('ex', 'How good is my link?', 'iw dev wlan1 link', 'Connected to 02:1a:11:00:00:02 (on wlan1)\n\tSSID: LabNet-5\n\tfreq: 5180\n\tsignal: -52 dBm\n\trx bitrate: 960.7 MBit/s 80MHz HE-MCS 9 HE-NSS 2 HE-GI 0 HE-DCM 0\n\ttx bitrate: 720.6 MBit/s 80MHz HE-MCS 7 HE-NSS 2 HE-GI 0 HE-DCM 0'),
                  ('ex', 'Watch it while you walk', 'watch -n 1 iw dev wlan1 link')],
        gotchas=['An idle link often shows a very low rate, because the last frame was a small management frame. Load the link before you judge it.'],
        notes=['Read-only: it asks the driver and transmits nothing by itself. The sample output is synthetic. Use it on your own network.'], see=['iw list', 'iw reg get', 'lsusb'], tags=['wifi', 'signal', 'mcs', 'rf']),
    P('''Check the sample with the formula: 80 MHz, two streams, MCS 9 is 980 × 8 × 5/6 × 2 / 13.6 = 960.8. MCS 7 gives 720.6. The driver and the arithmetic agree to within a rounding step, so you now understand every word in the line.'''),
    P('''Two different rates in the two directions are normal. Each side chooses for itself, from its own experience of what arrives. A large, lasting difference is a clue: perhaps one side has a noisy neighbour, or a weak transmitter.'''),

    H2('Which computer to use', 'platform'),
    TABLE(['System', 'What to expect'], [
        ['Linux', 'the driver is in the kernel from 5.18 [CR]; the commands here apply directly'],
        ['macOS', 'Alfa does not list it [DS]; use a Linux virtual machine with USB passed through [CR]. A distributor page that claims a built-in macOS driver contradicts Alfa and was not verified'],
        ['Windows', 'listed by Alfa [DS]; 6 GHz needs Windows 11 [CR]; the `iw` commands do not apply'],
    ], 'Platforms'),

    H2('A small parser for a big habit', 'example'),
    P('''You will compare these reports often, so let a program extract the facts. Change the ID below to `0bda:8812` and run it again.'''),
    RUN('''
    line = "Bus 002 Device 003: ID 0e8d:7961 MediaTek Inc. Wireless_Device"
    families = {"0e8d:7961": "MediaTek MT7921 family"}

    usb_id = line.split(" ID ")[1].split()[0]
    print("ID     :", usb_id)
    print("family :", families.get(usb_id, "unknown"))
    print("model  : read the label")
    '''),

    H2('Practice', 'practice'),
    fixture('adapter_reports.json'),
    EX('rfdev-alfa-ex-id', 'Name the family, not the model', 'py',
       '''Write `identify(line)` for one line of `lsusb`. Return `"MT7921 family"` when the ID is `0e8d:7961` in either letter case, `"unknown"` for any other ID, and `None` when the line has no `ID` field.''',
       '''
       def identify(line):
           parts = line.split(" ID ")
           if len(parts) < 2:
               return None
           usb_id = parts[1].split()[0].lower()
           return "MT7921 family" if usb_id == "0e8d:7961" else "unknown"
       ''',
       hints=['Split on `" ID "` first. If there is only one piece, the field is missing.'],
       why='The function cannot return “AWUS036AXML”, because the input does not contain that fact.',
       starter='def identify(line):\n    return "AWUS036AXML"',
       check='''
       assert identify("Bus 002 Device 003: ID 0e8d:7961 MediaTek Inc. Wireless_Device") == "MT7921 family"
       assert identify("Bus 001 Device 004: ID 0E8D:7961 x") == "MT7921 family", "Hex digits may be upper case"
       assert identify("Bus 001 Device 002: ID 0bda:8812 Realtek") == "unknown"
       assert identify("no device") is None
       '''),
    EX('rfdev-alfa-ex-claims', 'Three answers instead of two', 'py',
       '''A report is a dictionary such as `{"kernel": "6.12.28", "modes": ["managed", "AP", "monitor"], "captured": 0}`. Write `monitor_claim(report)`. Return `"absent"` if monitor is not listed, `"proven"` if it is listed and `captured` is above zero, and `"declared"` otherwise. `captured` may be missing.''',
       '''
       def monitor_claim(report):
           if "monitor" not in report["modes"]:
               return "absent"
           return "proven" if report.get("captured", 0) > 0 else "declared"
       ''',
       hints=['`report.get("captured", 0)` gives 0 when the key is missing.'],
       why='“Declared” is the honest state between yes and no. Keep the kernel version beside it, because the answer belongs to that kernel.',
       starter='def monitor_claim(report):\n    return "monitor" in report["modes"]',
       check='''
       assert monitor_claim({"modes": []}) == "absent"
       assert monitor_claim({"modes": ["managed", "monitor"]}) == "declared"
       assert monitor_claim({"modes": ["monitor"], "captured": 0}) == "declared"
       assert monitor_claim({"modes": ["monitor"], "captured": 12}) == "proven"
       '''),
    EX('rfdev-alfa-ex-kernels', 'Four kernels, one adapter', 'think',
       '''Use the four reports in `adapter_reports.json`. Which kernels offer AP mode? Which offer monitor mode? Why does 5.15 show the USB device and no modes at all?''',
       '''AP: 6.12.28 and 6.18.0. Monitor: 5.18.0, 6.12.28 and 6.18.0.
On 5.15 the USB layer sees the device, so lsusb works, but the mt7921u driver only entered Linux in 5.18. Nothing claims the device, no firmware is loaded and there is no wireless interface for iw to describe.''',
       hints=['The USB list and the Wi-Fi list are produced by different layers.'],
       why='The first layer that fails explains all the layers above it.'),
    EX('rfdev-alfa-ex-rate', 'Check a speed claim', 'py',
       '''Write `he_rate(width, bits, coding, streams, guard=0.8)`, the 802.11ax link rate in Mb/s, rounded to one decimal. Use 234, 468, 980 and 1960 data subcarriers for 20, 40, 80 and 160 MHz, and a 12.8 µs symbol. Raise `ValueError` for any other width.''',
       '''
       def he_rate(width, bits, coding, streams, guard=0.8):
           tones = {20: 234, 40: 468, 80: 980, 160: 1960}
           if width not in tones:
               raise ValueError("unknown channel width")
           return round(tones[width] * bits * coding * streams / (12.8 + guard), 1)
       ''',
       hints=['Bits divided by microseconds is already megabits per second.', 'A dictionary lookup with a membership test covers the bad width.'],
       why='If a claimed speed is higher than this function allows, the claim has added something up that you cannot use at once.',
       starter='def he_rate(width, bits, coding, streams, guard=0.8):\n    return 3000.0',
       check='''
       assert he_rate(80, 10, 5/6, 2) == 1201.0
       assert he_rate(20, 1, 1/2, 1) == 8.6
       assert he_rate(40, 10, 5/6, 2) == 573.5
       assert he_rate(20, 10, 5/6, 1, 3.2) == 121.9
       try:
           he_rate(30, 1, 1, 1)
       except ValueError:
           pass
       else:
           raise AssertionError("Reject 30 MHz")
       '''),
    EX('rfdev-alfa-ex-descriptor', 'Parse a device descriptor', 'py',
       '''Write `usb_id(raw)` for the bytes of a USB device descriptor. Check that there are at least 18 bytes, that the first byte is 18 and the second is 1; otherwise raise `ValueError`. Return the ID as `"vvvv:pppp"` in lower-case hex. The vendor is at offset 8 and the product at offset 10, both little-endian.''',
       '''
       def usb_id(raw):
           if len(raw) < 18 or raw[0] != 18 or raw[1] != 1:
               raise ValueError("not a device descriptor")
           vendor = int.from_bytes(raw[8:10], "little")
           product = int.from_bytes(raw[10:12], "little")
           return f"{vendor:04x}:{product:04x}"
       ''',
       hints=['`int.from_bytes(raw[8:10], "little")` reads two bytes with the low one first.', 'The format `:04x` keeps leading zeros.'],
       why='The device wrote these bytes about itself. Any device can claim any ID, which is one of the ideas behind [malicious USB devices](#hack-physical/usb).',
       starter='def usb_id(raw):\n    return raw[8:12].hex()',
       check='''
       assert usb_id(bytes.fromhex("12011003ef0201098d0e61790001010203" "01")) == "0e8d:7961"
       assert usb_id(bytes.fromhex("120100020000004000da0b38280001010203" "01")[:8] + bytes.fromhex("da0b3828000101020301")) == "0bda:2838"
       for _bad in (b"", bytes(18), bytes.fromhex("1202") + bytes(16)):
           try:
               usb_id(_bad)
           except ValueError:
               continue
           raise AssertionError("Reject " + repr(_bad))
       '''),
    EX('rfdev-alfa-ex-freq', 'Channel to frequency, three bands', 'py',
       '''Write `wifi_mhz(band, channel)` for bands `2`, `5` and `6`. Remember that channel 14 at 2.4 GHz is 2484 MHz. Raise `ValueError` for another band or for a channel below 1.''',
       '''
       def wifi_mhz(band, channel):
           start = {2: 2407, 5: 5000, 6: 5950}
           if band not in start or channel < 1:
               raise ValueError("unknown band or channel")
           if band == 2 and channel == 14:
               return 2484
           return start[band] + 5 * channel
       ''',
       hints=['Each step is 5 MHz in all three bands; only the starting point differs.'],
       why='“Channel 1” is ambiguous. A report should give the frequency, or at least the band.',
       starter='def wifi_mhz(band, channel):\n    return 2407 + 5 * channel',
       check='''
       assert [wifi_mhz(2, c) for c in (1, 6, 13, 14)] == [2412, 2437, 2472, 2484]
       assert wifi_mhz(5, 36) == 5180 and wifi_mhz(6, 1) == 5955
       for _b, _c in ((3, 1), (2, 0)):
           try:
               wifi_mhz(_b, _c)
           except ValueError:
               continue
           raise AssertionError("Reject band %s channel %s" % (_b, _c))
       '''),

    CHECK('rfdev-alfa-checkpoint', 'Know your adapter',
          Q('Why does `0e8d:7961` not prove the adapter is an AWUS036AXML?', [('The ID changes with the kernel', False), ('Several MT7921 products share the ID', True), ('Linux makes the ID up', False)], 'It is MediaTek’s standard ID for the chip family.'),
          Q('`iw list` shows monitor mode. What have you proved?', [('That frames can be captured', False), ('That injection works', False), ('That the driver offers the mode on this kernel', True)], 'A declaration still needs a test.'),
          Q('Two firmware files exist for this chip. What is the usual sign that they are missing?', [('The USB device is listed but no Wi-Fi interface appears', True), ('The LED turns red', False), ('Every channel is noisy', False)], 'USB enumeration happens before the driver loads firmware.'),
          Q('Why is “3000 Mbps” not a speed you can reach?', [('It adds up bands that a client cannot use at the same time', True), ('USB is limited to 100 Mb/s', False), ('Linux drivers are slow', False)], 'The best single link of this adapter is 1201 Mb/s before overhead.'),
          Q('Your capture has every beacon of an access point and almost none of its data. The best explanation?', [('Nobody uses the network', False), ('Data is sent at faster rates that need a stronger signal than you receive', True), ('The data is encrypted, so it cannot be captured', False)], 'Encrypted frames can still be captured. Fast frames need SNR.'),
          Q('The adapter disappears for a second whenever it transmits hard. What do you try first?', [('Another country setting', False), ('A port or powered hub that can supply enough current', True), ('A longer antenna', False)], 'Alfa gives a 2.7 W maximum. A USB 2.0 port needs to supply only 2.5 W.'),
          Q('A channel is marked no-IR. What may you do on it?', [('Nothing at all', False), ('Listen, but not transmit first', True), ('Transmit at half power', False)], 'No initiating radiation: wait until an access point has been heard.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now say which chip you have, how fast it can really go, where it may listen and which modes it declares. Two boxes in the diagram are still closed: the firmware inside the chip and the driver that feeds it. Next: [Firmware, Drivers and the Kernel](#rfdev-stack) opens both.'''),
]

CHAPTER = chapter('rfdev-alfa', 'Know Your Wi-Fi Adapter: Alfa AWUS036AXML',
                  'Take a Wi-Fi 6E adapter apart: radio, link rates, channels, USB identity and declared modes, and tell a claim from a proven capability',
                  'rf-physics', 120,
                  ['Trace a frame through the adapter and name the places where it can be lost', 'Work out an 802.11ax link rate and test a marketing number', 'Identify a Wi-Fi chip family from its USB ID, and say what the ID does not prove', 'Follow the layers from USB to iw and find the one that is broken', 'Read interface modes and the regulatory domain', 'Label a hardware claim by the evidence behind it'],
                  blocks, [('VID:PID', 'the USB vendor and product numbers a device reports'), ('regulatory domain', 'the kernel’s table of channels and power allowed in a country'), ('no-IR', 'a channel flag: listen, but do not transmit until an access point has been heard'),
                           ('nl80211', 'the Linux interface that iw and other tools use to talk to Wi-Fi drivers'), ('mac80211', 'the Linux code that handles 802.11 frames for many Wi-Fi drivers'), ('firmware blob', 'a program file the driver loads into a chip when it starts'), ('OFDM', 'sending many slow streams side by side on narrow subcarriers'), ('MCS', 'modulation and coding scheme: a number that fixes bits per subcarrier and error correction'), ('spatial stream', 'one of several independent signals sent at once from different antennas'), ('resource unit', 'a group of subcarriers given to one station in Wi-Fi 6'),
                           ('primary channel', 'the 20 MHz piece of a wide channel that carries beacons'), ('DFS', 'dynamic frequency selection: leaving a 5 GHz channel when radar is heard'), ('enumeration (USB)', 'the questions a computer asks a new USB device'), ('endpoint (USB)', 'a one-way data pipe in a USB device'), ('composite device', 'one USB device with several interfaces, each with its own driver')],
                  part='rf', file='92a-rfdev-alfa.gm', level='intermediate',
                  needs=['rf-physics', 'wifi', 'formats'],
                  summary=[
                      'An empty capture can mean a silent network, the wrong channel, or a kernel that cannot capture. You can only tell those apart if you know the adapter.',
                      'The USB ID names the chip family, not the product on the label. A line in lsusb proves little, because every computer can interview every USB device.',
                      'The best single link of this adapter is 1201 Mb/s. The 3000 Mbps on the box adds bands that a client cannot use at once.',
                      'The kernel declares modes and a regulatory domain. A listed mode is a claim. Country rules decide which channels you may use.',
                      'Evidence labels say how sure a hardware claim is. A declaration still needs your own test.',
                  ])
