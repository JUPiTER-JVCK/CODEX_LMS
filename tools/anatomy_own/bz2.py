#!/usr/bin/env python3
"""Generate packages/anatomy/own/bz2.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "bz2",
        name="BZIP2",
        category="compression",
        exts=["bz2"],
        mime="application/x-bzip2",
        summary=(
            "A bzip2 stream stores compressed blocks using the Burrows–Wheeler transform followed "
            "by Huffman coding. Each block and the full stream carry a CRC-32 checksum."
        ),
        sample_note=(
            "A 50-byte single-block bzip2 stream made for this book encoding seven text bytes. "
            "Opening a `.bz2` file of your own shows its raw bytes; this sheet has no built-in "
            "parser for other bzip2 files."
        ),
        sample_label="Single block (7 text bytes)",
        spec_intro=[
            "bzip2 has no standalone standards-body specification; the reference encoder, CRC tables and manual define the byte and bit layout.",
        ],
        spec_mapped=[
            "Stream signature (`BZh`) and ASCII block-size digit (`1` for 100,000-byte blocks).",
            "48-bit block marker (`0x314159265359`), block CRC-32, flags, BWT pointer, in-use bitmap and Huffman-coded block body.",
            "Bit-aligned end-of-stream marker (`0x177245385090`), combined stream CRC-32 and trailing zero padding.",
        ],
        spec_limits=[
            "The header digit sets a block size from 100,000 to 900,000 bytes in 100,000-byte steps; actual blocks may be smaller.",
            "The stream CRC starts at zero; for each block, rotate the accumulator left one bit and XOR the block CRC into it.",
            "Fields are packed at bit boundaries, so bytes 39, 45 and 49 are shared between adjacent fields. Huffman symbols are not expanded.",
            "This sheet maps its built-in generated sample only. Opening another bzip2 file shows raw bytes.",
        ],
        spec_links=[
            ("bzip2 reference encoder (compress.c)", "https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=compress.c;hb=HEAD"),
            ("bzip2 reference manual", "https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=manual.xml;hb=HEAD"),
        ],
        faq=[
            ("What starts this stream?",
             "`BZh` followed by an ASCII block-size digit from `1` to `9`. This sample begins with `BZh1`."),
            ("What separates the blocks?",
             "Each block starts with the 48-bit marker `0x314159265359`, and the stream ends with `0x177245385090`. Because fields are bit-packed, either marker can start inside a byte."),
            ("What is the block CRC calculated over?",
             "It checks the original decoded block bytes using an all-ones initial state and a complemented result."),
            ("What does the block pointer refer to?",
             "The 24-bit original pointer names the original row order inside the Burrows–Wheeler transform. The legacy randomisation bit precedes it."),
            ("What does the in-use bitmap describe?",
             "Its 16 group bits say which groups of 16 byte values appear in the block, followed by a 16-bit mask for each present group."),
            ("Why do the two CRCs match here?",
             "With only one block, the first rotate-left-and-XOR step combines zero with that block’s CRC."),
        ],
        links=[
            ("bzip2 reference encoder (compress.c)", "https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=compress.c;hb=HEAD"),
            ("bzip2 CRC definitions (bzlib_private.h)", "https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=bzlib_private.h;hb=HEAD"),
            ("bzip2 reference manual", "https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=manual.xml;hb=HEAD"),
            ("Apache Tika media type definitions", "https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml"),
        ],
        imhex_topic=None,
        posters=["bz2"],
        home=[],
    )
