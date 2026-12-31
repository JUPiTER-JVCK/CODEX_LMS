#!/usr/bin/env python3
"""Generate packages/anatomy/own/uf2.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "uf2",
        name="UF2",
        category="executables",
        exts=["uf2"],
        mime="application/octet-stream",
        summary=(
            "USB Flashing Format (UF2) uses self-contained 512-byte blocks. Each block carries "
            "three magic words, a target address, block numbering and space for up to 476 bytes "
            "of payload."
        ),
        sample_note=(
            "A 512-byte UF2 block made for this book carrying four ASCII bytes (`WAVE`) with "
            "RP2040 family ID `0xE48BFF56`. Read it, do not run it and do not flash it. Opening a "
            "`.uf2` file of your own shows its raw bytes; this sheet has no built-in parser for "
            "other UF2 files."
        ),
        sample_label="One 512-byte block (4-byte text payload)",
        spec_intro=[
            "Specification: Microsoft UF2 format documentation and family ID registry. Files use `.uf2` and the generic binary media type `application/octet-stream`. This sample is for reading: read it, do not run it and do not flash it.",
        ],
        spec_mapped=[
            "32-byte header: two little-endian start magic words, flags, target address (`0x10000000`), payload length (4), block index/count and family ID (`0xE48BFF56`).",
            "476-byte data region holding the four-byte payload (`WAVE`) followed by 472 zero padding bytes.",
            "4-byte final magic word at offset 508.",
        ],
        spec_limits=[
            "A block reserves 476 bytes between the header and final magic; the payload size says how many bytes to read, and flagged extensions can occupy part of that space.",
            "The family-ID flag makes the last header word a board family identifier so a bootloader can ignore blocks meant for other chips.",
            "The optional MD5 extension flag is clear in this sample.",
            "This sheet maps its built-in generated sample only. Opening another UF2 file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft UF2 format and tools", "https://github.com/microsoft/uf2"),
            ("Microsoft UF2 family ID registry", "https://raw.githubusercontent.com/microsoft/uf2/master/utils/uf2families.json"),
        ],
        faq=[
            ("How is a block recognised?",
             "It has two little-endian magic words at offsets 0 and 4 and a final magic word at offset 508."),
            ("Which field gives the destination?",
             "The four-byte target address. The payload length gives how many bytes belong at that address."),
            ("Why are there block numbers?",
             "The block number and total count let a bootloader confirm it has received every block even when blocks arrive out of order."),
            ("What follows the payload in this sample?",
             "Zero padding fills the remaining 472 bytes of the data region up to the final magic word at byte 508."),
            ("What does the family ID mean here?",
             "With the family-ID flag set, `0xE48BFF56` identifies RP2040."),
            ("Should I load this file onto a board?",
             "No. Read it, do not run it and do not flash it: the payload is four plain text bytes for inspecting the block layout."),
        ],
        links=[
            ("Microsoft UF2 format and tools", "https://github.com/microsoft/uf2"),
            ("Microsoft UF2 family ID registry", "https://raw.githubusercontent.com/microsoft/uf2/master/utils/uf2families.json"),
            ("IANA media type registry", "https://www.iana.org/assignments/media-types/media-types.xml"),
        ],
        imhex_topic="Firmware and hardware/UF2",
        posters=["uf2"],
        home=[],
    )
