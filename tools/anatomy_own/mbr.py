#!/usr/bin/env python3
"""Generate packages/anatomy/own/mbr.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "mbr",
        name="MBR",
        category="disks",
        exts=["mbr", "img"],
        mime="application/octet-stream",
        summary=(
            "The legacy Master Boot Record layout uses the first 512 bytes of LBA 0 on a "
            "partitioned disk, combining an optional bootstrap area, a 4-byte disk signature, "
            "four 16-byte primary partition entries and the `0x55 0xAA` boot signature."
        ),
        sample_note=(
            "This sample (`sample_mbr_lba0.bin`, 512 bytes) is a cut-out of LBA 0 (bytes 0 to 511) "
            "taken from a full 2 MiB (2,097,152-byte, 4,096-sector) synthetic disk image. Because "
            "only the first sector is included, the cut-out cannot be opened as a complete disk. "
            "The bootstrap area (bytes 0 to 439) is zeroed so the sample contains no executable "
            "code. Opening a disk image of your own shows its raw bytes; this sheet has no built-in "
            "parser for other MBR images."
        ),
        sample_label="LBA 0 cut-out from a 2 MiB disk image (512 bytes)",
        spec_intro=[
            "Specification: UEFI Specification Version 2.10, Section 5.2.1 (Legacy Master Boot Record (MBR), Tables 5.1 and 5.2) and Section 5.2.3 (Protective MBR), plus Microsoft’s Disk Partition Types table for legacy OS type codes.",
        ],
        spec_mapped=[
            "440-byte zeroed bootstrap area (`Bootstrap code`), 4-byte `Disk signature` (`0x12345678`) and 2-byte `Unknown` field (zero in this sample).",
            "Four 16-byte primary partition entries: Entry 1 is active (`0x80`), OS type `0x0C` (FAT32 LBA), starting at LBA `2048` for `2048` sectors (1 MiB) with matching CHS bounds; entries 2 to 4 are zeroed.",
            "Mandatory 2-byte end-of-sector `MBR signature` (`0x55 0xAA`, little-endian `0xAA55`) at bytes 510 to 511.",
        ],
        spec_limits=[
            "A legacy MBR holds at most four primary partition entries and uses 32-bit LBA fields, limiting addressable storage to 2 TiB with 512-byte sectors.",
            "On GPT disks, LBA 0 holds a Protective MBR with a single `0xEE` partition entry (and zeroed `Unknown` bytes at 444 to 445) so legacy tools do not overwrite GPT structures.",
            "This sample is a 512-byte LBA 0 cut-out from a 2 MiB disk image and cannot be opened as a complete disk.",
            "This sheet maps its built-in generated sample only. Opening another disk image shows raw bytes.",
        ],
        spec_links=[
            ("UEFI Specification 2.10, Section 5: GUID Partition Table (GPT) Disk Layout", "https://uefi.org/specs/UEFI/2.10/05_GUID_Partition_Table_Format.html"),
            ("Microsoft Learn: Disk Partition Types", "https://learn.microsoft.com/en-us/windows/win32/fileio/disk-partition-types"),
        ],
        faq=[
            ("Why does an MBR end with `0x55 0xAA`?",
             "Bytes 510 to 511 hold the little-endian signature `0xAA55`, which firmware and partitioning tools check before trusting the sector as a valid MBR."),
            ("Why are there both CHS and LBA fields in each partition entry?",
             "Early PC BIOS used 3-byte cylinder-head-sector (CHS) triples, which max out around 8 GiB. Modern systems and UEFI firmware read the 32-bit `StartingLBA` and `SizeInLBA` fields instead."),
            ("What does partition type `0x0C` mean?",
             "The `OSType` byte hints at the partition’s contents: Microsoft’s partition-types table assigns `0x0C` (`PARTITION_FAT32_XINT13`) to a FAT32 partition using LBA addressing, while UEFI defines `0xEE` for a GPT protective partition and `0xEF` for a UEFI System Partition."),
            ("Does MBR include a checksum?",
             "No. Apart from the trailing `0x55 0xAA` signature and basic range or overlap checks, there is no CRC or integrity hash covering the partition table."),
        ],
        links=[
            ("UEFI Specification 2.10, Section 5: GUID Partition Table (GPT) Disk Layout", "https://uefi.org/specs/UEFI/2.10/05_GUID_Partition_Table_Format.html"),
            ("Microsoft Learn: Disk Partition Types", "https://learn.microsoft.com/en-us/windows/win32/fileio/disk-partition-types"),
        ],
        imhex_topic="Disk and file systems/MBR",
        posters=[],
        home=[],
    )
