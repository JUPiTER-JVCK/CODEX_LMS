#!/usr/bin/env python3
"""Generate packages/anatomy/own/bson.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "bson",
        name="BSON",
        category="data",
        exts=["bson"],
        mime="application/bson",
        summary=(
            "Binary JSON (BSON) stores ordered key-value pairs in a length-prefixed document. "
            "Each element carries a one-byte type tag, a NUL-terminated key name and (for types "
            "with a payload) a typed little-endian value."
        ),
        sample_note=(
            "A 31-byte BSON 1.1 document made for this book encoding "
            "`{\"a\": 42, \"hi\": \"CODEX\", \"ok\": true}`. Opening a `.bson` file of your own "
            "shows its raw bytes; this sheet has no built-in parser for other BSON files."
        ),
        sample_label="BSON 1.1 document with 3 fields (31 bytes)",
        spec_intro=[
            "Specification: BSON Specification Version 1.1. Files commonly use `.bson` and `application/bson`.",
        ],
        spec_mapped=[
            "4-byte little-endian document size (`31 bytes`).",
            "Elements for `a` (`0x10` `int32` = `42`), `hi` (`0x02` `string` = `CODEX` with length `6` including NUL) and `ok` (`0x08` `boolean` = `0x01`).",
            "Trailing `0x00` document end byte.",
        ],
        spec_limits=[
            "All multi-byte integers are little-endian. String lengths include the trailing `0x00` byte.",
            "Arrays are encoded as documents whose string keys are sequential decimal indices (`\"0\"`, `\"1\"`, …).",
            "This sample shows `int32`, `string` and `boolean` elements only, with no nested documents, arrays, `ObjectId` or `Decimal128`.",
            "This sheet maps its built-in generated sample only. Opening another BSON file shows raw bytes.",
        ],
        spec_links=[
            ("BSON Specification Version 1.1", "https://bsonspec.org/spec.html"),
        ],
        faq=[
            ("Why does a BSON document start with its total size?",
             "Storing the little-endian `int32` byte length up front lets a reader skip an entire document or embedded subdocument in constant time."),
            ("What does the string length count?",
             "The UTF-8 byte count plus one for the trailing NUL byte (`0x00`). Here `\"CODEX\"` has length `6`."),
            ("How are keys encoded?",
             "As `cstring` values: UTF-8 bytes without embedded NUL bytes, followed by `0x00`."),
            ("What ends the element list?",
             "A single `0x00` byte at the end of the document, counted inside the document length."),
            ("Does BSON include a checksum?",
             "No. It relies on the surrounding protocol or storage layer for integrity checking."),
        ],
        links=[
            ("BSON Specification Version 1.1", "https://bsonspec.org/spec.html"),
        ],
        imhex_topic="Data and serialization/BSON",
        posters=[],
        home=[],
    )
