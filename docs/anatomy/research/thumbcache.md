# Windows Thumbnail Cache (`thumbcache_*.db`)

**Summary.** [SOURCE 1] Since Windows Vista, Windows Explorer caches image thumbnails in `thumbcache_*.db` files: a 24-byte `CMMM` file header followed by sequential `CMMM` cache entries, each storing a 64-bit `ThumbnailCacheId` hash, two CRC-64 checksums, a UTF-16LE identifier string and a raw embedded PNG, JPEG or BMP thumbnail.

**Extension and MIME type.** `.db` (`thumbcache_32.db`, `thumbcache_96.db`, `thumbcache_256.db`, etc.), `application/octet-stream`.

**Specification.** [SOURCE 1][SOURCE 2][SOURCE 3] No official specification has ever been published by Microsoft. This sheet relies on Joachim Metz’s `libwtcdb` reverse-engineering specification and reference C source (`libwtcdb_crc.c`, `libwtcdb_cache_entry.c`).

**Posters.** [TESTED] none.

## Structure

[TESTED] This **complete, self-contained** 184-byte Windows 10/11 (format version `32`) `thumbcache_32.db` file holds one synthetic `CMMM` cache entry with hash `0x123456789ABCDEF0`, UTF-16LE identifier `"123456789abcdef0"`, 3 zero alignment bytes and a complete 69-byte 1×1 RGB PNG thumbnail, with both CRC-64 checksums computed via the exact `libwtcdb_crc.c` algorithm. No real Windows thumbnail cache was used.

Outside tools: `file` validated the extracted 69-byte PNG (`PNG image data, 1 x 1, 8-bit/color RGB, non-interlaced`). Neither `wtcdbinfo` (`libwtcdb-utils`, not packaged in Ubuntu apt) nor Windows `thumbcache_viewer` could be run in this Linux environment.

Run `python3 docs/anatomy/research/thumbcache-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | File signature | [TESTED] CMMM (43 4d 4d 4d). Windows thumbnail cache file magic. |
| 4 | 4 | hdr | Format version | [TESTED] 32 (Windows 10/11). Cache format version (20 Vista, 21 Win7, 30 Win8, 31 Win8.1, 32 Win10/11). |
| 8 | 4 | hdr | Cache type | [TESTED] 1 (thumbcache_32.db). Thumbnail size bucket (32x32 in version 32). |
| 12 | 4 | len | First cache entry offset | [TESTED] 24 (0x18). File offset of the first CMMM cache entry. |
| 16 | 4 | len | First available offset | [TESTED] 184 (0xb8). File offset where the next free cache entry begins. |
| 20 | 4 | len | Entry count | [TESTED] 1. Number of allocated cache entries in the file. |
| 24 | 4 | sig | Entry signature | [TESTED] CMMM. Per-entry magic matching the file header. |
| 28 | 4 | len | Cache entry size | [TESTED] 160 bytes. Total byte length of this entry including signature and payload. |
| 32 | 8 | hdr | Entry hash | [TESTED] 0x123456789ABCDEF0. 64-bit ThumbnailCacheId hash linking index and cache entries. |
| 40 | 12 | len | Identifier / Padding / Data sizes | [TESTED] 32 / 3 / 69 bytes. Byte lengths of UTF-16LE identifier, zero padding and thumbnail image. |
| 52 | 12 | hdr | Reserved / version fields | [TESTED] 0 (12 zero bytes). Version 30+ 4-byte and 8-byte fields observed as 0. |
| 64 | 8 | chk | Data checksum (CRC-64) | [TESTED] 0xf388080e625a7b3f (valid). Windows thumbcache CRC-64 (poly 0x92C64265D32139A4, init -1) over the 69-byte PNG. |
| 72 | 8 | chk | Header checksum (CRC-64) | [TESTED] 0xaab1fe02c8b182ce (valid). Windows thumbcache CRC-64 over the first 48 bytes of the entry header. |
| 80 | 32 | str | Identifier string | [TESTED] '123456789abcdef0' (UTF-16LE). Hexadecimal ThumbnailCacheId string without NUL terminator. |
| 112 | 3 | gap | Alignment padding | [TESTED] 3 zero bytes. Zero padding aligning the entry to an 8-byte boundary. |
| 115 | 69 | dat | Thumbnail image data | [TESTED] PNG 1x1 RGB (69 bytes). Complete embedded PNG image (IHDR, IDAT, IEND). |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Bytes 0–23 form the 24-byte CMMM header: version 32 (Windows 10/11), type 1 (thumbcache_32.db), first entry at 24.
2. [TESTED] Bytes 24–79 are the 56-byte v32 entry header with its 64-bit ThumbnailCacheId hash and two CRC-64 checksums (data and header).
3. [TESTED] Bytes 80–183 hold the UTF-16LE identifier '123456789abcdef0', 3 zero padding bytes and a complete 69-byte 1x1 PNG thumbnail.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Format version controls both cache-type numbering and entry header size: version `20` (Vista) has a 56-byte entry header with an 8-byte UTF-16 file extension; version `21` (Windows 7) drops the extension to 48 bytes; versions `30–32` (Windows 8–11) expand back to 56 bytes with 12 reserved/version bytes before the checksums.
- [SOURCE 1][SOURCE 2] The CRC-64 lookup table is extracted from Windows `thumbcache.dll` (reflected polynomial `0x92C64265D32139A4`, initial seed `0xFFFFFFFFFFFFFFFF`, no final XOR).
- [SOURCE 1] Thumbnails of deleted or external-drive pictures frequently remain in `thumbcache_*.db` after the source files are removed, making the cache a staple forensic artefact.

## Questions and answers

**How do you recognise a Windows thumbnail cache file?** [SOURCE 1] Bytes `0–3` hold the ASCII magic `CMMM` (`43 4d 4d 4d`), followed at bytes `4–7` by the little-endian format version (`20`, `21`, `30`, `31` or `32`). Companion index files (`thumbcache_idx.db`) use `IMMM`.

**Where is the actual thumbnail image stored?** [SOURCE 1] Inside each `CMMM` cache entry, immediately after the 56-byte entry header (in v30–32), the UTF-16LE identifier string and optional zero padding, as a raw embedded PNG, JPEG or BMP stream.

**Does `thumbcache_*.db` include a checksum?** [SOURCE 1][SOURCE 2][SOURCE 3] Yes, per entry. Each cache entry stores two 64-bit weak CRC-64 checksums (polynomial `0x92C64265D32139A4`, initial value `-1`): one over the embedded thumbnail bytes and one over the first 48 bytes (v20/v30–32) or 40 bytes (v21) of the entry header. The 24-byte file header has no checksum.

## Web references

- [SOURCE 1] [Joachim Metz, `libwtcdb` — Windows Explorer Thumbnail Cache database file format specification](https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc) (opened 2026-12-30; Overview, Format versions, Cache file header, Cache types v32, Cache entry v30+)
- [SOURCE 2] [`libwtcdb` CRC-64 implementation (`libwtcdb_crc.c`)](https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c) (opened 2026-12-30; 256-entry lookup table and `libwtcdb_crc64_weak_calculate`)
- [SOURCE 3] [`libwtcdb` cache entry parser (`libwtcdb_cache_entry.c`)](https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c) (opened 2026-12-30; v30–32 header fields and initial CRC-64 seed `-1`)
