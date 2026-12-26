#!/usr/bin/env python3
"""Build two constructed EDID dumps for the HDMI chapter capture.

Invented maker ZXQ. ZXQ was absent from the UEFI PNP ID export fetched on
26 December 2026. NVL is registered to Novell Inc and is not used.
No serial number. Not a Samsung dump. HDMI EDIDs use version 1.3.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "edid"


def checksum(block: bytearray) -> None:
    block[127] = (256 - (sum(block[:127]) % 256)) % 256


def mfg(a: str, b: str, c: str) -> bytes:
    word = ((ord(a) - 64) << 10) | ((ord(b) - 64) << 5) | (ord(c) - 64)
    return bytes([(word >> 8) & 0xFF, word & 0xFF])


def dtd(clock_10khz: int, hact: int, hblank: int, vact: int, vblank: int,
        hso: int, hsw: int, vso: int, vsw: int, hmm: int, vmm: int) -> bytes:
    b = bytearray(18)
    b[0] = clock_10khz & 0xFF
    b[1] = (clock_10khz >> 8) & 0xFF
    b[2] = hact & 0xFF
    b[3] = hblank & 0xFF
    b[4] = ((hact >> 8) << 4) | ((hblank >> 8) & 0x0F)
    b[5] = vact & 0xFF
    b[6] = vblank & 0xFF
    b[7] = ((vact >> 8) << 4) | ((vblank >> 8) & 0x0F)
    b[8] = hso & 0xFF
    b[9] = hsw & 0xFF
    b[10] = ((vso & 0x0F) << 4) | (vsw & 0x0F)
    b[11] = ((hso >> 8) << 6) | ((hsw >> 8) << 4) | ((vso >> 4) << 2) | ((vsw >> 4) & 0x03)
    b[12] = hmm & 0xFF
    b[13] = vmm & 0xFF
    b[14] = ((hmm >> 8) << 4) | ((vmm >> 8) & 0x0F)
    b[17] = 0x1E
    return bytes(b)


def descriptor_text(tag: int, text: str) -> bytes:
    raw = text.encode("ascii")[:13]
    body = raw + b"\n" + b" " * (13 - len(raw) - 1)
    return bytes([0, 0, 0, tag, 0]) + body


def range_limits(vmin: int, vmax: int, hmin: int, hmax: int, max_clock_mhz: int) -> bytes:
    # EDID 1.3 default GTF. A max horizontal byte of 255 is treated as 510 kHz
    # by the decoder, which is how a 270 kHz mode can sit inside the range.
    clock = min(255, (max_clock_mhz + 9) // 10)
    return bytes([0, 0, 0, 0xFD, 0, vmin, vmax, hmin, hmax, clock, 0x00]) + b"\n      "


def chroma() -> bytes:
    # sRGB primaries and D65 white, packed as EDID 10-bit fractions.
    vals = [
        0.640, 0.330,
        0.300, 0.600,
        0.150, 0.060,
        0.3127, 0.3290,
    ]
    bits = [int(round(v * 1024)) & 0x3FF for v in vals]
    out = bytearray(10)
    out[0] = ((bits[0] & 0x03) << 6) | ((bits[1] & 0x03) << 4) | ((bits[2] & 0x03) << 2) | (bits[3] & 0x03)
    out[1] = ((bits[4] & 0x03) << 6) | ((bits[5] & 0x03) << 4) | ((bits[6] & 0x03) << 2) | (bits[7] & 0x03)
    out[2] = bits[0] >> 2
    out[3] = bits[1] >> 2
    out[4] = bits[2] >> 2
    out[5] = bits[3] >> 2
    out[6] = bits[4] >> 2
    out[7] = bits[5] >> 2
    out[8] = bits[6] >> 2
    out[9] = bits[7] >> 2
    return bytes(out)


def base(name: str, preferred: bytes, hmax: int, max_clock_mhz: int) -> bytearray:
    block = bytearray(128)
    block[0:8] = bytes([0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00])
    block[8:10] = mfg("Z", "X", "Q")
    block[10:12] = (1).to_bytes(2, "little")
    block[12:16] = (0).to_bytes(4, "little")
    block[16] = 1
    block[17] = 36
    block[18] = 1
    block[19] = 3  # HDMI asks for EDID 1.3
    block[20] = 0x80
    block[21] = 60
    block[22] = 34
    block[23] = 0x78
    # preferred timing is native, and the colour space is sRGB
    block[24] = 0x0E
    block[25:35] = chroma()
    block[35] = 0x20  # 640x480 at 60 Hz
    block[36:38] = bytes([0x00, 0x00])
    block[38:54] = bytes([0x01, 0x01] * 8)
    block[54:72] = preferred
    block[72:90] = range_limits(24, 120, 15, hmax, max_clock_mhz)
    block[90:108] = descriptor_text(0xFC, name)
    block[108:126] = descriptor_text(0xFE, "constructed")
    block[126] = 1
    checksum(block)
    return block


def cta(vics: list[int], y420: list[int], forum: bool, max_tmds_mhz: int) -> bytearray:
    blocks = bytearray()
    # The native bit is defined only for VICs 1-64. VIC 95 and VIC 97 stay
    # unflagged. Preferred timing is the first detailed timing, and the CTA
    # header marks one native detailed mode.
    blocks += bytes([0x40 | len(vics)]) + bytes(vics)
    hdmi = bytes([0x03, 0x0C, 0x00, 0x10, 0x00, 0x00, max_tmds_mhz // 5])
    blocks += bytes([0x60 | len(hdmi)]) + hdmi
    if forum:
        hf = bytes([0xD8, 0x5D, 0xC4, 0x01, 600 // 5, 0x80, 0x50])
        blocks += bytes([0x60 | len(hf)]) + hf
    if y420:
        payload = bytes([0x0E]) + bytes(y420)
        blocks += bytes([0xE0 | len(payload)]) + payload
    hdr = bytes([0x06, 0x0D, 0x01])
    blocks += bytes([0xE0 | len(hdr)]) + hdr
    # Video Capability Data Block: selectable RGB quantization, IT and CE
    # formats always underscanned.
    blocks += bytes([0xE2, 0x00, 0x4A])
    ext = bytearray(128)
    ext[0] = 0x02
    ext[1] = 0x03
    ext[2] = 4 + len(blocks)
    ext[3] = 0x81  # underscanned IT formats, one native detailed mode
    ext[4:4 + len(blocks)] = blocks
    if ext[2] > 127:
        raise SystemExit("CTA data blocks overflow the extension")
    checksum(ext)
    return ext


def write(name: str, data: bytes) -> None:
    path = OUT / name
    path.write_bytes(data)
    print(name, len(data), path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    dtd30 = dtd(29700, 3840, 560, 2160, 90, 176, 88, 8, 10, 600, 340)
    dtd60 = dtd(59400, 3840, 560, 2160, 90, 176, 88, 8, 10, 600, 340)
    project = base("ZXQ PANEL A", dtd30, 140, 300) + cta(
        vics=[95, 1, 16],
        y420=[97],
        forum=False,
        max_tmds_mhz=300,
    )
    comparison = base("ZXQ PANEL B", dtd60, 255, 1190) + cta(
        vics=[97, 1, 16, 95, 118],
        y420=[],
        forum=True,
        max_tmds_mhz=300,
    )
    write("zxq-panel-a.bin", project)
    write("zxq-panel-b.bin", comparison)


if __name__ == "__main__":
    main()
