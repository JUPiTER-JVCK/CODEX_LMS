"""Wrap a lossless 2 × 2 JPEG 2000 codestream in a JP2 file."""

import struct
import sys

from research_model import Sample, bit, outside, require


PIXELS = bytes((0, 64, 128, 255))
# The packet bytes from FFmpeg 7.1.5 with OpenJPEG 2.5.3:
# -f rawvideo -pix_fmt gray -s 2x2 -i pipe:0 -frames:v 1 -c:v libopenjpeg
# -numresolution 1 -irreversible 0 -format j2k -f image2pipe pipe:1
PACKET = bytes.fromhex("df 80 30 07 a3 75 1b 50 7f")
PRECISION_BITS = [
    bit(7, 1, "Signed", "Set for signed samples.", {0: "Unsigned", 1: "Signed"}),
    bit(0, 7, "Precision minus one", "Add one to get the number of bits per sample."),
]


def make_sample():
    s = Sample("sample.jp2", "jp2")

    def number(n, k, name, val, desc, value, bits=None):
        s.add(k, name, val, desc, value.to_bytes(n, "big"), bits=bits)

    def box(typ, size):
        number(4, "len", "Box length", f"{size} bytes", "Includes the box header.", size)
        label = "jP followed by two spaces" if typ == b"jP  " else typ.decode()
        s.add("hdr", "Box type", label, "Four-character box identifier.", typ)

    def marker(name, code, size=None):
        s.add("sig", f"{name} marker", f"0x{code:04X}", "JPEG 2000 codestream marker.", code.to_bytes(2, "big"))
        if size is not None:
            number(2, "len", "Marker segment length", f"{size} bytes",
                   "Includes this length field and excludes the marker code.", size)

    s.group("Signature box")
    box(b"jP  ", 12)
    s.add("sig", "Signature bytes", "0D 0A 87 0A", "Fixed signature payload.", bytes.fromhex("0d 0a 87 0a"))
    s.group("File Type box")
    box(b"ftyp", 20)
    s.add("hdr", "Brand", "jp2 followed by a space", "Identifies the JP2 file format.", b"jp2 ")
    number(4, "hdr", "Minor version", "0", "JP2 Minor Version field.", 0)
    s.add("hdr", "Compatibility", "jp2 followed by a space", "Declares JP2 reader compatibility.", b"jp2 ")

    s.group("JP2 Header superbox")
    box(b"jp2h", 8 + 22 + 15)
    s.group("Image Header box")
    box(b"ihdr", 22)
    number(4, "len", "Height", "2 px", "Height of the image.", 2)
    number(4, "len", "Width", "2 px", "Width of the image.", 2)
    number(2, "len", "Component count", "1 component", "One greyscale component.", 1)
    number(1, "hdr", "Bits per component", "8-bit unsigned", "Common precision and signedness.", 7, PRECISION_BITS)
    number(1, "hdr", "Compression type", "7 (JPEG 2000)", "Identifies the compression used.", 7)
    number(1, "hdr", "Unknown colour space", "0 (known)", "The colour space is known.", 0)
    number(1, "hdr", "IP rights flag", "0 (absent)", "No Intellectual Property box is declared.", 0)
    s.group("Colour Specification box")
    box(b"colr", 15)
    number(1, "hdr", "Colour specification method", "1 (enumerated)", "An enumerated colour space follows.", 1)
    number(1, "hdr", "Precedence", "0", "Reserved. Writers set this to zero and readers ignore it.", 0)
    number(1, "hdr", "Approximation", "0", "Writers set this to zero and readers ignore it.", 0)
    number(4, "hdr", "Enumerated colour space", "17 (greyscale)", "The component is greyscale.", 17)

    s.group("Contiguous Codestream box")
    box(b"jp2c", 8 + 2 + 43 + 14 + 6 + 12 + 2 + len(PACKET) + 2)
    marker("SOC", 0xFF4F)
    s.group("SIZ segment")
    marker("SIZ", 0xFF51, 41)
    number(2, "hdr", "Decoder capabilities", "0", "No special capabilities are signalled.", 0)
    for label, value in (
        ("Reference grid X size", 2), ("Reference grid Y size", 2),
        ("Image X origin", 0), ("Image Y origin", 0),
        ("Tile X size", 2), ("Tile Y size", 2),
        ("Tile X origin", 0), ("Tile Y origin", 0),
    ):
        number(4, "len", label, f"{value} grid units", "Measured on the codestream reference grid.", value)
    number(2, "len", "Codestream component count", "1 component", "One SIZ component record follows.", 1)
    number(1, "hdr", "Component precision", "8-bit unsigned", "Precision and signedness from SIZ.", 7, PRECISION_BITS)
    number(1, "len", "Horizontal sampling", "1 grid unit", "Horizontal separation between component samples.", 1)
    number(1, "len", "Vertical sampling", "1 grid unit", "Vertical separation between component samples.", 1)

    s.group("COD segment")
    marker("COD", 0xFF52, 12)
    number(1, "hdr", "Coding style", "0x00", "Uses default precincts and omits SOP and EPH markers.", 0, [
        bit(0, 1, "Precinct sizes", "Set when sizes are explicitly listed."),
        bit(1, 1, "SOP", "Allows start-of-packet markers."),
        bit(2, 1, "EPH", "Signals end-of-packet-header markers."),
        bit(3, 5, "Reserved", "Reserved coding-style bits."),
    ])
    number(1, "hdr", "Progression order", "LRCP", "Layer, resolution, component, position.", 0)
    number(2, "len", "Quality layers", "1 layer", "Number of quality layers.", 1)
    number(1, "hdr", "Multiple-component transform", "0 (off)", "No component transform.", 0)
    number(1, "len", "Decomposition levels", "0 levels", "One resolution level.", 0)
    number(1, "len", "Code-block width", "64 samples", "The stored exponent offset is 4.", 4)
    number(1, "len", "Code-block height", "64 samples", "The stored exponent offset is 4.", 4)
    number(1, "hdr", "Code-block style", "0x00", "All optional code-block modes are clear.", 0, [
        bit(0, 1, "Bypass", "Selective arithmetic coding bypass."),
        bit(1, 1, "Reset", "Reset context probabilities on coding pass boundaries."),
        bit(2, 1, "Termination", "Terminate each coding pass."),
        bit(3, 1, "Causal", "Vertically causal context."),
        bit(4, 1, "Predictable", "Predictable termination."),
        bit(5, 1, "Segmentation", "Segmentation symbols."),
        bit(6, 2, "Reserved", "Reserved style bits."),
    ])
    number(1, "hdr", "Wavelet transform", "1 (reversible 5/3)", "Selects the reversible transform.", 1)

    s.group("QCD segment")
    marker("QCD", 0xFF5C, 4)
    number(1, "hdr", "Quantisation style", "2 guard bits, no quantisation",
           "Describes the default quantisation parameters.", 0x40, [
               bit(5, 3, "Guard bits", "Number of guard bits."),
               bit(0, 5, "Quantisation style", "Selects the quantisation method.", {0: "None"}),
           ])
    number(1, "hdr", "Sub-band step size", "Exponent 8", "Single exponent for the only sub-band.", 0x40, [
        bit(3, 5, "Exponent", "Exponent for the sub-band."),
        bit(0, 3, "Reserved", "Unused bits for this quantisation style."),
    ])

    s.group("Tile-part and packet")
    marker("SOT", 0xFF90, 10)
    number(2, "hdr", "Tile index", "Tile 0", "Selects the sole tile.", 0)
    number(4, "len", "Tile-part length", f"{14 + len(PACKET)} bytes", "Counts from SOT to the end of the tile-part.", 14 + len(PACKET))
    number(1, "hdr", "Tile-part index", "Part 0", "First tile-part of this tile.", 0)
    number(1, "len", "Tile-part count", "1 part", "One part for this tile.", 1)
    marker("SOD", 0xFF93)
    s.add("dat", "Coded packet", f"{len(PACKET)} bytes",
          "Encoded packet header and body. This map treats them as one bit-stream region.", PACKET)
    s.group("End of codestream")
    marker("EOC", 0xFFD9)

    s.step("Signature box", "Recognise JP2 by its fixed signature box, then read the brand.", through="File Type box")
    s.step("JP2 Header superbox", "Read the nested image and colour boxes to find a two-by-two greyscale image.", through="Colour Specification box")
    s.step("Contiguous Codestream box", "Follow the SOC marker and compare SIZ dimensions with the image header. COD and QCD set the coding defaults.", through="QCD segment")
    s.step("Tile-part and packet", "The SOT length ends the tile-part after the coded packet. EOC then closes the codestream.", through="End of codestream")
    return s


def verify(s):
    b = s.data
    for start, end, typ in ((0, 12, b"jP  "), (12, 32, b"ftyp"), (32, 77, b"jp2h"),
                            (40, 62, b"ihdr"), (62, 77, b"colr"), (77, len(b), b"jp2c")):
        require(struct.unpack_from(">I4s", b, start) == (end - start, typ), f"Wrong box extent: {typ}")
    require(struct.unpack_from(">IIH", b, 48) == (2, 2, 1), "Wrong JP2 image dimensions")
    require(struct.unpack_from(">II", b, 93) == (2, 2), "SIZ dimensions differ from JP2")
    tile = b.index(b"\xff\x90", 85)
    eoc = tile + struct.unpack_from(">I", b, tile + 6)[0]
    require(b[eoc:] == b"\xff\xd9", "Wrong tile-part length or end marker")
    pixels = outside(["magick", "jp2:-", "-depth", "8", "gray:-"], b)
    if pixels is not None:
        require(pixels == PIXELS, "ImageMagick decoded different greyscale samples")
        print("PASS ImageMagick (JP2)", file=sys.stderr)
    pixels = outside(["ffmpeg", "-v", "error", "-f", "image2pipe", "-c:v", "jpeg2000", "-i", "pipe:0",
                      "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1"], b)
    if pixels is not None:
        require(pixels == PIXELS, "FFmpeg decoded different greyscale samples")
        print("PASS FFmpeg (JP2)", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
