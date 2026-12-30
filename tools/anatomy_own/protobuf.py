#!/usr/bin/env python3
"""Generate packages/anatomy/own/protobuf.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "protobuf",
        name="Protocol Buffers",
        category="data",
        exts=["pb", "binpb"],
        mime="application/x-protobuf",
        summary=(
            "Protocol Buffers serialise structured records as compact tag-value pairs using "
            "base-128 varints and length-delimited payloads. The wire bytes carry field numbers "
            "and wire types only, never field names."
        ),
        sample_note=(
            "A 12-byte proto3 message made for this book encoding `id = 150`, `label = \"CODEX\"` "
            "and `active = true`. Opening a `.pb` file of your own shows its raw bytes; this "
            "sheet has no built-in parser for other Protocol Buffers files."
        ),
        sample_label="proto3 message with 3 fields (12 bytes)",
        spec_intro=[
            "Specification: Google Protocol Buffers Encoding guide. The wire bytes do not carry field names or exact declared types; this sample matches `syntax = \"proto3\"; message Sample { int32 id = 1; string label = 2; bool active = 3; }`.",
        ],
        spec_mapped=[
            "Field 1 (schema name id): tag `0x08` (`VARINT`) followed by base-128 varint `150` (`96 01`).",
            "Field 2 (schema name label): tag `0x12` (`LEN`), length `5`, and UTF-8 bytes `CODEX`.",
            "Field 3 (schema name active): tag `0x18` (`VARINT`) followed by `1` (`true`).",
        ],
        spec_limits=[
            "Wire bytes omit field names and distinguish only six wire types (`VARINT`, `I64`, `LEN`, `SGROUP`, `EGROUP`, `I32`). You need the `.proto` file to recover names and distinguish `string` from `bytes` or embedded messages.",
            "Default serialisation is not canonical: field order is unspecified, and `map` order may vary.",
            "This sample demonstrates `VARINT` and `LEN` fields only, with no repeated fields, submessages or ZigZag-encoded `sint32`.",
            "This sheet maps its built-in generated sample only. Opening another Protocol Buffers file shows raw bytes.",
        ],
        spec_links=[
            ("Google Protocol Buffers Encoding guide", "https://protobuf.dev/programming-guides/encoding/"),
        ],
        faq=[
            ("Why are field names missing from the bytes?",
             "To keep messages small and allow renaming fields without breaking wire compatibility. Only the numeric tag (`(field_number << 3) | wire_type`) is sent."),
            ("What `.proto` schema matches this sample?",
             "`syntax = \"proto3\"; message Sample { int32 id = 1; string label = 2; bool active = 3; }`."),
            ("How do base-128 varints work?",
             "Each byte carries seven value bits and a continuation bit in the MSB. Groups are stored little-endian, so `96 01` becomes `(1 << 7) | 22 = 150`."),
            ("How can a decoder tell `string` from a nested message?",
             "From the wire bytes alone it cannot: both use wire type 2 (`LEN`). The `.proto` schema tells the decoder how to interpret the payload."),
            ("How are negative `sint32` values encoded?",
             "Using ZigZag encoding (`(n << 1) ^ (n >> 31)`), which maps small negative numbers to small unsigned varints."),
            ("Does Protocol Buffers include a checksum or length header?",
             "No. Framing and integrity checks must be provided by the surrounding file or transport."),
        ],
        links=[
            ("Google Protocol Buffers Encoding guide", "https://protobuf.dev/programming-guides/encoding/"),
        ],
        imhex_topic="Data and serialization/Protocol Buffers",
        posters=["protobuf"],
        home=[],
    )
