# macOS .DS_Store

**Summary.** [SOURCE 1] Apple’s Finder stores per-directory view settings, icon positions and Spotlight comments in `.DS_Store`, a big-endian binary database layering a `Bud1` buddy allocator (whose offsets are measured from byte 4) underneath a `DSDB` B-tree of UTF-16BE attribute records.

**Extension and MIME type.** `.DS_Store` (dotfile name, no extension), `application/octet-stream`.

**Specification.** [SOURCE 1] No official specification has ever been published by Apple. This sheet relies on Wim Lewis’s community reverse-engineering specification `Mac::Finder::DSStore` (`DSStoreFormat.pod`), building on Mark Mentovai’s original Mozilla wiki notes.

**Posters.** [TESTED] none.

## Structure

[TESTED] Both samples below are **cut-outs** taken from a complete synthetic **16,388-byte** `.DS_Store` file built and read back with the independent Python `ds_store` package (no real macOS `.DS_Store` was used). Neither cut-out can be opened on its own by Finder or `ds_store`:

- **`dsstore_header.bin`** (68 bytes, file offset `0`): the 4-byte alignment prefix `00 00 00 01`, the 32-byte `Bud1` header (`0x0004–0x0023`) and the 20-byte `DSDB` B-tree master record in a 32-byte allocation (`0x0024–0x0043`).
- **`dsstore_leaf.bin`** (116 bytes, **original file offset `0x2004` / 8,196**): the B-tree leaf node header (`P = 0`, `count = 2`) and both synthetic records for `codex.txt` (`Iloc` icon centre `x=100, y=120` and `cmmt` `"CODEX sample"`).

Command used to create and verify the full 16,388-byte `.DS_Store` (in a temporary virtual environment with `ds-store`; macOS Finder was not available on Linux):

```python
from ds_store import DSStore, DSStoreEntry
import struct
with DSStore.open("sample.DS_Store", "w+") as d:
    d.insert(DSStoreEntry("codex.txt", b"Iloc", b"blob", struct.pack(">II6sH", 100, 120, b"\xff"*6, 0)))
    d.insert(DSStoreEntry("codex.txt", b"cmmt", b"ustr", "CODEX sample"))
```

Run `python3 docs/anatomy/research/dsstore-check.py` to emit and check both cut-outs.

<!-- BEGIN GENERATED sample structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Alignment prefix | [TESTED] 0x00000001. Fixed 4-byte prefix; all buddy-allocator offsets are relative to byte 4. |
| 4 | 4 | sig | Buddy magic | [TESTED] Bud1 (42 75 64 31). Buddy-allocator header signature. |
| 8 | 4 | len | Bookkeeping offset | [TESTED] 0x00000800 (file 0x0804). Allocator-relative offset to the bookkeeping metadata block. |
| 12 | 4 | len | Bookkeeping size | [TESTED] 0x00000800 (2,048 bytes). Size of the bookkeeping metadata block. |
| 16 | 4 | chk | Duplicate offset | [TESTED] 0x00000800 (matches). Second copy of the bookkeeping offset; Finder refuses to read the file if they differ. |
| 20 | 16 | hdr | Unknown header tail | [TESTED] 16 bytes. 16-byte unknown tail of the 32-byte header block. |
| 36 | 4 | len | DSDB root block ID | [TESTED] 2 (file 0x2004). Buddy block index of the B-tree root node. |
| 40 | 4 | hdr | Internal levels | [TESTED] 0 (height 1). Number of internal B-tree levels; 0 means the root is a leaf. |
| 44 | 4 | len | Record count | [TESTED] 2. Total number of Finder attribute records in the tree. |
| 48 | 4 | len | Node count | [TESTED] 1. Number of B-tree nodes excluding this DSDB header block. |
| 52 | 4 | len | Page size | [TESTED] 0x00001000 (4,096 bytes). Observed value 0x1000, presumed B-tree node page size. |
| 56 | 12 | gap | Block padding | [TESTED] 12 zero bytes. Unused tail rounding the 20-byte DSDB master record to a 32-byte buddy allocation. |
<!-- END GENERATED sample structure -->

### Second sample: B-tree leaf node (`dsstore_leaf.bin`, original file offset `0x2004` / 8,196)

<!-- BEGIN GENERATED leaf structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | hdr | Rightmost child P | [TESTED] 0 (leaf node). Zero marks a leaf node; non-zero gives the rightmost child block ID. |
| 4 | 4 | len | Record count | [TESTED] 2. Number of attribute records stored in this node. |
| 8 | 22 | str | Record 0 filename | [TESTED] 'codex.txt' (9 UTF-16BE chars). 4-byte character count followed by big-endian UTF-16 filename. |
| 30 | 8 | sig | Record 0 structure / type | [TESTED] Iloc / blob. FourCharCode structure ID (icon location) and data type. |
| 38 | 20 | dat | Record 0 Iloc payload | [TESTED] len=16, x=100, y=120. 4-byte blob length plus 16-byte icon centre coordinates and tail. |
| 58 | 22 | str | Record 1 filename | [TESTED] 'codex.txt' (9 UTF-16BE chars). 4-byte character count followed by big-endian UTF-16 filename. |
| 80 | 8 | sig | Record 1 structure / type | [TESTED] cmmt / ustr. FourCharCode structure ID (Spotlight comment) and Unicode string type. |
| 88 | 28 | str | Record 1 cmmt payload | [TESTED] 'CODEX sample' (12 UTF-16BE chars). 4-byte character count followed by big-endian UTF-16 string. |
<!-- END GENERATED leaf structure -->

## Reading tour

<!-- BEGIN GENERATED sample tour -->
1. [TESTED] Bytes 0–35 hold the 4-byte alignment prefix (1) and the 32-byte Bud1 header with its duplicated 0x800 bookkeeping offset.
2. [TESTED] Bytes 36–67 hold the 20-byte DSDB B-tree master record in a 32-byte allocation: root block 2, 0 internal levels, 2 records, 1 node, observed 0x1000 page size and 12 padding bytes.
<!-- END GENERATED sample tour -->

<!-- BEGIN GENERATED leaf tour -->
1. [TESTED] Bytes 0–7 (file offset 0x2004) open the leaf node: P=0 confirms a leaf and count=2 lists two records.
2. [TESTED] Bytes 8–57 store the Iloc blob for 'codex.txt', placing its icon centre at x=100, y=120.
3. [TESTED] Bytes 58–115 store the cmmt Unicode string 'CODEX sample' for 'codex.txt'.
<!-- END GENERATED leaf tour -->

## Limits

- [SOURCE 1] Every buddy-allocator offset (in the `Bud1` header, block-address table and free lists) is relative to byte `4`, not byte `0`. Forgetting that 4-byte shift means every block is read four bytes too early.
- [SOURCE 1] Each entry in the block-address table packs `(offset & ~0x1F) | log2(size)`, forcing every allocated block to be a power of two at least 32 bytes (`2^5`) and aligned to 32 bytes.
- [SOURCE 1] `.DS_Store` files are a common information-disclosure artefact: when accidentally deployed to a web server or archived, they reveal filenames, comments and window geometry stored for that directory.

## Questions and answers

**Why is `Bud1` at offset 4 instead of offset 0?** [SOURCE 1] Bytes `0–3` hold the constant alignment prefix `00 00 00 01`, and the buddy allocator treats byte `4` as address `0` of its 2 GiB address space.

**How are records stored inside `.DS_Store`?** [SOURCE 1] The buddy allocator’s directory maps `"DSDB"` to a 20-byte B-tree master record (in a 32-byte allocation here), whose root block ID points to 4,096-byte B-tree nodes sorted case-insensitively by UTF-16BE filename and then by FourCharCode structure ID.

**Does `.DS_Store` include a checksum?** [SOURCE 1] No. The `Bud1` header duplicates the bookkeeping block offset at bytes `8–11` and `16–19` (and Finder refuses to read the file if they differ), but modified bytes inside B-tree records go undetected.

## Web references

- [SOURCE 1] [Wim Lewis, `Mac::Finder::DSStore` — `DSStoreFormat.pod`](https://metacpan.org/dist/Mac-Finder-DSStore/view/DSStoreFormat.pod) (opened 2026-12-30; Overview, Records, B-Tree and Buddy Allocator)
