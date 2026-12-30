"""Draw the two Wave B glyphs and check their sfnt tables."""

from io import BytesIO
import struct
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from research_model import Sample, bit, outside, require
from wave_b_checks import sample_file


FAMILY = "Wave B Fixture"
CFF_NAME = "WaveBFixture-Regular"
GLYPHS = {
    ".notdef": ((50, 0), (450, 0), (450, 500), (50, 500)),
    "A": ((50, 0), (450, 0), (250, 550)),
}
TABLE_DESCRIPTIONS = {
    "CFF ": "Compact Font Format glyph programs and related data.",
    "OS/2": "Metrics, character coverage and font classification.",
    "cmap": "Maps character codes to glyph IDs.",
    "glyf": "Stores quadratic outline records in glyph order.",
    "head": "Global font information and checksum adjustment.",
    "hhea": "Horizontal layout metrics.",
    "hmtx": "Per-glyph advance widths and left side bearings.",
    "loca": "Offsets into the glyf table, with one final end offset.",
    "maxp": "Glyph count and, for TrueType outlines, interpreter limits.",
    "name": "Font names in platform-specific string encodings.",
    "post": "PostScript metrics and optional glyph names.",
}


def draw(pen, points):
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()


def font_bytes(*, cff=False, wrapper=None):
    f = FontBuilder(1000, isTTF=not cff)
    f.setupGlyphOrder(list(GLYPHS))
    f.setupCharacterMap({65: "A"})
    if cff:
        charstrings = {}
        for name, points in GLYPHS.items():
            pen = T2CharStringPen(500, None)
            draw(pen, points)
            charstrings[name] = pen.getCharString()
        f.setupCFF(CFF_NAME, {"FullName": FAMILY, "FamilyName": FAMILY, "Weight": "Regular"},
                   charstrings, {})
    else:
        glyphs = {}
        for name, points in GLYPHS.items():
            pen = TTGlyphPen(None)
            draw(pen, points)
            glyphs[name] = pen.glyph()
        f.setupGlyf(glyphs)
    f.setupHorizontalMetrics({name: (500, 50) for name in GLYPHS})
    f.setupHorizontalHeader(ascent=800, descent=-200)
    f.setupNameTable({
        "familyName": FAMILY, "styleName": "Regular", "uniqueFontIdentifier": "WaveBFixture-1",
        "fullName": FAMILY, "psName": CFF_NAME, "version": "Version 1.000",
    })
    f.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200)
    f.setupPost()
    f.font["head"].created = f.font["head"].modified = 3_800_000_000
    f.font.recalcTimestamp = False
    f.font.flavor = wrapper
    if wrapper == "woff2":
        from fontTools.ttLib.woff2 import WOFF2FlavorData
        f.font.flavorData = WOFF2FlavorData(transformedTables=set())
    target = BytesIO()
    f.font.save(target)
    return target.getvalue()


def sum_words(data):
    data = bytes(data) + bytes((-len(data)) % 4)
    return sum(word for (word,) in struct.iter_unpack(">I", data)) & 0xFFFFFFFF


def table_checksum(tag, data):
    if tag == "head":
        data = data[:8] + bytes(4) + data[12:]
    return sum_words(data)


def sfnt_index(raw):
    flavor, count, search, selector, shift = struct.unpack_from(">4sHHHH", raw)
    power = 1 << (count.bit_length() - 1)
    require((search, selector, shift) == (16 * power, power.bit_length() - 1, 16 * (count - power)),
            "Wrong sfnt search fields")
    tables = {}
    for i in range(count):
        tag, check, offset, length = struct.unpack_from(">4sIII", raw, 12 + 16 * i)
        name = tag.decode()
        require(offset % 4 == 0 and offset >= 12 + 16 * count and offset + length <= len(raw),
                f"Bad sfnt extent for {name}")
        require(name not in tables, f"Duplicate sfnt table {name}")
        require(check == table_checksum(name, raw[offset:offset + length]), f"Bad checksum for {name}")
        tables[name] = (check, offset, length)
    require(list(tables) == sorted(tables) and sum_words(raw) == 0xB1B0AFBA,
            "Unsorted table directory or bad whole-font checksum")
    return flavor, tables


def add_slice(s, data, size, kind, name, val, desc):
    pos = len(s.data)
    s.add(kind, name, val, desc, data[pos:pos + size])


def add_head(s, raw, offset):
    layout = [
        (4, "hdr", "Format version", "Table version."),
        (4, "hdr", "Font revision", "Revision of the generated font."),
        (4, "chk", "Whole-font adjustment", "Makes the entire font sum to 0xB1B0AFBA."),
        (4, "sig", "head magic", "Required magic number."),
        (2, "hdr", "Font flags", "Properties of the outline and layout."),
        (2, "len", "Units per em", "Design units per em."),
        (8, "hdr", "Creation time", "Seconds since 1904-01-01."),
        (8, "hdr", "Modification time", "Seconds since 1904-01-01."),
        (2, "hdr", "Minimum X", "Left bound in design units."),
        (2, "hdr", "Minimum Y", "Bottom bound in design units."),
        (2, "hdr", "Maximum X", "Right bound in design units."),
        (2, "hdr", "Maximum Y", "Top bound in design units."),
        (2, "hdr", "Macintosh style", "Style selections."),
        (2, "len", "Lowest recommended PPEM", "Smallest recommended pixels per em."),
        (2, "hdr", "Font direction hint", "Deprecated direction hint."),
        (2, "hdr", "loca offset form", "Zero selects short offsets where loca is present."),
        (2, "hdr", "Glyph data format", "Zero is the current glyph data format."),
    ]
    require(len(s.data) == offset, "head starts at the wrong offset")
    for size, kind, name, desc in layout:
        pos = len(s.data)
        data = raw[pos:pos + size]
        value = int.from_bytes(data, "big", signed=name.startswith(("Minimum", "Maximum", "Font direction")))
        shown = f"0x{value:0{2 * size}X}" if name in {
            "Whole-font adjustment", "head magic", "Font flags", "Macintosh style"} else str(value)
        if name in {"Format version", "Font revision"}:
            shown = f"{value / 65536:g}"
        flags = None
        if name == "Font flags":
            flags = [
                bit(0, 1, "Baseline at zero", "Baseline is at y = 0."),
                bit(1, 1, "Left sidebearing at zero", "Left sidebearing point is at x = 0."),
                bit(2, 1, "Size-dependent instructions", "Instructions can depend on point size."),
                bit(3, 1, "Integer PPEM", "Request integer pixels per em."),
                bit(4, 1, "Metric-changing instructions", "Instructions may alter advance widths."),
                bit(11, 1, "Lossless modification", "A lossless modifying transform has been applied."),
            ]
        elif name == "Macintosh style":
            flags = [bit(i, 1, label, f"Indicates {label.lower()} style.") for i, label in enumerate(
                ("Bold", "Italic", "Underline", "Outline", "Shadow", "Condensed", "Extended"))]
        s.add(kind, name, shown, desc, data, bits=flags)


def add_cff(s, raw, offset, length):
    major, minor, header_size, width = raw[offset:offset + 4]
    require((major, minor, header_size) == (1, 0, 4), "Unexpected CFF 1 header")
    for name, value, desc in [
        ("CFF major version", major, "CFF major version number."),
        ("CFF minor version", minor, "CFF minor version number."),
        ("CFF header size", header_size, "Offset of the Name INDEX relative to CFF."),
        ("CFF offset size", width, "Offset width in bytes."),
    ]:
        add_slice(s, raw, 1, "hdr", name, str(value), desc)
    for label in ("Name INDEX", "Top DICT INDEX", "String INDEX", "Global Subr INDEX"):
        count = struct.unpack_from(">H", raw, len(s.data))[0]
        add_slice(s, raw, 2, "len", f"{label} count", str(count), "Number of objects in this INDEX.")
        if not count:
            continue
        size = raw[len(s.data)]
        add_slice(s, raw, 1, "len", f"{label} offset width", f"{size} bytes", "Width of INDEX offsets.")
        for i in range(count + 1):
            value = int.from_bytes(raw[len(s.data):len(s.data)+size], "big")
            add_slice(s, raw, size, "len", f"{label} offset {i}", str(value), "One-based position in the object data.")
        add_slice(s, raw, value - 1, "dat", f"{label} objects", f"{value - 1} bytes", "Object data addressed by the offsets.")
    rest = offset + length - len(s.data)
    add_slice(s, raw, rest, "dat", "Remaining CFF data", f"{rest} bytes",
              "Top DICT addresses these structures, including the CharStrings INDEX.")


def add_glyf(s, raw, offsets):
    start = len(s.data)
    for i, end_offset in enumerate(offsets[1:]):
        end = start + end_offset
        count = struct.unpack_from(">h", raw, len(s.data))[0]
        require(count == 1, "Unexpected outline contour count")
        add_slice(s, raw, 2, "len", f"Glyph {i} contours", "1 contour", "Positive count indicates a simple glyph.")
        for name in ("Minimum X", "Minimum Y", "Maximum X", "Maximum Y"):
            value = struct.unpack_from(">h", raw, len(s.data))[0]
            add_slice(s, raw, 2, "hdr", f"Glyph {i} {name}", str(value), "Glyph bound in design units.")
        last = struct.unpack_from(">H", raw, len(s.data))[0]
        add_slice(s, raw, 2, "len", f"Glyph {i} endpoint", f"Point {last}", "Last point index of the contour.")
        instructions = struct.unpack_from(">H", raw, len(s.data))[0]
        require(instructions == 0, "Unexpected glyph instructions")
        add_slice(s, raw, 2, "len", f"Glyph {i} instruction count", "0 bytes", "The outline has no hints.")
        flags = []
        while len(flags) <= last:
            pos = len(s.data)
            flag = raw[pos]
            s.add("hdr", f"Glyph {i} point {len(flags)} flags", f"0x{flag:02X}", "Controls the point and delta encodings.",
                  raw[pos:pos + 1], bits=[
                      bit(0, 1, "On curve", "Point is on the outline."),
                      bit(1, 1, "Short X", "The X delta takes one byte."),
                      bit(2, 1, "Short Y", "The Y delta takes one byte."),
                      bit(3, 1, "Repeat", "A repeat count follows this flag."),
                      bit(4, 1, "X sign or same", "Sign of short X, or same X when no short value is stored."),
                      bit(5, 1, "Y sign or same", "Sign of short Y, or same Y when no short value is stored."),
                      bit(6, 1, "Overlap simple", "Overlapping contours may be present."),
                      bit(7, 1, "Reserved", "Reserved bit."),
                  ])
            repeat = raw[len(s.data)] if flag & 8 else 0
            if flag & 8:
                add_slice(s, raw, 1, "len", f"Glyph {i} flag repeats", str(repeat), "Additional points with the same flag.")
            flags.extend([flag] * (repeat + 1))
        require(len(flags) == last + 1, "Flags overrun the outline")
        for axis, short, same in (("X", 2, 16), ("Y", 4, 32)):
            for j, flag in enumerate(flags):
                pos = len(s.data)
                if flag & short:
                    size = 1
                    delta = raw[pos] if flag & same else -raw[pos]
                elif flag & same:
                    continue
                else:
                    size = 2
                    delta = struct.unpack_from(">h", raw, pos)[0]
                add_slice(s, raw, size, "dat", f"Glyph {i} point {j} {axis} delta", str(delta),
                          "Difference from the previous point on this axis.")
        padding = end - len(s.data)
        require(padding >= 0 and not any(raw[len(s.data):end]), "Bad glyph record extent")
        if padding:
            add_slice(s, raw, padding, "gap", f"Glyph {i} padding", f"{padding} zero bytes", "Aligns the next glyph offset.")


def map_sfnt(filename, fmt, *, cff):
    raw = font_bytes(cff=cff)
    flavor, tables = sfnt_index(raw)
    require(flavor == (b"OTTO" if cff else b"\0\x01\0\0"), "Wrong sfnt outline flavor")
    s = Sample(filename, fmt)
    s.group("Offset table")
    values = struct.unpack_from(">HHHH", raw, 4)
    add_slice(s, raw, 4, "sig", "sfnt version", "OTTO" if cff else "0x00010000",
              "Identifies the outline flavor.")
    for i, (name, meaning) in enumerate([
        ("Table count", "Number of table directory records."),
        ("Search range", "Sixteen times the largest power of two no greater than the table count."),
        ("Entry selector", "Base-two logarithm of that power."),
        ("Range shift", "Directory byte length minus the search range."),
    ]):
        add_slice(s, raw, 2, "len", name, str(values[i]), meaning)
    s.group("Table directory")
    for tag, (checksum, offset, length) in tables.items():
        name = tag.rstrip()
        label = f"{name} followed by a space" if tag.endswith(" ") else name
        add_slice(s, raw, 4, "hdr", f"{name} tag", label, "Identifies the table.")
        add_slice(s, raw, 4, "chk", f"{name} checksum", f"0x{checksum:08X}", "Sum of padded big-endian words.")
        add_slice(s, raw, 4, "len", f"{name} offset", f"Byte {offset}", "Position from the file start.")
        add_slice(s, raw, 4, "len", f"{name} length", f"{length} bytes", "Table size excluding padding.")

    for tag, (_, offset, length) in sorted(tables.items(), key=lambda item: item[1][1]):
        name = tag.rstrip()
        gap = offset - len(s.data)
        require(gap >= 0 and not any(raw[len(s.data):offset]), f"Overlap or bad alignment before {tag}")
        if gap:
            add_slice(s, raw, gap, "gap", "Table alignment", f"{gap} zero bytes", "Aligns the next table.")
        s.group(f"{name} table")
        if tag == "head":
            require(length == 54, "Unexpected head table length")
            add_head(s, raw, offset)
        elif tag == "glyf":
            loca = tables["loca"][1]
            offsets = [word * 2 for word in struct.unpack_from(">3H", raw, loca)]
            require(offsets[0] == 0 and offsets[-1] == length, "Bad glyf endpoints")
            add_glyf(s, raw, offsets)
        elif tag == "CFF ":
            add_cff(s, raw, offset, length)
        elif tag == "loca":
            head_offset = tables["head"][1]
            loc_format = struct.unpack_from(">h", raw, head_offset + 50)[0]
            require(loc_format == 0 and length == 6, "Expected three short loca entries")
            offsets = struct.unpack_from(">3H", raw, offset)
            require(offsets[0] == 0 and offsets[2] * 2 == tables["glyf"][2], "Bad loca endpoints")
            for i, entry in enumerate(offsets):
                label = f"Glyph {i} offset" if i < 2 else "End of glyph data"
                add_slice(s, raw, 2, "len", label, f"Byte {2 * entry} in glyf",
                          "Short form stores half the byte offset.")
        else:
            add_slice(s, raw, length, "dat", f"{name} data", f"{length} bytes", TABLE_DESCRIPTIONS[tag])
    if len(s.data) < len(raw):
        n = len(raw) - len(s.data)
        require(not any(raw[len(s.data):]), "Bad final table padding")
        add_slice(s, raw, n, "gap", "Final table padding", f"{n} zero bytes", "Rounds the file to a whole word.")
    require(s.data == raw, "sfnt fields reconstruct different bytes")

    s.step("Offset table", "Read the outline flavour and the number of table records.")
    s.step("Table directory", "Find table offsets, lengths and checksums in the directory.")
    s.step("head table", "Find the whole-font checksum adjustment in head.")
    if cff:
        s.step("CFF table", "Find the original glyph programs in CFF.")
    else:
        s.step("loca table", "Read the short offsets to the two glyphs and the end offset.")
        s.step("glyf table", "Use those offsets to find the outline records.")
    return s


def check_outlines(s):
    font = TTFont(BytesIO(s.data))
    require(font["maxp"].numGlyphs == len(GLYPHS) and font.getBestCmap() == {65: "A"},
            "Wrong glyph count or character map")
    pen = RecordingPen()
    font.getGlyphSet()["A"].draw(pen)
    expected = [("moveTo", (GLYPHS["A"][0],)),
                *[("lineTo", (point,)) for point in GLYPHS["A"][1:]], ("closePath", ())]
    require(pen.value == expected and font["hmtx"]["A"] == (500, 50), "Wrong outline or metrics")
    print("PASS FontTools outline and metrics", file=sys.stderr)
    with sample_file(s) as path:
        result = outside(["ots-sanitize", str(path), str(path.with_name("sanitised.sfnt"))], b"")
        if result is not None:
            print("PASS OpenType Sanitizer", file=sys.stderr)
