"""Build and verify a complete 1,024-byte Fixed Virtual Hard Disk (VHD) image."""

import datetime
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import VHD
from research_model import Sample, require

VHD_EPOCH = datetime.datetime(2000, 1, 1, tzinfo=datetime.timezone.utc)


def make_sample():
    b = VHD
    ts, = struct.unpack_from(">I", b, 512 + 24)
    ts_dt = VHD_EPOCH + datetime.timedelta(seconds=ts)
    ts_str = ts_dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    chk, = struct.unpack_from(">I", b, 512 + 64)

    s = Sample("sample.vhd", "vhd")

    s.group("Virtual disk payload (sector 0)")
    s.add("str", "Sector 0 text", "CODEX_LMS VHD FIXED SAMPLE SECTOR",
          "Sample ASCII payload inside the single 512-byte virtual sector.", b[0:33])
    s.add("gap", "Sector 0 padding", "479 zero bytes", "Remainder of the 512-byte virtual disk sector.", b[33:512])

    s.group("VHD footer (bytes 512–1023, big-endian)")
    s.add("sig", "Cookie", "conectix", "8-byte ASCII signature identifying a VHD footer.", b[512:520])
    s.add("hdr", "Features", "0x00000002 (Reserved)", "Feature bitmask (bit 1 is always set).", b[520:524])
    s.add("hdr", "File Format Version", "1.0 (0x00010000)", "Major 1, minor 0 VHD format version.", b[524:528])
    s.add("len", "Data Offset", "0xFFFFFFFFFFFFFFFF (-1)", "Fixed VHD has no dynamic header; dynamic VHDs store offset 512.", b[528:536])
    s.add("hdr", "Time Stamp", f"{ts:,} ({ts_str})", "Seconds since 2000-01-01 00:00:00 UTC.", b[536:540])
    s.add("str", "Creator Application", "codx", "4-byte ASCII creator identifier.", b[540:544])
    s.add("hdr", "Creator Version", "1.0 (0x00010000)", "Creator tool version number.", b[544:548])
    s.add("str", "Creator Host OS", "Wi2k (Windows)", "4-byte host OS tag ('Wi2k' or 'Mac ').", b[548:552])
    s.add("len", "Original Size", "512 bytes", "Big-endian uint64 original virtual disk size.", b[552:560])
    s.add("len", "Current Size", "512 bytes", "Big-endian uint64 current virtual disk size.", b[560:568])
    s.add("hdr", "Disk Geometry (CHS)", "C=1, H=1, S=1", "2-byte cylinders, 1-byte heads, 1-byte sectors/track.", b[568:572])
    s.add("hdr", "Disk Type", "2 (Fixed hard disk)", "2 = Fixed, 3 = Dynamic, 4 = Differencing.", b[572:576])
    s.add("chk", "Checksum", f"0x{chk:08X}", "One's-complement sum of all footer bytes with this field zeroed.", b[576:580])
    s.add("hdr", "Unique ID", "12345678-9abc-def0-1234-56789abcdef0", "16-byte UUID identifying the virtual disk.", b[580:596])
    s.add("hdr", "Saved State", "0 (not in saved state)", "1 if the virtual machine is in a saved state.", b[596:597])
    s.add("gap", "Reserved", "427 zero bytes", "Zero padding completing the 512-byte VHD footer.", b[597:1024])

    s.step("Virtual disk payload (sector 0)",
           "A fixed VHD starts directly with raw virtual disk sectors (here one 512-byte sector containing 'CODEX_LMS VHD FIXED SAMPLE SECTOR').")
    s.step("VHD footer (bytes 512–1023, big-endian)",
           f"The trailing 512-byte big-endian footer opens with 'conectix', marks Disk Type 2 (Fixed), records timestamp {ts:,} ({ts_str}), 512-byte virtual size and one's-complement checksum 0x{chk:08X}.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 1024, "VHD sample must be 1024 bytes")
    footer = bytearray(b[512:1024])
    require(footer[0:8] == b"conectix", "Bad VHD cookie")
    ts, = struct.unpack_from(">I", footer, 24)
    ts_dt = VHD_EPOCH + datetime.timedelta(seconds=ts)
    require(ts == 789_004_800 and ts_dt == datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc),
            f"VHD timestamp must be 2025-01-01 UTC (789004800), got {ts} ({ts_dt})")
    stored_chk, = struct.unpack_from(">I", footer, 64)
    footer[64:68] = b"\x00\x00\x00\x00"
    calc_chk = (~sum(footer)) & 0xFFFFFFFF
    require(stored_chk == calc_chk, f"VHD checksum mismatch: {stored_chk:#x} != {calc_chk:#x}")
    orig_sz, curr_sz = struct.unpack_from(">QQ", footer, 40)
    disk_type, = struct.unpack_from(">I", footer, 60)
    require((orig_sz, curr_sz, disk_type) == (512, 512, 2), "VHD metadata mismatch")
    if shutil.which("qemu-img"):
        with tempfile.TemporaryDirectory() as td:
            vp = Path(td) / "sample.vhd"
            rp = Path(td) / "out.raw"
            vp.write_bytes(b)
            info = subprocess.run(["qemu-img", "info", "-f", "vpc", str(vp)],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("file format: vpc" in info.stdout and "512 bytes" in info.stdout, f"Unexpected qemu-img info: {info.stdout}")
            subprocess.run(["qemu-img", "convert", "-f", "vpc", "-O", "raw", str(vp), str(rp)], check=True)
            require(rp.read_bytes() == b[:512], "qemu-img extracted payload mismatch")
            print("PASS qemu-img (info + convert -f vpc)", file=sys.stderr)
    else:
        print("SKIP qemu-img: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
