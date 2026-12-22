from rf import *

# Part "RF & Wireless Instruments", chapter 5 of 6. Fixture: nrf_boards.json. Captures: ble-pairing and zigbee-join (labs/wireless).
# test/wireless.py runs every `$ command` transcript in this file with a real tshark.
BO = data('nrf_boards.json')['boards']

blocks = [
    P('''The first two instruments receive whatever their driver or decoder allows. A small USB dongle with an **nRF52840** chip is different: it becomes whatever program you load. It can be a Bluetooth Low Energy sniffer in the morning and an 802.15.4 sniffer in the afternoon, never both at once.
    This chapter uses the Raytac **MDBT50Q-CX-40**. It is a relative of Nordic’s own dongle, and close enough to run its firmware. It is also different enough to make people think that a perfectly good flash has failed.'''),
    permission('**In this chapter:** sniffing your own peripherals and your own mesh network. Firmware that advertises or connects **transmits**, so use it with your own devices only.'),
    no_hardware('It uses the Bluetooth and Zigbee captures from the Networking part.'),

    H2('Same chip, different board', 'board'),
    P('Evidence labels such as [DS] and [CR] are explained in [Know Your Wi-Fi Adapter](#rfdev-alfa/evidence).'),
    ASCII('''
      antenna ──▶ ⟪b:one 2.4 GHz radio⟫ ──▶ ⟪g:your firmware⟫ ──▶ USB ──▶ ⟪b:extcap⟫ ──▶ Wireshark
                                             ▲
                                             │ loaded by
                                    ⟪y:DFU bootloader⟫  ⟪d:hold SW1 while plugging in⟫
    '''),
    P('''Two names are easily confused. A **SoC** (system on a chip) is the nRF52840 itself. A **board** is the chip plus an antenna, a button and lights, wired to particular pins. Firmware is built for a board: it switches *pins*, and has no idea which lights are fitted.'''),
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

    H2('Put firmware on it', 'dfu'),
    P('''**DFU** means device firmware update. Hold **SW1** while you plug the dongle in, and the small factory bootloader runs instead of your program. It accepts a package over USB. Keep these three stages apart:'''),
    OL('**Get** a firmware image, or build one for the correct board.', '**Package** it: the image, a hardware version and a description the bootloader can check.', '**Send** it over USB while the bootloader is running. Then replug **without** the button.'),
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

    H2('What each firmware can do', 'roles'),
    TABLE(['Firmware', 'It can', 'It cannot'], [
        ['nRF Sniffer for Bluetooth LE [DS] [CR]', 'record advertising, and follow **one** connection as it hops', 'hear every channel at once; passively decrypt LE Secure Connections; transmit'],
        ['nRF Sniffer for 802.15.4 [DS]', 'record **one** channel that you choose', 'hop by itself; recover keys; transmit'],
        ['Your own Zephyr program', 'advertise, connect and transmit', 'be called passive'],
    ], 'One dongle, three instruments'),
    P('''Nordic lists its own dongle, not the Raytac one, for the 802.15.4 sniffer. The chip, button and USB connection match, so the same firmware is likely to run, but this course has not tested it: **[LD]**. Raytac’s own guide does use Nordic’s dongle build of the Bluetooth sniffer [DS].'''),
    CMD('nrfutil ble-sniffer', 'net-rf', 'Nordic nRF Util', 'Install and set up Nordic’s Bluetooth LE sniffer support for Wireshark.', 'nrfutil install ble-sniffer',
        ['The part that connects the dongle to Wireshark is called an **extcap**. After installing, read `nrfutil ble-sniffer --help` for the setup step of your version, then restart Wireshark and refresh the interfaces.', '**Platform.** macOS, Linux and Windows. The dongle also needs the sniffer firmware.'],
        examples=[('ex', 'Install, then read the setup options', 'nrfutil install ble-sniffer\nnrfutil ble-sniffer --help')],
        gotchas=['No interface in Wireshark? The dongle may still be in bootloader mode, or the versions of firmware and extcap may differ [CR].'],
        notes=['**Authorisation.** Passive, but other people’s devices will appear. Select your own device by address and capture only that one.'], see=['nrfutil dfu usb-serial', 'tshark'], tags=['nrf52840', 'ble', 'sniffer', 'wireshark', 'rf']),

    H2('Follow one Bluetooth connection', 'ble'),
    P('''Bluetooth LE advertises on three channels and then moves to 37 others, changing channel for every connection event. The new schedule is announced in one packet, `CONNECT_IND`. A single radio that misses this packet has no schedule and usually loses the connection. The capture from [Bluetooth and BLE](#ble) contains it:'''),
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
    P('''This is the older of two hopping rules (channel selection algorithm 1), with every channel in use. The newer rule looks random but is also computed from values in the connection.'''),
    P('''Can a passive listener read the encrypted part? That depends on how the devices paired, so read the pairing packets. The columns are packet, input and output capability, requirements, Secure Connections and MITM protection:'''),
    TERM('''
    $ tshark -r ble-pairing.pcap -Y "btsmp.opcode == 1 || btsmp.opcode == 2" -T fields -e frame.number -e btsmp.io_capability -e btsmp.authreq -e btsmp.sc_flag -e btsmp.mitm_flag
    5	0x03	0x01	False	False
    6	0x03	0x01	False	False
    ''', sample=False),
    P('''Secure Connections is off on both sides, so this is **legacy** pairing. Capability `0x03` means no keyboard and no display, so the method is Just Works and the temporary key is zero. Somebody who recorded the complete pairing can calculate the keys. With **LE Secure Connections**, the devices agree on a key that never crosses the air, and a recording alone is not enough.'''),

    H2('Listen on the right channel', 'channel'),
    P('''Zigbee and Thread use IEEE **802.15.4**. In the 2.4 GHz band it has sixteen channels, 11 to 26, and a network normally stays on one. Your sniffer also sits on one. If they differ, the capture is empty, and an empty capture looks exactly like a network that is switched off.'''),
    WIDGET('rfchannel'),
    P('''Find the channel in your own hub’s settings, or listen for a minute on each. Confirm the network with its **PAN ID**, the 16-bit network number, before you record more:'''),
    WCAP('zigbee-join', questions=[
        {'q': 'What is the PAN ID?', 'ok': ['0x1a2b', '1a2b'], 'hint': 'It is in the MAC header of the first packets.'}]),
    P('''Seeing Zigbee frames is not the same as reading them. The network layer is encrypted. In [Zigbee, Thread and Matter](#lowpower) you decrypt this capture with a lab key that is printed on the page. On your own network you supply your own key. The sniffer does not find it for you.'''),

    H2('Before you blame the device', 'failures'),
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
    CHECK('rfdev-nrf-checkpoint', 'One small radio',
          Q('Nordic firmware runs on the Raytac dongle, and most lights stay dark. Best first check?', [('Flash it again', False), ('Read the device’s USB name', True), ('Replace the dongle', False)], 'The firmware may drive pins where no light is fitted.'),
          Q('How do you start the factory bootloader?', [('Hold SW1 while plugging in', True), ('Press SW1 twice in Wireshark', False), ('It starts on every boot', False)], 'Without the button, the dongle runs your program.'),
          Q('Your Zigbee capture is empty. What have you shown?', [('No network exists', False), ('Nothing was heard on that channel during that time', True), ('The network is encrypted', False)], 'Encrypted frames would still be visible as frames.'),
          Q('What can a passive recording of LE Secure Connections pairing give you?', [('The long-term key', False), ('The public exchange, not the key', True), ('The PIN of the phone', False)], 'The shared key is calculated on each device and is never sent.')),

    H2('Glossary and next steps'),
    P('''You now have three instruments, each with blind spots. The [capstone](#rf-capstone) puts them together, with a rule that is harder than any decoder: leave out what you cannot support.'''),
]

CHAPTER = chapter('rfdev-nrf', 'BLE and 802.15.4 with an nRF52840 Dongle',
                  'Match firmware to a board, flash it safely, follow one Bluetooth connection, and choose the right 802.15.4 channel',
                  'sdr-decode', 80,
                  ['Tell a chip from a board, and predict which lights respond', 'Explain the build, package and update steps', 'State what each sniffer firmware can and cannot do', 'Judge from pairing packets what a passive listener could read', 'Explain an empty 802.15.4 capture'],
                  blocks, [('SoC', 'system on a chip: processor, memory and radio in one component'), ('board target', 'the name that tells a build system which board’s pins to use'), ('DFU', 'device firmware update'), ('bootloader', 'a small program that starts first and can replace the main program'),
                           ('extcap', 'an external capture program that adds an interface to Wireshark'), ('CONNECT_IND', 'the Bluetooth LE packet that starts a connection and carries its hop schedule'), ('hop increment', 'how many channels a connection moves at each event under the first hopping rule'),
                           ('PAN ID', 'the 16-bit number of an 802.15.4 network'), ('LE Secure Connections', 'Bluetooth LE pairing based on an elliptic-curve key exchange')],
                  part='rf', file='92e-rfdev-nrf.gm')
