# bzip2

**Summary.** [SOURCE 1] A bzip2 stream stores compressed blocks. It uses the Burrows–Wheeler transform, which rearranges the data, followed by coding that includes Huffman tables. The stream and each block carry a CRC.

**Extension and MIME type.** [SOURCE 3] `.bz2`, commonly `application/x-bzip2`.

**Specification.** No standalone normative specification was used. [SOURCE 1] The reference encoder and its CRC definitions describe the bytes used here. [SOURCE 2] The bzip2 manual describes the size setting and use of the command.

**Posters.** [TESTED] `bz2`.

## Structure

[TESTED] The 50-byte sample contains one block encoding seven text bytes. Run `python3 docs/anatomy/research/bz2-check.py`. Python's `bz2` makes and opens the stream. The checker recomputes both CRCs, then compares output from the `bzip2` command. Byte 39 is shared by the block and end marker. The map describes bit boundaries inside whole-byte fields.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 3 | sig | Stream signature | [TESTED] BZh. Identifies a bzip2 stream. |
| 3 | 1 | len | Block size digit | [TESTED] 1 (100,000-byte size setting). ASCII size digit. |
| 4 | 6 | sig | Block marker | [TESTED] 0x314159265359. Starts the first block. |
| 10 | 4 | chk | Block CRC | [TESTED] 0xA79EF3B4. CRC-32/BZIP2 over the decoded block. |
| 14 | 4 | hdr | Block flags, BWT pointer and start of bitmap | [TESTED] Randomised 0, original pointer 6. The randomisation bit, 24-bit pointer and first seven bits of the in-use group bitmap share these bytes. |
| 18 | 21 | dat | Compressed block body | [TESTED] In-use map, Huffman tables and coded symbols. Starts with the rest of the group bitmap. The body boundaries within these bytes are bit positions. |
| 39 | 1 | dat | Shared block and end-marker byte | [TESTED] 0x78. The high five bits end the block. The low three begin the 48-bit end marker. |
| 40 | 5 | sig | Middle of end marker | [TESTED] BB 92 29 C2 84. Forty consecutive bits within the end marker. |
| 45 | 1 | hdr | Shared marker and CRC byte | [TESTED] 0x85. The high five bits finish the marker. The low three start the stream CRC. |
| 46 | 3 | chk | Middle of stream CRC | [TESTED] 3C F7 9D. The 24 CRC bits between the two shared bytes. |
| 49 | 1 | hdr | Shared CRC and padding byte | [TESTED] 0xA0. The high five bits finish the CRC. Three zero bits pad the final byte. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read BZh and the size digit.
2. [TESTED] Read the marker and block CRC. The flags, map and coded data follow without alignment between bit fields.
3. [TESTED] The end marker begins in the low three bits of byte 39. Reassemble it and the stream CRC before checking the final padding.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 2] The header digit sets a block size from 100,000 to 900,000 bytes, in 100,000-byte steps. Actual blocks may be smaller.
- [SOURCE 1] The stream CRC starts at zero. For every block, rotate the accumulator left one bit and XOR the block CRC into it.
- [TESTED] The map covers this one stream and does not expand the Huffman-coded symbols. It follows the bits across byte boundaries.

## Questions and answers

**What starts this stream?** [SOURCE 1] `BZh` and a size digit. [TESTED] This sample has `BZh1`.

**What separates the blocks?** [SOURCE 1] Each block begins with the 48-bit marker `0x314159265359`. The end-of-stream marker is `0x177245385090`. These are bit patterns and may start inside a byte.

**What is the block CRC calculated over?** [SOURCE 1] It checks the original block bytes. The reference CRC uses an all-ones initial state and complements the result.

**What does the block pointer refer to?** [SOURCE 1] The 24-bit original pointer identifies the original ordering within the Burrows–Wheeler transform. The legacy randomisation bit precedes it.

**What does the in-use bitmap describe?** [SOURCE 1] Its group bits say which groups of 16 byte values are present. A second set of bits for each present group identifies the values in use.

**Why do the two CRCs match here?** [TESTED] There is one block, so the first rotate-and-XOR step combines zero with that block CRC.

## Web references

- [SOURCE 1] [bzip2 reference encoder](https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=compress.c;hb=HEAD), [CRC definitions](https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=bzlib_private.h;hb=HEAD) and [CRC table](https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=crctable.c;hb=HEAD)
- [SOURCE 2] [bzip2 reference manual](https://sourceware.org/git/?p=bzip2.git;a=blob_plain;f=manual.xml;hb=HEAD)
- [SOURCE 3] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
