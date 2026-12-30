"""Build and verify a complete 184-byte synthetic Windows 10/11 thumbcache_32.db."""

import struct
import zlib
from fixed_bytes_d import THUMBCACHE
from research_model import Sample, require

CRC64_POLY = 0x92C64265D32139A4  # Reflected polynomial matching libwtcdb_crc.c


def _crc64_table():
    tbl = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = ((c >> 1) ^ CRC64_POLY) if (c & 1) else (c >> 1)
        tbl.append(c)
    return tbl


_TBL = _crc64_table()


def crc64_wtcdb(data, init=0xFFFFFFFFFFFFFFFF):
    c = init
    for b in data:
        c = _TBL[(c ^ b) & 0xFF] ^ (c >> 8)
    return c


def make_sample():
    b = THUMBCACHE
    s = Sample("thumbcache_32.db", "thumbcache")

    s.group("Cache file header (24 bytes)")
    s.add("sig", "File signature", "CMMM (43 4d 4d 4d)", "Windows thumbnail cache file magic.", b[0:4])
    s.add("hdr", "Format version", "32 (Windows 10/11)", "Cache format version (20 Vista, 21 Win7, 30 Win8, 31 Win8.1, 32 Win10/11).", b[4:8])
    s.add("hdr", "Cache type", "1 (thumbcache_32.db)", "Thumbnail size bucket (32x32 in version 32).", b[8:12])
    s.add("len", "First cache entry offset", "24 (0x18)", "File offset of the first CMMM cache entry.", b[12:16])
    s.add("len", "First available offset", "184 (0xb8)", "File offset where the next free cache entry begins.", b[16:20])
    s.add("len", "Entry count", "1", "Number of allocated cache entries in the file.", b[20:24])

    s.group("Cache entry header v32 (56 bytes)")
    s.add("sig", "Entry signature", "CMMM", "Per-entry magic matching the file header.", b[24:28])
    s.add("len", "Cache entry size", "160 bytes", "Total byte length of this entry including signature and payload.", b[28:32])
    s.add("hdr", "Entry hash", "0x123456789ABCDEF0", "64-bit ThumbnailCacheId hash linking index and cache entries.", b[32:40])
    s.add("len", "Identifier / Padding / Data sizes", "32 / 3 / 69 bytes", "Byte lengths of UTF-16LE identifier, zero padding and thumbnail image.", b[40:52])
    s.add("hdr", "Reserved / version fields", "0 (12 zero bytes)", "Version 30+ 4-byte and 8-byte fields observed as 0.", b[52:64])
    s.add("chk", "Data checksum (CRC-64)", "0xf388080e625a7b3f (valid)", "Windows thumbcache CRC-64 (poly 0x92C64265D32139A4, init -1) over the 69-byte PNG.", b[64:72])
    s.add("chk", "Header checksum (CRC-64)", "0xaab1fe02c8b182ce (valid)", "Windows thumbcache CRC-64 over the first 48 bytes of the entry header.", b[72:80])

    s.group("Identifier, padding and PNG payload (104 bytes)")
    s.add("str", "Identifier string", "'123456789abcdef0' (UTF-16LE)", "Hexadecimal ThumbnailCacheId string without NUL terminator.", b[80:112])
    s.add("pad", "Alignment padding", "3 zero bytes", "Zero padding aligning the entry to an 8-byte boundary.", b[112:115])
    s.add("dat", "Thumbnail image data", "PNG 1x1 RGB (69 bytes)", "Complete embedded PNG image (IHDR, IDAT, IEND).", b[115:184])

    s.step("Cache file header (24 bytes)",
           "Bytes 0–23 form the 24-byte CMMM header: version 32 (Windows 10/11), type 1 (thumbcache_32.db), first entry at 24.")
    s.step("Cache entry header v32 (56 bytes)",
           "Bytes 24–79 are the 56-byte v32 entry header with its 64-bit ThumbnailCacheId hash and two CRC-64 checksums (data and header).")
    s.step("Identifier, padding and PNG payload (104 bytes)",
           "Bytes 80–183 hold the UTF-16LE identifier '123456789abcdef0', 3 zero padding bytes and a complete 69-byte 1x1 PNG thumbnail.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 184, "thumbcache sample must be 184 bytes")
    sig, ver, ctype, first_off, avail_off, count = struct.unpack_from("<4sIIIII", b, 0)
    require(sig == b"CMMM" and (ver, ctype, first_off, avail_off, count) == (32, 1, 24, 184, 1), "Bad CMMM file header")
    ent = b[first_off:]
    esig, esize, ehash, id_sz, pad_sz, dat_sz, unk1, unk2, dat_crc, hdr_crc = struct.unpack_from("<4sIQIIIIQQQ", ent, 0)
    require(esig == b"CMMM" and esize == len(ent) == 160, "Bad entry signature or size")
    require(ehash == 0x123456789ABCDEF0 and (id_sz, pad_sz, dat_sz, unk1, unk2) == (32, 3, 69, 0, 0), "Entry metadata mismatch")
    require(crc64_wtcdb(ent[0:48]) == hdr_crc, "Header CRC-64 mismatch")
    ident = ent[56:56 + id_sz].decode("utf-16-le")
    require(ident == "123456789abcdef0", f"Unexpected identifier: {ident}")
    require(ent[56 + id_sz:56 + id_sz + pad_sz] == b"\x00" * pad_sz, "Non-zero padding")
    png = ent[56 + id_sz + pad_sz:]
    require(png.startswith(b"\x89PNG\r\n\x1a\n") and crc64_wtcdb(png) == dat_crc, "Data CRC-64 or PNG signature mismatch")
    p = 8
    chunks = []
    while p < len(png):
        clen, = struct.unpack_from(">I", png, p)
        ctyp = png[p + 4:p + 8]
        cdat = png[p + 8:p + 8 + clen]
        ccrc, = struct.unpack_from(">I", png, p + 8 + clen)
        require((zlib.crc32(ctyp + cdat) & 0xFFFFFFFF) == ccrc, f"Bad PNG CRC in {ctyp}")
        chunks.append(ctyp.decode("ascii"))
        p += 12 + clen
    require(chunks == ["IHDR", "IDAT", "IEND"], f"Unexpected PNG chunks: {chunks}")


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
