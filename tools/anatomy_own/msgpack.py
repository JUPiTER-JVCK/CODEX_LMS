#!/usr/bin/env python3
"""Generate packages/anatomy/own/msgpack.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "msgpack",
        name="MessagePack",
        category="data",
        exts=["msgpack", "mp"],
        mime="application/vnd.msgpack",
        summary=(
            "MessagePack is a compact binary serialisation format similar to JSON. It packs small "
            "integers, strings, arrays and maps into single-byte tagged headers without end "
            "markers or whitespace."
        ),
        sample_note=(
            "A 13-byte MessagePack map made for this book encoding "
            "`{\"a\": 42, \"ok\": true, \"s\": \"hi\"}`. Opening a `.msgpack` file of your own "
            "shows its raw bytes; this sheet has no built-in parser for other MessagePack files."
        ),
        sample_label="fixmap with 3 pairs (13 bytes)",
        spec_intro=[
            "Specification: MessagePack specification (`spec.md`). Files commonly use `.msgpack` or `.mp` and `application/vnd.msgpack`.",
        ],
        spec_mapped=[
            "1-byte `fixmap(3)` header (`0x83`) announcing three key-value pairs.",
            "Key-value pairs using `fixstr`, positive `fixint` (`0x2A` = `42`) and single-byte `true` (`0xC3`).",
        ],
        spec_limits=[
            "Multi-byte integers and floating-point values are big-endian.",
            "Extension types (`0` to `127` for applications, `-128` to `-1` reserved, including timestamp `-1`) are not shown in this sample.",
            "This sample uses single-byte `fix*` tags and `true` only.",
            "This sheet maps its built-in generated sample only. Opening another MessagePack file shows raw bytes.",
        ],
        spec_links=[
            ("MessagePack specification", "https://github.com/msgpack/msgpack/blob/master/spec.md"),
        ],
        faq=[
            ("Why is `{\"a\": 42, \"ok\": true, \"s\": \"hi\"}` only 13 bytes?",
             "Small containers and values embed their type and length or value directly inside the first byte (`0x83` for a 3-pair map, `0xA1` for a 1-byte string, `0x2A` for `42`)."),
            ("Does MessagePack use a closing delimiter?",
             "No. Arrays and maps declare their element or pair count in the header."),
            ("How is `0xC1` used?",
             "It is reserved and never used in valid MessagePack data."),
            ("What byte order do larger numbers use?",
             "Big-endian for `uint16`/`32`/`64`, `int16`/`32`/`64`, `float32`/`64` and multi-byte lengths."),
            ("How are binary blobs distinguished from strings?",
             "Strings use the `str` family (`fixstr`, `str 8/16/32`) and raw byte arrays use the `bin` family (`bin 8/16/32`)."),
        ],
        links=[
            ("MessagePack specification", "https://github.com/msgpack/msgpack/blob/master/spec.md"),
        ],
        imhex_topic="Data and serialization/MSGPACK",
        posters=[],
        home=[],
    )
