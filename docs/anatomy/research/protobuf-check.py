"""Build and verify a minimal Protocol Buffers (proto3) wire-format message."""

import sys

from fixed_bytes_c import PROTOBUF
from research_model import Sample, bit, outside, require


def decode_varint(buf, pos):
    val, shift = 0, 0
    start = pos
    while True:
        byte = buf[pos]
        pos += 1
        val |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return val, pos, pos - start
        shift += 7


def make_sample():
    b = PROTOBUF
    s = Sample("sample.pb", "protobuf")

    s.group("Field 1 (varint)")
    s.add("hdr", "Tag 1", "field 1, wire type 0 (VARINT)",
          "Low three bits give the wire type; upper bits give field number 1. No field name is stored.",
          b[0:1], bits=[
              bit(0, 3, "Wire type", "0 means VARINT.", {0: "VARINT"}),
              bit(3, 4, "Field number", "Matches field `id = 1` in the .proto schema.", {1: "Field 1"}),
              bit(7, 1, "Continuation", "0 means the tag fits in one byte.", {0: "Last byte"}),
          ])
    s.add("dat", "Value 150", "150 (base-128 varint)",
          "Drop MSB continuation bits and reverse 7-bit groups: (0000001 << 7) | 0010110 = 150.",
          b[1:3])

    s.group("Field 2 (string)")
    s.add("hdr", "Tag 2", "field 2, wire type 2 (LEN)",
          "Wire type 2 means a varint length prefix followed by payload bytes.",
          b[3:4], bits=[
              bit(0, 3, "Wire type", "2 means length-delimited (LEN).", {2: "LEN"}),
              bit(3, 4, "Field number", "Matches field `label = 2` in the .proto schema.", {2: "Field 2"}),
              bit(7, 1, "Continuation", "0 means the tag fits in one byte.", {0: "Last byte"}),
          ])
    s.add("len", "String length", "5 bytes", "Varint byte length of the UTF-8 string.", b[4:5])
    s.add("str", "String value", "CODEX", "Five UTF-8 bytes without a terminating NUL.", b[5:10])

    s.group("Field 3 (bool)")
    s.add("hdr", "Tag 3", "field 3, wire type 0 (VARINT)",
          "Booleans use wire type 0 with value 0 or 1.",
          b[10:11], bits=[
              bit(0, 3, "Wire type", "0 means VARINT.", {0: "VARINT"}),
              bit(3, 4, "Field number", "Matches field `active = 3` in the .proto schema.", {3: "Field 3"}),
              bit(7, 1, "Continuation", "0 means the tag fits in one byte.", {0: "Last byte"}),
          ])
    s.add("dat", "Boolean value", "1 (true)", "One-byte varint encoding of true.", b[11:12])

    s.step("Field 1 (varint)", "Tag 0x08 means field 1, wire type 0 (VARINT). Bytes 96 01 decode to 150.")
    s.step("Field 2 (string)", "Tag 0x12 means field 2, wire type 2 (LEN), followed by length 5 and UTF-8 bytes CODEX.")
    s.step("Field 3 (bool)", "Tag 0x18 means field 3, wire type 0 (VARINT), with value 1 (true).")
    return s


def verify(s):
    b = bytes(s.data)
    pos = 0
    fields = []
    while pos < len(b):
        tag, pos, _ = decode_varint(b, pos)
        fnum, wtype = tag >> 3, tag & 7
        if wtype == 0:
            val, pos, _ = decode_varint(b, pos)
            fields.append((fnum, wtype, val))
        elif wtype == 2:
            ln, pos, _ = decode_varint(b, pos)
            fields.append((fnum, wtype, b[pos:pos + ln]))
            pos += ln
        else:
            raise ValueError(f"Unexpected wire type {wtype}")
    require(pos == len(b), "Trailing bytes in protobuf")
    require(fields == [(1, 0, 150), (2, 2, b"CODEX"), (3, 0, 1)], f"Unexpected fields: {fields}")
    out = outside(["protoc", "--decode_raw"], b)
    if out is not None:
        text = out.decode("utf-8", "replace")
        require("1: 150" in text and '2: "CODEX"' in text and "3: 1" in text, "protoc output mismatch")
        print("PASS protoc --decode_raw", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
