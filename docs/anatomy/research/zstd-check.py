"""Generate a single-segment Zstandard frame with one raw block and a checksum."""

import sys

from frame_hash import xxh64
from research_model import Sample, bit, outside, require


PAYLOAD = b"wave A\n"
MAGIC = bytes.fromhex("28 b5 2f fd")


def make_sample():
    s = Sample("sample.zst", "zstd")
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
    s.add("len", "Frame content size", f"{len(PAYLOAD)} bytes", "Total decoded content.", bytes((len(PAYLOAD),)))
    s.group("Raw block")
    header = (len(PAYLOAD) << 3) | 1
    s.add("hdr", "Block header", "Last block, raw, 7 bytes", "Contains the final bit, block type and block size.",
          header.to_bytes(3, "little"), le=True, bits=[
              bit(0, 1, "Last block", "Signals the final block.", {1: "Last"}),
              bit(1, 2, "Block type", "Selects how to read the block.",
                  {0: "Raw", 1: "RLE", 2: "Compressed", 3: "Reserved"}),
              bit(3, 21, "Block size", "Stored byte count for a raw block."),
          ])
    s.add("dat", "Raw data", "wave A followed by LF", "These bytes are copied to the output.", PAYLOAD)
    s.group("Content checksum")
    checksum = xxh64(PAYLOAD) & 0xFFFFFFFF
    s.add("chk", "Content checksum", f"0x{checksum:08X}", "Low 32 bits of seed-zero XXH64 over the decoded data.",
          checksum.to_bytes(4, "little"))
    s.step("Frame header", "Read the descriptor, then the one-byte decoded size.")
    s.step("Raw block", "Read the three-byte block header. Copy seven bytes and stop reading blocks.")
    s.step("Content checksum", "Compare the trailer with the low 32 bits of XXH64 over the seven bytes.")
    return s


if __name__ == "__main__":
    sample = make_sample()
    b = sample.data
    header = int.from_bytes(b[6:9], "little")
    require(b[:4] == MAGIC and b[4] == 0x24 and header & 7 == 1, "Unexpected frame or block type")
    decoded = b[9:-4]
    require(b[5] == header >> 3 == len(decoded) and decoded == PAYLOAD, "Wrong raw content")
    require(int.from_bytes(b[-4:], "little") == xxh64(decoded) & 0xFFFFFFFF, "Bad content checksum")
    output = outside(["zstd", "-qdc"], b)
    if output is not None:
        require(output == PAYLOAD, "zstd decoded different content")
        print("PASS zstd", file=sys.stderr)
    sample.finish(__file__)
