# CAB

**Summary.** [SOURCE 1] A Microsoft Cabinet groups files into folders of data blocks. Each file record names a folder and a byte range within its decoded data. Blocks can be stored or compressed.

**Extension and MIME type.** [SOURCE 2] `.cab`, `application/vnd.ms-cab-compressed`.

**Specification.** [SOURCE 1] Microsoft *Cabinet Format*, including the Cabinet File Format and Checksum Method sections.

**Posters.** [TESTED] `cab`.

## Structure

[TESTED] This 81-byte version 1.3 cabinet stores one text file in one uncompressed block. Run `python3 docs/anatomy/research/cab-check.py`. The checker follows both pointers, recomputes the checksum and extracts the file through libarchive.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Signature | [TESTED] MSCF. Identifies a cabinet. |
| 4 | 4 | hdr | Reserved 1 | [TESTED] 0. Reserved field. |
| 8 | 4 | len | Cabinet size | [TESTED] 81 bytes. Total size of this cabinet. |
| 12 | 4 | hdr | Reserved 2 | [TESTED] 0. Reserved field. |
| 16 | 4 | len | First file record | [TESTED] Byte 44. Absolute offset of the first CFFILE. |
| 20 | 4 | hdr | Reserved 3 | [TESTED] 0. Reserved field. |
| 24 | 1 | hdr | Minor version | [TESTED] 3. Minor part of version 1.3. |
| 25 | 1 | hdr | Major version | [TESTED] 1. Major part of version 1.3. |
| 26 | 2 | len | Folder count | [TESTED] 1 folder. One CFFOLDER follows the header. |
| 28 | 2 | len | File count | [TESTED] 1 file. One CFFILE follows the folder record. |
| 30 | 2 | hdr | Header flags | [TESTED] 0x0000. The optional header fields are absent. |
| 32 | 2 | hdr | Set ID | [TESTED] 0. Cabinet set identifier. |
| 34 | 2 | hdr | Cabinet number | [TESTED] 0. First cabinet in the set. |
| 36 | 4 | len | First data block | [TESTED] Byte 66. Absolute offset of the first CFDATA. |
| 40 | 2 | len | Data block count | [TESTED] 1 block. One CFDATA record belongs to this folder. |
| 42 | 2 | hdr | Compression | [TESTED] None. Block payload is stored directly. |
| 44 | 4 | len | File size | [TESTED] 7 bytes. Size after decompression. |
| 48 | 4 | len | Offset in folder | [TESTED] 0 bytes. Start of the decoded folder data. |
| 52 | 2 | hdr | Folder index | [TESTED] Folder 0. Selects the sole CFFOLDER entry. |
| 54 | 2 | hdr | DOS date | [TESTED] 1980-01-01. Packed year, month and day. |
| 56 | 2 | hdr | DOS time | [TESTED] 00:00:00. Packed hours, minutes and two-second units. |
| 58 | 2 | hdr | Attributes | [TESTED] 0x0020. Only the archive attribute is set. |
| 60 | 6 | str | File name | [TESTED] a.txt. ASCII name terminated by NUL. |
| 66 | 4 | chk | Checksum | [TESTED] 0x6551207A. XOR fold over the payload and size fields. |
| 70 | 2 | len | Stored size | [TESTED] 7 bytes. Bytes stored in this block. |
| 72 | 2 | len | Decoded size | [TESTED] 7 bytes. Bytes yielded by this block. |
| 74 | 7 | dat | File data | [TESTED] wave A followed by LF. The only file's uncompressed bytes. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Use the cabinet size and file-record pointer. The folder record follows the fixed header.
2. [TESTED] Follow the folder's data-block pointer. The CFFILE record selects that folder and byte offset zero.
3. [TESTED] Check both lengths and recompute the checksum. Read the seven bytes directly.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Cabinet sets can span several files. Special folder indexes on file records indicate whether content continues from a previous cabinet or into the next.
- [SOURCE 1] Header flags can add previous and next cabinet names or reserve areas. The sample has all these flags clear. [TESTED]
- [TESTED] This map has one cabinet, one folder and a single stored block. It does not show MSZIP, Quantum or LZX.

## Questions and answers

**What identifies a cabinet?** [SOURCE 1] `MSCF` at the start of the fixed header.

**What are the four main record types?** [SOURCE 1] `CFHEADER` describes the cabinet. `CFFOLDER` describes a folder of blocks. `CFFILE` describes a file. `CFDATA` carries block data.

**Is a folder a path on disk?** [SOURCE 1] A cabinet folder is a unit of compression. File path information belongs to the file name in a `CFFILE` record.

**How do I locate a stored file?** [SOURCE 1] Follow the file's folder index. The folder gives the first block's cabinet offset. The file gives its own offset in the decoded folder and its decoded size.

**How does the block checksum work?** [SOURCE 1] XOR little-endian 32-bit words over the data, then continue the fold over the size fields and any relevant reserve bytes. A short tail is folded with its first byte in the highest occupied position. Zero in the checksum field means no checksum was supplied.

**Why do the two block sizes match?** [TESTED] This block is stored and wholly inside one cabinet. Both sizes are seven bytes.

## Web references

- [SOURCE 1] [Microsoft Cabinet Format](https://learn.microsoft.com/en-us/previous-versions/bb417343(v=msdn.10))
- [SOURCE 2] [IANA cabinet media type registration](https://www.iana.org/assignments/media-types/application/vnd.ms-cab-compressed)
