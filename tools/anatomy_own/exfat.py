#!/usr/bin/env python3
"""Generate packages/anatomy/own/exfat.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "exfat",
        name="exFAT",
        category="disks",
        exts=["img", "exfat"],
        mime="application/octet-stream",
        summary=(
            "Microsoft’s Extended File Allocation Table (`exFAT`) replaces legacy FAT32 limits with "
            "64-bit volume lengths and file sizes, power-of-two sector and cluster shifts, a "
            "cluster allocation bitmap, a 12-sector checksummed boot region and UTF-16LE directory "
            "entries."
        ),
        sample_note=(
            "This sample (`sample_exfat_boot.bin`, 512 bytes) is a cut-out of sector 0 (Main Boot "
            "Sector, bytes 0 to 511) taken from a full 4 MiB (4,194,304-byte, 8,192-sector, "
            "1,020-cluster) synthetic exFAT volume. Because the remaining 11 boot-region sectors, "
            "backup boot region, FAT, allocation bitmap, up-case table and root directory are "
            "omitted, this cut-out cannot be opened as a disk. Opening a volume image of your own "
            "shows its raw bytes; this sheet has no built-in parser for other exFAT images."
        ),
        sample_label="Sector 0 (Main Boot Sector) cut-out from a 4 MiB volume (512 bytes)",
        spec_intro=[
            "Specification: Microsoft exFAT File System Specification (Microsoft Learn), Section 3.1 (Main Boot Sector, Table 4) and Section 3.3 (Boot Checksum).",
        ],
        spec_mapped=[
            "`JumpBoot` (`EB 76 90`), `FileSystemName` (`EXFAT   `) and 53 zero bytes (`MustBeZero`) covering the legacy FAT BPB range.",
            "64-bit `PartitionOffset` (`0`, ignored) and `VolumeLength` (`8,192` sectors), `FatOffset` (sector 24), `FatLength` (`8` sectors), `ClusterHeapOffset` (sector 32), `ClusterCount` (`1,020`) and `FirstClusterOfRootDirectory` (cluster 4).",
            "`VolumeSerialNumber` (`0x12345678`), `FileSystemRevision` `1.0`, `BytesPerSectorShift` (`9`, 512 bytes), `SectorsPerClusterShift` (`3`, 8 sectors = 4 KiB), `NumberOfFats` (`1`), 390 bytes of `0xF4` `BootCode` fill and `BootSignature` (`0x55 0xAA`).",
        ],
        spec_limits=[
            "Bytes 11 to 63 (`MustBeZero`) blank out the legacy FAT BPB range to help prevent older FAT12/16/32 drivers from mistaking the sector for a valid FAT BPB.",
            "Sector and cluster sizes are stored as base-2 exponents (`BytesPerSectorShift` 9 to 12 for 512 to 4,096 bytes; combined shifts at most 25, capping cluster size at 32 MiB).",
            "The full Main Boot Region spans 12 sectors (sectors 0 to 11), ending with a 32-bit rotating checksum repeated across sector 11; a full Backup Boot Region follows at sectors 12 to 23.",
            "This sample is a 512-byte cut-out (sector 0) from a 4 MiB volume and cannot be opened as a disk.",
            "This sheet maps its built-in generated sample only. Opening another volume image shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft exFAT File System Specification", "https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification"),
        ],
        faq=[
            ("Why are bytes 11 to 63 required to be zero?",
             "They overlap the BIOS Parameter Block of FAT12, FAT16 and FAT32. The zero bytes help prevent older FAT drivers from mistaking the sector for a valid FAT BPB."),
            ("How does exFAT store sector and cluster sizes?",
             "As base-2 exponents: `BytesPerSectorShift = 9` means 2 to the power of 9 = 512 bytes per sector, and `SectorsPerClusterShift = 3` means 2 to the power of 3 = 8 sectors (4,096 bytes) per cluster."),
            ("Why does exFAT need only one FAT by default?",
             "The Allocation Bitmap tracks allocation. When a contiguous allocation is marked `NoFatChain=1`, its cluster run is inferred without consulting the FAT (a FAT chain can still describe contiguous clusters, and the root directory uses an active-FAT chain)."),
            ("Does exFAT include a checksum?",
             "Yes, for metadata: sector 11 of the 12-sector boot region repeats a 32-bit rotating checksum over sectors 0 to 10 (excluding `VolumeFlags` and `PercentInUse`), directory entry sets carry 16-bit checksums, and the Up-case Table carries a 32-bit checksum. File data itself is not checksummed."),
        ],
        links=[
            ("Microsoft exFAT File System Specification", "https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification"),
        ],
        imhex_topic="Disk and file systems/EXFAT",
        posters=[],
        home=[],
    )
