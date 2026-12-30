# Master Boot Record (MBR)

**Summary.** [SOURCE 1] The legacy Master Boot Record layout uses the first 512 bytes of LBA 0 on a partitioned disk, combining an optional bootstrap area, a 4-byte disk signature, four 16-byte primary partition entries and the `0x55 0xAA` boot signature.

**Extension and MIME type.** `.mbr`, `.img` (raw disk image), `application/octet-stream`.

**Specification.** [SOURCE 1] UEFI Specification Version 2.10, Section 5.2.1 (*Legacy Master Boot Record (MBR)*, Tables 5.1 and 5.2) and Section 5.2.3 (*Protective MBR*).

**Posters.** [TESTED] none.

## Structure

[TESTED] This 512-byte sample (`sample_mbr_lba0.bin`) is a **cut-out** of LBA 0 (bytes `0–511`) taken from a full 2 MiB (`2,097,152`-byte, `4,096`-sector) synthetic disk image verified with The Sleuth Kit `mmls`. Because only the first sector is included, the cut-out cannot be opened as a complete disk. True offsets (`0–511`) are preserved. The bootstrap area (bytes `0–439`) is zeroed so the sample contains no executable code.

Commands used to create and verify the full 2 MiB synthetic image in a temporary directory:

```bash
python3.12 -c 'import struct; mbr=bytearray(512); struct.pack_into("<I", mbr, 440, 0x12345678); struct.pack_into("<B3sB3sII", mbr, 446, 0x80, bytes([0x20,0x21,0x00]), 0x0C, bytes([0x41,0x01,0x00]), 2048, 2048); mbr[510:512]=b"\x55\xaa"; open("disk.img","wb").write(bytes(mbr)+bytes(4096*512-512))'
mmls disk.img
```

Run `python3 docs/anatomy/research/mbr-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 440 | gap | Bootstrap code | [TESTED] 440 zero bytes. Empty x86 bootstrap area (bytes 0–439; no executable code in this sample). |
| 440 | 4 | hdr | Disk signature | [TESTED] 0x12345678. Optional 32-bit little-endian UniqueMBRDiskSignature used by the OS. |
| 444 | 2 | gap | Unknown | [TESTED] 0x0000. Two-byte field named Unknown in the UEFI legacy MBR table (zero in a Protective MBR and in this sample). |
| 446 | 1 | hdr | Entry 1 boot indicator | [TESTED] 0x80 (bootable). 0x80 marks the active/bootable legacy partition; 0x00 is inactive. |
| 447 | 3 | hdr | Entry 1 starting CHS | [TESTED] C=0, H=32, S=33 (20 21 00). Legacy 3-byte cylinder-head-sector start address for LBA 2048. |
| 450 | 1 | hdr | Entry 1 OS type | [TESTED] 0x0C (FAT32 LBA). Partition type byte identifying a FAT32 LBA partition (PARTITION_FAT32_XINT13). |
| 451 | 3 | hdr | Entry 1 ending CHS | [TESTED] C=0, H=65, S=1 (41 01 00). Legacy 3-byte cylinder-head-sector end address for LBA 4095. |
| 454 | 4 | len | Entry 1 starting LBA | [TESTED] 2048. Little-endian uint32 starting logical block address (1 MiB offset). |
| 458 | 4 | len | Entry 1 size in LBA | [TESTED] 2048 sectors (1 MiB). Little-endian uint32 partition length in 512-byte sectors. |
| 462 | 16 | gap | Partition entry 2 | [TESTED] 16 zero bytes. Unused second primary partition slot. |
| 478 | 16 | gap | Partition entry 3 | [TESTED] 16 zero bytes. Unused third primary partition slot. |
| 494 | 16 | gap | Partition entry 4 | [TESTED] 16 zero bytes. Unused fourth primary partition slot. |
| 510 | 2 | sig | MBR signature | [TESTED] 0x55 0xAA (0xAA55). Mandatory 2-byte end-of-sector signature validating the MBR. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Bytes 0–439 hold optional legacy BIOS boot code (all zero here so no executable code is present).
2. [TESTED] Bytes 440–445 carry the 4-byte disk signature (0x12345678) and 2 Unknown bytes (zero in this sample).
3. [TESTED] Bytes 446–509 hold four 16-byte primary partition entries; entry 1 defines a bootable FAT32 LBA partition at LBA 2048 for 2048 sectors.
4. [TESTED] Bytes 510–511 end the sector with 0x55 0xAA (little-endian 0xAA55).
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] A legacy MBR holds at most four primary partition entries and uses 32-bit LBA fields, limiting addressable storage to 2 TiB with 512-byte sectors.
- [SOURCE 1] On GPT disks, LBA 0 holds a Protective MBR with a single `0xEE` partition entry (and zeroed `Unknown` bytes at `444–445`) so legacy tools do not overwrite GPT structures.
- [TESTED] This sample is a 512-byte LBA 0 cut-out from a 2 MiB disk image and cannot be opened as a complete disk.

## Questions and answers

**Why does an MBR end with `0x55 0xAA`?** [SOURCE 1] Bytes `510–511` hold the little-endian signature `0xAA55`, which firmware and partitioning tools check before trusting the sector as a valid MBR.

**Why are there both CHS and LBA fields in each partition entry?** [SOURCE 1] Early PC BIOS used 3-byte cylinder-head-sector (CHS) triples, which max out around 8 GiB. Modern systems and UEFI firmware read the 32-bit `StartingLBA` and `SizeInLBA` fields instead.

**What does partition type `0x0C` mean?** [SOURCE 1][SOURCE 2] The `OSType` byte hints at the partition’s contents; Microsoft’s partition-types table assigns `0x0C` (`PARTITION_FAT32_XINT13`) to a FAT32 partition using LBA addressing, while UEFI defines `0xEE` for a GPT protective partition and `0xEF` for a UEFI System Partition.

**Does MBR include a checksum?** [SOURCE 1] No. Apart from the trailing `0x55 0xAA` signature and basic range/overlap checks, there is no CRC or integrity hash covering the partition table.

## Web references

- [SOURCE 1] [UEFI Specification 2.10, Section 5: GUID Partition Table (GPT) Disk Layout](https://uefi.org/specs/UEFI/2.10/05_GUID_Partition_Table_Format.html) (opened 2026-12-30; Section 5.2.1 Legacy Master Boot Record, Tables 5.1–5.2, and Section 5.2.3 Protective MBR)
- [SOURCE 2] [Microsoft Learn: Disk Partition Types](https://learn.microsoft.com/en-us/windows/win32/fileio/disk-partition-types) (opened 2026-12-30; `PARTITION_FAT32_XINT13`, `0x0C`)
