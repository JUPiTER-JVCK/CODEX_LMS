"""Develop a raw photograph. Seven functions are marked TODO, in the order in which they are needed.

usage: python3 develop.py paper.dng       (Python 3, standard library only; writes developed.png)

It works from the first step on. At the first function that still returns None it stops and names it.
"""
import struct
import sys
import zlib

# linear sRGB to CIE XYZ, from CSS Color 4
SRGB_TO_XYZ = ((506752 / 1228815, 87881 / 245763, 12673 / 70218),
               (87098 / 409605, 175762 / 245763, 12673 / 175545),
               (7918 / 409605, 87881 / 737289, 1001167 / 1053270))

PLACES = {"white": (8, 8), "grey": (24, 8), "darker grey": (40, 8), "darkest": (56, 8),
          "red": (8, 24), "green": (24, 24), "blue": (40, 24), "yellow": (56, 24),
          "stripe 20, 40": (20, 40), "stripe 21, 40": (21, 40), "stripe 20, 41": (20, 41)}


# ---------------------------------------------------------------- finished: matrices, the filters, the sensor's numbers
def times(a, b):
    """Two 3 by 3 matrices, multiplied."""
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def inverse(m):
    """The matrix that undoes the 3 by 3 matrix m."""
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    rows = ((e * i - f * h, c * h - b * i, b * f - c * e),
            (f * g - d * i, a * i - c * g, c * d - a * f),
            (d * h - e * g, b * g - a * h, a * e - b * d))
    return [[v / det for v in row] for row in rows]


def filter_at(x, y):
    """The filter over the pixel in column x and row y: 0 is red, 1 green, 2 blue."""
    return ((0, 1), (1, 2))[y % 2][x % 2]


def read_mosaic(data, tags):
    """The rows of the mosaic, one number for each pixel: mosaic[y][x]."""
    width, height, at = tags[256][0], tags[257][0], tags[273][0]
    values = struct.unpack_from(f"<{width * height}H", data, at)
    return [list(values[y * width:(y + 1) * width]) for y in range(height)]


def chunk(name, body):
    """One PNG chunk: length, name, content, checksum."""
    return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))


# ---------------------------------------------------------------- yours
def read_tags(data):
    """TODO: return a dictionary {tag number: value} of the first directory. A value is a tuple of numbers, or bytes for text."""


def black_level(mosaic, black, white):
    """TODO: return the rows with black at 0 and white at 1. Nothing goes below 0."""


def balance(plane, neutral):
    """TODO: return the rows, each pixel divided by the neutral value of its own filter. Nothing goes above 1."""


def demosaic(plane):
    """TODO: return rows of (red, green, blue). The missing two are means of neighbours inside the picture."""


def to_srgb(image, color_matrix, neutral):
    """TODO: return rows of (red, green, blue) in linear sRGB."""


def curve(image):
    """TODO: return rows of (red, green, blue) as whole numbers from 0 to 255, through the sRGB curve."""


def write_png(path, image):
    """TODO: write the rows as an 8-bit RGB picture with an sRGB chunk, and return True."""


# ---------------------------------------------------------------- finished: run the steps and show what they do
def show(step, rows):
    """The grey and the red patch after one step. A mosaic gives three neighbouring pixels, one under each filter."""
    line = f"{step:12}"
    for name in ("grey", "red"):
        x, y = PLACES[name]
        value = rows[y][x]
        if not isinstance(value, (tuple, list)):
            value = rows[y][x], rows[y][x + 1], rows[y + 1][x + 1]
        line += f"  {name} " + " ".join(f"{v}" if isinstance(v, int) else f"{v:.3f}" for v in value)
    print(line)


def need(result, name):
    if result is None:
        sys.exit(f"next: write {name}()")
    return result


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 develop.py paper.dng")
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    print(len(data), "bytes")
    tags = need(read_tags(data), "read_tags")
    for number, value in tags.items():
        print(f"  {number:5}  {value}")
    black, white, neutral = tags[50714][0], tags[50717][0], tags[50728]
    color_matrix = [tags[50721][i:i + 3] for i in (0, 3, 6)]

    rows = read_mosaic(data, tags)
    show("raw", rows)
    rows = need(black_level(rows, black, white), "black_level")
    show("black level", rows)
    rows = need(balance(rows, neutral), "balance")
    show("balance", rows)
    rows = need(demosaic(rows), "demosaic")
    show("demosaic", rows)
    rows = need(to_srgb(rows, color_matrix, neutral), "to_srgb")
    show("matrix", rows)
    rows = need(curve(rows), "curve")
    show("curve", rows)
    for name, (x, y) in PLACES.items():
        print(f"  {name:13} {rows[y][x]}")
    need(write_png("developed.png", rows), "write_png")
    print("wrote developed.png")


if __name__ == "__main__":
    main()
