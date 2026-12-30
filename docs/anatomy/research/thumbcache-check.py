#!/usr/bin/env python3
"""Parse and verify the complete 184-byte synthetic Windows 10/11 thumbcache_32.db."""

import json
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed_bytes_d as fb  # noqa: E402
from _common import write_doc_table  # noqa: E402

CRC64_POLY = 0x92C64265D32139A4  # Reflected polynomial matching libwtcdb_crc.c


def _crc64_table() -> list[int]:
    tbl = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = ((c >> 1) ^ CRC64_POLY) if (c & 1) else (c >> 1)
        tbl.append(c)
    return tbl


_TBL = _crc64_table()


def crc64_wtcdb(data: bytes, init: int = 0xFFFFFFFFFFFFFFFF) -> int:
    c = init
    for b in data:
        c = _TBL[(c ^ b) & 0xFF] ^ (c >> 8)
    return c


def parse(data: bytes) -> dict:
    assert len(data) == 184
    sig, ver, ctype, first_off, avail_off, count = struct.unpack("<4sIIIII", data[0:24])
    assert sig == b"CMMM"
    assert (ver, ctype, first_off, avail_off, count) == (32, 1, 24, 184, 1)

    ent = data[first_off:]
    (
        esig,
        esize,
        ehash,
        id_sz,
        pad_sz,
        dat_sz,
        unk1,
        unk2,
        dat_crc,
        hdr_crc,
    ) = struct.unpack("<4sIQIIIIQQQ", ent[0:56])
    assert esig == b"CMMM"
    assert esize == len(ent) == 160
    assert ehash == 0x123456789ABCDEF0
    assert (id_sz, pad_sz, dat_sz, unk1, unk2) == (32, 3, 69, 0, 0)

    calc_hdr_crc = crc64_wtcdb(ent[0:48], 0xFFFFFFFFFFFFFFFF)
    assert calc_hdr_crc == hdr_crc, f"header crc mismatch: {calc_hdr_crc:#x} != {hdr_crc:#x}"

    ident_off = 56
    ident_str = ent[ident_off:ident_off + id_sz].decode("utf-16-le")
    assert ident_str == "123456789abcdef0"

    pad_off = ident_off + id_sz
    assert ent[pad_off:pad_off + pad_sz] == b"\x00" * pad_sz

    dat_off = pad_off + pad_sz
    png = ent[dat_off:dat_off + dat_sz]
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    calc_dat_crc = crc64_wtcdb(png, 0xFFFFFFFFFFFFFFFF)
    assert calc_dat_crc == dat_crc, f"data crc mismatch: {calc_dat_crc:#x} != {dat_crc:#x}"

    # Verify embedded PNG chunks
    p = 8
    chunks = []
    while p < len(png):
        clen = struct.unpack(">I", png[p:p + 4])[0]
        ctyp = png[p + 4:p + 8]
        cdat = png[p + 8:p + 8 + clen]
        ccrc = struct.unpack(">I", png[p + 8 + clen:p + 12 + clen])[0]
        assert (zlib.crc32(ctyp + cdat) & 0xFFFFFFFF) == ccrc
        chunks.append(ctyp.decode("ascii"))
        p += 12 + clen
    assert chunks == ["IHDR", "IDAT", "IEND"]

    fields = [
        {"o": 0, "n": 4, "k": "sig", "name": "File signature", "val": "CMMM (43 4d 4d 4d)", "desc": "Windows thumbnail cache file magic.", "gi": 0},
        {"o": 4, "n": 4, "k": "hdr", "name": "Format version", "val": "32 (Windows 10/11)", "desc": "Cache format version (20 Vista, 21 Win7, 30 Win8, 31 Win8.1, 32 Win10/11).", "gi": 0},
        {"o": 8, "n": 4, "k": "hdr", "name": "Cache type", "val": "1 (thumbcache_32.db)", "desc": "Thumbnail size bucket (32x32 in version 32).", "gi": 0},
        {"o": 12, "n": 4, "k": "len", "name": "First cache entry offset", "val": "24 (0x18)", "desc": "File offset of the first CMMM cache entry.", "gi": 0},
        {"o": 16, "n": 4, "k": "len", "name": "First available offset", "val": "184 (0xb8)", "desc": "File offset where the next free cache entry begins.", "gi": 0},
        {"o": 20, "n": 4, "k": "len", "name": "Entry count", "val": "1", "desc": "Number of allocated cache entries in the file.", "gi": 0},
        {"o": 24, "n": 4, "k": "sig", "name": "Entry signature", "val": "CMMM", "desc": "Per-entry magic matching the file header.", "gi": 1},
        {"o": 28, "n": 4, "k": "len", "name": "Cache entry size", "val": "160 bytes", "desc": "Total byte length of this entry including signature and payload.", "gi": 1},
        {"o": 32, "n": 8, "k": "hdr", "name": "Entry hash", "val": "0x123456789ABCDEF0", "desc": "64-bit ThumbnailCacheId hash linking index and cache entries.", "gi": 1},
        {"o": 40, "n": 12, "k": "len", "name": "Identifier / Padding / Data sizes", "val": "32 / 3 / 69 bytes", "desc": "Byte lengths of UTF-16LE identifier, zero padding and thumbnail image.", "gi": 1},
        {"o": 52, "n": 12, "k": "hdr", "name": "Reserved / version fields", "val": "0 (12 zero bytes)", "desc": "Version 30+ 4-byte and 8-byte fields observed as 0.", "gi": 1},
        {"o": 64, "n": 8, "k": "chk", "name": "Data checksum (CRC-64)", "val": f"0x{dat_crc:016x} (valid)", "desc": "Windows thumbcache CRC-64 (poly 0x92C64265D32139A4, init -1) over the 69-byte PNG.", "gi": 1},
        {"o": 72, "n": 8, "k": "chk", "name": "Header checksum (CRC-64)", "val": f"0x{hdr_crc:016x} (valid)", "desc": "Windows thumbcache CRC-64 over the first 48 bytes of the entry header.", "gi": 1},
        {"o": 80, "n": 32, "k": "str", "name": "Identifier string", "val": "'123456789abcdef0' (UTF-16LE)", "desc": "Hexadecimal ThumbnailCacheId string without NUL terminator.", "gi": 2},
        {"o": 112, "n": 3, "k": "pad", "name": "Alignment padding", "val": "3 zero bytes", "desc": "Zero padding aligning the entry to an 8-byte boundary.", "gi": 2},
        {"o": 115, "n": 69, "k": "dat", "name": "Thumbnail image data", "val": "PNG 1x1 RGB (69 bytes)", "desc": "Complete embedded PNG image (IHDR, IDAT, IEND).", "gi": 2},
    ]
    groups = [
        {"name": "Cache file header (24 bytes)", "o": 0, "n": 24, "fs": [0, 1, 2, 3, 4, 5]},
        {"name": "Cache entry header v32 (56 bytes)", "o": 24, "n": 56, "fs": [6, 7, 8, 9, 10, 11, 12]},
        {"name": "Identifier, padding and PNG payload (104 bytes)", "o": 80, "n": 104, "fs": [13, 14, 15]},
    ]
    tour = [
        {"o": 0, "n": 24, "say": "Bytes 0–23 form the 24-byte CMMM header: version 32 (Windows 10/11), type 1 (thumbcache_32.db), first entry at 24."},
        {"o": 24, "n": 56, "say": "Bytes 24–79 are the 56-byte v32 entry header with its 64-bit ThumbnailCacheId hash and two CRC-64 checksums (data and header)."},
        {"o": 80, "n": 104, "say": "Bytes 80–183 hold the UTF-16LE identifier '123456789abcdef0', 3 zero padding bytes and a complete 69-byte 1x1 PNG thumbnail."},
    ]
    return {"fmt": "thumbcache", "err": "", "fields": fields, "groups": groups, "tour": tour}


def main() -> None:
    model = parse(fb.THUMBCACHE)
    out = {
        "samples": [
            {"id": "sample", "file": "thumbcache_32.db", "size": len(fb.THUMBCACHE), "hex": fb.THUMBCACHE.hex(" "), "model": model}
        ]
    }
    if "--write-doc" in sys.argv:
        write_doc_table(Path(__file__).with_name("thumbcache.md"), [
            ("thumbcache_32.db (complete 184 B synthetic file)", fb.THUMBCACHE, model),
        ])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
