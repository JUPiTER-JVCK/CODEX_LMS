# Windows Thumbnail Cache (`thumbcache_*.db`)

**Summary.** [SOURCE 1][SOURCE 4] Since Windows Vista, Windows Explorer caches image thumbnails in `thumbcache_*.db` files: a 24-byte `CMMM` file header followed by sequential `CMMM` cache entries, each storing a 64-bit `ThumbnailCacheId` hash, two CRC-64 checksums, a UTF-16LE identifier string and an optional embedded PNG, JPEG or BMP thumbnail (entries can have zero data bytes; `thumbcache_viewer` also reads width and height fields in Windows 8–11).

**Extension and MIME type.** `.db` (`thumbcache_32.db`, `thumbcache_96.db`, `thumbcache_256.db`, etc.), `application/octet-stream`.

**Specification.** [SOURCE 1][SOURCE 2][SOURCE 3][SOURCE 4] No official specification has ever been published by Microsoft. This sheet relies on two public reverse-engineering sources: Eric Kutcher’s `thumbcache_viewer` (`read_thumbcache.h`, which matches the repository’s `thumbcache.hexpat` pattern) and Joachim Metz’s `libwtcdb` specification and reference C source (`libwtcdb_crc.c`, `libwtcdb_cache_entry.c`).

**Posters.** [TESTED] none.

## Structure

[TESTED] This **complete, self-contained** 184-byte Windows 10/11 (format version `32`) `thumbcache_32.db` file follows the Windows 8.1/10 layout from `read_thumbcache.h` (`thumbcache_viewer`) and `thumbcache.hexpat`: a 24-byte file header (`magic`, `version`, `type`, `unknown`, `first_cache_entry`, `available_cache_entry`, with no entry count) and one synthetic 160-byte `CMMM` cache entry with hash `0x123456789ABCDEF0`, width `1`, height `1`, UTF-16LE identifier `"123456789abcdef0"`, 3 zero alignment bytes and a complete 69-byte 1×1 RGB PNG thumbnail. Both CRC-64 checksums are computed from the bytes via the exact `libwtcdb_crc.c` algorithm. No real Windows thumbnail cache was used.

Outside tools: `file` validated the extracted 69-byte PNG (`PNG image data, 1 x 1, 8-bit/color RGB, non-interlaced`). Neither `wtcdbinfo` (`libwtcdb-utils`, not packaged in Ubuntu apt) nor Windows `thumbcache_viewer` could be run in this Linux environment.

Run `python3 docs/anatomy/research/thumbcache-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | File signature | [TESTED] CMMM (43 4d 4d 4d). Windows thumbnail cache file magic. |
| 4 | 4 | hdr | Format version | [TESTED] 32 (Windows 10/11). Cache format version (e.g. 20 Vista, 21 Win7, 26/28/30 Win8, 31 Win8.1, 32 Win10/11). |
| 8 | 4 | hdr | Cache type | [TESTED] 1 (thumbcache_32.db). Thumbnail size bucket (32x32 in version 32). |
| 12 | 4 | hdr | Unknown header field | [TESTED] 0. 4-byte unknown field present in Windows 8.1/10 (v30–32) headers; there is no entry count. |
| 16 | 4 | len | First cache entry offset | [TESTED] 24 (0x18). File offset of the first CMMM cache entry. |
| 20 | 4 | len | First available offset | [TESTED] 184 (0xb8). File offset where the next free cache entry begins. |
| 24 | 4 | sig | Entry signature | [TESTED] CMMM. Per-entry magic matching the file header. |
| 28 | 4 | len | Cache entry size | [TESTED] 160 bytes. Total byte length of this entry including signature and payload. |
| 32 | 8 | hdr | Entry hash | [TESTED] 0x123456789ABCDEF0. 64-bit ThumbnailCacheId hash linking index and cache entries. |
| 40 | 12 | len | Identifier / Padding / Data sizes | [TESTED] 32 / 3 / 69 bytes. Byte lengths of UTF-16LE identifier, zero padding and thumbnail image. |
| 52 | 8 | hdr | Width / Height | [TESTED] 1 x 1 px. 32-bit thumbnail width (bytes 28–31) and height (bytes 32–35) per thumbcache_viewer and thumbcache.hexpat (libwtcdb leaves these unknown). |
| 60 | 4 | hdr | Unknown entry field | [TESTED] 0. 4-byte unknown field before the two CRC-64 checksums. |
| 64 | 8 | chk | Data checksum (CRC-64) | [TESTED] 0xf388080e625a7b3f (valid). Windows thumbcache CRC-64 (poly 0x92C64265D32139A4, init -1) over the 69-byte PNG. |
| 72 | 8 | chk | Header checksum (CRC-64) | [TESTED] 0x22ec8cdf905aba06 (valid). Windows thumbcache CRC-64 over the first 48 bytes of the entry header. |
| 80 | 32 | str | Identifier string | [TESTED] '123456789abcdef0' (UTF-16LE). Hexadecimal ThumbnailCacheId string without NUL terminator. |
| 112 | 3 | gap | Alignment padding | [TESTED] 3 zero bytes. Zero padding aligning the entry to an 8-byte boundary. |
| 115 | 69 | dat | Thumbnail image data | [TESTED] PNG 1x1 RGB (69 bytes). Complete embedded PNG image (IHDR, IDAT, IEND). |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Bytes 0–23 form the 24-byte CMMM header (Windows 10/11 v32 layout): magic, version 32, type 1, unknown 0, first entry at 24 and first available at 184 (no entry count).
2. [TESTED] Bytes 24–79 are the 56-byte v32 entry header with hash 0x123456789ABCDEF0, width 1, height 1 (per thumbcache_viewer) and both CRC-64 checksums (data 0xf388080e625a7b3f, header 0x22ec8cdf905aba06).
3. [TESTED] Bytes 80–183 hold the UTF-16LE identifier '123456789abcdef0', 3 zero padding bytes and a complete 69-byte 1x1 PNG thumbnail.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1][SOURCE 4] Public reverse-engineering descriptions disagree on two areas of the Windows 8.1/10 (version 30–32) layout:
  - **File header bytes 12–23**: `thumbcache_viewer` (`read_thumbcache.h`, `database_header_entry_info_v3`) and `thumbcache.hexpat` place a 4-byte unknown field at offset 12, `first_cache_entry` at offset 16 and `available_cache_entry` at offset 20, with no entry count; `libwtcdb` instead lists `first_cache_entry` at 12, `first_available` at 16 and `number_of_cache_entries` at 20 (the Vista/Windows 7 layout).
  - **Entry header bytes 28–39**: `thumbcache_viewer` (`database_cache_entry_8`, for versions 30–32) and `thumbcache.hexpat` (for version 32 only) identify bytes 28–31 as `width`, bytes 32–35 as `height` and bytes 36–39 as a 4-byte unknown field; `libwtcdb` leaves bytes 28–39 as two unknown fields (4 bytes + 8 bytes).
- [SOURCE 1][SOURCE 2] The CRC-64 lookup table is extracted from Windows `thumbcache.dll` (reflected polynomial `0x92C64265D32139A4`, initial seed `0xFFFFFFFFFFFFFFFF`, no final XOR).
- [SOURCE 1] Thumbnails of deleted or external-drive pictures frequently remain in `thumbcache_*.db` after the source files are removed, making the cache a staple forensic artefact.

## Questions and answers

**How do you recognise a Windows thumbnail cache file?** [SOURCE 1][SOURCE 4] Bytes `0–3` hold the ASCII magic `CMMM` (`43 4d 4d 4d`), followed at bytes `4–7` by the little-endian format version (for example `20` Vista, `21` Windows 7, `26`/`28`/`30` Windows 8 variants documented by `thumbcache_viewer` and `libwtcdb`, `31` Windows 8.1, `32` Windows 10/11). Companion index files (`thumbcache_idx.db`) use `IMMM`.

**Where is the actual thumbnail image stored?** [SOURCE 1][SOURCE 4] Inside a `CMMM` cache entry that carries image data (entries can have zero data bytes), immediately after the 56-byte entry header (in v30–32), the UTF-16LE identifier string and optional zero padding, as a raw embedded PNG, JPEG or BMP stream.

**Does `thumbcache_*.db` include a checksum?** [SOURCE 1][SOURCE 2][SOURCE 3] Yes, per entry. Each cache entry stores two 64-bit weak CRC-64 checksums (polynomial `0x92C64265D32139A4`, initial value `-1`): one over the embedded thumbnail bytes and one over the first 48 bytes (v20/v30–32) or 40 bytes (v21) of the entry header. The 24-byte file header has no checksum.

## Web references

- [SOURCE 1] [Joachim Metz, `libwtcdb` — Windows Explorer Thumbnail Cache database file format specification](https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc) (opened 2026-12-30; Overview, Format versions, Cache file header, Cache types v32, Cache entry v30+)
- [SOURCE 2] [`libwtcdb` CRC-64 implementation (`libwtcdb_crc.c`)](https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c) (opened 2026-12-30; 256-entry lookup table and `libwtcdb_crc64_weak_calculate`)
- [SOURCE 3] [`libwtcdb` cache entry parser (`libwtcdb_cache_entry.c`)](https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c) (opened 2026-12-30; v30–32 header fields and initial CRC-64 seed `-1`)
- [SOURCE 4] [Eric Kutcher, `thumbcache_viewer` — `read_thumbcache.h`](https://raw.githubusercontent.com/thumbcacheviewer/thumbcacheviewer/master/thumbcache_viewer/read_thumbcache.h) (opened 2026-12-30; `database_header_entry_info_v3` and `database_cache_entry_8` layout with width/height)
