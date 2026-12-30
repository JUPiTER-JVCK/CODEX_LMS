"""Generate a one-block bzip2 stream and check its unaligned trailer."""

import bz2
import sys

from research_model import Sample, bit, outside, require


PAYLOAD = b"wave A\n"
BLOCK_MAGIC = 0x314159265359
END_MAGIC = 0x177245385090


def bit_string(data):
    return "".join(f"{b:08b}" for b in data)


def crc(data):
    value = 0xFFFFFFFF
    for byte in data:
        value ^= byte << 24
        for _ in range(8):
            carry = value & 0x80000000
            value = (value << 1) & 0xFFFFFFFF
            if carry:
                value ^= 0x04C11DB7
    return value ^ 0xFFFFFFFF


def make_sample(raw):
    s = Sample("sample.bz2", "bz2")
    s.group("Stream header")
    s.add("sig", "Stream signature", "BZh", "Identifies a bzip2 stream.", raw[:3])
    s.add("len", "Block size digit", "1 (100,000-byte size setting)", "ASCII size digit.", raw[3:4])

    s.group("Compressed block")
    s.add("sig", "Block marker", "0x314159265359", "Starts the first block.", raw[4:10])
    s.add("chk", "Block CRC", f"0x{int.from_bytes(raw[10:14], 'big'):08X}",
          "CRC-32/BZIP2 over the decoded block.", raw[10:14])
    block = bit_string(raw[14:18])
    s.add("hdr", "Block flags, BWT pointer and start of bitmap",
          f"Randomised {block[0]}, original pointer {int(block[1:25], 2)}",
          "The randomisation bit, 24-bit pointer and first seven bits of the in-use group bitmap share these bytes.",
          raw[14:18], bits=[
              bit(31, 1, "Randomised", "Legacy randomisation flag.", {0: "Clear"}),
              bit(7, 24, "Original pointer", "Position of the original string in the transform."),
              bit(0, 7, "In-use group bitmap start", "The remaining nine bits follow in the next region."),
          ])
    s.add("dat", "Compressed block body", "In-use map, Huffman tables and coded symbols",
          "Starts with the rest of the group bitmap. The body boundaries within these bytes are bit positions.",
          raw[18:39])

    s.group("End marker and stream CRC")
    s.add("dat", "Shared block and end-marker byte", f"0x{raw[39]:02X}",
          "The high five bits end the block. The low three begin the 48-bit end marker.", raw[39:40],
          bits=[bit(3, 5, "End of block", "Last five bits of the block body."),
                bit(0, 3, "Start of end marker", "First three bits of the end marker.")])
    s.add("sig", "Middle of end marker", raw[40:45].hex(" ").upper(),
          "Forty consecutive bits within the end marker.", raw[40:45])
    s.add("hdr", "Shared marker and CRC byte", f"0x{raw[45]:02X}",
          "The high five bits finish the marker. The low three start the stream CRC.", raw[45:46],
          bits=[bit(3, 5, "End of marker", "Last five marker bits."),
                bit(0, 3, "Start of CRC", "First three CRC bits.")])
    s.add("chk", "Middle of stream CRC", raw[46:49].hex(" ").upper(),
          "The 24 CRC bits between the two shared bytes.", raw[46:49])
    s.add("hdr", "Shared CRC and padding byte", f"0x{raw[49]:02X}",
          "The high five bits finish the CRC. Three zero bits pad the final byte.", raw[49:],
          bits=[bit(3, 5, "End of CRC", "Last five CRC bits."),
                bit(0, 3, "Padding", "Zero bits after the CRC.", {0: "Zero"})])
    s.step("Stream header", "Read BZh and the size digit.")
    s.step("Compressed block", "Read the marker and block CRC. The flags, map and coded data follow without alignment between bit fields.")
    s.step("End marker and stream CRC", "The end marker begins in the low three bits of byte 39. Reassemble it and the stream CRC before checking the final padding.")
    return s


if __name__ == "__main__":
    raw = bz2.compress(PAYLOAD, compresslevel=1)
    bits = bit_string(raw)
    require(len(raw) == 50 and raw[:4] == b"BZh1", "Unexpected one-block sample layout")
    require(int(bits[32:80], 2) == BLOCK_MAGIC and int(bits[317:365], 2) == END_MAGIC,
            "Wrong bit positions for bzip2 markers")
    decoded = bz2.decompress(raw)
    require(decoded == PAYLOAD, "Python bz2 decoded different content")
    expected = crc(decoded)
    require(int(bits[80:112], 2) == expected, "Bad block CRC")
    # The stream fold starts at zero, so for one block it equals the block CRC.
    require(int(bits[365:397], 2) == expected and bits[397:] == "000", "Bad stream CRC or padding")
    output = outside(["bzip2", "-dc"], raw)
    if output is not None:
        require(output == PAYLOAD, "bzip2 decoded different content")
        print("PASS bzip2", file=sys.stderr)
    make_sample(raw).finish(__file__)
