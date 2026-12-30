# exFAT file system

**Summary.** [SOURCE 1] Microsoft’s Extended File Allocation Table (`exFAT`) replaces legacy FAT32 limits with 64-bit volume lengths and file sizes, power-of-two sector/cluster shifts, a cluster allocation bitmap, a 12-sector checksummed boot region and UTF-16LE directory entries.

**Extension and MIME type.** `.img`, `.exfat` (raw volume image), `application/octet-stream`.

**Specification.** [SOURCE 1] Microsoft *exFAT File System Specification* (Microsoft Learn), Section 3.1 (*Main Boot Sector*, Table 4) and Section 3.3 (*Boot Checksum*).

**Posters.** [TESTED] none.

## Structure

[TESTED] This 512-byte sample (`sample_exfat_boot.bin`) is a **cut-out** of sector 0 (Main Boot Sector, bytes `0–511`) taken from a full 4 MiB (`4,194,304`-byte, `8,192`-sector, `1,020`-cluster) synthetic exFAT volume verified cleanly with `fsck.exfat -n` (`exfatprogs 1.2.0`, exit 0). Because the remaining 11 boot-region sectors, backup boot region, FAT, allocation bitmap, up-case table and root directory are omitted, this cut-out cannot be opened as a disk. True offsets (`0–511`) are preserved.

Commands used to create and verify the full 4 MiB synthetic image in a temporary directory:

```bash
python3.12 docs/anatomy/research/exfat-check.py   # reconstructs the full 4 MiB exFAT image in a temp dir and runs fsck.exfat -n
```

Run `python3 docs/anatomy/research/exfat-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 3 | hdr | JumpBoot | [TESTED] EB 76 90. Mandatory x86 jump instruction. |
| 3 | 8 | sig | FileSystemName | [TESTED] EXFAT   . 8-byte ASCII signature ('EXFAT' + 3 spaces). |
| 11 | 53 | gap | MustBeZero | [TESTED] 53 zero bytes. Covers the legacy FAT12/16/32 BPB range to help prevent older FAT drivers from mistaking the sector for a valid FAT BPB. |
| 64 | 8 | len | PartitionOffset | [TESTED] 0 (ignore this field). 64-bit media-relative starting sector; 0 is a sentinel telling implementations to ignore this field. |
| 72 | 8 | len | VolumeLength | [TESTED] 8,192 sectors (4 MiB). 64-bit total sector count of the full volume. |
| 80 | 4 | len | FatOffset | [TESTED] Sector 24. Sector offset of the first FAT (after Main and Backup boot regions). |
| 84 | 4 | len | FatLength | [TESTED] 8 sectors. Length of each FAT in sectors. |
| 88 | 4 | len | ClusterHeapOffset | [TESTED] Sector 32. Sector offset where cluster 2 begins. |
| 92 | 4 | len | ClusterCount | [TESTED] 1,020 clusters. Total number of clusters in the cluster heap. |
| 96 | 4 | hdr | FirstClusterOfRootDirectory | [TESTED] Cluster 4. First cluster of the root directory. |
| 100 | 4 | hdr | VolumeSerialNumber | [TESTED] 0x12345678. 32-bit volume serial number. |
| 104 | 2 | hdr | FileSystemRevision | [TESTED] 1.0 (0x0100). exFAT revision (minor byte 0, major byte 1). |
| 106 | 2 | hdr | VolumeFlags | [TESTED] 0x0000. Volume state flags (excluded from boot checksum). |
| 108 | 1 | len | BytesPerSectorShift | [TESTED] 9 (512 bytes). Log2 bytes per sector (2 to the power of 9 = 512). |
| 109 | 1 | len | SectorsPerClusterShift | [TESTED] 3 (8 sectors = 4 KiB). Log2 sectors per cluster (2 to the power of 3 = 8). |
| 110 | 1 | len | NumberOfFats | [TESTED] 1 FAT. Count of FATs (1 for standard exFAT, 2 for TexFAT). |
| 111 | 1 | hdr | DriveSelect | [TESTED] 0x80. Extended INT 13h drive number. |
| 112 | 1 | hdr | PercentInUse | [TESTED] 0%. Estimated percentage of allocated clusters (excluded from boot checksum). |
| 113 | 7 | gap | Reserved | [TESTED] 7 zero bytes. Reserved zero bytes. |
| 120 | 390 | gap | BootCode | [TESTED] 390 bytes of 0xF4 (HLT). Unused BootCode filled with 0xF4 per exFAT specification Section 3.1.19. |
| 510 | 2 | sig | BootSignature | [TESTED] 0x55 0xAA. Mandatory 2-byte end-of-sector signature (0xAA55). |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Bytes 0–63 open with EB 76 90, 'EXFAT   ' and 53 zero bytes that blank out the old FAT BPB area.
2. [TESTED] Bytes 64–99 define PartitionOffset (0, ignored), the 64-bit volume length (8,192 sectors = 4 MiB), FAT at sector 24, cluster heap at sector 32, 1,020 clusters and root directory at cluster 4.
3. [TESTED] Bytes 100–119 store serial 0x12345678, revision 1.0, power-of-two shifts (2 to the power of 9 = 512 B/sector, 2 to the power of 3 = 8 sectors/cluster) and 1 FAT.
4. [TESTED] Bytes 120–511 end with 390 bytes of 0xF4 (HLT) boot-code fill and the mandatory 0x55 0xAA signature.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Bytes `11–63` (`MustBeZero`) blank out the legacy FAT BPB range to help prevent older FAT12/16/32 drivers from mistaking the sector for a valid FAT BPB.
- [SOURCE 1] Sector and cluster sizes are stored as log2 shifts (`BytesPerSectorShift` 9–12 for 512–4,096 B; combined shifts at most 25, capping cluster size at 32 MiB).
- [SOURCE 1] The full Main Boot Region spans 12 sectors (sectors `0–11`), ending with a 32-bit rotating checksum repeated across sector 11; a full Backup Boot Region follows at sectors `12–23`.
- [TESTED] This sample is a 512-byte cut-out (sector 0) from a 4 MiB volume and cannot be opened as a disk.

## Questions and answers

**Why are bytes 11 to 63 required to be zero?** [SOURCE 1] They overlap the BIOS Parameter Block of FAT12/16/32. The zero bytes help prevent older FAT drivers from mistaking the sector for a valid FAT BPB.

**How does exFAT store sector and cluster sizes?** [SOURCE 1] As base-2 exponents: `BytesPerSectorShift = 9` means 2 to the power of 9 = 512 bytes per sector, and `SectorsPerClusterShift = 3` means 2 to the power of 3 = 8 sectors (4,096 bytes) per cluster.

**Why does exFAT need only one FAT by default?** [SOURCE 1] The Allocation Bitmap tracks allocation. When a contiguous allocation is marked `NoFatChain=1`, its cluster run is inferred without consulting the FAT (a FAT chain can still describe contiguous clusters, and the root directory uses an active-FAT chain).

**Does exFAT include a checksum?** [SOURCE 1] Yes, for metadata: sector 11 of the 12-sector boot region repeats a 32-bit rotating checksum over sectors `0–10` (excluding `VolumeFlags` and `PercentInUse`), directory entry sets carry 16-bit checksums, and the Up-case Table carries a 32-bit checksum. File data itself is not checksummed.

## Web references

- [SOURCE 1] [Microsoft exFAT File System Specification](https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification) (opened 2026-12-30; Section 3.1 Main Boot Sector Table 4, Section 3.3 Boot Checksum, and Section 6–7 Allocation Bitmap and Directory Structure)
