# Binary property list (bplist00)

**Summary.** [SOURCE 1] Apple’s binary property list format (`bplist00`) stores dictionaries, arrays, strings, numbers, dates, booleans and data in an indexed object table, reached through an offset table described by a fixed 32-byte trailer.

**Extension and MIME type.** `.plist`, `application/x-plist` (or `application/octet-stream`).

**Specification.** [SOURCE 1] Apple’s open-source CoreFoundation `CFBinaryPList.c` header format comment (lines 239–284) and trailer serialisation, with [SOURCE 2] Python 3.12 `plistlib` documentation; verified against Python’s `plistlib.loads`.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 81-byte `bplist00` sample encodes `{"active": true, "count": 42, "name": "CODEX"}` with seven objects, 1-byte offsets and 1-byte object references.

Run `python3 docs/anatomy/research/bplist-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 8 | sig | Magic and version | [TESTED] bplist00. Identifies a version 00 Apple binary property list. |
| 8 | 1 | hdr | Root dict marker | [TESTED] 0xD3 (3 entries). High nibble D is dict; low nibble 3 is entry count. |
| 9 | 3 | dat | Key refs | [TESTED] 1, 2, 3. Three 1-byte object-table indices for dictionary keys. |
| 12 | 3 | dat | Value refs | [TESTED] 4, 5, 6. Three 1-byte object-table indices for dictionary values. |
| 15 | 7 | str | Object 1 (active) | [TESTED] active. 0x56 ASCII string, 6 bytes. |
| 22 | 6 | str | Object 2 (count) | [TESTED] count. 0x55 ASCII string, 5 bytes. |
| 28 | 5 | str | Object 3 (name) | [TESTED] name. 0x54 ASCII string, 4 bytes. |
| 33 | 1 | dat | Object 4 (true) | [TESTED] 0x09 (true). Single-byte boolean true. |
| 34 | 2 | dat | Object 5 (42) | [TESTED] 42 (0x10 2A). 1-byte integer (2^0 bytes). |
| 36 | 6 | str | Object 6 (CODEX) | [TESTED] CODEX. 0x55 ASCII string, 5 bytes. |
| 42 | 7 | len | Object offsets | [TESTED] 8, 15, 22, 28, 33, 34, 36. Seven 1-byte file offsets pointing to each object marker. |
| 49 | 5 | gap | Unused bytes | [TESTED] 5 zero bytes. Reserved padding bytes in the 32-byte trailer. |
| 54 | 1 | hdr | Sort version | [TESTED] 0. Sort version byte. |
| 55 | 1 | hdr | Offset entry size | [TESTED] 1 byte. Byte width of each entry in the offset table. |
| 56 | 1 | hdr | Object ref size | [TESTED] 1 byte. Byte width of each object index inside containers. |
| 57 | 8 | len | Object count | [TESTED] 7 objects. Big-endian uint64 count of encoded objects. |
| 65 | 8 | hdr | Top object index | [TESTED] 0. Big-endian uint64 index of the root object. |
| 73 | 8 | len | Offset table offset | [TESTED] 42 (0x2A). Big-endian uint64 file offset of the offset table. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] The file begins with 'bplist00' (8 bytes).
2. [TESTED] Read the 32-byte trailer from the end first to find the offset table at byte 42 and 7 objects.
3. [TESTED] The 7-byte offset table points to each object inside the object table.
4. [TESTED] Object 0 (0xD3) maps keys 1–3 ('active', 'count', 'name') to values 4–6 (true, 42, 'CODEX').
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] All multi-byte integers in the offset table and trailer are big-endian.
- [SOURCE 1] Containers store object-table indices rather than inline child bytes, so repeated values can share a single entry.
- [TESTED] This sample uses 1-byte offsets, 1-byte references, ASCII strings, a boolean and a 1-byte integer only.

## Questions and answers

**Why do readers parse the trailer first?** [SOURCE 1] The fixed 32-byte trailer at the end of the file gives the object count, entry widths, root object index and starting offset of the offset table.

**What does `0xD3` mean?** [SOURCE 1] High nibble `D` selects a dictionary and low nibble `3` gives the number of key-value pairs. Three key refs follow, then three value refs.

**How are object references sized?** [SOURCE 1] The trailer’s `objectRefSize` byte gives the width in bytes (here `1`), while `offsetIntSize` gives the width of each offset-table entry.

**How are strings stored?** [SOURCE 1] Marker nibble `5` stores ASCII strings and nibble `6` stores UTF-16BE strings; nibble `F` in the low bits introduces a following integer length.

**Does `bplist00` include a checksum?** [SOURCE 1] No. A reader can check that the header and trailer make sense, but a changed value inside goes unnoticed.

## Web references

- [SOURCE 1] [Apple CoreFoundation `CFBinaryPList.c`](https://raw.githubusercontent.com/apple-oss-distributions/CF/main/CFBinaryPList.c) (opened 2026-12-30; header format comment lines 239–284 and trailer serialisation lines 660–710)
- [SOURCE 2] [Python 3.12 `plistlib` documentation](https://docs.python.org/3.12/library/plistlib.html) (opened 2026-12-30; binary property list format)
