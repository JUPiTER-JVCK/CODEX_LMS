#!/usr/bin/env python3
"""Build two constructed EDID dumps for the HDMI chapter capture.

Invented maker NVL (Northvale). No serial number. Not a Samsung dump.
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
    b[17] = 0x1E  # digital separate, +hsync +vsync
    return bytes(b)


def descriptor_text(tag: int, text: str) -> bytes:
    raw = text.encode("ascii")[:13]
    body = raw + b"\n" + b" " * (13 - len(raw) - 1)
    return bytes([0, 0, 0, tag, 0]) + body


def range_limits(vmin: int, vmax: int, hmin: int, hmax: int, max_clock_mhz: int) -> bytes:
    return bytes([0, 0, 0, 0xFD, 0, vmin, vmax, hmin, hmax, max_clock_mhz // 10, 0x00]) + b"\n      "


def base(name: str, preferred: bytes, max_clock_div10: int) -> bytearray:
    block = bytearray(128)
    block[0:8] = bytes([0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00])
    block[8:10] = mfg("N", "V", "L")
    block[10:12] = (1).to_bytes(2, "little")
    block[12:16] = (0).to_bytes(4, "little")  # no serial number
    block[16] = 1
    block[17] = 36  # 2026
    block[18] = 1
    block[19] = 4
    block[20] = 0x80
    block[21] = 60
    block[22] = 34
    block[23] = 0x78
    block[24] = 0x0A
    # sRGB-like chromaticity, not copied from a published dump
    block[25:35] = bytes([0xEE, 0x91, 0xA3, 0x54, 0x4C, 0x99, 0x26, 0x0F, 0x50, 0x54])
    block[35:38] = bytes([0x00, 0x00, 0x00])
    block[38:54] = bytes([0x01, 0x01] * 8)
    block[54:72] = preferred
    block[72:90] = range_limits(24, 120, 15, 140, max_clock_div10 * 10)
    block[90:108] = descriptor_text(0xFC, name)
    block[108:126] = descriptor_text(0xFE, "constructed")
    block[126] = 1
    checksum(block)
    return block


def cta(vics: list[int], y420: list[int], forum: bool, max_tmds_mhz: int) -> bytearray:
    blocks = bytearray()
    video = bytes([0x80 | (0x40) | len(vics)]) + bytes(vics)  # tag 2, native bit left clear
    # rebuild video tag properly: tag 2 is bits 7:5 = 010, so 0x40 | len
    video = bytes([0x40 | len(vics)]) + bytes(vics)
    blocks += video
    # HDMI VSDB, OUI 00-0C-03, max TMDS in the last payload byte
    hdmi = bytes([0x03, 0x0C, 0x00, 0x10, 0x00, 0x00, max_tmds_mhz // 5])
    blocks += bytes([0x60 | len(hdmi)]) + hdmi
    if y420:
        payload = bytes([0x0E]) + bytes(y420)
        blocks += bytes([0xE0 | len(payload)]) + payload
    # HDR static metadata: ET_2 and ET_3, traditional SDR also set
    hdr = bytes([0x06, 0x0D, 0x01])
    blocks += bytes([0xE0 | len(hdr)]) + hdr
    if forum:
        # version 1, 600 MHz character rate, SCDC present, FRL rate 5 in the high nibble
        hf = bytes([0xD8, 0x5D, 0xC4, 0x01, 600 // 5, 0x80, 0x50])
        blocks += bytes([0x60 | len(hf)]) + hf
    ext = bytearray(128)
    ext[0] = 0x02
    ext[1] = 0x03
    ext[2] = 4 + len(blocks)
    ext[3] = 0x00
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
    # 4K30: 297 MHz, 3840x2160, blanking 560 x 90
    dtd30 = dtd(29700, 3840, 560, 2160, 90, 176, 88, 8, 10, 600, 340)
    # 4K60: 594 MHz
    dtd60 = dtd(59400, 3840, 560, 2160, 90, 176, 88, 8, 10, 600, 340)
    project = base("NVL PANEL A", dtd30, 30) + cta(
        vics=[16, 95],
        y420=[97],
        forum=False,
        max_tmds_mhz=300,
    )
    comparison = base("NVL PANEL B", dtd60, 60) + cta(
        vics=[16, 95, 97, 118],
        y420=[],
        forum=True,
        max_tmds_mhz=300,
    )
    write("nvl-panel-a.bin", project)
    write("nvl-panel-b.bin", comparison)


if __name__ == "__main__":
    main()
