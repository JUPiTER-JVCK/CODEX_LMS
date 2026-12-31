"""Generate DEX 035 with a single abstract class and no methods."""

import hashlib
import struct
import sys
import zlib

from research_model import Sample, bit, outside, require
from wave_b_checks import sample_file


MAGIC = b"dex\n035\0"
STRINGS = (b"Ljava/lang/Object;", b"Lwave/Empty;")
HEADER_SIZE = 112
STRING_IDS = HEADER_SIZE
TYPE_IDS = STRING_IDS + 4 * len(STRINGS)
CLASS_DEFS = TYPE_IDS + 4 * len(STRINGS)
DATA_START = CLASS_DEFS + 32
NO_INDEX = 0xFFFFFFFF


def make_sample():
    s = Sample("sample.dex", "dex")
    strings = [bytes((len(text),)) + text + b"\0" for text in STRINGS]
    string_offsets = (DATA_START, DATA_START + len(strings[0]))
    strings_end = DATA_START + sum(map(len, strings))
    map_offset = (strings_end + 3) & ~3
    sections = [
        (0x0000, "Header", 1, 0), (0x0001, "String IDs", 2, STRING_IDS),
        (0x0002, "Type IDs", 2, TYPE_IDS), (0x0006, "Class definitions", 1, CLASS_DEFS),
        (0x2002, "String data", 2, DATA_START), (0x1000, "Map list", 1, map_offset),
    ]
    file_size = map_offset + 4 + len(sections) * 12
    header = [
        ("File size", file_size, "len"), ("Header size", HEADER_SIZE, "len"),
        ("Endian tag", 0x12345678, "hdr"), ("Link size", 0, "len"), ("Link offset", 0, "len"),
        ("Map offset", map_offset, "len"), ("String ID count", 2, "len"),
        ("String IDs offset", STRING_IDS, "len"), ("Type ID count", 2, "len"),
        ("Type IDs offset", TYPE_IDS, "len"), ("Prototype count", 0, "len"),
        ("Prototype IDs offset", 0, "len"), ("Field ID count", 0, "len"),
        ("Field IDs offset", 0, "len"), ("Method ID count", 0, "len"),
        ("Method IDs offset", 0, "len"), ("Class definition count", 1, "len"),
        ("Class definitions offset", CLASS_DEFS, "len"), ("Data size", file_size - DATA_START, "len"),
        ("Data offset", DATA_START, "len"),
    ]
    cls = [
        ("Class index", 1, "Selects Lwave/Empty; in the type table."),
        ("Access flags", 0x401, "The class is public and abstract."),
        ("Superclass index", 0, "Selects java.lang.Object."),
        ("Interfaces offset", 0, "Interface list is absent."),
        ("Source file index", NO_INDEX, "Source file name is absent."),
        ("Annotations offset", 0, "Annotations are absent."),
        ("Class data offset", 0, "The class declares no fields or methods."),
        ("Static values offset", 0, "Static initial values are absent."),
    ]

    def word(k, name, val, desc, value, bits=None):
        s.add(k, name, val, desc, struct.pack("<I", value), bits=bits, le=True)

    s.group("DEX header")
    s.add("sig", "Magic and version", "DEX 035", "Starts with dex and LF, then 035 and NUL.", MAGIC)
    word("chk", "Adler-32", "Pending", "Covers the file from byte 12.", 0)
    s.add("chk", "SHA-1", "Pending", "Covers the file from byte 32.", bytes(20))
    for name, value, k in header:
        shown = f"0x{value:08X}" if name == "Endian tag" else str(value)
        desc = "The normal little-endian marker." if name == "Endian tag" else (
            "Absolute byte offset." if name.endswith("offset") and value else
            "Zero because the section is absent." if not value else
            "Byte count." if name.endswith("size") else "Item count.")
        word(k, name, shown, desc, value)

    s.group("String IDs")
    for i, offset in enumerate(string_offsets):
        word("len", f"String {i} offset", f"Byte {offset}", "Points into the string data section.", offset)
    s.group("Type IDs")
    for i, text in enumerate(STRINGS):
        word("hdr", f"Type {i} descriptor index", f"String {i}", f"Selects {text.decode()}",
             i)
    s.group("Class definition")
    for name, value, desc in cls:
        flags = [bit(0, 1, "Public", "Public class.", {1: "Set"}),
                 bit(10, 1, "Abstract", "Abstract class.", {1: "Set"})] if name == "Access flags" else None
        word("len" if name.endswith("offset") else "hdr", name,
             f"0x{value:08X}" if name == "Access flags" or value == NO_INDEX else str(value),
             desc, value, flags)
    s.group("String data")
    for i, text in enumerate(STRINGS):
        s.add("len", f"String {i} length", f"{len(text)} UTF-16 units",
              "ULEB128 is one byte for this value.", strings[i][:1])
        s.add("str", f"String {i} data", text.decode()[:-1] + " followed by semicolon",
              "Modified UTF-8 followed by NUL.", strings[i][1:])
    if map_offset != strings_end:
        s.add("gap", "Alignment", f"{map_offset - strings_end} zero bytes",
              "Aligns the map list to four bytes.", bytes(map_offset - strings_end))
    s.group("Map list")
    word("len", "Map count", f"{len(sections)} entries", "Counts map items.", len(sections))
    for kind, name, count, offset in sections:
        s.add("hdr", f"{name} type", f"0x{kind:04X}", "Map item type code.", struct.pack("<H", kind))
        s.add("hdr", f"{name} reserved", "0", "Unused half-word.", b"\0\0")
        word("len", f"{name} count", str(count), "Count of items of this type.", count)
        word("len", f"{name} offset", f"Byte {offset}", "File offset of the first item.", offset)

    digest = hashlib.sha1(s.data[32:], usedforsecurity=False).digest()
    s.data[12:32] = digest
    s.model["fields"][2]["val"] = digest.hex()
    checksum = zlib.adler32(s.data[12:])
    struct.pack_into("<I", s.data, 8, checksum)
    s.model["fields"][1]["val"] = f"0x{checksum:08X}"

    s.step("DEX header", "Read version 035 and the offsets of the ID tables, class definition and map.")
    s.step("String IDs", "Follow the string and type indexes to the sole class and its superclass.",
           through="Class definition")
    s.step("String data", "Read the two length-prefixed, NUL-terminated descriptors.")
    s.step("Map list", "Check the listed section types, item counts and offsets.")
    return s


def verify(s):
    b = s.data
    require(b[:8] == MAGIC and struct.unpack_from("<III", b, 32) ==
            (len(b), HEADER_SIZE, 0x12345678), "Wrong DEX header")
    require(b[12:32] == hashlib.sha1(b[32:], usedforsecurity=False).digest(), "Bad SHA-1")
    require(struct.unpack_from("<I", b, 8)[0] == zlib.adler32(b[12:]), "Bad Adler-32")
    require(struct.unpack_from("<III", b, CLASS_DEFS) == (1, 0x401, 0)
            and b[CLASS_DEFS + 24:CLASS_DEFS + 32] == bytes(8), "Class is not the inert fixture")
    with sample_file(s) as path:
        result = outside(["dexdump", "-c", str(path)], b"")
        if result is not None:
            result = outside(["dexdump", "-f", str(path)], b"")
            require(b"Lwave/Empty;" in result and b"Ljava/lang/Object;" in result,
                    "Android dexdump found different classes")
            print("PASS Android dexdump structural and checksum verification", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
