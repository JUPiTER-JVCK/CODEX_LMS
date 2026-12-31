"""Build and verify two NTFS cut-outs from a 4 MiB mkntfs volume: 512-byte VBR (offset 0) and 1,024-byte $MFT record #0 (offset 16,384)."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import NTFS_BOOT, NTFS_MFT0
from research_model import Sample, finish_samples, require

FIXED_FILETIME = 133801632000000000  # 2025-01-01 00:00:00 UTC
FIXED_SERIAL = 0x123456789ABCDEF0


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
    s.add("hdr", "Sectors per track / heads", "0 / 0", "Legacy BIOS geometry (0 on an unpartitioned image file).", b[24:28])
    s.add("len", "Hidden sectors", "0", "Sectors before this partition.", b[28:32])
    s.add("gap", "Unused / drive signature", "00 00 00 00 80 00 80 00", "Unused fields and Windows NT signature.", b[32:40])

    s.group("NTFS extended BPB")
    s.add("len", "Total sectors", "8,191 (4 MiB - 1 sector)", "64-bit sector count (excludes backup VBR at last sector).", b[40:48])
    s.add("hdr", "$MFT cluster number", "LCN 4 (offset 16,384)", "Starting logical cluster of the Master File Table.", b[48:56])
    s.add("hdr", "$MFTMirr cluster number", "LCN 511", "Starting logical cluster of the backup MFT mirror.", b[56:64])
    s.add("len", "Clusters per MFT record", "-10 (0xF6 -> 1,024 bytes)", "Negative signed byte means 2 to the power of |n| bytes (2 to the power of 10 = 1,024 B).", b[64:68])
    s.add("len", "Clusters per index buffer", "1 cluster (4,096 bytes)", "Positive byte gives cluster count for index allocation blocks.", b[68:72])
    s.add("hdr", "Volume serial number", "0x123456789ABCDEF0", "64-bit volume serial number.", b[72:80])

    s.group("Boot code and signature")
    s.add("gap", "Checksum and boot code", "430 zero bytes",
          "Unused 4-byte checksum field and 426-byte boot code area; both are zero in this sample, which contains no executable code.", b[80:510])
    s.add("sig", "Boot signature", "0x55 0xAA", "End-of-sector signature (0xAA55).", b[510:512])

    s.step("Volume Boot Record header", "Sector 0 begins with EB 52 90 and the 8-byte ASCII OEM ID 'NTFS    '.")
    s.step("BIOS Parameter Block", "Bytes 11–39 set 512-byte sectors and 8 sectors per cluster (4 KiB clusters).")
    s.step("NTFS extended BPB", "Bytes 40–79 point to $MFT at LCN 4 (byte offset 16,384), $MFTMirr at LCN 511, 1,024-byte MFT records (-10) and serial 0x123456789ABCDEF0.")
    s.step("Boot code and signature", "Bytes 80–511 hold the zeroed 4-byte checksum field and 426-byte boot code area (no executable code in this sample), ending with the 0x55 0xAA boot signature.")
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
    s.add("len", "Used and allocated size", "408 / 1,024 bytes", "Logical bytes used and total record size.", b[24:32])
    s.add("hdr", "Base record and next attr ID", "base 0, next ID 4", "Base MFT reference (0 = primary record) and next attribute ID.", b[32:44])
    s.add("hdr", "MFT record number", "0 ($MFT)", "32-bit MFT entry index (0 is $MFT itself).", b[44:48])
    s.add("hdr", "Update Sequence Array (USA)", "USN 0x0002, originals 0000 0000",
          "2-byte sequence number plus saved end-of-sector words for bytes 510–511 and 1022–1023, padded to 8 bytes.", b[48:56])

    s.group("Attributes ($STANDARD_INFORMATION, $FILE_NAME, $DATA, $BITMAP)")
    s.add("dat", "$STANDARD_INFORMATION (0x10)", "96 bytes (resident, 72 B value)",
          "Timestamps (2025-01-01 UTC), DOS flags (Hidden | System = 0x06) and Security ID 256.", b[56:152])
    s.add("dat", "$FILE_NAME (0x30)", "104 bytes (resident, '$MFT')",
          "Parent MFT ref 5 (root, seq 5), timestamps, sizes (28,672 B allocated / 27,648 B actual) and UTF-16LE name '$MFT'.", b[152:256])
    s.add("dat", "$DATA (0x80)", "72 bytes (non-resident, run 11 07 04 00)",
          "Non-resident data attribute with runlist encoding 7 clusters starting at LCN 4 (28,672 B allocated, 27,648 B actual = 27 MFT records).", b[256:328])
    s.add("dat", "$BITMAP (0xB0)", "72 bytes (non-resident, run 11 01 02 00)",
          "Non-resident MFT allocation bitmap in cluster 2 (4,096 B allocated, 8 B actual); begins ff ff 00 07, marking records 0–15 and 24–26 in use.", b[328:400])
    s.add("sig", "Attribute end marker", "0xFFFFFFFF", "End-of-attributes sentinel plus 4-byte alignment padding.", b[400:408])

    s.group("Unused record space and USA fixups")
    s.add("gap", "Unused space (sector 0)", "102 zero bytes", "Unused bytes before sector 0 fixup.", b[408:510])
    s.add("hdr", "Sector 0 USA fixup", "0x0002", "Matches USN 0x0002 to detect torn 512-byte sector writes.", b[510:512])
    s.add("gap", "Unused space (sector 1)", "510 zero bytes", "Unused bytes before sector 1 fixup.", b[512:1022])
    s.add("hdr", "Sector 1 USA fixup", "0x0002", "Matches USN 0x0002 to detect torn 512-byte sector writes.", b[1022:1024])

    s.step("MFT record header (original offset 16,384)",
           "Record #0 ($MFT, stored at byte offset 16,384 in the full 4 MiB image) opens with 'FILE', USA at offset 48 (USN 0x0002) and IN_USE flag 0x0001.")
    s.step("Attributes ($STANDARD_INFORMATION, $FILE_NAME, $DATA, $BITMAP)",
           "Four attributes follow in ascending type order (0x10, 0x30 '$MFT', 0x80 non-resident runlist 11 07 04 00, 0xB0 non-resident bitmap at LCN 2), ending at 0xFFFFFFFF.")
    s.step("Unused record space and USA fixups",
           "Both 512-byte sector endings (offsets 510 and 1022) store the Update Sequence Number 0x0002; readers check them against the USA sequence word before restoring the saved bytes.")
    return s


def build_verified_volume(img_path: Path):
    """Create a 4 MiB NTFS image file with mkntfs and pin its serial number and timestamps."""
    with img_path.open("wb") as f:
        f.truncate(4 * 1024 * 1024)
    subprocess.run(
        ["mkntfs", "-F", "-Q", "-s", "512", "-c", "4096", "-L", "CODEXNTFS", str(img_path)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    img = bytearray(img_path.read_bytes())
    mft_off = 4 * 4096
    orig_ft, = struct.unpack_from("<Q", img, mft_off + 56 + 24)
    fixed_ft_bytes = struct.pack("<Q", FIXED_FILETIME)
    for delta_sec in range(-2, 3):
        target = struct.pack("<Q", orig_ft + delta_sec * 10_000_000)
        pos = 0
        while True:
            idx = img.find(target, pos)
            if idx < 0:
                break
            img[idx:idx + 8] = fixed_ft_bytes
            pos = idx + 8
    struct.pack_into("<Q", img, 72, FIXED_SERIAL)
    img[80:510] = bytes(430)
    img[-512:] = img[:512]
    mftmirr_off = 511 * 4096
    img[mftmirr_off:mftmirr_off + 4096] = img[mft_off:mft_off + 4096]
    img_path.write_bytes(img)
    return img


def verify(boot, mft0):
    vb, m0 = bytes(boot.data), bytes(mft0.data)
    require(len(vb) == 512 and vb[3:11] == b"NTFS    " and vb[80:510] == bytes(430) and vb[510:512] == b"\x55\xaa", "Bad NTFS VBR")
    require(len(m0) == 1024 and m0[:4] == b"FILE" and m0[510:512] == b"\x02\x00" and m0[1022:1024] == b"\x02\x00",
            "Bad NTFS MFT record")
    bps, spc = struct.unpack_from("<HB", vb, 11)
    tot_sec, mft_lcn, mirr_lcn = struct.unpack_from("<QQQ", vb, 40)
    require((bps, spc, tot_sec, mft_lcn, mirr_lcn) == (512, 8, 8191, 4, 511), "NTFS geometry mismatch")

    if shutil.which("mkntfs"):
        with tempfile.TemporaryDirectory() as td:
            img_path = Path(td) / "ntfs.img"
            img = build_verified_volume(img_path)
            require(bytes(img[:512]) == vb and bytes(img[-512:]) == vb, "VBR or backup VBR cut-out does not match mkntfs volume")
            require(bytes(img[mft_lcn * spc * bps:mft_lcn * spc * bps + 1024]) == m0,
                    "MFT0 cut-out does not match mkntfs volume")
            require(bytes(img[mft_lcn * spc * bps:mft_lcn * spc * bps + 4096])
                    == bytes(img[mirr_lcn * spc * bps:mirr_lcn * spc * bps + 4096]),
                    "$MFT and $MFTMirr first 4 records differ")
            require(bytes(img[2 * 4096:2 * 4096 + 4]) == b"\xff\xff\x00\x07",
                    "Unexpected $MFT bitmap prefix in cluster 2")
            if shutil.which("ntfsinfo"):
                res = subprocess.run(["ntfsinfo", "-m", str(img_path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
                require("Volume Name: CODEXNTFS" in res.stdout and "LCN of Data Attribute for FILE_MFT: 4" in res.stdout
                        and "LCN of Data Attribute for File_MFTMirr: 511" in res.stdout,
                        f"Unexpected ntfsinfo -m output: {res.stdout}")
                print("PASS ntfsinfo -m (ntfs-3g)", file=sys.stderr)
            else:
                print("SKIP ntfsinfo: command not installed", file=sys.stderr)
            if shutil.which("fsstat"):
                res = subprocess.run(["fsstat", str(img_path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
                require("File System Type: NTFS" in res.stdout and "CODEXNTFS" in res.stdout
                        and "123456789ABCDEF0" in res.stdout and "First Cluster of MFT Mirror: 511" in res.stdout,
                        f"Unexpected fsstat output: {res.stdout}")
                print("PASS fsstat (Sleuth Kit)", file=sys.stderr)
            else:
                print("SKIP fsstat: command not installed", file=sys.stderr)
            if shutil.which("istat"):
                res = subprocess.run(["istat", str(img_path), "0"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
                require("Name: $MFT" in res.stdout and "Entry: 0" in res.stdout
                        and "Non-Resident   size: 8" in res.stdout and "2025-01-01 00:00:00" in res.stdout,
                        f"Unexpected istat output: {res.stdout}")
                print("PASS istat (Sleuth Kit)", file=sys.stderr)
            else:
                print("SKIP istat: command not installed", file=sys.stderr)
    else:
        print("SKIP mkntfs: command not installed", file=sys.stderr)


if __name__ == "__main__":
    boot = make_boot()
    mft0 = make_mft0()
    verify(boot, mft0)
    finish_samples(__file__, [("sample", boot), ("mft0", mft0)])
