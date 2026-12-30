#!/usr/bin/env python3
"""Generate packages/anatomy/own/evtx.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "evtx",
        name="EVTX",
        category="disks",
        exts=["evtx"],
        mime="application/octet-stream",
        summary=(
            "Windows XML Event Log (`EVTX`) stores system and security logs as a 4,096-byte "
            "`ElfFile\\0` header block followed by 64 KiB `ElfChnk\\0` chunks, each containing "
            "CRC32-protected `**\\0\\0` event records encoded in Binary XML (`BinXML`)."
        ),
        sample_note=(
            "A complete EVTX file containing this one 64 KiB chunk and its 4 KiB file header "
            "occupies 68 KiB (69,632 bytes), so both samples are cut-outs taken from a full "
            "69,632-byte synthetic EVTX file: `sample_evtx_header.bin` (128 bytes, original "
            "offset 0) is the active file header, and `sample_evtx_chunk.bin` (772 bytes, "
            "original offset 4,096) is the 512-byte chunk header plus the 260-byte event "
            "record #1. Neither cut-out can be opened as a complete `.evtx` log on its own "
            "because the zero padding to 4,096 bytes and 65,536 bytes is omitted. Opening an "
            "EVTX file of your own shows its raw bytes; this sheet has no built-in parser for "
            "other EVTX files."
        ),
        sample_label="File header cut-out from a 68 KiB EVTX log (128 bytes, offset 0)",
        sample_meta={
            "sample": (
                "File header cut-out (128 bytes, offset 0)",
                "Active 128-byte ElfFile header cut-out from a 69,632-byte synthetic EVTX file (cannot be opened on its own).",
            ),
            "chunk": (
                "Chunk 0 header and event record #1 cut-out (772 bytes, original offset 4,096)",
                "512-byte ElfChnk header plus 260-byte event record #1 cut-out from offset 4,096 of the same 69,632-byte file (cannot be opened on its own).",
            ),
        },
        spec_intro=[
            "Microsoft does not publish the full binary EVTX on-disk layout in `[MS-EVEN6]`. This sheet follows Joachim Metz’s `libevtx` Windows XML Event Log (EVTX) format specification alongside Microsoft’s `[MS-EVEN6]` protocol overview.",
        ],
        spec_mapped=[
            "Sample 1 (File header): `ElfFile\\0` signature, chunk range `0` to `0`, next record ID `2`, 128-byte header size, version `3.1`, `4,096`-byte header block size, `1` chunk, clean flags (`0x00000000`) and CRC32 `0xD0FF1810`.",
            "Sample 2 (Chunk 0 and event record #1): `ElfChnk\\0` signature, record range `1` to `1`, last-record/free-space offsets `512` / `772`, event-records CRC32 `0xC0B0B1EF`, chunk header CRC32 `0x29A73692`, event record `**\\0\\0` (size `260`, FILETIME `2025-01-01 00:00:00 UTC`, BinXML template for `EventID` `1000` on `CODEX-HOST`, and trailing size copy `260`).",
        ],
        spec_limits=[
            "Microsoft does not publish the full binary EVTX on-disk file layout in `[MS-EVEN6]`; the binary header, chunk and BinXML layout follows `libevtx`.",
            "Each chunk is 65,536 bytes (64 KiB) so Windows can wrap logs circularly chunk by chunk without rewriting the whole file.",
            "Both samples are cut-outs from a 69,632-byte synthetic EVTX file (`sample_evtx_header.bin` at offset 0, `sample_evtx_chunk.bin` at original offset 4,096) and cannot be opened directly as a `.evtx` file.",
            "This sheet maps its built-in generated samples only. Opening another EVTX file shows raw bytes.",
        ],
        spec_links=[
            ("libevtx: Windows XML Event Log (EVTX) format specification", "https://raw.githubusercontent.com/libyal/libevtx/main/documentation/Windows%20XML%20Event%20Log%20(EVTX).asciidoc"),
            ("Microsoft [MS-EVEN6]: EventLog Remoting Protocol Version 6.0", "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-even6/c73573ae-1c90-43a2-a65f-ad7501155956"),
        ],
        faq=[
            ("Why are EVTX logs split into fixed 64 KiB chunks?",
             "Fixed-size chunks let the Event Log service flush and overwrite old log space circularly without shifting later records, and let each chunk maintain its own string/template tables and CRC32 checksums."),
            ("Why does every event record store its size twice?",
             "Storing the 32-bit record size at offset 4 and again in the final 4 bytes lets readers walk event records both forward and backward through a chunk."),
            ("Why is the event payload encoded as BinXML instead of plain XML text?",
             "Binary XML separates shared XML templates and element names from per-event substitution values, cutting log size and parsing time."),
            ("Does EVTX include a checksum?",
             "Yes: one CRC32 in the file header (offset 124, covering bytes 0 to 119) and two per chunk — one in the chunk header (offset 124, covering chunk bytes 0 to 119 and 128 to 511) and one for the event records (offset 52, covering bytes 512 up to, but excluding, `FreeSpaceOffset`)."),
        ],
        links=[
            ("libevtx: Windows XML Event Log (EVTX) format specification", "https://raw.githubusercontent.com/libyal/libevtx/main/documentation/Windows%20XML%20Event%20Log%20(EVTX).asciidoc"),
            ("Microsoft [MS-EVEN6]: EventLog Remoting Protocol Version 6.0", "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-even6/c73573ae-1c90-43a2-a65f-ad7501155956"),
        ],
        imhex_topic="Forensics and OS/EVTX",
        posters=[],
        home=[],
    )
