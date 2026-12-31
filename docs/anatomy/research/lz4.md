# LZ4

**Summary.** [SOURCE 1] An LZ4 frame wraps zero or more data blocks. [SOURCE 2] A compressed block describes runs of literal bytes and copies from earlier decoded bytes.

**Extension and MIME type.** [SOURCE 3] `.lz4`, commonly `application/x-lz4`.

**Specification.** [SOURCE 1] LZ4 Frame Format. [SOURCE 2] LZ4 Block Format.

**Posters.** [TESTED] `lz4`.

## Structure

[TESTED] This 44-byte frame decodes to `ABCDABCDABCDhello`. Run `python3 docs/anatomy/research/lz4-check.py` to generate it and its map. The checker replays the match, verifies the three checksums and hands the full frame to liblz4.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Magic | [TESTED] 0x184D2204. Identifies an LZ4 frame. |
| 4 | 1 | hdr | FLG | [TESTED] 0x7C. Selects independent blocks, a content size and both optional checksums. |
| 5 | 1 | hdr | BD | [TESTED] 64 KiB maximum block. Specifies the maximum uncompressed block size. |
| 6 | 8 | len | Content size | [TESTED] 17 bytes. Decoded byte count. |
| 14 | 1 | chk | Header checksum | [TESTED] 0xC5. Bits 8–15 of XXH32 over FLG, BD and content size. |
| 15 | 4 | len | Block size and flag | [TESTED] 13 stored bytes, compressed. The high bit is clear for compressed data. |
| 19 | 1 | dat | First token | [TESTED] 4 literals, 8-byte match. Starts a literal and match sequence. |
| 20 | 4 | dat | First literals | [TESTED] ABCD. Copied directly to the output. |
| 24 | 2 | len | Match offset | [TESTED] 4 bytes back. Copy eight bytes with overlap allowed. |
| 26 | 1 | dat | Final token | [TESTED] 5 literals. Starts the last, literal-only sequence. |
| 27 | 5 | dat | Final literals | [TESTED] hello. Copied directly to the output. |
| 32 | 4 | chk | Block checksum | [TESTED] 0x27812680. XXH32 over the 13 stored block bytes. |
| 36 | 4 | sig | End mark | [TESTED] 0x00000000. A zero block size ends the block stream. |
| 40 | 4 | chk | Content checksum | [TESTED] 0x6D80E51E. XXH32 over all 17 decoded bytes. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the options and the decoded size, then check the frame descriptor.
2. [TESTED] Read the first literals, copy the match four bytes back, then append the final literals.
3. [TESTED] Stop at the zero block size and check the decoded content checksum.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] The size code selects a maximum uncompressed block size of 64 KiB, 256 KiB, 1 MiB or 4 MiB. Block independence determines whether a block may refer to decoded data from earlier blocks.
- [SOURCE 2] The match offset is a two-byte little-endian distance from 1 to 65,535 bytes. The last sequence contains only literals. For this sample the final five bytes are literals and the last match starts 13 bytes before the end of the decoded block. [TESTED]
- [TESTED] This map covers one modern frame with no dictionary. [SOURCE 1] Legacy and skippable frames use different magic values.

## Questions and answers

**What identifies the frame?** [SOURCE 1] The first four bytes are `04 22 4D 18`, the little-endian encoding of `0x184D2204`.

**How does a block say it is stored without compression?** [SOURCE 1] The high bit of its size word is set. The other 31 bits give the number of stored bytes.

**What is a sequence token?** [SOURCE 2] Its high nibble gives the literal length code. The low nibble gives the match length code, with four added for a match. The value 15 in a length code signals extension bytes.

**What does an offset of four mean here?** [TESTED] Start four bytes back from the next output position. The eight-byte match copies `ABCD` twice because the copy can read bytes just written.

**What do the checksums cover?** [SOURCE 1] All use seed-zero XXH32. The header stores bits 8–15 of the descriptor's hash. The optional block checksum covers the stored block bytes. The optional content checksum covers the decoded bytes.

**How does a frame end?** [SOURCE 1] A four-byte zero block size ends it. The content checksum follows if FLG declares one.

## Web references

- [SOURCE 1] [LZ4 Frame Format](https://raw.githubusercontent.com/lz4/lz4/dev/doc/lz4_Frame_format.md)
- [SOURCE 2] [LZ4 Block Format](https://raw.githubusercontent.com/lz4/lz4/dev/doc/lz4_Block_format.md)
- [SOURCE 3] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
- [SOURCE 4] [xxHash specification](https://raw.githubusercontent.com/Cyan4973/xxHash/dev/doc/xxhash_spec.md)
