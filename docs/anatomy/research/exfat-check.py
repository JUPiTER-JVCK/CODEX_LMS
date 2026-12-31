"""Build and verify a 512-byte exFAT Main Boot Sector cut-out."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import EXFAT
from research_model import Sample, require


def exfat_boot_checksum(sectors_0_to_10):
    checksum = 0
    for idx, val in enumerate(sectors_0_to_10):
        if idx in (106, 107, 112):
            continue
        checksum = (((checksum & 1) << 31) | (checksum >> 1)) + val
        checksum &= 0xFFFFFFFF
    return checksum


def exfat_table_checksum(data):
    checksum = 0
    for val in data:
        checksum = (((checksum & 1) << 31) | (checksum >> 1)) + val
        checksum &= 0xFFFFFFFF
    return checksum


def make_sample():
    b = EXFAT
    s = Sample("sample_exfat_boot.bin", "exfat")

    s.group("Boot header and FAT guard")
    s.add("hdr", "JumpBoot", "EB 76 90", "Mandatory x86 jump instruction.", b[0:3])
    s.add("sig", "FileSystemName", "EXFAT   ", "8-byte ASCII signature ('EXFAT' + 3 spaces).", b[3:11])
    s.add("gap", "MustBeZero", "53 zero bytes",
          "Covers the legacy FAT12/16/32 BPB range to help prevent older FAT drivers from mistaking the sector for a valid FAT BPB.", b[11:64])

    s.group("Volume geometry")
    s.add("len", "PartitionOffset", "0 (ignore this field)",
          "64-bit media-relative starting sector; 0 is a sentinel telling implementations to ignore this field.", b[64:72])
    s.add("len", "VolumeLength", "8,192 sectors (4 MiB)", "64-bit total sector count of the full volume.", b[72:80])
    s.add("len", "FatOffset", "Sector 24", "Sector offset of the first FAT (after Main and Backup boot regions).", b[80:84])
    s.add("len", "FatLength", "8 sectors", "Length of each FAT in sectors.", b[84:88])
    s.add("len", "ClusterHeapOffset", "Sector 32", "Sector offset where cluster 2 begins.", b[88:92])
    s.add("len", "ClusterCount", "1,020 clusters", "Total number of clusters in the cluster heap.", b[92:96])
    s.add("hdr", "FirstClusterOfRootDirectory", "Cluster 4", "First cluster of the root directory.", b[96:100])

    s.group("Volume identity and shifts")
    s.add("hdr", "VolumeSerialNumber", "0x12345678", "32-bit volume serial number.", b[100:104])
    s.add("hdr", "FileSystemRevision", "1.0 (0x0100)", "exFAT revision (minor byte 0, major byte 1).", b[104:106])
    s.add("hdr", "VolumeFlags", "0x0000", "Volume state flags (excluded from boot checksum).", b[106:108])
    s.add("len", "BytesPerSectorShift", "9 (512 bytes)", "Log2 bytes per sector (2 to the power of 9 = 512).", b[108:109])
    s.add("len", "SectorsPerClusterShift", "3 (8 sectors = 4 KiB)", "Log2 sectors per cluster (2 to the power of 3 = 8).", b[109:110])
    s.add("len", "NumberOfFats", "1 FAT", "Count of FATs (1 for standard exFAT, 2 for TexFAT).", b[110:111])
    s.add("hdr", "DriveSelect", "0x80", "Extended INT 13h drive number.", b[111:112])
    s.add("hdr", "PercentInUse", "0%", "Estimated percentage of allocated clusters (excluded from boot checksum).", b[112:113])
    s.add("gap", "Reserved", "7 zero bytes", "Reserved zero bytes.", b[113:120])

    s.group("Boot code and signature")
    s.add("gap", "BootCode", "390 bytes of 0xF4 (HLT)", "Unused BootCode filled with 0xF4 per exFAT specification Section 3.1.19.", b[120:510])
    s.add("sig", "BootSignature", "0x55 0xAA", "Mandatory 2-byte end-of-sector signature (0xAA55).", b[510:512])

    s.step("Boot header and FAT guard",
           "Bytes 0–63 open with EB 76 90, 'EXFAT   ' and 53 zero bytes that blank out the old FAT BPB area.")
    s.step("Volume geometry",
           "Bytes 64–99 define PartitionOffset (0, ignored), the 64-bit volume length (8,192 sectors = 4 MiB), FAT at sector 24, cluster heap at sector 32, 1,020 clusters and root directory at cluster 4.")
    s.step("Volume identity and shifts",
           "Bytes 100–119 store serial 0x12345678, revision 1.0, power-of-two shifts (2 to the power of 9 = 512 B/sector, 2 to the power of 3 = 8 sectors/cluster) and 1 FAT.")
    s.step("Boot code and signature",
           "Bytes 120–511 end with 390 bytes of 0xF4 (HLT) boot-code fill and the mandatory 0x55 0xAA signature.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 512, "exFAT Main Boot Sector must be 512 bytes")
    require(b[0:11] == b"\xeb\x76\x90EXFAT   " and b[11:64] == bytes(53) and b[120:510] == b"\xf4" * 390 and b[510:512] == b"\x55\xaa",
            "Bad exFAT header or signature")
    part_off, vol_len = struct.unpack_from("<QQ", b, 64)
    fat_off, fat_len, heap_off, clus_cnt, root_clus, serial = struct.unpack_from("<IIIIII", b, 80)
    rev, flags, bps_shift, spc_shift, nfats = struct.unpack_from("<HHBBB", b, 104)
    require((part_off, vol_len, fat_off, fat_len, heap_off, clus_cnt, root_clus, serial, rev, bps_shift, spc_shift, nfats)
            == (0, 8192, 24, 8, 32, 1020, 4, 0x12345678, 0x0100, 9, 3, 1), "exFAT geometry mismatch")

    bps = 1 << bps_shift
    spc = 1 << spc_shift
    boot_region = bytearray(12 * bps)
    boot_region[0:512] = b
    for sec in range(1, 9):
        boot_region[sec * bps + 508 : sec * bps + 512] = b"\x00\x00\x55\xaa"
    chk = exfat_boot_checksum(boot_region[:11 * bps])
    for i in range(0, bps, 4):
        struct.pack_into("<I", boot_region, 11 * bps + i, chk)

    bitmap = bytearray((clus_cnt + 7) // 8)
    bitmap[0] = 0x07
    upcase = b"".join(struct.pack("<H", cp - 32 if 0x61 <= cp <= 0x7A else cp) for cp in range(128))
    root = bytearray(spc * bps)
    lbl = "CODEXEXFAT".encode("utf-16le")
    root[0], root[1], root[2:2 + len(lbl)] = 0x83, 10, lbl
    root[32] = 0x81
    struct.pack_into("<IQ", root, 32 + 20, 2, len(bitmap))
    root[64] = 0x82
    struct.pack_into("<I", root, 64 + 4, exfat_table_checksum(upcase))
    struct.pack_into("<IQ", root, 64 + 20, 3, len(upcase))

    if shutil.which("fsck.exfat"):
        with tempfile.TemporaryDirectory() as td:
            img = Path(td) / "exfat.img"
            with img.open("wb") as f:
                f.truncate(vol_len * bps)
                f.seek(0)
                f.write(boot_region)
                f.seek(12 * bps)
                f.write(boot_region)
                f.seek(fat_off * bps)
                f.write(struct.pack("<IIIII", 0xFFFFFFF8, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF))
                f.seek(heap_off * bps)
                f.write(bitmap)
                f.seek((heap_off + spc) * bps)
                f.write(upcase)
                f.seek((heap_off + 2 * spc) * bps)
                f.write(root)
            res = subprocess.run(["fsck.exfat", "-n", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("clean" in res.stdout.lower(), f"Unexpected fsck.exfat output: {res.stdout}")
            print("PASS fsck.exfat -n", file=sys.stderr)
    else:
        print("SKIP fsck.exfat: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
