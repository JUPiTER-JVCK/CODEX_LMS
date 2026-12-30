"""Build and verify two NTFS cut-outs: 512-byte VBR (offset 0) and 1,024-byte $MFT record #0 (offset 16,384)."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import NTFS_BOOT, NTFS_MFT0
from research_model import Sample, finish_samples, require


def make_boot():
    b = NTFS_BOOT
    s = Sample("sample_ntfs_boot.bin", "ntfs")

    s.group("Volume Boot Record header")
    s.add("hdr", "Jump instruction", "EB 52 90", "x86 jump over the BIOS Parameter Block.", b[0:3])
    s.add("sig", "OEM ID", "NTFS    ", "8-byte ASCII signature ('NTFS' + 4 spaces).", b[3:11])

    s.group("BIOS Parameter Block")
    s.add("len", "Bytes per sector", "512 bytes", "Logical sector size.", b[11:13])
    s.add("len", "Sectors per cluster", "8 sectors (4 KiB)", "Cluster size = 4,096 bytes.", b[13:14])
    s.add("gap", "Reserved / unused FAT fields", "7 zero bytes", "Must be zero on NTFS.", b[14:21])
    s.add("hdr", "Media descriptor", "0xF8 (fixed disk)", "Media type byte.", b[21:22])
    s.add("gap", "Unused FAT16 sectors/FAT", "2 zero bytes", "Always zero on NTFS.", b[22:24])
    s.add("hdr", "Sectors per track / heads", "63 / 255", "Legacy BIOS geometry.", b[24:28])
    s.add("len", "Hidden sectors", "0", "Sectors before this partition.", b[28:32])
    s.add("gap", "Unused / drive signature", "00 00 00 00 80 00 80 00", "Unused fields and Windows NT signature.", b[32:40])

    s.group("NTFS extended BPB")
    s.add("len", "Total sectors", "8,191 (4 MiB - 1 sector)", "64-bit sector count (excludes backup VBR at last sector).", b[40:48])
    s.add("hdr", "$MFT cluster number", "LCN 4 (offset 16,384)", "Starting logical cluster of the Master File Table.", b[48:56])
    s.add("hdr", "$MFTMirr cluster number", "LCN 512", "Starting logical cluster of the backup MFT mirror.", b[56:64])
    s.add("len", "Clusters per MFT record", "-10 (0xF6 -> 1,024 bytes)", "Negative signed byte means 2 to the power of |n| bytes (2 to the power of 10 = 1,024 B).", b[64:68])
    s.add("len", "Clusters per index buffer", "1 cluster (4,096 bytes)", "Positive byte gives cluster count for index allocation blocks.", b[68:72])
    s.add("hdr", "Volume serial number", "0x123456789ABCDEF0", "64-bit volume serial number.", b[72:80])

    s.group("Boot code and signature")
    s.add("gap", "Checksum and boot code", "430 zero bytes", "Unused checksum field and empty bootstrap area.", b[80:510])
    s.add("sig", "Boot signature", "0x55 0xAA", "End-of-sector signature (0xAA55).", b[510:512])

    s.step("Volume Boot Record header", "Sector 0 begins with EB 52 90 and the 8-byte ASCII OEM ID 'NTFS    '.")
    s.step("BIOS Parameter Block", "Bytes 11–39 set 512-byte sectors and 8 sectors per cluster (4 KiB clusters).")
    s.step("NTFS extended BPB", "Bytes 40–79 point to $MFT at LCN 4 (byte offset 16,384), $MFTMirr at LCN 512, 1,024-byte MFT records (-10) and serial 0x123456789ABCDEF0.")
    s.step("Boot code and signature", "Bytes 80–511 end with the 0x55 0xAA boot signature.")
    return s


def make_mft0():
    b = NTFS_MFT0
    s = Sample("sample_ntfs_mft0.bin", "ntfs")

    s.group("MFT record header (original offset 16,384)")
    s.add("sig", "Record signature", "FILE", "4-byte ASCII signature for an MFT file record.", b[0:4])
    s.add("hdr", "USA offset and count", "offset 48, 3 entries", "Update Sequence Array location and entry count (USN + 2 sectors).", b[4:8])
    s.add("hdr", "$LogFile sequence number", "0", "64-bit NTFS journal LSN.", b[8:16])
    s.add("hdr", "Sequence and link count", "seq 1, links 1", "Record reuse sequence number and hard-link count.", b[16:20])
    s.add("hdr", "First attribute offset and flags", "offset 56, flags 0x0001 (IN_USE)", "Start of attribute list and record status flags.", b[20:24])
    s.add("len", "Used and allocated size", "344 / 1,024 bytes", "Logical bytes used and total record size.", b[24:32])
    s.add("hdr", "Base record and next attr ID", "base 0, next ID 4", "Base MFT reference (0 = primary record) and next attribute ID.", b[32:44])
    s.add("hdr", "MFT record number", "0 ($MFT)", "32-bit MFT entry index (0 is $MFT itself).", b[44:48])
    s.add("hdr", "Update Sequence Array (USA)", "USN 0x0001, originals 0000 0000",
          "2-byte sequence number plus saved end-of-sector words for bytes 510–511 and 1022–1023, padded to 8 bytes.", b[48:56])

    s.group("Attributes ($STANDARD_INFORMATION, $FILE_NAME, $DATA, $BITMAP)")
    s.add("dat", "$STANDARD_INFORMATION (0x10)", "72 bytes (resident)",
          "Timestamps (2025-01-01 UTC) and DOS flags (Hidden | System = 0x06).", b[56:128])
    s.add("dat", "$FILE_NAME (0x30)", "104 bytes (resident, '$MFT')",
          "Parent MFT ref 5 (root), timestamps, sizes (16,384 B) and UTF-16LE name '$MFT'.", b[128:232])
    s.add("dat", "$DATA (0x80)", "72 bytes (non-resident, run 11 04 04 00)",
          "Non-resident data attribute with runlist encoding 4 clusters starting at LCN 4 (16,384 B).", b[232:304])
    s.add("dat", "$BITMAP (0xB0)", "32 bytes (resident, 0x49)",
          "Resident MFT allocation bitmap marking entries 0, 3 and 6 in use.", b[304:336])
    s.add("sig", "Attribute end marker", "0xFFFFFFFF", "End-of-attributes sentinel plus 4-byte alignment padding.", b[336:344])

    s.group("Unused record space and USA fixups")
    s.add("gap", "Unused space (sector 0)", "166 zero bytes", "Unused bytes before sector 0 fixup.", b[344:510])
    s.add("hdr", "Sector 0 USA fixup", "0x0001", "Matches USN 0x0001 to detect torn 512-byte sector writes.", b[510:512])
    s.add("gap", "Unused space (sector 1)", "510 zero bytes", "Unused bytes before sector 1 fixup.", b[512:1022])
    s.add("hdr", "Sector 1 USA fixup", "0x0001", "Matches USN 0x0001 to detect torn 512-byte sector writes.", b[1022:1024])

    s.step("MFT record header (original offset 16,384)",
           "Record #0 ($MFT, stored at byte offset 16,384 in the full 4 MiB image) opens with 'FILE', USA at offset 48 and IN_USE flag 0x0001.")
    s.step("Attributes ($STANDARD_INFORMATION, $FILE_NAME, $DATA, $BITMAP)",
           "Four attributes follow in ascending type order (0x10, 0x30 '$MFT', 0x80 non-resident runlist 11 04 04 00, 0xB0 bitmap), ending at 0xFFFFFFFF.")
    s.step("Unused record space and USA fixups",
           "Both 512-byte sector endings (offsets 510 and 1022) store the Update Sequence Number 0x0001 to catch torn writes.")
    return s


def verify(boot, mft0):
    vb, m0 = bytes(boot.data), bytes(mft0.data)
    require(len(vb) == 512 and vb[3:11] == b"NTFS    " and vb[510:512] == b"\x55\xaa", "Bad NTFS VBR")
    require(len(m0) == 1024 and m0[:4] == b"FILE" and m0[510:512] == b"\x01\x00" and m0[1022:1024] == b"\x01\x00",
            "Bad NTFS MFT record")
    bps, spc = struct.unpack_from("<HB", vb, 11)
    tot_sec, mft_lcn, mirr_lcn = struct.unpack_from("<QQQ", vb, 40)
    require((bps, spc, tot_sec, mft_lcn, mirr_lcn) == (512, 8, 8191, 4, 512), "NTFS geometry mismatch")

    ft = (1735689600 + 11644473600) * 10_000_000

    def res_attr(atype, aid, content):
        total = (24 + len(content) + 7) & ~7
        buf = bytearray(total)
        struct.pack_into("<IIBBHHH", buf, 0, atype, total, 0, 0, 0, 0, aid)
        struct.pack_into("<IHBB", buf, 16, len(content), 24, 0, 0)
        buf[24:24 + len(content)] = content
        return bytes(buf)

    def nr_attr(atype, aid, sv, ev, runs, asz, rsz):
        total = (64 + len(runs) + 7) & ~7
        buf = bytearray(total)
        struct.pack_into("<IIBBHHH", buf, 0, atype, total, 1, 0, 0, 0, aid)
        struct.pack_into("<QQHHIQQQ", buf, 16, sv, ev, 64, 0, 0, asz, rsz, rsz)
        buf[64:64 + len(runs)] = runs
        return bytes(buf)

    def rec(num, seq, attrs):
        r = bytearray(1024)
        r[0:4] = b"FILE"
        struct.pack_into("<HH", r, 4, 48, 3)
        struct.pack_into("<HH", r, 16, seq, 1)
        struct.pack_into("<HH", r, 20, 56, 1)
        pos = 56
        for a in attrs:
            r[pos:pos + len(a)] = a
            pos += len(a)
        struct.pack_into("<I", r, pos, 0xFFFFFFFF)
        pos = (pos + 4 + 7) & ~7
        struct.pack_into("<II", r, 24, pos, 1024)
        struct.pack_into("<H", r, 40, len(attrs))
        struct.pack_into("<I", r, 44, num)
        struct.pack_into("<HHH", r, 48, 1, 0, 0)
        struct.pack_into("<H", r, 510, 1)
        struct.pack_into("<H", r, 1022, 1)
        return bytes(r)

    si = struct.pack("<QQQQIII", ft, ft, ft, ft, 0x06, 0, 0).ljust(48, b"\x00")
    mft3 = rec(3, 3, [res_attr(0x10, 0, si), res_attr(0x60, 1, "CODEXNTFS".encode("utf-16le")),
                      res_attr(0x70, 2, struct.pack("<QBBH", 0, 3, 1, 0))])
    fn_bm = struct.pack("<QQQQQQQIIBB", 5 | (5 << 48), ft, ft, ft, ft, 4096, 128, 0x06, 0, 7, 3) + "$Bitmap".encode("utf-16le")
    mft6 = rec(6, 6, [res_attr(0x10, 0, si), res_attr(0x30, 1, fn_bm),
                      nr_attr(0x80, 2, 0, 0, bytes([0x11, 0x01, 0x08, 0x00]), 4096, 128)])
    clus_bm = bytearray(4096)
    for c in (0, 4, 5, 6, 7, 8, 512):
        clus_bm[c // 8] |= 1 << (c % 8)

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / "ntfs.img"
        with img.open("wb") as f:
            f.truncate((tot_sec + 1) * bps)
            f.seek(0)
            f.write(vb)
            f.seek(tot_sec * bps)
            f.write(vb)
            f.seek(mft_lcn * spc * bps)
            f.write(m0)
            f.seek(mft_lcn * spc * bps + 3 * 1024)
            f.write(mft3)
            f.seek(mft_lcn * spc * bps + 6 * 1024)
            f.write(mft6)
            f.seek(8 * spc * bps)
            f.write(clus_bm)
            f.seek(mirr_lcn * spc * bps)
            f.write(m0)
        if shutil.which("fsstat"):
            res = subprocess.run(["fsstat", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("File System Type: NTFS" in res.stdout and "CODEXNTFS" in res.stdout, "Unexpected fsstat output")
            print("PASS fsstat (Sleuth Kit)", file=sys.stderr)
        else:
            print("SKIP fsstat: command not installed", file=sys.stderr)
        if shutil.which("istat"):
            res = subprocess.run(["istat", str(img), "0"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("Name: $MFT" in res.stdout and "Entry: 0" in res.stdout, "Unexpected istat output")
            print("PASS istat (Sleuth Kit)", file=sys.stderr)
        else:
            print("SKIP istat: command not installed", file=sys.stderr)


if __name__ == "__main__":
    boot = make_boot()
    mft0 = make_mft0()
    verify(boot, mft0)
    finish_samples(__file__, [("sample", boot), ("mft0", mft0)])
