"""Build and verify a minimal ASN.1 DER SEQUENCE using ITU-T X.690 TLV rules."""

import sys

from fixed_bytes_c import ASN1_DER
from research_model import Sample, bit, outside, require


def make_sample():
    b = ASN1_DER
    s = Sample("sample.der", "asn1")

    s.group("SEQUENCE header")
    s.add("hdr", "SEQUENCE tag", "0x30 (Universal, constructed, tag 16)",
          "Identifies a DER SEQUENCE containing ordered TLV elements.", b[0:1],
          bits=[
              bit(0, 5, "Tag number", "Universal tag 16 is SEQUENCE.", {16: "SEQUENCE"}),
              bit(5, 1, "Constructed", "1 means the value holds nested TLVs.", {1: "Constructed"}),
              bit(6, 2, "Class", "00 selects the Universal tag class.", {0: "Universal"}),
          ])
    s.add("len", "SEQUENCE length", "19 bytes", "Definite short-form length of the nested elements.", b[1:2])

    s.group("INTEGER (42)")
    s.add("hdr", "INTEGER tag", "0x02 (Universal, primitive, tag 2)", "Starts an INTEGER value.", b[2:3])
    s.add("len", "INTEGER length", "1 byte", "Definite length of the integer value.", b[3:4])
    s.add("dat", "INTEGER value", "42", "Minimal big-endian two's-complement encoding of 42.", b[4:5])

    s.group("BOOLEAN (TRUE)")
    s.add("hdr", "BOOLEAN tag", "0x01 (Universal, primitive, tag 1)", "Starts a BOOLEAN value.", b[5:6])
    s.add("len", "BOOLEAN length", "1 byte", "A BOOLEAN always occupies one content byte.", b[6:7])
    s.add("dat", "BOOLEAN value", "0xFF (TRUE)", "DER requires 0xFF for TRUE; BER allows any non-zero byte.", b[7:8])

    s.group("OCTET STRING (CODEX)")
    s.add("hdr", "OCTET STRING tag", "0x04 (Universal, primitive, tag 4)", "Starts a raw byte string.", b[8:9])
    s.add("len", "OCTET STRING length", "5 bytes", "Byte length of the octet string.", b[9:10])
    s.add("dat", "OCTET STRING value", "CODEX", "Five bytes: 43 4F 44 45 58.", b[10:15])

    s.group("UTF8String (Hi)")
    s.add("hdr", "UTF8String tag", "0x0C (Universal, primitive, tag 12)", "Starts a UTF-8 text string.", b[15:16])
    s.add("len", "UTF8String length", "2 bytes", "Byte count of the UTF-8 string.", b[16:17])
    s.add("str", "UTF8String value", "Hi", "Two UTF-8 characters.", b[17:19])

    s.group("NULL")
    s.add("hdr", "NULL tag", "0x05 (Universal, primitive, tag 5)", "Starts a NULL value.", b[19:20])
    s.add("len", "NULL length", "0 bytes", "NULL always has zero content bytes.", b[20:21])

    s.step("SEQUENCE header", "Read the outer constructed SEQUENCE tag (0x30) and its 19-byte definite length.")
    s.step("INTEGER (42)", "Each element is a tag, definite length and value. 0x02 01 2A encodes INTEGER 42.", through="BOOLEAN (TRUE)")
    s.step("OCTET STRING (CODEX)", "Raw bytes use OCTET STRING (0x04) and text uses UTF8String (0x0C).", through="UTF8String (Hi)")
    s.step("NULL", "NULL (0x05 00) carries no value bytes and closes the SEQUENCE.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 21, "Unexpected DER length")
    require(b[0] == 0x30 and b[1] == len(b) - 2, "Outer SEQUENCE length mismatch")
    # Walk nested TLVs manually
    pos, count = 2, 0
    while pos < len(b):
        tag, length = b[pos], b[pos + 1]
        require(not (length & 0x80), "Unexpected long/indefinite length")
        pos += 2 + length
        count += 1
    require(pos == len(b) and count == 5, "Expected 5 nested DER elements")
    out = outside(["openssl", "asn1parse", "-inform", "DER", "-dump"], b)
    if out is not None:
        text = out.decode("utf-8", "replace")
        require("SEQUENCE" in text and "BOOLEAN" in text and "OCTET STRING" in text and "UTF8STRING" in text and "NULL" in text,
                "openssl asn1parse output missing expected types")
        print("PASS openssl asn1parse", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
