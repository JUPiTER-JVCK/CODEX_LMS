# CPIO

**Summary.** [SOURCE 1] A cpio archive stores entries in order. Each entry has a header, a file name and any file contents. The variants differ in numeric encoding and alignment.

**Extension and MIME type.** [SOURCE 3] `.cpio`, commonly `application/x-cpio`.

**Specification.** [SOURCE 1] The Linux kernel's initramfs buffer format documents the `newc` and `crc` records. [SOURCE 2] The libarchive `cpio(5)` manual distinguishes the older variants.

**Posters.** [TESTED] `cpio-bin`, `cpio-ascii`.

## Structure

[TESTED] The 248-byte sample uses the System V CRC variant, `070702`. It contains one text file and a `TRAILER!!!` entry. Run `python3 docs/anatomy/research/cpio-check.py`. The checker verifies the names, lengths, padding and both data sums, then compares the file opened through libarchive.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 6 | sig | Magic | [TESTED] 070702. Identifies the CRC variant. |
| 6 | 8 | hdr | Inode | [TESTED] Inode 1. File identifier within its device. |
| 14 | 8 | hdr | Mode | [TESTED] 0o100644. File type and permission bits encoded as hexadecimal text. |
| 22 | 8 | hdr | User ID | [TESTED] UID 0. Numeric owner. |
| 30 | 8 | hdr | Group ID | [TESTED] GID 0. Numeric group. |
| 38 | 8 | len | Link count | [TESTED] 1 link. Number of hard links. |
| 46 | 8 | hdr | Modification time | [TESTED] Unix time 0. Seconds since the Unix epoch. |
| 54 | 8 | len | File size | [TESTED] 7 bytes. Length before alignment padding. |
| 62 | 8 | hdr | Device major | [TESTED] 0. Major number of the originating device. |
| 70 | 8 | hdr | Device minor | [TESTED] 0. Minor number of the originating device. |
| 78 | 8 | hdr | Special device major | [TESTED] 0. Device number field for special files. |
| 86 | 8 | hdr | Special device minor | [TESTED] 0. Device number field for special files. |
| 94 | 8 | len | Name size | [TESTED] 6 bytes. Includes the terminating NUL. |
| 102 | 8 | chk | Data sum | [TESTED] 0x0000021E. Unsigned sum of the file bytes modulo 2³². |
| 110 | 6 | str | File name | [TESTED] a.txt. NUL-terminated name. |
| 116 | 7 | dat | File contents | [TESTED] wave A followed by LF. The seven bytes counted by the file header. |
| 123 | 1 | gap | Data padding | [TESTED] 1 zero byte. Aligns the next header to four bytes. |
| 124 | 6 | sig | Magic | [TESTED] 070702. Identifies the CRC variant. |
| 130 | 8 | hdr | Inode | [TESTED] Inode 0. File identifier within its device. |
| 138 | 8 | hdr | Mode | [TESTED] 0o0. File type and permission bits encoded as hexadecimal text. |
| 146 | 8 | hdr | User ID | [TESTED] UID 0. Numeric owner. |
| 154 | 8 | hdr | Group ID | [TESTED] GID 0. Numeric group. |
| 162 | 8 | len | Link count | [TESTED] 1 link. Number of hard links. |
| 170 | 8 | hdr | Modification time | [TESTED] Unix time 0. Seconds since the Unix epoch. |
| 178 | 8 | len | File size | [TESTED] 0 bytes. Length before alignment padding. |
| 186 | 8 | hdr | Device major | [TESTED] 0. Major number of the originating device. |
| 194 | 8 | hdr | Device minor | [TESTED] 0. Minor number of the originating device. |
| 202 | 8 | hdr | Special device major | [TESTED] 0. Device number field for special files. |
| 210 | 8 | hdr | Special device minor | [TESTED] 0. Device number field for special files. |
| 218 | 8 | len | Name size | [TESTED] 11 bytes. Includes the terminating NUL. |
| 226 | 8 | chk | Data sum | [TESTED] 0x00000000. Unsigned sum of the file bytes modulo 2³². |
| 234 | 11 | str | File name | [TESTED] TRAILER!!!. NUL-terminated name. |
| 245 | 3 | gap | Name padding | [TESTED] 3 zero bytes. Aligns the next position to four bytes. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read 070702 and the ASCII hexadecimal header. Count the NUL as part of the name size.
2. [TESTED] Read seven bytes, compare their sum with c_check and skip the alignment byte.
3. [TESTED] Read the TRAILER!!! entry. Its size and data sum are zero.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] The `newc` and `crc` size and checksum fields have eight hexadecimal digits. The data sum wraps modulo 2³².
- [SOURCE 2] The binary variants store numbers in binary and add padding for two-byte alignment. The portable ASCII variant, `odc`, uses octal fields and has no alignment padding between the name and file data. The newer ASCII variants use hexadecimal fields and four-byte alignment.
- [TESTED] The sample maps one regular file and a trailer. It does not represent linked files, special files or an enclosing compressed initramfs buffer.

## Questions and answers

**What is the difference between `070701` and `070702`?** [SOURCE 1] Both use the same ASCII hexadecimal layout. `070701` is `newc` and has zero in the check field. `070702` stores a sum over the file data.

**Is the CRC variant's check a polynomial CRC?** [SOURCE 1] It is the unsigned byte sum of the file data modulo 2³².

**What counts towards the name size?** [SOURCE 1] The terminating NUL counts. The alignment padding after the name is separate.

**What changes for an old archive?** [SOURCE 2] The binary magic has numeric value octal `070707`. Portable ASCII `odc` starts with the six text bytes `070707`. Choose the header layout before trying to read sizes.

**How does the sample mark the end?** [TESTED] A header names `TRAILER!!!` and gives it a zero data size. [SOURCE 1] The kernel's initramfs grammar also permits omitting this trailer.

**How do I find the next header?** [SOURCE 1] For this variant, round the name end up to a four-byte offset. Advance by the data size and round up to four bytes again.

## Web references

- [SOURCE 1] [Linux kernel initramfs buffer format](https://www.kernel.org/doc/html/latest/driver-api/early-userspace/buffer-format.html)
- [SOURCE 2] [libarchive cpio(5) format manual](https://manpages.debian.org/unstable/libarchive-dev/cpio.5.en.html)
- [SOURCE 3] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
