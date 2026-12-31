#!/usr/bin/env python3
"""Generate packages/anatomy/own/fat32.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "fat32",
        name="FAT32",
        category="disks",
        exts=["img", "fat"],
        mime="application/octet-stream",
        summary=(
            "FAT32 stores volume geometry in a boot sector (BIOS Parameter Block, 512 bytes in this "
            "sample), tracks free-space hints in an FSInfo sector, and chains clusters through one "
            "or more 32-bit File Allocation Tables (two are recommended and used here, with the low "
            "28 bits of each entry holding the chain)."
        ),
        sample_note=(
            "This sample (`sample_fat32_boot_fsinfo.bin`, 1,024 bytes) is a cut-out of sectors 0 "
            "and 1 (Boot Sector/BPB and FSInfo, bytes 0 to 1023) taken from a full 33 MiB "
            "(34,603,008-byte, 67,584-sector, 66,496-cluster) synthetic FAT32 volume. Because the "
            "FATs and data clusters are omitted, this cut-out cannot be opened as a disk. Opening "
            "a volume image of your own shows its raw bytes; this sheet has no built-in parser "
            "for other FAT32 images."
        ),
        sample_label="Sectors 0–1 (BPB and FSInfo) cut-out from a 33 MiB volume (1,024 bytes)",
        spec_intro=[
            "Specification: Microsoft FAT Specification (August 30 2005; Section 3 Boot Sector and BPB, Section 3.5 Determination of FAT type, and Section 5 File System Information (FSInfo) Structure; linked below via a copy of Microsoft’s document hosted by MIT).",
        ],
        spec_mapped=[
            "Sector 0 common BPB: `BS_jmpBoot` (`EB 58 90`), `BS_OEMName` (`CODEXLMS`), 512-byte sectors, 1 sector per cluster, 32 reserved sectors, 2 FATs, zeroed FAT12/16 counts and `BPB_TotSec32` (`67,584` sectors).",
            "Sector 0 FAT32 fields: `BPB_FATSz32` (`528` sectors), `BPB_RootClus` (cluster 2), `BPB_FSInfo` (sector 1), `BPB_BkBootSec` (sector 6), `BS_BootSig` (`0x29`), `BS_VolID` (`0x12345678`), `BS_VolLab` (`CODEXFAT32`), `BS_FilSysType` (`FAT32`) and `0x55 0xAA`.",
            "Sector 1 FSInfo: `FSI_LeadSig` (`RRaA`), `FSI_StrucSig` (`rrAa`), `FSI_Free_Count` (`66,495` clusters), `FSI_Nxt_Free` (cluster 3) and `FSI_TrailSig` (`0x00 0x00 0x55 0xAA`).",
        ],
        spec_limits=[
            "FAT type (FAT12, FAT16 or FAT32) is determined strictly by the count of data clusters (65,525 or more for FAT32), never by the `BS_FilSysType` text string.",
            "Maximum single file size on FAT32 is 4 GiB minus 1 byte (2 to the power of 32 minus 1 bytes) because directory entry file sizes are 32-bit unsigned integers.",
            "FAT32 stores no checksum over the boot sector, FAT entries or file data, though volumes commonly keep a backup boot sector (here at sector 6) and a second FAT copy (`BPB_NumFATs = 2`, mirrored according to `BPB_ExtFlags`).",
            "This sample is a 1,024-byte cut-out (sectors 0 and 1) from a 33 MiB volume and cannot be opened as a disk.",
            "This sheet maps its built-in generated sample only. Opening another volume image shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft FAT Specification (August 30 2005; copy hosted by MIT)", "https://academy.cba.mit.edu/classes/networking_communications/SD/FAT.pdf"),
        ],
        faq=[
            ("How does a driver tell FAT32 apart from FAT12 and FAT16?",
             "By computing the count of data clusters from the BPB fields: fewer than 4,085 clusters is FAT12, 4,085 to 65,524 is FAT16, and 65,525 or more is FAT32. The `BS_FilSysType` string is only informational."),
            ("Why are `BPB_RootEntCnt`, `BPB_TotSec16` and `BPB_FATSz16` all zero?",
             "On FAT32, the root directory is an ordinary cluster chain starting at `BPB_RootClus` (cluster 2) rather than a fixed-size area, and the 32-bit fields `BPB_TotSec32` and `BPB_FATSz32` replace the 16-bit counts."),
            ("What does the FSInfo sector do?",
             "Sector 1 caches the last known free cluster count (`FSI_Free_Count`) and the next-free cluster hint (`FSI_Nxt_Free`) so the operating system does not have to scan the entire FAT on mount. Both are hints that can be `0xFFFFFFFF` (unknown)."),
            ("Does FAT32 include a checksum?",
             "No. It relies on signatures (`0x55 0xAA`, `RRaA`, `rrAa`), a backup boot sector (`BPB_BkBootSec`, usually sector 6) and whatever FAT copies `BPB_NumFATs` and `BPB_ExtFlags` configure (two mirrored copies in this sample) rather than a CRC or hash."),
        ],
        links=[
            ("Microsoft FAT Specification (August 30 2005; copy hosted by MIT)", "https://academy.cba.mit.edu/classes/networking_communications/SD/FAT.pdf"),
        ],
        imhex_topic="Disk and file systems/FAT32",
        posters=[],
        home=[],
    )
