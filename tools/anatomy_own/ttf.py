#!/usr/bin/env python3
"""Generate packages/anatomy/own/ttf.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "ttf",
        name="TrueType",
        category="fonts",
        exts=["ttf"],
        mime="font/ttf",
        summary=(
            "A TrueType-outline sfnt font stores a directory of named tables. The `glyf` table "
            "holds glyph outlines and `loca` gives the offset of each outline in glyph order."
        ),
        sample_note=(
            "An 896-byte TrueType font (CODEX Sample) made for this book with two unhinted "
            "contours: a rectangle for the missing glyph and a triangle for `U+0041`. Opening a "
            "`.ttf` file of your own shows its raw bytes; this sheet has no built-in parser for "
            "other TrueType files."
        ),
        sample_label="CODEX Sample (2 simple glyphs, 896 bytes)",
        spec_intro=[
            "Specification: Microsoft OpenType font file specification for the sfnt wrapper, plus the `glyf` and `loca` table specifications. RFC 8081 registers `font/ttf`.",
        ],
        spec_mapped=[
            "Offset table with sfnt version `0x00010000` and ten directory entries (tag, checksum, file offset and unpadded length).",
            "`head` table including `checkSumAdjustment`, dates (`2024-05-31 11:33:20 UTC`) and `indexToLocFormat`.",
            "Short-form `loca` offsets and two simple `glyf` contour records (missing-glyph rectangle and triangular `A`).",
            "Remaining required tables (`cmap`, `hhea`, `hmtx`, `maxp`, `name`, `OS/2`, `post`) mapped as complete regions.",
        ],
        spec_limits=[
            "A `glyf` record may describe simple contours or a composite built from other glyphs. Both outlines here are simple and have no hinting instructions.",
            "`head.indexToLocFormat` selects short or long `loca` entries; this sample uses the short form.",
            "The sheet maps the directory, `head`, `loca` and contour records in detail; other tables are shown as complete regions.",
            "This sheet maps its built-in generated sample only. Opening another TrueType file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft OpenType font file specification", "https://learn.microsoft.com/en-us/typography/opentype/spec/otff"),
            ("Microsoft glyf table", "https://learn.microsoft.com/en-us/typography/opentype/spec/glyf"),
            ("Microsoft loca table", "https://learn.microsoft.com/en-us/typography/opentype/spec/loca"),
        ],
        faq=[
            ("What identifies the directory here?",
             "The sfnt version is `0x00010000` for TrueType outlines in an OpenType font."),
            ("What does a directory entry hold?",
             "The table’s four-byte tag, checksum, file offset and unpadded byte length."),
            ("How do I find a glyph?",
             "Use its ID to read two consecutive entries in `loca`. Their difference gives its extent in `glyf`. Short offsets are stored divided by two."),
            ("How are simple outline points encoded?",
             "End-point indexes divide points into contours. Flags select on-curve status and how X and Y differences are encoded."),
            ("How is the font checksum adjusted?",
             "Zero `head.checkSumAdjustment`, sum the font as big-endian 32-bit words and subtract that sum from `0xB1B0AFBA`. Store the result in `head`."),
            ("Where did these outlines come from?",
             "Both outlines are drawn from simple rectangle and triangle coordinates made for this book without loading an existing font."),
        ],
        links=[
            ("Microsoft OpenType font file specification", "https://learn.microsoft.com/en-us/typography/opentype/spec/otff"),
            ("Microsoft glyf table", "https://learn.microsoft.com/en-us/typography/opentype/spec/glyf"),
            ("Microsoft loca table", "https://learn.microsoft.com/en-us/typography/opentype/spec/loca"),
            ("RFC 8081, font media types", "https://www.rfc-editor.org/rfc/rfc8081"),
        ],
        imhex_topic="Fonts/TTF",
        posters=["ttf-loca1", "ttf-loca2"],
        home=[],
    )
