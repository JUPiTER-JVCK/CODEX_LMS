"""Build and verify a minimal BitTorrent BEP 3 Bencode dictionary."""

import sys

from fixed_bytes_c import BENCODE
from research_model import Sample, require


def make_sample():
    b = BENCODE
    s = Sample("sample.bencode", "bencode")

    s.group("Dictionary start")
    s.add("hdr", "Start marker", "d", "Starts a Bencode dictionary; keys must be raw-byte sorted.", b[0:1])

    s.group("Entry a (integer 42)")
    s.add("str", "Key a", "1:a", "Length-prefixed string key 'a'.", b[1:4])
    s.add("dat", "Integer 42", "i42e", "Base-10 signed integer delimited by 'i' and 'e'.", b[4:8])

    s.group("Entry l (list [1, 2])")
    s.add("str", "Key l", "1:l", "Length-prefixed string key 'l'.", b[8:11])
    s.add("hdr", "List start", "l", "Starts a Bencode list.", b[11:12])
    s.add("dat", "Element 0", "i1e", "Integer 1.", b[12:15])
    s.add("dat", "Element 1", "i2e", "Integer 2.", b[15:18])
    s.add("hdr", "List end", "e", "Closes the list.", b[18:19])

    s.group("Entry s (string CODEX)")
    s.add("str", "Key s", "1:s", "Length-prefixed string key 's'.", b[19:22])
    s.add("len", "String prefix", "5:", "Decimal byte length followed by colon.", b[22:24])
    s.add("str", "String value", "CODEX", "Five raw bytes.", b[24:29])

    s.group("Dictionary end")
    s.add("hdr", "End marker", "e", "Closes the top-level dictionary.", b[29:30])

    s.step("Dictionary start", "A leading 'd' opens a dictionary whose keys must appear in sorted raw-byte order.")
    s.step("Entry a (integer 42)", "Key '1:a' holds integer 'i42e' with no leading zeros.")
    s.step("Entry l (list [1, 2])", "Key '1:l' holds list 'l i1e i2e e'.")
    s.step("Entry s (string CODEX)", "Key '1:s' holds length-prefixed string '5:CODEX', closed by the outer 'e'.", through="Dictionary end")
    return s


def decode(buf, pos):
    ch = buf[pos:pos + 1]
    if ch == b"i":
        end = buf.index(b"e", pos + 1)
        raw = buf[pos + 1:end]
        require(raw != b"-0" and not (len(raw) > 1 and raw.startswith(b"0")) and not raw.startswith(b"-0"),
                "Invalid integer encoding")
        return int(raw), end + 1
    if ch == b"l":
        pos += 1
        items = []
        while buf[pos:pos + 1] != b"e":
            val, pos = decode(buf, pos)
            items.append(val)
        return items, pos + 1
    if ch == b"d":
        pos += 1
        out = {}
        keys = []
        while buf[pos:pos + 1] != b"e":
            k, pos = decode(buf, pos)
            require(isinstance(k, bytes), "Dict key must be bytes")
            keys.append(k)
            v, pos = decode(buf, pos)
            out[k] = v
        require(keys == sorted(keys), "Dictionary keys are not sorted")
        return out, pos + 1
    if ch.isdigit():
        colon = buf.index(b":", pos)
        ln = int(buf[pos:colon])
        start = colon + 1
        return buf[start:start + ln], start + ln
    raise ValueError(f"Unexpected token {ch!r}")


def verify(s):
    b = bytes(s.data)
    obj, pos = decode(b, 0)
    require(pos == len(b) and obj == {b"a": 42, b"l": [1, 2], b"s": b"CODEX"}, f"Unexpected bencode: {obj}")
    try:
        import bencodepy
        require(bencodepy.decode(b) == obj, "bencodepy decoded differently")
        print("PASS bencodepy", file=sys.stderr)
    except ImportError:
        print("SKIP bencodepy: module not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
