from rf import *

# Part "RF & Wireless Instruments", chapter 3 of 10: firmware, bus, driver, kernel and user space. Lab: rfstack (src/ws-9-rf-b.js).
# The load sequence, structures and pipe names follow the Linux source (drivers/net/wireless/mediatek/mt76, net/wireless/reg.c) and pc-nrfutil.

blocks = [
    P('''[Know Your Wi-Fi Adapter](#rfdev-alfa) left two boxes in the diagram closed: the firmware inside the chip and the driver that feeds it. The adapter is plugged in, `lsusb` shows it, and there is no Wi-Fi interface. Somewhere between the plug and the network menu, something did not happen. Most advice on the internet at this point is a list of commands to try in the hope that one of them helps.
    There is a better way, because the path is a fixed sequence of eight steps, each step leaves a trace, and the first missing trace tells you where to look. This chapter walks the path from the adapter you met up to the program on your screen: firmware, driver, kernel frameworks, the messages between them, and the daemons on top. It then compares all three instruments of this part, because each of them treats firmware in a completely different way.'''),
    permission('This chapter reads and explains. Nothing in it transmits, and it never asks you to modify firmware.'),
    no_hardware('Firmware headers, kernel messages and netlink messages are built in Python on the page.'),
    P('Evidence labels such as [DS] and [CR] are explained in [Radio from the Ground Up](#rf-physics). Here **[DS]** often means the published source code of Linux or of Nordic’s tools, which is the most direct documentation there is.'),

    H2('The whole path on one page', 'path'),
    ASCII('''
      ⟪d:where⟫          ⟪d:step⟫                                             ⟪d:trace you can look for⟫

      ⟪y:hardware⟫    1  USB sees the device                              lsusb
      ⟪b:kernel⟫      2  a module matched and loaded                      lsmod, modinfo
      ⟪y:firmware⟫    3  ROM patch loaded                                 dmesg: "HW/SW Version ..."
                  4  main firmware started                            dmesg: "WM Firmware Version ..."
      ⟪b:kernel⟫      5  radio registered                                 iw list
                  6  interface exists                                 iw dev
                  7  channel allowed                                  iw reg get
      ⟪g:programs⟫    8  connected, with an address                       iw dev link, ip addr
    '''),
    P('''Read it like a staircase. If step 4 left a trace and step 5 did not, then the plug, the cable, the module and the firmware files are all fine, and you should stop suspecting them. This is the same habit as [troubleshooting a network](#troubleshoot) from the bottom layer up, applied to one computer.'''),
    WIDGET('rfstack'),
    P('''Choose a fault and look at which traces remain. Two faults that feel the same to the user (“no Wi-Fi”) look completely different on the staircase.'''),

    H2('Step 2: how Linux finds the right driver', 'modalias'),
    P('''Nobody tells Linux that `0e8d:7961` is a Wi-Fi adapter. When a USB interface appears, the kernel turns its descriptor into one line of text, a **modalias**. A **kernel module** is a part of the kernel that is loaded when it is needed. Every driver module carries a list of patterns for the devices it supports. A small program compares the line with all patterns and loads what fits.'''),
    ANAT('A modalias line for the Wi-Fi half of the adapter', [('usb:', 'the bus'), ('v0E8D', 'vendor'), ('p7961', 'product'), ('d0100', 'device release'), ('dcEFdsc02dp01', 'class, subclass and protocol of the whole device'), ('icFFiscFFipFF', '**class, subclass and protocol of this interface**'), ('in03', 'interface number')]),
    RUN('''
    from fnmatch import fnmatchcase

    patterns = {                                   # as modinfo prints them, from two modules
        "mt7921u": ["usb:v0E8Dp7961d*dc*dsc*dp*icFFiscFFipFFin*", "usb:v0846p9060d*dc*dsc*dp*icFFiscFFipFFin*"],
        "btusb":   ["usb:v*p*d*dc*dsc*dp*icE0isc01ip01in*"],
    }

    def drivers(line):
        return [m for m, list_ in patterns.items() if any(fnmatchcase(line, p) for p in list_)] or ["no driver"]

    wifi = "usb:v0E8Dp7961d0100dcEFdsc02dp01icFFiscFFipFFin03"
    bluetooth = "usb:v0E8Dp7961d0100dcEFdsc02dp01icE0isc01ip01in00"
    renamed = "usb:v1234p5678d0100dcEFdsc02dp01icFFiscFFipFFin03"

    for name, line in (("Wi-Fi half", wifi), ("Bluetooth half", bluetooth), ("same chip, new ID", renamed)):
        print(f"{name:18} -> {', '.join(drivers(line))}")
    '''),
    P('''The last case is common in real life. A maker buys the MediaTek chip and programs its own vendor number into it. The hardware is identical, the driver would work, and Linux does nothing, because no pattern matches. The driver’s source shows this history as a growing list: MediaTek’s own ID, and then entries for Comfast, Netgear and TP-Link products with the same chip [DS]. Support for “a new adapter” is often one line in that table.'''),
    CMD('modinfo', 'net-rf', 'Linux', 'Show what a kernel module supports: devices, firmware files, version and parameters.', 'modinfo [-F FIELD] MODULE',
        ['Reads the module file. It does not load anything, so you can use it on a computer that has never seen the device. `-F alias` lists the device patterns and `-F firmware` the files it may ask for.', '**Platform.** Linux. The module may be built into the kernel, in which case the output is shorter.'],
        flags=[('-F firmware', 'only the firmware file names'), ('-F alias', 'only the device patterns'), ('-k VERSION', 'look at another installed kernel')],
        examples=[('ex', 'Which firmware files will it ask for?', 'modinfo -F firmware mt7921u', 'mediatek/WIFI_MT7961_patch_mcu_1_2_hdr.bin\nmediatek/WIFI_RAM_CODE_MT7961_1.bin'),
                  ('pipe', 'Does this driver know my adapter?', 'modinfo -F alias mt7921u | grep -i v0E8Dp7961')],
        gotchas=['“Module not found” can mean that your kernel is too old, or that your distribution ships extra drivers in a separate package.', 'A newer kernel may list more files than this example.'],
        notes=['Read-only. It transmits nothing and loads nothing. The sample output is shortened.'], see=['lsusb', 'dmesg', 'ethtool -i'], tags=['kernel', 'driver', 'firmware', 'rf']),

    H2('Steps 3 to 5: loading the firmware, waking the chip', 'firmware'),
    P('''Inside the MT7921 sits a small processor with its own memory. When power arrives, it runs a tiny program that was baked into the chip at the factory, the **boot ROM**. The ROM can do little more than answer commands and accept a download. The real program, which knows how to scan, save power and choose data rates, is not in the adapter at all. It lives on **your disk**, and the driver sends it across USB *every time* you plug in.'''),
    ASCII('''
      ⟪b:mt7921u driver⟫                                             ⟪y:chip⟫
        │  reset the USB device; read the chip number              │  ⟪d:boot ROM running⟫
        │── ⟪b:power on the microcontroller⟫ ────────────────────────▶│
        │── ⟪b:"may I send the patch?"⟫ (take a semaphore) ──────────▶│
        │◀─────────────── ⟪g:yes⟫, or ⟪g:"it is already loaded"⟫ ──────────│
        │── ⟪y:WIFI_MT7961_patch_mcu_1_2_hdr.bin⟫, 4096 bytes a time ▶│
        │── ⟪b:start patch⟫, ⟪b:release semaphore⟫ ──────────────────────▶│  ⟪d:ROM bugs are now fixed⟫
        │── ⟪y:WIFI_RAM_CODE_MT7961_1.bin⟫, region by region ────────▶│
        │── ⟪b:start firmware⟫ ──────────────────────────────────────▶│  ⟪d:real program running⟫
        │◀─────────────────────────────── ⟪g:"ready"⟫ ──────────────│
        │  ask for features and the MAC address; register the radio│
    '''),
    P('''That is the sequence in the Linux source, slightly shortened [DS]. The **ROM patch** comes first because the ROM itself cannot be changed: the patch is loaded into RAM and corrects it. The **semaphore** makes sure that only one party loads the patch, and lets the chip answer that somebody already has.'''),
    CALLOUT('why', 'Why not store the program in the adapter?', 'Flash memory costs money, and updating it can go wrong and leave a dead device. A chip that forgets everything at power-off cannot be broken by a bad update: unplug it, and it is new again. The price is that the adapter needs a computer that has the files. That is why it works at once on a normal Linux desktop and may show nothing on a minimal server that never installed the firmware package.'),
    H3('Reading the two log lines', 'loglines'),
    P('''Each file prints one line when it loads. These are the lines from the lab reports:'''),
    TEXT('''
    mt7921u 2-1:1.3: HW/SW Version: 0x8a108a10, Build Time: 20260224110909a
    mt7921u 2-1:1.3: WM Firmware Version: ____010000, Build Time: 20260224110949
    '''),
    P('''The first describes the ROM patch and the second the main program. “WM” is MediaTek’s name for that processor’s role. The build time is year, month, day, hour, minute and second, and it is the best version number you have: write both into every report.
    Where does the driver get those texts? From the files. The patch keeps its details in a header at the **start**. The main firmware keeps them in a 36-byte trailer at the **end**. You can read them yourself without any hardware:'''),
    RUN('''
    import struct, zlib

    # Layout of struct mt76_connac2_fw_trailer in the Linux source: 36 bytes, packed
    LAYOUT = struct.Struct("<5B2x10s15sI")

    code = b"pretend machine code" * 50                       # not real firmware
    image = code + LAYOUT.pack(0x61, 0, 3, 2, 0, b"____010000", b"20260224110949\\0", zlib.crc32(code))

    chip, eco, regions, fmt, flag, version, built, crc = LAYOUT.unpack(image[-LAYOUT.size:])
    when = built.rstrip(b"\\0").decode()
    print("trailer size:", LAYOUT.size)
    print("regions     :", regions)
    print("version     :", version.decode())
    print("built       :", f"{when[:4]}-{when[4:6]}-{when[6:8]} {when[8:10]}:{when[10:12]}:{when[12:14]}")
    '''),
    P('''**Regions** are the reason that the file is not simply copied to one address. A firmware image is a set of pieces, each with its own place in the chip’s memory: code here, tables there. The header says where each one goes. You will see the same idea in the [nRF52840’s flash map](#rfdev-nrf/flash), and you met it before in [executable files](#formats/executables).'''),
    H3('Can you trust it?', 'trust'),
    P('''The firmware is a closed program. The source is not published, and it runs in a device that hears everything around you. Three facts help to judge the risk. It arrives through your distribution’s signed packages, not from a website. It runs on the adapter’s processor and not on your computer’s, so it sees radio traffic but cannot simply read your memory: USB devices only answer when asked. A USB device can also present itself as a keyboard, and the computer trusts what that keyboard types ([Physical access](#hack-physical)). And the computer sees the frames *after* the firmware has handled them, so a malicious or faulty firmware could hide or change what your sniffer shows you.
    That last point is a limit of the instrument, and a serious report may say so. A second receiver with a different chip is the practical control.'''),
    H3('Files that are missing or too old', 'missing'),
    TABLE(['Message or symptom', 'Meaning', 'What to do'], [
        ['`Direct firmware load … failed with error -2`', 'the file does not exist (error 2 is “no such file”)', 'install your distribution’s firmware package; check the exact name with `modinfo -F firmware`'],
        ['`Failed to get patch semaphore`', 'the chip did not grant the download', 'unplug, wait, plug in again; a warm restart may keep the chip powered'],
        ['`Failed to start WM firmware`', 'the download ran but the program did not start', 'compare file date and kernel version; try the current firmware package'],
        ['Firmware lines appear, and then `Message … timeout`', 'the program started and later stopped answering', 'a crash: note the time and what you were doing; the driver tries to reset it'],
        ['No line from the driver at all', 'step 2 failed: no module claimed the interface', 'compare the ID with `modinfo -F alias`; check the kernel version'],
    ], 'Reading the kernel log by step. The quoted texts come from the kernel’s firmware loader and the mt76 driver.'),

    H2('Commands, registers and packets: three kinds of traffic', 'traffic'),
    P('''Once the chip runs, the driver talks to it in three ways, over the USB pipes you saw in [Know Your Wi-Fi Adapter](#rfdev-alfa/endpoints):'''),
    TABLE(['Traffic', 'How', 'Example'], [
        ['**Registers**', 'small control transfers that read or write one hardware setting', 'read the chip number; turn on the microcontroller'],
        ['**Commands**', 'a message to the firmware in the command pipe, and an answer in the response pipe', '“scan these channels”, “set channel 36, 80 MHz”, “monitor mode on”'],
        ['**Packets**', 'a frame with a descriptor in front, in the data pipes', 'everything that goes to or comes from the air'],
    ], 'Driver to chip'),
    P('''The descriptor in front of each packet deserves attention. For a frame to send, it holds the instructions: which station, which key, whether an acknowledgement is expected. For a received frame it holds the observations: rate, signal at each antenna, time, and whether the checksum was right. **The driver converts that descriptor into the [Radiotap](#rfdev-wifimon/radiotap) header.** So when Wireshark shows −63 dBm, you are reading a number that was measured by the chip, packed by its firmware, translated by the driver and only then stored in the file. A wrong conversion in any of these places gives you a precise and false number.'''),
    ASCII('''
      ⟪d:on USB⟫      ┌────────────────────────┬──────────────────────────────┐
                  │ ⟪y:MediaTek descriptor⟫    │ ⟪b:802.11 frame⟫                 │
                  │ rate, rssi, time, key  │                              │
                  └───────────┬────────────┴──────────────────────────────┘
                              │ ⟪g:mt7921u translates⟫
                              ▼
      ⟪d:in the pcap⟫ ┌────────────────────────┬──────────────────────────────┐
                  │ ⟪g:Radiotap header⟫        │ ⟪b:802.11 frame⟫                 │
                  └────────────────────────┴──────────────────────────────┘
    '''),

    H2('Step 5: mac80211 and cfg80211, who does what in the kernel', 'frameworks'),
    P('''A Wi-Fi driver would be enormous if each one had to implement the whole standard. Linux divides the work among layers with clear borders:'''),
    TABLE(['Layer', 'Knows about', 'Does not know about'], [
        ['**nl80211**', 'the message format between programs and the kernel', 'radios'],
        ['**cfg80211**', 'configuration: interface types, channels, country rules, scan results', 'the contents of frames'],
        ['**mac80211**', 'the 802.11 protocol: building frames, association state, software encryption, reordering, monitor delivery', 'which chip is used'],
        ['**mt76 and mt7921u**', 'this chip family: descriptors, commands, registers', 'the policy of any program'],
        ['**firmware**', 'timing: acknowledgements, retries, choosing the rate', 'your files or your user'],
    ], 'A division of labour'),
    P('''Chips that leave most of the protocol to the host in this way are called **SoftMAC** devices. Others do nearly everything in their own firmware and show the kernel a finished network card. These are **FullMAC**, and they usually cannot offer a proper monitor mode, because the frames never reach the host in raw form. When you read that “adapter X supports monitor mode”, SoftMAC is a large part of the reason.'''),
    P('''The layers also explain [the regression in the next chapter](#rfdev-wifimon/regression). A change in *mac80211*, shared by everybody, altered how a channel is recorded. One group of drivers did not expect it. Chip, firmware and driver were all unchanged, and capture stopped working. To describe such a bug you need three version numbers: kernel, firmware and tool.'''),
    H3('What happens to one received frame', 'rxpath'),
    OL('**Chip:** antennas, demodulation, checksum. In managed mode, frames for other addresses are dropped here.',
       '**USB:** the frame and its descriptor arrive in a bulk transfer, often several together.',
       '**mt76:** splits the transfer, checks the lengths, translates the descriptor.',
       '**mac80211:** copies the frame to every monitor interface, with Radiotap in front. For the normal interface it checks duplicates, decrypts if the chip did not, puts fragments and aggregates in order, and turns the 802.11 header into an Ethernet one.',
       '**Network stack:** from here on it is an ordinary packet for [ARP, IP and TCP](#net-local).',
       '**Capture:** a program such as `tcpdump` reads its copy from a packet socket, after a [BPF filter](#capture/bpf) has run in the kernel.'),
    P('''Item 4 answers a common question: why does a capture on the normal interface show Ethernet frames, although no Ethernet exists? Because mac80211 has already translated them. **Only a monitor interface shows what was on the air.**'''),

    H2('How programs talk to the kernel: nl80211', 'nl80211'),
    P('''`iw`, NetworkManager, `wpa_supplicant` and Wireshark’s capture helper all speak the same protocol to the kernel. It is called **nl80211** and travels over a **netlink** socket, a kind of local datagram connection between a program and the kernel. You can watch it as you would watch a network protocol, because it is one:'''),
    ASCII('''
     ┌──────────────────────┬────────────────┬───────────────────────────────────────┐
     │ ⟪b:netlink header, 16⟫   │ ⟪g:generic, 4⟫     │ ⟪y:attributes⟫                            │
     │ length  type  flags  │ command        │ ┌──────┬──────┬───────────────┐       │
     │ sequence  port       │ version        │ │length│ type │ value, padded │ ...   │
     │                      │                │ └──────┴──────┴───────────────┘       │
     └──────────────────────┴────────────────┴───────────────────────────────────────┘
    '''),
    P('''The attributes are **TLVs**: type, length, value, in this case with the length first. [Structure: headers, chunks and length fields](#formats/chunks) explains that padded form. You have met the pattern in the [tags of a beacon](#wifi/join), and you will meet it again in Bluetooth advertising. The point of the format is growth. A program that does not know an attribute can skip it, because the length says how far to jump. That is how `iw` from 2020 still works on a kernel from this year.'''),
    RUN('''
    import struct

    def attribute(kind, value):
        size = 4 + len(value)
        return struct.pack("<HH", size, kind) + value + bytes(-size % 4)      # pad to a multiple of 4

    def attributes(raw):
        while raw:
            size, kind = struct.unpack_from("<HH", raw)
            if size < 4 or size > len(raw):
                raise ValueError("bad attribute length")
            yield kind, raw[4:size]
            raw = raw[size + (-size % 4):]

    IFINDEX, IFNAME, IFTYPE = 3, 4, 5                  # numbers from nl80211.h
    names = {2: "station (managed)", 3: "AP", 6: "monitor"}

    message = attribute(IFINDEX, struct.pack("<I", 7)) + attribute(IFNAME, b"wlan1\\0") + attribute(IFTYPE, struct.pack("<I", 6))
    print(message.hex(" ", 4))
    for kind, value in attributes(message):
        if kind == IFNAME: print("name ", value.rstrip(b"\\0").decode())
        if kind == IFINDEX: print("index", *struct.unpack("<I", value))
        if kind == IFTYPE: print("type ", names[struct.unpack("<I", value)[0]])
    '''),
    P('''Monitor mode, seen from here, is a small number: interface type **6**. The command `iw dev wlan1 set type monitor` sends that number and then reads the answer, which is “done” or an error code. The answer tells you that the *request* was accepted. It cannot tell you whether frames will arrive, which is the lesson of the next chapter in one sentence.'''),
    CMD('iw event', 'net-rf', 'Linux', 'Print Wi-Fi events from the kernel as they happen: scans, joins, disconnections and their reasons.', 'iw event [-t] [-f]',
        ['The kernel announces state changes to anybody who listens. Leave it running in one terminal and use Wi-Fi in another. `-t` adds the time. The reason codes of a disconnection are defined by 802.11.', '**Platform.** Linux only.'],
        flags=[('-t', 'print times'), ('-f', 'print full frames where possible')],
        examples=[('ex', 'Why does my own connection drop?', 'iw event -t'), ('ex', 'Keep the log while you reproduce a fault', 'iw event -t | tee wifi-events.txt')],
        gotchas=['It shows what the kernel concluded, not every frame on the air. For frames you need a capture.'],
        notes=['Read-only: it listens to your own kernel and transmits nothing.'], see=['iw list', 'iw dev link', 'dmesg'], tags=['wifi', 'kernel', 'events', 'rf']),
    CMD('ethtool -i', 'net-rf', 'Linux', 'Name the driver, its version, the firmware and the bus address behind a network interface.', 'ethtool -i IFACE',
        ['The quickest way to answer “which driver and firmware is this interface using right now?” The firmware text is the one that the driver read from the file.', '**Platform.** Linux. The package is called `ethtool` in most distributions.'],
        examples=[('ex', 'Identify the running firmware', 'ethtool -i wlan1', 'driver: mt7921u\nversion: 6.12.28\nfirmware-version: ____010000-20260224110949\nbus-info: 2-1:1.3')],
        gotchas=['For drivers inside the kernel, `version` is simply the kernel version.'],
        notes=['Read-only. The sample output is synthetic, in the form that the mt76 source produces.'], see=['modinfo', 'dmesg', 'lsusb'], tags=['kernel', 'driver', 'firmware', 'rf']),

    H2('Step 6: the interface exists', 'interface'),
    P('''The radio is registered, and then the network interface exists. `iw dev` shows it. The kernel applies the country rules when it registers the radio, before this interface exists.'''),

    H2('Step 7: country rules with a signature', 'regdb'),
    P('''The interface exists before this step. The lab then checks whether the channel is allowed. The country rules themselves were applied when the radio was registered.'''),
    P('''The table of permitted channels is not part of the driver. It is a file, `regulatory.db`, which the kernel loads in the same way as firmware. Beside it lies a second file, `regulatory.db.p7s`, a digital **signature**. The kernel checks it against keys that were compiled in, and refuses a table that does not match [DS: Linux source]. Changing one byte to allow yourself more power makes the whole table invalid. [Signatures](#crypto-signatures) explains how that works.'''),
    P('''Several opinions about your location are combined, and the kernel takes the **strictest** view where they overlap:'''),
    ASCII('''
      what the ⟪y:adapter⟫ was programmed with          ⟪d:┐⟫
      what the ⟪b:user⟫ or the manager asked for        ⟪d:├──▶⟫  ⟪g:the rules both allow⟫  ──▶  channel flags in "iw list"
      what a nearby ⟪g:access point⟫ announces          ⟪d:┘⟫
    '''),
    P('''So `iw reg set` can fail to have the effect you expect, and setting a wrong country may give you *fewer* channels instead of more. Some adapters carry a rule of their own which the user cannot widen. When 6 GHz stays disabled, print `iw reg get` and look for a second block that begins with `phy#`: that is the adapter’s own opinion.'''),

    H2('Step 8: connected, with an address', 'userspace'),
    P('''With the interface in place and the channel allowed, ordinary programs take over. On a desktop there are usually three programs at work, and knowing their names saves hours:'''),
    TABLE(['Program', 'Job', 'When you notice it'], [
        ['NetworkManager (or `iwd`, `connman`)', 'policy: which network, when, with which address', 'it changes your interface back while you are trying to capture'],
        ['`wpa_supplicant` (or `iwd`)', 'the security protocol of a client: SAE, four-way handshake, 802.1X', 'wrong password; WPA3 not offered'],
        ['`hostapd`', 'the same for an access point', 'you run a lab access point'],
        ['`dhcpcd`, `systemd-networkd` or built in', 'asks for an [IP address](#net-local)', 'connected, but “no internet”'],
        ['`rfkill`', 'the software and hardware “aeroplane mode” switch', 'the interface exists and refuses to come up'],
    ], 'Above the kernel'),
    P('''The four-way handshake that you followed in [Wi-Fi: 802.11 and Its Security](#wifi/wpa2) runs in `wpa_supplicant`, a normal program. It computes the keys and hands them down through nl80211 to mac80211, which gives them to the chip. After that, encryption happens in hardware. **The password itself never goes below the first arrow:**'''),
    ASCII('''
      ⟪r:password⟫ ──▶ wpa_supplicant ──▶ ⟪y:session keys⟫ ──▶ nl80211 ──▶ mac80211 ──▶ chip ──▶ ⟪g:encrypted frames⟫
                  ⟪d:PBKDF2 or SAE,⟫                                                   ⟪d:AES in hardware⟫
                  ⟪d:four-way handshake⟫
    '''),
    CALLOUT('try', 'Watch your own computer join a network', 'In one terminal run `iw event -t`. In a second run `journalctl -f -u NetworkManager -u wpa_supplicant`. Then turn your own Wi-Fi off and on. You will see the scan, the authentication, the association, the handshake and the address, in the order of the diagram, each reported by the program that owns the step.'),

    H2('USB passthrough: the adapter in a virtual machine', 'vm'),
    P('''On a Mac, the way to use this adapter is a Linux virtual machine with USB passed through [CR]. It helps to know what is passed. The host’s own drivers must let go of the device, and the virtual machine receives the raw USB conversation. The driver, firmware download and mac80211 of *the guest* then do all the work. The host sees no Wi-Fi interface at all.'''),
    ASCII('''
      ⟪d:macOS host⟫   USB controller ──▶ ⟪y:hypervisor captures the device⟫
                                              │  ⟪d:raw USB transfers⟫
      ⟪b:Linux guest⟫                     virtual USB controller ──▶ mt7921u ──▶ mac80211 ──▶ wlan1
    '''),
    UL('**The firmware package is needed in the guest**, not on the Mac.',
       '**A virtual USB 2 controller limits the speed.** Choose a USB 3 controller in the settings of the virtual machine.',
       '**The device disconnects and returns during start-up.** The driver resets it. If the passthrough rule only covers the first appearance, the adapter vanishes from the guest: tell the hypervisor to capture it automatically.',
       '**A “shared” or “bridged” network adapter is something else.** It gives the guest an Ethernet card. No monitor mode will ever appear there.'),

    H2('Three devices, three ideas of firmware', 'compare'),
    P('''Now set the other two instruments beside the adapter. The **nRF52840 dongle** is a USB Bluetooth sniffer; its own chapter comes later. The differences decide how each one fails and what you must record:'''),
    TABLE(['', 'Alfa adapter', 'RTL-SDR V3', 'nRF52840 dongle'], [
        ['Program in the device', 'loaded at every plug-in', 'none that you load: fixed logic, set up through registers', 'stored in flash; stays until you replace it'],
        ['Where the program comes from', 'your distribution', 'not applicable', '**you** choose and install it'],
        ['Driver', 'in the kernel', 'in **user space**: librtlsdr through libusb', 'none special: it appears as a USB serial port'],
        ['Typical conflict', 'the wrong kernel version', 'the kernel’s TV driver takes the device first', 'a serial port with the wrong permissions'],
        ['After a crash', 'unplug: it starts clean', 'unplug: it starts clean', 'the same program starts again'],
        ['Who can change it for good?', 'nobody, short of the chip’s own settings', 'the small settings memory (names and ID)', 'anyone who can press the button and plug it in'],
        ['Record in a report', 'kernel, both firmware dates', 'library version, serial number', 'name and hash of the firmware file'],
    ], 'What “firmware” means depends on the instrument'),
    P('''The third column explains the strange error that new SDR users meet: `usb_claim_interface error -6`. The RTL2832U was made for watching television on a computer, so the kernel has a TV driver for it, and at step 2 that driver wins. `librtlsdr` then asks for the interface and is told that it is busy. The adapter wants the kernel’s driver, and the SDR needs it out of the way.'''),
    H3('The security view', 'security'),
    P('''The last two rows of the table are also a threat model. The Alfa adapter forgets everything, so a stranger who borrows it for an hour cannot easily leave a program behind. The dongle remembers. Somebody who borrows it can flash it with something that *looks* like your sniffer. That is not a reason to fear dongles. It is a reason to flash your own before an important measurement, from a file whose hash you checked. [Firmware on the nRF52840](#rfdev-nrf/dfu) shows how, and what the factory bootloader checks and does not check.'''),

    H2('A worked diagnosis', 'case'),
    P('''A colleague writes: “The Alfa does not work on the new laptop. It is fine on the old one.” You ask for four outputs and get these:'''),
    TEXT('''
    $ uname -r
    6.12.28
    $ lsusb -d 0e8d:7961
    Bus 002 Device 003: ID 0e8d:7961 MediaTek Inc. Wireless_Device
    $ sudo dmesg | grep -i mt7921u
    mt7921u 2-1:1.3: Direct firmware load for mediatek/WIFI_MT7961_patch_mcu_1_2_hdr.bin failed with error -2
    mt7921u 2-1:1.3: probe with driver mt7921u failed with error -2
    $ iw dev
    (nothing)
    '''),
    OL('Step 1 is fine: USB sees the device.', 'Step 2 is fine: a line from `mt7921u` exists, so the module was loaded and matched. The word **probe** in the log is the driver function that checks and starts a newly found device.', '**Step 3 failed**, with the exact file name and the reason: the ROM patch does not exist.', 'Everything after it is a consequence. There is no radio, so there is no interface and `iw dev` prints nothing.'),
    P('''The cure is to install the firmware package and plug the adapter in again. Notice what the diagnosis did *not* need: another cable, another port, a driver from a website or a reinstalled system. It needed the first missing step. The transcript is synthetic, but the pattern of messages is the usual one.'''),

    H2('Practice', 'practice'),
    EX('rfdev-stack-ex-first', 'Find the first broken step', 'py',
       '''Write `first_fault(facts)`. `facts` is a dictionary with the keys `"usb"`, `"module"`, `"patch"`, `"firmware"`, `"radio"` and `"interface"`, each `True` or `False`. Return the name of the first one, in that order, that is `False` or missing, or `None` if everything is present.''',
       '''
       def first_fault(facts):
           for step in ("usb", "module", "patch", "firmware", "radio", "interface"):
               if not facts.get(step):
                   return step
           return None
       ''',
       hints=['Go through the steps in a fixed order. Do not rely on the order of the dictionary.'],
       why='Everything after the first fault is a consequence. Reporting all of them as problems sends people to repair things that are not broken.',
       starter='def first_fault(facts):\n    return [k for k, v in facts.items() if not v]',
       check='''
       _all = ("usb", "module", "patch", "firmware", "radio", "interface")
       assert first_fault({k: True for k in _all}) is None
       assert first_fault({"interface": False, "firmware": False, "usb": True, "module": True, "patch": True}) == "firmware"
       assert first_fault({}) == "usb"
       assert first_fault({"usb": True, "module": False}) == "module"
       '''),
    EX('rfdev-stack-ex-trailer', 'Read a firmware trailer', 'py',
       '''The last 36 bytes of an image hold: 5 single bytes, 2 unused bytes, a 10-byte version, a 15-byte build time and a 4-byte checksum. Write `firmware_info(image)` that returns `(version, build_time)` as text without trailing zero bytes. Raise `ValueError` if the image is shorter than the trailer.''',
       '''
       def firmware_info(image):
           if len(image) < 36:
               raise ValueError("too short for a trailer")
           tail = image[-36:]
           version = tail[7:17].rstrip(b"\\0").decode("ascii")
           built = tail[17:32].rstrip(b"\\0").decode("ascii")
           return version, built
       ''',
       hints=['Take the last 36 bytes first. Then the version starts at 5 + 2 = 7.', '`rstrip(b"\\\\0")` removes zero bytes at the end.'],
       why='You can compare two firmware files on any computer, without the adapter and without loading a driver.',
       starter='def firmware_info(image):\n    return image[-36:-26].decode("latin-1"), ""',
       check='''
       _t = bytes([0x61, 0, 3, 2, 0, 0, 0]) + b"____010000" + b"20260224110949\\0" + bytes(4)
       assert len(_t) == 36
       assert firmware_info(b"x" * 100 + _t) == ("____010000", "20260224110949")
       assert firmware_info(_t) == ("____010000", "20260224110949")
       try:
           firmware_info(b"short")
       except ValueError:
           pass
       else:
           raise AssertionError("Reject a short image")
       '''),
    EX('rfdev-stack-ex-tlv', 'Walk a list of attributes', 'py',
       '''Write `parse(raw)` for netlink attributes. Each has a 2-byte length (which includes the 4-byte header), a 2-byte type and the value, padded with zeros to a multiple of 4. Numbers are little-endian. Return a dictionary from type to value. Raise `ValueError` if a length is below 4 or runs past the end.''',
       '''
       def parse(raw):
           out, pos = {}, 0
           while pos < len(raw):
               size = int.from_bytes(raw[pos:pos + 2], "little")
               kind = int.from_bytes(raw[pos + 2:pos + 4], "little")
               if size < 4 or pos + size > len(raw):
                   raise ValueError("bad attribute")
               out[kind] = raw[pos + 4:pos + size]
               pos += (size + 3) // 4 * 4
           return out
       ''',
       hints=['Round the length up to the next multiple of 4 before you jump: `(size + 3) // 4 * 4`.', 'A length of 0 without a check gives a loop that never ends.'],
       why='The missing check on “length is at least 4” has been a real bug in many parsers. It turns one bad message into a program that hangs.',
       starter='def parse(raw):\n    return {int.from_bytes(raw[2:4], "little"): raw[4:]}',
       check='''
       _m = bytes.fromhex("0800030007000000" "0a000400776c616e31000000" "0800050006000000")
       assert parse(_m) == {3: b"\\x07\\0\\0\\0", 4: b"wlan1\\0", 5: b"\\x06\\0\\0\\0"}
       assert parse(b"") == {}
       for _bad in ("00000300", "ff00030007000000", "0300"):
           try:
               parse(bytes.fromhex(_bad))
           except ValueError:
               continue
           raise AssertionError("Reject " + _bad)
       '''),
    EX('rfdev-stack-ex-report', 'Write the version block', 'think',
       '''You will attach a Wi-Fi capture to a bug report. List the version facts that somebody needs to reproduce it, and give the command that shows each one. Explain why the driver version alone is not enough.''',
       '''Kernel: uname -r. Driver and running firmware: ethtool -i wlan1. ROM patch date: sudo dmesg | grep -i "HW/SW Version". Chip ID and port speed: lsusb -d 0e8d:7961 and lsusb -t. Country rules: iw reg get. Tools: iw --version and tshark --version. Also the exact commands and the time of the test.
The driver is part of the kernel, so its version is the kernel’s version. But the behaviour depends equally on mac80211 (same kernel), on the firmware file (a separate package that can change without a new kernel) and on the country rules (yet another file). Any of them can change the result.''',
       hints=['Which parts can be updated separately from each other?'],
       why='Each item is a separate package or setting, so each can differ between two computers that look identical.'),
    CHECK('rfdev-stack-checkpoint', 'From plug to packet',
          Q('`lsusb` shows the adapter and `dmesg` has no line from any Wi-Fi driver. Which step failed?', [('Firmware download', False), ('Matching a driver to the interface', True), ('Association with the access point', False)], 'Without a match, no driver starts, so nobody asks for firmware.'),
          Q('Why does the adapter need firmware files at every plug-in?', [('The program is kept in its RAM, which is empty after power-off', True), ('Linux deletes it for safety', False), ('The files expire', False)], 'The chip itself stores only a small boot program.'),
          Q('Who turns the chip’s measurement of signal strength into a Radiotap field?', [('Wireshark', False), ('The driver', True), ('The access point', False)], 'It translates the chip’s own descriptor.'),
          Q('What does a FullMAC design usually mean for you?', [('No proper monitor mode, because the firmware keeps the raw frames', True), ('A longer range', False), ('No encryption', False)], 'mac80211 never sees the 802.11 frames.'),
          Q('You edit one byte of `regulatory.db`. What happens?', [('You may use more power', False), ('The kernel rejects the file, because the signature no longer matches', True), ('Nothing: the file is only documentation', False)], 'The kernel checks the signature before using the table.'),
          Q('The SDR reports `usb_claim_interface error -6`. Best explanation?', [('Another driver already holds the device', True), ('The antenna is missing', False), ('The firmware is too old', False)], 'The kernel’s TV driver matched first.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now point to the layer that failed and prove it. The adapter is running, the interface exists, and it claims to support monitor mode. Next: [Capture, Monitor Mode and Injection](#rfdev-wifimon) finds out whether that is true.'''),
]

CHAPTER = chapter('rfdev-stack', 'Firmware, Drivers and the Kernel: From USB Plug to Packet',
                  'Follow a radio device through driver matching, firmware loading, mac80211, nl80211 and the programs on top, and find the first step that failed',
                  'rfdev-alfa', 85,
                  ['Name the eight steps from plug to packet, and the trace each one leaves', 'Explain how a driver is chosen and how firmware is loaded', 'Read version and build time from a firmware file', 'Say what mac80211, cfg80211, nl80211 and wpa_supplicant each do', 'Compare the firmware model of three instruments and its security consequences'],
                  blocks, [('modalias', 'a line of text that describes a device, matched against patterns in driver modules'), ('boot ROM', 'the small unchangeable program in a chip that runs first'), ('ROM patch', 'code loaded into RAM to correct the boot ROM'), ('probe', 'the driver function that checks and starts a newly found device'),
                           ('SoftMAC', 'a Wi-Fi design in which the host handles most of the 802.11 protocol'), ('FullMAC', 'a Wi-Fi design in which the device’s firmware handles the protocol'), ('cfg80211', 'the Linux layer for Wi-Fi configuration and country rules'), ('netlink', 'a message socket between programs and the Linux kernel'),
                           ('wpa_supplicant', 'the program that carries out Wi-Fi client security on many Linux systems'), ('hostapd', 'the program that runs a Wi-Fi access point on Linux'), ('regulatory.db', 'the signed table of radio rules by country that the Linux kernel loads'), ('USB passthrough', 'giving a virtual machine direct control of a USB device')],
                  part='rf', file='92a5-rfdev-stack.gm', level='advanced',
                  needs=['rfdev-alfa', 'wifi', 'formats'],
                  summary=[
                      'From the plug to a packet the path is eight steps. Each step leaves a trace. The first missing trace names the fault.',
                      'Linux matches a driver by a modalias, a line of text made from the USB descriptor. A kernel module carries the patterns it supports.',
                      'This adapter forgets its program at power-off. The driver loads two firmware files at every plug-in. The version and build time can be read from the files.',
                      'mac80211 handles 802.11 frames. cfg80211 holds configuration and country rules. nl80211 is how programs talk to those layers.',
                      'The three instruments of this part treat firmware differently. What you must record after a capture depends on which one you used.',
                  ])
