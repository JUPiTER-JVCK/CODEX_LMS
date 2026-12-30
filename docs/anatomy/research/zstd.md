# Zstandard

**Summary.** [SOURCE 1] Zstandard stores compressed data in frames. Each frame contains a header, one or more blocks and an optional content checksum. Raw and run-length blocks can appear alongside compressed blocks.

**Extension and MIME type.** [SOURCE 1] `.zst`, `application/zstd`.

**Specification.** [SOURCE 1] RFC 8878, *Zstandard Compression and the application/zstd Media Type*.

**Posters.** [TESTED] `zstd`, `zstd-skip`.

## Structure

[TESTED] The 20-byte sample uses a single segment, one raw block and a content checksum. Run `python3 docs/anatomy/research/zstd-check.py`. The checker reads the frame back, recomputes the checksum and compares the output of `zstd` with the seven original bytes.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Magic | [TESTED] 0xFD2FB528. Identifies a Zstandard frame. |
| 4 | 1 | hdr | Frame header descriptor | [TESTED] 0x24. Selects one segment and a content checksum. |
| 5 | 1 | len | Frame content size | [TESTED] 7 bytes. Total decoded content. |
| 6 | 3 | hdr | Block header | [TESTED] Last block, raw, 7 bytes. Contains the final bit, block type and block size. |
| 9 | 7 | dat | Raw data | [TESTED] wave A followed by LF. These bytes are copied to the output. |
| 16 | 4 | chk | Content checksum | [TESTED] 0xCE449A8E. Low 32 bits of seed-zero XXH64 over the decoded data. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the descriptor, then the one-byte decoded size.
2. [TESTED] Read the three-byte block header. Copy seven bytes and stop reading blocks.
3. [TESTED] Compare the trailer with the low 32 bits of XXH64 over the seven bytes.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] This format can chain independent frames. Their decoded contents are concatenated. Skippable frames carry metadata that readers can skip by its length.
- [SOURCE 1] The maximum block size is the smaller of the window size and 128 KiB. The single-segment flag omits the Window Descriptor and uses the content size as the window size.
- [TESTED] The sample maps one raw block. Compressed blocks, run-length blocks and dictionaries do not occur in this fixture.

## Questions and answers

**What identifies an ordinary frame?** [SOURCE 1] Its first four bytes are `28 B5 2F FD`, the little-endian encoding of `0xFD2FB528`.

**How large is the frame header?** [SOURCE 1] It is 2 to 14 bytes after the four-byte magic. The descriptor gives the presence and size of the other fields.

**Why does this frame have a one-byte content size?** [SOURCE 1] The size flag is zero and the single-segment flag is one. That combination stores a one-byte size directly.

**How do I read the block header?** [SOURCE 1] Read three little-endian bytes. Bit 0 marks the last block, bits 1–2 give the block type and bits 3–23 give the block size.

**What does block size count?** [SOURCE 1] For a raw or compressed block it counts the following stored bytes. For an RLE block it gives the number of copies of the one stored byte.

**How is the checksum made?** [SOURCE 1] Hash the decoded content with seed-zero XXH64 and write the low 32 bits in little-endian order.

## Web references

- [SOURCE 1] [RFC 8878, Zstandard](https://www.rfc-editor.org/rfc/rfc8878)
- [SOURCE 2] [xxHash specification](https://raw.githubusercontent.com/Cyan4973/xxHash/dev/doc/xxhash_spec.md)
