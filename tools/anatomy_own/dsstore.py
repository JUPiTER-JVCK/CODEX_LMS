#!/usr/bin/env python3
"""Generate packages/anatomy/own/dsstore.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "dsstore",
        name=".DS_Store",
        category="disks",
        exts=["DS_Store"],
        mime="application/octet-stream",
        summary=(
            "Apple’s Finder stores per-directory view settings, icon positions and Spotlight "
            "comments in `.DS_Store`, a big-endian binary database layering a `Bud1` buddy "
            "allocator (whose offsets are measured from byte 4) underneath a `DSDB` B-tree of "
            "UTF-16BE attribute records."
        ),
        sample_note=(
            "Both samples are cut-outs taken from a complete synthetic 16,388-byte `.DS_Store` "
            "file (no real macOS `.DS_Store` was used): `dsstore_header.bin` (68 bytes, original "
            "offset 0) holds the alignment prefix, `Bud1` header and 20-byte `DSDB` B-tree master "
            "record in a 32-byte allocation, and `dsstore_leaf.bin` (116 bytes, original offset "
            "8,196 / `0x2004`) holds the B-tree leaf node with two records for `codex.txt`. "
            "Neither cut-out can be opened on its own by Finder. Opening a `.DS_Store` file of "
            "your own shows its raw bytes; this sheet has no built-in parser for other `.DS_Store` "
            "files."
        ),
        sample_label="Bud1 header and DSDB master record cut-out (68 bytes, offset 0)",
        sample_meta={
            "sample": (
                "Bud1 header and DSDB master record cut-out (68 bytes, offset 0)",
                "Cut-out from offset 0 of a 16,388-byte synthetic .DS_Store file (cannot be opened on its own).",
            ),
            "leaf": (
                "B-tree leaf node cut-out (116 bytes, original offset 8,196 / 0x2004)",
                "Cut-out from offset 0x2004 of the same 16,388-byte synthetic .DS_Store file (cannot be opened on its own).",
            ),
        },
        spec_intro=[
            "No official specification has ever been published by Apple. This sheet relies on Wim Lewis’s public reverse-engineering documentation `Mac::Finder::DSStore` (`DSStoreFormat.pod`), building on Mark Mentovai’s original Mozilla wiki notes.",
        ],
        spec_mapped=[
            "Sample 1 (Header and master record): 4-byte `Alignment prefix` (`0x00000001`), `Bud1` magic, duplicated `0x00000800` bookkeeping offset, `0x00000800` size and 20-byte `DSDB` master record in a 32-byte allocation (root block `2`, `0` internal levels, `2` records, `1` node, observed value `0x00001000`, presumed node page size).",
            "Sample 2 (Leaf node at original offset `0x2004`): `Rightmost child P` (`0`), `Record count` (`2`), `Iloc` / `blob` icon coordinates `x=100, y=120` and `cmmt` / `ustr` Spotlight comment `CODEX sample`, both for UTF-16BE filename `codex.txt`.",
        ],
        spec_limits=[
            "Apple has never published an official `.DS_Store` specification; field meanings come from public reverse-engineering documentation (`DSStoreFormat.pod`).",
            "Buddy-allocator offsets (in the `Bud1` header, block-address table and free lists) are measured from byte 4, not byte 0. Forgetting that 4-byte shift means every block is read four bytes too early.",
            "Each entry in the block-address table packs `(offset & ~0x1F) | log2(size)`, forcing allocated blocks to be a power of two at least 32 bytes (2 to the power of 5) and aligned to 32 bytes.",
            "Both samples are cut-outs from a 16,388-byte synthetic `.DS_Store` file and cannot be opened on their own.",
            "This sheet maps its built-in generated samples only. Opening another `.DS_Store` file shows raw bytes.",
        ],
        spec_links=[
            ("Wim Lewis, Mac::Finder::DSStore (DSStoreFormat.pod)", "https://metacpan.org/dist/Mac-Finder-DSStore/view/DSStoreFormat.pod"),
        ],
        faq=[
            ("Why is `Bud1` at offset 4 instead of offset 0?",
             "Bytes 0 to 3 hold the constant alignment prefix `00 00 00 01`, and the buddy allocator treats byte 4 as address 0 of its 2 GiB address space."),
            ("How are records stored inside `.DS_Store`?",
             "The buddy allocator’s directory maps `DSDB` to a 20-byte B-tree master record (in a 32-byte allocation), whose root block ID points to B-tree nodes (presumed 4,096-byte pages) sorted case-insensitively by UTF-16BE filename and then by FourCharCode structure ID."),
            ("Why does `.DS_Store` matter in security and forensics?",
             "When a `.DS_Store` file is accidentally uploaded to a web server or packed into an archive, its B-tree records can reveal directory filenames, Spotlight comments and icon or window geometry stored by Finder."),
            ("Does `.DS_Store` include a checksum?",
             "No. The `Bud1` header duplicates the bookkeeping block offset at bytes 8 to 11 and 16 to 19 (and Finder refuses to read the file if they differ), but modified bytes inside B-tree records go undetected."),
        ],
        links=[
            ("Wim Lewis, Mac::Finder::DSStore (DSStoreFormat.pod)", "https://metacpan.org/dist/Mac-Finder-DSStore/view/DSStoreFormat.pod"),
        ],
        imhex_topic="Forensics and OS/DSSTORE",
        posters=[],
        home=[],
    )
