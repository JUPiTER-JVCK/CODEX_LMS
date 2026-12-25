from rf import *

# Part "RF & Wireless Instruments", chapter 8 of 10. Fixture: nrf_boards.json. Captures: ble-pairing and zigbee-join (labs/wireless).
# test/wireless.py runs every `$ command` transcript in this file with a real tshark.
BO = data('nrf_boards.json')['boards']

blocks = [
    P('''[LoRa and LoRaWAN](#lora) followed a sensor from its join to an encrypted reading. The Bluetooth and 802.15.4 captures in the wireless chapters came ready-made. The first two instruments, a [Wi-Fi adapter](#rfdev-alfa) and a [software-defined radio](#sdr-basics), receive whatever their driver or decoder allows. A small USB dongle with an **nRF52840** chip is different: it becomes whatever program you load. It can be a Bluetooth Low Energy sniffer in the morning and an 802.15.4 sniffer in the afternoon, never both at once.
    That makes it the best of the three for learning what firmware *is*. You will look at the chip, see how the processor finds its first instruction, read an image file byte by byte, follow an update across USB, and then use the result as a sniffer.
    This chapter uses the Raytac **MDBT50Q-CX-40**. It is a relative of Nordic’s own dongle, and close enough to run its firmware. It is also different enough to make people think that a perfectly good flash has failed.'''),
    permission('**In this chapter:** sniffing your own peripherals and your own mesh network. Firmware that advertises or connects **transmits**, so use it with your own devices only.'),
    no_hardware('It uses the captures from [Bluetooth and Bluetooth Low Energy](#ble) and [Zigbee, Thread and Matter](#lowpower).'),

    H2('Same chip, different board', 'board'),
    P('Evidence labels such as [DS] and [CR] are explained in [Radio from the Ground Up](#rf-physics).'),
    ASCII('''
      antenna ──▶ ⟪b:one 2.4 GHz radio⟫ ──▶ ⟪g:your firmware⟫ ──▶ USB ──▶ ⟪b:extcap⟫ ──▶ Wireshark
                                             ▲
                                             │ loaded by
                                    ⟪y:DFU bootloader⟫  ⟪d:hold SW1 while plugging in⟫
    '''),
    P('''The drawing names two things this chapter unpacks. **DFU** is a device firmware update: a way to put a new program on the dongle. An **extcap** is an external capture program that adds an interface to Wireshark. Both come back later, with the bootloader and with the sniffer.'''),
    P('''Two names are easily confused. A **SoC** (system on a chip) is the nRF52840 itself. A **board** is the chip plus an antenna, a button and lights, wired to particular pins. Firmware is built for a board: it switches *pins*, and has no idea which lights are fitted.'''),
    P('''**Zephyr** is an operating system for small devices. A build names a Zephyr target, so that the program uses the pins of that board.'''),
    TABLE(['', 'Raytac MDBT50Q-CX-40', 'Nordic PCA10059'], [
        ['Chip', 'nRF52840', 'nRF52840'],
        ['Button', '`P1.06`', '`P1.06`'],
        ['Lights', '`P0.08` blue', '`P0.06` green, `P0.08` red, `P1.09` green, `P0.12` blue'],
        ['Bootloader', 'Open USB DFU', 'Open USB DFU'],
        ['Zephyr target', '`raytac_mdbt50q_cx_40_dongle/nrf52840`', '`nrf52840dongle/nrf52840`'],
    ], 'From the Zephyr board pages [DS]'),
    WIDGET('rfpins', boards=BO),
    P('''Load firmware for the Nordic board on the Raytac dongle, and one light of four appears, in the wrong colour. The flash worked. The test is not the light but the name the device reports on USB.'''),
    CALLOUT('gotcha', 'Documentation can be copied too', 'The Zephyr page for the Raytac dongle describes a fading **red** light in the bootloader. The same page lists only a **blue** one. The sentence was probably inherited from the Nordic page. When two statements on one page disagree, look at the board. Zephyr also marks this board as not actively maintained.'),

    H2('Inside the nRF52840', 'soc'),
    P('''One small chip holds a whole computer and a radio. Every block below is described in Nordic’s public product specification [DS]. That openness is rare. For the Wi-Fi adapter’s chip there is no such document. The pins labelled **GPIO** are general-purpose input and output pins: the program can set them high or low, or read them.'''),
    ASCII('''
      ┌────────────────────────── ⟪b:nRF52840⟫ ──────────────────────────────┐
      │                                                                  │
      │  ⟪b:processor⟫             ⟪y:flash 1 MB⟫           ⟪g:RAM 256 KB⟫           │
      │  Cortex-M4F, 64 MHz    your program,        variables, packets,  │
      │                        kept without power   empty at power-on    │
      │                                                                  │
      │  ⟪d:one shared bus; the radio writes packets to RAM by itself⟫       │
      │                                                                  │
      │  ⟪m:radio 2.4 GHz⟫   ⟪b:AES engine⟫   ⟪b:USB⟫   ⟪b:timers⟫   ⟪b:pins (GPIO)⟫         │
      │                                                                  │
      └────────┬───────────────────────────┬──────────────────┬──────────┘
               │                           │                  │
           ⟪y:antenna⟫                     USB plug         SW1, lights
    '''),
    TABLE(['Part', 'Figure', 'Why you care'], [
        ['Processor', 'Arm Cortex-M4F at 64 MHz [DS]', '64 instructions fit in one microsecond: enough to react between two packets'],
        ['Flash', '1 MB [DS]', 'the program and the bootloader; survives power-off'],
        ['RAM', '256 KB [DS]', 'holds packets until USB takes them away'],
        ['Radio', '−95 dBm at 1 Mb/s, −103 dBm at 125 kb/s, up to +8 dBm transmit [DS]', 'one receiver, on one frequency at a time'],
        ['USB', '2.0 Full Speed, 12 Mb/s [DS]', 'far faster than the radio, so USB is not the bottleneck'],
        ['Protection', 'a lock on the debug port', 'stops reading the program out through the debug pins, in chips where it has been switched on'],
    ], 'What is on the chip'),
    H3('The radio is a machine with states', 'radio'),
    P('''Software does not handle single bits here. The program writes settings into **registers**, named memory cells that control a hardware block, gives the radio the address of a buffer in RAM, and starts it. The hardware finds the **preamble**, the known start of a packet, checks the address, undoes the [whitening](#sdr-signals/whitening), stores the bytes and calculates the CRC, the remainder check that [RF Decoding and Spectrum Measurements](#sdr-decode) explained. Then it interrupts the processor: *a packet is ready*.'''),
    ASCII('''
                    ⟪b:start receiver⟫            ⟪d:ready⟫             ⟪b:start⟫
      ⟪y:DISABLED⟫ ──────────────────▶ ⟪y:RAMP-UP⟫ ──────▶ ⟪y:RX IDLE⟫ ──────▶ ⟪g:RECEIVING⟫
          ▲                         ⟪d:40 to 140 µs⟫         ▲                │
          │                                              │  ⟪d:packet done⟫   │
          │                                              └────────────────┘
          └───────────────── ⟪b:stop, or change of frequency⟫ ──────────────────
    '''),
    P('''The ramp-up time explains a limit that no firmware can remove. To hear another channel, the radio must stop, retune and start again. During that time it is deaf. **One radio is one ear.**
    These are the settings that turn the general machine into a Bluetooth or a Zigbee receiver:'''),
    RUN('''
    def ble_mhz(channel):
        if channel in (37, 38, 39):
            return {37: 2402, 38: 2426, 39: 2480}[channel]
        return 2404 + 2 * channel if channel <= 10 else 2428 + 2 * (channel - 11)

    def registers(kind, channel):
        if kind == "BLE advertising":
            return {"FREQUENCY": ble_mhz(channel) - 2400, "MODE": "BLE 1 Mb/s", "address": "0x8E89BED6",
                    "CRC": "24 bits, poly 0x00065B, start 0x555555", "whitening": f"on, start value {channel}"}
        return {"FREQUENCY": 5 + 5 * (channel - 11), "MODE": "802.15.4, 250 kb/s", "address": "start-of-frame byte 0xA7",
                "CRC": "16 bits, ITU polynomial, start 0", "whitening": "off"}

    for kind, channel in (("BLE advertising", 37), ("802.15.4", 15)):
        print(kind, "channel", channel)
        for name, value in registers(kind, channel).items():
            print(f"   {name:10} {value}")
    '''),
    P('''Look at the frequencies: 2402 MHz is written as 2, and 2425 MHz as 25. Everything that makes the dongle a “BLE sniffer” or a “Zigbee sniffer” starts with a handful of numbers like these. The hardware is indifferent.'''),

    H2('The flash map: where the program lives', 'flash'),
    P('''Flash memory is one long row of bytes with addresses, and different programs own different parts of it. This is the map that Zephyr uses for dongles with the factory bootloader [DS]:'''),
    ASCII('''
      ⟪d:address⟫
      0x00000 ┌──────────────────────────────────┐
              │ ⟪r:MBR⟫  the very first code, 4 KB   │
      0x01000 ├──────────────────────────────────┤
              │                                  │
              │ ⟪g:your application⟫                 │
              │ sniffer, blinky, Zephyr program  │
              │                                  │
      0xDC000 ├──────────────────────────────────┤
              │ ⟪b:storage⟫  settings, 16 KB         │
      0xE0000 ├──────────────────────────────────┤
              │ ⟪r:factory bootloader⟫, 120 KB       │
      0xFE000 ├──────────────────────────────────┤
              │ ⟪r:bootloader’s own notes⟫, 8 KB     │
      0x100000└──────────────────────────────────┘
    '''),
    P('''**MBR** stands for master boot record. It is tiny, it never changes, and its main job is to pass control on. Your program must start at `0x1000`, not at zero, and it must end before the bootloader. Build for the wrong map and the program is linked for addresses where it does not lie: every jump goes to the wrong place. This is what the board target in the build command settles for you.'''),
    H3('The first eight bytes', 'vectors'),
    P('''How does a processor know where to begin? A Cortex-M reads two 32-bit numbers from the start of the program. The first is the **initial stack pointer**, an address in RAM. The second is the address of the first instruction, the **reset vector**. That address is stored with its lowest bit set, because the processor starts in **Thumb mode**, the compact instruction set of a Cortex-M. You can check any image for this chip with four simple questions:'''),
    RUN('''
    import struct

    def look(name, image, start):
        stack, reset = struct.unpack_from("<II", image)
        tests = {"stack in RAM": 0x20000000 < stack <= 0x20040000,
                 "entry in Thumb mode": reset & 1 == 1,                    # Cortex-M: the lowest bit must be 1
                 "entry inside the image": start <= reset < start + len(image),
                 "clear of the bootloader": start + len(image) <= 0xE0000}
        print(f"{name}: stack {stack:#x}, entry {reset:#x}")
        for test, ok in tests.items():
            print("   ", "ok " if ok else "NO ", test)

    good = struct.pack("<II", 0x20008000, 0x00001A35) + bytes(5000)
    text = b"PK\\x03\\x04 this is a zip file, not an image" + bytes(5000)
    look("app.bin", good, 0x1000)
    look("app.zip", text, 0x1000)
    '''),
    P('''Somebody who sends the `.zip` where a raw image was expected gets a stack pointer made of the letters `PK`. Such a test takes milliseconds and prevents a dead evening.'''),
    H3('Intel HEX: an image as text', 'hex'),
    P('''Images for microcontrollers often come as `.hex`, a text format from the 1970s that is still in daily use. Unlike a raw `.bin`, it carries the **addresses** with it. Each line is one record:'''),
    ANAT('One line of an Intel HEX file', [(':', 'start of a record'), ('08', '8 data bytes'), ('1000', 'address, the low 16 bits'), ('00', 'type 0: data'), ('00800020351A0000', 'the data: stack pointer and reset vector, low byte first'), ('F9', 'checksum: makes the sum of all bytes zero')]),
    RUN('''
    def record(line):
        if line[:1] != ":":
            raise ValueError("no colon")
        raw = bytes.fromhex(line[1:])
        if len(raw) != raw[0] + 5 or sum(raw) & 0xFF:
            raise ValueError("wrong length or checksum")
        return raw[3], int.from_bytes(raw[1:3], "big"), raw[4:-1]

    FILE = [":020000040000FA", ":0810000000800020351A0000F9", ":020000040001F9", ":04000000DEADBEEFC4", ":00000001FF"]

    base = 0
    for line in FILE:
        kind, offset, data = record(line)
        if kind == 4:
            base = int.from_bytes(data, "big") << 16          # the upper half of the following addresses
        elif kind == 0:
            print(f"{base + offset:#08x}  {data.hex(' ')}")
        elif kind == 1:
            print("end of file")
    '''),
    P('''The records of type 4 extend the address, because four hex digits reach only 64 KB. The checksum is a simple sum. It finds a damaged line and nothing else, as you know from [the table of check values](#sdr-signals/checksum).'''),
    P('''So a `.hex` file can be inspected before it goes anywhere near a device: which addresses does it touch? If it contains data at `0xE0000`, it wants to replace your bootloader, and you should know why before you allow that.'''),

    H2('The boot process: from power to your program', 'boot'),
    ASCII('''
      ⟪y:power⟫ ──▶ ⟪r:MBR⟫ ──▶ ⟪r:bootloader⟫ ──▶ ⟪b:SW1 held?⟫ ── yes ──▶ wait for an update on USB
                                         │
                                         no
                                         ▼
                                   ⟪b:valid application?⟫ ── no ──▶ wait for an update on USB
                                         │
                                         yes
                                         ▼
                                   jump to ⟪g:0x1000⟫ ──▶ your program ──▶ a ⟪g:new USB name⟫
    '''),
    P('''The bootloader always runs first, for a moment. This has a comforting consequence: **a bad application cannot lock you out**. Whatever nonsense you flash into the green area, the button brings the bootloader back. Only overwriting the red areas is serious. Then you need a **debug probe**, a small adapter that talks to the chip through its debug pins, on the small pads of the board.
    It also explains why the dongle seems to be two different USB devices. The bootloader has its own USB identity (`1915:521f` in Nordic’s tools [DS]) and your program has another. The computer sees one device leave and a different one arrive.'''),

    H2('Firmware updates (DFU): put a program on it', 'dfu'),
    P('''**DFU** means device firmware update. Hold **SW1** while you plug the dongle in, and the small factory bootloader runs instead of your program. It accepts a package over USB. Keep these three stages apart:'''),
    OL('**Get** a firmware image, or build one for the correct board.', '**Package** it: the image, a hardware version and a description the bootloader can check.', '**Send** it over USB while the bootloader is running. Then replug **without** the button.'),
    P('''`west build` builds a Zephyr program for one exact board. `nrfutil pkg generate` packs the image for the Open USB DFU bootloader. `nrfutil dfu usb-serial` sends that package while the bootloader is running. The cards are in the [command reference](#rfdev-nrf/ref-dfu).'''),

    H3('What the bootloader checks', 'package'),
    P('''Open the package that `nrfutil` made, and you find a normal zip file with three parts: the image, a short description called the **init packet**, and a list of contents. The init packet is what the bootloader reads first:'''),
    TABLE(['Field', 'Question it answers', 'If it does not fit'], [
        ['Hardware version, 52', 'is this for my chip family?', 'refused'],
        ['Firmware version', 'is this older than what I have?', 'refused by bootloaders that prevent downgrades'],
        ['Required SoftDevice', 'is the radio library here that the program needs?', 'refused; `0x00` means none is needed'],
        ['Sizes', 'is there room?', 'refused'],
        ['SHA-256', 'did the image arrive intact?', 'refused after the transfer'],
        ['Signature (ECDSA P-256)', 'who made it?', 'refused, **if** this bootloader demands a signature'],
    ], 'The contents of an init packet, from the source of Nordic’s tool'),
    P('''Now look at the last row and at the command that you used to make the package. There was no key anywhere. The factory bootloader of these dongles is an *open* one: it accepts your package without a signature. For a development board that is right. **For a product it would be a serious finding**, because anybody who can press a button could install a program of their own. A product should carry a public key in its bootloader and accept only images signed with the matching private key. Then the hash protects against accidents and the [signature](#crypto-signatures) against people.'''),
    TABLE(['Question for any device that can be updated', 'Good answer'], [
        ['Is the image signed, and is the signature checked *before* it is started?', 'yes, with a key kept away from the build computer'],
        ['Can an old version with a known hole be installed again?', 'no: a version counter prevents it'],
        ['What happens if the power fails in the middle?', 'the old version still starts'],
        ['Is the debug port locked in the finished product?', 'yes'],
        ['Is the same secret in every device?', 'no: each device has its own'],
    ], 'Five questions for firmware updates'),
    P('''The third row has a neat solution, which Zephyr’s own bootloader, **MCUboot**, uses. Flash is divided into two *slots*. The running program stays in one, the new one is written into the other, and only when it is complete and verified do the two change roles. If the new program does not confirm that it is healthy, the next start brings the old one back.'''),
    H3('The conversation on the wire', 'slip'),
    P('''The transfer itself is a small protocol over a USB serial port, and you can follow it like any other. A serial port is a stream without packets, so the first problem is: where does a message end? **SLIP** answers with one special byte, `C0`, at the end of each message. If the data contains `C0` itself, it is replaced by two other bytes. This is called **byte stuffing**:'''),
    RUN('''
    def slip(data):
        return data.replace(b"\\xDB", b"\\xDB\\xDD").replace(b"\\xC0", b"\\xDB\\xDC") + b"\\xC0"

    def unslip(stream):
        for packet in stream.split(b"\\xC0")[:-1]:
            yield packet.replace(b"\\xDB\\xDC", b"\\xC0").replace(b"\\xDB\\xDD", b"\\xDB")

    NAMES = {1: "create object", 2: "set receipt interval", 3: "checksum so far?", 4: "execute", 6: "select object"}
    commands = [bytes([6, 1]), bytes([1, 1]) + (141).to_bytes(4, "little"), bytes([3]), bytes([4]),
                bytes([1, 2]) + (0xC0DB).to_bytes(4, "little")]
    wire = b"".join(slip(c) for c in commands)
    print(wire.hex(" "))
    for packet in unslip(wire):
        size = int.from_bytes(packet[2:6], "little") if packet[0] == 1 else ""
        print(NAMES[packet[0]], size)
    '''),
    P('''The dialogue goes: select, create an object of this size, send the bytes, “what is your CRC so far?”, and if both agree, execute. First comes the init packet and then the image in pieces. Because the device can report how far it got, a broken transfer continues where it stopped. The order of the two `replace` calls matters, by the way. Swap them in `slip`, and the escape byte itself is escaped twice.'''),
    H3('What the build system decides', 'zephyr'),
    P('''`west build` does more than compile. Two descriptions are merged with your source, and most problems with Zephyr are in one of them. The **devicetree** describes the *hardware*. The **Kconfig** options choose which *software* goes in:'''),
    TEXT('''
    /* devicetree, shortened: what this board has */
    leds {
        led0_blue: led_0 {
            gpios = <&gpio0 8 GPIO_ACTIVE_LOW>;      /* pin P0.08, lit when the pin is LOW */
        };
    };

    # prj.conf: what this program wants
    CONFIG_GPIO=y
    CONFIG_BT=y                 # the Bluetooth stack: the program can now transmit
    CONFIG_BT_OBSERVER=y        # listen for advertising
    '''),
    P('''`GPIO_ACTIVE_LOW` is a classic trap. The light is connected between the supply and the pin, so it shines when the pin is at zero volts. A program that ignores this shows everything inverted. The program itself should say only “light 0, on”. It is the board description that knows what this means electrically, and this is why the same `blinky` runs on hundreds of boards.
    After the build, look at `build/zephyr/`. There lie `zephyr.hex` for flashing, `zephyr.dts` with the final devicetree, `.config` with every option that was really used, and `zephyr.map` with the address of every function. When a program behaves differently from what you expect, the last three show what was *really* built.'''),

    H2('What each firmware can do', 'roles'),
    TABLE(['Firmware', 'It can', 'It cannot'], [
        ['nRF Sniffer for Bluetooth LE [DS] [CR]', 'record advertising, and follow **one** connection as it hops', 'hear every channel at once; passively decrypt LE Secure Connections; transmit'],
        ['nRF Sniffer for 802.15.4 [DS]', 'record **one** channel that you choose', 'hop by itself; recover keys; transmit'],
        ['Your own Zephyr program', 'advertise, connect and transmit', 'be called passive'],
    ], 'One dongle, three instruments'),
    P('''Nordic lists its own dongle, not the Raytac one, for the 802.15.4 sniffer. The chip, button and USB connection match, so the same firmware is likely to run, but this course has not tested it: **[LD]**. Raytac’s own guide does use Nordic’s dongle build of the Bluetooth sniffer [DS].'''),
    P('''`nrfutil ble-sniffer` installs and sets up Nordic’s Bluetooth LE sniffer support for Wireshark. The card is in the [command reference](#rfdev-nrf/ref-sniffer).'''),

    H2('Extcap: from the air into Wireshark', 'extcap'),
    P('''The dongle is not a network interface, and Wireshark knows nothing about serial ports. Between them stands the **extcap** program. When Wireshark starts, it runs every program in its extcap folder and asks a few questions on the command line:'''),
    TEXT('''
    <extcap program> --extcap-interfaces                 which devices do you have?
    <extcap program> --extcap-interface X --extcap-dlts  what kind of packets will you deliver?
    <extcap program> --extcap-interface X --extcap-config   which settings may the user change?
    <extcap program> --extcap-interface X --capture --fifo PATH   start, and write a capture file into this pipe
    '''),
    ASCII('''
      ⟪y:radio⟫ ──▶ ⟪g:sniffer firmware⟫ ──▶ USB serial ──▶ ⟪b:extcap program⟫ ──▶ ⟪b:pipe⟫ ──▶ Wireshark
               ⟪d:packet + channel⟫                     ⟪d:unpacks, adds a⟫     ⟪d:pcap⟫
               ⟪d:+ level + time⟫                       ⟪d:header for each⟫
    '''),
    P('''Any program in any language can be an extcap, as long as it answers these questions. The idea is worth remembering for your own instruments. And it gives you a clean way to search for faults: run the program yourself in a terminal with `--extcap-interfaces`. If it lists your dongle there and not in Wireshark, the folder or the permissions are wrong. If it lists nothing, the problem is between dongle and program.'''),
    H3('Whose clock is it?', 'time'),
    P('''Each packet gets its time from the **dongle**, close to the antenna, and that is good: USB delivers packets in bundles, a millisecond or more late. But the dongle’s clock starts at zero when it is plugged in and drifts by some millionths. The extcap translates it into the computer’s time. Differences between packets are therefore exact to microseconds. The absolute time is only as good as the clock of your computer at the start. Remember this when you [compare captures from different instruments](#rf-capstone/timeline).'''),

    H2('Follow one Bluetooth connection', 'ble'),
    P('''Bluetooth LE advertises on three channels and then moves to 37 others, changing channel for every connection event. The new schedule is announced in one packet, `CONNECT_IND`, which creates the connection and carries its parameters, as [Bluetooth and Bluetooth Low Energy](#ble/connect) showed. A single radio that misses this packet has no schedule and usually loses the connection. The capture from [Bluetooth and BLE](#ble) contains it:'''),
    WCAP('ble-pairing', questions=[
        {'q': 'Which packet announces the hop schedule?', 'ok': ['4', 'packet 4'], 'hint': 'Look for CONNECT_IND.'},
        {'q': 'What is the hop increment?', 'ok': ['5'], 'hint': 'It is a field in the last byte of CONNECT_IND.'}]),
    RUN('''
    def ble_mhz(channel):
        if channel in (37, 38, 39):
            return {37: 2402, 38: 2426, 39: 2480}[channel]
        return 2404 + 2 * channel if channel <= 10 else 2428 + 2 * (channel - 11)

    hop, channel = 5, 0
    for event in range(6):
        channel = (channel + hop) % 37
        print(event, "channel", channel, ble_mhz(channel), "MHz")
    '''),
    H3('Why the sniffer loses connections', 'follow'),
    P('''Following means being on the right channel at the right microsecond, again and again. Every number needed for that is in `CONNECT_IND`. The interval gives the rhythm, and the window says when the first event begins. But the clocks of the two devices and of the sniffer differ a little. The error grows until the next packet corrects it. So a receiver must open its ear a little early, and earlier the longer the silence was:'''),
    RUN('''
    def early_us(interval_ms, missed, ppm_total):
        return (missed + 1) * interval_ms * 1000 * ppm_total / 1e6

    for missed in (0, 5, 20, 100):
        need = early_us(30, missed, 100)
        print(f"{missed:3} events missed: clocks may differ by {need:6.0f} us", "" if need < 150 else "  <- more than the usual gap between packets")
    '''),
    P('''After a hundred missed events, a wall or a passing person is enough, the sniffer has to guess. It also loses the connection if the devices change something in a packet that it missed: a new channel map, a new interval or a move to the faster 2M PHY, one of the four radio modes of [Bluetooth and Bluetooth Low Energy](#ble/ble-phy). These changes are announced once, for a certain moment in the future. Whoever misses the announcement is out. A gap in a sniffer’s capture is therefore **not** proof that the devices stopped talking.'''),

    P('''This is the older of two hopping rules (channel selection algorithm 1), with every channel in use. The newer rule looks random but is also computed from values in the connection. [Bluetooth and Bluetooth Low Energy](#ble/ble-hop) calculates both.'''),
    P('''Can a passive listener read the encrypted part? That depends on how the devices paired, so read the pairing packets. The columns are packet, input and output capability, requirements, Secure Connections and MITM protection:'''),
    TERM('''
    $ tshark -r ble-pairing.pcap -Y "btsmp.opcode == 1 || btsmp.opcode == 2" -T fields -e frame.number -e btsmp.io_capability -e btsmp.authreq -e btsmp.sc_flag -e btsmp.mitm_flag
    5	0x03	0x01	False	False
    6	0x03	0x01	False	False
    ''', sample=False),
    P('''Secure Connections is off on both sides, so this is **legacy** pairing. Capability `0x03` means no keyboard and no display, so the method is Just Works and the temporary key is zero. Somebody who recorded the complete pairing can calculate the keys, as [Bluetooth and Bluetooth Low Energy](#ble/encrypt) showed. With **LE Secure Connections**, the devices agree on a key that never crosses the air, and a recording alone is not enough.'''),

    H2('Listen on the right channel', 'channel'),
    P('''Zigbee and Thread use IEEE **802.15.4**. In the 2.4 GHz band it has sixteen channels, 11 to 26, and a network normally stays on one. Your sniffer also sits on one. If they differ, the capture is empty, and an empty capture looks exactly like a network that is switched off.'''),
    WIDGET('rfchannel'),
    P('''Find the channel in your own hub’s settings, or listen for a minute on each. Confirm the network with its **PAN ID**, the 16-bit network number, before you record more:'''),
    WCAP('zigbee-join', questions=[
        {'q': 'What is the PAN ID?', 'ok': ['0x1a2b', '1a2b'], 'hint': 'It is in the MAC header of the first packets.'}]),
    P('''Seeing Zigbee frames is not the same as reading them. The network layer is encrypted. In [Zigbee, Thread and Matter](#lowpower) you decrypted this capture with a lab key that is printed on the page. On your own network you supply your own key. The sniffer does not find it for you.'''),

    H2('Troubleshooting: before you blame the device', 'failures'),
    TABLE(['Symptom', 'Likely cause', 'Next step'], [
        ['No lights after flashing', 'firmware for a board with other lights', 'read the USB name, not the light'],
        ['No sniffer in Wireshark', 'still in bootloader mode, or the extcap is missing', 'replug without SW1; check both versions [CR]'],
        ['Advertising seen, connection lost', '`CONNECT_IND` missed, or weak signal', 'move closer and reconnect your device'],
        ['802.15.4 capture is empty', 'wrong channel', 'step through 11 to 26 near your own hub'],
        ['Frames seen, no contents', 'encryption is working', 'supply your own key, or report “encrypted”'],
    ], 'Failure modes'),
    P('''A useful report names the board, the firmware file with its hash, the extcap version, the channel, the start time and the device you were allowed to observe. Repeat the capture, compare the number of packets and note how many failed their CRC.'''),
    fixture('nrf_boards.json'),

    H2('Practice', 'practice'),
    EX('rfdev-nrf-ex-chan', 'Channel to frequency', 'py',
       '''Write `wpan_mhz(channel)` for IEEE 802.15.4 at 2.4 GHz. Channel 11 is 2405 MHz and each step adds 5 MHz. Raise `ValueError` outside 11 to 26. Print the frequencies of channels 15 and 20.''',
       '''
       def wpan_mhz(channel):
           if not 11 <= channel <= 26:
               raise ValueError("channel must be 11 to 26")
           return 2405 + 5 * (channel - 11)

       print(wpan_mhz(15), wpan_mhz(20))
       ''',
       hints=['Channel 11 adds nothing, so subtract 11 first.'],
       why='A wrong channel should stop the program. If it returned a plausible frequency, you would get an empty capture instead of an error.',
       starter='def wpan_mhz(channel):\n    return 2405 + 5 * channel',
       check='''
       assert [wpan_mhz(c) for c in (11, 15, 20, 26)] == [2405, 2425, 2450, 2480]
       for _bad in (10, 27):
           try:
               wpan_mhz(_bad)
           except ValueError:
               continue
           raise AssertionError("Reject channel " + str(_bad))
       '''),
    EX('rfdev-nrf-ex-pairing', 'What could a listener read?', 'py',
       '''Write `passive_view(sc_a, sc_b, saw_pairing)`. The first two say whether each device offered Secure Connections; it is used only when **both** did. Return `"not from a recording"` for Secure Connections, `"possible: legacy pairing recorded"` for legacy pairing that was captured, and `"pairing not seen"` for legacy pairing that was not.''',
       '''
       def passive_view(sc_a, sc_b, saw_pairing):
           if sc_a and sc_b:
               return "not from a recording"
           if saw_pairing:
               return "possible: legacy pairing recorded"
           return "pairing not seen"
       ''',
       hints=['One device without Secure Connections is enough to fall back to legacy pairing.'],
       why='The wording matters. “Not from a recording” says nothing about an active attacker, and “possible” is not “decrypted”.',
       starter='def passive_view(sc_a, sc_b, saw_pairing):\n    return "decrypted"',
       check='''
       assert passive_view(True, True, True) == "not from a recording"
       assert passive_view(True, False, True) == "possible: legacy pairing recorded"
       assert passive_view(False, False, True) == "possible: legacy pairing recorded"
       assert passive_view(False, True, False) == "pairing not seen"
       '''),
    EX('rfdev-nrf-ex-hex', 'Which addresses does this image touch?', 'py',
       '''Write `touches(text, low, high)`. `text` is an Intel HEX file. Return `True` if any data byte (record type 0) lies at an address from `low` up to but not including `high`. Type 4 records set the upper 16 bits of the address. Stop at type 1. Raise `ValueError` if the bytes of a record do not sum to zero modulo 256.''',
       '''
       def touches(text, low, high):
           base = 0
           for line in text.split():
               raw = bytes.fromhex(line[1:])
               if sum(raw) % 256:
                   raise ValueError("bad checksum")
               size, offset, kind = raw[0], raw[1] << 8 | raw[2], raw[3]
               if kind == 1:
                   break
               if kind == 4:
                   base = (raw[4] << 8 | raw[5]) << 16
               elif kind == 0:
                   start = base + offset
                   if start < high and start + size > low:
                       return True
           return False
       ''',
       hints=['Two ranges overlap if each one starts before the other one ends.', 'A record can begin before `low` and still reach into the range.'],
       why='`touches(image, 0xE0000, 0x100000)` tells you before flashing whether a file wants to replace the bootloader.',
       starter='def touches(text, low, high):\n    return False',
       check='''
       def _rec(kind, addr, data):
           _r = bytes([len(data), addr >> 8, addr & 255, kind]) + data
           return ":" + (_r + bytes([-sum(_r) % 256])).hex().upper()
       _app = "\\n".join([_rec(0, 0x1000, bytes(16)), _rec(1, 0, b"")])
       _boot = "\\n".join([_rec(4, 0, b"\\x00\\x0D"), _rec(0, 0xFFF8, bytes(16)), _rec(1, 0, b"")])
       assert not touches(_app, 0xE0000, 0x100000) and touches(_app, 0x1000, 0x1001)
       assert touches(_boot, 0xE0000, 0x100000), "The record starts at 0xDFFF8 and reaches into the bootloader"
       assert not touches(_app, 0x1010, 0x2000)
       try:
           touches(":0110000000AA", 0, 1)
       except ValueError:
           pass
       else:
           raise AssertionError("Reject a bad checksum")
       '''),
    EX('rfdev-nrf-ex-slip', 'Decode a SLIP stream', 'py',
       '''Write `packets(stream)` that returns the list of messages in a SLIP byte stream. `0xC0` ends a message, `0xDB 0xDC` stands for `0xC0`, and `0xDB 0xDD` stands for `0xDB`. Ignore empty messages and an unfinished one at the end. Raise `ValueError` if `0xDB` is followed by anything else.''',
       '''
       def packets(stream):
           out, message, escaped = [], bytearray(), False
           for byte in stream:
               if escaped:
                   if byte not in (0xDC, 0xDD):
                       raise ValueError("bad escape")
                   message.append(0xC0 if byte == 0xDC else 0xDB)
                   escaped = False
               elif byte == 0xDB:
                   escaped = True
               elif byte == 0xC0:
                   if message:
                       out.append(bytes(message))
                   message = bytearray()
               else:
                   message.append(byte)
           return out
       ''',
       hints=['Remember in a variable whether the previous byte was 0xDB.'],
       why='You will meet the same pattern, a marker plus an escape, in many serial protocols and in PPP.',
       starter='def packets(stream):\n    return stream.split(b"\\xC0")',
       check='''
       assert packets(bytes.fromhex("0601c0" "0304c0")) == [b"\\x06\\x01", b"\\x03\\x04"]
       assert packets(bytes.fromhex("01dbdc02dbdd03c0")) == [bytes.fromhex("01c002db03")]
       assert packets(bytes.fromhex("dbdbdcc0"[2:])) == [b"\\xC0"]
       assert packets(bytes.fromhex("c0c001c002")) == [b"\\x01"]
       try:
           packets(b"\\xDB\\x00\\xC0")
       except ValueError:
           pass
       else:
           raise AssertionError("Reject a bad escape")
       '''),

    CHECK('rfdev-nrf-checkpoint', 'One small radio',
          Q('Nordic firmware runs on the Raytac dongle, and most lights stay dark. Best first check?', [('Flash it again', False), ('Read the device’s USB name', True), ('Replace the dongle', False)], 'The firmware may drive pins where no light is fitted.'),
          Q('How do you make the application wait for an update?', [('Hold SW1 while plugging in', True), ('Press SW1 twice in Wireshark', False), ('It starts on every boot', False)], 'The bootloader still runs first on every boot, for a moment. Holding SW1 while plugging in is what makes it wait for an update. Without the button, the dongle then runs your program.'),
          Q('A program that you flashed crashes at once. How do you recover?', [('Hold SW1 while plugging in and send a good one: the bootloader is untouched', True), ('The dongle is lost', False), ('Wait until the battery is empty', False)], 'Only overwriting the bootloader or the MBR needs a debug probe.'),
          Q('The update package holds a SHA-256 and no signature. What is it protected against?', [('Transmission errors only', True), ('A malicious publisher', False), ('Reading by others', False)], 'Anybody can compute a hash of their own image.'),
          Q('Why can one nRF52840 not listen to all three advertising channels at once?', [('Its single radio is tuned to one frequency and needs time to change', True), ('USB is too slow', False), ('The licence forbids it', False)], 'One radio is one ear.'),
          Q('Your Zigbee capture is empty. What have you shown?', [('No network exists', False), ('Nothing was heard on that channel during that time', True), ('The network is encrypted', False)], 'Encrypted frames would still be visible as frames.'),
          Q('What can a passive recording of LE Secure Connections pairing give you?', [('The long-term key', False), ('The public exchange, not the key', True), ('The PIN of the phone', False)], 'The shared key is calculated on each device and is never sent.')),

    H2('Command reference', 'reference'),
    P('The cards of this chapter, in the order of its sections. They are for looking a command up, not for reading in one go.'),
    H3('Firmware updates', 'ref-dfu'),
    CMD('west build', 'net-rf', 'Zephyr or nRF Connect SDK', 'Build a Zephyr program for one exact board.', 'west build -b BOARD SAMPLE',
        ['Run it in a Zephyr workspace with the SDK installed. The board target decides which pins the lights and the button use.', '**Platform.** macOS, Linux and Windows.'],
        flags=[('-b BOARD', 'the board target'), ('-p', 'start from a clean build')],
        examples=[('ex', 'The first program: blink the blue light', 'west build -p -b raytac_mdbt50q_cx_40_dongle/nrf52840 zephyr/samples/basic/blinky')],
        gotchas=['A build for `nrf52840dongle` may run, but it drives lights this board does not have.', 'Leave the bootloader setting alone. A program linked over the bootloader needs a hardware programmer to repair.'],
        notes=['Blinky does not use the radio. Samples that advertise or connect transmit: use your own devices only.'], see=['nrfutil pkg generate'], tags=['nrf52840', 'zephyr', 'firmware', 'rf']),
    CMD('nrfutil pkg generate', 'net-rf', 'Nordic nRF Util', 'Pack a firmware image for the Open USB DFU bootloader.', 'nrfutil nrf5sdk-tools pkg generate --hw-version 52 --sd-req=0x00 --application FILE.hex --application-version 1 FILE.zip',
        ['`--hw-version 52` names the chip family. `--sd-req=0x00` says that no Nordic SoftDevice is needed. Install the subcommand once with `nrfutil install nrf5sdk-tools`.', '**Platform.** macOS, Linux and Windows.'],
        flags=[('--application FILE', 'the image to pack'), ('--application-version N', 'a number you choose')],
        examples=[('ex', 'Pack a Zephyr build', 'nrfutil nrf5sdk-tools pkg generate --hw-version 52 --sd-req=0x00 --application build/zephyr/zephyr.hex --application-version 1 app.zip')],
        gotchas=['Very old `nrfutil` versions use other command names. Check `nrfutil --version` before following a guide.'],
        notes=['It only writes a file.'], see=['west build', 'nrfutil dfu usb-serial'], tags=['nrf52840', 'firmware', 'dfu', 'rf']),
    CMD('nrfutil dfu usb-serial', 'net-rf', 'Nordic nRF Util', 'Send a firmware package to a dongle that is in bootloader mode.', 'nrfutil nrf5sdk-tools dfu usb-serial -pkg FILE.zip -p PORT',
        ['First hold SW1 while plugging the dongle in. Afterwards replug it without the button and check its USB name.', '**Platform.** The port is `/dev/ttyACM0` or similar on Linux, `/dev/tty.usbmodem…` on macOS and `COM3` or similar on Windows.'],
        flags=[('-pkg FILE', 'the package'), ('-p PORT', 'the serial port')],
        examples=[('danger', 'Replace the program on your own dongle', 'nrfutil nrf5sdk-tools dfu usb-serial -pkg app.zip -p /dev/ttyACM0')],
        gotchas=['This overwrites the current program. Keep a copy of the package you want to return to.', 'Two boards connected? Unplug one, so that the port cannot be the wrong one.', 'On Linux, permission denied usually means that your user is not in the group that owns the port.'],
        notes=['Your own device only, with firmware from its publisher: check the published hash.'], see=['nrfutil pkg generate', 'nrfutil ble-sniffer'], tags=['nrf52840', 'firmware', 'dfu', 'rf']),
    H3('The Bluetooth sniffer', 'ref-sniffer'),
    CMD('nrfutil ble-sniffer', 'net-rf', 'Nordic nRF Util', 'Install and set up Nordic’s Bluetooth LE sniffer support for Wireshark.', 'nrfutil install ble-sniffer',
        ['The part that connects the dongle to Wireshark is called an **extcap**. After installing, read `nrfutil ble-sniffer --help` for the setup step of your version, then restart Wireshark and refresh the interfaces.', '**Platform.** macOS, Linux and Windows. The dongle also needs the sniffer firmware.'],
        examples=[('ex', 'Install, then read the setup options', 'nrfutil install ble-sniffer\nnrfutil ble-sniffer --help')],
        gotchas=['No interface in Wireshark? The dongle may still be in bootloader mode, or the versions of firmware and extcap may differ [CR].'],
        notes=['**Authorisation.** Passive, but other people’s devices will appear. Select your own device by address and capture only that one.'], see=['nrfutil dfu usb-serial', 'tshark'], tags=['nrf52840', 'ble', 'sniffer', 'wireshark', 'rf']),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You know how a program gets into the chip, what it can ask the radio to do, and why a sniffer sometimes loses its prey. What the sniffer *delivers* you have read in [Bluetooth and Bluetooth Low Energy](#ble) and [Zigbee, Thread and Matter](#lowpower), from the chips on the air up to the door lock’s command. A tool and a capture do not make a test yet. Next: [Testing Wireless Security](#wltest) adds the plan, the permission and the report.'''),
]

CHAPTER = chapter('rfdev-nrf', 'Firmware on the nRF52840 Dongle: Flash, Boot and Sniff',
                  'See how a radio chip boots, read a firmware image, follow an update over USB, and use the dongle as a Bluetooth or 802.15.4 sniffer',
                  'lora', 125,
                  ['Tell a chip from a board, and predict which lights respond', 'Draw the flash map, and check an image before flashing it', 'Explain the build, package and update steps, and what a bootloader should verify', 'State what each sniffer firmware can and cannot do', 'Judge from pairing packets what a passive listener could read', 'Explain an empty 802.15.4 capture'],
                  blocks, [('SoC', 'system on a chip: processor, memory and radio in one component'), ('board target', 'the name that tells a build system which board’s pins to use'), ('DFU', 'device firmware update'), ('bootloader', 'a small program that starts first and can replace the main program'),
                           ('MBR (nRF52)', 'the first 4 KB of flash, which pass control to the bootloader'), ('reset vector', 'the address of the first instruction of a program'), ('Intel HEX', 'a text format for firmware images that includes addresses'), ('init packet', 'the description of an update that the bootloader checks first'), ('SLIP', 'a way to mark the end of messages on a serial line'),
                           ('devicetree', 'a description of the hardware of a board, used when a program is built'), ('Kconfig', 'the options that choose which software is built in'), ('MCUboot', 'an open bootloader with two slots and signed images'), ('extcap', 'an external capture program that adds an interface to Wireshark'), ('hop increment', 'how many channels a connection moves at each event under the first hopping rule'),
                           ('PAN ID', 'the 16-bit number of an 802.15.4 network'), ],
                  part='rf', file='92e-rfdev-nrf.gm',
                  needs=['machine', 'ble', 'lowpower'],
                  summary=[
                      'A SoC is the chip. A board is that chip with its antenna, button and lights. Firmware is built for a board, and the name the device reports on USB is the test, not the lights.',
                      'Flash is a map of addresses. The MBR, your program, storage and the factory bootloader each own a range. A Cortex-M starts from the stack pointer and the reset vector, and Thumb mode requires the lowest bit of that address to be set.',
                      'DFU puts a packaged image on the dongle while the factory bootloader is running. A hash finds a damaged transfer. A product bootloader should also check a signature, and an open bootloader that accepts any package would be a serious finding.',
                      'One radio hears one frequency at a time. A Bluetooth sniffer must catch CONNECT_IND to follow a connection. An empty 802.15.4 capture may mean the wrong channel, not that the network is switched off.',
                      'What a passive listener can read depends on how the devices paired. Legacy Just Works pairing, fully recorded, lets that listener calculate the keys. LE Secure Connections does not send the shared key on the air.',
                  ])
