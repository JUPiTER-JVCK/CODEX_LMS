"""Generate the raw and compressed Zstandard teaching frames."""

import sys

from frame_hash import xxh64
from research_model import Sample, bit, finish_samples, outside, require


MAGIC = bytes.fromhex("28 b5 2f fd")
RAW = b"wave A\n"
REPEATED = b"ABCD" * 6
# From zstd 1.5.7 -q -3 --stream-size=24 -c, with REPEATED on standard input.
COMPRESSED_BLOCK = bytes.fromhex("20 41 42 43 44 01 00 d3 8e 08")


def make_sample(filename, plain, block, *, compressed):
    s = Sample(filename, "zstd")
    s.group("Frame header")
    s.add("sig", "Magic", "0xFD2FB528", "Identifies a Zstandard frame.", MAGIC)
    s.add("hdr", "Frame header descriptor", "0x24", "Selects one segment and a content checksum.",
          b"\x24", bits=[
              bit(6, 2, "Content size mode", "With single segment, zero selects one size byte."),
              bit(5, 1, "Single segment", "Omits the Window Descriptor.", {1: "Single segment"}),
              bit(4, 1, "Unused", "Set to zero by the encoder."),
              bit(3, 1, "Reserved", "Must be zero."),
              bit(2, 1, "Content checksum", "A checksum follows the last block.", {1: "Present"}),
              bit(0, 2, "Dictionary ID mode", "Zero omits the dictionary ID."),
          ])
    s.add("len", "Frame content size", f"{len(plain)} bytes", "Total decoded content.", bytes((len(plain),)))
    block_name = "Compressed block" if compressed else "Raw block"
    s.group(block_name)
    header = (len(block) << 3) | ((2 if compressed else 0) << 1) | 1
    name = "compressed" if compressed else "raw"
    s.add("hdr", "Block header", f"Last block, {name}, {len(block)} bytes",
          "Contains the final bit, block type and stored block size.",
          header.to_bytes(3, "little"), le=True, bits=[
              bit(0, 1, "Last block", "Signals the final block.", {1: "Last"}),
              bit(1, 2, "Block type", "Selects how to read the block.",
                  {0: "Raw", 1: "RLE", 2: "Compressed", 3: "Reserved"}),
              bit(3, 21, "Block size", "Stored data size for raw and compressed blocks."),
          ])
    if compressed:
        s.group("Literals section")
        s.add("hdr", "Literals section header", "Raw, 4 literals",
              "For this raw format, bit 2 selects the one-byte form and bit 3 already belongs to the size.",
              block[:1], bits=[
                  bit(0, 2, "Literals block type", "Selects how literals are stored.", {0: "Raw"}),
                  bit(2, 1, "Size format selector", "Zero here selects the one-byte form."),
                  bit(3, 5, "Regenerated size", "Number of literals after decoding."),
              ])
        s.add("dat", "Raw literals", "ABCD", "Four literal bytes feed the sequence.", block[1:5])
        s.group("Sequences section")
        s.add("len", "Sequence count", "1 sequence", "One-byte form for counts below 128.", block[5:6])
        s.add("hdr", "Symbol compression modes", "All predefined",
              "Uses the predefined decoding tables for lengths and offsets.", block[6:7], bits=[
                  bit(6, 2, "Literal length mode", "Selects the literal-length decoding table.", {0: "Predefined"}),
                  bit(4, 2, "Offset mode", "Selects the offset decoding table.", {0: "Predefined"}),
                  bit(2, 2, "Match length mode", "Selects the match-length decoding table.", {0: "Predefined"}),
                  bit(0, 2, "Reserved", "Must be zero."),
              ])
        s.add("dat", "Sequence bitstream", "D3 8E 08",
              "Read backwards. The decoder states, additional values and end bit share bytes and stay in one field.",
              block[7:])
    else:
        s.add("dat", "Raw data", "wave A followed by LF", "These bytes are copied to the output.", block)
    s.group("Content checksum")
    checksum = xxh64(plain) & 0xFFFFFFFF
    s.add("chk", "Content checksum", f"0x{checksum:08X}", "Low 32 bits of seed-zero XXH64 over the decoded data.",
          checksum.to_bytes(4, "little"))
    s.step("Frame header", "Read the descriptor, then the one-byte decoded size.")
    if compressed:
        s.step("Compressed block", "Read the block header and use its size to bound both sections.",
               through="Sequences section")
        s.step("Literals section", "Read the one-byte literals header and take four raw literals.")
        s.step("Sequences section", "Read the count and modes, then read the bitstream backwards. The sequence copies four literals and repeats their pattern with a match.")
    else:
        s.step("Raw block", "Read the three-byte block header. Copy seven bytes and stop reading blocks.")
    s.step("Content checksum", "Compare the trailer with the low 32 bits of XXH64 over the decoded bytes.")
    return s


def verify(sample, expected, expected_block):
    b = sample.data
    header = int.from_bytes(b[6:9], "little")
    require(b[:4] == MAGIC and b[4] == 0x24 and header & 1 and b[5] == len(expected),
            "Unexpected frame header or decoded size")
    block = b[9:-4]
    require(header >> 3 == len(block) and block == expected_block, "Wrong block extent or data")
    if expected_block == COMPRESSED_BLOCK:
        require(header & 7 == 5 and block[0] & 7 == 0, "Wrong compressed block or literals type")
        literal_end = 1 + (block[0] >> 3)
        require(block[1:literal_end] * 6 == expected and block[literal_end:literal_end + 2] == b"\1\0",
                "Wrong literals, sequence count or decoding modes")
    else:
        require(header & 7 == 1 and block == expected, "Wrong raw block")
    require(int.from_bytes(b[-4:], "little") == xxh64(expected) & 0xFFFFFFFF, "Bad content checksum")
    output = outside(["zstd", "-qdc"], b)
    if output is not None:
        require(output == expected, "zstd decoded different content")
        print(f"PASS zstd ({sample.filename})", file=sys.stderr)


if __name__ == "__main__":
    raw = make_sample("sample.zst", RAW, RAW, compressed=False)
    compressed = make_sample("compressed.zst", REPEATED, COMPRESSED_BLOCK, compressed=True)
    verify(raw, RAW, RAW)
    verify(compressed, REPEATED, COMPRESSED_BLOCK)
    finish_samples(__file__, [("raw", raw), ("compressed", compressed)])
