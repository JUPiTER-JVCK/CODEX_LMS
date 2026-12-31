# Zstandard

**Summary.** [SOURCE 1] Zstandard stores compressed data in frames. Each frame contains a header, one or more blocks and an optional content checksum. Raw and run-length blocks can appear alongside compressed blocks.

**Extension and MIME type.** [SOURCE 1] `.zst`, `application/zstd`.

**Specification.** [SOURCE 1] RFC 8878, *Zstandard Compression and the application/zstd Media Type*.

**Posters.** [TESTED] `zstd`, `zstd-skip`.

## Structure

[TESTED] The 20-byte frame stores one raw block with seven bytes. The 23-byte frame stores a compressed block with four raw literals and one match sequence. It decodes to 24 bytes. Both frames carry content checksums. Run `python3 docs/anatomy/research/zstd-check.py` to check and emit both samples.

[TESTED] The JSON object has a `samples` list. Each element has `id` (`raw` or `compressed`), `file`, `size`, `hex` and `model`. Each model has its own `fmt`, `err`, `fields`, `groups` and `tour`, with offsets starting at zero.

### Raw frame

<!-- BEGIN GENERATED raw structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Magic | [TESTED] 0xFD2FB528. Identifies a Zstandard frame. |
| 4 | 1 | hdr | Frame header descriptor | [TESTED] 0x24. Selects one segment and a content checksum. |
| 5 | 1 | len | Frame content size | [TESTED] 7 bytes. Total decoded content. |
| 6 | 3 | hdr | Block header | [TESTED] Last block, raw, 7 bytes. Contains the final bit, block type and stored block size. |
| 9 | 7 | dat | Raw data | [TESTED] wave A followed by LF. These bytes are copied to the output. |
| 16 | 4 | chk | Content checksum | [TESTED] 0xCE449A8E. Low 32 bits of seed-zero XXH64 over the decoded data. |
<!-- END GENERATED raw structure -->

### Compressed frame

<!-- BEGIN GENERATED compressed structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Magic | [TESTED] 0xFD2FB528. Identifies a Zstandard frame. |
| 4 | 1 | hdr | Frame header descriptor | [TESTED] 0x24. Selects one segment and a content checksum. |
| 5 | 1 | len | Frame content size | [TESTED] 24 bytes. Total decoded content. |
| 6 | 3 | hdr | Block header | [TESTED] Last block, compressed, 10 bytes. Contains the final bit, block type and stored block size. |
| 9 | 1 | hdr | Literals section header | [TESTED] Raw, 4 literals. For this raw format, bit 2 selects the one-byte form and bit 3 already belongs to the size. |
| 10 | 4 | dat | Raw literals | [TESTED] ABCD. Four literal bytes feed the sequence. |
| 14 | 1 | len | Sequence count | [TESTED] 1 sequence. One-byte form for counts below 128. |
| 15 | 1 | hdr | Symbol compression modes | [TESTED] All predefined. Uses the predefined decoding tables for lengths and offsets. |
| 16 | 3 | dat | Sequence bitstream | [TESTED] D3 8E 08. Read backwards. The decoder states, additional values and end bit share bytes and stay in one field. |
| 19 | 4 | chk | Content checksum | [TESTED] 0x84BE3B77. Low 32 bits of seed-zero XXH64 over the decoded data. |
<!-- END GENERATED compressed structure -->

## Reading tour

### Raw frame

<!-- BEGIN GENERATED raw tour -->
1. [TESTED] Read the descriptor, then the one-byte decoded size.
2. [TESTED] Read the three-byte block header. Copy seven bytes and stop reading blocks.
3. [TESTED] Compare the trailer with the low 32 bits of XXH64 over the decoded bytes.
<!-- END GENERATED raw tour -->

### Compressed frame

<!-- BEGIN GENERATED compressed tour -->
1. [TESTED] Read the descriptor, then the one-byte decoded size.
2. [TESTED] Read the block header and use its size to bound both sections.
3. [TESTED] Read the one-byte literals header and take four raw literals.
4. [TESTED] Read the count and modes, then read the bitstream backwards. The sequence copies four literals and repeats their pattern with a match.
5. [TESTED] Compare the trailer with the low 32 bits of XXH64 over the decoded bytes.
<!-- END GENERATED compressed tour -->

## Limits

- [SOURCE 1] This format can chain independent frames. Their decoded contents are concatenated. Skippable frames carry metadata that readers can skip by its length.
- [SOURCE 1] The maximum block size is the smaller of the window size and 128 KiB. The single-segment flag omits the Window Descriptor and uses the content size as the window size.
- [TESTED] The samples map one raw and one compressed block. The compressed literals are stored raw. The reverse sequence bitstream stays together because the decoder states, additional values and end bit share bytes.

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
