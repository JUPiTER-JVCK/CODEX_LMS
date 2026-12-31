"""Inspect a Python Pickle protocol 4 stream using pickletools ONLY. Never unpickle."""

import pickletools
import sys

from fixed_bytes_c import PICKLE
from research_model import Sample, require


def make_sample():
    b = PICKLE
    s = Sample("sample.pkl", "pickle")

    s.group("Protocol and frame")
    s.add("sig", "PROTO 4", "Protocol version 4", "0x80 introduces the protocol version byte (4).", b[0:2])
    s.add("len", "FRAME 20", "20-byte frame", "0x95 plus 8-byte little-endian frame length covering bytes 11–30.", b[2:11])

    s.group("Dictionary construction")
    s.add("hdr", "EMPTY_DICT", "0x7D ({})", "Pushes a new empty dict onto the stack.", b[11:12])
    s.add("hdr", "MEMOIZE", "0x94", "Stores the top-of-stack object (the dict) in memo slot 0.", b[12:13])
    s.add("hdr", "MARK", "0x28", "Pushes a mark object onto the stack.", b[13:14])
    s.add("str", "SHORT_BINUNICODE a", "'a'", "1-byte length (1) followed by UTF-8 key 'a'.", b[14:17])
    s.add("hdr", "MEMOIZE", "0x94", "Stores key 'a' in memo slot 1.", b[17:18])
    s.add("dat", "BININT1 1", "1", "0x4B followed by unsigned 1-byte integer 1.", b[18:20])
    s.add("str", "SHORT_BINUNICODE b", "'b'", "1-byte length (1) followed by UTF-8 key 'b'.", b[20:23])
    s.add("hdr", "MEMOIZE", "0x94", "Stores key 'b' in memo slot 2.", b[23:24])
    s.add("str", "SHORT_BINUNICODE hi", "'hi'", "1-byte length (2) followed by UTF-8 value 'hi'.", b[24:28])
    s.add("hdr", "MEMOIZE", "0x94", "Stores value 'hi' in memo slot 3.", b[28:29])
    s.add("hdr", "SETITEMS", "0x75", "Pops key/value pairs back to MARK and assigns them into the dict.", b[29:30])

    s.group("Stop")
    s.add("hdr", "STOP", "0x2E ('.')", "Terminates the pickle VM and returns the top of stack.", b[30:31])

    s.step("Protocol and frame", "PROTO 4 selects protocol version 4, and FRAME declares 20 buffered bytes ahead.")
    s.step("Dictionary construction", "A pickle is a stack program: it creates an empty dict, pushes MARK, keys and values, then runs SETITEMS.")
    s.step("Stop", "STOP (0x2E) ends the stream. Inspect pickles statically with pickletools; never load untrusted ones.")
    return s


def verify(s):
    b = bytes(s.data)
    ops = [(op.name, arg, pos) for op, arg, pos in pickletools.genops(b)]
    expected = [
        ("PROTO", 4, 0),
        ("FRAME", 20, 2),
        ("EMPTY_DICT", None, 11),
        ("MEMOIZE", None, 12),
        ("MARK", None, 13),
        ("SHORT_BINUNICODE", "a", 14),
        ("MEMOIZE", None, 17),
        ("BININT1", 1, 18),
        ("SHORT_BINUNICODE", "b", 20),
        ("MEMOIZE", None, 23),
        ("SHORT_BINUNICODE", "hi", 24),
        ("MEMOIZE", None, 28),
        ("SETITEMS", None, 29),
        ("STOP", None, 30),
    ]
    require(ops == expected, f"Unexpected pickle opcodes: {ops}")
    require(all(name not in ("GLOBAL", "STACK_GLOBAL", "REDUCE", "INST", "OBJ", "NEWOBJ", "NEWOBJ_EX", "BUILD")
                for name, _, _ in ops), "Sample must contain no callable/import opcodes")
    print("PASS pickletools (static disassembly only; never loaded)", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
