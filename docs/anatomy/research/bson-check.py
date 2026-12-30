"""Build and verify a minimal BSON 1.1 document."""

import struct
import sys

from fixed_bytes_c import BSON
from research_model import Sample, require


def make_sample():
    b = BSON
    s = Sample("sample.bson", "bson")

    s.group("Document header")
    s.add("len", "Document size", "31 bytes", "Little-endian int32 giving the total document byte length.", b[0:4])

    s.group("Element a (int32)")
    s.add("hdr", "Type byte", "0x10 (int32)", "BSON element type 16 selects a 32-bit signed integer.", b[4:5])
    s.add("str", "Key name", "a", "NUL-terminated C string key.", b[5:7])
    s.add("dat", "int32 value", "42", "Little-endian signed 32-bit integer.", b[7:11])

    s.group("Element hi (string)")
    s.add("hdr", "Type byte", "0x02 (string)", "BSON element type 2 selects a length-prefixed UTF-8 string.", b[11:12])
    s.add("str", "Key name", "hi", "NUL-terminated C string key.", b[12:15])
    s.add("len", "String length", "6 bytes", "Includes the trailing NUL byte.", b[15:19])
    s.add("str", "String value", "CODEX", "Five UTF-8 bytes plus a terminating NUL byte.", b[19:25])

    s.group("Element ok (boolean)")
    s.add("hdr", "Type byte", "0x08 (boolean)", "BSON element type 8 selects a one-byte boolean.", b[25:26])
    s.add("str", "Key name", "ok", "NUL-terminated C string key.", b[26:29])
    s.add("dat", "Boolean value", "0x01 (true)", "0x00 is false and 0x01 is true.", b[29:30])

    s.group("Document terminator")
    s.add("hdr", "End byte", "0x00", "Marks the end of the BSON element list.", b[30:31])

    s.step("Document header", "Every BSON document starts with its total little-endian int32 byte size (31).")
    s.step("Element a (int32)", "Type 0x10, key 'a\\0' and little-endian int32 value 42.")
    s.step("Element hi (string)", "Type 0x02, key 'hi\\0', length 6 (including the NUL) and 'CODEX\\0'.")
    s.step("Element ok (boolean)", "Type 0x08, key 'ok\\0' and value 0x01 (true), then the 0x00 document end byte.", through="Document terminator")
    return s


def verify(s):
    b = bytes(s.data)
    total = struct.unpack_from("<i", b, 0)[0]
    require(total == len(b) and b[-1] == 0, "Invalid BSON size or terminator")
    pos = 4
    doc = {}
    while b[pos] != 0:
        etype = b[pos]
        pos += 1
        end = b.index(0, pos)
        key = b[pos:end].decode("utf-8")
        pos = end + 1
        if etype == 0x10:
            doc[key] = struct.unpack_from("<i", b, pos)[0]
            pos += 4
        elif etype == 0x02:
            ln = struct.unpack_from("<i", b, pos)[0]
            pos += 4
            require(b[pos + ln - 1] == 0, "Missing string NUL")
            doc[key] = b[pos:pos + ln - 1].decode("utf-8")
            pos += ln
        elif etype == 0x08:
            val = b[pos]
            require(val in (0, 1), "Bad boolean byte")
            doc[key] = bool(val)
            pos += 1
        else:
            raise ValueError(f"Unexpected BSON type {etype:#x}")
    require(pos == len(b) - 1, "BSON element list misaligned")
    require(doc == {"a": 42, "hi": "CODEX", "ok": True}, f"Unexpected BSON doc: {doc}")
    try:
        import bson
        require(bson.decode(b) == doc, "pymongo bson decoded differently")
        print("PASS bson (pymongo)", file=sys.stderr)
    except ImportError:
        print("SKIP bson (pymongo): module not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
