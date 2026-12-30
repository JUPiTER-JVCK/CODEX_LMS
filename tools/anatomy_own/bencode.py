#!/usr/bin/env python3
"""Generate packages/anatomy/own/bencode.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "bencode",
        name="Bencode",
        category="data",
        exts=["bencode", "torrent"],
        mime="application/x-bittorrent",
        summary=(
            "Bencode (used in BitTorrent `.torrent` metainfo files) encodes byte strings, signed "
            "base-10 integers, lists and dictionaries using printable ASCII delimiters with no "
            "whitespace."
        ),
        sample_note=(
            "A 30-byte Bencode dictionary made for this book encoding "
            "`{\"a\": 42, \"l\": [1, 2], \"s\": \"CODEX\"}` with keys in sorted raw-byte order. "
            "Opening a `.bencode` or `.torrent` file of your own shows its raw bytes; this sheet "
            "has no built-in parser for other Bencode files."
        ),
        sample_label="BEP 3 dictionary with int, list and string (30 bytes)",
        spec_intro=[
            "Specification: BitTorrent Enhancement Proposal (BEP) 3, The BitTorrent Protocol Specification. Metainfo files use `.torrent` and `application/x-bittorrent`.",
        ],
        spec_mapped=[
            "Top-level dictionary delimiters `d` and `e` with raw-byte-sorted keys (`1:a`, `1:l`, `1:s`).",
            "Base-10 integer (`i42e`), list (`l`, `i1e`, `i2e`, `e`) and length-prefixed string (`5:` + `CODEX`).",
        ],
        spec_limits=[
            "Integers forbid leading zeros (`i03e`) and negative zero (`i-0e`). Only `i0e` is valid for zero.",
            "Dictionary keys must be byte strings sorted strictly as raw bytes.",
            "Bencode defines no checksum. In `.torrent` files, the SHA-1 `info_hash` covers the exact bencoded bytes of the `info` dictionary.",
            "This sheet maps its built-in generated sample only. Opening another Bencode file shows raw bytes.",
        ],
        spec_links=[
            ("BitTorrent BEP 3, The BitTorrent Protocol Specification", "https://www.bittorrent.org/beps/bep_0003.html"),
        ],
        faq=[
            ("What are the four Bencode types?",
             "Byte strings (`<len>:<bytes>`), integers (`i<decimal>e`), lists (`l<items>e`) and dictionaries (`d<key><val>…e`)."),
            ("Why must dictionary keys be sorted?",
             "So the same dictionary always encodes to one canonical byte sequence, keeping BitTorrent’s `info_hash` stable."),
            ("Are strings required to be UTF-8?",
             "Raw Bencode strings are arbitrary byte sequences (for example, `pieces` holds concatenated 20-byte SHA-1 hashes). Text fields in `.torrent` files use UTF-8."),
            ("Why is `i-0e` invalid?",
             "BEP 3 forbids negative zero and leading zeros so every integer has one canonical encoding."),
            ("Does Bencode support booleans or floats?",
             "No. Only integers, byte strings, lists and dictionaries exist in Bencode."),
        ],
        links=[
            ("BitTorrent BEP 3, The BitTorrent Protocol Specification", "https://www.bittorrent.org/beps/bep_0003.html"),
        ],
        imhex_topic="Data and serialization/BENCODE",
        posters=[],
        home=[],
    )
