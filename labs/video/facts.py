"""Read the sample tables in the six supplied QuickTime files."""
import hashlib
import struct


def boxes(data, start=0, end=None):
    """Every box between start and end as (name, first byte of its contents, end)."""
    end = len(data) if end is None else end
    while start + 8 <= end:
        size, name = struct.unpack(">I4s", data[start:start + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack(">Q", data[start + 8:start + 16])[0], 16
        elif size == 0:
            size = end - start
        if size < head:
            raise ValueError("broken box size")
        yield name.decode("latin-1"), start + head, start + size
        start += size


def find(data, start, end, path):
    """Every box reached by the path of names, as (first byte of its contents, end)."""
    for name, a, b in boxes(data, start, end):
        if name == path[0]:
            if len(path) == 1:
                yield a, b
            else:
                yield from find(data, a, b, path[1:])


def u32(data, at, n=1):
    return struct.unpack(f">{n}I", data[at:at + 4 * n])


def table(data, box, width):
    """stts (width 2), stss (width 1), stco (width 1), stsc (width 3): rows of numbers."""
    a = box[0]
    return [u32(data, a + 8 + 4 * width * i, width) for i in range(u32(data, a + 4)[0])]


def kind(data, trak):
    """'vide' or 'soun', from mdia/hdlr."""
    a = next(find(data, *trak, ["mdia", "hdlr"]))[0]
    return data[a + 8:a + 12].decode("latin-1")


def scale(data, box):
    """Ticks a second, from mvhd or mdhd (version 0)."""
    return u32(data, box[0] + 12)[0]


def sizes(data, box):
    """stsz: the size of every sample."""
    same, count = u32(data, box[0] + 4, 2)
    return [same] * count if same else list(u32(data, box[0] + 12, count))


def edits(data, box):
    """elst: (duration, media time, rate) for each entry; entry i starts at byte 8 + 12 * i. Media time is signed."""
    a = box[0]
    return [struct.unpack(">IiI", data[a + 8 + 12 * i:a + 20 + 12 * i]) for i in range(u32(data, a + 4)[0])]


def chunks(data, stco, stsc):
    """(where each chunk starts, how many samples it holds)."""
    rows = table(data, stsc, 3)
    for number, (offset,) in enumerate(table(data, stco, 1), 1):
        yield offset, [per for first, per, _ in rows if first <= number][-1]


def solve(data):
    # TODO: read the top-level boxes, then the video and sound tracks.
    # Keep one result dictionary per file. See the project for the measurements.
    raise NotImplementedError("Measure the two tracks")


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    for file in sys.argv[1:]:
        print(json.dumps(solve(Path(file).read_bytes())))
