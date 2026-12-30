#!/usr/bin/env python3
"""Generate packages/anatomy/own/otf.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "otf",
        name="OpenType",
        category="fonts",
        exts=["otf"],
        mime="font/otf",
        summary=(
            "OpenType stores font information in an sfnt directory of named tables. The `OTTO` "
            "flavour carries Compact Font Format (CFF or CFF2) outlines."
        ),
        sample_note=(
            "A 900-byte OpenType CFF font (CODEX Sample) made for this book with a rectangular "
            "missing glyph and a triangular `A` in CFF version 1 charstrings. Opening an `.otf` "
            "file of your own shows its raw bytes; this sheet has no built-in parser for other "
            "OpenType files."
        ),
        sample_label="CODEX Sample (OTTO / CFF v1, 900 bytes)",
        spec_intro=[
            "Specification: Microsoft OpenType font file and CFF table specifications, plus Adobe Technical Note 5176 for CFF version 1. RFC 8081 registers `font/otf`.",
        ],
        spec_mapped=[
            "Offset table with sfnt signature `OTTO` and nine directory entries (tag, checksum, offset and length).",
            "`head` table including `checkSumAdjustment` and dates (`2024-05-31 11:33:20 UTC`).",
            "`CFF ` table header and first INDEX structures, with the trailing `CFF ` data (including CharStrings INDEX) kept together.",
        ],
        spec_limits=[
            "OpenType also supports TrueType outlines, which use the `0x00010000` flavour. This sample uses `OTTO` and the `CFF ` table.",
            "A CFF INDEX uses a count and one-based offsets into object data; a zero count omits the offset list.",
            "The map separates the CFF header and first INDEX structures; later data, including the CharStrings INDEX, stays together.",
            "This sheet maps its built-in generated sample only. Opening another OpenType file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft OpenType font file specification", "https://learn.microsoft.com/en-us/typography/opentype/spec/otff"),
            ("Microsoft CFF table", "https://learn.microsoft.com/en-us/typography/opentype/spec/cff"),
            ("Adobe Technical Note 5176 (CFF)", "https://adobe-type-tools.github.io/font-tech-notes/pdfs/5176.CFF.pdf"),
        ],
        faq=[
            ("What is the signature of this font?",
             "Its sfnt version bytes spell `OTTO`, indicating CFF outlines."),
            ("What does CFF contain?",
             "Compact data for names, dictionaries, subroutines and glyph descriptions called charstrings."),
            ("What does a CFF INDEX offset point to?",
             "A one-based position relative to the object data. The last offset gives the end of the objects."),
            ("Where is the Unicode mapping?",
             "In the sfnt `cmap` table. In this sample, `U+0041` maps to the triangular `A`."),
            ("Why does the CFF table tag end with a space?",
             "All sfnt table tags are four ASCII bytes, so `CFF` is padded with a trailing space (`43 46 46 20`)."),
        ],
        links=[
            ("Microsoft OpenType font file specification", "https://learn.microsoft.com/en-us/typography/opentype/spec/otff"),
            ("Microsoft CFF table", "https://learn.microsoft.com/en-us/typography/opentype/spec/cff"),
            ("Adobe Technical Note 5176 (CFF)", "https://adobe-type-tools.github.io/font-tech-notes/pdfs/5176.CFF.pdf"),
            ("RFC 8081, font media types", "https://www.rfc-editor.org/rfc/rfc8081"),
        ],
        imhex_topic=None,
        posters=[],
        home=[],
    )
