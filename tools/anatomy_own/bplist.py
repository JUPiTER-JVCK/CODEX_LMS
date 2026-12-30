#!/usr/bin/env python3
"""Generate packages/anatomy/own/bplist.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "bplist",
        name="Binary plist",
        category="data",
        exts=["plist"],
        mime="application/x-plist",
        summary=(
            "Apple’s binary property list format (`bplist00`) stores dictionaries, arrays, strings, "
            "numbers, dates, booleans and data in an indexed object table, reached through an "
            "offset table described by a fixed 32-byte trailer."
        ),
        sample_note=(
            "An 81-byte `bplist00` file made for this book encoding "
            "`{\"active\": true, \"count\": 42, \"name\": \"CODEX\"}`. Opening a `.plist` file of "
            "your own shows its raw bytes; this sheet has no built-in parser for other binary "
            "property lists."
        ),
        sample_label="bplist00 dictionary with 7 objects (81 bytes)",
        spec_intro=[
            "Specification: Apple’s open-source CoreFoundation `CFBinaryPList.c` format notes and Python 3.12 `plistlib` documentation. Binary property lists commonly use `.plist` and `application/x-plist`.",
        ],
        spec_mapped=[
            "8-byte `bplist00` header magic and version.",
            "Object table with root dictionary (`0xD3`), key/value refs, three ASCII keys (`active`, `count`, `name`), boolean (`0x09`), 1-byte integer (`42`) and ASCII value (`CODEX`).",
            "7-byte offset table and 32-byte big-endian trailer (`offset table offset` `0x2A`, `object count` `7`).",
        ],
        spec_limits=[
            "All multi-byte integers in the offset table and trailer are big-endian.",
            "Containers store object-table indices rather than inline child bytes, so repeated values can share one entry.",
            "This sample uses 1-byte offsets, 1-byte references, ASCII strings, a boolean and a 1-byte integer only.",
            "This sheet maps its built-in generated sample only. Opening another binary property list shows raw bytes.",
        ],
        spec_links=[
            ("Apple CoreFoundation CFBinaryPList.c", "https://raw.githubusercontent.com/apple-oss-distributions/CF/main/CFBinaryPList.c"),
            ("Python 3.12 plistlib documentation", "https://docs.python.org/3.12/library/plistlib.html"),
        ],
        faq=[
            ("Why do readers parse the trailer first?",
             "The fixed 32-byte trailer at the end of the file gives the object count, entry widths, root object index and starting offset of the offset table."),
            ("What does `0xD3` mean?",
             "High nibble `D` selects a dictionary and low nibble `3` gives the number of key-value pairs. Three key refs follow, then three value refs."),
            ("How are object references sized?",
             "The trailer’s object-ref-size byte gives the width in bytes (here `1`), while offset-entry-size gives the width of each offset-table entry."),
            ("How are strings stored?",
             "Marker nibble `5` stores ASCII strings and nibble `6` stores UTF-16BE strings; nibble `F` in the low bits introduces a following integer length."),
            ("Does `bplist00` include a checksum?",
             "No. A reader can check that the header and trailer make sense, but a changed value inside goes unnoticed."),
        ],
        links=[
            ("Apple CoreFoundation CFBinaryPList.c", "https://raw.githubusercontent.com/apple-oss-distributions/CF/main/CFBinaryPList.c"),
            ("Python 3.12 plistlib documentation", "https://docs.python.org/3.12/library/plistlib.html"),
        ],
        imhex_topic="Data and serialization/Binary plist",
        posters=[],
        home=[],
    )
