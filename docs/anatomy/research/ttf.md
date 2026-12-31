# TrueType

**Summary.** [SOURCE 1] A TrueType-outline sfnt font contains a directory of named tables. [SOURCE 2] The `glyf` table stores outlines and `loca` gives the outline offsets in glyph order.

**Extension and MIME type.** [SOURCE 3] `.ttf`, `font/ttf`.

**Specification.** [SOURCE 1] Microsoft's OpenType font file specification for the sfnt wrapper. [SOURCE 2] Its `glyf` and `loca` table specifications describe the outlines and offsets.

**Posters.** [TESTED] `ttf-loca1`, `ttf-loca2`.

## Structure

[TESTED] The 896-byte CODEX Sample font uses two original, unhinted contours. Glyph zero is a rectangle for the missing-glyph outline. U+0041 maps to a triangle. The checker reads the frozen sfnt directory, name table, outline records and creation and modification dates.

Run `python3 docs/anatomy/research/ttf-check.py` to emit and check this specimen.

The byte constants were made once from the original rectangle and triangle outlines. FontTools and OpenType Sanitizer are optional additional readers.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | sfnt version | [TESTED] 0x00010000. Identifies the outline flavour. |
| 4 | 2 | len | Table count | [TESTED] 10. Number of table directory records. |
| 6 | 2 | len | Search range | [TESTED] 128. Sixteen times the largest power of two no greater than the table count. |
| 8 | 2 | len | Entry selector | [TESTED] 3. Base-two logarithm of that power. |
| 10 | 2 | len | Range shift | [TESTED] 32. Directory byte length minus the search range. |
| 12 | 4 | hdr | OS/2 tag | [TESTED] OS/2. Identifies the table. |
| 16 | 4 | chk | OS/2 checksum | [TESTED] 0x452143D1. Sum of padded big-endian words. |
| 20 | 4 | len | OS/2 offset | [TESTED] Byte 296. Position from the file start. |
| 24 | 4 | len | OS/2 length | [TESTED] 96 bytes. Table size excluding padding. |
| 28 | 4 | hdr | cmap tag | [TESTED] cmap. Identifies the table. |
| 32 | 4 | chk | cmap checksum | [TESTED] 0x000C0094. Sum of padded big-endian words. |
| 36 | 4 | len | cmap offset | [TESTED] Byte 400. Position from the file start. |
| 40 | 4 | len | cmap length | [TESTED] 52 bytes. Table size excluding padding. |
| 44 | 4 | hdr | glyf tag | [TESTED] glyf. Identifies the table. |
| 48 | 4 | chk | glyf checksum | [TESTED] 0xF4BCA475. Sum of padded big-endian words. |
| 52 | 4 | len | glyf offset | [TESTED] Byte 460. Position from the file start. |
| 56 | 4 | len | glyf length | [TESTED] 50 bytes. Table size excluding padding. |
| 60 | 4 | hdr | head tag | [TESTED] head. Identifies the table. |
| 64 | 4 | chk | head checksum | [TESTED] 0x26090F06. Sum of padded big-endian words. |
| 68 | 4 | len | head offset | [TESTED] Byte 172. Position from the file start. |
| 72 | 4 | len | head length | [TESTED] 54 bytes. Table size excluding padding. |
| 76 | 4 | hdr | hhea tag | [TESTED] hhea. Identifies the table. |
| 80 | 4 | chk | hhea checksum | [TESTED] 0x05160160. Sum of padded big-endian words. |
| 84 | 4 | len | hhea offset | [TESTED] Byte 228. Position from the file start. |
| 88 | 4 | len | hhea length | [TESTED] 36 bytes. Table size excluding padding. |
| 92 | 4 | hdr | hmtx tag | [TESTED] hmtx. Identifies the table. |
| 96 | 4 | chk | hmtx checksum | [TESTED] 0x02260032. Sum of padded big-endian words. |
| 100 | 4 | len | hmtx offset | [TESTED] Byte 392. Position from the file start. |
| 104 | 4 | len | hmtx length | [TESTED] 6 bytes. Table size excluding padding. |
| 108 | 4 | hdr | loca tag | [TESTED] loca. Identifies the table. |
| 112 | 4 | chk | loca checksum | [TESTED] 0x0019000D. Sum of padded big-endian words. |
| 116 | 4 | len | loca offset | [TESTED] Byte 452. Position from the file start. |
| 120 | 4 | len | loca length | [TESTED] 6 bytes. Table size excluding padding. |
| 124 | 4 | hdr | maxp tag | [TESTED] maxp. Identifies the table. |
| 128 | 4 | chk | maxp checksum | [TESTED] 0x00040006. Sum of padded big-endian words. |
| 132 | 4 | len | maxp offset | [TESTED] Byte 264. Position from the file start. |
| 136 | 4 | len | maxp length | [TESTED] 32 bytes. Table size excluding padding. |
| 140 | 4 | hdr | name tag | [TESTED] name. Identifies the table. |
| 144 | 4 | chk | name checksum | [TESTED] 0xB2CD719F. Sum of padded big-endian words. |
| 148 | 4 | len | name offset | [TESTED] Byte 512. Position from the file start. |
| 152 | 4 | len | name length | [TESTED] 342 bytes. Table size excluding padding. |
| 156 | 4 | hdr | post tag | [TESTED] post. Identifies the table. |
| 160 | 4 | chk | post checksum | [TESTED] 0x00280000. Sum of padded big-endian words. |
| 164 | 4 | len | post offset | [TESTED] Byte 856. Position from the file start. |
| 168 | 4 | len | post length | [TESTED] 38 bytes. Table size excluding padding. |
| 172 | 4 | hdr | Format version | [TESTED] 1. Table version. |
| 176 | 4 | hdr | Font revision | [TESTED] 1. Revision of the generated font. |
| 180 | 4 | chk | Whole-font adjustment | [TESTED] 0x7115C45B. Makes the entire font sum to 0xB1B0AFBA. |
| 184 | 4 | sig | head magic | [TESTED] 0x5F0F3CF5. Required magic number. |
| 188 | 2 | hdr | Font flags | [TESTED] 0x0003. Properties of the outline and layout. |
| 190 | 2 | len | Units per em | [TESTED] 1000. Design units per em. |
| 192 | 8 | hdr | Creation time | [TESTED] 2024-05-31 11:33:20 UTC. Seconds since 1904-01-01. |
| 200 | 8 | hdr | Modification time | [TESTED] 2024-05-31 11:33:20 UTC. Seconds since 1904-01-01. |
| 208 | 2 | hdr | Minimum X | [TESTED] 50. Left bound in design units. |
| 210 | 2 | hdr | Minimum Y | [TESTED] 0. Bottom bound in design units. |
| 212 | 2 | hdr | Maximum X | [TESTED] 450. Right bound in design units. |
| 214 | 2 | hdr | Maximum Y | [TESTED] 550. Top bound in design units. |
| 216 | 2 | hdr | Macintosh style | [TESTED] 0x0000. Style selections. |
| 218 | 2 | len | Lowest recommended PPEM | [TESTED] 3. Smallest recommended pixels per em. |
| 220 | 2 | hdr | Font direction hint | [TESTED] 2. Deprecated direction hint. |
| 222 | 2 | hdr | loca offset form | [TESTED] 0. Zero selects short offsets where loca is present. |
| 224 | 2 | hdr | Glyph data format | [TESTED] 0. Zero is the current glyph data format. |
| 226 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 228 | 36 | dat | hhea data | [TESTED] 36 bytes. Horizontal layout metrics. |
| 264 | 32 | dat | maxp data | [TESTED] 32 bytes. Glyph count and, for TrueType outlines, interpreter limits. |
| 296 | 96 | dat | OS/2 data | [TESTED] 96 bytes. Metrics, character coverage and font classification. |
| 392 | 6 | dat | hmtx data | [TESTED] 6 bytes. Per-glyph advance widths and left side bearings. |
| 398 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 400 | 52 | dat | cmap data | [TESTED] 52 bytes. Maps character codes to glyph IDs. |
| 452 | 2 | len | Glyph 0 offset | [TESTED] Byte 0 in glyf. Short form stores half the byte offset. |
| 454 | 2 | len | Glyph 1 offset | [TESTED] Byte 26 in glyf. Short form stores half the byte offset. |
| 456 | 2 | len | End of glyph data | [TESTED] Byte 50 in glyf. Short form stores half the byte offset. |
| 458 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 460 | 2 | len | Glyph 0 contours | [TESTED] 1 contour. Positive count indicates a simple glyph. |
| 462 | 2 | hdr | Glyph 0 Minimum X | [TESTED] 50. Glyph bound in design units. |
| 464 | 2 | hdr | Glyph 0 Minimum Y | [TESTED] 0. Glyph bound in design units. |
| 466 | 2 | hdr | Glyph 0 Maximum X | [TESTED] 450. Glyph bound in design units. |
| 468 | 2 | hdr | Glyph 0 Maximum Y | [TESTED] 500. Glyph bound in design units. |
| 470 | 2 | len | Glyph 0 endpoint | [TESTED] Point 3. Last point index of the contour. |
| 472 | 2 | len | Glyph 0 instruction count | [TESTED] 0 bytes. The outline has no hints. |
| 474 | 1 | hdr | Glyph 0 point 0 flags | [TESTED] 0x33. Controls the point and delta encodings. |
| 475 | 1 | hdr | Glyph 0 point 1 flags | [TESTED] 0x21. Controls the point and delta encodings. |
| 476 | 1 | hdr | Glyph 0 point 2 flags | [TESTED] 0x11. Controls the point and delta encodings. |
| 477 | 1 | hdr | Glyph 0 point 3 flags | [TESTED] 0x21. Controls the point and delta encodings. |
| 478 | 1 | dat | Glyph 0 point 0 X delta | [TESTED] 50. Difference from the previous point on this axis. |
| 479 | 2 | dat | Glyph 0 point 1 X delta | [TESTED] 400. Difference from the previous point on this axis. |
| 481 | 2 | dat | Glyph 0 point 3 X delta | [TESTED] -400. Difference from the previous point on this axis. |
| 483 | 2 | dat | Glyph 0 point 2 Y delta | [TESTED] 500. Difference from the previous point on this axis. |
| 485 | 1 | gap | Glyph 0 padding | [TESTED] 1 zero byte. Aligns the next glyph offset. |
| 486 | 2 | len | Glyph 1 contours | [TESTED] 1 contour. Positive count indicates a simple glyph. |
| 488 | 2 | hdr | Glyph 1 Minimum X | [TESTED] 50. Glyph bound in design units. |
| 490 | 2 | hdr | Glyph 1 Minimum Y | [TESTED] 0. Glyph bound in design units. |
| 492 | 2 | hdr | Glyph 1 Maximum X | [TESTED] 450. Glyph bound in design units. |
| 494 | 2 | hdr | Glyph 1 Maximum Y | [TESTED] 550. Glyph bound in design units. |
| 496 | 2 | len | Glyph 1 endpoint | [TESTED] Point 2. Last point index of the contour. |
| 498 | 2 | len | Glyph 1 instruction count | [TESTED] 0 bytes. The outline has no hints. |
| 500 | 1 | hdr | Glyph 1 point 0 flags | [TESTED] 0x33. Controls the point and delta encodings. |
| 501 | 1 | hdr | Glyph 1 point 1 flags | [TESTED] 0x21. Controls the point and delta encodings. |
| 502 | 1 | hdr | Glyph 1 point 2 flags | [TESTED] 0x03. Controls the point and delta encodings. |
| 503 | 1 | dat | Glyph 1 point 0 X delta | [TESTED] 50. Difference from the previous point on this axis. |
| 504 | 2 | dat | Glyph 1 point 1 X delta | [TESTED] 400. Difference from the previous point on this axis. |
| 506 | 1 | dat | Glyph 1 point 2 X delta | [TESTED] -200. Difference from the previous point on this axis. |
| 507 | 2 | dat | Glyph 1 point 2 Y delta | [TESTED] 550. Difference from the previous point on this axis. |
| 509 | 1 | gap | Glyph 1 padding | [TESTED] 1 zero byte. Aligns the next glyph offset. |
| 510 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 512 | 342 | str | Font family | [TESTED] CODEX Sample. Font names in platform-specific string encodings. |
| 854 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 856 | 38 | dat | post data | [TESTED] 38 bytes. PostScript metrics and optional glyph names. |
| 894 | 2 | gap | Final table padding | [TESTED] 2 zero bytes. Rounds the file to a whole word. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the outline flavour and the number of table records.
2. [TESTED] Find table offsets, lengths and checksums in the directory.
3. [TESTED] Find the whole-font checksum adjustment in head.
4. [TESTED] Read the short offsets to the two glyphs and the end offset.
5. [TESTED] Use those offsets to find the outline records.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 2] A `glyf` record may describe simple contours or a composite built from other glyphs. [TESTED] Both outlines here are simple and have no instructions.
- [SOURCE 2] `head.indexToLocFormat` selects short or long `loca` entries. [TESTED] The sample uses the short form.
- [TESTED] The sheet maps the directory, `head`, `loca` and contour records in detail. Other tables are shown as complete regions.

## Questions and answers

**What identifies the directory here?** [SOURCE 1] The sfnt version is `0x00010000` for the TrueType outlines in an OpenType font.

**What does a directory entry hold?** [SOURCE 1] The table's four-byte tag, checksum, file offset and unpadded byte length.

**How do I find a glyph?** [SOURCE 2] Use its ID to read two consecutive entries in `loca`. Their difference gives its extent in `glyf`. Short offsets are stored divided by two.

**How are the simple outline points encoded?** [SOURCE 2] End-point indexes divide points into contours. Flags select on-curve status and the encoding of X and Y differences.

**How is the font checksum adjusted?** [SOURCE 1] Zero `head.checkSumAdjustment`, sum the font as big-endian 32-bit words and subtract that sum from `0xB1B0AFBA`. Store the result in `head`.

**Where did these outlines come from?** [TESTED] The checker draws both of them from hard-coded points without loading an existing font.

## Web references

- [SOURCE 1] [Microsoft OpenType font file specification](https://learn.microsoft.com/en-us/typography/opentype/spec/otff)
- [SOURCE 2] [Microsoft glyf table](https://learn.microsoft.com/en-us/typography/opentype/spec/glyf) and [loca table](https://learn.microsoft.com/en-us/typography/opentype/spec/loca)
- [SOURCE 3] [RFC 8081, font media types](https://www.rfc-editor.org/rfc/rfc8081)
