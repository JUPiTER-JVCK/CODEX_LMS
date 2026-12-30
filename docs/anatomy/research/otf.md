# OpenType with CFF outlines

**Summary.** [SOURCE 1] OpenType stores font information in an sfnt directory and named tables. The `OTTO` flavour carries CFF or CFF2 outlines. [SOURCE 2] The sample uses CFF version 1.

**Extension and MIME type.** [SOURCE 3] `.otf`, `font/otf`.

**Specification.** [SOURCE 1] Microsoft's OpenType font file specification and CFF table definition. [SOURCE 2] Adobe Technical Note 5176 describes the CFF table.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 900-byte CODEX Sample font stores a rectangular missing-glyph outline and a triangular A in CFF charstrings. The checker reads the frozen sfnt directory, family name, CFF indexes and font dates.

Run `python3 docs/anatomy/research/otf-check.py` to emit and check this specimen.

The byte constants were made once from the original rectangle and triangle outlines. FontTools and OpenType Sanitizer are optional additional readers.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | sfnt version | [TESTED] OTTO. Identifies the outline flavour. |
| 4 | 2 | len | Table count | [TESTED] 9. Number of table directory records. |
| 6 | 2 | len | Search range | [TESTED] 128. Sixteen times the largest power of two no greater than the table count. |
| 8 | 2 | len | Entry selector | [TESTED] 3. Base-two logarithm of that power. |
| 10 | 2 | len | Range shift | [TESTED] 16. Directory byte length minus the search range. |
| 12 | 4 | hdr | CFF tag | [TESTED] CFF followed by a space. Identifies the table. |
| 16 | 4 | chk | CFF checksum | [TESTED] 0x837777AF. Sum of padded big-endian words. |
| 20 | 4 | len | CFF offset | [TESTED] Byte 780. Position from the file start. |
| 24 | 4 | len | CFF length | [TESTED] 110 bytes. Table size excluding padding. |
| 28 | 4 | hdr | OS/2 tag | [TESTED] OS/2. Identifies the table. |
| 32 | 4 | chk | OS/2 checksum | [TESTED] 0x452143D1. Sum of padded big-endian words. |
| 36 | 4 | len | OS/2 offset | [TESTED] Byte 256. Position from the file start. |
| 40 | 4 | len | OS/2 length | [TESTED] 96 bytes. Table size excluding padding. |
| 44 | 4 | hdr | cmap tag | [TESTED] cmap. Identifies the table. |
| 48 | 4 | chk | cmap checksum | [TESTED] 0x000C0094. Sum of padded big-endian words. |
| 52 | 4 | len | cmap offset | [TESTED] Byte 696. Position from the file start. |
| 56 | 4 | len | cmap length | [TESTED] 52 bytes. Table size excluding padding. |
| 60 | 4 | hdr | head tag | [TESTED] head. Identifies the table. |
| 64 | 4 | chk | head checksum | [TESTED] 0x26090F06. Sum of padded big-endian words. |
| 68 | 4 | len | head offset | [TESTED] Byte 156. Position from the file start. |
| 72 | 4 | len | head length | [TESTED] 54 bytes. Table size excluding padding. |
| 76 | 4 | hdr | hhea tag | [TESTED] hhea. Identifies the table. |
| 80 | 4 | chk | hhea checksum | [TESTED] 0x05160160. Sum of padded big-endian words. |
| 84 | 4 | len | hhea offset | [TESTED] Byte 212. Position from the file start. |
| 88 | 4 | len | hhea length | [TESTED] 36 bytes. Table size excluding padding. |
| 92 | 4 | hdr | hmtx tag | [TESTED] hmtx. Identifies the table. |
| 96 | 4 | chk | hmtx checksum | [TESTED] 0x02260032. Sum of padded big-endian words. |
| 100 | 4 | len | hmtx offset | [TESTED] Byte 892. Position from the file start. |
| 104 | 4 | len | hmtx length | [TESTED] 6 bytes. Table size excluding padding. |
| 108 | 4 | hdr | maxp tag | [TESTED] maxp. Identifies the table. |
| 112 | 4 | chk | maxp checksum | [TESTED] 0x00025000. Sum of padded big-endian words. |
| 116 | 4 | len | maxp offset | [TESTED] Byte 248. Position from the file start. |
| 120 | 4 | len | maxp length | [TESTED] 6 bytes. Table size excluding padding. |
| 124 | 4 | hdr | name tag | [TESTED] name. Identifies the table. |
| 128 | 4 | chk | name checksum | [TESTED] 0xB2CD719F. Sum of padded big-endian words. |
| 132 | 4 | len | name offset | [TESTED] Byte 352. Position from the file start. |
| 136 | 4 | len | name length | [TESTED] 342 bytes. Table size excluding padding. |
| 140 | 4 | hdr | post tag | [TESTED] post. Identifies the table. |
| 144 | 4 | chk | post checksum | [TESTED] 0x00030000. Sum of padded big-endian words. |
| 148 | 4 | len | post offset | [TESTED] Byte 748. Position from the file start. |
| 152 | 4 | len | post length | [TESTED] 32 bytes. Table size excluding padding. |
| 156 | 4 | hdr | Format version | [TESTED] 1. Table version. |
| 160 | 4 | hdr | Font revision | [TESTED] 1. Revision of the generated font. |
| 164 | 4 | chk | Whole-font adjustment | [TESTED] 0x9562BF2B. Makes the entire font sum to 0xB1B0AFBA. |
| 168 | 4 | sig | head magic | [TESTED] 0x5F0F3CF5. Required magic number. |
| 172 | 2 | hdr | Font flags | [TESTED] 0x0003. Properties of the outline and layout. |
| 174 | 2 | len | Units per em | [TESTED] 1000. Design units per em. |
| 176 | 8 | hdr | Creation time | [TESTED] 2024-05-31 11:33:20 UTC. Seconds since 1904-01-01. |
| 184 | 8 | hdr | Modification time | [TESTED] 2024-05-31 11:33:20 UTC. Seconds since 1904-01-01. |
| 192 | 2 | hdr | Minimum X | [TESTED] 50. Left bound in design units. |
| 194 | 2 | hdr | Minimum Y | [TESTED] 0. Bottom bound in design units. |
| 196 | 2 | hdr | Maximum X | [TESTED] 450. Right bound in design units. |
| 198 | 2 | hdr | Maximum Y | [TESTED] 550. Top bound in design units. |
| 200 | 2 | hdr | Macintosh style | [TESTED] 0x0000. Style selections. |
| 202 | 2 | len | Lowest recommended PPEM | [TESTED] 3. Smallest recommended pixels per em. |
| 204 | 2 | hdr | Font direction hint | [TESTED] 2. Deprecated direction hint. |
| 206 | 2 | hdr | loca offset form | [TESTED] 0. Zero selects short offsets where loca is present. |
| 208 | 2 | hdr | Glyph data format | [TESTED] 0. Zero is the current glyph data format. |
| 210 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 212 | 36 | dat | hhea data | [TESTED] 36 bytes. Horizontal layout metrics. |
| 248 | 6 | dat | maxp data | [TESTED] 6 bytes. Glyph count and, for TrueType outlines, interpreter limits. |
| 254 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 256 | 96 | dat | OS/2 data | [TESTED] 96 bytes. Metrics, character coverage and font classification. |
| 352 | 342 | str | Font family | [TESTED] CODEX Sample. Font names in platform-specific string encodings. |
| 694 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 696 | 52 | dat | cmap data | [TESTED] 52 bytes. Maps character codes to glyph IDs. |
| 748 | 32 | dat | post data | [TESTED] 32 bytes. PostScript metrics and optional glyph names. |
| 780 | 1 | hdr | CFF major version | [TESTED] 1. CFF major version number. |
| 781 | 1 | hdr | CFF minor version | [TESTED] 0. CFF minor version number. |
| 782 | 1 | hdr | CFF header size | [TESTED] 4. Offset of the Name INDEX relative to CFF. |
| 783 | 1 | hdr | CFF offset size | [TESTED] 1. Offset width in bytes. |
| 784 | 2 | len | Name INDEX count | [TESTED] 1. Number of objects in this INDEX. |
| 786 | 1 | len | Name INDEX offset width | [TESTED] 1 bytes. Width of INDEX offsets. |
| 787 | 1 | len | Name INDEX offset 0 | [TESTED] 1. One-based position in the object data. |
| 788 | 1 | len | Name INDEX offset 1 | [TESTED] 20. One-based position in the object data. |
| 789 | 19 | dat | Name INDEX objects | [TESTED] 19 bytes. Object data addressed by the offsets. |
| 808 | 2 | len | Top DICT INDEX count | [TESTED] 1. Number of objects in this INDEX. |
| 810 | 1 | len | Top DICT INDEX offset width | [TESTED] 1 bytes. Width of INDEX offsets. |
| 811 | 1 | len | Top DICT INDEX offset 0 | [TESTED] 1. One-based position in the object data. |
| 812 | 1 | len | Top DICT INDEX offset 1 | [TESTED] 25. One-based position in the object data. |
| 813 | 24 | dat | Top DICT INDEX objects | [TESTED] 24 bytes. Object data addressed by the offsets. |
| 837 | 2 | len | String INDEX count | [TESTED] 1. Number of objects in this INDEX. |
| 839 | 1 | len | String INDEX offset width | [TESTED] 1 bytes. Width of INDEX offsets. |
| 840 | 1 | len | String INDEX offset 0 | [TESTED] 1. One-based position in the object data. |
| 841 | 1 | len | String INDEX offset 1 | [TESTED] 13. One-based position in the object data. |
| 842 | 12 | dat | String INDEX objects | [TESTED] 12 bytes. Object data addressed by the offsets. |
| 854 | 2 | len | Global Subr INDEX count | [TESTED] 0. Number of objects in this INDEX. |
| 856 | 34 | dat | Remaining CFF data | [TESTED] 34 bytes. Top DICT addresses these structures, including the CharStrings INDEX. |
| 890 | 2 | gap | Table alignment | [TESTED] 2 zero bytes. Aligns the next table. |
| 892 | 6 | dat | hmtx data | [TESTED] 6 bytes. Per-glyph advance widths and left side bearings. |
| 898 | 2 | gap | Final table padding | [TESTED] 2 zero bytes. Rounds the file to a whole word. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the outline flavour and the number of table records.
2. [TESTED] Find table offsets, lengths and checksums in the directory.
3. [TESTED] Find the whole-font checksum adjustment in head.
4. [TESTED] Find the original glyph programs in CFF.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] OpenType also supports TrueType outlines, which use the `0x00010000` flavour. This sample uses `OTTO` and the `CFF ` table. [TESTED]
- [SOURCE 2] A CFF INDEX uses a count and one-based offsets into object data. A zero count omits the offset list.
- [TESTED] The map separates the CFF header and first INDEX structures. Later data, including the CharStrings INDEX, stays together.

## Questions and answers

**What is the signature of this font?** [TESTED] Its sfnt version bytes spell `OTTO`.

**What does CFF contain?** [SOURCE 2] Compact data for names, dictionaries, subroutines and glyph descriptions. The glyph descriptions are charstrings.

**What does a CFF INDEX offset point to?** [SOURCE 2] A one-based position relative to the object data. The last offset gives the end of the objects.

**Where is the Unicode mapping?** [SOURCE 1] In the sfnt `cmap` table. [TESTED] In the fixture, U+0041 maps to the triangular A.

**Which checksums does the checker verify?** [TESTED] It recomputes the sfnt table checksums and the complete font word sum. FontTools and OpenType Sanitizer then check the font and its structure independently of the map.

## Web references

- [SOURCE 1] [Microsoft OpenType font files](https://learn.microsoft.com/en-us/typography/opentype/spec/otff) and [CFF table](https://learn.microsoft.com/en-us/typography/opentype/spec/cff)
- [SOURCE 2] [Adobe Technical Note 5176, Compact Font Format](https://adobe-type-tools.github.io/font-tech-notes/pdfs/5176.CFF.pdf)
- [SOURCE 3] [RFC 8081, font media types](https://www.rfc-editor.org/rfc/rfc8081)
