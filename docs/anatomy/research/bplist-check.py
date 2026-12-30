"""Build and verify an Apple binary property list (bplist00)."""

import plistlib
import struct
import sys

from fixed_bytes_c import BPLIST
from research_model import Sample, outside, require


def make_sample():
    b = BPLIST
    s = Sample("sample.bplist", "bplist")

    s.group("Header")
    s.add("sig", "Magic and version", "bplist00", "Identifies a version 00 Apple binary property list.", b[0:8])

    s.group("Object table")
    s.add("hdr", "Root dict marker", "0xD3 (3 entries)", "High nibble D is dict; low nibble 3 is entry count.", b[8:9])
    s.add("dat", "Key refs", "1, 2, 3", "Three 1-byte object-table indices for dictionary keys.", b[9:12])
    s.add("dat", "Value refs", "4, 5, 6", "Three 1-byte object-table indices for dictionary values.", b[12:15])
    s.add("str", "Object 1 (active)", "active", "0x56 ASCII string, 6 bytes.", b[15:22])
    s.add("str", "Object 2 (count)", "count", "0x55 ASCII string, 5 bytes.", b[22:28])
    s.add("str", "Object 3 (name)", "name", "0x54 ASCII string, 4 bytes.", b[28:33])
    s.add("dat", "Object 4 (true)", "0x09 (true)", "Single-byte boolean true.", b[33:34])
    s.add("dat", "Object 5 (42)", "42 (0x10 2A)", "1-byte integer (2^0 bytes).", b[34:36])
    s.add("str", "Object 6 (CODEX)", "CODEX", "0x55 ASCII string, 5 bytes.", b[36:42])

    s.group("Offset table")
    s.add("len", "Object offsets", "8, 15, 22, 28, 33, 34, 36",
          "Seven 1-byte file offsets pointing to each object marker.", b[42:49])

    s.group("Trailer")
    s.add("gap", "Unused bytes", "5 zero bytes", "Reserved padding bytes in the 32-byte trailer.", b[49:54])
    s.add("hdr", "Sort version", "0", "Sort version byte.", b[54:55])
    s.add("hdr", "Offset entry size", "1 byte", "Byte width of each entry in the offset table.", b[55:56])
    s.add("hdr", "Object ref size", "1 byte", "Byte width of each object index inside containers.", b[56:57])
    s.add("len", "Object count", "7 objects", "Big-endian uint64 count of encoded objects.", b[57:65])
    s.add("hdr", "Top object index", "0", "Big-endian uint64 index of the root object.", b[65:73])
    s.add("len", "Offset table offset", "42 (0x2A)", "Big-endian uint64 file offset of the offset table.", b[73:81])

    s.step("Header", "The file begins with 'bplist00' (8 bytes).")
    s.step("Trailer", "Read the 32-byte trailer from the end first to find the offset table at byte 42 and 7 objects.")
    s.step("Offset table", "The 7-byte offset table points to each object inside the object table.")
    s.step("Object table", "Object 0 (0xD3) maps keys 1–3 ('active', 'count', 'name') to values 4–6 (true, 42, 'CODEX').")
    return s


def verify(s):
    b = bytes(s.data)
    require(b[:8] == b"bplist00" and len(b) == 81, "Bad bplist header or size")
    off_size, ref_size, num_objs, top_obj, off_table = struct.unpack_from(">BBQQQ", b, len(b) - 26)
    require((off_size, ref_size, num_objs, top_obj, off_table) == (1, 1, 7, 0, 42), "Trailer mismatch")
    require(off_table + off_size * num_objs + 32 == len(b), "Trailer table bounds mismatch")
    parsed = plistlib.loads(b, fmt=plistlib.FMT_BINARY)
    require(parsed == {"active": True, "count": 42, "name": "CODEX"}, f"plistlib mismatch: {parsed}")
    print("PASS plistlib", file=sys.stderr)
    out = outside(["plutil", "-lint", "-"], b)
    if out is not None:
        print("PASS plutil", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
