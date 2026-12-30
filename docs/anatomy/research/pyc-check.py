"""Compile a no-op Python 3.12 source for inspection without running the code."""

import dis
import importlib.util
from importlib.machinery import SourcelessFileLoader
import io
import marshal
import struct
import sys

from fixed_bytes import PYC
from research_model import Sample, bit, require
from wave_b_checks import sample_file


SOURCE = b"pass\n"
MAGIC = bytes.fromhex("cb 0d 0d 0a")
FLAGS = 3


def make_sample():
    raw = PYC[16:]
    s = Sample("sample.pyc", "pyc")
    s.group("PYC header")
    s.add("sig", "CPython magic", "CB 0D 0D 0A", "Identifies this CPython 3.12 bytecode format.", MAGIC)
    s.add("hdr", "Invalidation flags", "0x00000003", "Selects a checked source hash.",
          struct.pack("<I", FLAGS), le=True, bits=[
              bit(0, 1, "Hash-based", "The header carries a source hash.", {1: "Hash-based"}),
              bit(1, 1, "Check source", "Check source before using the cache.", {1: "Checked"}),
              bit(2, 30, "Reserved", "Unused flag bits."),
          ])
    digest = PYC[8:16]
    s.add("chk", "Source hash", digest.hex(), "CPython hash of the five source bytes, including LF.", digest)
    s.group("Marshalled code object")
    s.add("dat", "Marshal type", "Code object", "The low seven bits hold type code c. The high bit is a reference flag.",
          raw[:1], bits=[
              bit(0, 7, "Type code", "Marshal object type.", {99: "Code object"}),
              bit(7, 1, "Reference flag", "Registers this object in the reference table."),
          ])
    s.add("dat", "Code object body", f"{len(raw) - 1} bytes", "Version-specific object fields and nested values stay together.", raw[1:])
    s.step("PYC header", "Check the magic, invalidation flags and hash of the source.")
    s.step("Marshalled code object", "Read the code object using CPython 3.12. Disassemble it without evaluating it.")
    return s


def verify(s):
    require(s.data[:4] == MAGIC and struct.unpack_from("<I", s.data, 4)[0] == FLAGS,
            "Wrong PYC header")
    if (sys.implementation.name, sys.version_info[:2]) != ("cpython", (3, 12)):
        print("SKIP PYC marshal, disassembly and source hash: CPython 3.12 required", file=sys.stderr)
        return
    expected = compile(SOURCE, "wave_b.py", "exec", dont_inherit=True, optimize=0)
    require(importlib.util.MAGIC_NUMBER == MAGIC and marshal.dumps(expected) == PYC[16:],
            "CPython 3.12 produced different fixture bytecode")
    require(s.data[8:16] == importlib.util.source_hash(SOURCE), "Wrong checked-source hash")
    stream = io.BytesIO(s.data[16:])
    code = marshal.load(stream)
    require(not stream.read(1), "Extra byte after the marshalled code object")
    instructions = [(item.opname, item.argval) for item in dis.get_instructions(code)]
    require(instructions == [("RESUME", 0), ("RETURN_CONST", None)] and not code.co_names,
            "Fixture has unexpected bytecode instructions")
    with sample_file(s) as path:
        reader = SourcelessFileLoader("wave_b_sample", str(path))
        require(reader.get_code("wave_b_sample") == code, "CPython importer read different code")
    print("PASS CPython 3.12 importlib, marshal and dis (inspection only)", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
