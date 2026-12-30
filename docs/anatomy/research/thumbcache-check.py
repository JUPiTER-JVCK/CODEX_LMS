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
    ver, ctype, unk_hdr, first_off, avail_off = struct.unpack_from("<IIIII", b, 4)
    ent = b[first_off:]
    esize, ehash, id_sz, pad_sz, dat_sz, width, height, unk_ent, dat_crc, hdr_crc = struct.unpack_from("<IQIIIIIIQQ", ent, 4)

    s = Sample("thumbcache_32.db", "thumbcache")

    s.group("Cache file header (24 bytes)")
    s.add("sig", "File signature", "CMMM (43 4d 4d 4d)", "Windows thumbnail cache file magic.", b[0:4])
    s.add("hdr", "Format version", f"{ver} (Windows 10/11)",
          "Cache format version (e.g. 20 Vista, 21 Win7, 26/28/30 Win8, 31 Win8.1, 32 Win10/11).", b[4:8])
    s.add("hdr", "Cache type", f"{ctype} (thumbcache_32.db)", "Thumbnail size bucket (32x32 in version 32).", b[8:12])
    s.add("hdr", "Unknown header field", f"{unk_hdr}", "4-byte unknown field present in Windows 8.1/10 (v30–32) headers; there is no entry count.", b[12:16])
    s.add("len", "First cache entry offset", f"{first_off} (0x{first_off:02x})", "File offset of the first CMMM cache entry.", b[16:20])
    s.add("len", "First available offset", f"{avail_off} (0x{avail_off:02x})", "File offset where the next free cache entry begins.", b[20:24])

    s.group("Cache entry header v32 (56 bytes)")
    s.add("sig", "Entry signature", "CMMM", "Per-entry magic matching the file header.", b[24:28])
    s.add("len", "Cache entry size", f"{esize} bytes", "Total byte length of this entry including signature and payload.", b[28:32])
    s.add("hdr", "Entry hash", f"0x{ehash:016X}", "64-bit ThumbnailCacheId hash linking index and cache entries.", b[32:40])
    s.add("len", "Identifier / Padding / Data sizes", f"{id_sz} / {pad_sz} / {dat_sz} bytes", "Byte lengths of UTF-16LE identifier, zero padding and thumbnail image.", b[40:52])
    s.add("hdr", "Width / Height", f"{width} x {height} px",
          "32-bit thumbnail width (bytes 28–31) and height (bytes 32–35) per thumbcache_viewer and thumbcache.hexpat (libwtcdb leaves these unknown).", b[52:60])
    s.add("hdr", "Unknown entry field", f"{unk_ent}", "4-byte unknown field before the two CRC-64 checksums.", b[60:64])
    s.add("chk", "Data checksum (CRC-64)", f"0x{dat_crc:016x} (valid)", "Windows thumbcache CRC-64 (poly 0x92C64265D32139A4, init -1) over the 69-byte PNG.", b[64:72])
    s.add("chk", "Header checksum (CRC-64)", f"0x{hdr_crc:016x} (valid)", "Windows thumbcache CRC-64 over the first 48 bytes of the entry header.", b[72:80])

    s.group("Identifier, padding and PNG payload (104 bytes)")
    s.add("str", "Identifier string", "'123456789abcdef0' (UTF-16LE)", "Hexadecimal ThumbnailCacheId string without NUL terminator.", b[80:112])
    s.add("gap", "Alignment padding", f"{pad_sz} zero bytes", "Zero padding aligning the entry to an 8-byte boundary.", b[112:115])
    s.add("dat", "Thumbnail image data", f"PNG {width}x{height} RGB ({dat_sz} bytes)", "Complete embedded PNG image (IHDR, IDAT, IEND).", b[115:184])

    s.step("Cache file header (24 bytes)",
           "Bytes 0–23 form the 24-byte CMMM header (Windows 10/11 v32 layout): magic, version 32, type 1, unknown 0, first entry at 24 and first available at 184 (no entry count).")
    s.step("Cache entry header v32 (56 bytes)",
           f"Bytes 24–79 are the 56-byte v32 entry header with hash 0x{ehash:016X}, width {width}, height {height} (per thumbcache_viewer) and both CRC-64 checksums (data 0x{dat_crc:016x}, header 0x{hdr_crc:016x}).")
    s.step("Identifier, padding and PNG payload (104 bytes)",
           "Bytes 80–183 hold the UTF-16LE identifier '123456789abcdef0', 3 zero padding bytes and a complete 69-byte 1x1 PNG thumbnail.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 184, "thumbcache sample must be 184 bytes")
    sig, ver, ctype, unk_hdr, first_off, avail_off = struct.unpack_from("<4sIIIII", b, 0)
    require(sig == b"CMMM" and (ver, ctype, unk_hdr, first_off, avail_off) == (32, 1, 0, 24, 184), "Bad CMMM file header")
    ent = b[first_off:]
    esig, esize, ehash, id_sz, pad_sz, dat_sz, width, height, unk_ent, dat_crc, hdr_crc = struct.unpack_from("<4sIQIIIIIIQQ", ent, 0)
    require(esig == b"CMMM" and esize == len(ent) == 160, "Bad entry signature or size")
    require(ehash == 0x123456789ABCDEF0 and (id_sz, pad_sz, dat_sz, width, height, unk_ent) == (32, 3, 69, 1, 1, 0), "Entry metadata mismatch")
    require(crc64_wtcdb(ent[0:48]) == hdr_crc, "Header CRC-64 mismatch")
    ident = ent[56:56 + id_sz].decode("utf-16-le")
    require(ident == "123456789abcdef0", f"Unexpected identifier: {ident}")
    require(ent[56 + id_sz:56 + id_sz + pad_sz] == b"\x00" * pad_sz, "Non-zero padding")
    png = ent[56 + id_sz + pad_sz:]
    require(png.startswith(b"\x89PNG\r\n\x1a\n") and crc64_wtcdb(png) == dat_crc, "Data CRC-64 or PNG signature mismatch")
    p = 8
    chunks = []
    ihdr_w = ihdr_h = 0
    while p < len(png):
        clen, = struct.unpack_from(">I", png, p)
        ctyp = png[p + 4:p + 8]
        cdat = png[p + 8:p + 8 + clen]
        ccrc, = struct.unpack_from(">I", png, p + 8 + clen)
        require((zlib.crc32(ctyp + cdat) & 0xFFFFFFFF) == ccrc, f"Bad PNG CRC in {ctyp}")
        if ctyp == b"IHDR":
            ihdr_w, ihdr_h = struct.unpack_from(">II", cdat, 0)
        chunks.append(ctyp.decode("ascii"))
        p += 12 + clen
    require(chunks == ["IHDR", "IDAT", "IEND"] and (ihdr_w, ihdr_h) == (width, height), "Unexpected PNG structure or dimensions")


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
