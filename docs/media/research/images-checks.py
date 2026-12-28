#!/usr/bin/env python3
"""Check every number written in images.md. Standard library only.

dng() makes the supplied raw file of the project: labs/images/make_raw.py copies it. Developer is the reference solution.
Run:  python3.12 docs/media/research/images-checks.py
      python3.12 docs/media/research/images-checks.py --write-dng FILE     (also writes the raw file)
"""
import contextlib
import hashlib
import io
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
BRIEF = HERE.with_name("images.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def same(got, want, what):
    if got != want:
        raise AssertionError(f"{what}: got {got!r}, expected {want!r}")


# ------------------------------------------------------------------------------------------------ the made-up camera
W, H, BLACK, WHITE = 64, 48, 64, 1023
NEUTRAL = (0.5, 1.0, 0.625)
CAMERA = ((0.80, 0.15, 0.05), (0.10, 0.80, 0.10), (0.05, 0.20, 0.75))     # camera from linear sRGB, before balance
XYZ_TO_SRGB = ((12831 / 3959, -329 / 214, -1974 / 3959),                  # CSS Color 4
               (-851781 / 878810, 1648619 / 878810, 36519 / 878810),
               (705 / 12673, -2585 / 12673, 705 / 667))
SRGB_TO_XYZ = ((506752 / 1228815, 87881 / 245763, 12673 / 70218),
               (87098 / 409605, 175762 / 245763, 12673 / 175545),
               (7918 / 409605, 87881 / 737289, 1001167 / 1053270))
P3_TO_XYZ = ((608311 / 1250200, 189793 / 714400, 198249 / 1000160),
             (35783 / 156275, 247089 / 357200, 198249 / 2500400),
             (0, 32229 / 714400, 5220557 / 5000800))
PATCHES = [[(0.90,) * 3, (0.18,) * 3, (0.05,) * 3, (0.02,) * 3],
           [(0.45, 0.03, 0.02), (0.05, 0.35, 0.06), (0.02, 0.05, 0.40), (0.75, 0.55, 0.03)]]


def times(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def apply(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


def inverse(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    rows = ((e * i - f * h, c * h - b * i, b * f - c * e), (f * g - d * i, a * i - c * g, c * d - a * f),
            (d * h - e * g, b * g - a * h, a * e - b * d))
    return tuple(tuple(x / det for x in row) for row in rows)


A = tuple(tuple(NEUTRAL[i] * CAMERA[i][j] for j in range(3)) for i in range(3))
COLOR_MATRIX = times(A, XYZ_TO_SRGB)     # DNG ColorMatrix1: XYZ to camera, illuminant D65


def scene(x, y):
    if y < 32:
        return PATCHES[y // 16][x // 16]
    return (0.90,) * 3 if x % 2 == 0 else (0.0,) * 3


def colour(x, y):
    return ((0, 1), (1, 2))[y % 2][x % 2]     # RGGB


def mosaic():
    return [[BLACK + round(apply(A, scene(x, y))[colour(x, y)] * (WHITE - BLACK)) for x in range(W)] for y in range(H)]


def dng():
    raw = b"".join(struct.pack("<%dH" % W, *row) for row in mosaic())

    def u16(*v):
        return struct.pack("<%dH" % len(v), *v)

    def u32(*v):
        return struct.pack("<%dI" % len(v), *v)

    def text(s):
        return s.encode() + b"\0"

    def rational(values, signed=False, den=10000):
        return b"".join(struct.pack("<ii" if signed else "<II", round(v * den), den) for v in values)

    tags = [(254, 4, 1, u32(0)), (256, 4, 1, u32(W)), (257, 4, 1, u32(H)), (258, 3, 1, u16(16)), (259, 3, 1, u16(1)),
            (262, 3, 1, u16(32803)), (271, 2, None, text("CODEX_LMS")), (272, 2, None, text("Paper Camera")),
            (273, 4, 1, None), (274, 3, 1, u16(1)), (277, 3, 1, u16(1)), (278, 4, 1, u32(H)), (279, 4, 1, u32(len(raw))),
            (284, 3, 1, u16(1)), (33421, 3, 2, u16(2, 2)), (33422, 1, 4, bytes([0, 1, 1, 2])),
            (50706, 1, 4, bytes([1, 4, 0, 0])), (50707, 1, 4, bytes([1, 1, 0, 0])),
            (50708, 2, None, text("CODEX_LMS Paper Camera")), (50714, 3, 1, u16(BLACK)), (50717, 3, 1, u16(WHITE)),
            (50721, 10, 9, rational([v for row in COLOR_MATRIX for v in row], signed=True)),
            (50728, 5, 3, rational(NEUTRAL)), (50778, 3, 1, u16(21))]
    extra_at = 8 + 2 + 12 * len(tags) + 4
    extra, entries = b"", []
    for tag, kind, count, data in tags:
        if data is None:
            entries.append((tag, kind, count, None))
            continue
        count = len(data) if count is None else count
        if len(data) <= 4:
            entries.append((tag, kind, count, data.ljust(4, b"\0")))
        else:
            entries.append((tag, kind, count, u32(extra_at + len(extra))))
            extra += data + (b"\0" if len(data) % 2 else b"")
    out = b"II*\0" + u32(8) + u16(len(tags))
    for tag, kind, count, value in entries:
        out += struct.pack("<HHI", tag, kind, count) + (u32(extra_at + len(extra)) if value is None else value)
    return out + u32(0) + extra + raw


def read_dng(data):
    """Tags of the first directory, and the mosaic."""
    assert data[:4] == b"II*\0"
    at = struct.unpack_from("<I", data, 4)[0]
    size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 10: 8}
    tags = {}
    for n in range(struct.unpack_from("<H", data, at)[0]):
        tag, kind, count = struct.unpack_from("<HHI", data, at + 2 + 12 * n)
        place = at + 2 + 12 * n + 8
        if size[kind] * count > 4:
            place = struct.unpack_from("<I", data, place)[0]
        raw = data[place:place + size[kind] * count]
        if kind in (5, 10):
            pairs = struct.unpack("<%d%s" % (2 * count, "I" if kind == 5 else "i"), raw)
            tags[tag] = tuple(pairs[i] / pairs[i + 1] for i in range(0, len(pairs), 2))
        else:
            tags[tag] = raw if kind == 2 else struct.unpack("<%d%s" % (count, {1: "B", 3: "H", 4: "I"}[kind]), raw)
    width, height = tags[256][0], tags[257][0]
    values = struct.unpack_from("<%dH" % (width * height), data, tags[273][0])
    return tags, [list(values[y * width:(y + 1) * width]) for y in range(height)]


# ------------------------------------------------------------------------------------------------ developing
def encode(v):
    v = min(1.0, max(0.0, v))
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def decode(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def code(v):
    return round(255 * encode(v))


def demosaic(plane, y, x, col=colour):
    """Bilinear: the edge neighbours of the wanted colour, or else the corner ones."""
    out = []
    for c in range(3):
        if col(x, y) == c:
            out.append(plane[y][x])
            continue
        for offsets in (((-1, 0), (1, 0), (0, -1), (0, 1)), ((-1, -1), (1, -1), (-1, 1), (1, 1))):
            found = [plane[y + dy][x + dx] for dx, dy in offsets
                     if 0 <= y + dy < len(plane) and 0 <= x + dx < len(plane[0]) and col(x + dx, y + dy) == c]
            if found:
                break
        out.append(sum(found) / len(found))
    return tuple(out)


class Developer:
    def __init__(self, data):
        self.tags, self.raw = read_dng(data)
        t = self.tags
        matrix = tuple(tuple(t[50721][3 * i:3 * i + 3]) for i in range(3))
        camera = times(matrix, SRGB_TO_XYZ)                       # camera from linear sRGB, from the stored tags
        neutral = t[50728]
        self.back = inverse(tuple(tuple(camera[i][j] / neutral[i] for j in range(3)) for i in range(3)))

    def pixel(self, x, y, black=True, balance=True, matrix=True, curve=True):
        t = self.tags
        low = t[50714][0] if black else 0
        high = t[50717][0]
        plane = [[max(0.0, (v - low) / (high - low)) for v in row] for row in self.raw]
        if balance:
            plane = [[min(1.0, v / t[50728][colour(i, j)]) for i, v in enumerate(row)] for j, row in enumerate(plane)]
        rgb = demosaic(plane, y, x)
        if matrix:
            rgb = apply(self.back, rgb)
        return tuple(code(v) if curve else round(255 * min(1.0, max(0.0, v))) for v in rgb)


def png(rows):
    """8-bit RGB PNG with an sRGB chunk."""
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    head = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 2, 0, 0, 0)
    body = zlib.compress(b"".join(b"\0" + bytes(v for px in row for v in px) for row in rows))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"sRGB", b"\0") + chunk(b"IDAT", body) + chunk(b"IEND", b"")


# ------------------------------------------------------------------------------------------------ checks
def check_project():
    data = dng()
    same(len(data), 6590, "raw file size")
    digest = hashlib.sha256(data).hexdigest()
    require(f"gives 6,590 bytes, SHA-256 `{digest}`")
    tags, raw = read_dng(data)
    same(raw, mosaic(), "mosaic read back")
    same((tags[262][0], tags[33421], tags[33422], tags[50714][0], tags[50717][0]),
         (32803, (2, 2), (0, 1, 1, 2), 64, 1023), "tags")
    require("neutral (0.5, 1, 0.625)")

    dev = Developer(data)
    centres = {"white": (8, 8), "grey": (24, 8), "red": (8, 24), "green": (24, 24), "blue": (40, 24), "yellow": (56, 24)}
    got = {name: dev.pixel(*at) for name, at in centres.items()}
    labels = {"white": "white", "grey": "grey", "red": "red", "green": "green", "blue": "blue", "yellow": "yellow"}
    for name, (x, y) in centres.items():
        require("%s (%d, %d) → (%d, %d, %d)" % ((labels[name], x, y) + got[name]))
    for name, at in (("darker grey", (40, 8)), ("darkest", (56, 8))):
        require("%s (%d, %d) → (%d, %d, %d)" % ((name,) + at + dev.pixel(*at)))

    grey, red = centres["grey"], centres["red"]
    require("Black level taken as 0 (divisor 1023): grey (%d, %d, %d)." % dev.pixel(*grey, black=False))
    require("No balance division: (%d, %d, %d)." % dev.pixel(*grey, balance=False))
    require("No curve, `round(255 × value)`: (%d, %d, %d)." % dev.pixel(*grey, curve=False))
    same(dev.pixel(*grey, matrix=False), got["grey"], "matrix leaves grey alone")
    require("red becomes (%d, %d, %d)." % dev.pixel(*red, matrix=False))

    stripes = [dev.pixel(*at) for at in ((20, 40), (21, 40), (20, 41))]
    require("(20, 40), (21, 40), (20, 41) read (%d, %d, %d), (%d, %d, %d), (%d, %d, %d)"
            % tuple(v for px in stripes for v in px))
    same((tuple(scene(21, 40)), stripes[1]), ((0, 0, 0), (255, 0, 0)), "black in the scene, red in the picture")
    inner = [dev.pixel(x, y) for x in range(1, W - 1) for y in range(33, H - 1)]
    require("about (%d, %d, %d)" % tuple(round(sum(px[i] for px in inner) / len(inner)) for i in range(3)))

    image = [[dev.pixel(x, y) for x in range(W)] for y in range(H)]
    out = png(image)
    same(out[:8], b"\x89PNG\r\n\x1a\n", "PNG signature")

    # the stage table for the grey card
    x, y = grey
    dn = (raw[y][x], raw[y][x + 1], raw[y + 1][x + 1])
    require("| raw | %d | %d | %d |" % dn)
    less = tuple(v - 64 for v in dn)
    require("| minus black 64 | %d | %d | %d |" % less)
    unit = tuple(v / 959 for v in less)
    require("| ÷ (1023 − 64) | %.3f | %.3f | %.3f |" % unit)
    balanced = tuple(v / n for v, n in zip(unit, NEUTRAL))
    require("| white balance | %.3f | %.3f | %.3f |" % balanced)
    require("| matrix | %.3f | %.3f | %.3f |" % apply(dev.back, balanced))
    require("| sRGB value | %d | %d | %d |" % got["grey"])
    same([code(v) for v in balanced], [117, 118, 118], "raw program")
    return data


def check_sensor():
    def read(light, exposure):
        return min(1023, 64 + round(800 * light * exposure))

    same([read(r, 4) for r in (0.50, 0.90)], [1023, 1023], "exposure 4 clips both")
    require("At exposure 4 the 0.50 and 0.90 patches both print 1023.")
    same(64 + round(800 * 0.15 * 8), 1024, "new patch")
    require("64 + 960 = 1024")
    same((math.sqrt(100), math.sqrt(10000), (10000 / 100) / (100 / 10)), (10, 100, 10), "shot noise")
    require("with a spread of √100 = 10")


def check_mosaic():
    def average(on):
        plane = [[255 if on(x, y) else 0 for x in range(12)] for y in range(12)]
        px = [demosaic(plane, y, x) for y in range(4, 8) for x in range(4, 8)]
        return tuple(sum(p[c] for p in px) / len(px) for c in range(3))

    same(average(lambda x, y: x % 2 == 0), (255, 127.5, 0), "vertical stripes")
    same(average(lambda x, y: x % 2 == 1), (0, 127.5, 255), "shifted stripes")
    same(average(lambda x, y: y % 2 == 0), (255, 127.5, 0), "horizontal stripes")
    require("red 255, blue 0 everywhere, green between, on average 127.5")
    require("azure blue (0, 127.5, 255)")
    plane = [[255 if x % 2 == 0 else 0 for x in range(8)] for _ in range(8)]
    same(demosaic(plane, 2, 2), (255, 127.5, 0), "exercise check")


def mix(a, b):
    return code((decode(a / 255) + decode(b / 255)) / 2)


def check_transfer():
    require("Value 128 is not half the light: it is %.1f %%. Half the light is stored as %d." % (100 * decode(128 / 255), code(0.5)))
    below = sum(decode(i / 255) < 0.01 for i in range(256))
    linear = sum(i / 255 < 0.01 for i in range(256))
    require(f"{below} of the 256 codes lie below 1 % light; stored linearly, 8 bits would have only {linear} there")
    same((mix(0, 255), mix(0, 0), mix(255, 255), mix(100, 200)), (188, 0, 255, 160), "mix")
    require("`mix(100, 200) == 160`")
    same((mix(200, 0), round(255 * decode(200 / 255) / 2)), (146, 74), "gamma lab")
    require("✓ 146.")
    pairs = ((0, 255), (32, 224))
    require("(0 and 255, or 32 and 224)")
    shown = {mix(a, b) for a, b in pairs} | {(a + b) // 2 for a, b in pairs}
    assert 146 not in shown, f"a lab setting shows the answer: {shown}"
    same((mix(32, 224), (32 + 224) // 2), (166, 128), "second pair")
    require("`%.4f R + %.4f G + %.4f B`" % SRGB_TO_XYZ[1])
    same(round(100 * decode(128 / 255)), 22, "checkpoint 3")


def xy(xyz):
    return (xyz[0] / sum(xyz), xyz[1] / sum(xyz))


def check_gamut():
    table = {"sRGB (same as BT.709)": (SRGB_TO_XYZ, ((0.640, 0.330), (0.300, 0.600), (0.150, 0.060))),
             "Display P3": (P3_TO_XYZ, ((0.680, 0.320), (0.265, 0.690), (0.150, 0.060)))}
    for name, (matrix, primaries) in table.items():
        for i, want in enumerate(primaries):
            got = xy(apply(matrix, tuple(int(i == j) for j in range(3))))
            same(tuple(round(v, 3) for v in got), want, f"{name} primary {i}")
        same(tuple(round(v, 4) for v in xy(apply(matrix, (1, 1, 1)))), (0.3127, 0.3290), f"{name} white")
        row = " | ".join("%.3f, %.3f" % p for p in primaries)
        require(f"| {name} | {row} | D65 |")
    require("| BT.2020 | 0.708, 0.292 | 0.170, 0.797 | 0.131, 0.046 | D65 |")

    to_p3 = times(inverse(P3_TO_XYZ), SRGB_TO_XYZ)
    to_srgb = times(inverse(SRGB_TO_XYZ), P3_TO_XYZ)
    red = tuple(code(v) for v in apply(to_p3, (1, 0, 0)))
    require("sRGB pure red is `(%d, %d, %d)` in P3" % red)
    same(red, (234, 51, 35), "red in P3")
    require("`(%.3f, %.3f, %.3f)`" % apply(to_srgb, (1, 0, 0)))
    green = apply(to_srgb, (0, 1, 0))
    assert green[0] < 0 and green[1] > 1, "P3 green must be outside sRGB"
    blue = tuple(code(v) for v in apply(to_p3, (0, 0, 1)))
    same(blue, (0, 0, 245), "sRGB blue in P3")
    require("stored as (0, 0, 245)")

    def inside(rgb):
        return all(0 <= round(v, 3) <= 1 for v in rgb)

    p3_blue = apply(to_srgb, (0, 0, 1))
    require("is (0, 0, %.3f) in linear sRGB" % p3_blue[2])
    same(tuple(round(v, 3) for v in xy(apply(P3_TO_XYZ, (0, 0, 1)))),
         tuple(round(v, 3) for v in xy(apply(SRGB_TO_XYZ, (0, 0, 1)))), "same x, y for the two blues")
    same([inside(v) for v in (p3_blue, apply(to_srgb, (1, 0, 0)), green, apply(to_srgb, (1, 1, 1)))],
         [False, False, False, True], "P3 colours in sRGB")
    same([inside(apply(to_p3, v)) for v in ((1, 0, 0), (0, 0, 1), (1, 1, 1))], [True] * 3, "sRGB colours in P3")

    gains = [(G / R, G / B) for R, G, B in [(150 - 64, 237 - 64, 172 - 64), (200 - 64, 240 - 64, 130 - 64)]]
    require("# %g 1 %g" % tuple(round(v, 2) for v in gains[0]))
    require("✓ R %.2f, G 1, B %.2f." % gains[1])
    require("R %.1f, G 1, B %.2f" % (240 / 200, 240 / 130))
    require("R %.2f, G 1, B %.3f" % (136 / 176, 66 / 176))


def check_hdr():
    light = (0.004, 0.05, 0.6, 4, 40)
    exposures = (("1", 1), ("1/8", 1 / 8), ("1/64", 1 / 64))
    shots = [[round(min(1, e * t) * 1023) for e in light] for _, t in exposures]
    for (name, _), shot in zip(exposures, shots):
        require(f"| {name} | " + " | ".join(map(str, shot)) + " |")
    merged = [next(s[i] / 1023 / t for (_, t), s in zip(exposures, shots) if s[i] < 1023) for i in range(5)]
    assert all(abs(m - e) / e < 0.03 for m, e in zip(merged, light))
    require("1/%d of full" % round(1 / decode(1 / 255)))
    same(round(max(light) / min(light)), 10000, "range")
    same(code(merged[0] / max(merged)), 0, "linear scale loses the shadow")
    average = math.exp(sum(map(math.log, merged)) / 5)
    scaled = [0.18 / average * v for v in merged]
    out = [code(v / (1 + v)) for v in scaled]
    require("the five become %d, %d, %d, %d, %d." % tuple(out))
    same(len(set(out)), 5, "tone map keeps five apart")
    lamps = {t: [round(min(1, e / t) * 1023) for e in (80, 200)] for t in (64, 128, 256)}
    same((lamps[64], lamps[128][1], lamps[256]), ([1023, 1023], 1023, [320, 799]), "two lamps")
    require("they read 320 and 799")
    require("`[1023, 512, 64]`, `[1, 1/8, 1/64]` → `512/1023*8`")


def check_sizes():
    require("`<circle cx=\"4\" cy=\"4\" r=\"4\"/>` is %d bytes" % len('<circle cx="4" cy="4" r="4"/>'))
    require("%d bytes at 8 × 8 and %d at 16 × 16" % (8 * 8 * 3, 16 * 16 * 3))
    n = 4032 * 3024
    require("*{:,} and {:,}:".format(n * 12 // 8, n * 3))


def check_exercises():
    """The stated checks pass a correct solution and fail the wrong ones the review described."""
    stripes = [[255 if x % 2 == 0 else 0 for x in range(8)] for _ in range(8)]
    line = next(x for x in BRIEF.split("\n") if x.startswith("- `images-ex-demosaic`"))
    found = re.findall(r"\((\d), (\d)\) → \((\d+), ([0-9.]+), (\d+)\)", line)
    cases = [((int(y), int(x)), (int(r), float(g), int(b))) for y, x, r, g, b in found]
    same(len(cases), 4, "demosaic checks")
    same({colour(x, y) for (y, x), _ in cases}, {0, 1, 2}, "all three colours of site")
    same(sorted((y % 2, x % 2) for (y, x), _ in cases), [(0, 0), (0, 1), (1, 0), (1, 1)], "all four kinds of site")

    def every_site_red(m, y, x):
        edges = [m[y - 1][x], m[y + 1][x], m[y][x - 1], m[y][x + 1]]
        corners = [m[y - 1][x - 1], m[y - 1][x + 1], m[y + 1][x - 1], m[y + 1][x + 1]]
        return (m[y][x], sum(edges) / 4, sum(corners) / 4)

    for (y, x), want in cases:
        same(demosaic(stripes, y, x), want, f"correct solution at {(y, x)}")
    same(every_site_red(stripes, 2, 2), cases[0][1], "the wrong solution passes the old, single check")
    failed = [at for at, want in cases if every_site_red(stripes, *at) != want]
    assert failed, "the wrong demosaic solution still passes"

    def radiance(values, times, white=1023):
        clear = [(t, v) for v, t in zip(values, times) if v < white]
        if not clear:
            return None
        t, v = max(clear)
        return v / white / t

    def never_none(values, times, white=1023):
        clear = [(t, v) for v, t in zip(values, times) if v < white] or [min(zip(times, values))]
        t, v = max(clear)
        return v / white / t

    values, times = [1023, 512, 64], [1, 1 / 8, 1 / 64]
    same(radiance(values, times), 512 / 1023 * 8, "correct merge")
    require("`[1023, 1023, 1023]` → `None`")
    same(radiance([1023] * 3, times), None, "correct merge when all clip")
    same(never_none(values, times), radiance(values, times), "the wrong merge passes the first check")
    assert never_none([1023] * 3, times) is not None, "the wrong merge still passes"


def check_lead_changes():
    block = BRIEF.split("1. `data/placements.json`, merge in:")[1].split("```json\n")[1].split("```")[0]
    wanted = json.loads(block)
    now = json.loads((ROOT / "data/placements.json").read_text(encoding="utf-8"))
    same(set(wanted) <= set(now), True, "placements keys")
    assert "Representing data" in now["sections"], "section name"
    same(wanted["sections"]["Representing data"], ["formats", "codes", "sound", "images"], "reading order")
    same(wanted["move"]["images"], {"part": "algo", "file": "0334", "section": ""}, "move entry")
    locked = (ROOT / "tools/restructure.py").read_text(encoding="utf-8")
    assert "LOCKED = ('danger', 'warn', 'gotcha')" in locked, "locked kinds have changed"
    formats = (ROOT / "chapters/ch_found_formats.py").read_text(encoding="utf-8")
    assert "CALLOUT('tip', 'Before you share a file'" in formats, "the box is no longer a tip"
    assert "and `exiftool -all= photo.jpg` removes them." in formats, "tip sentence has changed"
    for chapter, heading in (("system", "ref-desktop"), ("files", "find")):
        body = (ROOT / f"data/base/{chapter}.json").read_text(encoding="utf-8")
        assert f'"id": "{heading}"' in body, f"{chapter}#{heading}"


def check_exiftool():
    """Optional: what the two stripping commands do. Skipped where ExifTool is not installed."""
    tool = shutil.which("exiftool")
    if not tool:
        return "ExifTool not installed, its check skipped"
    head = bytearray(132)                                   # a minimal ICC profile: header and no tags
    struct.pack_into(">I", head, 0, len(head))
    head[8:12], head[12:24], head[36:40] = b"\x04\x30\0\0", b"mntrRGB XYZ ", b"acsp"
    app2 = b"ICC_PROFILE\0\x01\x01" + bytes(head)
    jpeg = b"\xff\xd8\xff\xe2" + struct.pack(">H", len(app2) + 2) + app2 + b"\xff\xda\x00\x02\x00\xff\xd9"

    def run(*args):
        done = subprocess.run([tool, *args], capture_output=True, text=True, check=True)
        return done.stdout + done.stderr

    with tempfile.TemporaryDirectory() as folder:
        photo = Path(folder, "photo.jpg")
        photo.write_bytes(jpeg)
        run("-q", "-overwrite_original", "-Artist=someone", str(photo))
        plain, kept = Path(folder, "plain.jpg"), Path(folder, "kept.jpg")
        shutil.copy(photo, plain)
        shutil.copy(photo, kept)
        said = run("-overwrite_original", "-all=", str(plain))
        require("`ICC_Profile deleted. Image colors may be affected`")
        assert "ICC_Profile deleted. Image colors may be affected" in said, said
        run("-overwrite_original", "-all=", "--icc_profile:all", "-tagsfromfile", "@", "-colorspacetags", str(kept))
        same(b"ICC_PROFILE" in plain.read_bytes(), False, "-all= removes the profile")
        same((b"ICC_PROFILE" in kept.read_bytes(), b"someone" in kept.read_bytes()), (True, False), "safe form")
    return "ExifTool agrees"


def check_blocks():
    """Run the short programs printed in the drafts."""
    blocks = [b for b in re.findall(r"```\n(.*?)```", BRIEF, re.S) if "print(" in b]
    same(len(blocks), 6, "runnable drafts")
    outputs = []
    for b in blocks:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(b, {})
        outputs.append(out.getvalue().split("\n"))
    same(outputs[0][5], "0.5 4 1023", "sensor program")
    same(outputs[0][7], "0.9 4 1023", "sensor program")
    same(outputs[1][0], "0.216 0.503", "light program")
    same(outputs[2][0], "2.01 1 1.6", "white balance program")
    same(outputs[3][:2], ["red [234, 51, 35]", "green [117, 251, 76]"], "conversion program")
    same(outputs[4][1], "[117, 118, 118]", "raw program")
    same(len([line for line in outputs[5] if line]), 24, "circle rows")


def section_counts():
    """Words drafted, code lines and run blocks in section 4 of the brief, counted from the text itself."""
    body = BRIEF.split("## 4. Sections")[1].split("## 5. Labs")[0]
    found = []
    for part in re.split(r"^### ", body, flags=re.M)[1:]:
        code_blocks = re.findall(r"```\n(.*?)```", part, re.S)
        prose = re.sub(r"```\n.*?```", "", part, flags=re.S)
        prose = re.sub(r"^\*\*(Claims|Picture)[^\n]*$", "", prose, flags=re.M)
        words = len([w for w in "\n".join(prose.split("\n")[1:]).split() if w != "|" and not w.startswith("---")])
        lines = sum(bool(x.strip()) for b in code_blocks for x in b.splitlines())
        found.append((words, lines, sum("print(" in b for b in code_blocks)))
    return found[:9] + [tuple(map(sum, zip(*found[9:])))]


def check_time():
    counted = section_counts()
    rows = re.findall(r"^\| (?:Opening|`[a-z-]+`|Mistakes, real, terms) \| (\d+) \| (.*\(.*\)) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| ([0-9.]+) \|$",
                      BRIEF, re.M)
    same(len(rows), 10, "section rows")
    totals = [0, 0, 0, 0, 0.0]
    for (drafted, extra, words, lines, run, labs, stated), (w, c, r) in zip(rows, counted):
        same((int(drafted), int(lines), int(run)), (w, c, r), "counted from the drafts")
        same(int(drafted) + sum(map(int, re.findall(r"\((\d+)\)", extra))), int(words), "itemised words")
        m = int(words) / 200 + int(lines) / 6 + 0.5 * int(run) + 5 * int(labs)
        same(f"{m:.3f}", stated, f"row {words}/{lines}")
        for i, v in enumerate((int(words), int(lines), int(run), int(labs), m)):
            totals[i] += v
    require("| **Sections** | | | **{:,}** | **{}** | **{}** | **{}** | **{:.1f}** |".format(*totals))
    practice = 3 * 12 + 4 * 5 + 8
    total = totals[4] + practice
    same(practice, 64, "practice")
    require(f"Total {totals[4]:.1f} + 64 = {total:.1f}, shown as **125**")
    same(max(5, 5 * round(total / 5)), 125, "rounded")
    same(len(re.findall(r"^\*\*Python\*\*|^- `images-ex-(?:light|demosaic|merge)`", BRIEF, re.M)), 4, "Python list")
    same(len(re.findall(r"^- `images-ex-(?:clip|label|size|logo)`", BRIEF, re.M)), 4, "thinking list")
    same(len(re.findall(r"^\d\. .*✓", BRIEF, re.M)), 8, "questions")
    same(len(re.findall(r"^\| `lab-images-", BRIEF, re.M)), 7, "labs")


def check_repository():
    """New IDs are unused, and the sentences the lead is to add after are where the brief says."""
    sources = [p for d in ("chapters", "data/base", "data/blocks", "src") for p in (ROOT / d).rglob("*")
               if p.suffix in (".py", ".json", ".js") and p.name != "ch_images.py" and "images" not in p.stem]
    everything = "\n".join(p.read_text(encoding="utf-8") for p in sources)
    for ident in ("lab-images-", "images-ex-", "images-check", "images-project", "'imgsensor'", "W.imggamut"):
        assert ident not in everything, f"ID already used: {ident}"
    anchors = {"chapters/ch_found_formats.py": ("delivering this grid in the end.", "metadata, colour profiles and"),
               "chapters/ch_found_hdmi.py": ("maps a stored value to brightness.",),
               "data/base/css.json": ("in scripts and checks.",),
               "data/base/xml.json": ("stay sharp at any zoom.",),
               "chapters/ch_data_05_opencv.py": ("before a file appears on disk.",),
               "chapters/ch_hack_02_osint.py": ("ExifTool only reads those files.",)}
    for name, phrases in anchors.items():
        body = (ROOT / name).read_text(encoding="utf-8")
        for phrase in phrases:
            assert phrase in body, f"{name} no longer holds: {phrase}"


def check_libraw(data):
    """Optional: an independent reader. Skipped where rawpy is not installed."""
    try:
        import rawpy
    except ImportError:
        return "rawpy not installed, LibRaw check skipped"
    with rawpy.imread(io.BytesIO(data)) as r:
        same(r.raw_image.tolist(), mosaic(), "LibRaw mosaic")
        same((list(r.black_level_per_channel), r.white_level), ([64] * 4, 1023), "LibRaw levels")
        same([round(v, 3) for v in r.camera_whitebalance[:3]], [2.0, 1.0, 1.6], "LibRaw balance")
    with rawpy.imread(io.BytesIO(data)) as r:
        out = r.postprocess(use_camera_wb=True, no_auto_bright=True, output_bps=8, gamma=(2.4, 12.92),
                            adjust_maximum_thr=0.0)
    dev = Developer(data)
    for x, y in ((8, 8), (24, 8), (8, 24), (24, 24), (40, 24), (56, 24)):
        theirs = [int(v) for v in out[y][x]]
        assert all(abs(a - b) <= 2 for a, b in zip(theirs, dev.pixel(x, y))), ("LibRaw colour", (x, y), theirs)
    return "LibRaw agrees"


def main():
    words = len(BRIEF.split())
    assert words <= 6000, f"brief has {words} words"
    data = check_project()
    if len(sys.argv) == 3 and sys.argv[1] == "--write-dng":
        Path(sys.argv[2]).write_bytes(data)
    check_sensor()
    check_mosaic()
    check_transfer()
    check_gamut()
    check_hdr()
    check_sizes()
    check_exercises()
    check_lead_changes()
    check_blocks()
    check_time()
    check_repository()
    print(f"images-checks: all passed ({words} words; {check_libraw(data)}; {check_exiftool()})")


if __name__ == "__main__":
    main()
