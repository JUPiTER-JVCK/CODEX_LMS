from lib import *
import base64, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shipped(rel, name):
    data = (ROOT / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


LABS = {
    'lab-hdmi-limit': ('hdmilimit', 'Which limit is the narrowest', 'Compare the cable, the television and the asked mode.'),
    'lab-hdmi-panel': ('hdmipanel', 'LCD or OLED', 'Turn a pixel black and switch the backlight.'),
    'lab-hdmi-chroma': ('hdmichroma', 'Chroma changes the rate', 'Compare 4:4:4 with 4:2:0.'),
    'lab-hdmi-rate': ('hdmirate', 'Why 4K60 needs 18 Gbit/s', 'Change the refresh and read the pixel clock.'),
    'lab-hdmi-cable': ('hdmicable', 'Read the cable name', 'Match a cable rating to a mode.'),
    'lab-hdmi-edid': ('hdmiedid', 'Decode the constructed dump', 'Read the bytes, then check the meaning.'),
    'lab-hdmi-range': ('hdmirange', 'The range is not a mode list', 'Compare 24-120 Hz with the video lists.'),
    'lab-hdmi-return': ('hdmireturn', 'Picture, control and return audio', 'Send the picture, then try CEC, ARC and eARC.'),
    'lab-hdmi-frl': ('hdmifrl', 'The FRL figure', 'Change 8 bits to 10 bits and read the simple formula.'),
    'lab-hdmi-settings': ('hdmisettings', 'Software, picture mode and the input setting', 'Read the four notes before you say why a 4K mode is missing.'),
    'lab-hdmi-dp-link': ('hdmidplink', 'Which lanes carry this picture?', 'Choose a mode and a link, and compare what is needed with what is carried.'),
}


def lab(ident):
    name, title, about = LABS[ident]
    return WIDGET(name, id=ident, title=title, about=about)


files = [
    shipped('labs/hdmi/zxq-panel-a.bin', 'zxq-panel-a.bin'),
    shipped('labs/hdmi/zxq-panel-b.bin', 'zxq-panel-b.bin'),
    shipped('labs/hdmi/edid-panel-a-check.txt', 'edid-panel-a-check.txt'),
    shipped('labs/hdmi/edid-panel-b-check.txt', 'edid-panel-b-check.txt'),
    shipped('labs/hdmi/NOTE.txt', 'NOTE.txt'),
]

blocks = [
    P("[Screens and Touch](#screens) took the panel apart. This chapter asks how the picture reaches it. A television picture crosses one HDMI (High-Definition Multimedia Interface) cable from a source, such as a computer or a games console, to the screen. The narrowest limit on that path decides the mode. Why will the television in this chapter's project not promise 4K at 120 Hz with HDR, the wider span from dark to bright? The answer is in the display description and in the timing, not in the HDR names."),
    P('A mode is one picture size and one refresh rate, such as 4K at 60 Hz. This chapter writes that as 4K60, and writes 4K at 30 Hz as 4K30 and 4K at 120 Hz as 4K120. The television describes itself to the source in a block of bytes called EDID, which lists the pictures it can show. A dump is a saved copy of those bytes.'),

    H2('What is inside a television', 'panels'),
    P('[Screens and Touch](#screens/lcd) opened up both panels. In short, in an LCD, liquid crystals pass or block the light of a backlight, and an OLED pixel makes its own light and can be switched off for black. Most televisions sold as LED are LCD sets with an LED backlight. MiniLED is a denser LED backlight. The panel is still an LCD. The panel type decides how the picture is lit. It does not decide which HDMI mode the cable can carry.'),
    lab('lab-hdmi-panel'),

    H2('The connector, and from plug to picture', 'connector'),
    P('The HDMI connector carries four differential pairs. A differential pair carries one signal as the difference between two wires. In TMDS mode, the older HDMI signalling, those pairs are three data channels and a clock. TMDS sends each 8-bit colour value as a 10-bit symbol and stops at 18 Gbit/s. In FRL (fixed rate link) mode, the newer signalling for higher rates, the clock channel carries data as well, and FRL uses four lanes. The same connector also carries the display data channel, hot plug detect, and the CEC pin. The display data channel carries EDID. Hot plug detect tells the source that a display is present. CEC (Consumer Electronics Control) lets devices send commands through the cable. CEC is optional.'),
    P('From plug to picture, the steps are short. The cable is seated. The voltage on hot plug detect rises. The source reads EDID on the display data channel and learns which modes the television lists. The source then sends a mode that the television, the cable and the source can all carry. Picture and sound travel on the data lanes. If any one of those steps fails, there is no picture, or the picture is not the one that was asked for.'),

    H2('Colour samples and HDR', 'chroma'),
    P('Chroma is the colour part of the picture. Chroma subsampling sends fewer colour samples than brightness samples. RGB sends red, green and blue for every pixel. YCbCr separates brightness from colour. 4:4:4 keeps colour samples as dense as brightness. 4:2:2 halves the horizontal colour samples. 4:2:0 halves them horizontally and vertically. CTA-861, the standard that lists the television modes, says that for YCbCr 4:2:0 the pixel rate is reduced by half, and the horizontal totals are halved as well.'),
    P('A television can list a mode as 4:2:0 when the mode with all its colour samples is too fast for it. The [timing section](#hdmi/timing) explains the totals and works out both clocks.'),
    P('10-bit colour gives 1024 steps, so a gradient can change more smoothly. HDR uses a wider span from dark to bright than ordinary television. ITU-R BT.2100 specifies two HDR methods: PQ, also called SMPTE ST 2084 in the EDID decode, and HLG (Hybrid Log-Gamma). HDR10 uses 10-bit colour and static metadata, one set of brightness values for the whole programme. HDR10+ is also 10-bit and uses dynamic metadata, which can change from scene to scene. Dolby Vision uses dynamic metadata and can use up to 12-bit colour. An HDR block in the EDID names a [transfer function](#images/transfer), the curve that maps a stored value to brightness. It does not promise 4K at 120 Hz.'),

    H2('Timing, the pixel clock and 18 Gbit/s', 'timing'),
    P('The visible frame is not the whole timing. Around the visible pixels there is blanking: extra time with no picture, used for synchronising. The pixel clock counts that blanking too. 4K60 in the CTA-861 timing table used here has totals 4400 × 2250. The visible frame is 3840 × 2160. The pixel clock is the totals times the refresh rate. 8-bit colour sends 24 bits a pixel, 8 for each colour. 8b/10b encoding sends each 8 bits as 10 bits on the wire, so those 24 bits become 30 bits, and the TMDS rate is the pixel clock times 30. TMDS stops at 600 MHz, or 18 Gbit/s, so 4K120, with twice the clock of 4K60, is not a TMDS mode.'),
    lab('lab-hdmi-rate'),
    RUN('print(4400 * 2250 * 60)\nprint(round(4400 * 2250 * 60 * 30 / 1_000_000_000, 2))\nprint(round(4400 * 2250 * 30 * 30 / 1_000_000_000, 2))\nprint(round(3840 * 2160 * 60 * 24 / 1_000_000_000, 3))\n',
        out='594000000\n17.82\n8.91\n11.944\n'),
    P('594000000 is the pixel clock at 60 Hz: 594 MHz. 17.82 is the TMDS rate. 8.91 is the TMDS rate of the same totals at 30 Hz. The payload is the visible-pixel data alone, before blanking and encoding. 11.944 is that payload at 24 bits. The payload is not the cable rate. [Video](#video/raw) does this sum for any picture and frame rate.'),
    WIDGET('hdmitiming', title='Visible frame, totals and the cable rate', about='3840 by 2160 sits inside 4400 by 2250. The TMDS rate uses the totals and 30 bits. 11.944 Gbit/s is the payload only.'),
    P('CTA-861 halves the pixel rate for YCbCr 4:2:0. Work out the 4:2:0 pixel clock and the TMDS rate from the 4K60 figures.'),
    lab('lab-hdmi-chroma'),
    RUN('print(round(594 / 2))\nprint(round(17.82 / 2, 2))\n', out='297\n8.91\n'),
    P('Half of 594 MHz is 297 MHz. Half of 17.82 Gbit/s is 8.91 Gbit/s.'),
    P('FRL replaces TMDS for the higher rates, but HDMI still requires TMDS for older devices. AMD publishes a simple FRL figure: pixel clock in MHz × bits × 3 × 18/16, divided by 1000. The 18/16 is the FRL encoding, not the 8b/10b used by TMDS. 4K at 120 Hz uses a 1188 MHz pixel clock. AMD’s worked example is 8K at 30 Hz, which has the same clock, so the arithmetic is reused here. The formula leaves out a repeat count that compresses the blanking, FEC (forward error correction), packet overhead, audio and metadata. So it cannot show whether 10-bit 4K120 fits in 40 Gbit/s, four lanes at 10.'),
    lab('lab-hdmi-frl'),
    RUN('print(round(1188 * 8 * 3 * 18 / 16 / 1000, 3))\nprint(round(1188 * 10 * 3 * 18 / 16 / 1000, 3))\n', out='32.076\n40.095\n'),
    P('32.076 is the 8-bit FRL figure. 40.095, just over 40, is the 10-bit one.'),

    H2('Cables and HDMI version limits', 'cables'),
    P('A cable name is a bandwidth limit. A Standard HDMI cable is tested for 1080i or 720p. High Speed is up to 10.2 Gbit/s and includes 4K at 30 Hz. Premium High Speed is certified for 4K60 up to 18 Gbit/s. Ultra High Speed is up to 48 Gbit/s. Ultra96 is up to 96 Gbit/s. An HDMI version number is not a feature list. Features are optional. HDMI 2.2 is the most recent update named on the specification page read on 26 December 2026, and it still requires TMDS for backwards compatibility.'),
    lab('lab-hdmi-cable'),
    P('The next picture and lab use an invented television whose maximum TMDS clock is 300 MHz. To compare it with a cable, multiply it by 30 bits.'),
    WIDGET('hdmipath', title='The narrowest limit', about='The source asks for 4K60. The cable is High Speed, up to 10.2 Gbit/s. The television clock is 300 MHz. Work out the rates before you compare them.'),
    lab('lab-hdmi-limit'),

    H2('EDID, CTA-861 and a constructed dump', 'edid'),
    P('This section reads two dumps, constructed for this book. The maker ZXQ and the names ZXQ PANEL A and ZXQ PANEL B are invented. Neither dump has a serial number. The checksums, the range line and the mode lists in the shipped listings were printed by the decoding program `edid-decode` 0.1~git20220315.cb74358c2896-1.1 on an Ubuntu 24.04 runner on 26 December 2026. Both dumps passed `edid-decode --check`. The shipped listings are the downloads `edid-panel-a-check.txt` and `edid-panel-b-check.txt`.'),
    P('VESA, a standards body for displays, calls the EDID layout Enhanced EDID, or E-EDID: a base block followed by optional extension blocks. Each block is 128 bytes, and its last byte is a checksum. The base block begins with the header `00 FF FF FF FF FF FF 00`. The sum of all 128 bytes, including the checksum, is 0 modulo 256 when the block is consistent. A CTA-861 extension holds data blocks. A video data block lists short video descriptors, one byte each. The low 7 bits of that byte are a VIC, a video identification code: a number that names one mode. VIC 1 is 640 by 480. VIC 16 is 1920 by 1080 at 60 Hz. VIC 95 is 4K at 30 Hz. VIC 97 is 4K at 60 Hz. VIC 118 is 4K at 120 Hz.'),
    P('Panel A is the project dump. SHA-256 `7890d6ebfd0a7c70e4a2b40319d18dc306811bfd9f7fa8661cf098a1211e290f`. Its blocks have the checksums 0x36 and 0x77. The range line prints 24-120 Hz. A range is not a mode list. Panel B has SHA-256 `da28017d11fa97f9e543b875d02e2e4cefca5028abe5b87a52749b90f6df0df6`. Its checksums are 0xf1 and 0x3f. The HDMI Forum block is where a dump says whether it offers FRL, and at what rate. On panel B that block follows the HDMI block. The Forum block prints a maximum TMDS character rate of 600 MHz. A detailed timing gives one mode in full, with its clock and blanking. The first is the preferred timing.'),
    lab('lab-hdmi-edid'),
    lab('lab-hdmi-range'),
    H3('What panel A actually offers', 'what-panel-a-offers'),
    P('The opening question was why this television will not show 4K at 120 Hz with HDR. Panel A prefers 3840x2160 at 30 Hz and 297 MHz. The ordinary video list starts with VIC 95, then VIC 1 and VIC 16. VIC 97 is only in the YCbCr 4:2:0 video data block. The HDMI block prints a maximum TMDS clock of 300 MHz. There is no HDMI Forum block and no VIC 118. The HDR block lists SMPTE ST2084 and Hybrid Log-Gamma.'),
    TABLE(['Question', 'What the dump or the timing says'], [
        ['Preferred mode', '3840x2160 at 30 Hz, 297 MHz'],
        ['4K60 at full samples', 'VIC 97 is not in the ordinary list. The 300 MHz maximum is below the 594 MHz clock.'],
        ['4K60 as 4:2:0', 'VIC 97 is listed only as 4:2:0. CTA-861 halves the pixel rate to 297 MHz, which fits under 300 MHz.'],
        ['4K120', 'VIC 118 is absent. 1188 MHz is above the 600 MHz TMDS ceiling, and there is no Forum block.'],
        ['HDR', 'PQ and HLG are listed. That listing is a transfer function, not a 120 Hz promise.'],
    ], 'Why panel A does not promise 4K120 with HDR'),
    P('Panel B is the comparison dump. It prefers 3840x2160 at 60 Hz, lists VIC 118, and carries an HDMI Forum block. The two dumps are not two ports of one television, and they are not the same port with a setting off and on.'),
    WIDGET('hdmidumps', title='Two constructed dumps', about='Panel A prefers 4K30 and lists VIC 97 only as 4:2:0. Panel B prefers 4K60 and lists VIC 118.'),

    H3('DisplayID: the newer description', 'displayid'),
    P('A detailed timing in the base block keeps the pixel clock in two bytes, counted in units of 10 kHz. Two bytes reach 65,535, so the clock stops at 655.35 MHz. The 4K120 clock is 1188 MHz: it does not fit. The CTA extension can still name that mode by number, VIC 118, as panel B does. A fast mode without such a number needs another place for its clock.'),
    P('VESA’s DisplayID is one. It is a newer description of a display, built from data blocks. Each block says what it is and how long it is, and carries one subject: the product’s name, the panel’s size and own pixel count, or a timing. The old timing is like a printed form with a box two digits wide. DisplayID is like a folder of labelled cards.'),
    P('Version 2.0 appeared in November 2017. EDID has not gone away. DisplayID can travel inside it, as an extension block tagged 70 in hexadecimal, so a source reads it the same way.'),
    RUN('print(65535 * 10 / 1000)\n', out='655.35\n'),
    P('The diagram shows a third dump, panel C, constructed like the others and not among the downloads. Its base block prefers 4K60. A DisplayID extension adds a 4K timing at 120 Hz, and counts its 1188 MHz clock in kilohertz, in three bytes. `edid-decode --check` passed it.'),
    ASCII('''
    panel C     mode    clock    clock field
    ⟪c:base block⟫  4K60    594 MHz  2 bytes, 10 kHz
    ⟪m:tag 70⟫      4K120  1188 MHz  3 bytes,  1 kHz
    '''),

    H2('Control, return audio, variable refresh and link protection', 'control'),
    P('ARC (Audio Return Channel) sends sound back from the television, so a soundbar can play it without a second audio cable. eARC supports higher-rate audio. Both Ultra cables are designed for eARC. A Standard or High Speed cable with Ethernet is not certified for eARC. eARC is not defined to be backwards compatible with ARC. VRR (variable refresh rate) lets a gaming source deliver frames as fast as it can. Manufacturers use their own names for CEC.'),
    P('The idea behind CEC is older than HDMI. CEC is based on AV.link, the control protocol of SCART, a connector of older televisions. HDMI gives it one pin. It carries short commands, such as turn on or play, and it is very slow: the [Linux documentation](https://docs.kernel.org/userspace-api/media/cec/cec-intro.html) puts it at no more than 36 bytes a second.'),
    P('Some cable names end in “with Ethernet”. That is HDMI Ethernet Channel (HEC): a network link of up to 100 Mb/s inside the HDMI cable, added in HDMI 1.4 along with those cable names. Both devices must support it; a cable cannot give it to devices that lack it. A telephone wire between two houses is no use if neither has a telephone.'),
    P('HDMI Licensing’s [cable page](https://www.hdmi.org/resource/cables) still listed it on 28 December 2026, for Standard, High Speed and Premium High Speed cables. Its entries for the two Ultra cables do not mention it. Check both devices’ specifications before you count on it. eARC, above, uses the two pins that HEC and ARC were given.'),
    P('HDCP (High-bandwidth Digital Content Protection) protects digital pictures, programmes and audio against unauthorised interception and copying on the link to the display. Its licensing body says it is not DRM (digital rights management): DRM is about the right to view the content, and HDCP secures the interface. The keys and the handshake are outside this chapter.'),
    lab('lab-hdmi-return'),

    H2('Smart-television software and the Mac', 'software'),
    P('A smart television runs software that can be updated, separately from the panel and the cable. Picture Mode, Game Mode and an input setting can change what the set does with an HDMI signal. Samsung’s connection page says Input Signal Plus is turned on for one HDMI port. That page does not say the EDID changes.'),
    P('On a Mac, System Settings shows the display resolution. Apple’s resolution page says that if a change leaves no picture, wait 15 seconds. If the Mac does not reset the resolution, press Esc. [DisplayPort](#hdmi/displayport), the next section, is a different link, and a Mac may use it instead of HDMI.'),
    lab('lab-hdmi-settings'),
    TABLE(['What you see', 'Where to look first'], [
        ['No picture', 'The cable is seated, and the television is on the right input. Then read whether the source chose a mode the television lists.'],
        ['Wrong resolution', 'The source read a mode from EDID, or a setting forced another mode.'],
        ['Flicker', 'The cable rating or the television clock may be below the mode that was asked for. Compare the mode rate with both limits.'],
        ['No sound', 'HDMI can carry sound with the picture. Check that the source is sending sound, and that ARC or eARC is set if the sound should return to a soundbar.'],
    ], 'Four faults, and where to look'),

    H2('DisplayPort: the picture in packets', 'displayport'),
    P('DisplayPort is the other common link to a screen. VESA, which also wrote E-EDID, publishes it. It comes as its own socket, as the smaller Mini DisplayPort, and inside USB-C. A version of it, embedded DisplayPort, connects the panel inside most laptops. Much of this chapter still applies: the screen describes itself with EDID or DisplayID, a hot plug wire announces it, and the link must be fast enough for the mode.'),
    P('The difference is in how the picture travels. HDMI’s TMDS mode sends a clock on its own pair, and pixels in step with it. DisplayPort has no clock pair. The clock is folded into the data, and everything goes in **packets**, small pieces that each say what they hold: pixels, sound, or a description of the frame’s size and blanking. The pairs that carry them are the **main link**. It runs one way, from source to display, on one, two or four **lanes**. A lane is one differential pair.'),
    ASCII('''
    ⟪c:SOURCE⟫ ⟪m:= main link, 1/2/4 lanes ==>⟫ ⟪c:DISPLAY⟫
           ⟪y:<----- AUX: both ways ------>⟫
           ⟪w:<----- hot plug: one wire ---⟫
    '''),
    P('A lane runs at one of a few fixed **link rates**, whatever the mode needs. Room that the picture does not use is filled with padding. Picture a conveyor belt that runs at set speeds, with parcels on it and empty trays where there is nothing to send.'),
    TABLE(['Rate name', 'Gbit/s per lane', 'Coding', 'Data on four lanes, Gbit/s', 'Arrived with'], [
        ['RBR', '1.62', '8b/10b', '5.18', '1.1a or earlier'],
        ['HBR', '2.7', '8b/10b', '8.64', '1.1a or earlier'],
        ['HBR2', '5.4', '8b/10b', '17.28', '1.2, 2010'],
        ['HBR3', '8.1', '8b/10b', '25.92', '1.3, 2014'],
        ['UHBR10', '10', '128b/132b', '38.68', '2.0, 2019'],
        ['UHBR13.5', '13.5', '128b/132b', '52.22', '2.0, 2019'],
        ['UHBR20', '20', '128b/132b', '77.37', '2.0, 2019'],
    ], 'The DisplayPort link rates (BR is bit rate: reduced, high, ultra-high)'),
    P('Coding costs something, as it does in TMDS. With 8b/10b, 80% of the bits carry data. The ultra-high rates, UHBR, use 128b/132b and lose far less: the last three rows include error correction, so 96.7% of the bits are data.'),
    P('To see whether a mode fits, multiply the pixel clock by the bits per pixel, and compare that with the data the lanes carry. The clocks are the ones in [the timing section](#hdmi/timing).'),
    RUN('''
modes = [("4K60", 594, 8), ("4K60", 594, 10), ("4K120", 1188, 8)]
for mode, clock, bits in modes:
    print(mode, bits, "bits:", round(clock * 3 * bits / 1000, 3))
for rate in (5.4, 8.1):
    print(rate, "on 4 lanes:", round(4 * rate * 8 / 10, 2))
''',
        out='4K60 8 bits: 14.256\n4K60 10 bits: 17.82\n4K120 8 bits: 28.512\n5.4 on 4 lanes: 17.28\n8.1 on 4 lanes: 25.92\n'),
    P('4K60 in 10-bit colour needs 17.82, a little more than four lanes of HBR2 give. Four lanes of HBR3 carry it. (The TMDS rate of 8-bit 4K60 was 17.82 too. That figure already included the coding. This one does not.)'),
    lab('lab-hdmi-dp-link'),
    P('Those clocks come from the television list. A computer monitor may ask for **reduced blanking**, which spends less time outside the picture: one such 4K60 timing has a clock of 522.614 MHz instead of 594.'),
    P('A mode can also fit with fewer colour samples ([4:2:0](#hdmi/chroma)), or with **Display Stream Compression** (DSC). DSC squeezes the picture before sending it, by up to about 3 to 1. VESA calls the result visually lossless: a typical viewer would in most cases see no difference. DisplayPort 1.4 added it in 2016.'),
    P('The newest version that VESA’s DisplayPort site named on 28 December 2026 was 2.1b, announced in January 2025. As with HDMI, a version number is not a feature list: a 2.1b device need not offer any UHBR rate. Cables are named by rate. A certified DP40 cable carries up to UHBR10 on four lanes, a DP80 cable up to UHBR20.'),
    P('Because the link carries packets, one connector can carry more than one picture: with **Multi-Stream Transport** (MST), added in 1.2, several screens share the one link, through a hub or through a monitor that passes streams on. **Adaptive-Sync**, in DisplayPort since 1.2a, does the job of [VRR](#hdmi/control) by stretching the blanking, within limits, until the next frame is ready. [HDCP](#hdmi/control) protects this link as it protects HDMI.'),

    H3('AUX, hot plug and link training', 'dp-aux'),
    P('Beside the main link runs one more pair, the **AUX** (auxiliary) **channel**. It is slow, about 1 Mbit/s, and it works in both directions, one at a time. The source starts every exchange, and a message carries at most 16 bytes of data. HDMI has a display data channel for EDID; DisplayPort reads the same EDID with messages on AUX.'),
    P('AUX also reads the **DPCD** (DisplayPort Configuration Data), a table of numbered registers (one byte each) in the display, where it states what its receiver can do. Address 0 holds the table’s revision, address 1 the highest link rate and address 2 the highest lane count. In the lane byte, the low five bits are the count; the others are flags.'),
    TABLE(['Byte at address 1', 'Gbit/s per lane'], [
        ['06', '1.62'],
        ['0A', '2.7'],
        ['14', '5.4'],
        ['1E', '8.1'],
    ], 'The rate byte, in hexadecimal. UHBR rates stand elsewhere.'),
    P('The hot plug wire has two messages. It rises when the display is ready to answer. Later, a short pulse on it means: something changed, read me again.'),
    P('Before a picture can be shown, the two ends **train** the link.'),
    OL('The source reads the EDID and the DPCD.',
       'It picks a lane count and a rate that both ends have and that are enough for the mode.',
       'It sends known patterns down the lanes.',
       'The display reports on each lane over AUX: has it found the clock inside the data, and can it read the bits after the cable? It can ask for a stronger or differently shaped signal.',
       'If a lane still fails, the source can try a lower rate or fewer lanes, and train again.'),
    ASCII('''
    ⟪c:SOURCE⟫                           ⟪c:DISPLAY⟫
      |⟪y:--- AUX: read EDID and DPCD ---->⟫|
      |⟪m:=== lanes: training patterns ===>⟫|
      |⟪y:<-- AUX: status of each lane ----⟫|
      |⟪m:=== lanes: the picture =========>⟫|
    '''),
    P('It is like two people on a building site who agree on a quiet telephone line how loudly to shout across the yard, and then try it. So a poor cable may give a smaller mode, or no picture, although the EDID read perfectly. The slow pair and the fast lanes fail separately.'),

    H3('Adapters and USB-C', 'dp-adapters'),
    P('A DisplayPort source often has to drive an HDMI screen. Two kinds of adapter do it.'),
    P('Many DisplayPort sockets are **dual-mode**, written DP++. Such a socket detects an HDMI adapter and stops speaking DisplayPort. It sends TMDS instead, three lanes as data and one as the clock, and its AUX pins act as the display data channel. The adapter has little to do but change voltage levels. It is called **passive**, although it has electronics, powered from the socket.'),
    P('Its limits are TMDS limits. The first kind, type 1, stops at a 165 MHz TMDS clock: enough for 1080p60, at 148.5 MHz. A type 2 adapter states its own limit in a register. On any adapter, look for the largest mode on the packaging.'),
    P('An **active** adapter receives real DisplayPort and builds a new HDMI signal with its own chip. It does not rely on DP++. A DP++ socket is like a clerk who speaks two languages. An active adapter is like an interpreter.'),
    P('The DisplayPort socket does the switching, so a passive adapter works one way: from a DP++ source to an HDMI screen. An HDMI output cannot switch to DisplayPort. To feed a DisplayPort monitor from it you need an active converter that takes HDMI in and sends DisplayPort out. A converter is usually built for one direction, and may need power of its own.'),
    ASCII('''
    ⟪d:SOCKET⟫                              ⟪d:SCREEN⟫
    DP++ ⟪g:--TMDS-->⟫ passive adapter  ⟪g:-->⟫ HDMI
    DP   ⟪m:--DP---->⟫ active adapter   ⟪g:-->⟫ HDMI
    HDMI ⟪g:--HDMI-->⟫ active converter ⟪m:-->⟫ DP
    '''),
    P('USB-C can carry DisplayPort in **Alternate Mode**. (Here “mode” is a second use for the socket, not a picture size.) The port hands some or all of its four fast lane pairs to DisplayPort, and other pins carry AUX and hot plug. With four lanes for the picture, USB data falls back to USB 2.0. With two, fast USB data runs alongside, and the picture has half the link; a dock, one box with many sockets, may choose that.'),
    P('A USB-C socket need not offer the mode at all. An adapter from USB-C to HDMI is a converter, so look at the modes it promises. The connector and its power belong to [Hardware](#hardware/usb). Thunderbolt and USB4 carry DisplayPort too, wrapped inside their own link.'),

    H2('Common mistakes', 'mistakes'),
    UL('Treating 11.944 Gbit/s as the cable rate.',
       'Reading 24-120 Hz as a promise of 4K120.',
       'Reading an HDR block as a promise of 4K120.',
       'Treating ARC as eARC.',
       'Treating the comparison dump as the project dump.',
       'Comparing a link rate with a mode without taking off the coding.',
       'Taking a readable EDID as proof that the fast lanes work.',
       'Expecting a passive adapter to work from an HDMI output to a DisplayPort monitor.'),

    H2('Practice', 'practice'),
    EX('hdmi-ex-rate', 'TMDS rate and FRL figure', 'py',
       'htotal and vtotal are the horizontal and vertical totals. Write `tmds_gbps(htotal, vtotal, refresh)` and `frl_gbps(pixel_clock_mhz, bits)`. The TMDS function multiplies the totals by the refresh rate and by 30, divides by `1_000_000_000`, and rounds to two decimal places. If that rate would be over 18, return `"not TMDS"`. The FRL function returns AMD’s figure, rounded to three decimal places: pixel clock in MHz × bits × 3 × 18/16, divided by 1000.',
       '''
def tmds_gbps(htotal, vtotal, refresh):
    rate = htotal * vtotal * refresh * 30 / 1_000_000_000
    if rate > 18:
        return "not TMDS"
    return round(rate, 2)

def frl_gbps(pixel_clock_mhz, bits):
    return round(pixel_clock_mhz * bits * 3 * 18 / 16 / 1000, 3)
''',
       hints=['4K120 is over the TMDS limit.', 'The FRL figure uses 18/16, not the 30 bits of TMDS.'],
       why='The visible-pixel payload is a different number from either rate.',
       starter='''
def tmds_gbps(htotal, vtotal, refresh):
    return round(htotal * vtotal * refresh * 30 / 1_000_000_000, 2)

def frl_gbps(pixel_clock_mhz, bits):
    return tmds_gbps(4400, 2250, 120)
''',
       check='''
assert tmds_gbps(4400, 2250, 60) == 17.82
assert tmds_gbps(4400, 2250, 30) == 8.91
assert tmds_gbps(4400, 2250, 120) == "not TMDS"
assert frl_gbps(1188, 8) == 32.076
assert frl_gbps(1188, 10) == 40.095
'''),
    EX('hdmi-ex-mode', 'Where a VIC is listed', 'py',
       'Write `mode_support(edid, vic)`. The argument is a 256-byte EDID; its second half is the CTA extension. In that half, the data blocks begin at byte 4, and byte 2 gives the position where they end. The first byte of each block is a header: its top three bits are the tag, and its low five bits say how many bytes follow. Tag 2 is the ordinary video data block, and every byte after the header is a short video descriptor. Tag 7 is an extended tag: the next byte names the block, and the rest is its contents. For the 4:2:0 video data block that byte is 0x0E, and the contents are descriptors too. Return `video` if the ordinary CTA video data block lists that VIC, `420` if only the YCbCr 4:2:0 video data block lists it, and `absent` otherwise. The low 7 bits of a short video descriptor are the VIC. The project dump lists VIC 97 only in the 4:2:0 block and does not list VIC 118. The comparison dump lists VIC 118.',
       '''
def blocks(edid):
    data = edid[128:]
    i = 4
    end = data[2] or 127
    found = {"video": set(), "420": set()}
    while i < end and i < len(data):
        header = data[i]
        tag = header >> 5
        length = header & 0x1F
        body = data[i + 1:i + 1 + length]
        if tag == 2:
            for byte in body:
                found["video"].add(byte & 0x7F)
        elif tag == 7 and body and body[0] == 0x0E:
            for byte in body[1:]:
                found["420"].add(byte & 0x7F)
        i += 1 + length
    return found

def mode_support(edid, vic):
    found = blocks(edid)
    if vic in found["video"]:
        return "video"
    if vic in found["420"]:
        return "420"
    return "absent"
''',
       hints=['The extension starts at byte 128.', '`header >> 5` is the tag, and `header & 0x1F` is the length. The next block starts `1 + length` bytes further on.'],
       why='VIC 97 on the project dump is absent from the ordinary list.',
       starter='''
def mode_support(edid, vic):
    return "absent"
''',
       check='''
a = bytes.fromhex("00ffffffffffff006b1101000000000001240103803c22780eee91a3544c99260f50542000000101010101010101010101010101010104740030f2705a80b0588a0058542100001e000000fd0018780f8c1e000a202020202020000000fc005a58512050414e454c20410a20000000fe00636f6e73747275637465640a20013602031a81435f011067030c001000003ce20e61e3060d01e2004a000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000077")
b = bytes.fromhex("00ffffffffffff006b1101000000000001240103803c22780eee91a3544c99260f50542000000101010101010101010101010101010108e80030f2705a80b0588a0058542100001e000000fd0018780fff77000a202020202020000000fc005a58512050414e454c20420a20000000fe00636f6e73747275637465640a2001f102032181456101105f7667030c001000003c67d85dc401788050e3060d01e2004a000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000003f")
assert len(a) == 256 and len(b) == 256
assert mode_support(a, 97) == "420"
assert mode_support(a, 118) == "absent"
assert mode_support(a, 95) == "video"
assert mode_support(b, 118) == "video"
assert mode_support(b, 97) == "video"
'''),
    EX('hdmi-ex-payload', 'The payload does not choose the cable', 'think',
       'The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Suppose a cable were rated up to 12 Gbit/s. Would it carry this mode?',
       'No. The TMDS rate is 17.82 Gbit/s.',
       hints=['Use the totals, and the 30 bits that each pixel takes on the wire.'],
       why='The payload leaves out blanking and encoding.'),
    EX('hdmi-ex-range', '24–120 Hz is not 4K120', 'think',
       'The project dump’s range limits say 24–120 Hz. Does that mean the port supports 4K at 120 Hz?',
       'No. VIC 118 is absent.',
       hints=['Look at the video lists, not only the range.'],
       why='The range is not a mode list.'),
    EX('hdmi-ex-hdr', 'An HDR block is not 4K120', 'think',
       'The project dump’s HDR block lists SMPTE ST 2084. Does that mean the port will show 4K at 120 Hz with HDR?',
       'No. The project dump has no HDMI Forum block and no VIC 118.',
       hints=['Look for an HDMI Forum block and for VIC 118.'],
       why='HDR names a transfer function.'),
    EX('hdmi-ex-earc', 'ARC is not eARC', 'think',
       'A television supports ARC. Does that mean it supports eARC?',
       'No. eARC is not defined to be backwards compatible with ARC.',
       hints=['Look for “compatible” in the section on control and return audio.'],
       why='Return audio has two names.'),
    EX('hdmi-ex-mac', 'No picture after a resolution change', 'think',
       'A resolution change leaves the Mac with no picture. What does Apple’s page say to do first?',
       'Wait 15 seconds. If the Mac does not reset the resolution, press Esc.',
       hints=['The page names a wait before Esc.'],
       why='The Mac may restore the previous resolution on its own.'),
    EX('hdmi-ex-dp-link', 'Read the link, then fit the mode', 'py',
       'A display answers with the first bytes of its DPCD: `dpcd[0]` is the revision, `dpcd[1]` the highest link rate, `dpcd[2]` the byte with the lane count. Write `dp_link(dpcd)`, which returns `(Gbit/s per lane, lanes)`. The rate byte is one of the four in the [table](#hdmi/dp-aux). Then write `dp_fits(dpcd, clock_mhz, bpp)`, which takes the pixel clock in MHz and the bits per pixel. It returns `True` when the mode needs no more than the data that link carries, with 8b/10b coding, and `False` otherwise.',
       '''
RATES = {0x06: 1.62, 0x0A: 2.7, 0x14: 5.4, 0x1E: 8.1}

def dp_link(dpcd):
    return (RATES[dpcd[1]], dpcd[2] & 0x1F)

def dp_fits(dpcd, clock_mhz, bpp):
    rate, lanes = dp_link(dpcd)
    return clock_mhz * bpp / 1000 <= rate * lanes * 8 / 10
''',
       hints=['The lane byte also holds flags. Keep the low five bits.', '8 of every 10 bits are data.'],
       why='The raw rate overstates what the lanes can carry.',
       starter='''
def dp_link(dpcd):
    return (0, dpcd[2])

def dp_fits(dpcd, clock_mhz, bpp):
    return True
''',
       check='''
def _link(data, rate, lanes):
    got = dp_link(bytes(data))
    assert (round(got[0], 3), got[1]) == (rate, lanes), f"bytes {bytes(data).hex(' ')}: {got} instead of {(rate, lanes)}"

def _fits(data, clock, bpp, expected, about):
    got = dp_fits(bytes(data), clock, bpp)
    assert got is expected, f"{about}: {got!r} instead of {expected}"

_new, _old = [0x14, 0x1E, 0xC4], [0x12, 0x14, 0xC4]
_link(_new, 8.1, 4)
_link(_old, 5.4, 4)
_link([0x11, 0x0A, 0x82], 2.7, 2)
_link([0x11, 0x06, 0x81], 1.62, 1)
_link([0x14, 0x1E, 0xE4], 8.1, 4)
_fits(_new, 594, 30, True, "17.82 on four lanes of 8.1")
_fits(_old, 594, 30, False, "17.82 on four lanes of 5.4")
_fits(_old, 594, 24, True, "14.256 on four lanes of 5.4")
_fits(_new, 1188, 24, False, "28.512 on four lanes of 8.1")
_fits([0x14, 0x1E, 0xC2], 594, 24, False, "14.256 on two lanes of 8.1")
_fits(_old, 569, 30, True, "17.07 on four lanes of 5.4")
_fits(_old, 580, 30, False, "17.4 on four lanes of 5.4")
_fits([0x11, 0x0A, 0x84], 360, 24, True, "8.64 on four lanes of 2.7, an exact fit")
_fits(_new, 1188, 20, True, "23.76 on four lanes of 8.1 (the TMDS limits of HDMI do not count here)")
'''),
    EX('hdmi-ex-dp-aux', 'The name arrived, the picture did not', 'think',
       'A Mac shows the monitor’s name, but the screen stays black. Does the name prove that the main link trained?',
       'No. The name comes from the EDID, read over AUX, a separate slow pair.',
       hints=['Which wires carried the name?'],
       why='AUX and the lanes can fail separately.'),
    CHECK('hdmi-check', 'TV and HDMI checkpoint',
          Q('Where does an LCD get the light for the picture?', [('From each liquid crystal', False), ('From the backlight', True), ('From the HDMI cable', False), ('From CEC', False)],
            'The liquid crystals pass or block the backlight.'),
          Q('What does CTA-861 say happens to the pixel rate for YCbCr 4:2:0?', [('It doubles', False), ('It is reduced by half', True), ('It stays the same', False), ('It becomes an FRL figure', False)],
            'The pixel rate is reduced by half.'),
          Q('What are the totals and the pixel clock for 4K60 in the CTA table used here?', [('3840 × 2160 and 594 MHz', False), ('4400 × 2250 and 594 MHz', True), ('4400 × 2250 and 297 MHz', False), ('3840 × 2160 and 148.5 MHz', False)],
            'The totals include blanking.'),
          Q('What TMDS rates do 4K60 and 4K30 give at 8-bit 4:4:4?', [('11.944 and 8.91', False), ('17.82 and 8.91', True), ('32.076 and 17.82', False), ('18 and 10.2', False)],
            '4K120 is not a TMDS mode.'),
          Q('Which cable does the cable page certify for 4K60 up to 18 Gbit/s?', [('High Speed', False), ('Premium High Speed HDMI Cable', True), ('Standard', False), ('Any cable marked HDMI 2.1', False)],
            'The cable name is the rating.'),
          Q('On the project dump, where is VIC 97 listed?', [('In the ordinary video data block', False), ('Only in the YCbCr 4:2:0 video data block', True), ('Only in the range limits', False), ('In the HDMI Forum block', False)],
            'The shipped listing shows VIC 97 only as 4:2:0.'),
          Q('What does HDCP do?', [('It is DRM', False), ('It protects digital pictures, programmes and audio against unauthorised interception and copying on the link', True), ('It chooses the cable', False), ('It sets Picture Mode', False)],
            'HDCP secures the interface. It is not DRM.'),
          Q('If a resolution change leaves no picture, how long does Apple’s page say to wait?', [('2 seconds', False), ('15 seconds', True), ('60 seconds', False), ('No wait; press Esc at once', False)],
            'Wait 15 seconds, then press Esc if the Mac does not reset the resolution.')),
    CHECK('hdmi-check-dp', 'DisplayPort checkpoint',
          Q('What does AUX carry?', [('Pixels', False), ('Reads of EDID and DPCD', True), ('The main link’s clock', False), ('Power for the monitor', False)],
            'The pixels travel on the lanes.'),
          Q('About how much data do four lanes of HBR3 carry?', [('32.4 Gbit/s', False), ('25.92 Gbit/s', True), ('48 Gbit/s', False), ('18 Gbit/s', False)],
            '8b/10b takes a fifth of 32.4.'),
          Q('When does a passive adapter work?', [('In either direction', False), ('From an HDMI output to a DisplayPort monitor', False), ('From a DP++ source to an HDMI screen', True), ('From any DisplayPort socket', False)],
            'The socket does the switching.'),
          Q('Why can a base-block timing not say 4K120 at 1188 MHz?', [('Its clock field stops at 655.35 MHz', True), ('It cannot count 3840 pixels', False), ('HDCP forbids it', False), ('Only DisplayPort runs at 120 Hz', False)],
            'The clock is two bytes, in units of 10 kHz.'),
          Q('Two devices without HEC are joined by a cable “with Ethernet”. What network do they get?', [('100 Mb/s', False), ('18 Gbit/s', False), ('The eARC rate', False), ('None', True)],
            'Both devices must support it.'),
          Q('What is CEC based on?', [('AV.link', True), ('USB', False), ('The AUX channel', False), ('TMDS', False)],
            'AV.link is a protocol from SCART.')),
    PROJECT('hdmi-project', 'Why won\'t this TV show 4K at 120 Hz with HDR?', 'core', 90,
            ['EDID', 'FRL', 'cable'],
            P('A television is offered as able to show 4K at 120 Hz with HDR. The project dump is panel A. The comparison dump is panel B. Do not treat them as two ports of one television. A television and a cable are optional. The report answers from the dumps and the arithmetic.'),
            WIDGET('wavedl', title='HDMI project files', about='Each download keeps its name and SHA-256. Base64 is a text form of the file bytes, used when a download does not start.', files=files),
            H3('Question'),
            P('Write the question: why won’t this TV show 4K at 120 Hz with HDR? Name the project dump as panel A.'),
            H3('Collect'),
            P('Hash the project dump, `zxq-panel-a.bin`, with `shasum -a 256` and compare it with the SHA-256 in the chapter. Confirm the file is 256 bytes. Check both checksums. Decode both blocks from the shipped listings `edid-panel-a-check.txt` and `edid-panel-b-check.txt`, or with `edid-decode` if it is installed. Compute the 8-bit and 10-bit FRL figures for the 1188 MHz clock. Check the hashes by comparing them with the chapter. Check the checksums by adding each 128-byte block and seeing that the sum is 0 modulo 256. If `edid-decode` is not installed, the shipped listings are the offline route. Say that the decoder was not run.'),
            H3('Inspect'),
            P('On panel A, say whether VIC 118 is listed, what the maximum TMDS clock is, and whether an HDMI Forum block is present. Do the same decode on panel B. Check the inspection against the shipped listings: a field you cannot point to in those listings is not collected.'),
            H3('Explain'),
            P('Say why HDR support does not answer the question, why the range 24-120 Hz does not either, and why the two dumps must not be treated as two ports. Say what the Forum block, or its absence, means on each dump. Check the explanation by tying each claim to a decoded field or to the FRL arithmetic. Input Signal Plus can change a port. That change was not captured, so do not use it as the answer.'),
            H3('Report'),
            P('The report holds the question, the hash, the decoded fields, the Forum result, the 8-bit and 10-bit FRL figures, the cable limit that would be needed, and what was not tested. Pass: panel A is hashed, both blocks are decoded, VIC 118 is reported absent on panel A, the missing Forum block is reported, panel B is decoded and kept separate, the FRL figures are the 8-bit and 10-bit figures, and the report says what was not tested. Fail: a measured television test is claimed, a way around copy protection is described, panel B is treated as the project dump, or decoder output is invented.')),


    H2('See it for real', 'real'),
    P('On your Mac, open the display resolution in System Settings. If a television is connected, read the resolution the Mac chose and the cable name if the cable is marked.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources for the DisplayPort and DisplayID parts, HEC and eARC, read on 28 December 2026:'),
    UL('VESA: [E-EDID](https://vesa.org/vesa-standards/), [DisplayID 2.0](https://vesa.org/featured-articles/vesa-rolls-out-displayid-version-2-0-standard-to-optimize-plug-and-play-connectivity-for-leading-edge-displays/), DisplayPort [1.2](https://www.vesa.org/wp-content/uploads/2010/12/DisplayPort-DevCon-Presentation-DP-1.2-Dec-2010-rev-2b.pdf), [1.3](https://vesa.org/uncategorized/vesa-releases-displayport-1-3-standard/), [1.4](https://www.displayport.org/pr/vesa-publishes-displayport-standard-version-1-4/), [2.0](https://vesa.org/press/vesa-publishes-displayport-2-0-video-standard-enabling-support-for-beyond-8k-resolutions-higher-refresh-rates-for-4k-hdr-and-virtual-reality-applications/) and [2.1](https://vesa.org/press/vesa-releases-displayport-2-1-specification/), its [FAQ](https://www.displayport.org/faq/) and [USB-C](https://vesa.org/featured-articles/vesa-brings-displayport-to-new-usb-type-c-connector/)',
       'Linux: [EDID and DisplayID](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/drm_edid.c), [DPCD](https://github.com/torvalds/linux/blob/master/include/drm/display/drm_dp.h), [coding](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/display/drm_dp_helper.c), [training](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/i915/display/intel_dp_link_training.c), [DP++](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/display/drm_dp_dual_mode_helper.c)',
       'Adapters: [Texas Instruments](https://www.ti.com/lit/ds/symlink/sn75dp139.pdf), [StarTech](https://www.startech.com/en-us/products/hdmi2dp); HEC: [HDMI.org](https://www.hdmi.org/download/savefile?bucket=hdmi-web-public&fileKey=Specifications%2F1dot4_feature_archive.pdf); eARC: [Lattice](https://www.latticesemi.com/en/Solutions/Solutions/Standards/HDMI21eARC)'),
    P('Next: [Embedded Hardware: What the Pins Say](#hw-embedded), which reads the voltages and the buses on those pins.'),
]

terms = [
    ('TMDS', 'the older HDMI signalling that carries 8-bit pixels as 10-bit symbols, up to 18 Gbit/s'),
    ('FRL', 'fixed rate link, the HDMI signalling used above the TMDS limit'),
    ('EDID', 'the bytes a display sends to describe its timings and features'),
    ('VIC', 'a video identification code in a CTA-861 short video descriptor'),
    ('DisplayID', 'VESA’s description of a display, made of data blocks'),
    ('AUX channel', 'DisplayPort’s slow two-way pair, for EDID and register reads'),
    ('link training', 'the exchange in which two ends settle a lane count, a rate and a signal shape that work'),
    ('DP++', 'a DisplayPort socket that can also send TMDS to a passive adapter'),
]
CHAPTER = chapter('hdmi', 'TV, HDMI and DisplayPort',
                  'Read how the television makes light, how fast the HDMI connection must run, what the cable name limits, what the saved display description says, and how DisplayPort does the same job in packets.',
                  'hardware', 175,
                  ['Say how the two television types make light', 'Work out how fast the cable must carry a picture of 3840 by 2160 drawn 60 times a second, and say why 120 times a second needs a newer way of sending the picture', 'Read a cable name as a limit on how much data the cable can carry', 'Decode the two saved display descriptions, including the list that sends less colour detail and the block for the newer rates', 'Say what the protection against copying on the link covers, and what to do after a change of picture size leaves no picture', 'Say whether a DisplayPort link can carry a mode, and what a passive adapter can do'],
                  blocks, terms, level='core', part='found', file='0352-hdmi.gm', needs=['machine'],
                  summary=['An LCD uses a backlight. An OLED pixel makes its own light.', '4K60 at 8-bit 4:4:4 is 17.82 Gbit/s. 4K120 is not a TMDS mode.', 'The project dump lists VIC 97 only as 4:2:0 and has no Forum block.', 'A range of 24–120 Hz is not a mode list.', 'DisplayPort sends the picture as packets on up to four lanes, and a passive adapter works only from a DP++ source to HDMI.'])
