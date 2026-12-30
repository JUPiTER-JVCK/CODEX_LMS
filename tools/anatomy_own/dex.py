#!/usr/bin/env python3
"""Generate packages/anatomy/own/dex.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "dex",
        name="DEX",
        category="executables",
        exts=["dex"],
        mime="application/x-dex",
        summary=(
            "Dalvik Executable (DEX) format stores classes and shared identifier tables for "
            "strings, types, prototypes, fields and methods, followed by variable-length data "
            "sections."
        ),
        sample_note=(
            "A 272-byte DEX 035 file made for this book defining one empty abstract class "
            "(`Lwave/Empty;`). Read it, do not run it. Opening a `.dex` file of your own shows "
            "its raw bytes; this sheet has no built-in parser for other DEX files."
        ),
        sample_label="DEX 035 empty abstract class (272 bytes)",
        spec_intro=[
            "Specification: Android Open Source Project Dalvik executable format (version 035). This sample is for inspection: read it, do not run it.",
        ],
        spec_mapped=[
            "112-byte header: magic (`dex\\n035\\0`), Adler-32 checksum, SHA-1 signature, file size, endian tag, section counts and offsets.",
            "String IDs, type IDs and the single class definition (`Lwave/Empty;`).",
            "Data section holding two modified UTF-8 string descriptors and the trailing map list.",
        ],
        spec_limits=[
            "Header layout and supported records vary across DEX versions. This map covers the 112-byte header and sections present in the 035 sample.",
            "String data uses modified UTF-8 with a ULEB128 count of UTF-16 code units; both descriptors here are plain ASCII.",
            "There are no method code items, annotations or hidden API records in this sample.",
            "This sheet maps its built-in generated sample only. Opening another DEX file shows raw bytes.",
        ],
        spec_links=[
            ("Android Dalvik executable format", "https://source.android.com/docs/core/runtime/dex-format"),
        ],
        faq=[
            ("What identifies the file version?",
             "The 8-byte magic contains `dex`, LF, three ASCII version digits and NUL. Here the digits are `035`."),
            ("What is the SHA-1 field?",
             "The specification calls it the signature. It is a digest of the bytes from offset 32 to the end of the file, not a public-key signature."),
            ("What does Adler-32 cover?",
             "Every byte from offset 12 onward, which includes the stored SHA-1 digest."),
            ("How does a class find its name?",
             "Its class index selects a type ID, which selects a string ID. The string ID supplies the file offset of the string data record."),
            ("What is the map list for?",
             "It lists section types, item counts and file offsets so a reader can verify the overall layout in offset order."),
            ("How is the sample kept inert?",
             "Read it, do not run it. Its single abstract class has no class data, static values or methods."),
        ],
        links=[
            ("Android Dalvik executable format", "https://source.android.com/docs/core/runtime/dex-format"),
        ],
        imhex_topic="Executables/DEX",
        posters=["dex"],
        home=[],
    )
