#!/usr/bin/env python3
"""Generate packages/anatomy/own/woff2.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "woff2",
        name="WOFF2",
        category="fonts",
        exts=["woff2"],
        mime="font/woff2",
        summary=(
            "WOFF2 packages an sfnt font as a compact variable-length directory and a single "
            "Brotli-compressed stream. Selected tables can be transformed before compression."
        ),
        sample_note=(
            "A 396-byte WOFF2 wrapper made for this book around the CODEX Sample TrueType font "
            "using null transforms and one Brotli stream. Opening a `.woff2` file of your own "
            "shows its raw bytes; this sheet has no built-in parser for other WOFF2 files."
        ),
        sample_label="CODEX Sample wrapped in WOFF2 (396 bytes)",
        spec_intro=[
            "Specification: W3C WOFF File Format 2.0 Recommendation, with media type `font/woff2` registered by RFC 8081.",
        ],
        spec_mapped=[
            "48-byte header starting with `wOF2`, flavour, file length, table count, total sfnt size, compressed stream size and WOFF file version.",
            "Compact table directory entries using a flags byte (known-tag index and transform version) and UIntBase128 original lengths.",
            "Single Brotli-compressed stream covering all table payloads through the end of the file.",
        ],
        spec_limits=[
            "WOFF2 can carry font collections and transformed tables; this sample contains a single font with null transforms.",
            "The WOFF2 directory has no per-table sfnt checksum fields. They are recomputed when reconstructing an sfnt font.",
            "The Brotli stream stays in one model field because compressed bytes cannot be sliced into independent table boundaries.",
            "This sheet maps its built-in generated sample only. Opening another WOFF2 file shows raw bytes.",
        ],
        spec_links=[
            ("W3C WOFF 2.0 Recommendation", "https://www.w3.org/TR/WOFF2/"),
        ],
        faq=[
            ("What identifies the envelope?",
             "The first four bytes spell `wOF2`."),
            ("How is a table tag encoded?",
             "The low six bits of the flags byte index a table of known tags. Index 63 indicates that an explicit four-byte tag follows."),
            ("What do the other flag bits describe?",
             "The high two bits give the transform version. The null transform is version 3 for `glyf` and `loca`, and version 0 for other tables."),
            ("How is a length written?",
             "UIntBase128 carries seven bits per byte, with the high bit set while more bytes follow, up to five bytes."),
            ("How are the tables recovered here?",
             "Decode the single Brotli stream and slice consecutive ranges using the original lengths in directory order."),
            ("Why is there no per-table checksum in the header?",
             "WOFF2 omits per-table sfnt checksums to save space; decoders calculate them when rebuilding the sfnt font."),
        ],
        links=[
            ("W3C WOFF 2.0 Recommendation", "https://www.w3.org/TR/WOFF2/"),
            ("RFC 8081, font media types", "https://www.rfc-editor.org/rfc/rfc8081"),
        ],
        imhex_topic=None,
        posters=["woff2"],
        home=[],
    )
