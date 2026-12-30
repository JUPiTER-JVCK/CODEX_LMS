#!/usr/bin/env python3
"""Generate packages/anatomy/own/thumbcache.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "thumbcache",
        name="thumbcache",
        category="disks",
        exts=["db"],
        mime="application/octet-stream",
        summary=(
            "Since Windows Vista, Windows Explorer caches image thumbnails in `thumbcache_*.db` "
            "files: a 24-byte `CMMM` file header followed by sequential `CMMM` cache entries, "
            "each storing a 64-bit `ThumbnailCacheId` hash, two CRC-64 checksums, a UTF-16LE "
            "identifier string, optional raw embedded PNG, JPEG or BMP thumbnail data (entries "
            "can have zero data bytes), and — in the `thumbcache_viewer` parser used for this "
            "Windows 8 to 11 sample — thumbnail width and height fields."
        ),
        sample_note=(
            "This sample (`thumbcache_32.db`, 184 bytes) is a complete, self-contained "
            "synthetic Windows 10/11 (version 32) `thumbcache_32.db` file built in the Windows "
            "8.1/10 layout from `thumbcache_viewer` (`read_thumbcache.h`) and `thumbcache.hexpat`, "
            "holding one 160-byte `CMMM` entry with a valid 69-byte 1x1 RGB PNG thumbnail and "
            "computed CRC-64 checksums (no real Windows thumbnail cache was used). Opening a "
            "thumbcache file of your own shows its raw bytes; this sheet has no built-in parser "
            "for other thumbcache files."
        ),
        sample_label="Complete synthetic Windows 10/11 thumbcache_32.db file (184 bytes)",
        spec_intro=[
            "No official specification has ever been published by Microsoft. This sheet relies on two public reverse-engineering sources: Eric Kutcher’s `thumbcache_viewer` (`read_thumbcache.h`, which matches `thumbcache.hexpat`) and Joachim Metz’s `libwtcdb` documentation and C source (`libwtcdb_crc.c`, `libwtcdb_cache_entry.c`).",
        ],
        spec_mapped=[
            "24-byte `CMMM` file header (Windows 8.1/10 v32 layout): `Format version` `32`, `Cache type` `1` (`thumbcache_32.db`), 4-byte `Unknown header field` (`0`, no entry count), `First cache entry offset` (`24`) and `First available offset` (`184`).",
            "56-byte `CMMM` entry header: `Cache entry size` (`160`), `Entry hash` (`0x123456789ABCDEF0`), identifier/padding/data sizes (`32` / `3` / `69`), `Width / Height` (`1 x 1 px`), 4-byte `Unknown entry field` (`0`), `Data checksum (CRC-64)` (`0xf388080e625a7b3f`) and `Header checksum (CRC-64)` (`0x22ec8cdf905aba06`).",
            "Payload: UTF-16LE `Identifier string` (`123456789abcdef0`), 3 zero alignment bytes and a complete 69-byte 1x1 RGB `PNG` thumbnail.",
        ],
        spec_limits=[
            "Microsoft has never published an official specification for `thumbcache_*.db`, and the two main public descriptions disagree on two areas of the Windows 8.1/10 (version 30 to 32) layout: in file header bytes 12 to 23, `thumbcache_viewer` (`read_thumbcache.h`) and `thumbcache.hexpat` place a 4-byte unknown field at 12, first entry at 16 and first available at 20 with no entry count, whereas `libwtcdb` puts first entry at 12, first available at 16 and an entry count at 20 (the Vista/Windows 7 layout); in entry header bytes 28 to 39, `thumbcache_viewer` (for versions 30 to 32) and `thumbcache.hexpat` (for version 32 only) map width (28 to 31), height (32 to 35) and a 4-byte unknown field (36 to 39), whereas `libwtcdb` leaves bytes 28 to 39 as unknown fields.",
            "The CRC-64 lookup table is extracted from Windows `thumbcache.dll` (reflected polynomial `0x92C64265D32139A4`, initial seed `0xFFFFFFFFFFFFFFFF`, no final XOR).",
            "Thumbnails of deleted or external-drive pictures frequently remain in `thumbcache_*.db` after the source files are removed, making the cache a staple forensic artefact.",
            "This sheet maps its built-in generated sample only. Opening another thumbcache file shows raw bytes.",
        ],
        spec_links=[
            ("Eric Kutcher, thumbcache_viewer (read_thumbcache.h)", "https://raw.githubusercontent.com/thumbcacheviewer/thumbcacheviewer/master/thumbcache_viewer/read_thumbcache.h"),
            ("Joachim Metz, libwtcdb: Windows Explorer Thumbnail Cache format specification", "https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc"),
            ("libwtcdb CRC-64 implementation (libwtcdb_crc.c)", "https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c"),
            ("libwtcdb cache entry parser (libwtcdb_cache_entry.c)", "https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c"),
        ],
        faq=[
            ("How do you recognise a Windows thumbnail cache file?",
             "Bytes 0 to 3 hold the ASCII magic `CMMM` (`43 4d 4d 4d`), followed at bytes 4 to 7 by the little-endian format version (examples include `20` Vista, `21` Windows 7, `26`, `28` and `30` Windows 8 variants documented by `thumbcache_viewer`, `31` Windows 8.1 and `32` Windows 10/11). Companion index files (`thumbcache_idx.db`) use `IMMM`."),
            ("Where is the actual thumbnail image stored?",
             "When an entry carries image data (entries can have zero data bytes), it sits inside the `CMMM` cache entry immediately after the 56-byte entry header (in versions 30 to 32), the UTF-16LE identifier string and optional zero padding, as a raw embedded PNG, JPEG or BMP stream."),
            ("Why do public descriptions of Windows 8.1 and 10 thumbcache differ?",
             "Because Microsoft never published the format. For versions 30 to 32, `thumbcache_viewer` (`read_thumbcache.h`) and `thumbcache.hexpat` document an unknown 4-byte header field at offset 12 (with no entry count); for entry offsets 28 to 35, `thumbcache_viewer` maps explicit width and height for versions 30 to 32 while `thumbcache.hexpat` maps them for version 32 only, whereas `libwtcdb` keeps the earlier Vista/Windows 7 header offsets and leaves entry bytes 28 to 39 as unknown."),
            ("Does `thumbcache_*.db` include a checksum?",
             "Yes, per entry. Each cache entry stores two 64-bit weak CRC-64 checksums (polynomial `0x92C64265D32139A4`, initial value `-1`): one over the embedded thumbnail bytes and one over the first 48 bytes (v20 and v30 to 32) or 40 bytes (v21) of the entry header. The 24-byte file header has no checksum."),
        ],
        links=[
            ("Eric Kutcher, thumbcache_viewer (read_thumbcache.h)", "https://raw.githubusercontent.com/thumbcacheviewer/thumbcacheviewer/master/thumbcache_viewer/read_thumbcache.h"),
            ("Joachim Metz, libwtcdb: Windows Explorer Thumbnail Cache format specification", "https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc"),
            ("libwtcdb CRC-64 implementation (libwtcdb_crc.c)", "https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c"),
            ("libwtcdb cache entry parser (libwtcdb_cache_entry.c)", "https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c"),
        ],
        imhex_topic="Forensics and OS/THUMBCACHE",
        posters=[],
        home=[],
    )
