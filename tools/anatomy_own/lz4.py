#!/usr/bin/env python3
"""Generate packages/anatomy/own/lz4.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "lz4",
        name="LZ4",
        category="compression",
        exts=["lz4"],
        mime="application/x-lz4",
        summary=(
            "An LZ4 frame wraps zero or more data blocks. Each compressed block encodes sequences "
            "of literal bytes and back-reference copies from earlier decoded output."
        ),
        sample_note=(
            "A 44-byte modern LZ4 frame made for this book that decodes to `ABCDABCDABCDhello`. "
            "Opening an `.lz4` file of your own shows its raw bytes; this sheet has no built-in "
            "parser for other LZ4 files."
        ),
        sample_label="Single frame (17 decoded bytes)",
        spec_intro=[
            "Specification: LZ4 Frame Format and LZ4 Block Format. All three optional checksums use seed-zero XXH32.",
        ],
        spec_mapped=[
            "Frame header: little-endian magic `0x184D2204`, `FLG`, `BD`, 8-byte content size and XXH32 header checksum byte.",
            "Compressed block: 4-byte size/flag word, sequence tokens, literals, overlapping match offset and XXH32 block checksum.",
            "4-byte zero end mark and XXH32 content checksum.",
        ],
        spec_limits=[
            "The block size code selects a maximum uncompressed block size of 64 KiB, 256 KiB, 1 MiB or 4 MiB; block independence controls whether earlier blocks may be referenced.",
            "Match offsets are two-byte little-endian distances from 1 to 65,535 bytes, and the final sequence contains literals only.",
            "This map covers one modern frame with no dictionary. Legacy and skippable frames use different magic numbers.",
            "This sheet maps its built-in generated sample only. Opening another LZ4 file shows raw bytes.",
        ],
        spec_links=[
            ("LZ4 Frame Format", "https://raw.githubusercontent.com/lz4/lz4/dev/doc/lz4_Frame_format.md"),
            ("LZ4 Block Format", "https://raw.githubusercontent.com/lz4/lz4/dev/doc/lz4_Block_format.md"),
        ],
        faq=[
            ("What identifies the frame?",
             "The first four bytes are `04 22 4D 18`, the little-endian encoding of `0x184D2204`."),
            ("How does a block say it is stored without compression?",
             "The high bit of its 32-bit size word is set. The remaining 31 bits give the number of stored bytes."),
            ("What is a sequence token?",
             "Its high nibble gives the literal length code and its low nibble gives the match length code (with 4 added for a match). A nibble value of 15 signals extra length bytes."),
            ("What does an offset of four mean here?",
             "Start four bytes back from the next output position. Because copying may read bytes just written, an 8-byte match at offset 4 repeats `ABCD` twice."),
            ("What do the checksums cover?",
             "All three use seed-zero XXH32: the header stores bits 8–15 of the descriptor hash, the block checksum covers stored block bytes and the content checksum covers decoded output."),
            ("How does a frame end?",
             "A four-byte zero block size ends the block stream. The content checksum follows if `FLG` enables it."),
        ],
        links=[
            ("LZ4 Frame Format", "https://raw.githubusercontent.com/lz4/lz4/dev/doc/lz4_Frame_format.md"),
            ("LZ4 Block Format", "https://raw.githubusercontent.com/lz4/lz4/dev/doc/lz4_Block_format.md"),
            ("xxHash specification", "https://raw.githubusercontent.com/Cyan4973/xxHash/dev/doc/xxhash_spec.md"),
            ("Apache Tika media type definitions", "https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml"),
        ],
        imhex_topic="Compression/LZ4",
        posters=["lz4"],
        home=[],
    )
