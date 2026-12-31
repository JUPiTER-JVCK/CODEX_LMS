#!/usr/bin/env python3
"""Generate packages/anatomy/own/woff.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "woff",
        name="WOFF",
        category="fonts",
        exts=["woff"],
        mime="font/woff",
        summary=(
            "WOFF 1.0 packages an sfnt font for delivery on the web. Its directory lists each "
            "table, its stored and original lengths, and its sfnt checksum."
        ),
        sample_note=(
            "A 712-byte WOFF 1.0 wrapper made for this book around the CODEX Sample TrueType "
            "font, mixing stored and zlib-compressed tables. Opening a `.woff` file of your own "
            "shows its raw bytes; this sheet has no built-in parser for other WOFF files."
        ),
        sample_label="CODEX Sample wrapped in WOFF 1.0 (712 bytes)",
        spec_intro=[
            "Specification: W3C WOFF File Format 1.0 Recommendation, with zlib compression defined by RFC 1950 and media type `font/woff` registered by RFC 8081.",
        ],
        spec_mapped=[
            "44-byte header starting with `wOFF`, flavour (`0x00010000`), wrapper length, table count, total reconstructed sfnt size and WOFF file version.",
            "Table directory entries with tag, wrapper offset, compressed length, original length and original sfnt checksum.",
            "Stored and zlib-compressed table payloads padded to four-byte boundaries.",
        ],
        spec_limits=[
            "Each compressed table uses its own zlib stream. A table is stored uncompressed when compression would not save space.",
            "Optional extended metadata and private data can follow the font data; this sample has neither.",
            "The map follows the wrapper and table regions without decoding fields inside each uncompressed table.",
            "This sheet maps its built-in generated sample only. Opening another WOFF file shows raw bytes.",
        ],
        spec_links=[
            ("W3C WOFF 1.0 Recommendation", "https://www.w3.org/TR/WOFF/"),
            ("RFC 1950, zlib format", "https://www.rfc-editor.org/rfc/rfc1950"),
        ],
        faq=[
            ("What identifies a WOFF 1.0 file?",
             "The ASCII signature `wOFF` in the first four bytes."),
            ("How do I spot a compressed table?",
             "Its stored length is smaller than its original length. When those lengths are equal, the table bytes are stored directly."),
            ("How is the original table checked?",
             "The directory records the sfnt checksum of the decoded table. For `head`, the calculation treats `checkSumAdjustment` as zero."),
            ("Does a compressed table have a second integrity check?",
             "Yes. Its zlib stream ends with an Adler-32 checksum of the uncompressed table bytes."),
            ("Why do table offsets differ from the original font?",
             "They point into the WOFF wrapper, where the directory layout and compressed sizes differ from the reconstructed sfnt file."),
            ("What does total sfnt size count?",
             "The reconstructed font’s offset table, directory and four-byte-padded tables."),
        ],
        links=[
            ("W3C WOFF 1.0 Recommendation", "https://www.w3.org/TR/WOFF/"),
            ("RFC 8081, font media types", "https://www.rfc-editor.org/rfc/rfc8081"),
            ("RFC 1950, zlib format", "https://www.rfc-editor.org/rfc/rfc1950"),
        ],
        imhex_topic=None,
        posters=["woff"],
        home=[],
    )
