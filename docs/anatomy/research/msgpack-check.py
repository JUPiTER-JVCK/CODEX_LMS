"""Build and verify a minimal MessagePack map."""

import sys

from fixed_bytes_c import MSGPACK
from research_model import Sample, bit, require


def make_sample():
    b = MSGPACK
    s = Sample("sample.msgpack", "msgpack")

    s.group("Map header")
    s.add("hdr", "fixmap(3)", "0x83 (3 key-value pairs)",
          "High nibble 1000 selects fixmap; low nibble 3 gives the pair count.", b[0:1],
          bits=[
              bit(0, 4, "Count", "Number of key-value pairs.", {3: "3 pairs"}),
              bit(4, 4, "Format tag", "1000 selects fixmap.", {8: "fixmap"}),
          ])

    s.group("Pair 1 (a: 42)")
    s.add("hdr", "fixstr(1)", "0xA1 (1-byte string)", "101xxxxx marks a short UTF-8 string.", b[1:2])
    s.add("str", "Key", "a", "UTF-8 key.", b[2:3])
    s.add("dat", "positive fixint", "42 (0x2A)", "0xxxxxxx stores integers 0 to 127 in one byte.", b[3:4])

    s.group("Pair 2 (ok: true)")
    s.add("hdr", "fixstr(2)", "0xA2 (2-byte string)", "101xxxxx with length 2.", b[4:5])
    s.add("str", "Key", "ok", "UTF-8 key.", b[5:7])
    s.add("dat", "true", "0xC3", "Single-byte boolean true.", b[7:8])

    s.group("Pair 3 (s: hi)")
    s.add("hdr", "fixstr(1)", "0xA1 (1-byte string)", "101xxxxx with length 1.", b[8:9])
    s.add("str", "Key", "s", "UTF-8 key.", b[9:10])
    s.add("hdr", "fixstr(2)", "0xA2 (2-byte string)", "101xxxxx with length 2.", b[10:11])
    s.add("str", "Value", "hi", "Two-byte UTF-8 string.", b[11:13])

    s.step("Map header", "0x83 opens a fixmap with three key-value pairs.")
    s.step("Pair 1 (a: 42)", "fixstr 'a' is paired with positive fixint 42 (0x2A) in one byte.")
    s.step("Pair 2 (ok: true)", "fixstr 'ok' maps to single-byte true (0xC3).")
    s.step("Pair 3 (s: hi)", "fixstr 's' maps to fixstr 'hi'. No end marker is needed because the map header gave the pair count.")
    return s


def decode(buf, pos):
    tag = buf[pos]
    pos += 1
    if 0x00 <= tag <= 0x7F:
        return tag, pos
    if tag == 0xC3:
        return True, pos
    if 0xA0 <= tag <= 0xBF:
        n = tag & 0x1F
        return buf[pos:pos + n].decode("utf-8"), pos + n
    if 0x80 <= tag <= 0x8F:
        n = tag & 0x0F
        out = {}
        for _ in range(n):
            k, pos = decode(buf, pos)
            v, pos = decode(buf, pos)
            out[k] = v
        return out, pos
    raise ValueError(f"Unsupported tag {tag:#x}")


def verify(s):
    b = bytes(s.data)
    obj, pos = decode(b, 0)
    require(pos == len(b) and obj == {"a": 42, "ok": True, "s": "hi"}, f"Unexpected MessagePack: {obj}")
    try:
        import msgpack
        require(msgpack.unpackb(b, raw=False) == obj, "msgpack package decoded differently")
        print("PASS msgpack", file=sys.stderr)
    except ImportError:
        print("SKIP msgpack: module not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
