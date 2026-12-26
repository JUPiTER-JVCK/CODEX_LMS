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
    P('A television is a screen that shows a moving picture and plays sound. A pixel is one dot of the picture. The picture is a grid of pixels. The resolution is how many pixels that grid has across and down, such as 3840 by 2160, which this chapter calls 4K. The refresh rate is how many times a second the picture is drawn, such as 60 hertz (Hz), 60 times a second. An HDMI link, High-Definition Multimedia Interface, is the cable and the two ports that carry that picture, and the sound, from a source such as a computer or a games console to the television.'),
    P('A mode is one picture size and one refresh rate, such as 4K at 60 Hz. This chapter writes that as 4K60, and writes 4K at 30 Hz as 4K30 and 4K at 120 Hz as 4K120. A clock is counted in megahertz (MHz), millions of cycles a second. A cable rate is counted in gigabits a second (Gbit/s). Timing is the count of pixel slots, including the extra time around the picture.'),
    P('An LCD television, liquid crystal display, is a lamp and a shutter. An OLED television, organic light-emitting diode, is a grid of small lamps. Those two kinds are explained in the next section. The HDMI link is a pipe with three limits: the source, the cable and the television. The narrowest limit wins. The television also sends its description back through EDID, the block of bytes the television sends to say which pictures it can show. A dump is a saved copy of those bytes. HDR is high dynamic range, a wider span from dark to bright than ordinary television. Why will the project dump not show 4K at 120 Hz with HDR as one promised mode? The answer is in that description and in the timing. It is not in the HDR names alone.'),
    P('The dumps were constructed for this book. The maker ZXQ and the names ZXQ PANEL A and ZXQ PANEL B are invented. Neither dump has a serial number. A checksum is the last byte of a block, used to check that the bytes add up. A range line is the line that prints the lowest and highest refresh. Linux is an operating system, and Ubuntu is a Linux system. A runner here is the Linux machine that ran the decoder. The checksums, the range line and the mode lists in the shipped listings were printed by `edid-decode`, a program that reads an EDID dump, version 0.1~git20220315.cb74358c2896-1.1, on an Ubuntu 24.04 runner on 26 December 2026. Both dumps passed `edid-decode --check`. The shipped listings are the downloads `edid-panel-a-check.txt` and `edid-panel-b-check.txt`.'),

    H2('What is inside a television', 'panels'),
    P('Inside the set, the panel makes the picture. An LCD panel does not make its own light. A backlight behind the liquid crystals shines through them, and each crystal works as a shutter that passes or blocks that light. LED means light-emitting diode. Most televisions sold as LED are LCD sets with an LED backlight. MiniLED is a denser LED backlight. The panel is still an LCD. An OLED pixel makes its own light, so a black pixel can be switched off and needs no backlight. The panel type decides how the picture is lit. It does not decide which HDMI mode the cable can carry.'),
    lab('lab-hdmi-panel'),

    H2('The connector, and from plug to picture', 'connector'),
    P('8-bit colour gives 256 steps on each channel, meaning red, green or blue. A differential pair is two wires that carry one signal as a difference between them. The HDMI connector carries four differential pairs. In TMDS mode, the older HDMI signalling, those pairs are three data channels and a clock. TMDS sends each 8-bit colour value as a 10-bit symbol, the encoded form sent on the wire, and it stops at 18 Gbit/s. In FRL mode, fixed rate link, the signalling used above the TMDS limit, the clock channel carries data as well. A lane is one data path, and FRL uses four lanes. The same connector also carries three further signals. The display data channel is the pair of wires that carries EDID, the display description. Hot plug detect tells the source that a display is present. The pin for CEC, Consumer Electronics Control, lets devices send commands through the cable. CEC is optional.'),
    P('From plug to picture, the steps are short. The cable is seated. Hot plug detect rises. The source reads EDID on the display data channel and learns which modes the television lists. The source then sends a mode that the television, the cable and the source can all carry. Picture and sound travel on the data lanes. If any one of those steps fails, there is no picture, or the picture is not the one that was asked for.'),

    H2('Colour samples and HDR', 'chroma'),
    P('Chroma is the colour part of the picture. Chroma subsampling sends fewer colour samples than brightness samples. RGB sends red, green and blue for every pixel. YCbCr separates brightness from colour. 4:4:4 keeps colour samples as dense as brightness. 4:2:2 halves the horizontal colour samples. 4:2:0 halves them horizontally and vertically. CTA-861 is the digital-television profile that lists HDMI modes. The pixel clock is how many pixel slots the link sends each second, including the extra time around the picture. The pixel rate is that same count. The horizontal totals are the pixel slots across and down, including that extra time. CTA-861 says that for YCbCr 4:2:0 the pixel rate is reduced by half, and the horizontal totals are halved as well. The timing section works out the clock. A VIC is a video identification code: a number that names one mode. VIC 1 is 640 by 480. VIC 16 is 1920 by 1080 at 60 Hz. VIC 95 is 4K at 30 Hz. VIC 97 names 4K at 60 Hz.'),
    P('A television can list a mode as 4:2:0 when the full-sample clock, the clock for 4:4:4, is above its limit. The timing section works out that clock.'),
    P('10-bit colour gives 1024 steps, so a gradient can change more smoothly. SDR is standard dynamic range, the ordinary span from dark to bright. HDR is the wider span named in the opening. ITU-R BT.2100 is the recommendation that specifies HDR television. Its two HDR methods are PQ, Perceptual Quantization, also called SMPTE ST 2084 in the EDID decode, and HLG, Hybrid Log-Gamma. HDR10 uses static metadata, one set of brightness values for the whole programme, and 10-bit colour. HDR10+ is also 10-bit, and it uses dynamic metadata, values that can change from scene to scene. Dolby Vision uses dynamic metadata and can use up to 12-bit colour. A transfer function is the curve that maps a stored value to brightness. An HDR block in the EDID names that curve. It does not promise 4K at 120 Hz.'),

    H2('Timing, the pixel clock and 18 Gbit/s', 'timing'),
    P('The visible frame is not the whole timing. Around the visible pixels there is blanking: extra time with no picture, used for synchronising. The pixel clock counts that blanking too. 4K60 in the CTA-861 timing table used here has totals 4400 × 2250. The visible frame is 3840 × 2160. The pixel clock is the totals times the refresh rate. It counts how many pixel slots the link must send each second, including the blanking. 8-bit colour sends 24 bits. 8b/10b encoding sends each 8 bits as 10 bits on the wire, so those 24 bits become 30 bits, and the TMDS rate is the pixel clock times 30. Those 30 bits are the line bits. TMDS stops at 600 MHz, or 18 Gbit/s, so 4K120 is not a TMDS mode.'),
    RUN('print(4400 * 2250 * 60)\nprint(round(4400 * 2250 * 60 * 30 / 1_000_000_000, 2))\nprint(round(4400 * 2250 * 30 * 30 / 1_000_000_000, 2))\nprint(round(3840 * 2160 * 60 * 24 / 1_000_000_000, 3))\n',
        out='594000000\n17.82\n8.91\n11.944\n'),
    P('594000000 is the pixel clock at 60 Hz. 17.82 is the TMDS rate. 8.91 is the TMDS rate of the same totals at 30 Hz. The payload is the visible-pixel data alone, before blanking and encoding. 11.944 is that payload at 24 bits. The payload is not the cable rate. A clock built from 3840 × 2160 leaves the blanking out.'),
    lab('lab-hdmi-rate'),
    WIDGET('hdmitiming', title='Visible frame, totals and the cable rate', about='3840 by 2160 sits inside 4400 by 2250. The TMDS rate uses the totals and 30 bits. 11.944 Gbit/s is the payload only.'),
    RUN('print(round(594 / 2))\nprint(round(17.82 / 2, 2))\n', out='297\n8.91\n'),
    P('Half of 594 MHz is 297 MHz. Half of 17.82 Gbit/s is 8.91 Gbit/s. That is the 4:2:0 half from the chroma section, now that the 4K60 clock and rate are known.'),
    lab('lab-hdmi-chroma'),
    P('FRL replaces TMDS for the higher rates. HDMI still requires TMDS for backwards compatibility. AMD, the chip company, publishes a simple FRL figure: pixel clock in MHz × bits × 3 × 18/16, divided by 1000. The 18/16 is the FRL encoding, not the 8b/10b used by TMDS. VIC 118, 4K at 120 Hz, uses a 1188 MHz pixel clock. 8K is 7680 by 4320. AMD’s worked example is 8K at 30 Hz, which has the same clock, so the arithmetic is reused here. The formula leaves out several things. A blanking repeat count can shorten blanking that carries no extra data. FEC, forward error correction, adds parity bits, extra bits that can show whether the data was damaged. Packet overhead is the extra bits that wrap the picture data. The formula also leaves out audio, and metadata, the extra values sent with the picture. The simple figure is not proof that 10-bit 4K120 fits in 40 Gbit/s, a rate below the 48 Gbit/s cable limit named in the next section.'),
    RUN('print(round(1188 * 8 * 3 * 18 / 16 / 1000, 3))\nprint(round(1188 * 10 * 3 * 18 / 16 / 1000, 3))\n', out='32.076\n40.095\n'),
    lab('lab-hdmi-frl'),
    P('32.076 is the 8-bit FRL figure. 40.095 is the 10-bit FRL figure.'),

    H2('Cables and HDMI version limits', 'cables'),
    P('Bandwidth is how much data the cable can carry. A cable name is a bandwidth limit. 720p is 1280 by 720, drawn as a whole frame. 1080i is 1920 by 1080, drawn in two halves. A Standard HDMI cable is tested for 1080i or 720p. High Speed is up to 10.2 Gbit/s and includes 4K at 30 Hz. Premium High Speed is certified for 4K60 up to 18 Gbit/s. Ultra High Speed is up to 48 Gbit/s. Ultra96 is up to 96 Gbit/s. The Ultra cables are Ultra High Speed and Ultra96. An HDMI version number is not a feature list. Features are optional. HDMI 2.1 and HDMI 2.2 are version numbers. HDMI 2.2 is the most recent update named on the specification page read on 26 December 2026, and it still requires TMDS for backwards compatibility.'),
    lab('lab-hdmi-cable'),
    P('The next card uses a television whose maximum TMDS clock is 300 MHz. That clock is a teaching limit for the card. The project dump prints its own maximum later.'),
    WIDGET('hdmipath', title='The narrowest limit', about='The source asks for 4K60. The cable is High Speed, up to 10.2 Gbit/s. The television clock is 300 MHz. Work out the rates before you compare them.'),
    lab('lab-hdmi-limit'),

    H2('EDID, CTA-861 and a constructed dump', 'edid'),
    P('The display sends EDID on the display data channel. The base block is the first 128 bytes of the dump. A second block of 128 bytes can follow, so a full dump is often 256 bytes. Hex is hexadecimal, base 16. The header is `00 FF FF FF FF FF FF 00`. The checksum is the last byte. The sum of all 128 bytes, including the checksum, is 0 modulo 256 when the block is consistent: divide the sum by 256, and the remainder is 0. The extension is that second block. CTA-861 is the profile that uses the extension. A CTA-861 extension can list short video descriptors. A short video descriptor is a short record of one mode. Each descriptor names a VIC. The low 7 bits are the VIC. Native marking, a flag that a mode is the display’s own mode, is defined only for VIC 1 to 64. VIC 1 is 640 by 480. VIC 16 is 1920 by 1080 at 60 Hz. VIC 97 is 4K at 60 Hz. VIC 118 is 4K at 120 Hz. VIC 95 is 4K at 30 Hz.'),
    P('SHA-256 is a hash: a short fingerprint of the file bytes. Panel A is the project dump. SHA-256 `7890d6ebfd0a7c70e4a2b40319d18dc306811bfd9f7fa8661cf098a1211e290f`. Checksums are 0x36 and 0x77. The range line prints 24-120 Hz. A range is not a mode list. Panel B has SHA-256 `da28017d11fa97f9e543b875d02e2e4cefca5028abe5b87a52749b90f6df0df6`. Its checksums are 0xf1 and 0x3f. The HDMI block is the vendor block that names HDMI features. The HDMI Forum block is where a dump says whether it offers FRL, and at what rate. On panel B that block follows the HDMI block. A TMDS character rate is the same kind of limit as the TMDS clock. The Forum block prints a maximum TMDS character rate of 600 MHz. An FRL code in that block names the lane count and the lane rate. The preferred timing is the first detailed timing. A detailed timing, written DTD in the listing, is one full mode record.'),
    P('The shipped listings use decoder labels. DMT is an older established timing. Hfront, Hsync and Hback are the blanking and sync slots across a line. Vfront, Vsync and Vback are the same slots down the frame. Hpol and Vpol are the direction of those sync pulses. GTF is a timing formula named on the range line. Dotclock is the decoder name for the pixel clock. sRGB is the ordinary colour space. Gamma is the curve from a stored value to brightness. OUI is the maker number on a vendor block. Gbps in the listing is the same unit as Gbit/s. SCDC is a status channel the Forum block can name. Underscan means the picture is kept inside the screen edge. IT, PT and CE are scan labels. AVI Q is the flag that selects the RGB range. Quantization here is that stored range. Luminance is brightness. An electro-optical transfer function is the listing name for a transfer function. A source physical address is the position the listing gives the source on that HDMI link. kHz is thousands of cycles a second. 16:9 is the picture shape, width to height. Established Timings I & II is the listing heading for the older timing list. Standard Timings is the listing heading for the short timing list. Color Characteristics is the listing heading for the colour points. Video Capability Data Block is the listing heading for the scan and range labels. 4:3 is the picture shape, width to height. LIMIT_S is the capture time limit in seconds. UTC is Coordinated Universal Time.'),
    lab('lab-hdmi-edid'),
    lab('lab-hdmi-range'),
    H3('What panel A actually offers', 'what-panel-a-offers'),
    P('The opening question was why this television will not show 4K at 120 Hz with HDR. The preferred mode is the mode the dump lists first. Panel A prefers 3840x2160 at 30 Hz and 297 MHz. The ordinary video list, the ordinary video data block, starts with VIC 95, then VIC 1 and VIC 16. VIC 97 is only in the YCbCr 4:2:0 video data block, a separate list for modes the display accepts as 4:2:0. The HDMI block prints a maximum TMDS clock of 300 MHz. There is no HDMI Forum block and no VIC 118. The HDR block lists SMPTE ST2084 and Hybrid Log-Gamma.'),
    TABLE(['Question', 'What the dump or the timing says'], [
        ['Preferred mode', '3840x2160 at 30 Hz, 297 MHz'],
        ['4K60 at full samples', 'VIC 97 is not in the ordinary list. The 300 MHz maximum is below the 594 MHz clock.'],
        ['4K60 as 4:2:0', 'VIC 97 is listed only as 4:2:0. CTA-861 halves the pixel rate to 297 MHz, which fits under 300 MHz.'],
        ['4K120', 'VIC 118 is absent. 1188 MHz is above the 600 MHz TMDS ceiling, and there is no Forum block.'],
        ['HDR', 'PQ and HLG are listed. That listing is a transfer function, not a 120 Hz promise.'],
    ], 'Why panel A does not promise 4K120 with HDR'),
    P('Panel B is the comparison dump. It prefers 3840x2160 at 60 Hz, lists VIC 118, and carries an HDMI Forum block. The two dumps are not two ports of one television, and they are not the same port with a setting off and on.'),
    WIDGET('hdmidumps', title='Two constructed dumps', about='Panel A prefers 4K30 and lists VIC 97 only as 4:2:0. Panel B prefers 4K60 and lists VIC 118.'),

    H2('Control, return audio, variable refresh and link protection', 'control'),
    P('CEC was named with the connector. Return audio sends the television sound back up the cable. ARC is the Audio Return Channel: it sends television audio upstream, so a soundbar can play the television’s sound without a second audio cable. eARC is the enhanced Audio Return Channel. It supports higher-rate audio. HDMI.org is the site of the HDMI organisation. Both Ultra cables are designed for eARC. A Standard or High Speed cable with Ethernet, an extra pair that can carry a network, is not certified for eARC. eARC is not defined to be backwards compatible with ARC. VRR is variable refresh rate. It lets a gaming source deliver frames as fast as it can. Link protection keeps the picture from being copied on the cable. CEC is optional, and manufacturers use their own names.'),
    P('HDCP protects digital pictures, programmes and audio against unauthorised interception and copying on the link to the display. Digital Content Protection says HDCP is not DRM, digital rights management: DRM is about the right to view the content, and HDCP secures the interface. The keys and the handshake, the exchange that starts that protection, are outside this chapter.'),
    lab('lab-hdmi-return'),

    H2('Smart-television software and the Mac', 'software'),
    P('A smart television runs software that can be updated, separately from the panel and the cable. Picture Mode is a picture preset. Game Mode reduces the delay before the picture reacts. Input Signal Plus is an input setting. Any of those can change what the set does with an HDMI signal. Samsung, a television maker, says on its connection page that Input Signal Plus is turned on for one HDMI port. That page does not say the EDID changes.'),
    P('On a Mac, System Settings shows the display resolution. Apple’s resolution page says that if a change leaves no picture, wait 15 seconds. If the Mac does not reset the resolution, press Esc, the Escape key. DisplayPort is a different link, and a Mac may use it instead of HDMI.'),
    lab('lab-hdmi-settings'),
    TABLE(['What you see', 'Where to look first'], [
        ['No picture', 'The cable is seated, the television is on the right input, and hot plug detect can rise. Then read whether the source chose a mode the television lists.'],
        ['Wrong resolution', 'The source read a mode from EDID, or a setting forced another mode. On a Mac, wait 15 seconds after a change that leaves no picture.'],
        ['Flicker', 'The cable rating or the television clock may be below the mode that was asked for. Compare the mode rate with both limits.'],
        ['No sound', 'HDMI can carry sound with the picture. Check that the source is sending sound, and that ARC or eARC is set if the sound should return to a soundbar.'],
    ], 'Four faults, and where to look'),

    H2('Common mistakes', 'mistakes'),
    UL('Treating 11.944 Gbit/s as the cable rate.',
       'Reading 24-120 Hz as a promise of 4K120.',
       'Reading an HDR block as a promise of 4K120.',
       'Treating ARC as eARC.',
       'Treating the comparison dump as the project dump.'),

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
       hints=['4K120 is over the TMDS limit.', 'The FRL figure uses 18/16, not 30 line bits.'],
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
       'Write `mode_support(edid, vic)`. The argument is a 256-byte EDID. Return `video` if the ordinary CTA video data block lists that VIC, `420` if only the YCbCr 4:2:0 video data block lists it, and `absent` otherwise. The low 7 bits of a short video descriptor are the VIC. The project dump lists VIC 97 only in the 4:2:0 block and does not list VIC 118. The comparison dump lists VIC 118.',
       '''
def blocks(edid):
    data = edid[128:]
    i = 4
    end = 4 + (data[2] if data[2] else 127)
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
       hints=['The extension starts at byte 128.', 'An extended tag is a block type inside the extension. A 4:2:0 video data block is an extended tag, 0x0E.'],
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
       'The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Does that prove a High Speed cable, rated up to 10.2 Gbit/s, will carry 4K60?',
       'No. The TMDS rate is 17.82 Gbit/s.',
       hints=['Use the totals and the 30 line bits.'],
       why='The payload leaves out blanking and encoding.'),
    EX('hdmi-ex-range', '24–120 Hz is not 4K120', 'think',
       'The project dump’s range limits say 24–120 Hz. Does that mean the port supports 4K at 120 Hz?',
       'No. VIC 118 is absent.',
       hints=['Look at the video lists, not only the range.'],
       why='The range is not a mode list.'),
    EX('hdmi-ex-hdr', 'An HDR block is not 4K120', 'think',
       'The project dump’s HDR block lists SMPTE ST 2084. Does that mean the port will show 4K at 120 Hz with HDR?',
       'No. The project dump has no HDMI Forum block and no VIC 118.',
       hints=['Decode the Forum block, or its absence.'],
       why='HDR names a transfer function.'),
    EX('hdmi-ex-earc', 'ARC is not eARC', 'think',
       'A television supports ARC. Does that mean it supports eARC?',
       'No. eARC is not defined to be backwards compatible with ARC.',
       hints=['The eARC page separates the two features.'],
       why='Return audio has two names.'),
    EX('hdmi-ex-mac', 'No picture after a resolution change', 'think',
       'A resolution change leaves the Mac with no picture. What does Apple’s page say to do first?',
       'Wait 15 seconds. If the Mac does not reset the resolution, press Esc.',
       hints=['The page names a wait before Esc.'],
       why='The Mac may restore the previous resolution on its own.'),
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
            'The runner decode lists VIC 97 only as 4:2:0.'),
          Q('What does HDCP do?', [('It is DRM', False), ('It protects digital pictures, programmes and audio against unauthorised interception and copying on the link', True), ('It chooses the cable', False), ('It sets Picture Mode', False)],
            'HDCP secures the interface. It is not DRM.'),
          Q('If a resolution change leaves no picture, how long does Apple’s page say to wait?', [('2 seconds', False), ('15 seconds', True), ('60 seconds', False), ('No wait; press Esc at once', False)],
            'Wait 15 seconds, then press Esc if the Mac does not reset the resolution.')),
    PROJECT('hdmi-project', 'Why won\'t this TV show 4K at 120 Hz with HDR?', 'core', 90,
            ['EDID', 'FRL', 'cable'],
            P('A television is offered as able to show 4K at 120 Hz with HDR. The project dump is panel A. The comparison dump is panel B. Do not treat them as two ports of one television. A television and a cable are optional. The report answers from the dumps and the arithmetic.'),
            WIDGET('wavedl', title='HDMI project files', about='Each download keeps its name and SHA-256. Base64 is a text form of the file bytes, used when a download does not start.', files=files),
            H3('Question'),
            P('Write the question: why won’t this TV show 4K at 120 Hz with HDR? Name the project dump as panel A.'),
            H3('Collect'),
            P('Hash the project dump with `shasum -a 256`, the command that prints a SHA-256 hash, and compare it with the SHA-256 in the chapter. Confirm the file is 256 bytes. Check both checksums. Decode both blocks from the shipped listings `edid-panel-a-check.txt` and `edid-panel-b-check.txt`, or with `edid-decode` if it is installed. Compute the 8-bit and 10-bit FRL figures for the 1188 MHz clock. Check the hashes by comparing them with the chapter. Check the checksums by adding each 128-byte block and seeing that the sum is 0 modulo 256. If `edid-decode` is not installed, the shipped listings are the offline route. Say that the decoder was not run.'),
            H3('Inspect'),
            P('On panel A, say whether VIC 118 is listed, what the maximum TMDS clock is, whether an HDMI Forum block is present, and what FRL code that block would carry if it were present. Do the same decode on panel B. Check the inspection against the shipped listings: a field you cannot point to in those listings is not collected.'),
            H3('Explain'),
            P('Say why HDR support does not answer the question, why the range 24-120 Hz does not either, and why the two dumps must not be treated as two ports. Say what the Forum block, or its absence, means on each dump. Check the explanation by tying each claim to a decoded field or to the FRL arithmetic. Input Signal Plus can change a port. That change was not captured, so do not use it as the answer.'),
            H3('Report'),
            P('The report holds the question, the hash, the decoded fields, the Forum result, the 8-bit and 10-bit FRL figures, the cable limit that would be needed, and what was not tested. Pass: panel A is hashed, both blocks are decoded, VIC 118 is reported absent on panel A, the missing Forum block is reported, panel B is decoded and kept separate, the FRL figures are the 8-bit and 10-bit figures, and the report says what was not tested. Fail: a measured television test is claimed, a way around copy protection is described, panel B is treated as the project dump, or decoder output is invented.')),


    H2('See it for real', 'real'),
    P('On your Mac, open the display resolution in System Settings. If a television is connected, read the resolution the Mac chose and the cable name if the cable is marked.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Embedded Hardware: What the Pins Say](#hw-embedded), which reads the voltages and the buses, the wires that carry data between chips, on those pins.'),
]

terms = [
    ('TMDS', 'the older HDMI signalling that carries 8-bit pixels as 10-bit symbols, up to 18 Gbit/s'),
    ('FRL', 'fixed rate link, the HDMI signalling used above the TMDS limit'),
    ('EDID', 'the bytes a display sends to describe its timings and features'),
    ('VIC', 'a video identification code in a CTA-861 short video descriptor'),
]
CHAPTER = chapter('hdmi', 'TV and HDMI',
                  'HDMI is High-Definition Multimedia Interface, the cable and the two ports that carry the picture and the sound. Read how the television makes light, how fast that connection must run, what the cable name limits, and what the saved display description says.',
                  'hardware', 140,
                  ['Say how the two television types make light', 'Work out how fast the cable must carry a picture of 3840 by 2160 drawn 60 times a second, and say why 120 times a second needs a newer way of sending the picture', 'Read a cable name as a limit on how much data the cable can carry', 'Decode the two saved display descriptions, including the list that sends less colour detail and the block for the newer rates', 'Say what the protection against copying on the link covers, and what to do after a change of picture size leaves no picture'],
                  blocks, terms, level='core', part='found', file='0352-hdmi.gm', needs=['machine'],
                  summary=['An LCD uses a backlight. An OLED pixel makes its own light.', '4K60 at 8-bit 4:4:4 is 17.82 Gbit/s. 4K120 is not a TMDS mode.', 'The project dump lists VIC 97 only as 4:2:0 and has no Forum block.', 'A range of 24–120 Hz is not a mode list.'])
