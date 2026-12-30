"""Wrap the original TrueType font as WOFF2 with null table transforms."""

from io import BytesIO
import struct

import brotli
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import woff2KnownTags

from font_fixture import add_slice, check_outlines, font_bytes, sfnt_index
from research_model import Sample, bit, require


def read_base128(data, offset):
    value = 0
    for n, byte in enumerate(data[offset:offset + 5], 1):
        require(not (n == 1 and byte == 128), "Redundant leading zero in UIntBase128")
        value = (value << 7) | (byte & 127)
        require(value <= 0xFFFFFFFF, "UIntBase128 overflow")
        if byte < 128:
            return n, value
    raise ValueError("Unterminated UIntBase128")


def make_sample():
    raw = font_bytes(wrapper="woff2")
    fields = struct.unpack_from(">4s4sIHHIIHHIIIII", raw)
    sig, flavor, length, count, reserved, total, compressed, major, minor, *optional = fields
    require((sig, flavor, length, reserved) == (b"wOF2", b"\x00\x01\x00\x00", len(raw), 0)
            and not any(optional), "Unexpected WOFF2 header")
    s = Sample("sample.woff2", "woff2")
    s.group("WOFF2 header")
    for size, k, name, val, desc in [
        (4, "sig", "Signature", "wOF2", "Identifies WOFF2."),
        (4, "hdr", "sfnt flavour", "0x00010000", "The wrapped font uses TrueType outlines."),
        (4, "len", "File length", f"{length} bytes", "Total length of this WOFF2."),
        (2, "len", "Table count", f"{count} tables", "Number of directory entries."),
        (2, "hdr", "Reserved", "0", "Required zero value."),
        (4, "len", "Total sfnt size", f"{total} bytes", "Reconstructed sfnt size for this untransformed fixture."),
        (4, "len", "Compressed size", f"{compressed} bytes", "Length of the Brotli stream."),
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
    for _ in range(count):
        flags = raw[len(s.data)]
        index, version = flags & 63, flags >> 6
        require(index < 63, "Expected known WOFF2 tag")
        tag = woff2KnownTags[index]
        require(version == (3 if tag in {"glyf", "loca"} else 0), f"Unexpected transform for {tag}")
        s.add("hdr", f"{tag} flags", f"0x{flags:02X}", "Known table tag and null transform.",
              bytes((flags,)), bits=[
                  bit(0, 6, "Known tag index", "Index into the standard tag list.", {index: tag}),
                  bit(6, 2, "Transform version", "Selects the null transform for this table.", {version: "Null"}),
              ])
        offset = len(s.data)
        n, original = read_base128(raw, offset)
        digits = []
        for i in range(n):
            at = 8 * (n - i - 1)
            digits.extend([bit(at + 7, 1, f"Byte {i + 1} continuation", "A set bit continues the value."),
                           bit(at, 7, f"Byte {i + 1} value", "Seven value bits.")])
        s.add("len", f"{tag} original length", f"{original} bytes", "UIntBase128 table length.",
              raw[offset:offset + n], bits=digits)
        tables.append((tag, original))

    s.group("Brotli stream")
    start = len(s.data)
    decoded = brotli.decompress(raw[start:start + compressed])
    source_padding = raw[start + compressed:]
    require(len(source_padding) <= 3 and not any(source_padding), "Unexpected bytes after source Brotli stream")
    # Use a stream that ends on a word boundary. No trailing pad bytes are needed.
    stream = brotli.compress(decoded, mode=brotli.MODE_GENERIC, quality=10)
    require((start + len(stream)) % 4 == 0 and brotli.decompress(stream) == decoded,
            "Unexpected fixture Brotli stream")
    require(len(decoded) == sum(size for _, size in tables), "Brotli data length differs from directory")
    original = font_bytes()
    _, index = sfnt_index(original)
    pos = 0
    for tag, size in tables:
        _, offset, original_length = index[tag]
        actual = decoded[pos:pos + size]
        expected = original[offset:offset + original_length]
        if tag == "head":
            # WOFF2 may set bit 11 to indicate a lossless modifying transform and updates the adjustment.
            flag = int.from_bytes(actual[16:18], "big")
            require(flag ^ int.from_bytes(expected[16:18], "big") == 0x0800,
                    "Unexpected change to WOFF2 head flags")
            actual = actual[:8] + bytes(4) + actual[12:16] + expected[16:18] + actual[18:]
            expected = expected[:8] + bytes(4) + expected[12:]
        require(actual == expected, f"WOFF2 stream differs from original {tag} table")
        pos += size
    require(total == 12 + 16 * count + sum((n + 3) & ~3 for _, n in tables), "Wrong sfnt size")
    compressed = len(stream)
    actual_length = start + compressed
    struct.pack_into(">I", s.data, 8, actual_length)
    struct.pack_into(">I", s.data, 20, compressed)
    s.model["fields"][2]["val"] = f"{actual_length} bytes"
    s.model["fields"][6]["val"] = f"{compressed} bytes"
    s.add("dat", "Compressed font data", f"{compressed} stored bytes",
          "One Brotli stream contains all table bytes in directory order.", stream)
    require(len(s.data) == actual_length, "Wrong WOFF2 stream extent")
    # WOFF2 leaves the reconstructed checksumAdjustment to the decoder.
    rebuilt = TTFont(BytesIO(s.data), recalcTimestamp=False)
    rebuilt.flavor = None
    unwrapped = BytesIO()
    rebuilt.save(unwrapped)
    sfnt_index(unwrapped.getvalue())
    s.step("WOFF2 header", "Read the table count and compressed font data size.")
    s.step("Table directory", "Decode each tag and variable-length size. All tables use their null transform.")
    s.step("Brotli stream", "Decode one stream, then split its output into the tables in directory order.")
    return s


if __name__ == "__main__":
    sample = make_sample()
    check_outlines(sample)
    sample.finish(__file__)
