"""Make one QOI sample, verify it with ImageMagick, and print its byte map."""

import json
import struct
import subprocess


WIDTH, HEIGHT = 4, 2
FIRST = (40, 50, 60, 128)
SECOND = (20, 30, 40, 128)
THIRD = (21, 29, 40, 128)
FOURTH = (30, 39, 51, 128)
RUN_LENGTH = 3
PIXELS = (FIRST, SECOND, THIRD, FOURTH, FIRST) + (FIRST,) * RUN_LENGTH
END_MARKER = bytes(7) + b"\x01"


def make_sample():
    sample = bytearray()
    fields = []

    def add(kind, name, value, description, encoded):
        fields.append({
            "o": len(sample),
            "n": len(encoded),
            "k": kind,
            "name": name,
            "val": value,
            "desc": description,
        })
        sample.extend(encoded)

    add("sig", "Magic", "qoif", "Identifies a QOI image.", b"qoif")
    add("len", "Width", WIDTH, "Pixels per row, big-endian.", struct.pack(">I", WIDTH))
    add("len", "Height", HEIGHT, "Number of rows, big-endian.", struct.pack(">I", HEIGHT))
    add("hdr", "Channels", 4, "The image has RGB and alpha channels.", b"\x04")
    add("hdr", "Colour space", 0, "sRGB with linear alpha.", b"\x00")

    add("dat", "QOI_OP_RGBA", list(FIRST), "Sets the four channels.",
        bytes((0xFF, *FIRST)))
    add("dat", "QOI_OP_RGB", list(SECOND[:3]), "Sets RGB and keeps alpha.",
        bytes((0xFE, *SECOND[:3])))

    dr, dg, db = (new - old for new, old in zip(THIRD[:3], SECOND[:3]))
    diff = 0x40 | ((dr + 2) << 4) | ((dg + 2) << 2) | (db + 2)
    add("dat", "QOI_OP_DIFF", [dr, dg, db], "Adds three small RGB differences.",
        bytes((diff,)))

    dr, dg, db = (new - old for new, old in zip(FOURTH[:3], THIRD[:3]))
    luma = bytes((0x80 | (dg + 32), ((dr - dg + 8) << 4) | (db - dg + 8)))
    add("dat", "QOI_OP_LUMA", [dg, dr - dg, db - dg],
        "Adds a green difference and two differences relative to it.", luma)

    index = sum(channel * weight for channel, weight in zip(FIRST, (3, 5, 7, 11))) % 64
    add("dat", "QOI_OP_INDEX", index, "Recalls the first RGBA value.",
        bytes((index,)))
    add("dat", "QOI_OP_RUN", RUN_LENGTH, "Repeats the previous pixel.",
        bytes((0xC0 | (RUN_LENGTH - 1),)))
    add("sig", "End marker", END_MARKER.hex(" "), "Closes the chunk stream.", END_MARKER)
    return bytes(sample), fields


def verify(sample, fields):
    covered = 0
    for field in fields:
        if field["o"] != covered or field["n"] <= 0:
            raise ValueError(f"Gap, overlap or empty field at byte {covered}: {field['name']}")
        covered += field["n"]
    if covered != len(sample):
        raise ValueError("Field list ends at a different offset from the sample")

    magic, width, height, channels, colour_space = struct.unpack_from(">4sIIBB", sample)
    if (magic, width, height, channels, colour_space) != (b"qoif", WIDTH, HEIGHT, 4, 0):
        raise ValueError("Unexpected QOI header")
    if width * height != len(PIXELS):
        raise ValueError("Pixel count differs from the header")
    # QOI defines a fixed end marker. There is no checksum to recompute.
    if sample[-8:] != END_MARKER:
        raise ValueError("Incorrect QOI end marker")

    dimensions = subprocess.run(
        ["magick", "qoi:-", "-format", "%w %h", "info:"],
        input=sample, stdout=subprocess.PIPE, check=True, timeout=15,
    ).stdout
    pixel_bytes = subprocess.run(
        ["magick", "qoi:-", "-depth", "8", "rgba:-"],
        input=sample, stdout=subprocess.PIPE, check=True, timeout=15,
    ).stdout
    if dimensions.split() != [str(width).encode(), str(height).encode()]:
        raise ValueError("ImageMagick decoded different dimensions")
    if pixel_bytes != b"".join(map(bytes, PIXELS)):
        raise ValueError("ImageMagick decoded different RGBA values")


if __name__ == "__main__":
    sample, fields = make_sample()
    verify(sample, fields)
    print(json.dumps({
        "file": "sample.qoi",
        "size": len(sample),
        "hex": sample.hex(" "),
        "fields": fields,
    }, indent=2))
