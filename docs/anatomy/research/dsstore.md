# .DS_Store (macOS Finder Directory Metadata)

## 1. Sources (opened 2026-12-30)

Apple has never published an official specification for `.DS_Store`. Every field below is grounded in the primary community reverse-engineering specification:

1. **Wim Lewis, `Mac::Finder::DSStore` — `DSStoreFormat.pod`** (based on Mark Mentovai's original Mozilla wiki reverse-engineering notes) — <https://metacpan.org/dist/Mac-Finder-DSStore/view/DSStoreFormat.pod>
   - Sections used: `OVERVIEW`, `FILE FORMAT` (`Records`, `B-Tree`, `Buddy Allocator`).

## 2. Format overview

- **Magic & offset**: Big-endian 4-byte alignment prefix `00 00 00 01` at offset `0`, followed immediately at offset `4` by the 4-byte buddy-allocator signature `Bud1` (`42 75 64 31`). All buddy-allocator offsets are relative to byte `4`, not byte `0`.
- **Byte order**: Big-endian (`>`) throughout headers, B-tree metadata, record lengths and UTF-16BE strings.
- **Structure**: A `.DS_Store` file combines two layers:
  1. **Buddy allocator**: Manages power-of-two blocks (`2^5` = 32 bytes up to `2^31`) in a notional 2 GiB address space. The 32-byte `Bud1` header points to a bookkeeping block containing the allocated-block table (packed `(offset & ~0x1F) | log2(size)`), a directory mapping `"DSDB"` to the B-tree master block ID, and 32 power-of-two free lists.
  2. **B-tree (`DSDB`)**: A 20-byte master block (root block ID, internal level count, record count, node count, page size `0x1000`) pointing to leaf and internal nodes. Each record holds a big-endian UTF-16 filename, a 4-byte FourCharCode structure ID (`Iloc`, `cmmt`, `bwsp`, `fwi0`, `vstl`, etc.), a 4-byte data type (`blob`, `ustr`, `long`, `shor`, `bool`, `type`, `comp`, `dutc`), and its payload.
- **Integrity / checksum**: No file-wide checksum or MAC. The only built-in consistency check is the duplicated bookkeeping offset at bytes `8..11` and `16..19` of the `Bud1` header; Finder refuses to read the file if those two copies disagree. Changes inside B-tree records go undetected.
- **Forensic & security relevance**: `.DS_Store` files record filenames, icon positions, Spotlight comments and window layout even for files later deleted or hidden, and when accidentally uploaded to web servers they disclose directory listings.

## 3. Samples (two cut-outs from a 16,388-byte synthetic `.DS_Store`)

All content is synthetic; no real macOS `.DS_Store` was used. A complete 16,388-byte `.DS_Store` was generated with the independent Python `ds_store` package (installed in a temporary virtual environment) and read back by `ds_store.DSStore.open(..., 'r')` to verify both records (`codex.txt` `Iloc` at `(100, 120)` and `cmmt` `"CODEX sample"`):

```python
from ds_store import DSStore, DSStoreEntry
import struct
with DSStore.open("sample.DS_Store", "w+") as d:
    d.insert(DSStoreEntry("codex.txt", b"Iloc", b"blob", struct.pack(">II6sH", 100, 120, b"\xff"*6, 0)))
    d.insert(DSStoreEntry("codex.txt", b"cmmt", b"ustr", "CODEX sample"))
```

Because the allocator places the 2,048-byte bookkeeping block at `0x0804` and the 8,192-byte B-tree leaf block at `0x2004`, the full file is 16,388 bytes. Two small cut-outs are stored instead; neither cut-out can be opened on its own by Finder or `ds_store`:

1. **`dsstore_header.bin`** (68 bytes, file offset `0x0000`–`0x0043`): 4-byte prefix `00 00 00 01`, 32-byte `Bud1` header, and 32-byte `DSDB` B-tree master block.
2. **`dsstore_leaf.bin`** (116 bytes, original file offset `0x2004` / 8,196): Leaf node header (`P = 0`, `count = 2`) and both complete attribute records (`Iloc` and `cmmt`) for `codex.txt`.

Outside tools: `ds_store` (Python package) created and verified the complete 16,388-byte `.DS_Store`. macOS Finder was not available on Linux.

## 4. Byte map

<!-- TABLE:START -->
### dsstore_header.bin (68 B cut-out, file offset 0x0000)

| Offset | Len | Kind | Field | Value |
|---:|---:|---|---|---|
| `0x0000` | 4 | sig | Alignment prefix | `0x00000001` |
| `0x0004` | 4 | sig | Buddy magic | `Bud1 (42 75 64 31)` |
| `0x0008` | 4 | len | Bookkeeping offset | `0x00000800 (file 0x0804)` |
| `0x000c` | 4 | len | Bookkeeping size | `0x00000800 (2,048 bytes)` |
| `0x0010` | 4 | chk | Duplicate offset | `0x00000800 (matches)` |
| `0x0014` | 16 | hdr | Header reserved bytes | `16 bytes` |
| `0x0024` | 4 | len | DSDB root block ID | `2 (file 0x2004)` |
| `0x0028` | 4 | hdr | Internal levels | `0 (height 1)` |
| `0x002c` | 4 | len | Record count | `2` |
| `0x0030` | 4 | len | Node count | `1` |
| `0x0034` | 4 | len | Page size | `0x00001000 (4,096 bytes)` |
| `0x0038` | 12 | pad | Block padding | `12 zero bytes` |

### dsstore_leaf.bin (116 B cut-out, original file offset 0x2004)

| Offset | Len | Kind | Field | Value |
|---:|---:|---|---|---|
| `0x0000` | 4 | hdr | Rightmost child P | `0 (leaf node)` |
| `0x0004` | 4 | len | Record count | `2` |
| `0x0008` | 22 | str | Record 0 filename | `'codex.txt' (9 UTF-16BE chars)` |
| `0x001e` | 8 | sig | Record 0 structure / type | `Iloc / blob` |
| `0x0026` | 20 | dat | Record 0 Iloc payload | `len=16, x=100, y=120` |
| `0x003a` | 22 | str | Record 1 filename | `'codex.txt' (9 UTF-16BE chars)` |
| `0x0050` | 8 | sig | Record 1 structure / type | `cmmt / ustr` |
| `0x0058` | 28 | str | Record 1 cmmt payload | `'CODEX sample' (12 UTF-16BE chars)` |
<!-- TABLE:END -->
