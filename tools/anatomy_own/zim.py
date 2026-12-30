#!/usr/bin/env python3
"""Generate packages/anatomy/own/zim.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "zim",
        name="ZIM",
        category="archives",
        exts=["zim"],
        mime="application/x-zim",
        summary=(
            "ZIM stores web content and metadata in one archive for offline readers. Directory "
            "entries reference a cluster and blob index to locate payloads, and an MD5 trailer "
            "checks the archive."
        ),
        sample_note=(
            "A 653-byte ZIM 6.1 archive made for this book with one text entry and eight required "
            "metadata entries (including a 48 × 48 PNG illustration). Opening a `.zim` file of your "
            "own shows its raw bytes; this sheet has no built-in parser for other ZIM files."
        ),
        sample_label="ZIM 6.1 (1 text entry + 8 metadata)",
        spec_intro=[
            "Specification: openZIM’s ZIM File Format and Metadata specifications. Single-file archives conventionally use `.zim`.",
        ],
        spec_mapped=[
            "80-byte header: magic `0x044D495A`, version 6.1, UUID, counts and offsets to MIME list, indexes, clusters and checksum.",
            "MIME type list, 64-bit path pointer list, legacy 32-bit title index and cluster pointer list.",
            "Nine directory entries (content `a.txt` plus eight metadata records), one uncompressed cluster with 10 blob offsets and the trailing 16-byte MD5 checksum.",
        ],
        spec_limits=[
            "Clusters can be stored uncompressed or compressed with XZ or Zstandard; blob offsets inside a compressed cluster index the decompressed bytes.",
            "Extended clusters use 8-byte blob offsets while regular clusters use 4 bytes; the cluster info byte selects both compression and width.",
            "This sample uses one regular uncompressed cluster and the 6.1 header title index, with no redirects or search index.",
            "This sheet maps its built-in generated sample only. Opening another ZIM file shows raw bytes.",
        ],
        spec_links=[
            ("openZIM File Format", "https://wiki.openzim.org/wiki/ZIM_file_format"),
            ("openZIM Metadata", "https://wiki.openzim.org/wiki/Metadata"),
        ],
        faq=[
            ("What identifies a ZIM archive?",
             "The first four bytes are `5A 49 4D 04`, the little-endian encoding of `0x044D495A`."),
            ("How do entries name their media type?",
             "Each entry stores a numeric index into the MIME type list: a sequence of NUL-terminated strings ending with an empty string."),
            ("How do the two indexes differ?",
             "The path pointer list stores 8-byte absolute offsets to directory entries. The legacy title pointer list stores 4-byte indexes into the path pointer list."),
            ("How many offsets describe a cluster’s blobs?",
             "One more than the blob count. Each blob spans a consecutive pair of offsets relative to the byte after the cluster info byte."),
            ("Which entries are visible as ordinary content?",
             "In the namespace scheme used here, `C` holds user content and `M` holds archive metadata."),
            ("What does the archive checksum cover?",
             "The final 16 bytes store the MD5 digest of every preceding byte in the archive."),
        ],
        links=[
            ("openZIM File Format", "https://wiki.openzim.org/wiki/ZIM_file_format"),
            ("openZIM Metadata", "https://wiki.openzim.org/wiki/Metadata"),
            ("openZIM Python binding examples", "https://raw.githubusercontent.com/openzim/python-libzim/main/README.md"),
            ("Apache Tika media type definitions", "https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml"),
        ],
        imhex_topic="Archives/ZIM",
        posters=[],
        home=[],
    )
