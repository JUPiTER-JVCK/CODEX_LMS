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
    """The finished facts.py. It uses nothing but the starter."""
    top = [name for name, _, _ in boxes(data)]
    out = {"moov_first": top.index("moov") < top.index("mdat")}
    moov = next(find(data, 0, len(data), ["moov"]))
    movie = scale(data, next(find(data, *moov, ["mvhd"])))
    for trak in find(data, *moov, ["trak"]):
        stbl = next(find(data, *trak, ["mdia", "minf", "stbl"]))
        box = lambda name: next(find(data, *stbl, [name]), None)
        ticks = scale(data, next(find(data, *trak, ["mdia", "mdhd"])))
        each, stts = sizes(data, box("stsz")), table(data, box("stts"), 2)
        where, i = [], 0
        for offset, per in chunks(data, box("stco"), box("stsc")):
            for _ in range(per):
                where.append((offset, each[i]))
                offset += each[i]
                i += 1
        bytes_ = b"".join(data[a:a + n] for a, n in where)
        elst = next(find(data, *trak, ["edts", "elst"]), None)
        delay = sum(d for d, media, _ in (edits(data, elst) if elst else []) if media == -1) / movie
        if kind(data, trak) == "vide":
            frames = sum(n for n, _ in stts)
            seconds = sum(n * d for n, d in stts) / ticks
            keys = [row[0] for row in table(data, box("stss"), 1)]
            out.update(frames=frames, fps=frames / seconds, durations=sorted({d / ticks for _, d in stts}), keys=len(keys),
                       to_last=frames - keys[-1] + 1, video_bytes=sum(each), sha=hashlib.sha256(bytes_).hexdigest())
        else:
            values = struct.unpack(f"<{len(bytes_) // 2}h", bytes_)
            first = next(i for i, v in enumerate(values) if abs(v) > 1000)
            out.update(delay=delay, beep=first / ticks + delay)
    return out


def repair(data, one_entry=False):
    """Project step 5: zero the empty edit's duration, or (one_entry) keep only the second entry."""
    fixed = bytearray(data)
    moov = next(find(data, 0, len(data), ["moov"]))
    for trak in find(data, *moov, ["trak"]):
        if kind(data, trak) != "soun":
            continue
        a = next(find(data, *trak, ["edts", "elst"]))[0]
        assert edits(data, (a, None))[0][1] == -1 and len(edits(data, (a, None))) == 2
        if one_entry:
            fixed[a + 4:a + 8] = struct.pack(">I", 1)
            fixed[a + 8:a + 20] = data[a + 20:a + 32]
        else:
            fixed[a + 8:a + 12] = bytes(4)
    return bytes(fixed)


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    for file in sys.argv[1:]:
        print(json.dumps(solve(Path(file).read_bytes())))
