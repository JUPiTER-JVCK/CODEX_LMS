#!/usr/bin/env python3
"""Generate packages/anatomy/own/cab.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "cab",
        name="CAB",
        category="archives",
        exts=["cab"],
        mime="application/vnd.ms-cab-compressed",
        summary=(
            "A Microsoft Cabinet archive groups files into folders of data blocks. Each file "
            "record names a folder and a byte range within its decoded stream; blocks may be "
            "stored uncompressed or compressed."
        ),
        sample_note=(
            "An 81-byte version 1.3 cabinet made for this book holding `a.txt` in one stored "
            "block. Opening a `.cab` file of your own shows its raw bytes; this sheet has no "
            "built-in parser for other CAB files."
        ),
        sample_label="Single stored file (a.txt)",
        spec_intro=[
            "Specification: Microsoft Cabinet Format (Cabinet File Format and Checksum Method sections). IANA registers `application/vnd.ms-cab-compressed`.",
        ],
        spec_mapped=[
            "`CFHEADER`: `MSCF` signature, cabinet size, offset to first `CFFILE`, version 1.3, folder/file counts and flags.",
            "`CFFOLDER`: offset to first `CFDATA`, block count and compression type (`0` = none).",
            "`CFFILE` and `CFDATA`: file size, offset in folder, DOS timestamp, attributes, NUL-terminated name, checksum and stored payload.",
        ],
        spec_limits=[
            "Cabinet sets can span several files, using special folder indexes to mark content continuing from a previous or next cabinet.",
            "Header flags can add previous/next cabinet names or reserve areas; all optional flags are clear in this sample.",
            "This map shows one cabinet, one folder and one stored block; it does not demonstrate MSZIP, Quantum or LZX.",
            "This sheet maps its built-in generated sample only. Opening another CAB file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft Cabinet Format", "https://learn.microsoft.com/en-us/previous-versions/bb417343(v=msdn.10)"),
            ("IANA cabinet media type registration", "https://www.iana.org/assignments/media-types/application/vnd.ms-cab-compressed"),
        ],
        faq=[
            ("What identifies a cabinet?",
             "The four ASCII bytes `MSCF` at the start of the fixed `CFHEADER`."),
            ("What are the four main record types?",
             "`CFHEADER` describes the cabinet, `CFFOLDER` describes a block stream, `CFFILE` describes a file and `CFDATA` holds block bytes."),
            ("Is a folder a directory path on disk?",
             "No. A cabinet folder is a unit of compression. Directory path text belongs to the file name inside each `CFFILE` record."),
            ("How do I locate a stored file?",
             "Follow the file’s folder index to `CFFOLDER`, which gives the first `CFDATA` offset. The file record gives its offset and length inside the decoded folder."),
            ("How does the block checksum work?",
             "XOR little-endian 32-bit words over the block data and size fields (and any reserve bytes). A trailing partial word shifts its first byte into the highest occupied position; zero means no checksum."),
            ("Why do the two block sizes match here?",
             "The block is stored without compression and lies wholly inside one cabinet, so both stored and decoded sizes are seven bytes."),
        ],
        links=[
            ("Microsoft Cabinet Format", "https://learn.microsoft.com/en-us/previous-versions/bb417343(v=msdn.10)"),
            ("IANA cabinet media type registration", "https://www.iana.org/assignments/media-types/application/vnd.ms-cab-compressed"),
        ],
        imhex_topic="Archives/CAB",
        posters=["cab"],
        home=[],
    )
