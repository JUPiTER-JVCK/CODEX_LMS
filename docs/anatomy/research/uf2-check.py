"""Generate one UF2 record with four illustrative text bytes."""

import struct
import sys

from research_model import Sample, bit, outside, require
from wave_b_checks import sample_file


FIRST = 0x0A324655
SECOND = 0x9E5D5157
LAST = 0x0AB16F30
ADDRESS = 0x10000000
FAMILY = 0xE48BFF56
PAYLOAD = b"WAVE"


def make_sample():
    s = Sample("sample.uf2", "uf2")

    def word(kind, name, val, desc, value, bits=None):
        s.add(kind, name, val, desc, struct.pack("<I", value), bits=bits, le=True)

    s.group("UF2 block header")
    word("sig", "First magic", "0x0A324655", "The bytes spell UF2 followed by LF.", FIRST)
    word("sig", "Second magic", "0x9E5D5157", "Second word of the block signature.", SECOND)
    word("hdr", "Flags", "0x00002000", "Declares a family ID.", 0x2000, [
        bit(0, 1, "Not main flash", "Marks a block to skip when writing main flash."),
        bit(12, 1, "File container", "Marks a file-container block."),
        bit(13, 1, "Family ID present", "The last header word names a device family.", {1: "Present"}),
        bit(14, 1, "MD5 present", "The block carries an MD5 extension."),
        bit(15, 1, "Extension tags", "The block carries extension tags."),
    ])
    word("len", "Target address", "0x10000000", "Example destination address in the record.", ADDRESS)
    word("len", "Payload size", "4 bytes", "Number of bytes before the padding.", len(PAYLOAD))
    word("hdr", "Block number", "Block 0", "Zero-based sequence number.", 0)
    word("len", "Total blocks", "1 block", "Total number of blocks in this file.", 1)
    word("hdr", "Family ID", "0xE48BFF56 (RP2040)", "Family named by the flag.", FAMILY)
    s.group("Block data area")
    s.add("dat", "Payload", "WAVE", "Four illustrative text bytes.", PAYLOAD)
    s.add("gap", "Padding", "472 zero bytes", "Fills the rest of the 476-byte data area.", bytes(476 - len(PAYLOAD)))
    s.group("End magic")
    word("sig", "End magic", "0x0AB16F30", "Required word at the end of the block.", LAST)
    s.step("UF2 block header", "Read both initial magic words, the family flag and the four-byte payload size.")
    s.step("Block data area", "Take the four payload bytes and skip the padding.")
    s.step("End magic", "Confirm the final magic word at byte 508.")
    return s


def verify(s):
    require(len(s.data) == 512, "Wrong UF2 block size")
    first, second, flags, address, size, block, count, family = struct.unpack_from("<8I", s.data)
    require((first, second, flags, address, block, count, family) ==
            (FIRST, SECOND, 0x2000, ADDRESS, 0, 1, FAMILY), "Wrong UF2 header")
    require(s.data[32:32 + size] == PAYLOAD and not any(s.data[32 + size:508]), "Wrong data or padding")
    require(struct.unpack_from("<I", s.data, 508)[0] == LAST, "Wrong end magic")
    with sample_file(s) as path:
        report = outside(["uf2conv.py", "-i", str(path)], b"")
        if report is not None:
            require(b"0xe48bff56" in report and b"0x10000000" in report, "UF2 tool found the wrong header")
            target = path.with_suffix(".bin")
            outside(["uf2conv.py", "-c", "-o", str(target), str(path)], b"")
            require(target.read_bytes() == PAYLOAD, "UF2 tool extracted different bytes")
            print("PASS Microsoft uf2conv metadata and conversion", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
