# NTFS file system

**Summary.** [SOURCE 1] Microsoft’s New Technology File System (`NTFS`) describes every file, directory and metadata object as a `FILE` record (usually 1,024 bytes; the boot sector gives the exact size) inside the Master File Table (`$MFT`), reached from a 512-byte Volume Boot Record (`NTFS    `) at sector 0.

**Extension and MIME type.** `.img`, `.ntfs` (raw volume image), `application/octet-stream`.

**Specification.** [SOURCE 1] Microsoft has not published a full official on-disk NTFS specification; this research follows Joachim Metz’s public `libfsntfs` *New Technologies File System (NTFS)* format documentation (volume header, MFT entry header, Update Sequence Array, resident/non-resident attributes and data runs).

**Posters.** [TESTED] none.

## Structure

[TESTED] Two **cut-out** samples are taken from a full 4 MiB (`4,194,304`-byte, `8,192`-sector, `4 KiB`/cluster) synthetic NTFS volume created as an image file with `mkntfs -F -Q -s 512 -c 4096 -L CODEXNTFS`, with the volume serial number pinned to `0x123456789ABCDEF0`, all timestamps pinned to `2025-01-01 00:00:00 UTC`, bytes `80–509` (checksum field and boot code area) zeroed in both boot sectors so the sample contains no executable code, and `$MFTMirr` (cluster 511) kept identical to the first four records of `$MFT` (cluster 4). The full image was verified cleanly with `ntfsinfo -m`, The Sleuth Kit `fsstat`, and `istat 0`:

1. `sample_ntfs_boot.bin` (512 bytes, original offset `0`): sector 0 Volume Boot Record with OEM ID `NTFS    `, cluster geometry, `$MFT` pointer (`LCN 4`), `$MFTMirr` pointer (`LCN 511`), zeroed checksum field and boot code area (bytes `80–509`, no executable code) and `0x55 0xAA`.
2. `sample_ntfs_mft0.bin` (1,024 bytes, original offset `16,384` = cluster `4` × `4,096` bytes): MFT record #0 (`$MFT`) with `FILE` signature, Update Sequence Array fixups (`USN 0x0002`), `$STANDARD_INFORMATION`, `$FILE_NAME`, non-resident `$DATA` runlist (7 clusters at LCN 4) and non-resident `$BITMAP` runlist (cluster 2, whose bitmap begins `ff ff 00 07`, marking records 0–15 and 24–26 in use).

Neither cut-out can be opened as a disk on its own. True offsets within each structure are preserved, and the second sample’s original offset in the full 4 MiB volume is `16,384` bytes (`0x4000`).

Commands used to create and verify the full 4 MiB synthetic image in a temporary directory:

```bash
python3.12 docs/anatomy/research/ntfs-check.py   # creates the 4 MiB mkntfs image in a temp dir, pins serial/dates, and runs ntfsinfo -m, fsstat and istat 0
```

Run `python3 docs/anatomy/research/ntfs-check.py` to emit and check both specimens.

### Sample 1: Volume Boot Record (offset 0)

<!-- BEGIN GENERATED sample structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 3 | hdr | Jump instruction | [TESTED] EB 52 90. x86 jump over the BIOS Parameter Block. |
| 3 | 8 | sig | OEM ID | [TESTED] NTFS    . 8-byte ASCII signature ('NTFS' + 4 spaces). |
| 11 | 2 | len | Bytes per sector | [TESTED] 512 bytes. Logical sector size. |
| 13 | 1 | len | Sectors per cluster | [TESTED] 8 sectors (4 KiB). Cluster size = 4,096 bytes. |
| 14 | 7 | gap | Reserved / unused FAT fields | [TESTED] 7 zero bytes. Must be zero on NTFS. |
| 21 | 1 | hdr | Media descriptor | [TESTED] 0xF8 (fixed disk). Media type byte. |
| 22 | 2 | gap | Unused FAT16 sectors/FAT | [TESTED] 2 zero bytes. Always zero on NTFS. |
| 24 | 4 | hdr | Sectors per track / heads | [TESTED] 0 / 0. Legacy BIOS geometry (0 on an unpartitioned image file). |
| 28 | 4 | len | Hidden sectors | [TESTED] 0. Sectors before this partition. |
| 32 | 8 | gap | Unused / drive signature | [TESTED] 00 00 00 00 80 00 80 00. Unused fields and Windows NT signature. |
| 40 | 8 | len | Total sectors | [TESTED] 8,191 (4 MiB - 1 sector). 64-bit sector count (excludes backup VBR at last sector). |
| 48 | 8 | hdr | $MFT cluster number | [TESTED] LCN 4 (offset 16,384). Starting logical cluster of the Master File Table. |
| 56 | 8 | hdr | $MFTMirr cluster number | [TESTED] LCN 511. Starting logical cluster of the backup MFT mirror. |
| 64 | 4 | len | Clusters per MFT record | [TESTED] -10 (0xF6 -> 1,024 bytes). Negative signed byte means 2 to the power of |n| bytes (2 to the power of 10 = 1,024 B). |
| 68 | 4 | len | Clusters per index buffer | [TESTED] 1 cluster (4,096 bytes). Positive byte gives cluster count for index allocation blocks. |
| 72 | 8 | hdr | Volume serial number | [TESTED] 0x123456789ABCDEF0. 64-bit volume serial number. |
| 80 | 430 | gap | Checksum and boot code | [TESTED] 430 zero bytes. Unused 4-byte checksum field and 426-byte boot code area; both are zero in this sample, which contains no executable code. |
| 510 | 2 | sig | Boot signature | [TESTED] 0x55 0xAA. End-of-sector signature (0xAA55). |
<!-- END GENERATED sample structure -->

### Sample 2: `$MFT` record #0 (original offset 16,384)

<!-- BEGIN GENERATED mft0 structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Record signature | [TESTED] FILE. 4-byte ASCII signature for an MFT file record. |
| 4 | 4 | hdr | USA offset and count | [TESTED] offset 48, 3 entries. Update Sequence Array location and entry count (USN + 2 sectors). |
| 8 | 8 | hdr | $LogFile sequence number | [TESTED] 0. 64-bit NTFS journal LSN. |
| 16 | 4 | hdr | Sequence and link count | [TESTED] seq 1, links 1. Record reuse sequence number and hard-link count. |
| 20 | 4 | hdr | First attribute offset and flags | [TESTED] offset 56, flags 0x0001 (IN_USE). Start of attribute list and record status flags. |
| 24 | 8 | len | Used and allocated size | [TESTED] 408 / 1,024 bytes. Logical bytes used and total record size. |
| 32 | 12 | hdr | Base record and next attr ID | [TESTED] base 0, next ID 4. Base MFT reference (0 = primary record) and next attribute ID. |
| 44 | 4 | hdr | MFT record number | [TESTED] 0 ($MFT). 32-bit MFT entry index (0 is $MFT itself). |
| 48 | 8 | hdr | Update Sequence Array (USA) | [TESTED] USN 0x0002, originals 0000 0000. 2-byte sequence number plus saved end-of-sector words for bytes 510–511 and 1022–1023, padded to 8 bytes. |
| 56 | 96 | dat | $STANDARD_INFORMATION (0x10) | [TESTED] 96 bytes (resident, 72 B value). Timestamps (2025-01-01 UTC), DOS flags (Hidden | System = 0x06) and Security ID 256. |
| 152 | 104 | dat | $FILE_NAME (0x30) | [TESTED] 104 bytes (resident, '$MFT'). Parent MFT ref 5 (root, seq 5), timestamps, sizes (28,672 B allocated / 27,648 B actual) and UTF-16LE name '$MFT'. |
| 256 | 72 | dat | $DATA (0x80) | [TESTED] 72 bytes (non-resident, run 11 07 04 00). Non-resident data attribute with runlist encoding 7 clusters starting at LCN 4 (28,672 B allocated, 27,648 B actual = 27 MFT records). |
| 328 | 72 | dat | $BITMAP (0xB0) | [TESTED] 72 bytes (non-resident, run 11 01 02 00). Non-resident MFT allocation bitmap in cluster 2 (4,096 B allocated, 8 B actual); begins ff ff 00 07, marking records 0–15 and 24–26 in use. |
| 400 | 8 | sig | Attribute end marker | [TESTED] 0xFFFFFFFF. End-of-attributes sentinel plus 4-byte alignment padding. |
| 408 | 102 | gap | Unused space (sector 0) | [TESTED] 102 zero bytes. Unused bytes before sector 0 fixup. |
| 510 | 2 | hdr | Sector 0 USA fixup | [TESTED] 0x0002. Matches USN 0x0002 to detect torn 512-byte sector writes. |
| 512 | 510 | gap | Unused space (sector 1) | [TESTED] 510 zero bytes. Unused bytes before sector 1 fixup. |
| 1022 | 2 | hdr | Sector 1 USA fixup | [TESTED] 0x0002. Matches USN 0x0002 to detect torn 512-byte sector writes. |
<!-- END GENERATED mft0 structure -->

## Reading tour

### Sample 1: Volume Boot Record

<!-- BEGIN GENERATED sample tour -->
1. [TESTED] Sector 0 begins with EB 52 90 and the 8-byte ASCII OEM ID 'NTFS    '.
2. [TESTED] Bytes 11–39 set 512-byte sectors and 8 sectors per cluster (4 KiB clusters).
3. [TESTED] Bytes 40–79 point to $MFT at LCN 4 (byte offset 16,384), $MFTMirr at LCN 511, 1,024-byte MFT records (-10) and serial 0x123456789ABCDEF0.
4. [TESTED] Bytes 80–511 hold the zeroed 4-byte checksum field and 426-byte boot code area (no executable code in this sample), ending with the 0x55 0xAA boot signature.
<!-- END GENERATED sample tour -->

### Sample 2: `$MFT` record #0

<!-- BEGIN GENERATED mft0 tour -->
1. [TESTED] Record #0 ($MFT, stored at byte offset 16,384 in the full 4 MiB image) opens with 'FILE', USA at offset 48 (USN 0x0002) and IN_USE flag 0x0001.
2. [TESTED] Four attributes follow in ascending type order (0x10, 0x30 '$MFT', 0x80 non-resident runlist 11 07 04 00, 0xB0 non-resident bitmap at LCN 2), ending at 0xFFFFFFFF.
3. [TESTED] Both 512-byte sector endings (offsets 510 and 1022) store the Update Sequence Number 0x0002; readers check them against the USA sequence word before restoring the saved bytes.
<!-- END GENERATED mft0 tour -->

## Limits

- [SOURCE 1] Microsoft does not publish a complete official on-disk NTFS specification; this summary relies on public reverse-engineering documentation (`libfsntfs`).
- [SOURCE 1] Small file payloads can live directly inside an MFT record as a *resident* `$DATA` attribute, while larger files and `$MFT`’s own `$BITMAP` here store *non-resident* cluster runlists.
- [SOURCE 1] `Clusters per MFT record` (`ClustersPerFileRecordSegment`) is a signed byte: negative values encode 2 to the power of |n| bytes (`-10` / `0xF6` gives 2 to the power of 10 = 1,024 bytes).
- [TESTED] Both samples are cut-outs from a 4 MiB `mkntfs` volume (`sample_ntfs_boot.bin` at offset `0`, `sample_ntfs_mft0.bin` at original offset `16,384`) and cannot be opened as a disk.

## Questions and answers

**Why is `Clusters per MFT record` (`ClustersPerFileRecordSegment`) stored as `-10` (`0xF6`)?** [SOURCE 1] When a file record is smaller than one cluster (1,024 bytes vs 4,096 bytes), NTFS stores the size as a negative power of two: `0xF6` is `-10` in two’s complement, meaning 2 to the power of 10 = 1,024 bytes.

**What is the Update Sequence Array (USA) in an MFT record?** [SOURCE 1] NTFS overwrites the last two bytes of each 512-byte sector in an MFT record (offsets `510` and `1022`) with a shared 16-bit Update Sequence Number (`0x0002` here), saving the original bytes in the USA at offset `48`. The reader checks each protected sector ending against the USA sequence word before restoring the saved bytes; a mismatch can indicate a torn write.

**How does a non-resident `$DATA` runlist encode cluster locations?** [SOURCE 1] Each run opens with a header byte whose low nibble is the byte width of the run length and high nibble is the byte width of the signed LCN offset. Here `$DATA` uses `11 07 04 00` (1-byte length `7` clusters, 1-byte offset `+4` = LCN 4), and `$BITMAP` uses `11 01 02 00` (1 cluster at LCN 2, where the bitmap begins `ff ff 00 07`).

**Does NTFS include a checksum?** [SOURCE 1] No general CRC covers the VBR, MFT records or file data. Instead, MFT records and index blocks use the 2-byte per-sector Update Sequence Array (USA) to detect torn writes, and the `$LogFile` journal protects metadata consistency.

## Web references

- [SOURCE 1] [Joachim Metz (`libfsntfs`): New Technologies File System (NTFS) format specification](https://raw.githubusercontent.com/libyal/libfsntfs/main/documentation/New%20Technologies%20File%20System%20(NTFS).asciidoc) (opened 2026-12-30; Volume header, Master File Table entry, Update Sequence Array and attribute sections)
