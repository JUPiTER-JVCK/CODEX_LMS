"""Generate a checksummed LZ4 frame with one literal/match block."""

import ctypes
import sys

from frame_hash import xxh32
from research_model import Sample, bind, bit, library, require


MAGIC = bytes.fromhex("04 22 4d 18")
LITERALS = b"ABCD"
TAIL = b"hello"
PAYLOAD = LITERALS * 3 + TAIL
BLOCK = bytes((0x44,)) + LITERALS + b"\x04\x00" + bytes((0x50,)) + TAIL
DESCRIPTOR = bytes((0x7C, 0x40)) + len(PAYLOAD).to_bytes(8, "little")


def make_sample():
    s = Sample("sample.lz4", "lz4")
    s.group("Frame header")
    s.add("sig", "Magic", "0x184D2204", "Identifies an LZ4 frame.", MAGIC)
    s.add("hdr", "FLG", "0x7C", "Selects independent blocks, a content size and both optional checksums.",
          DESCRIPTOR[:1], bits=[
              bit(6, 2, "Version", "Frame format version.", {1: "Version 1"}),
              bit(5, 1, "Block independence", "The block can be decoded without previous blocks.", {1: "Independent"}),
              bit(4, 1, "Block checksum", "A checksum follows each block.", {1: "Present"}),
              bit(3, 1, "Content size", "An eight-byte decoded size follows BD.", {1: "Present"}),
              bit(2, 1, "Content checksum", "A checksum follows the end mark.", {1: "Present"}),
              bit(1, 1, "Reserved", "Must be zero."),
              bit(0, 1, "Dictionary ID", "Zero omits the dictionary ID."),
          ])
    s.add("hdr", "BD", "64 KiB maximum block", "Specifies the maximum uncompressed block size.",
          DESCRIPTOR[1:2], bits=[
              bit(7, 1, "Reserved", "Must be zero."),
              bit(4, 3, "Maximum block size", "Selects the block size limit.",
                  {4: "64 KiB", 5: "256 KiB", 6: "1 MiB", 7: "4 MiB"}),
              bit(0, 4, "Reserved", "Must be zero."),
          ])
    s.add("len", "Content size", f"{len(PAYLOAD)} bytes", "Decoded byte count.", DESCRIPTOR[2:])
    hc = (xxh32(DESCRIPTOR) >> 8) & 0xFF
    s.add("chk", "Header checksum", f"0x{hc:02X}", "Bits 8–15 of XXH32 over FLG, BD and content size.", bytes((hc,)))

    s.group("Compressed data block")
    s.add("len", "Block size and flag", f"{len(BLOCK)} stored bytes, compressed",
          "The high bit is clear for compressed data.", len(BLOCK).to_bytes(4, "little"),
          le=True, bits=[
              bit(31, 1, "Uncompressed", "A set bit marks a raw block.", {0: "Compressed", 1: "Raw"}),
              bit(0, 31, "Block size", "Length of the stored block."),
          ])
    token = [
        bit(4, 4, "Literal length", "Literal count before any extension bytes."),
        bit(0, 4, "Match length code", "Add four for a match. The last sequence has no match."),
    ]
    s.add("dat", "First token", "4 literals, 8-byte match", "Starts a literal and match sequence.", BLOCK[:1], bits=token)
    s.add("dat", "First literals", "ABCD", "Copied directly to the output.", LITERALS)
    s.add("len", "Match offset", "4 bytes back", "Copy eight bytes with overlap allowed.", BLOCK[5:7])
    s.add("dat", "Final token", "5 literals", "Starts the last, literal-only sequence.", BLOCK[7:8], bits=token)
    s.add("dat", "Final literals", "hello", "Copied directly to the output.", TAIL)
    checksum = xxh32(BLOCK)
    s.add("chk", "Block checksum", f"0x{checksum:08X}", "XXH32 over the 13 stored block bytes.",
          checksum.to_bytes(4, "little"))

    s.group("Frame trailer")
    s.add("sig", "End mark", "0x00000000", "A zero block size ends the block stream.", bytes(4))
    checksum = xxh32(PAYLOAD)
    s.add("chk", "Content checksum", f"0x{checksum:08X}", "XXH32 over all 17 decoded bytes.",
          checksum.to_bytes(4, "little"))
    s.step("Frame header", "Read the options and the decoded size, then check the frame descriptor.")
    s.step("Compressed data block", "Read the first literals, copy the match four bytes back, then append the final literals.")
    s.step("Frame trailer", "Stop at the zero block size and check the decoded content checksum.")
    return s


def verify(s):
    b = s.data
    count = int.from_bytes(b[15:19], "little")
    stored = b[19:19 + count]
    require(b[:4] == MAGIC and b[4:6] == DESCRIPTOR[:2], "Wrong LZ4 header")
    require(count == len(BLOCK) and stored == BLOCK and b[-8:-4] == bytes(4), "Wrong LZ4 block")
    offset = int.from_bytes(stored[5:7], "little")
    decoded = bytearray(stored[1:1 + (stored[0] >> 4)])
    for _ in range((stored[0] & 15) + 4):
        decoded.append(decoded[-offset])
    decoded.extend(stored[8:8 + (stored[7] >> 4)])
    require(decoded == PAYLOAD and len(decoded) == int.from_bytes(b[6:14], "little"), "Wrong decoded content")
    require(b[14] == (xxh32(b[4:14]) >> 8) & 0xFF, "Bad header checksum")
    require(int.from_bytes(b[-12:-8], "little") == xxh32(stored), "Bad block checksum")
    require(int.from_bytes(b[-4:], "little") == xxh32(decoded), "Bad content checksum")

    lib = library("lz4")
    if lib is None:
        return
    ptr, size = ctypes.c_void_p, ctypes.c_size_t
    check_error = bind(lib, "LZ4F_isError", ctypes.c_uint, size)
    context = ptr()
    create = bind(lib, "LZ4F_createDecompressionContext", size, ctypes.POINTER(ptr), ctypes.c_uint)
    require(not check_error(create(ctypes.byref(context), 100)), "liblz4 context failed")
    try:
        decompress = bind(lib, "LZ4F_decompress", size, ptr, ptr, ctypes.POINTER(size),
                          ctypes.c_char_p, ctypes.POINTER(size), ptr)
        buf = ctypes.create_string_buffer(len(PAYLOAD) + 1)
        in_size, out_size = size(len(b)), size(len(buf))
        result = decompress(context, buf, ctypes.byref(out_size), bytes(b), ctypes.byref(in_size), None)
        require(result == 0 and in_size.value == len(b), "liblz4 did not consume the frame")
        require(buf.raw[:out_size.value] == PAYLOAD, "liblz4 decoded different content")
    finally:
        bind(lib, "LZ4F_freeDecompressionContext", size, ptr)(context)
    print("PASS liblz4", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
