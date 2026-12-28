"""Make paper.dng, the raw file of the project "Develop a raw photograph yourself".

usage: python3 make_raw.py [FILE]       (Python 3, standard library only; writes paper.dng if no name is given)

No camera was involved. The scene below is painted in numbers, and a made-up camera looks at it through its filters.
"""
import struct
import sys

WIDTH, HEIGHT = 64, 48
BLACK, WHITE = 64, 1023                         # what the sensor reads in the dark, and at the most
NEUTRAL = (0.5, 1.0, 0.625)                     # what this camera makes of a white card: red and blue come out too low

# linear sRGB to this camera's red, green and blue: every filter lets some of the other colours through
CAMERA = ((0.80, 0.15, 0.05),
          (0.10, 0.80, 0.10),
          (0.05, 0.20, 0.75))

# CIE XYZ to linear sRGB, from CSS Color 4
XYZ_TO_SRGB = ((12831 / 3959, -329 / 214, -1974 / 3959),
               (-851781 / 878810, 1648619 / 878810, 36519 / 878810),
               (705 / 12673, -2585 / 12673, 705 / 667))

# the scene as linear light: two rows of four patches, 16 by 16 pixels each
PATCHES = (((0.90,) * 3, (0.18,) * 3, (0.05,) * 3, (0.02,) * 3),
           ((0.45, 0.03, 0.02), (0.05, 0.35, 0.06), (0.02, 0.05, 0.40), (0.75, 0.55, 0.03)))


def scene(x, y):
    if y < 32:
        return PATCHES[y // 16][x // 16]
    return (0.90,) * 3 if x % 2 == 0 else (0.0,) * 3        # white and black stripes, one pixel wide


def filter_at(x, y):
    return ((0, 1), (1, 2))[y % 2][x % 2]                   # R G / G B, as 0 = red, 1 = green, 2 = blue


def times(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


SENSOR = [[NEUTRAL[i] * CAMERA[i][j] for j in range(3)] for i in range(3)]


def reading(x, y):
    """What one photosite counts: the light of its place, through its own filter only."""
    row = SENSOR[filter_at(x, y)]
    return BLACK + round(sum(m * v for m, v in zip(row, scene(x, y))) * (WHITE - BLACK))


def shorts(*values):
    return struct.pack("<%dH" % len(values), *values)


def longs(*values):
    return struct.pack("<%dI" % len(values), *values)


def fractions(values, code):
    return b"".join(struct.pack("<2" + code, round(v * 10000), 10000) for v in values)


def dng():
    raw = b"".join(shorts(*(reading(x, y) for x in range(WIDTH))) for y in range(HEIGHT))
    matrix = [v for row in times(SENSOR, XYZ_TO_SRGB) for v in row]         # XYZ to this camera
    # tag, type (1 bytes, 2 text, 3 two bytes, 4 four bytes, 5 and 10 fractions), how many, the value
    tags = [(254, 4, 1, longs(0)), (256, 4, 1, longs(WIDTH)), (257, 4, 1, longs(HEIGHT)), (258, 3, 1, shorts(16)),
            (259, 3, 1, shorts(1)), (262, 3, 1, shorts(32803)), (271, 2, 10, b"CODEX_LMS\0"), (272, 2, 13, b"Paper Camera\0"),
            (273, 4, 1, None), (274, 3, 1, shorts(1)), (277, 3, 1, shorts(1)), (278, 4, 1, longs(HEIGHT)),
            (279, 4, 1, longs(len(raw))), (284, 3, 1, shorts(1)), (33421, 3, 2, shorts(2, 2)), (33422, 1, 4, bytes([0, 1, 1, 2])),
            (50706, 1, 4, bytes([1, 4, 0, 0])), (50707, 1, 4, bytes([1, 1, 0, 0])), (50708, 2, 23, b"CODEX_LMS Paper Camera\0"),
            (50714, 3, 1, shorts(BLACK)), (50717, 3, 1, shorts(WHITE)), (50721, 10, 9, fractions(matrix, "i")),
            (50728, 5, 3, fractions(NEUTRAL, "I")), (50778, 3, 1, shorts(21))]
    # a value of more than four bytes stands behind the directory, and its entry holds the place
    behind, extra = 8 + 2 + 12 * len(tags) + 4, b""
    for i, (tag, kind, count, value) in enumerate(tags):
        if value is not None and len(value) > 4:
            tags[i] = (tag, kind, count, longs(behind + len(extra)))
            extra += value + b"\0" * (len(value) % 2)
    out = b"II*\0" + longs(8) + shorts(len(tags))
    for tag, kind, count, value in tags:
        out += struct.pack("<HHI", tag, kind, count) + (longs(behind + len(extra)) if value is None else value.ljust(4, b"\0"))
    return out + longs(0) + extra + raw


if __name__ == "__main__":
    with open(sys.argv[1] if len(sys.argv) > 1 else "paper.dng", "wb") as f:
        f.write(dng())
