# WOFF 1.0

**Summary.** [SOURCE 1] WOFF 1.0 packages an sfnt font for delivery on the web. Its directory identifies each table, its stored and original lengths and its checksum.

**Extension and MIME type.** [SOURCE 2] `.woff`, `font/woff`.

**Specification.** [SOURCE 1] W3C *WOFF File Format 1.0* Recommendation.

**Posters.** [TESTED] `woff`.

## Structure

[TESTED] The 712-byte WOFF 1.0 fixture wraps CODEX Sample. It contains stored and zlib-compressed tables. The checker decodes them and compares each with the corresponding table in the frozen TrueType sample.

Run `python3 docs/anatomy/research/woff-check.py` to emit and check this specimen.

The byte constants were made once from the original rectangle and triangle outlines. FontTools and OpenType Sanitizer are optional additional readers.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Signature | [TESTED] wOFF. Identifies WOFF 1.0. |
| 4 | 4 | hdr | sfnt flavour | [TESTED] 0x00010000. The wrapped font uses TrueType outlines. |
| 8 | 4 | len | File length | [TESTED] 712 bytes. Total length of this WOFF. |
| 12 | 2 | len | Table count | [TESTED] 10 tables. Number of directory records. |
| 14 | 2 | hdr | Reserved | [TESTED] 0. Required zero value. |
| 16 | 4 | len | Total sfnt size | [TESTED] 896 bytes. Size of the reconstructed sfnt. |
| 20 | 2 | hdr | Major version | [TESTED] 1. Major version of the WOFF file. |
| 22 | 2 | hdr | Minor version | [TESTED] 0. Minor version of the WOFF file. |
| 24 | 4 | len | Metadata offset | [TESTED] 0. There is no metadata block. |
| 28 | 4 | len | Metadata stored size | [TESTED] 0 bytes. There is no metadata block. |
| 32 | 4 | len | Metadata decoded size | [TESTED] 0 bytes. There is no metadata block. |
| 36 | 4 | len | Private data offset | [TESTED] 0. There is no private data block. |
| 40 | 4 | len | Private data size | [TESTED] 0 bytes. There is no private data block. |
| 44 | 4 | hdr | OS/2 tag | [TESTED] OS/2. Identifies the table. |
| 48 | 4 | len | OS/2 offset | [TESTED] Byte 356. Offset within WOFF. |
| 52 | 4 | len | OS/2 stored size | [TESTED] 46 bytes. Stored length before padding. |
| 56 | 4 | len | OS/2 original size | [TESTED] 96 bytes. Decoded table length. |
| 60 | 4 | chk | OS/2 original checksum | [TESTED] 0x452143D1. Checksum of the reconstructed table. |
| 64 | 4 | hdr | cmap tag | [TESTED] cmap. Identifies the table. |
| 68 | 4 | len | cmap offset | [TESTED] Byte 412. Offset within WOFF. |
| 72 | 4 | len | cmap stored size | [TESTED] 41 bytes. Stored length before padding. |
| 76 | 4 | len | cmap original size | [TESTED] 52 bytes. Decoded table length. |
| 80 | 4 | chk | cmap original checksum | [TESTED] 0x000C0094. Checksum of the reconstructed table. |
| 84 | 4 | hdr | glyf tag | [TESTED] glyf. Identifies the table. |
| 88 | 4 | len | glyf offset | [TESTED] Byte 464. Offset within WOFF. |
| 92 | 4 | len | glyf stored size | [TESTED] 47 bytes. Stored length before padding. |
| 96 | 4 | len | glyf original size | [TESTED] 50 bytes. Decoded table length. |
| 100 | 4 | chk | glyf original checksum | [TESTED] 0xF4BCA475. Checksum of the reconstructed table. |
| 104 | 4 | hdr | head tag | [TESTED] head. Identifies the table. |
| 108 | 4 | len | head offset | [TESTED] Byte 244. Offset within WOFF. |
| 112 | 4 | len | head stored size | [TESTED] 54 bytes. Stored length before padding. |
| 116 | 4 | len | head original size | [TESTED] 54 bytes. Decoded table length. |
| 120 | 4 | chk | head original checksum | [TESTED] 0x26090F06. Checksum of the reconstructed table. |
| 124 | 4 | hdr | hhea tag | [TESTED] hhea. Identifies the table. |
| 128 | 4 | len | hhea offset | [TESTED] Byte 300. Offset within WOFF. |
| 132 | 4 | len | hhea stored size | [TESTED] 32 bytes. Stored length before padding. |
| 136 | 4 | len | hhea original size | [TESTED] 36 bytes. Decoded table length. |
| 140 | 4 | chk | hhea original checksum | [TESTED] 0x05160160. Checksum of the reconstructed table. |
| 144 | 4 | hdr | hmtx tag | [TESTED] hmtx. Identifies the table. |
| 148 | 4 | len | hmtx offset | [TESTED] Byte 404. Offset within WOFF. |
| 152 | 4 | len | hmtx stored size | [TESTED] 6 bytes. Stored length before padding. |
| 156 | 4 | len | hmtx original size | [TESTED] 6 bytes. Decoded table length. |
| 160 | 4 | chk | hmtx original checksum | [TESTED] 0x02260032. Checksum of the reconstructed table. |
| 164 | 4 | hdr | loca tag | [TESTED] loca. Identifies the table. |
| 168 | 4 | len | loca offset | [TESTED] Byte 456. Offset within WOFF. |
| 172 | 4 | len | loca stored size | [TESTED] 6 bytes. Stored length before padding. |
| 176 | 4 | len | loca original size | [TESTED] 6 bytes. Decoded table length. |
| 180 | 4 | chk | loca original checksum | [TESTED] 0x0019000D. Checksum of the reconstructed table. |
| 184 | 4 | hdr | maxp tag | [TESTED] maxp. Identifies the table. |
| 188 | 4 | len | maxp offset | [TESTED] Byte 332. Offset within WOFF. |
| 192 | 4 | len | maxp stored size | [TESTED] 22 bytes. Stored length before padding. |
| 196 | 4 | len | maxp original size | [TESTED] 32 bytes. Decoded table length. |
| 200 | 4 | chk | maxp original checksum | [TESTED] 0x00040006. Checksum of the reconstructed table. |
| 204 | 4 | hdr | name tag | [TESTED] name. Identifies the table. |
| 208 | 4 | len | name offset | [TESTED] Byte 512. Offset within WOFF. |
| 212 | 4 | len | name stored size | [TESTED] 181 bytes. Stored length before padding. |
| 216 | 4 | len | name original size | [TESTED] 342 bytes. Decoded table length. |
| 220 | 4 | chk | name original checksum | [TESTED] 0xB2CD719F. Checksum of the reconstructed table. |
| 224 | 4 | hdr | post tag | [TESTED] post. Identifies the table. |
| 228 | 4 | len | post offset | [TESTED] Byte 696. Offset within WOFF. |
| 232 | 4 | len | post stored size | [TESTED] 15 bytes. Stored length before padding. |
| 236 | 4 | len | post original size | [TESTED] 38 bytes. Decoded table length. |
| 240 | 4 | chk | post original checksum | [TESTED] 0x00280000. Checksum of the reconstructed table. |
| 244 | 54 | dat | head bytes | [TESTED] 54 bytes. This table is stored raw. |
| 298 | 2 | gap | Padding | [TESTED] 2 zero bytes. Aligns the next table. |
| 300 | 32 | dat | hhea bytes | [TESTED] 32 bytes. This table uses zlib compression. |
| 332 | 22 | dat | maxp bytes | [TESTED] 22 bytes. This table uses zlib compression. |
| 354 | 2 | gap | Padding | [TESTED] 2 zero bytes. Aligns the next table. |
| 356 | 46 | dat | OS/2 bytes | [TESTED] 46 bytes. This table uses zlib compression. |
| 402 | 2 | gap | Padding | [TESTED] 2 zero bytes. Aligns the next table. |
| 404 | 6 | dat | hmtx bytes | [TESTED] 6 bytes. This table is stored raw. |
| 410 | 2 | gap | Padding | [TESTED] 2 zero bytes. Aligns the next table. |
| 412 | 41 | dat | cmap bytes | [TESTED] 41 bytes. This table uses zlib compression. |
| 453 | 3 | gap | Padding | [TESTED] 3 zero bytes. Aligns the next table. |
| 456 | 6 | dat | loca bytes | [TESTED] 6 bytes. This table is stored raw. |
| 462 | 2 | gap | Padding | [TESTED] 2 zero bytes. Aligns the next table. |
| 464 | 47 | dat | glyf bytes | [TESTED] 47 bytes. This table uses zlib compression. |
| 511 | 1 | gap | Padding | [TESTED] 1 zero byte. Aligns the next table. |
| 512 | 181 | dat | name bytes | [TESTED] CODEX Sample. This table uses zlib compression. |
| 693 | 3 | gap | Padding | [TESTED] 3 zero bytes. Aligns the next table. |
| 696 | 15 | dat | post bytes | [TESTED] 15 bytes. This table uses zlib compression. |
| 711 | 1 | gap | Final padding | [TESTED] 1 zero byte. Rounds the file to four bytes. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the flavour and the reconstructed sfnt size.
2. [TESTED] Compare the stored and original lengths to tell which tables use zlib.
3. [TESTED] Decode the name table and compare its original checksum.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Each compressed table uses its own zlib stream. A table is stored without compression when compression would not save space.
- [SOURCE 1] Optional extended metadata and private data can follow the font data. [TESTED] This file has neither.
- [TESTED] The map follows the wrapper and stored table regions. It does not map the individual fields inside each decoded table.

## Questions and answers

**What identifies a WOFF 1.0 file?** [SOURCE 1] `wOFF` in the first four bytes.

**How do I spot a compressed table?** [SOURCE 1] Its stored size is smaller than its original size. If those sizes are equal, its bytes are stored directly.

**How is the original table checked?** [SOURCE 1] The directory lists the sfnt checksum of the decoded table. For `head`, the calculation treats the adjustment field as zero.

**Does a compressed table have a second integrity check?** [SOURCE 3] Its zlib stream ends in an Adler-32 of the uncompressed bytes. [TESTED] The checker recomputes it.

**Why do table offsets differ from the original font?** [SOURCE 1] They point into the wrapper, where the directory layout and stored lengths differ.

**What does total sfnt size count?** [SOURCE 1] The reconstructed font's offset table, directory and padded tables.

## Web references

- [SOURCE 1] [W3C WOFF 1.0 Recommendation](https://www.w3.org/TR/WOFF/)
- [SOURCE 2] [RFC 8081, font media types](https://www.rfc-editor.org/rfc/rfc8081)
- [SOURCE 3] [RFC 1950, zlib format](https://www.rfc-editor.org/rfc/rfc1950)
