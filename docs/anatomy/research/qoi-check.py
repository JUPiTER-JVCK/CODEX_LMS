"""Generate a QOI image with all six chunk types."""

import struct
import sys

from research_model import Sample, bit, outside, require


WIDTH, HEIGHT = 4, 2
FIRST = (40, 50, 60, 128)
SECOND = (20, 30, 40, 128)
THIRD = (21, 29, 40, 128)
FOURTH = (30, 39, 51, 128)
RUN = 3
PIXELS = (FIRST, SECOND, THIRD, FOURTH, FIRST) + (FIRST,) * RUN
END = bytes(7) + b"\x01"


def make_sample():
    s = Sample("sample.qoi", "qoi")
    s.group("Header")
    s.add("sig", "Magic", "qoif", "Identifies a QOI image.", b"qoif")
    s.add("len", "Width", f"{WIDTH} px", "Pixels per row, big-endian.", struct.pack(">I", WIDTH))
    s.add("len", "Height", f"{HEIGHT} px", "Number of rows, big-endian.", struct.pack(">I", HEIGHT))
    s.add("hdr", "Channels", "4 channels", "The image has RGB and alpha channels.", b"\x04")
    s.add("hdr", "Colour space", "sRGB with linear alpha", "Describes the colour values.", b"\x00")

    s.group("RGBA chunk")
    s.add("hdr", "QOI_OP_RGBA tag", "0xFF", "Introduces four explicit channel values.", b"\xff")
    s.add("dat", "RGBA values", "R 40, G 50, B 60, A 128", "Sets pixel 1.", bytes(FIRST))

    s.group("RGB chunk")
    s.add("hdr", "QOI_OP_RGB tag", "0xFE", "Introduces three explicit colour values.", b"\xfe")
    s.add("dat", "RGB values", "R 20, G 30, B 40", "Sets pixel 2 and keeps alpha at 128.",
          bytes(SECOND[:3]))

    s.group("DIFF chunk")
    dr, dg, db = (new - old for new, old in zip(THIRD[:3], SECOND[:3]))
    diff = 0x40 | ((dr + 2) << 4) | ((dg + 2) << 2) | (db + 2)
    differences = {i: f"{i - 2:+d}" for i in range(4)}
    s.add("dat", "QOI_OP_DIFF", "ΔR +1, ΔG −1, ΔB 0", "Makes pixel 3 (21, 29, 40, 128).",
          bytes((diff,)), bits=[
              bit(6, 2, "Tag", "Identifies DIFF.", {1: "DIFF"}),
              bit(4, 2, "dr", "Red difference, stored with bias 2.", differences),
              bit(2, 2, "dg", "Green difference, stored with bias 2.", differences),
              bit(0, 2, "db", "Blue difference, stored with bias 2.", differences),
          ])

    s.group("LUMA chunk")
    dr, dg, db = (new - old for new, old in zip(FOURTH[:3], THIRD[:3]))
    relative = {i: f"{i - 8:+d}" for i in range(16)}
    s.add("dat", "QOI_OP_LUMA tag and dg", "ΔG +10", "Sets the green difference.",
          bytes((0x80 | (dg + 32),)), bits=[
              bit(6, 2, "Tag", "Identifies LUMA.", {2: "LUMA"}),
              bit(0, 6, "dg", "Green difference, stored with bias 32.",
                  {i: f"{i - 32:+d}" for i in range(64)}),
          ])
    s.add("dat", "LUMA relative differences", "ΔR − ΔG = −1, ΔB − ΔG = +1",
          "Makes pixel 4 (30, 39, 51, 128).",
          bytes((((dr - dg + 8) << 4) | (db - dg + 8),)), bits=[
              bit(4, 4, "dr − dg", "Red difference relative to green, bias 8.", relative),
              bit(0, 4, "db − dg", "Blue difference relative to green, bias 8.", relative),
          ])

    s.group("INDEX chunk")
    index = sum(c * w for c, w in zip(FIRST, (3, 5, 7, 11))) % 64
    s.add("dat", "QOI_OP_INDEX", f"Slot {index}", "Recalls the first RGBA value for pixel 5.",
          bytes((index,)), bits=[
              bit(6, 2, "Tag", "Identifies INDEX.", {0: "INDEX"}),
              bit(0, 6, "Index", "Slot of the saved RGBA value."),
          ])

    s.group("RUN chunk")
    s.add("dat", "QOI_OP_RUN", f"{RUN} pixels", "Repeats pixel 5 to fill the row.",
          bytes((0xC0 | (RUN - 1),)), bits=[
              bit(6, 2, "Tag", "Identifies RUN after the full-byte tags have been checked.", {3: "RUN"}),
              bit(0, 6, "Run length", "Repeat count minus one.",
                  {**{i: str(i + 1) for i in range(62)}, 62: "RGB tag", 63: "RGBA tag"}),
          ])

    s.group("End marker")
    s.add("sig", "End marker", END.hex(" ").upper(), "Closes the chunk stream.", END)
    s.step("Header", "Read the dimensions. Expect two rows of four pixels each.")
    s.step("RGBA chunk", "Follow the first row. RGBA sets four channels. RGB, DIFF and LUMA then change the colours while keeping alpha at 128.", through="LUMA chunk")
    s.step("INDEX chunk", "Recall the first pixel's colour and repeat it three times. The end marker follows the second row.", through="End marker")
    return s


def verify(s):
    header = struct.unpack_from(">4sIIBB", s.data)
    require(header == (b"qoif", WIDTH, HEIGHT, 4, 0), "Unexpected QOI header")
    require(header[1] * header[2] == len(PIXELS), "Wrong pixel count")
    require(s.data[-8:] == END, "Wrong end marker. QOI defines no checksum.")
    expected = b"".join(map(bytes, PIXELS))
    dimensions = outside(["magick", "qoi:-", "-format", "%w %h", "info:"], s.data)
    if dimensions is not None:
        require(dimensions == f"{WIDTH} {HEIGHT}".encode(), "ImageMagick found different dimensions")
        pixels = outside(["magick", "qoi:-", "-depth", "8", "rgba:-"], s.data)
        require(pixels == expected, "ImageMagick decoded different pixels")
        print("PASS ImageMagick", file=sys.stderr)
    pixels = outside(["ffmpeg", "-v", "error", "-f", "image2pipe", "-c:v", "qoi", "-i", "pipe:0",
                      "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "pipe:1"], s.data)
    if pixels is not None:
        require(pixels == expected, "FFmpeg decoded different pixels")
        print("PASS FFmpeg", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
