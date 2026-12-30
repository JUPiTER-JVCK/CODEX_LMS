# FAT32 file system

**Summary.** [SOURCE 1] FAT32 stores volume geometry in a boot sector (BIOS Parameter Block, 512 bytes in this sample), tracks free-space hints in an FSInfo sector, and chains clusters through one or more 32-bit File Allocation Tables (two are recommended and used in this sample, with the low 28 bits of each entry holding the chain).

**Extension and MIME type.** `.img`, `.fat` (raw volume image), `application/octet-stream`.

**Specification.** [SOURCE 1] Microsoft *FAT Specification* (August 30 2005), Section 3 (*Boot Sector and BPB*), Section 3.5 (*Determination of FAT type when mounting the volume*), and Section 5 (*File System Information (FSInfo) Structure*).

**Posters.** [TESTED] none.

## Structure

[TESTED] This 1,024-byte sample (`sample_fat32_boot_fsinfo.bin`) is a **cut-out** of sectors 0 and 1 (bytes `0–1023`: Boot Sector/BPB and FSInfo) from a full 33 MiB (`34,603,008`-byte, `67,584`-sector, `66,496`-cluster) synthetic FAT32 volume verified cleanly with `fsck.fat -n` (exit 0) and The Sleuth Kit `fsstat`. Because the FATs and data clusters are omitted, this cut-out cannot be opened as a disk. True offsets (`0–1023`) are preserved.

Commands used to create and verify the full 33 MiB synthetic image in a temporary directory:

```bash
python3.12 docs/anatomy/research/fat32-check.py   # reconstructs the full 33 MiB volume in a temp dir and runs fsck.fat -n and fsstat
```

Run `python3 docs/anatomy/research/fat32-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 3 | hdr | BS_jmpBoot | [TESTED] EB 58 90. x86 jump instruction skipping the BPB. |
| 3 | 8 | str | BS_OEMName | [TESTED] CODEXLMS. 8-byte OEM identifier string. |
| 11 | 2 | len | BPB_BytsPerSec | [TESTED] 512 bytes. Bytes per logical sector. |
| 13 | 1 | len | BPB_SecPerClus | [TESTED] 1 sector/cluster. Allocation unit size (512 bytes per cluster). |
| 14 | 2 | len | BPB_RsvdSecCnt | [TESTED] 32 sectors. Reserved sectors before the first FAT. |
| 16 | 1 | len | BPB_NumFATs | [TESTED] 2 FATs. Count of redundant File Allocation Tables. |
| 17 | 2 | len | BPB_RootEntCnt | [TESTED] 0. Must be 0 on FAT32 (root directory lives in cluster chain). |
| 19 | 2 | len | BPB_TotSec16 | [TESTED] 0. Must be 0 on FAT32; see BPB_TotSec32. |
| 21 | 1 | hdr | BPB_Media | [TESTED] 0xF8 (fixed disk). Media descriptor byte repeated in FAT[0]. |
| 22 | 2 | len | BPB_FATSz16 | [TESTED] 0. Must be 0 on FAT32; see BPB_FATSz32. |
| 24 | 2 | hdr | BPB_SecPerTrk | [TESTED] 63. Sectors per track for legacy BIOS geometry. |
| 26 | 2 | hdr | BPB_NumHeads | [TESTED] 255. Number of heads for legacy BIOS geometry. |
| 28 | 4 | len | BPB_HiddSec | [TESTED] 0. Hidden sectors preceding this volume. |
| 32 | 4 | len | BPB_TotSec32 | [TESTED] 67,584 sectors (33 MiB). Total 32-bit sector count of the full volume. |
| 36 | 4 | len | BPB_FATSz32 | [TESTED] 528 sectors. Size of each FAT in sectors. |
| 40 | 2 | hdr | BPB_ExtFlags | [TESTED] 0x0000. FAT mirroring enabled across both FAT copies. |
| 42 | 2 | hdr | BPB_FSVer | [TESTED] 0.0. FAT32 version number (major 0, minor 0). |
| 44 | 4 | hdr | BPB_RootClus | [TESTED] Cluster 2. First cluster of the root directory. |
| 48 | 2 | hdr | BPB_FSInfo | [TESTED] Sector 1. Sector number of the FSInfo structure. |
| 50 | 2 | hdr | BPB_BkBootSec | [TESTED] Sector 6. Sector number of the backup boot sector. |
| 52 | 12 | gap | BPB_Reserved | [TESTED] 12 zero bytes. Reserved for future expansion. |
| 64 | 1 | hdr | BS_DrvNum | [TESTED] 0x80. BIOS drive number (0x80 for hard disk). |
| 65 | 1 | gap | BS_Reserved1 | [TESTED] 0x00. Reserved byte used by Windows NT. |
| 66 | 1 | sig | BS_BootSig | [TESTED] 0x29. Extended boot signature indicating VolID, VolLab and FilSysType follow. |
| 67 | 4 | hdr | BS_VolID | [TESTED] 0x12345678. 32-bit volume serial number. |
| 71 | 11 | str | BS_VolLab | [TESTED] CODEXFAT32 . 11-byte space-padded volume label. |
| 82 | 8 | str | BS_FilSysType | [TESTED] FAT32   . 8-byte informational file system label (not used for type detection). |
| 90 | 420 | gap | Boot code area | [TESTED] 420 zero bytes. Unused boot strap code area in this non-bootable sample. |
| 510 | 2 | sig | Boot signature | [TESTED] 0x55 0xAA. End-of-sector signature (0xAA55). |
| 512 | 4 | sig | FSI_LeadSig | [TESTED] RRaA (0x41615252). Leading FSInfo signature at sector 1, offset 0. |
| 516 | 480 | gap | FSI_Reserved1 | [TESTED] 480 zero bytes. Reserved zero-filled area. |
| 996 | 4 | sig | FSI_StrucSig | [TESTED] rrAa (0x61417272). Second FSInfo signature. |
| 1000 | 4 | len | FSI_Free_Count | [TESTED] 66,495 clusters. Last known free cluster count hint. |
| 1004 | 4 | hdr | FSI_Nxt_Free | [TESTED] Cluster 3. Hint for the next free cluster to search. |
| 1008 | 12 | gap | FSI_Reserved2 | [TESTED] 12 zero bytes. Reserved zero bytes. |
| 1020 | 4 | sig | FSI_TrailSig | [TESTED] 0x00 0x00 0x55 0xAA. Trailing FSInfo signature (0xAA550000). |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Sector 0 opens with BS_jmpBoot, OEM name and the common BPB giving 512-byte sectors, 1 sector/cluster, 32 reserved sectors and 67,584 total sectors.
2. [TESTED] Bytes 36–89 carry FAT32-only fields: 528 sectors per FAT, root directory at cluster 2, FSInfo at sector 1, backup boot at sector 6, volume ID 0x12345678 and label CODEXFAT32.
3. [TESTED] Sector 1 (bytes 512–1023) holds FSInfo with signatures RRaA and rrAa, free cluster hint 66,495 and next-free hint cluster 3.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] FAT type (FAT12, FAT16 or FAT32) is determined strictly by the count of data clusters (`>= 65,525` for FAT32), never by the `BS_FilSysType` text string.
- [SOURCE 1] Maximum single file size on FAT32 is `4 GiB - 1` (`2^32 - 1` bytes) because directory entry file sizes are 32-bit unsigned integers.
- [SOURCE 1] FAT32 stores no checksum over the boot sector, FAT entries or file data, though volumes commonly keep a backup boot sector (here at sector 6) and a second FAT copy (`BPB_NumFATs = 2`, mirrored according to `BPB_ExtFlags`).
- [TESTED] This sample is a 1,024-byte cut-out (sectors 0–1) from a 33 MiB volume and cannot be opened as a disk.

## Questions and answers

**How does a driver tell FAT32 apart from FAT12 and FAT16?** [SOURCE 1] By computing the count of data clusters from the BPB fields: fewer than `4,085` clusters is FAT12, `4,085–65,524` is FAT16, and `65,525` or more is FAT32. The `BS_FilSysType` string is only informational.

**Why are `BPB_RootEntCnt`, `BPB_TotSec16` and `BPB_FATSz16` all zero?** [SOURCE 1] On FAT32, the root directory is an ordinary cluster chain starting at `BPB_RootClus` (cluster 2) rather than a fixed-size area, and the 32-bit fields `BPB_TotSec32` and `BPB_FATSz32` replace the 16-bit counts.

**What does the FSInfo sector do?** [SOURCE 1] Sector 1 caches the last known free cluster count (`FSI_Free_Count`) and the next-free cluster hint (`FSI_Nxt_Free`) so the OS does not have to scan the entire FAT on mount. Both are hints that can be `0xFFFFFFFF` (unknown).

**Does FAT32 include a checksum?** [SOURCE 1] No. It relies on signatures (`0x55 0xAA`, `RRaA`, `rrAa`), a backup boot sector (`BPB_BkBootSec`, usually sector 6) and whatever FAT copies `BPB_NumFATs` and `BPB_ExtFlags` configure (two mirrored copies in this sample) rather than a CRC or hash.

## Web references

- [SOURCE 1] [Microsoft FAT Specification (August 30 2005; copy of Microsoft’s document hosted by MIT)](https://academy.cba.mit.edu/classes/networking_communications/SD/FAT.pdf) (opened 2026-12-30; Section 3 Boot Sector and BPB, Section 3.5 Determination of FAT type, and Section 5 File System Information (FSInfo) Structure)
