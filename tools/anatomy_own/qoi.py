#!/usr/bin/env python3
"""Generate packages/anatomy/own/qoi.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "qoi",
        name="QOI",
        category="images",
        exts=["qoi"],
        mime="image/qoi",
        summary=(
            "The Quite OK Image format stores a lossless raster image. A 14-byte header gives "
            "the dimensions, channel count and colour space, then byte-aligned chunks describe "
            "pixels in row order, left to right and top to bottom."
        ),
        sample_note=(
            "A 36-byte, 4 × 2 RGBA image made for this book with one chunk of each type "
            "(RGBA, RGB, DIFF, LUMA, INDEX and RUN). Opening a QOI file of your own shows its "
            "raw bytes; this sheet has no built-in parser for other QOI files."
        ),
        sample_label="4 × 2 RGBA (all six chunk types)",
        spec_intro=[
            "Specification: Dominic Szablewski’s Quite OK Image Format, version 1.0 (5 January 2022). The IANA media type registry has no QOI entry; ImageMagick uses `image/qoi`.",
        ],
        spec_mapped=[
            "14-byte header: `qoif` magic, big-endian width and height, channels (3 or 4) and colour space (0 sRGB with linear alpha, 1 all linear).",
            "All six pixel chunks: `QOI_OP_RGBA` (0xFF), `QOI_OP_RGB` (0xFE), `QOI_OP_DIFF`, `QOI_OP_LUMA`, `QOI_OP_INDEX` and `QOI_OP_RUN`.",
            "8-byte fixed end marker (`00 00 00 00 00 00 00 01`).",
        ],
        spec_limits=[
            "A valid encoder never writes two consecutive INDEX chunks for the same slot; it uses RUN for repeats.",
            "RGB differences in DIFF and LUMA wrap modulo 256, and colour values use straight alpha.",
            "QOI 1.0 defines no checksum. Decode until width × height pixels are produced, then expect the end marker.",
            "This sheet maps its built-in generated sample only. Opening another QOI file shows raw bytes.",
        ],
        spec_links=[
            ("QOI specification 1.0 (Dominic Szablewski)", "https://qoiformat.org/qoi-specification.pdf"),
            ("QOI reference converter (qoiconv.c)", "https://raw.githubusercontent.com/phoboslab/qoi/master/qoiconv.c"),
        ],
        faq=[
            ("How do I recognise QOI?",
             "Look for ASCII `qoif` at byte 0. The next eight bytes hold the width and height, most significant byte first."),
            ("What do the last two header bytes tell me?",
             "Channels is 3 for RGB or 4 for RGBA. Colour space is 0 for sRGB with linear alpha or 1 for all channels linear. Both fields describe the image; the chunk rules stay the same."),
            ("What does a chunk depend on before the first pixel?",
             "The previous pixel starts at (0, 0, 0, 255). The 64-slot colour index starts with all four channels zero in every slot."),
            ("How does the colour index choose a slot?",
             "The slot is `(3r + 5g + 7b + 11a) mod 64`. Seeing a colour replaces the value at its slot. The first pixel in this sample lands at slot 22."),
            ("What is the difference between DIFF and LUMA?",
             "DIFF stores three separate changes, each from −2 to +1. LUMA stores the green change from −32 to +31, then the red and blue changes relative to green, each from −8 to +7. Both keep the previous alpha."),
            ("Why does a run stop at 62 pixels?",
             "The low six bits store the repeat count minus one. The codes for 63 and 64 share their full byte with the RGB (0xFE) and RGBA (0xFF) tags, which take precedence."),
            ("How do I tell where the pixel stream ends?",
             "Count decoded pixels until width × height is reached. The eight-byte end marker follows the last chunk."),
        ],
        links=[
            ("QOI specification 1.0 (Dominic Szablewski)", "https://qoiformat.org/qoi-specification.pdf"),
            ("QOI reference converter (qoiconv.c)", "https://raw.githubusercontent.com/phoboslab/qoi/master/qoiconv.c"),
            ("ImageMagick QOI coder and MIME declaration", "https://raw.githubusercontent.com/ImageMagick/ImageMagick/main/coders/qoi.c"),
            ("IANA media type registry (XML)", "https://www.iana.org/assignments/media-types/media-types.xml"),
        ],
        imhex_topic="Images/QOI",
        posters=["qoi"],
        home=[],
    )
