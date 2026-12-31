#!/usr/bin/env python3
"""Generate packages/anatomy/own/hex.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "hex",
        name="Intel HEX",
        category="executables",
        exts=["hex"],
        mime="text/plain",
        summary=(
            "Intel HEX represents addressed binary bytes as lines of ASCII hexadecimal. Each "
            "record starts with a colon and carries a byte count, address, type, data and "
            "two’s-complement checksum."
        ),
        sample_note=(
            "A 51-byte Intel HEX file made for this book setting base `0x00010000`, placing four "
            "ASCII bytes (`WAVE`) at `0x00010010`, and ending with EOF. Opening a `.hex` file of "
            "your own shows its raw bytes; this sheet has no built-in parser for other Intel HEX "
            "files."
        ),
        sample_label="3 CRLF records placing 4 bytes (51 bytes)",
        spec_intro=[
            "Specification: Arm Keil Intel HEX File Format documentation. Files use `.hex` and the generic ASCII media type `text/plain`.",
        ],
        spec_mapped=[
            "Type `04` extended linear address record setting the upper 16 bits to `0x0001`.",
            "Type `00` data record placing four bytes (`WAVE`) at offset `0x0010` within the base address (combined address 0x00010010).",
            "Type `01` end-of-file record (`:00000001FF`), each line closed by CRLF.",
        ],
        spec_limits=[
            "The byte count is one decoded byte, so each record can carry at most 255 data bytes.",
            "Extended linear (type `04`) and extended segment (type `02`) records calculate the base address differently; this sample uses the linear form.",
            "This sample carries a short four-byte text payload for inspection only.",
            "This sheet maps its built-in generated sample only. Opening another Intel HEX file shows raw bytes.",
        ],
        spec_links=[
            ("Arm Keil, Intel HEX file format", "https://www.keil.com/support/docs/1584/_hlp_hexfile.htm"),
        ],
        faq=[
            ("What does one byte look like in a record?",
             "Two ASCII hexadecimal digits represent one decoded byte."),
            ("Where does the line’s address go?",
             "The two-byte address field is an offset within the current base address for a data record."),
            ("How is the base set in this sample?",
             "A type `04` record carries `0001`. Shifting it left by 16 bits gives base `0x00010000`."),
            ("What does the checksum include?",
             "The byte count, both address bytes, record type and all data bytes. Adding the checksum byte makes the low eight bits of the sum zero."),
            ("What ends the file?",
             "A type `01` record with zero data bytes: `:00000001FF`."),
        ],
        links=[
            ("Arm Keil, Intel HEX file format", "https://www.keil.com/support/docs/1584/_hlp_hexfile.htm"),
            ("IANA media type registry", "https://www.iana.org/assignments/media-types/media-types.xml"),
        ],
        imhex_topic="Firmware and hardware/INTEL HEX",
        posters=["hex"],
        home=[],
    )
