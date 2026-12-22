"""poster.py: draws any PNG, GIF, WAV, ZIP or ELF file as a poster, field by field, in the manner of Ange Albertini's posters.

    python3 poster.py picture.png              writes picture.png.svg
    python3 poster.py --dark picture.png -     prints the SVG
"""
import html
import struct
import sys
import zlib

COLOURS = {  # kind of field: (on light paper, on dark paper)
    "magic": ("#c2362f", "#ff8a80"), "size": ("#8a5a00", "#f0c674"), "type": ("#5b3fb5", "#c3a6ff"), "value": ("#1a6c9a", "#7cc7f0"),
    "check": ("#1f7a4a", "#7ddba3"), "place": ("#a8285a", "#ff9ec4"), "text": ("#b04a14", "#ffb38a"), "data": ("#6b6b74", "#8d8d98"), "odd": ("#ffffff", "#141418")}


class Reader:
    """Walks through the bytes and writes down what it finds. Every parser below is only a list of calls to take()."""
    def __init__(self, data):
        self.data, self.at, self.groups = data, 0, []

    def group(self, title, note=""):
        self.groups.append({"title": title, "note": note, "start": self.at, "fields": []})

    def take(self, size, name, kind="value", say=None):
        """The next `size` bytes. `say` turns them into words; numbers are little-endian unless `say` is given."""
        raw = self.data[self.at:self.at + size]
        if len(raw) < size:
            kind, name = "odd", name + " (cut off)"
        meaning = say(raw) if callable(say) else say if say is not None else f"{int.from_bytes(raw, 'little'):,}" if size <= 8 else ""
        self.groups[-1]["fields"].append((self.at, raw, name, kind, meaning))
        self.at += len(raw)
        if len(raw) < size:
            raise EOFError
        return raw

    def number(self, size, name, kind="value", say=None, order="little"):
        value = int.from_bytes(self.data[self.at:self.at + size], order)
        self.take(size, name, kind, say(value) if callable(say) else say if say is not None else f"{value:,}")
        return value

    def peek(self, size):
        return self.data[self.at:self.at + size]


def ascii_of(raw):
    return "".join(chr(b) if 32 <= b < 127 else "·" for b in raw)


def png(f):
    f.group("Signature")
    f.take(8, "signature", "magic", "chosen so that damaged copies stand out")
    while f.peek(8):
        name = ascii_of(f.peek(8)[4:])
        f.group("Chunk " + name, {"IHDR": "the header", "IDAT": "the compressed picture", "IEND": "the end", "PLTE": "the palette", "tEXt": "a note"}.get(name, "optional" if name[:1].islower() else ""))
        start = f.at
        size = f.number(4, "length", "size", order="big")
        f.take(4, "type", "type", name)
        if name == "IHDR":
            f.number(4, "width", order="big")
            f.number(4, "height", order="big")
            f.number(1, "bits per channel")
            f.number(1, "colour", say=lambda v: {0: "grey", 2: "red, green, blue", 3: "palette", 4: "grey + opacity", 6: "RGB + opacity"}.get(v, "?"))
            f.take(3, "methods", say="deflate, filter 0, not interlaced" if f.peek(3) == b"\0\0\0" else None)
        elif size:
            f.take(size, "content", "data" if name != "tEXt" else "text", lambda b: ascii_of(b)[:60] if name == "tEXt" else "")
        good = zlib.crc32(f.data[start + 4:start + 8 + size])
        f.take(4, "CRC-32", "check", lambda b: "right" if int.from_bytes(b, "big") == good else f"WRONG, should be {good:08x}")
        if name == "IEND":
            return


def gif(f):
    f.group("Header")
    f.take(6, "signature", "magic", ascii_of)
    f.number(2, "width")
    f.number(2, "height")
    flags = f.number(1, "flags", say=lambda v: f"palette of {2 << (v & 7)} colours" if v & 128 else "no palette")
    f.number(1, "background colour")
    f.number(1, "aspect ratio", say=lambda v: "square" if v in (0, 49) else str(v))
    if flags & 128:
        f.take(3 * (2 << (flags & 7)), "palette", "data", "three bytes per colour")

    def blocks(name, kind="data"):
        while f.number(1, "block length", "size"):
            f.take(f.data[f.at - 1], name, kind, lambda b: ascii_of(b)[:60] if kind == "text" else "")
    while True:
        first = f.peek(1)
        if first == b";":
            f.group("End")
            f.take(1, "trailer", "magic", ";")
            return
        if first == b"!":
            label = f.peek(2)[1:]
            f.group("Extension", {b"\xf9": "how the next picture is shown", b"\xfe": "a comment", b"\xff": "an application's own data"}.get(label, ""))
            f.take(2, "introducer", "type", "! " + label.hex())
            blocks("text" if label == b"\xfe" else "content", "text" if label == b"\xfe" else "value")
        elif first == b",":
            f.group("Picture")
            f.take(1, "separator", "type", ",")
            for name in ("left", "top", "width", "height"):
                f.number(2, name)
            local = f.number(1, "flags", say=lambda v: "own palette" if v & 128 else "uses the common palette")
            if local & 128:
                f.take(3 * (2 << (local & 7)), "palette", "data", "")
            f.number(1, "code size")
            blocks("compressed pixels")
        else:
            return


def wav(f):
    f.group("RIFF", "a box for boxes")
    f.take(4, "signature", "magic", "RIFF")
    f.number(4, "size of the rest", "size")
    f.take(4, "kind", "type", ascii_of)
    while len(f.peek(8)) == 8:
        name = ascii_of(f.peek(4))
        f.group("Chunk " + name, {"fmt ": "how to read the sound", "data": "the sound"}.get(name, ""))
        f.take(4, "type", "type", name)
        size = f.number(4, "length", "size")
        if name == "fmt " and size >= 16:
            f.number(2, "method", say=lambda v: "plain numbers (PCM)" if v == 1 else str(v))
            f.number(2, "channels")
            f.number(4, "samples per second")
            f.number(4, "bytes per second")
            f.number(2, "bytes per sample, all channels")
            f.number(2, "bits per sample")
            if size > 16:
                f.take(size - 16, "more", "data", "")
        elif size:
            f.take(size, "samples" if name == "data" else "content", "data", "")
        if size % 2 and f.peek(1):
            f.take(1, "padding", "data", "to an even length")


def zipped(f):
    methods = {0: "stored", 8: "deflate", 93: "zstandard"}
    when = lambda v: f"{(v >> 25) + 1980}-{v >> 21 & 15:02}-{v >> 16 & 31:02} {v >> 11 & 31:02}:{v >> 5 & 63:02}"
    while True:
        kind = f.peek(4)
        if kind == b"PK\3\4":
            f.group("File", "local header and content")
            f.take(4, "signature", "magic", "PK 3 4")
            f.number(2, "version needed", say=lambda v: f"{v / 10}")
            f.number(2, "flags")
            f.number(2, "method", say=lambda v: methods.get(v, str(v)))
            f.number(4, "changed", say=when)
            f.take(4, "CRC-32", "check", "")
            packed = f.number(4, "size, packed", "size")
            f.number(4, "size", "size")
            name, extra = f.number(2, "length of name", "size"), f.number(2, "length of extra", "size")
            f.take(name, "name", "text", lambda b: b.decode("utf-8", "replace"))
            if extra:
                f.take(extra, "extra", "data", "")
            if packed:
                f.take(packed, "content", "data", "")
        elif kind == b"PK\1\2":
            f.group("Directory entry", "the same again, and where to find it")
            f.take(4, "signature", "magic", "PK 1 2")
            f.take(4, "versions", say="")
            f.number(2, "flags")
            f.number(2, "method", say=lambda v: methods.get(v, str(v)))
            f.number(4, "changed", say=when)
            f.take(4, "CRC-32", "check", "")
            f.number(4, "size, packed", "size")
            f.number(4, "size", "size")
            lengths = [f.number(2, f"length of {what}", "size") for what in ("name", "extra", "comment")]
            f.take(8, "disk, attributes", say="")
            f.number(4, "starts at", "place", say=lambda v: f"byte {v:,}")
            for n, what in zip(lengths, ("name", "extra", "comment")):
                if n:
                    f.take(n, what, "data" if what == "extra" else "text", lambda b, w=what: "" if w == "extra" else b.decode("utf-8", "replace"))
        elif kind == b"PK\5\6":
            f.group("End record", "readers look for this first, from the back")
            f.take(4, "signature", "magic", "PK 5 6")
            f.take(4, "disks", say="")
            f.number(2, "entries on this disk")
            f.number(2, "entries")
            f.number(4, "size of directory", "size")
            f.number(4, "directory starts at", "place", say=lambda v: f"byte {v:,}")
            n = f.number(2, "length of comment", "size")
            if n:
                f.take(n, "comment", "text", ascii_of)
            return
        else:
            return


def elf(f):
    f.group("Identification")
    f.take(4, "signature", "magic", "7f ELF")
    f.number(1, "class", say=lambda v: {1: "32 bits", 2: "64 bits"}.get(v, "?"))
    f.number(1, "byte order", say=lambda v: {1: "little-endian", 2: "big-endian"}.get(v, "?"))
    f.number(1, "version")
    f.take(9, "system, padding", say="")
    if f.data[4:6] != b"\2\1":
        return
    f.group("Header")
    f.number(2, "kind", say=lambda v: {1: "object file", 2: "program", 3: "program or library, movable"}.get(v, str(v)))
    f.number(2, "machine", say=lambda v: {62: "x86-64", 183: "ARM 64", 243: "RISC-V"}.get(v, str(v)))
    f.number(4, "version")
    f.number(8, "entry point", "place", say=hex)
    segments = f.number(8, "segments start at", "place")
    f.number(8, "sections start at", "place")
    f.number(4, "flags")
    for name in ("size of this header", "size of a segment entry"):
        f.number(2, name, "size")
    count = f.number(2, "segments")
    f.number(2, "size of a section entry", "size")
    f.number(2, "sections")
    f.number(2, "section with the names")
    if segments != f.at:
        return
    for _ in range(count):
        kind = int.from_bytes(f.peek(4), "little")
        f.group("Segment", {1: "is loaded into memory", 2: "for dynamic linking", 3: "which program loads this one", 4: "notes", 6: "this very table"}.get(kind, ""))
        f.number(4, "kind", "type", say=lambda v: {1: "LOAD", 2: "DYNAMIC", 3: "INTERP", 4: "NOTE", 6: "PHDR"}.get(v, hex(v)))
        f.number(4, "rights", say=lambda v: "".join(c if v & b else "-" for c, b in (("r", 4), ("w", 2), ("x", 1))))
        f.number(8, "starts at", "place", say=lambda v: f"byte {v:,}")
        f.number(8, "address", "place", say=hex)
        f.take(8, "physical address", say="")
        f.number(8, "size in the file", "size")
        f.number(8, "size in memory", "size")
        f.number(8, "alignment", say=hex)


KINDS = [(b"\x89PNG\r\n\x1a\n", "PNG", "picture", png), (b"GIF8", "GIF", "picture", gif), (b"RIFF", "WAV", "sound", wav), (b"PK\3\4", "ZIP", "archive", zipped), (b"\x7fELF", "ELF", "program", elf)]


def read(data):
    """(format, what it is, groups). What is left over at the end gets a group of its own: that is where things hide."""
    f = Reader(data)
    name, what, parse = next(((n, w, p) for magic, n, w, p in KINDS if data.startswith(magic)), ("?", "unknown", None))
    if parse:
        try:
            parse(f)
        except EOFError:
            pass
    if f.at < len(data):
        known = next((n for magic, n, _, _ in KINDS if data.startswith(magic, f.at)), None)
        f.group("The rest" if name in ("ELF", "?") else "After the end", f"looks like {known}!" if known and name != "ELF" else "")
        f.take(len(data) - f.at, "not explained", "data" if name in ("ELF", "?") else "odd", "")
    return name, what, f.groups


def draw(data, filename="", dark=False):
    """The poster as SVG text. One line per field, eight bytes per line of hex, long content is shortened."""
    name, what, groups = read(data)
    ink, faint, paper, panel = ("#ececf1", "#9a9aa6", "#101014", "#1b1b21") if dark else ("#18181b", "#5c5c66", "#fdfcf8", "#f1efe8")
    tone = lambda kind: COLOURS[kind][dark]
    W, LINE, HEX, TEXT, NAME, SAY = 1000, 21, 110, 330, 440, 660
    esc, out, y = html.escape, [], 0

    def text(x, y, s, fill=ink, size=14, weight=400, mono=False, anchor="start"):
        family = "ui-monospace,Menlo,Consolas,monospace" if mono else "system-ui,sans-serif"
        out.append(f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-size="{size}" font-weight="{weight}" font-family="{family}" text-anchor="{anchor}" xml:space="preserve">{esc(s)}</text>')

    text(40, 78, name, ink, 64, 800)
    text(W - 40, 52, filename, ink, 18, 600, anchor="end")
    text(W - 40, 78, f"{what}, {len(data):,} bytes", faint, 16, anchor="end")
    y = 104
    # the whole file as a strip: every group gets a share, small ones at least a few pixels
    share = [max(6, (g["fields"][-1][0] + len(g["fields"][-1][1]) - g["start"]) / len(data) * 920) if g["fields"] else 0 for g in groups]
    x, squeeze = 40, 920 / (sum(share) or 1)
    for g, w in zip(groups, share):
        kind = max((f for f in g["fields"]), key=lambda f: len(f[1]), default=(0, b"", "", "data"))[3]
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{max(1, w * squeeze - 2):.1f}" height="26" rx="3" fill="{tone(kind if kind != "odd" else "magic")}"><title>{esc(g["title"])}</title></rect>')
        x += w * squeeze
    y += 58
    for g in groups:
        top = y
        text(40, y + 6, g["title"], ink, 17, 700)
        text(56 + 9.4 * len(g["title"]), y + 6, g["note"], faint, 14)
        y += 30
        for at, raw, title, kind, meaning in g["fields"]:
            rows = [(i, raw[i:i + 8]) for i in range(0, len(raw), 8)]
            shown = rows if len(rows) <= 4 else rows[:2] + [None] + rows[-1:]
            colour = tone(kind)
            for n, row in enumerate(shown):
                if row is None:
                    text(HEX + 4, y, f"⋮  {len(raw) - 24 + (-len(raw)) % 8:,} more bytes", faint, 13)
                else:
                    i, part = row
                    text(HEX - 14, y, f"{at + i:X}", faint, 12, mono=True, anchor="end")
                    out.append(f'<rect x="{HEX}" y="{y - 14}" width="{len(part) * 25 + 2}" height="18" rx="4" fill="{colour if kind != "odd" else tone("magic")}" fill-opacity="{0.9 if kind == "odd" else 0.16}"/>')
                    for c, byte in enumerate(part):
                        text(HEX + 5 + c * 25, y, f"{byte:02X}", colour, 13, 600, True)
                    text(TEXT, y, ascii_of(part), faint, 13, mono=True)
                if n == 0:
                    text(NAME, y, title, colour if kind not in ("data", "odd") else faint, 14, 600)
                    text(SAY, y, meaning if len(meaning) <= 42 else meaning[:41] + "…", tone("magic") if meaning.startswith("WRONG") else ink, 14)
                y += LINE
            y += 3
        out.insert(0, f'<rect x="24" y="{top - 18}" width="{W - 48}" height="{y - top + 6}" rx="10" fill="{panel}"/>')
        y += 22
    text(40, y + 6, "Drawn by poster.py. The idea and the style of these posters are by Ange Albertini, github.com/corkami/pics.", faint, 12)
    H = y + 30
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(name)} file {esc(filename)}, field by field">'
            f'<rect width="{W}" height="{H}" fill="{paper}"/>' + "".join(out) + "</svg>")


def main(args):
    dark = "--dark" in args
    args = [a for a in args if a != "--dark"]
    if not args:
        sys.exit(__doc__)
    with open(args[0], "rb") as f:
        svg = draw(f.read(), args[0].rsplit("/", 1)[-1], dark)
    if args[1:] == ["-"]:
        print(svg)
    else:
        with open(args[0] + ".svg", "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", args[0] + ".svg")


if __name__ == "__main__":
    main(sys.argv[1:])
