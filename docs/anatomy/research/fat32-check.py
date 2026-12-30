"""Build and verify a 1,024-byte FAT32 boot sector + FSInfo cut-out."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import FAT32
from research_model import Sample, require


def make_sample():
    b = FAT32
    s = Sample("sample_fat32_boot_fsinfo.bin", "fat32")

    s.group("Boot sector and BIOS Parameter Block")
    s.add("hdr", "BS_jmpBoot", "EB 58 90", "x86 jump instruction skipping the BPB.", b[0:3])
    s.add("str", "BS_OEMName", "CODEXLMS", "8-byte OEM identifier string.", b[3:11])
    s.add("len", "BPB_BytsPerSec", "512 bytes", "Bytes per logical sector.", b[11:13])
    s.add("len", "BPB_SecPerClus", "1 sector/cluster", "Allocation unit size (512 bytes per cluster).", b[13:14])
    s.add("len", "BPB_RsvdSecCnt", "32 sectors", "Reserved sectors before the first FAT.", b[14:16])
    s.add("len", "BPB_NumFATs", "2 FATs", "Count of redundant File Allocation Tables.", b[16:17])
    s.add("len", "BPB_RootEntCnt", "0", "Must be 0 on FAT32 (root directory lives in cluster chain).", b[17:19])
    s.add("len", "BPB_TotSec16", "0", "Must be 0 on FAT32; see BPB_TotSec32.", b[19:21])
    s.add("hdr", "BPB_Media", "0xF8 (fixed disk)", "Media descriptor byte repeated in FAT[0].", b[21:22])
    s.add("len", "BPB_FATSz16", "0", "Must be 0 on FAT32; see BPB_FATSz32.", b[22:24])
    s.add("hdr", "BPB_SecPerTrk", "63", "Sectors per track for legacy BIOS geometry.", b[24:26])
    s.add("hdr", "BPB_NumHeads", "255", "Number of heads for legacy BIOS geometry.", b[26:28])
    s.add("len", "BPB_HiddSec", "0", "Hidden sectors preceding this volume.", b[28:32])
    s.add("len", "BPB_TotSec32", "67,584 sectors (33 MiB)", "Total 32-bit sector count of the full volume.", b[32:36])

    s.group("FAT32 extended BPB")
    s.add("len", "BPB_FATSz32", "528 sectors", "Size of each FAT in sectors.", b[36:40])
    s.add("hdr", "BPB_ExtFlags", "0x0000", "FAT mirroring enabled across both FAT copies.", b[40:42])
    s.add("hdr", "BPB_FSVer", "0.0", "FAT32 version number (major 0, minor 0).", b[42:44])
    s.add("hdr", "BPB_RootClus", "Cluster 2", "First cluster of the root directory.", b[44:48])
    s.add("hdr", "BPB_FSInfo", "Sector 1", "Sector number of the FSInfo structure.", b[48:50])
    s.add("hdr", "BPB_BkBootSec", "Sector 6", "Sector number of the backup boot sector.", b[50:52])
    s.add("gap", "BPB_Reserved", "12 zero bytes", "Reserved for future expansion.", b[52:64])
    s.add("hdr", "BS_DrvNum", "0x80", "BIOS drive number (0x80 for hard disk).", b[64:65])
    s.add("gap", "BS_Reserved1", "0x00", "Reserved byte used by Windows NT.", b[65:66])
    s.add("sig", "BS_BootSig", "0x29", "Extended boot signature indicating VolID, VolLab and FilSysType follow.", b[66:67])
    s.add("hdr", "BS_VolID", "0x12345678", "32-bit volume serial number.", b[67:71])
    s.add("str", "BS_VolLab", "CODEXFAT32 ", "11-byte space-padded volume label.", b[71:82])
    s.add("str", "BS_FilSysType", "FAT32   ", "8-byte informational file system label (not used for type detection).", b[82:90])
    s.add("gap", "Boot code area", "420 zero bytes", "Unused boot strap code area in this non-bootable sample.", b[90:510])
    s.add("sig", "Boot signature", "0x55 0xAA", "End-of-sector signature (0xAA55).", b[510:512])

    s.group("FSInfo sector (offset 512)")
    s.add("sig", "FSI_LeadSig", "RRaA (0x41615252)", "Leading FSInfo signature at sector 1, offset 0.", b[512:516])
    s.add("gap", "FSI_Reserved1", "480 zero bytes", "Reserved zero-filled area.", b[516:996])
    s.add("sig", "FSI_StrucSig", "rrAa (0x61417272)", "Second FSInfo signature.", b[996:1000])
    s.add("len", "FSI_Free_Count", "66,495 clusters", "Last known free cluster count hint.", b[1000:1004])
    s.add("hdr", "FSI_Nxt_Free", "Cluster 3", "Hint for the next free cluster to search.", b[1004:1008])
    s.add("gap", "FSI_Reserved2", "12 zero bytes", "Reserved zero bytes.", b[1008:1020])
    s.add("sig", "FSI_TrailSig", "0x00 0x00 0x55 0xAA", "Trailing FSInfo signature (0xAA550000).", b[1020:1024])

    s.step("Boot sector and BIOS Parameter Block",
           "Sector 0 opens with BS_jmpBoot, OEM name and the common BPB giving 512-byte sectors, 1 sector/cluster, 32 reserved sectors and 67,584 total sectors.")
    s.step("FAT32 extended BPB",
           "Bytes 36–89 carry FAT32-only fields: 528 sectors per FAT, root directory at cluster 2, FSInfo at sector 1, backup boot at sector 6, volume ID 0x12345678 and label CODEXFAT32.")
    s.step("FSInfo sector (offset 512)",
           "Sector 1 (bytes 512–1023) holds FSInfo with signatures RRaA and rrAa, free cluster hint 66,495 and next-free hint cluster 3.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 1024, "FAT32 cut-out must be 1024 bytes")
    require(b[510:512] == b"\x55\xaa" and b[512:516] == b"RRaA" and b[996:1000] == b"rrAa", "Bad FAT32 signatures")
    bps, spc, rsvd, nfats = struct.unpack_from("<HBHB", b, 11)
    tot32, fatsz32 = struct.unpack_from("<II", b, 32)
    require((bps, spc, rsvd, nfats, tot32, fatsz32) == (512, 1, 32, 2, 67584, 528), "BPB mismatch")
    data_clusters = (tot32 - rsvd - nfats * fatsz32) // spc
    require(data_clusters >= 65525, "Cluster count below FAT32 threshold (65,525)")

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / "fat32.img"
        with img.open("wb") as f:
            f.truncate(tot32 * bps)
            f.seek(0)
            f.write(b)
            f.seek(6 * bps)
            f.write(b)
            fat_head = struct.pack("<III", 0x0FFFFFF8, 0x0FFFFFFF, 0x0FFFFFFF)
            f.seek(rsvd * bps)
            f.write(fat_head)
            f.seek((rsvd + fatsz32) * bps)
            f.write(fat_head)
            vol_entry = bytearray(32)
            vol_entry[0:11] = b"CODEXFAT32 "
            vol_entry[11] = 0x08
            f.seek((rsvd + nfats * fatsz32) * bps)
            f.write(vol_entry)

        if shutil.which("fsck.fat"):
            res = subprocess.run(["fsck.fat", "-n", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("1/66496 clusters" in res.stdout, f"Unexpected fsck.fat output: {res.stdout}")
            print("PASS fsck.fat -n", file=sys.stderr)
        else:
            print("SKIP fsck.fat: command not installed", file=sys.stderr)

        if shutil.which("fsstat"):
            res = subprocess.run(["fsstat", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("File System Type: FAT32" in res.stdout and "0x12345678" in res.stdout, "Unexpected fsstat output")
            print("PASS fsstat (Sleuth Kit)", file=sys.stderr)
        else:
            print("SKIP fsstat: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
