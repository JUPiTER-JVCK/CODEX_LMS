# WOFF2

**Summary.** [SOURCE 1] WOFF2 packages an sfnt font as a compact directory and one Brotli stream. Some tables can be transformed before compression.

**Extension and MIME type.** [SOURCE 2] `.woff2`, `font/woff2`.

**Specification.** [SOURCE 1] W3C *WOFF File Format 2.0* Recommendation.

**Posters.** [TESTED] `woff2`.

## Structure

[TESTED] The 396-byte WOFF2 fixture wraps CODEX Sample. All tables use null transforms. With a Brotli decoder available, the checker splits the frozen stream into tables and compares them with the TrueType sample.

Run `python3 docs/anatomy/research/woff2-check.py` to emit and check this specimen.

The byte constants were made once from the original rectangle and triangle outlines. FontTools and OpenType Sanitizer are optional additional readers.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Signature | [TESTED] wOF2. Identifies WOFF2. |
| 4 | 4 | hdr | sfnt flavour | [TESTED] 0x00010000. The wrapped font uses TrueType outlines. |
| 8 | 4 | len | File length | [TESTED] 396 bytes. Total length of this WOFF2. |
| 12 | 2 | len | Table count | [TESTED] 10 tables. Number of directory entries. |
| 14 | 2 | hdr | Reserved | [TESTED] 0. Required zero value. |
| 16 | 4 | len | Total sfnt size | [TESTED] 896 bytes. Reconstructed sfnt size for this untransformed fixture. |
| 20 | 4 | len | Compressed size | [TESTED] 327 bytes. Length of the Brotli stream. |
| 24 | 2 | hdr | Major version | [TESTED] 1. Major version of the WOFF file. |
| 26 | 2 | hdr | Minor version | [TESTED] 0. Minor version of the WOFF file. |
| 28 | 4 | len | Metadata offset | [TESTED] 0. There is no metadata block. |
| 32 | 4 | len | Metadata stored size | [TESTED] 0 bytes. There is no metadata block. |
| 36 | 4 | len | Metadata decoded size | [TESTED] 0 bytes. There is no metadata block. |
| 40 | 4 | len | Private data offset | [TESTED] 0. There is no private data block. |
| 44 | 4 | len | Private data size | [TESTED] 0 bytes. There is no private data block. |
| 48 | 1 | hdr | OS/2 flags | [TESTED] 0x06. Known table tag and null transform. |
| 49 | 1 | len | OS/2 original length | [TESTED] 96 bytes. UIntBase128 table length. |
| 50 | 1 | hdr | cmap flags | [TESTED] 0x00. Known table tag and null transform. |
| 51 | 1 | len | cmap original length | [TESTED] 52 bytes. UIntBase128 table length. |
| 52 | 1 | hdr | glyf flags | [TESTED] 0xCA. Known table tag and null transform. |
| 53 | 1 | len | glyf original length | [TESTED] 50 bytes. UIntBase128 table length. |
| 54 | 1 | hdr | head flags | [TESTED] 0x01. Known table tag and null transform. |
| 55 | 1 | len | head original length | [TESTED] 54 bytes. UIntBase128 table length. |
| 56 | 1 | hdr | hhea flags | [TESTED] 0x02. Known table tag and null transform. |
| 57 | 1 | len | hhea original length | [TESTED] 36 bytes. UIntBase128 table length. |
| 58 | 1 | hdr | hmtx flags | [TESTED] 0x03. Known table tag and null transform. |
| 59 | 1 | len | hmtx original length | [TESTED] 6 bytes. UIntBase128 table length. |
| 60 | 1 | hdr | loca flags | [TESTED] 0xCB. Known table tag and null transform. |
| 61 | 1 | len | loca original length | [TESTED] 6 bytes. UIntBase128 table length. |
| 62 | 1 | hdr | maxp flags | [TESTED] 0x04. Known table tag and null transform. |
| 63 | 1 | len | maxp original length | [TESTED] 32 bytes. UIntBase128 table length. |
| 64 | 1 | hdr | name flags | [TESTED] 0x05. Known table tag and null transform. |
| 65 | 2 | len | name original length | [TESTED] 342 bytes. UIntBase128 table length. |
| 67 | 1 | hdr | post flags | [TESTED] 0x07. Known table tag and null transform. |
| 68 | 1 | len | post original length | [TESTED] 38 bytes. UIntBase128 table length. |
| 69 | 327 | dat | Compressed font data | [TESTED] 327 stored bytes. One Brotli stream contains all table bytes in directory order. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the table count and compressed font data size.
2. [TESTED] Decode each tag and variable-length size. All tables use their null transform.
3. [TESTED] Decode one stream and split its output into tables. The name table identifies CODEX Sample.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] WOFF2 can carry collections and transformed tables. [TESTED] This fixture contains a single font and untransformed tables.
- [SOURCE 1] The directory has no per-table sfnt checksum fields. They are calculated when constructing an sfnt font.
- [TESTED] The compressed table data stays in one model field. The stored Brotli bytes cannot be divided into independent, byte-aligned table slices.

## Questions and answers

**What identifies the envelope?** [SOURCE 1] The first four bytes spell `wOF2`.

**How is a table tag encoded?** [SOURCE 1] The low six bits of the flags byte index known tags. Index 63 says that an explicit four-byte tag follows.

**What do the other flag bits describe?** [SOURCE 1] The high two bits give the transform version. The null transform is version 3 for `glyf` and `loca`, and version 0 for other tables.

**How is a length written?** [SOURCE 1] UIntBase128 carries seven bits per byte. A set high bit continues the value. The form allows at most five bytes.

**How are the tables recovered here?** [TESTED] Decode the one Brotli stream and take consecutive ranges of the original table lengths in directory order.

**Does this sample carry the same drawings as the TTF?** [TESTED] Yes. FontTools recovered the same triangle and its 500-unit advance.

## Web references

- [SOURCE 1] [W3C WOFF 2.0 Recommendation](https://www.w3.org/TR/WOFF2/)
- [SOURCE 2] [RFC 8081, font media types](https://www.rfc-editor.org/rfc/rfc8081)
