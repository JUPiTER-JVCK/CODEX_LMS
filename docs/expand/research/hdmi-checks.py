#!/usr/bin/env python3
"""Check the exact examples written in hdmi.md."""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("hdmi.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def payload_gbps(width, height, refresh, bits):
    return round(width * height * refresh * bits / 1_000_000_000, 3)


def starter_payload(width, height, refresh, bits):
    return round(width * height * bits / 1_000_000_000, 3)


def payload_cases():
    match = re.search(
        r"`payload_gbps\(1920, 1080, 60, 24\)` is `([0-9.]+)`\. "
        r"`payload_gbps\(1920, 1080, 60, 30\)` is `([0-9.]+)`\. "
        r"`payload_gbps\(3840, 2160, 60, 24\)` is `([0-9.]+)`\. "
        r"`payload_gbps\(3840, 2160, 120, 24\)` is `([0-9.]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("payload check-value sentence was not found")
    return [float(item) for item in match.groups()]


def edid_rules():
    match = re.search(
        r"[Tt]he fixture is 128 bytes\. The header is `([0-9a-f]+)`\. The checksum byte is `(\d+)`\. "
        r"The sum of all 128 bytes is `(\d+)`, and that sum modulo 256 is `(\d+)`\. "
        r"Changing byte 56 makes the sum modulo 256 equal to `(\d+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 5 rules sentence was not found")
    return match.groups()


def fixture():
    block = bytearray(128)
    block[0:8] = bytes.fromhex("00ffffffffffff00")
    block[18] = 1
    block[19] = 4
    block[20] = 0x80
    block[54] = 14850 & 0xFF
    block[55] = (14850 >> 8) & 0xFF
    block[56] = 1920 & 0xFF
    block[58] = 1080 & 0xFF
    block[127] = (256 - (sum(block[:127]) % 256)) % 256
    return block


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
    assert words == 11000, words
    assert code == 48, code
    assert labs == 8
    assert py == 2
    assert term == 5
    assert questions == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 162) < 0.01, minutes
    for row in rows:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)
    require("55 + 8 + 2 + 40 + 24 + 25 + 8 = 162 minutes")
    require("New chapter. Planned time: **162 minutes**")


def main():
    require("This is a **new chapter**")
    require("`data/base/` has no `hdmi.json`")
    require("`data/base/files.json`")
    require("High Speed is up to `10.2` Gbit/s")
    require("Premium High Speed is up to `18` Gbit/s")
    require("Ultra High Speed is up to `48` Gbit/s")
    require("Ultra96 is up to `96` Gbit/s")
    require("wait 15 seconds")
    require("2,985,984,000")
    require("11,943,936,000")
    require("23,887,872,000")

    stated = payload_cases()
    actual = [
        payload_gbps(1920, 1080, 60, 24),
        payload_gbps(1920, 1080, 60, 30),
        payload_gbps(3840, 2160, 60, 24),
        payload_gbps(3840, 2160, 120, 24),
    ]
    assert actual == stated, (actual, stated)
    assert 1920 * 1080 * 60 * 24 == 2985984000
    assert starter_payload(1920, 1080, 60, 24) == 0.050
    require("returns `0.050`, not `2.986`")

    header, checksum, total, modulo, changed = edid_rules()
    require("Changing byte 56 makes the sum modulo 256 equal to `1`.")
    if BRIEF.count("Changing byte 56 makes the sum modulo 256 equal to `1`.") != 2:
        raise AssertionError("the changed-checksum sentence must appear in the research note and in Lab 5")
    if "Changing byte 56 makes the sum modulo 256 equal to `0`." in BRIEF:
        raise AssertionError("brief says the changed block still sums to a multiple of 256")
    block = fixture()
    assert len(block) == 128
    assert block[:8].hex() == header == "00ffffffffffff00"
    assert block[127] == int(checksum) == 141
    assert sum(block) == int(total) == 2048
    assert sum(block) % 256 == int(modulo) == 0
    bad = bytearray(block)
    bad[56] ^= 1
    assert sum(bad) % 256 == int(changed) == 1

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
