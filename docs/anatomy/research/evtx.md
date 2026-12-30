# Windows XML Event Log (EVTX)

**Summary.** [SOURCE 1][SOURCE 2] Windows XML Event Log (`EVTX`) stores system and security logs as a 4,096-byte `ElfFile\0` header block followed by 64 KiB `ElfChnk\0` chunks, each containing CRC32-protected `**\0\0` event records encoded in Binary XML (`BinXML`).

**Extension and MIME type.** `.evtx`, `application/octet-stream`.

**Specification.** [SOURCE 1] Joachim Metz (`libevtx`) *Windows XML Event Log (EVTX) format specification* (file header, chunk header, CRC32 checksums, event records and BinXML tokens) and [SOURCE 2] Microsoft `[MS-EVEN6]: EventLog Remoting Protocol Version 6.0` (Windows Event Log overview).

**Posters.** [TESTED] none.

## Structure

[TESTED] A complete EVTX file containing this one 64 KiB chunk and its 4 KiB file header occupies 68 KiB (`69,632` bytes), so two **cut-out** samples are taken from a full 69,632-byte synthetic EVTX file verified cleanly with `evtxinfo` (`libevtx 20181227`, version 3.1, 1 record), `evtxexport -f xml` (`libevtx 20181227`) and `python-evtx` (both exporting `<Event><System><EventID>1000</EventID><Computer>CODEX-HOST</Computer></System></Event>`):

1. `sample_evtx_header.bin` (128 bytes, original offset `0`): active 128-byte `ElfFile\0` file header with CRC32 `0xD0FF1810`.
2. `sample_evtx_chunk.bin` (772 bytes, original offset `4,096`): 512-byte `ElfChnk\0` chunk header plus the 260-byte event record #1 (`**\0\0`, 2025-01-01 00:00:00 UTC, BinXML template encoding `<Event><System><EventID>1000</EventID><Computer>CODEX-HOST</Computer></System></Event>`).

Neither cut-out can be opened as a complete `.evtx` log on its own because the zero padding to 4,096 bytes and 65,536 bytes is omitted. True offsets within each structure are preserved, and the second sample’s original offset in the full 69,632-byte file is `4,096` bytes (`0x1000`).

Commands used to create and verify the full 69,632-byte synthetic file in a temporary directory:

```bash
python3.12 docs/anatomy/research/evtx-check.py   # reconstructs the 69,632-byte EVTX file in a temp dir and runs evtxinfo + evtxexport -f xml
```

Run `python3 docs/anatomy/research/evtx-check.py` to emit and check both specimens.

### Sample 1: File header (offset 0)

<!-- BEGIN GENERATED sample structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 8 | sig | Signature | [TESTED] ElfFile\0. 8-byte ASCII signature identifying a Windows XML Event Log. |
| 8 | 8 | hdr | First chunk number | [TESTED] 0. 64-bit index of the oldest active 64 KiB chunk. |
| 16 | 8 | hdr | Last chunk number | [TESTED] 0. 64-bit index of the newest 64 KiB chunk. |
| 24 | 8 | hdr | Next record identifier | [TESTED] 2. Next event record ID to be assigned. |
| 32 | 4 | len | Header size | [TESTED] 128 bytes. Active file header size in bytes. |
| 36 | 4 | hdr | Version (minor / major) | [TESTED] 3.1. Minor version 1, major version 3 (EVTX). |
| 40 | 2 | len | Header block size | [TESTED] 4,096 bytes. Total size of the file header block before Chunk 0. |
| 42 | 2 | len | Number of chunks | [TESTED] 1 chunk. Count of 64 KiB chunks in the full file. |
| 44 | 76 | gap | Unused header bytes | [TESTED] 76 zero bytes. Reserved padding before flags and checksum. |
| 120 | 4 | hdr | File flags | [TESTED] 0x00000000 (clean). Bit 0 = dirty, bit 1 = log full. |
| 124 | 4 | chk | Checksum | [TESTED] 0xD0FF1810. CRC32 over bytes 0–119 of the file header. |
<!-- END GENERATED sample structure -->

### Sample 2: Chunk 0 header and event record #1 (original offset 4,096)

<!-- BEGIN GENERATED chunk structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 8 | sig | Signature | [TESTED] ElfChnk\0. 8-byte ASCII chunk signature. |
| 8 | 16 | hdr | First / last event record numbers | [TESTED] 1 / 1. 64-bit sequential record numbers in this chunk. |
| 24 | 16 | hdr | First / last event record IDs | [TESTED] 1 / 1. 64-bit event record identifiers in this chunk. |
| 40 | 4 | len | Header size | [TESTED] 128 bytes. Fixed chunk header metadata size. |
| 44 | 8 | len | Last record / free space offsets | [TESTED] 512 / 772. Chunk-relative byte offsets of last record and free space. |
| 52 | 4 | chk | Event records checksum | [TESTED] 0xC0B0B1EF. CRC32 over bytes 512–771 (all event records in the chunk). |
| 56 | 68 | gap | Reserved and flags | [TESTED] 68 zero bytes. Unused bytes (56–119) and chunk flags (120–123). |
| 124 | 4 | chk | Chunk header checksum | [TESTED] 0x29A73692. CRC32 over chunk bytes 0–119 concatenated with 128–511. |
| 128 | 384 | gap | Common string and template tables | [TESTED] 384 zero bytes. 64 string table offsets (256 B) and 32 template offsets (128 B). |
| 512 | 4 | sig | Record signature | [TESTED] **\0\0 (0x00002A2A). 4-byte event record start marker. |
| 516 | 4 | len | Record size | [TESTED] 260 bytes. Total size of this event record including trailing size copy. |
| 520 | 8 | hdr | Event record ID | [TESTED] 1. 64-bit unique event record identifier. |
| 528 | 8 | hdr | Written timestamp | [TESTED] 2025-01-01 00:00:00 UTC. Windows FILETIME (100-ns ticks since 1601-01-01). |
| 536 | 232 | dat | BinXML template and substitutions | [TESTED] Event/System (232 bytes). BinXML TemplateInstance for <Event><System><EventID>1000</EventID><Computer>CODEX-HOST</Computer></System></Event>. |
| 768 | 4 | len | Trailing size copy | [TESTED] 260 bytes. Repeated 32-bit record size enabling reverse traversal. |
<!-- END GENERATED chunk structure -->

## Reading tour

### Sample 1: File header

<!-- BEGIN GENERATED sample tour -->
1. [TESTED] The file opens with 'ElfFile\0', version 3.1, 1 chunk, 4,096-byte header block size and CRC32 0xD0FF1810 over bytes 0–119.
<!-- END GENERATED sample tour -->

### Sample 2: Chunk 0 header and event record #1

<!-- BEGIN GENERATED chunk tour -->
1. [TESTED] Chunk 0 starts at file offset 4,096 with 'ElfChnk\0', record range 1–1, event-records CRC32 0xC0B0B1EF and header CRC32 0x29A73692.
2. [TESTED] At chunk offset 512, event record #1 opens with '**\0\0', size 260, FILETIME 2025-01-01 00:00:00 UTC, a BinXML template encoding <Event><System><EventID>1000</EventID><Computer>CODEX-HOST</Computer></System></Event> and trailing size copy 260.
<!-- END GENERATED chunk tour -->

## Limits

- [SOURCE 1] Microsoft does not publish the full binary EVTX on-disk file layout in `[MS-EVEN6]`; the binary header, chunk and BinXML layout above follows `libevtx`.
- [SOURCE 1] Each chunk is always exactly 65,536 bytes (64 KiB) so Windows can wrap logs circularly chunk by chunk without rewriting the whole file.
- [TESTED] Both samples are cut-outs from a 69,632-byte synthetic EVTX file (`sample_evtx_header.bin` at offset `0`, `sample_evtx_chunk.bin` at original offset `4,096`) and cannot be opened directly as a `.evtx` file.

## Questions and answers

**Why are EVTX logs split into fixed 64 KiB chunks?** [SOURCE 1] Fixed-size chunks let the Event Log service flush and overwrite old log space circularly without shifting later records, and let each chunk maintain its own string/template tables and CRC32 checksums.

**Why does every event record store its size twice?** [SOURCE 1] Storing the 32-bit record size at offset 4 and again in the final 4 bytes lets readers walk event records both forward and backward through a chunk.

**Why is the event payload encoded as BinXML instead of plain XML text?** [SOURCE 1] Binary XML separates shared XML templates and element names from per-event substitution values, cutting log size and parsing time.

**Does EVTX include a checksum?** [SOURCE 1] Yes: one CRC32 in the file header (offset `124`, covering bytes `0–119`) and two in each chunk header — one for the chunk header (offset `124`, covering chunk bytes `0–119` and `128–511`) and one for the event records (offset `52`, covering bytes from `512` up to, but excluding, `FreeSpaceOffset`).

## Web references

- [SOURCE 1] [Joachim Metz (`libevtx`): Windows XML Event Log (EVTX) format specification](https://raw.githubusercontent.com/libyal/libevtx/main/documentation/Windows%20XML%20Event%20Log%20(EVTX).asciidoc) (opened 2026-12-30; File header, Chunk header, Event record and BinXML sections)
- [SOURCE 2] [Microsoft `[MS-EVEN6]`: EventLog Remoting Protocol Version 6.0](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-even6/c73573ae-1c90-43a2-a65f-ad7501155956) (opened 2026-12-30; Windows Event Log protocol overview)
