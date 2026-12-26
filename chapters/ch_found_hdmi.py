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
    'lab-hdmi-frl': ('hdmifrl', 'The FRL figure', 'Change the bit depth and read the simple formula.'),
    'lab-hdmi-settings': ('hdmisettings', 'Software, picture mode and the input setting', 'Read the four notes before naming the panel.'),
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
    P('A television picture crosses one cable, and the narrowest limit on that path decides the mode. Why will the project dump not show 4K at 120 Hz with HDR as one promised mode? The answer is in the dump and the timing, not in the HDR names alone.'),
    P('The dumps were constructed for this book. The maker ZXQ and the names ZXQ PANEL A and ZXQ PANEL B are invented. Neither dump has a serial number. DisplayPort is a different link, and a Mac may use it. That is the only DisplayPort sentence here.'),
    P('Decode lines quoted below were printed by `edid-decode` 0.1~git20220315.cb74358c2896-1.1 on an Ubuntu 24.04 runner on 26 December 2026. Both dumps passed `edid-decode --check`. No television, cable or Mac display was measured for this chapter.'),
    H3('What panel A actually offers', 'what-panel-a-offers'),
    P('Panel A prefers 3840x2160 at 30 Hz and 297 MHz. The ordinary video list starts with VIC 95, then VIC 1 and VIC 16. VIC 97 is only in the YCbCr 4:2:0 video data block. The HDMI block prints a maximum TMDS clock of 300 MHz. There is no HDMI Forum block and no VIC 118. The HDR block lists SMPTE ST2084 and Hybrid Log-Gamma.'),
    TABLE(['Question', 'What the dump or the timing says'], [
        ['Preferred mode', '3840x2160 at 30 Hz, 297 MHz'],
        ['4K60 at full samples', 'VIC 97 is not in the ordinary list. The 300 MHz maximum is below the 594 MHz clock.'],
        ['4K60 as 4:2:0', 'VIC 97 is listed only as 4:2:0. CTA-861 halves the pixel rate to 297 MHz, which fits under 300 MHz.'],
        ['4K120', 'VIC 118 is absent. 1188 MHz is above the 600 MHz TMDS ceiling, and there is no Forum block.'],
        ['HDR', 'PQ and HLG are listed. That listing is a transfer function, not a 120 Hz promise.'],
    ], 'Why panel A does not promise 4K120 with HDR'),
    P('Panel B is the comparison dump. It prefers 3840x2160 at 60 Hz, lists VIC 118, and carries an HDMI Forum block. The two dumps are not two ports of one television, and they are not the same port with a setting off and on.'),
    WIDGET('hdmipath', title='The narrowest limit', about='The asked mode is 17.82 Gbit/s. High Speed stops at 10.2. The television’s 300 MHz clock is 9.0 Gbit/s, so the television is the narrowest limit.'),
    lab('lab-hdmi-limit'),

    H2('LCD, backlight and OLED', 'panels'),
    P('An LCD television lights the picture with a backlight. The liquid crystals pass or block that light. Most televisions sold as LED are LCD sets with an LED backlight. MiniLED is a denser LED backlight. The panel is still an LCD. An OLED pixel makes its own light, and a black pixel can be switched off. None of those facts changes the HDMI timing.'),
    lab('lab-hdmi-panel'),

    H2('Chroma subsampling and HDR', 'chroma'),
    P('RGB sends red, green and blue for every pixel. YCbCr separates brightness from colour. 4:4:4 keeps colour samples as dense as brightness. 4:2:2 halves the horizontal colour samples. 4:2:0 halves them horizontally and vertically. CTA-861 says that for YCbCr 4:2:0 the pixel rate is reduced by half, along with the horizontal totals.'),
    RUN('print(round(594 / 2))\nprint(round(17.82 / 2, 2))\n', out='297\n8.91\n'),
    P('Half of 594 MHz is 297 MHz. Half of 17.82 Gbit/s is 8.91 Gbit/s. That is why panel A can list VIC 97 as 4:2:0 while its 300 MHz maximum refuses the full 594 MHz clock.'),
    P('PQ and HLG are the two HDR methods in ITU-R BT.2100. PQ is also called SMPTE ST 2084 in the EDID decode. HDR10 uses static metadata and 10-bit colour. HDR10+ and Dolby Vision use dynamic metadata. An HDR block names a transfer function. It does not promise 4K at 120 Hz.'),
    lab('lab-hdmi-chroma'),

    H2('Timing, the pixel clock and 18 Gbit/s', 'timing'),
    P('The visible frame is not the whole timing. 4K60 in the CTA table used here has totals 4400 × 2250. The visible frame is 3840 × 2160. The pixel clock is the totals times the refresh rate. 8-bit colour sends 24 bits, and 8b/10b encoding sends 30 bits for those 24, so the TMDS rate is the pixel clock times 30. TMDS stops at 600 MHz, or 18 Gbit/s, so 4K120 is not a TMDS mode.'),
    RUN('print(4400 * 2250 * 60)\nprint(round(4400 * 2250 * 60 * 30 / 1_000_000_000, 2))\nprint(round(4400 * 2250 * 30 * 30 / 1_000_000_000, 2))\nprint(round(3840 * 2160 * 60 * 24 / 1_000_000_000, 3))\n',
        out='594000000\n17.82\n8.91\n11.944\n'),
    P('594000000 is the pixel clock at 60 Hz. 17.82 is the TMDS rate. 8.91 is the TMDS rate of the same totals at 30 Hz. 11.944 is the visible-pixel payload at 24 bits. The payload is not the cable rate. A clock built from 3840 × 2160 leaves the blanking out.'),
    WIDGET('hdmitiming', title='Visible frame, totals and the cable rate', about='3840 by 2160 sits inside 4400 by 2250. The TMDS rate uses the totals and 30 bits. 11.944 Gbit/s is the payload only.'),
    P('FRL replaces TMDS for the higher rates. HDMI still requires TMDS for backwards compatibility. AMD’s simple FRL figure is pixel clock in MHz × bits × 3 × 18/16, divided by 1000. For 1188 MHz that is 32.076 Gbit/s at 8 bits and 40.095 Gbit/s at 10 bits. AMD’s worked example is 8K at 30 Hz. VIC 118 has the same 1188 MHz pixel clock, so the arithmetic is reused here. The formula leaves out blanking repeat count, FEC, FRL packet overhead, audio and metadata. It is not proof that 10-bit 4K120 fits in 40 Gbit/s.'),
    RUN('print(round(1188 * 8 * 3 * 18 / 16 / 1000, 3))\nprint(round(1188 * 10 * 3 * 18 / 16 / 1000, 3))\n', out='32.076\n40.095\n'),
    lab('lab-hdmi-rate'),
    lab('lab-hdmi-frl'),

    H2('Cables and HDMI version limits', 'cables'),
    P('A cable name is a bandwidth limit. High Speed is up to 10.2 Gbit/s and includes 4K at 30 Hz. Premium High Speed is certified for 4K60 up to 18 Gbit/s. Ultra High Speed is up to 48 Gbit/s. Ultra96 is up to 96 Gbit/s. An HDMI version number is not a feature list. Features are optional. HDMI 2.2 is the most recent update named on the specification page read on 26 December 2026, and it still requires TMDS for backwards compatibility.'),
    P('The connector carries the data lanes, the display data channel, hot plug detect and the CEC pin. The display data channel carries EDID. Hot plug detect tells the source that a display is present. CEC is optional.'),
    lab('lab-hdmi-cable'),

    H2('EDID, CTA-861 and a constructed dump', 'edid'),
    P('The display sends EDID on the display data channel. The base block is 128 bytes. The header is `00 FF FF FF FF FF FF 00`. The checksum is the last byte. The sum of all 128 bytes, including the checksum, is 0 modulo 256 when the block is consistent. A CTA-861 extension can list short video descriptors. The low 7 bits are the VIC. Native marking is defined only for VIC 1 to 64.'),
    P('Panel A is the project dump. SHA-256 `7890d6ebfd0a7c70e4a2b40319d18dc306811bfd9f7fa8661cf098a1211e290f`. Checksums are 0x36 and 0x77. The range line prints 24-120 Hz. A range is not a mode list. Panel B has SHA-256 `da28017d11fa97f9e543b875d02e2e4cefca5028abe5b87a52749b90f6df0df6`. Its checksums are 0xf1 and 0x3f. Its HDMI block is followed directly by the HDMI Forum block, which prints a maximum TMDS character rate of 600 MHz.'),
    WIDGET('hdmidumps', title='Two constructed dumps', about='Panel A prefers 4K30 and lists VIC 97 only as 4:2:0. Panel B prefers 4K60 and lists VIC 118.'),
    lab('lab-hdmi-edid'),
    lab('lab-hdmi-range'),

    H2('CEC, ARC, eARC, VRR and HDCP', 'control'),
    P('CEC lets HDMI devices send commands through the cable. CEC is optional, and manufacturers use their own names. ARC sends television audio upstream. eARC supports higher-rate audio. Both Ultra cables are designed for eARC. A Standard or High Speed cable with Ethernet is not certified for eARC. eARC is not defined to be backwards compatible with ARC. VRR lets a gaming source deliver frames as fast as it can.'),
    P('HDCP protects digital pictures, programmes and audio against unauthorised interception and copying on the link to the display. Digital Content Protection says HDCP is not DRM: DRM is about the right to view the content, and HDCP secures the interface. This chapter stops there.'),
    lab('lab-hdmi-return'),

    H2('Smart-television software and the Mac', 'software'),
    P('A smart television runs software that can be updated, separately from the panel and the cable. Picture Mode, Game Mode and an input setting can change what the set does with an HDMI signal. Samsung’s connection page says Input Signal Plus is turned on for one HDMI port. That page does not say the EDID changes.'),
    P('On a Mac, System Settings shows the display resolution. Apple’s resolution page says that if a change leaves no picture, wait 15 seconds. If the Mac does not reset the resolution, press Esc.'),
    lab('lab-hdmi-settings'),

    H2('Common mistakes', 'mistakes'),
    UL('Treating 11.944 Gbit/s as the cable rate.',
       'Reading 24-120 Hz as a promise of 4K120.',
       'Reading an HDR block as a promise of 4K120.',
       'Treating ARC as eARC.',
       'Treating the comparison dump as the project dump.'),

    H2('Practice', 'practice'),
    EX('hdmi-ex-rate', 'TMDS rate and FRL figure', 'py',
       'Write `tmds_gbps(htotal, vtotal, refresh)` and `frl_gbps(pixel_clock_mhz, bits)`. The TMDS function multiplies the totals by the refresh rate and by 30, divides by `1_000_000_000`, and rounds to two decimal places. If that rate would be over 18, return `"not TMDS"`. The FRL function returns AMD’s figure, rounded to three decimal places: pixel clock in MHz × bits × 3 × 18/16, divided by 1000.',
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
       hints=['The extension starts at byte 128.', 'A 4:2:0 video data block is an extended tag, 0x0E.'],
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
            P('The project dump is panel A. The comparison dump is panel B. Do not treat them as two ports of one television. Hash the project dump, confirm 256 bytes, and decode both blocks from the shipped listing or with `edid-decode` if it is installed. On panel A, VIC 118 is absent and there is no HDMI Forum block. Panel B lists VIC 118 and carries a Forum block. The report states what was not tested. It does not claim a measured television, and it does not describe a way around copy protection.'),
            WIDGET('wavedl', title='HDMI project files', about='Each download keeps its name and SHA-256.', files=files)),


    H2('See it for real', 'real'),
    P('On your Mac, open the display resolution in System Settings. If a television is connected, read the resolution the Mac chose and the cable name if the cable is marked.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Embedded Hardware: What the Pins Say](#hw-embedded), which reads the voltages and the buses on those pins.'),
]

terms = [
    ('TMDS', 'the older HDMI signalling that carries 8-bit pixels as 10-bit symbols, up to 18 Gbit/s'),
    ('FRL', 'fixed rate link, the HDMI signalling used above the TMDS limit'),
    ('EDID', 'the bytes a display sends to describe its timings and features'),
    ('VIC', 'a video identification code in a CTA-861 short video descriptor'),
]
CHAPTER = chapter('hdmi', 'TV and HDMI',
                  'Read the panel, the timing, the cable name and a constructed EDID, and say why 4K120 is not a TMDS mode.',
                  'hardware', 130,
                  ['Say how an LCD and an OLED make light', 'Compute the TMDS rate of 4K60 and say why 4K120 is not TMDS', 'Read a cable name as a bandwidth limit', 'Decode the constructed dumps, including the 4:2:0 list and the Forum block', 'Say what HDCP protects, and what Apple’s page says after a blank resolution change'],
                  blocks, terms, level='core', part='found', file='0352-hdmi.gm', needs=['machine'],
                  summary=['An LCD uses a backlight. An OLED pixel makes its own light.', '4K60 at 8-bit 4:4:4 is 17.82 Gbit/s. 4K120 is not a TMDS mode.', 'The project dump lists VIC 97 only as 4:2:0 and has no Forum block.', 'A range of 24–120 Hz is not a mode list.'])
