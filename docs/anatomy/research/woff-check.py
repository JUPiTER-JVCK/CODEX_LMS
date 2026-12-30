"""Wrap the original TrueType font as WOFF 1.0 and verify every table."""

import struct
import zlib

from fixed_bytes import TTF, WOFF
from font_fixture import add_slice, check_outlines, font_family, sfnt_index, table_checksum
from research_model import Sample, require


def make_sample():
    raw = WOFF
    fields = struct.unpack_from(">4s4sIHHIHHIIIII", raw)
    sig, flavor, length, count, reserved, total, major, minor, *optional = fields
    require((sig, flavor, length, reserved) == (b"wOFF", b"\x00\x01\x00\x00", len(raw), 0)
            and not any(optional), "Unexpected WOFF header")
    s = Sample("sample.woff", "woff")
    s.group("WOFF header")
    for size, k, name, val, desc in [
        (4, "sig", "Signature", "wOFF", "Identifies WOFF 1.0."),
        (4, "hdr", "sfnt flavour", "0x00010000", "The wrapped font uses TrueType outlines."),
        (4, "len", "File length", f"{length} bytes", "Total length of this WOFF."),
        (2, "len", "Table count", f"{count} tables", "Number of directory records."),
        (2, "hdr", "Reserved", "0", "Required zero value."),
        (4, "len", "Total sfnt size", f"{total} bytes", "Size of the reconstructed sfnt."),
        (2, "hdr", "Major version", str(major), "Major version of the WOFF file."),
        (2, "hdr", "Minor version", str(minor), "Minor version of the WOFF file."),
        (4, "len", "Metadata offset", "0", "There is no metadata block."),
        (4, "len", "Metadata stored size", "0 bytes", "There is no metadata block."),
        (4, "len", "Metadata decoded size", "0 bytes", "There is no metadata block."),
        (4, "len", "Private data offset", "0", "There is no private data block."),
        (4, "len", "Private data size", "0 bytes", "There is no private data block."),
    ]:
        add_slice(s, raw, size, k, name, val, desc)

    s.group("Table directory")
    tables = []
    for i in range(count):
        tag, offset, stored, original, checksum = struct.unpack_from(">4sIIII", raw, 44 + 20 * i)
        name = tag.decode()
        tables.append((offset, name, stored, original, checksum))
        for size, k, field, value, desc in [
            (4, "hdr", "tag", name, "Identifies the table."),
            (4, "len", "offset", f"Byte {offset}", "Offset within WOFF."),
            (4, "len", "stored size", f"{stored} bytes", "Stored length before padding."),
            (4, "len", "original size", f"{original} bytes", "Decoded table length."),
            (4, "chk", "original checksum", f"0x{checksum:08X}", "Checksum of the reconstructed table."),
        ]:
            add_slice(s, raw, size, k, f"{name} {field}", value, desc)
    require([t[1] for t in tables] == sorted(t[1] for t in tables), "Unsorted WOFF directory")
    require(total == 12 + 16 * count + sum((t[3] + 3) & ~3 for t in tables), "Wrong reconstructed size")
    require(any(stored < size for _, _, stored, size, _ in tables), "Fixture has no compressed table")
    original_sfnt = TTF
    _, sfnt_tables = sfnt_index(original_sfnt)
    require(len(original_sfnt) == total and len(sfnt_tables) == count, "Wrong source sfnt size")
    for offset, name, stored, original, checksum in sorted(tables):
        require(offset % 4 == 0 and offset >= len(s.data) and 0 < stored <= original, "Bad WOFF extent")
        gap = offset - len(s.data)
        if gap:
            require(not any(raw[len(s.data):offset]), "Non-zero WOFF padding")
            add_slice(s, raw, gap, "gap", "Padding", f"{gap} zero bytes", "Aligns the next table.")
        s.group(f"{name} data")
        content = raw[offset:offset + stored]
        decoded = zlib.decompress(content) if stored < original else content
        if stored < original:
            require(zlib.adler32(decoded) == int.from_bytes(content[-4:], "big"), "Bad zlib Adler-32")
        require(len(decoded) == original and table_checksum(name, decoded) == checksum,
                f"Bad WOFF checksum or size for {name}")
        _, source_offset, source_size = sfnt_tables[name]
        require(decoded == original_sfnt[source_offset:source_offset + source_size],
                f"WOFF changed original sfnt table {name}")
        label = font_family(decoded) if name == "name" else f"{stored} bytes"
        add_slice(s, raw, stored, "dat", f"{name} bytes", label,
                  "This table uses zlib compression." if stored < original else "This table is stored raw.")
    if len(s.data) < length:
        padding = raw[len(s.data):]
        require(not any(padding), "Bad final WOFF padding")
        add_slice(s, raw, len(padding), "gap", "Final padding", f"{len(padding)} zero bytes", "Rounds the file to four bytes.")
    require(s.data == raw, "WOFF fields reconstruct different bytes")
    s.step("WOFF header", "Read the flavour and the reconstructed sfnt size.")
    s.step("Table directory", "Compare the stored and original lengths to tell which tables use zlib.")
    s.step("name data", "Decode the name table and compare its original checksum.")
    return s


if __name__ == "__main__":
    sample = make_sample()
    check_outlines(sample)
    sample.finish(__file__)
