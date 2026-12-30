# thumbcache (`thumbcache_*.db`, Windows Explorer Thumbnail Cache)

## 1. Sources (opened 2026-12-30)

Microsoft has never published an official specification for the Windows Explorer thumbnail cache (`thumbcache_*.db`). Every field and checksum calculation below is grounded in Joachim Metz's `libwtcdb` reverse-engineering specification and reference implementation:

1. **Joachim Metz, `libwtcdb` — Windows Explorer Thumbnail Cache database file format specification** — <https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc>
   - Sections used: `Overview`, `Common` (`Format versions`), `Cache file` (`File header`, `Cache types - format version 32`, `Cache entry - format version 30 (and later)`).
2. **`libwtcdb` CRC-64 reference implementation (`libwtcdb_crc.c`)** — <https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c>
   - Used to verify the exact 256-entry reflected CRC-64 table (polynomial `0x92C64265D32139A4`) and `libwtcdb_crc64_weak_calculate` loop.
3. **`libwtcdb` cache entry parser (`libwtcdb_cache_entry.c`)** — <https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c>
   - Used to verify version 30–32 header field layout and the `(uint64_t) -1` (`0xFFFFFFFFFFFFFFFF`) initial CRC-64 seed.

## 2. Format overview

- **Magic & offset**: 4-byte ASCII signature `CMMM` (`43 4d 4d 4d`) at offset `0` of the file header, and again at offset `0` of every cache entry. (The companion index file `thumbcache_idx.db` uses `IMMM`.)
- **Byte order**: Little-endian (`<`) for all integer fields; identifier strings are UTF-16LE without a BOM or NUL terminator.
- **Structure**:
  1. **24-byte file header**: `CMMM` magic, 32-bit format version (`20` Vista, `21` Windows 7, `30` Windows 8.0, `31` Windows 8.1, `32` Windows 10/11), 32-bit cache type (size bucket: in v32, `1` = `thumbcache_32.db` for 32×32 thumbnails), offset to first cache entry (`24`), offset to first available entry, and entry count.
  2. **Sequential `CMMM` cache entries**: Each v30–v32 entry opens with a 56-byte header (`CMMM`, total entry size, 64-bit `ThumbnailCacheId` entry hash, identifier byte length, padding byte length, image data byte length, 12 bytes of version/zero fields, 64-bit data CRC-64, 64-bit header CRC-64), followed by the UTF-16LE identifier string, optional zero alignment padding, and the raw embedded thumbnail image (typically JPEG, PNG or BMP).
- **Integrity / checksum**: Yes, per entry. Both the first 48 bytes of the entry header and the embedded thumbnail data carry a 64-bit weak CRC-64 (reflected polynomial `0x92C64265D32139A4`, initial value `0xFFFFFFFFFFFFFFFF`, no final XOR) matching the lookup table in Windows `thumbcache.dll`. The 24-byte file header itself has no checksum.
- **Forensic relevance**: Thumbnails of deleted or external-drive images often persist in `thumbcache_*.db` long after the original files are gone, along with their 64-bit `ThumbnailCacheId` hashes.

## 3. Sample (`thumbcache_32.db`, complete 184-byte synthetic file)

All content is synthetic; no real Windows thumbnail cache was used. The sample is a complete 184-byte Windows 10/11 (version 32) `thumbcache_32.db` containing one `CMMM` entry with fixed hash `0x123456789ABCDEF0`, UTF-16LE identifier `"123456789abcdef0"`, 3 zero alignment bytes, and a complete 69-byte 1×1 RGB PNG thumbnail (`IHDR`, `IDAT`, `IEND`), with both CRC-64 checksums computed via the exact `libwtcdb_crc.c` algorithm.

Outside tools: `file` independently validated the extracted 69-byte embedded PNG (`PNG image data, 1 x 1, 8-bit/color RGB, non-interlaced`). Neither `wtcdbinfo` (`libwtcdb-utils`, not packaged in Ubuntu apt) nor Windows `thumbcache_viewer` was available to run in this Linux environment.

## 4. Byte map

<!-- TABLE:START -->
<!-- TABLE:END -->
