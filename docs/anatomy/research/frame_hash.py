"""Seed-zero XXH32 and the short-input path of XXH64 for the frame fixtures."""

from research_model import require


def rotate(x, count, width):
    return ((x << count) | (x >> (width - count))) & ((1 << width) - 1)


def xxh32(data):
    p1, p2, p3, p4, p5 = 0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D, 0x27D4EB2F, 0x165667B1
    mask = 0xFFFFFFFF
    length = len(data)
    if length >= 16:
        lanes = [p1 + p2, p2, 0, -p1]
        for start in range(0, length - 15, 16):
            for i in range(4):
                pos = start + 4 * i
                word = int.from_bytes(data[pos:pos + 4], "little")
                lanes[i] = rotate((lanes[i] + word * p2) & mask, 13, 32) * p1 & mask
        h = sum(rotate(value, count, 32) for value, count in zip(lanes, (1, 7, 12, 18)))
        data = data[length & ~15:]
    else:
        h = p5
    h = (h + length) & mask
    while len(data) >= 4:
        h = (h + int.from_bytes(data[:4], "little") * p3) & mask
        h = (rotate(h, 17, 32) * p4) & mask
        data = data[4:]
    for byte in data:
        h = (h + byte * p5) & mask
        h = (rotate(h, 11, 32) * p1) & mask
    h = ((h ^ (h >> 15)) * p2) & mask
    h = ((h ^ (h >> 13)) * p3) & mask
    return h ^ (h >> 16)


def xxh64(data):
    require(len(data) < 32, "XXH64 fixture expects fewer than 32 bytes")
    p1, p2, p3, p4, p5 = (0x9E3779B185EBCA87, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9,
                           0x85EBCA77C2B2AE63, 0x27D4EB2F165667C5)
    mask = 0xFFFFFFFFFFFFFFFF
    h = (p5 + len(data)) & mask
    while len(data) >= 8:
        lane = (int.from_bytes(data[:8], "little") * p2) & mask
        h ^= (rotate(lane, 31, 64) * p1) & mask
        h = (rotate(h, 27, 64) * p1 + p4) & mask
        data = data[8:]
    if len(data) >= 4:
        h ^= (int.from_bytes(data[:4], "little") * p1) & mask
        h = (rotate(h, 23, 64) * p2 + p3) & mask
        data = data[4:]
    for byte in data:
        h ^= (byte * p5) & mask
        h = (rotate(h, 11, 64) * p1) & mask
    h = ((h ^ (h >> 33)) * p2) & mask
    h = ((h ^ (h >> 29)) * p3) & mask
    return h ^ (h >> 32)
