#!/usr/bin/env python3
"""Generate packages/anatomy/own/zstd.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "zstd",
        name="Zstandard",
        category="compression",
        exts=["zst"],
        mime="application/zstd",
        summary=(
            "Zstandard stores compressed data in frames. Each frame holds a header, one or more "
            "blocks (raw, run-length or compressed) and an optional 32-bit content checksum."
        ),
        sample_note=(
            "Two single-segment Zstandard frames made for this book: a 20-byte raw block and a "
            "23-byte compressed block. Opening a `.zst` file of your own shows its raw bytes; "
            "this sheet has no built-in parser for other Zstandard files."
        ),
        sample_label="Single raw block (7 text bytes)",
        sample_desc=(
            "A 20-byte single-segment Zstandard frame made for this book with one raw block "
            "(`wave A` and LF) and an XXH64 content checksum. Opening a `.zst` file of your own "
            "shows its raw bytes; this sheet has no built-in parser for other Zstandard files."
        ),
        sample_meta={
            "compressed": (
                "Compressed block (24 text bytes)",
                "A 23-byte single-segment Zstandard frame made for this book with one compressed "
                "block (four raw literals and one match sequence that decode to 24 bytes) and an "
                "XXH64 content checksum. Opening a `.zst` file of your own shows its raw bytes; "
                "this sheet has no built-in parser for other Zstandard files.",
            ),
        },
        spec_intro=[
            "Specification: RFC 8878, Zstandard Compression and the `application/zstd` Media Type. Checksums store the low 32 bits of seed-zero XXH64.",
        ],
        spec_mapped=[
            "4-byte little-endian magic (`0xFD2FB528`), frame header descriptor (`0x24`) and 1-byte content size.",
            "3-byte block header (last block, block type and stored size), followed by either a 7-byte raw payload or a 10-byte compressed block (raw literals and one match sequence decoding to 24 bytes).",
            "4-byte content checksum, the low 32 bits of seed-zero XXH64 (`0xCE449A8E` for the raw frame).",
        ],
        spec_limits=[
            "Multiple independent frames can be concatenated; skippable frames carry metadata skipped by length.",
            "Maximum block size is the smaller of window size and 128 KiB. Setting the single-segment flag omits the Window Descriptor and uses content size as the window size.",
            "The two samples map one raw block and one compressed block with raw literals and one match sequence; run-length blocks, Huffman-coded literals and dictionaries are not shown.",
            "This sheet maps its built-in generated samples only. Opening another Zstandard file shows raw bytes.",
        ],
        spec_links=[
            ("RFC 8878, Zstandard", "https://www.rfc-editor.org/rfc/rfc8878"),
        ],
        faq=[
            ("What identifies an ordinary frame?",
             "Its first four bytes are `28 B5 2F FD`, the little-endian encoding of `0xFD2FB528`."),
            ("How large is the frame header?",
             "It spans 2 to 14 bytes after the 4-byte magic. The descriptor byte says which optional fields are present and how wide they are."),
            ("Why does this frame have a one-byte content size?",
             "The content-size flag is 0 and the single-segment flag is 1. That combination encodes a single-byte content size directly."),
            ("How do I read the block header?",
             "Read three little-endian bytes: bit 0 marks the last block, bits 1–2 give the block type and bits 3–23 give the block size."),
            ("What does block size count?",
             "For raw or compressed blocks it counts the stored bytes that follow. For an RLE block it gives the repeat count of the single stored byte."),
            ("How is the checksum made?",
             "Hash the decoded content with seed-zero XXH64 and store the low 32 bits in little-endian order."),
        ],
        links=[
            ("RFC 8878, Zstandard", "https://www.rfc-editor.org/rfc/rfc8878"),
            ("xxHash specification", "https://raw.githubusercontent.com/Cyan4973/xxHash/dev/doc/xxhash_spec.md"),
        ],
        imhex_topic="Compression/ZSTD",
        posters=["zstd", "zstd-skip"],
        home=[],
    )
