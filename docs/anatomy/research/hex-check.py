"""Generate an Intel HEX file with an extended address and four text bytes."""

import sys

from research_model import Sample, outside, require


DATA = b"WAVE"


def record(s, group, typ, address, data):
    s.group(group)
    header = bytes((len(data),)) + address.to_bytes(2, "big") + bytes((typ,))
    check = (-sum(header + data)) & 0xFF

    def digits(kind, name, value, encoded, desc):
        s.add(kind, name, value, desc, encoded.hex().upper().encode())

    s.add("sig", "Record start", "Colon", "Introduces a text record.", b":")
    digits("len", "Byte count", f"{len(data)} bytes", header[:1], "Counts decoded data bytes.")
    digits("len", "Address", f"0x{address:04X}", header[1:3], "16-bit record address.")
    digits("hdr", "Record type", f"{typ:02X}", header[3:], "Selects the record meaning.")
    if data:
        digits("dat", "Extended linear address" if typ else "Data", "Upper address 0x0001" if typ else "WAVE",
               data, "Replaces the upper 16 address bits." if typ else "Four data bytes at the effective address.")
    digits("chk", "Checksum", f"0x{check:02X}", bytes((check,)), "Two's complement of the decoded byte sum.")
    s.add("gap", "Line ending", "CRLF", "Ends this record line.", b"\r\n")


def make_sample():
    s = Sample("sample.hex", "hex")
    record(s, "Extended linear address record", 4, 0, b"\0\1")
    record(s, "Data record", 0, 0x10, DATA)
    record(s, "End-of-file record", 1, 0, b"")
    s.step("Extended linear address record", "Set the upper address bits to 0x0001.")
    s.step("Data record", "Place four bytes at 0x00010010 and check the byte sum.")
    s.step("End-of-file record", "Read the zero-length end-of-file record.")
    return s


def verify(s):
    expected = [(4, 0, b"\0\1"), (0, 0x10, DATA), (1, 0, b"")]
    lines = s.data.splitlines()
    require(len(lines) == len(expected), "Wrong record count")
    for line, (typ, address, data) in zip(lines, expected):
        require(line.startswith(b":"), "Missing record colon")
        decoded = bytes.fromhex(line[1:].decode("ascii"))
        require(decoded[:-1] == bytes((len(data),)) + address.to_bytes(2, "big") + bytes((typ,)) + data,
                "Wrong record fields")
        require(sum(decoded) % 256 == 0, "Bad Intel HEX checksum")
    result = outside(["srec_cat", "-", "-Intel", "-offset", "-0x10010", "-o", "-", "-Binary"], s.data)
    if result is not None:
        require(result == DATA, "SRecord decoded different bytes or a different address")
        print("PASS SRecord Intel HEX validator", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
