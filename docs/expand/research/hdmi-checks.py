#!/usr/bin/env python3
"""Check the exact examples written in hdmi.md."""

import hashlib
import re
from pathlib import Path

BRIEF = Path(__file__).with_name("hdmi.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def dumps():
    blocks = re.findall(r"```\n([0-9a-f]+)\n```", BRIEF)
    if len(blocks) != 2:
        raise AssertionError(f"expected two hex dumps, found {len(blocks)}")
    return [bytes.fromhex(block) for block in blocks]


def checksum_rules():
    match = re.search(
        r"The supplied dump is 256 bytes\. The base checksum byte is `0x([0-9a-f]+)`, "
        r"the sum of the first 128 bytes is `(\d+)`, and that sum modulo 256 is `(\d+)`\. "
        r"The extension checksum byte is `0x([0-9a-f]+)`, the sum of the second 128 bytes is `(\d+)`, "
        r"and that sum modulo 256 is `(\d+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("checksum sentence was not found")
    base_hex, base_total, base_mod, ext_hex, ext_total, ext_mod = match.groups()
    return [int(base_hex, 16), int(base_total), int(base_mod), int(ext_hex, 16), int(ext_total), int(ext_mod)]


def rate_rules():
    match = re.search(
        r"4400 × 2250 × 60 is `(\d+)` Hz\. With 24-bit colour and 8b/10b encoding, the rate is `([0-9.]+)` Gbit/s\. "
        r"At 30 Hz the clock is `(\d+)` Hz and the rate is `([0-9.]+)` Gbit/s\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 4 rate sentence was not found")
    return match.groups()


def python_a():
    match = re.search(
        r"`tmds_gbps\(4400, 2250, 60\)` is `([0-9.]+)`\. "
        r"`tmds_gbps\(4400, 2250, 30\)` is `([0-9.]+)`\. "
        r"`tmds_gbps\(4400, 2250, 120\)` is `([^`]+)`\. "
        r"`frl_gbps\(1188, 8\)` is `([0-9.]+)`\. "
        r"`frl_gbps\(1188, 10\)` is `([0-9.]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Python A check-value sentence was not found")
    rate60, rate30, rate120, frl8, frl10 = match.groups()
    return [float(rate60), float(rate30), rate120, float(frl8), float(frl10)]


def python_b():
    match = re.search(
        r"`mode_support\(dump, 95\)` is `([^`]+)`\. "
        r"`mode_support\(dump, 97\)` is `([^`]+)`\. "
        r"`mode_support\(dump, 118\)` is `([^`]+)`\. "
        r"On the comparison dump, `mode_support\(other, 118\)` is `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Python B check-value sentence was not found")
    return match.groups()


def tmds_gbps(htotal, vtotal, refresh):
    rate = round(htotal * vtotal * refresh * 30 / 1_000_000_000, 2)
    if rate > 18:
        return "not TMDS"
    return rate


def frl_gbps(pixel_clock_mhz, bits):
    return round(pixel_clock_mhz * bits * 3 * 18 / 16 / 1000, 3)


def forum_code(edid):
    marker = bytes.fromhex("d85dc4")
    index = edid.find(marker)
    if index < 0:
        return None
    # OUI, version, max TMDS, flags, then the Max FRL byte.
    return edid[index + 6] >> 4


def starter_payload(refresh):
    return round(3840 * 2160 * refresh * 24 / 1_000_000_000, 2)


def data_blocks(edid):
    start = 128 + 4
    end = 128 + edid[128 + 2]
    blocks = []
    offset = start
    while offset < end:
        header = edid[offset]
        tag = header >> 5
        length = header & 0x1F
        payload = edid[offset + 1 : offset + 1 + length]
        blocks.append((tag, payload))
        offset += 1 + length
    return blocks


def mode_support(edid, vic):
    video = False
    chroma = False
    for tag, payload in data_blocks(edid):
        if tag == 2:
            video = video or any((byte & 0x7F) == vic for byte in payload)
        if tag == 7 and payload and payload[0] == 0x0E:
            chroma = chroma or any((byte & 0x7F) == vic for byte in payload[1:])
    if video:
        return "video"
    if chroma:
        return "420"
    return "absent"


def check_time():
    rows = []
    for line in BRIEF.splitlines():
        if line.startswith("| ") and not line.startswith("| ---") and "Minutes" not in line:
            cells = [cell.strip().replace("*", "") for cell in line.strip("|").split("|")]
            if len(cells) == 9 and cells[0] not in {"Section", "Sum"}:
                try:
                    rows.append([float(cells[i].replace(",", "")) for i in range(1, 9)])
                except ValueError:
                    pass
    if len(rows) != 10:
        raise AssertionError(f"expected 10 section rows, found {len(rows)}")
    words = sum(row[0] for row in rows)
    code = sum(row[1] for row in rows)
    runs = sum(row[2] for row in rows)
    labs = sum(row[3] for row in rows)
    py = sum(row[4] for row in rows)
    term = sum(row[5] for row in rows)
    questions = sum(row[6] for row in rows)
    minutes = sum(row[7] for row in rows)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + questions
    assert words == 12600, words
    assert code == 48, code
    assert labs == 9
    assert py == 2
    assert term == 5
    assert questions == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 175) < 0.01, minutes
    for row in rows:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)
    require("63 + 8 + 2 + 45 + 24 + 25 + 8 = 175 minutes")
    require("New chapter. Planned time: **175 minutes**")


def main():
    require("# Research brief: TV and HDMI")
    require("The chapter title is **TV and HDMI**")
    require("This is a **new chapter**")
    require("`data/base/` has no `hdmi.json`")
    require("Why won't this TV show 4K at 120 Hz with HDR?")
    require("High Speed HDMI Cable: up to 10.2 Gbit/s")
    require("Premium High Speed HDMI Cable: certified for 4K up to 18 Gbit/s")
    require("Ultra High Speed HDMI Cable: up to 48 Gbit/s")
    require("11.944")
    require("32.076")
    require("40.095")
    require("4K120 is not a TMDS mode")
    require("0x62")
    require("0x10")
    require("FRL code 5")
    require("Input Signal Plus")
    require("HDR10+")
    require("Dolby Vision")
    require("Lab 9 — Software, picture mode and the input setting")
    if "35.64" in BRIEF:
        raise AssertionError("brief still contains the TMDS figure 35.64")
    require("wait 15 seconds")
    require("SMPTE ST 2084")
    require("Hybrid Log-Gamma")
    require("HDCP protects high-value digital motion pictures")
    require("Lab 4 — Why 4K60 needs 18 Gbit/s (build)")

    clock60, rate60, clock30, rate30 = rate_rules()
    assert 4400 * 2250 * 60 == int(clock60) == 594000000
    assert 4400 * 2250 * 30 == int(clock30) == 297000000
    assert tmds_gbps(4400, 2250, 60) == float(rate60) == 17.82
    assert tmds_gbps(4400, 2250, 30) == float(rate30) == 8.91
    assert tmds_gbps(4400, 2250, 120) == "not TMDS"
    assert frl_gbps(1188, 8) == 32.076
    assert frl_gbps(1188, 10) == 40.095
    assert round(3840 * 2160 * 60 * 24 / 1_000_000_000, 3) == 11.944

    stated = python_a()
    actual = [
        tmds_gbps(4400, 2250, 60),
        tmds_gbps(4400, 2250, 30),
        tmds_gbps(4400, 2250, 120),
        frl_gbps(1188, 8),
        frl_gbps(1188, 10),
    ]
    assert actual == stated, (actual, stated)
    assert starter_payload(60) == 11.94
    require("For refresh 120 the starter returns a TMDS rate. That mode is not TMDS.")

    dump, other = dumps()
    assert len(dump) == 256 and len(other) == 256
    assert hashlib.sha256(dump).hexdigest() == "194451a8d90a2ed97089cdfc1cfad4259ac4563328e9ddb04750c61dcb5778a4"
    assert hashlib.sha256(other).hexdigest() == "d0a6ea740d3c21fe015a74821d3fbfc3aa48deda083b692d6c8faa797f0d7b64"
    assert dump[:8] == bytes.fromhex("00ffffffffffff00")

    base_sum, base_total, base_mod, ext_sum, ext_total, ext_mod = checksum_rules()
    assert dump[127] == base_sum == 0x62
    assert sum(dump[:128]) == base_total == 10240
    assert sum(dump[:128]) % 256 == base_mod == 0
    assert dump[255] == ext_sum == 0x10
    assert sum(dump[128:]) == ext_total == 6656
    assert sum(dump[128:]) % 256 == ext_mod == 0

    hactive = dump[56] + ((dump[58] & 0xF0) << 4)
    hblank = dump[57] + ((dump[58] & 0x0F) << 8)
    vactive = dump[59] + ((dump[61] & 0xF0) << 4)
    vblank = dump[60] + ((dump[61] & 0x0F) << 8)
    pixel_clock = (dump[54] + (dump[55] << 8)) * 10000
    assert (hactive + hblank, vactive + vblank, pixel_clock) == (4400, 2250, 297000000)

    video95, video97, video118, other118 = python_b()
    assert mode_support(dump, 95) == video95 == "video"
    assert mode_support(dump, 97) == video97 == "420"
    assert mode_support(dump, 118) == video118 == "absent"
    assert mode_support(other, 118) == other118 == "video"
    assert forum_code(dump) is None
    assert forum_code(other) == 5
    assert other[other.find(bytes.fromhex("d85dc4")) + 6] == 0x59
    assert mode_support(dump, 97) != "absent"

    # HDR static metadata extended tag 0x06, EOTF byte includes PQ and HLG.
    hdr = [payload for tag, payload in data_blocks(dump) if tag == 7 and payload and payload[0] == 0x06]
    assert hdr, "HDR block missing"
    assert hdr[0][1] & 0x04 and hdr[0][1] & 0x08

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
