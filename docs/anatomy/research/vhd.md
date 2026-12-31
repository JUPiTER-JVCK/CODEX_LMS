# Virtual Hard Disk (VHD)

**Summary.** [SOURCE 1][SOURCE 2] Microsoft’s Virtual Hard Disk (`VHD`, version 1) wraps a virtual disk image in a big-endian 512-byte `conectix` footer (appended to fixed disks, and both prepended and appended to dynamic and differencing disks) validated by a one’s-complement byte-sum checksum.

**Extension and MIME type.** `.vhd`, `application/x-vhd` (or `application/octet-stream`).

**Specification.** [SOURCE 1] Microsoft Learn *About VHD* (`Win32 / Virtual Storage`) and [SOURCE 2] Joachim Metz (`libvhdi`) *Virtual Hard Disk (VHD) image format specification* (based on Microsoft’s VHD Image Format Specification v1.0).

**Posters.** [TESTED] none.

## Structure

[TESTED] This illustrative 1,024-byte Fixed VHD file (`sample.vhd`) stores one 512-byte raw virtual sector (`CODEX_LMS VHD FIXED SAMPLE SECTOR`, bytes `0–511`) followed by a 512-byte big-endian `conectix` footer (bytes `512–1023`) with artificial CHS geometry (`C=1, H=1, S=1`). It is intentionally tiny for inspection (Microsoft specifies `3 MB` as the minimum size for a real virtual hard disk) and is still opened cleanly by `qemu-img info -f vpc` and extracted back to the exact 512-byte raw sector by `qemu-img convert -f vpc -O raw`.

Run `python3 docs/anatomy/research/vhd-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 33 | str | Sector 0 text | [TESTED] CODEX_LMS VHD FIXED SAMPLE SECTOR. Sample ASCII payload inside the single 512-byte virtual sector. |
| 33 | 479 | gap | Sector 0 padding | [TESTED] 479 zero bytes. Remainder of the 512-byte virtual disk sector. |
| 512 | 8 | sig | Cookie | [TESTED] conectix. 8-byte ASCII signature identifying a VHD footer. |
| 520 | 4 | hdr | Features | [TESTED] 0x00000002 (Reserved). Feature bitmask (bit 1 is always set). |
| 524 | 4 | hdr | File Format Version | [TESTED] 1.0 (0x00010000). Major 1, minor 0 VHD format version. |
| 528 | 8 | len | Data Offset | [TESTED] 0xFFFFFFFFFFFFFFFF (-1). Fixed VHD has no dynamic header; dynamic VHDs store offset 512. |
| 536 | 4 | hdr | Time Stamp | [TESTED] 789,004,800 (2025-01-01 00:00:00 UTC). Seconds since 2000-01-01 00:00:00 UTC. |
| 540 | 4 | str | Creator Application | [TESTED] codx. 4-byte ASCII creator identifier. |
| 544 | 4 | hdr | Creator Version | [TESTED] 1.0 (0x00010000). Creator tool version number. |
| 548 | 4 | str | Creator Host OS | [TESTED] Wi2k (Windows). 4-byte host OS tag ('Wi2k' or 'Mac '). |
| 552 | 8 | len | Original Size | [TESTED] 512 bytes. Big-endian uint64 original virtual disk size. |
| 560 | 8 | len | Current Size | [TESTED] 512 bytes. Big-endian uint64 current virtual disk size. |
| 568 | 4 | hdr | Disk Geometry (CHS) | [TESTED] C=1, H=1, S=1. 2-byte cylinders, 1-byte heads, 1-byte sectors/track. |
| 572 | 4 | hdr | Disk Type | [TESTED] 2 (Fixed hard disk). 2 = Fixed, 3 = Dynamic, 4 = Differencing. |
| 576 | 4 | chk | Checksum | [TESTED] 0xFFFFE8AA. One's-complement sum of all footer bytes with this field zeroed. |
| 580 | 16 | hdr | Unique ID | [TESTED] 12345678-9abc-def0-1234-56789abcdef0. 16-byte UUID identifying the virtual disk. |
| 596 | 1 | hdr | Saved State | [TESTED] 0 (not in saved state). 1 if the virtual machine is in a saved state. |
| 597 | 427 | gap | Reserved | [TESTED] 427 zero bytes. Zero padding completing the 512-byte VHD footer. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] A fixed VHD starts directly with raw virtual disk sectors (here one 512-byte sector containing 'CODEX_LMS VHD FIXED SAMPLE SECTOR').
2. [TESTED] The trailing 512-byte big-endian footer opens with 'conectix', marks Disk Type 2 (Fixed), records timestamp 789,004,800 (2025-01-01 00:00:00 UTC), 512-byte virtual size and one's-complement checksum 0xFFFFE8AA.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 2] All multi-byte integers in the VHD footer (and dynamic disk header) are **big-endian**, unlike most PC disk formats.
- [SOURCE 1][SOURCE 2] Microsoft’s VHD documentation gives a `2,040 GB` maximum size for dynamic and differencing VHD disks (a fixed VHD has no Block Allocation Table); `VHDX` raises the virtual disk limit to `64 TB`.
- [SOURCE 2] The VHD epoch is `2000-01-01 00:00:00 UTC` (not the 1970 Unix epoch).
- [SOURCE 1][TESTED] Microsoft specifies `3 MB` as the minimum size for a virtual hard disk; this 1,024-byte sample is an illustrative fixed VHD footer fixture with artificial CHS geometry (`C=1, H=1, S=1`). Tools such as `qemu-img` need `-f vpc` to identify fixed VHDs because byte 0 holds raw disk data rather than `conectix`.

## Questions and answers

**Why does a fixed VHD put `conectix` at the end of the file instead of offset 0?** [SOURCE 2] Because a fixed VHD is a raw disk image with a 512-byte footer appended, so raw sector tools can read the disk straight from byte 0 while VHD-aware tools inspect the last 512 bytes. Dynamic and differencing VHDs place a copy of the footer at byte 0 as well.

**What byte order does the VHD footer use?** [SOURCE 2] All multi-byte integers in the 512-byte `conectix` footer (and dynamic disk header) are stored in big-endian byte order, unlike most PC disk formats.

**What does `Data Offset = 0xFFFFFFFFFFFFFFFF` mean?** [SOURCE 2] In a fixed VHD (`Disk Type = 2`) there is no dynamic disk header, so `Data Offset` is set to all `0xFF` bytes. Dynamic (`3`) and differencing (`4`) VHDs point `Data Offset` to the 1,024-byte `cxsparse` dynamic header (usually at offset `512`).

**Does VHD include a checksum?** [SOURCE 2] Yes, for the footer (and dynamic header): a 32-bit one’s-complement sum of all 512 footer bytes with the checksum field zeroed (`0xFFFFE8AA` here). Virtual sector data itself is not checksummed.

## Web references

- [SOURCE 1] [Microsoft Learn: About VHD](https://learn.microsoft.com/en-us/windows/win32/vstor/about-vhd) (opened 2026-12-30; VHD disk types, 3 MB minimum size and 2,040 GB dynamic/differencing limit)
- [SOURCE 2] [Joachim Metz (`libvhdi`): Virtual Hard Disk (VHD) image format specification](https://raw.githubusercontent.com/libyal/libvhdi/main/documentation/Virtual%20Hard%20Disk%20(VHD)%20image%20format.asciidoc) (opened 2026-12-30; File footer structure, checksum calculation and disk types)
