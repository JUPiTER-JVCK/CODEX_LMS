from rf import *

# Part "RF & Wireless Instruments", chapter 1 of 6. Fixture: labs/rf/adapter_reports.json. Lab: rfadapter (src/ws-9-rf.js).
R = data('adapter_reports.json')['reports']
LS = R[0]['lsusb']

blocks = [
    P('''You plug in a USB Wi-Fi adapter, capture for a minute and see nothing. Is the network silent, is the adapter on the wrong channel, or can this kernel not capture at all? You can only answer if you know your instrument. This part of the book is about three of them: a Wi-Fi adapter, a software-defined radio and a small Bluetooth and 802.15.4 dongle.
    This chapter takes the Wi-Fi adapter, an **Alfa AWUS036AXML**, from the USB socket to a list of things it can and cannot be shown to do. [Wi-Fi: 802.11 and Its Security](#wifi) explains the protocol it receives.'''),
    permission(),
    no_hardware('The adapter reports below are written in the shape of real tool output.'),

    H2('How sure is each fact?', 'evidence'),
    P(EVIDENCE),
    TABLE(['Fact about the AWUS036AXML', 'Evidence'], [
        ['MediaTek MT7921AUN chip; 802.11a/b/g/n/ac/ax, two streams; Bluetooth 5.2', '[DS] Alfa product page'],
        ['20 and 40 MHz channels at 2.4 GHz; 20, 40 and 80 MHz at 5 and 6 GHz', '[DS] Alfa product page'],
        ['USB-C, two RP-SMA antenna connectors, Windows and Linux', '[DS] Alfa product page'],
        ['“3000 Mbps”', '[VM]; Alfa itself says 800 to 1200 Mbps is more usual'],
        ['USB ID `0e8d:7961`; driver `mt7921u`, in Linux since 5.18; 6.12 or later recommended', '[CR] the USB-WiFi adapter list'],
        ['6 GHz is usable', '[LD] depends on the kernel’s country rules'],
        ['Monitor capture and injection work', '[CR] [LD] depends on the kernel; see [the next chapter](#rfdev-wifimon/regression)'],
    ], 'What is known, and how'),

    H2('From the socket to a network interface', 'stack'),
    P('''Several pieces of software must cooperate before you see an interface. When something is missing, find the lowest layer that is broken and stop there.'''),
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
         '**Platform.** Linux. On macOS use `system_profiler SPUSBDataType`; inside a Linux virtual machine, pass the USB device through to the guest first.'],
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

    H2('What the kernel says it can do', 'modes'),
    P('''`iw list` prints the modes the driver offers. **Managed** joins a network, **AP** runs one, and **monitor** receives frames that are not addressed to you. The same adapter gives different answers on different kernels: the community list has monitor from 5.18 and AP from 5.19 [CR].'''),
    WIDGET('rfadapter', reports=R),
    P('''Try *It offers monitor mode* and then *It captures frames in monitor mode* on Linux 6.18. The first is supported by the output. The second is not contradicted, but nothing on the screen shows it either. Most wrong conclusions about adapters come from treating those two as the same claim.'''),
    CMD('iw list', 'net-rf', 'Linux', 'Print what each Wi-Fi radio and its driver declare: modes, bands, channels and limits.', 'iw list',
        ['Look for `Supported interface modes`, then for the bands and the channels marked `disabled` or `no IR`. Save the whole output with the kernel version from `uname -r`; it is evidence.',
         '**Platform.** Linux only. macOS has no `iw`, and Alfa lists only Windows and Linux for this adapter.'],
        examples=[('ex', 'The declared modes', 'iw list | grep -A 8 "Supported interface modes"', '\tSupported interface modes:\n\t\t * managed\n\t\t * AP\n\t\t * monitor'), ('ex', 'Keep the evidence', '{ uname -r; iw list; } > adapter-report.txt')],
        gotchas=['A listed mode is a declaration by the driver. It does not prove that frames arrive, or that injection works.'],
        notes=['Read-only. The sample output is shortened and synthetic.'], see=['iw reg get', 'iw set type monitor', 'lsusb'], tags=['wifi', 'monitor', 'alfa', 'rf']),

    H2('The country decides, not the box', 'regdomain'),
    P('''Radio rules differ by country, so the kernel keeps a **regulatory domain**: a table of allowed channels and power. A channel can be `disabled`, or marked **no-IR** (*no initiating radiation*), which means you may listen but must not transmit until you have heard an access point there. In one user’s report, an adapter that supports 6 GHz still had it disabled under country `DE` [CR].
    So “I found no 6 GHz network” has at least four explanations: the country table, the driver, the antenna’s distance from the access point, or no network. Read the table before you walk around the building. Setting a false country is not a fix: it can make your equipment transmit illegally.'''),
    CMD('iw reg get', 'net-rf', 'Linux', 'Show the regulatory domain in force: allowed frequencies, power and flags.', 'iw reg get',
        ['Each line is a frequency range, a maximum channel width, a power limit and flags. `NO-IR` permits listening only. Country `00` is the cautious worldwide default.', '**Platform.** Linux only.'],
        examples=[('ex', 'Which rules apply now?', 'iw reg get'), ('ex', 'Only the 6 GHz ranges', 'iw reg get | grep -E "59[0-9][0-9]|6[0-9]{3}|71[0-9][0-9]"')],
        gotchas=['Do not set a country you are not in to unlock channels. The limits exist because other services use those frequencies.'],
        notes=['Reading the domain changes nothing and transmits nothing.'], see=['iw list'], tags=['wifi', '6ghz', 'regulatory', 'rf']),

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
    CHECK('rfdev-alfa-checkpoint', 'Know your adapter',
          Q('Why does `0e8d:7961` not prove the adapter is an AWUS036AXML?', [('The ID changes with the kernel', False), ('Several MT7921 products share the ID', True), ('Linux makes the ID up', False)], 'It is MediaTek’s standard ID for the chip family.'),
          Q('`iw list` shows monitor mode. What have you proved?', [('That frames can be captured', False), ('That injection works', False), ('That the driver offers the mode on this kernel', True)], 'A declaration still needs a test.'),
          Q('Two firmware files exist for this chip. What is the usual sign that they are missing?', [('The USB device is listed but no Wi-Fi interface appears', True), ('The LED turns red', False), ('Every channel is noisy', False)], 'USB enumeration happens before the driver loads firmware.'),
          Q('A channel is marked no-IR. What may you do on it?', [('Nothing at all', False), ('Listen, but not transmit first', True), ('Transmit at half power', False)], 'No initiating radiation: wait until an access point has been heard.')),

    H2('Glossary and next steps'),
    P('''You can now say which chip you have, which driver and firmware run it, and which modes it declares. [Capture, Monitor Mode and Injection](#rfdev-wifimon) tests those declarations.'''),
]

CHAPTER = chapter('rfdev-alfa', 'Know Your Wi-Fi Adapter: Alfa AWUS036AXML',
                  'Identify an adapter by its USB ID, driver and firmware, read what the kernel declares, and tell a declared capability from a proven one',
                  'ipsec', 60,
                  ['Identify a Wi-Fi chip family from its USB ID, and say what the ID does not prove', 'Follow the layers from USB to iw and find the one that is broken', 'Read interface modes and the regulatory domain', 'Label a hardware claim by the evidence behind it'],
                  blocks, [('VID:PID', 'the USB vendor and product numbers a device reports'), ('regulatory domain', 'the kernel’s table of channels and power allowed in a country'), ('no-IR', 'a channel flag: listen, but do not transmit until an access point has been heard'),
                           ('nl80211', 'the Linux interface that iw and other tools use to talk to Wi-Fi drivers'), ('mac80211', 'the Linux code that handles 802.11 frames for many Wi-Fi drivers'), ('firmware blob', 'a program file the driver loads into a chip when it starts')],
                  part='rf', file='92a-rfdev-alfa.gm', level='core')
