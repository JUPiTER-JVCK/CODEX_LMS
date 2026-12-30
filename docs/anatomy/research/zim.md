# ZIM

**Summary.** [SOURCE 1] ZIM stores content and metadata in a single archive for offline readers. A directory entry uses a cluster number and a blob number to find its content.

**Extension and MIME type.** [SOURCE 4] `.zim`. [SOURCE 3] Commonly `application/x-zim`.

**Specification.** [SOURCE 1] openZIM's *ZIM File Format*. [SOURCE 2] The openZIM metadata document lists the required metadata and illustration.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 653-byte ZIM 6.1 sample uses a.txt as its main page and has eight required metadata entries, including a generated 48 × 48 PNG. Run `python3 docs/anatomy/research/zim-check.py`. The checker walks the indexes and blob offsets, recomputes the archive checksum and verifies the PNG CRCs and Adler-32. libzim opened the main page and all metadata. zimcheck 3.2.0 passed all checks with the `-A` option.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Magic | [TESTED] 0x044D495A. Little-endian ZIM signature. |
| 4 | 2 | hdr | Major version | [TESTED] 6. Format major version. |
| 6 | 2 | hdr | Minor version | [TESTED] 1. Format minor version. |
| 8 | 16 | hdr | UUID | [TESTED] 12476789-abcd-4123-8def-0123456789ab. Fixed identifier for the sample. |
| 24 | 4 | len | Entry count | [TESTED] 9 entries. Counts the content entry and the metadata. |
| 28 | 4 | len | Cluster count | [TESTED] 1 cluster. Number of data clusters. |
| 32 | 8 | len | Path pointer list offset | [TESTED] Byte 102. Points to the path index. |
| 40 | 8 | len | Title index offset | [TESTED] Byte 174. Points to the legacy title index used here. |
| 48 | 8 | len | Cluster pointer list offset | [TESTED] Byte 210. Points to the cluster index. |
| 56 | 8 | len | MIME list offset | [TESTED] Byte 80. Begins just after the header. |
| 64 | 4 | hdr | Main page | [TESTED] Entry 0 (a.txt). Selects the main page by path index. |
| 68 | 4 | hdr | Layout page | [TESTED] 0xFFFFFFFF. Deprecated field with the absent-page value. |
| 72 | 8 | len | Checksum offset | [TESTED] Byte 637. Start of the final MD5 checksum. |
| 80 | 11 | str | MIME type 0 | [TESTED] text/plain. NUL-terminated MIME type. |
| 91 | 10 | str | MIME type 1 | [TESTED] image/png. NUL-terminated MIME type. |
| 101 | 1 | str | MIME list terminator | [TESTED] Empty string. Marks the end of the MIME list. |
| 102 | 8 | len | Directory entry pointer 0 | [TESTED] Byte 218. Absolute offset of the directory entry. |
| 110 | 8 | len | Directory entry pointer 1 | [TESTED] Byte 247. Absolute offset of the directory entry. |
| 118 | 8 | len | Directory entry pointer 2 | [TESTED] Byte 272. Absolute offset of the directory entry. |
| 126 | 8 | len | Directory entry pointer 3 | [TESTED] Byte 294. Absolute offset of the directory entry. |
| 134 | 8 | len | Directory entry pointer 4 | [TESTED] Byte 323. Absolute offset of the directory entry. |
| 142 | 8 | len | Directory entry pointer 5 | [TESTED] Byte 361. Absolute offset of the directory entry. |
| 150 | 8 | len | Directory entry pointer 6 | [TESTED] Byte 387. Absolute offset of the directory entry. |
| 158 | 8 | len | Directory entry pointer 7 | [TESTED] Byte 409. Absolute offset of the directory entry. |
| 166 | 8 | len | Directory entry pointer 8 | [TESTED] Byte 436. Absolute offset of the directory entry. |
| 174 | 4 | hdr | Title entry index 0 | [TESTED] Entry 0. Index into the path pointer list. |
| 178 | 4 | hdr | Title entry index 1 | [TESTED] Entry 1. Index into the path pointer list. |
| 182 | 4 | hdr | Title entry index 2 | [TESTED] Entry 2. Index into the path pointer list. |
| 186 | 4 | hdr | Title entry index 3 | [TESTED] Entry 3. Index into the path pointer list. |
| 190 | 4 | hdr | Title entry index 4 | [TESTED] Entry 4. Index into the path pointer list. |
| 194 | 4 | hdr | Title entry index 5 | [TESTED] Entry 5. Index into the path pointer list. |
| 198 | 4 | hdr | Title entry index 6 | [TESTED] Entry 6. Index into the path pointer list. |
| 202 | 4 | hdr | Title entry index 7 | [TESTED] Entry 7. Index into the path pointer list. |
| 206 | 4 | hdr | Title entry index 8 | [TESTED] Entry 8. Index into the path pointer list. |
| 210 | 8 | len | Cluster pointer | [TESTED] Byte 459. Absolute offset of the first data cluster. |
| 218 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 220 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 221 | 1 | hdr | Namespace | [TESTED] C. C is content and M is metadata. |
| 222 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 226 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 230 | 4 | hdr | Blob index | [TESTED] Blob 0. Selects two consecutive offsets within the cluster. |
| 234 | 6 | str | Path | [TESTED] a.txt. NUL-terminated UTF-8 path. |
| 240 | 7 | str | Title | [TESTED] Wave A. NUL-terminated UTF-8 title. |
| 247 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 249 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 250 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 251 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 255 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 259 | 4 | hdr | Blob index | [TESTED] Blob 1. Selects two consecutive offsets within the cluster. |
| 263 | 8 | str | Path | [TESTED] Creator. NUL-terminated UTF-8 path. |
| 271 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 272 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 274 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 275 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 276 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 280 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 284 | 4 | hdr | Blob index | [TESTED] Blob 2. Selects two consecutive offsets within the cluster. |
| 288 | 5 | str | Path | [TESTED] Date. NUL-terminated UTF-8 path. |
| 293 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 294 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 296 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 297 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 298 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 302 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 306 | 4 | hdr | Blob index | [TESTED] Blob 3. Selects two consecutive offsets within the cluster. |
| 310 | 12 | str | Path | [TESTED] Description. NUL-terminated UTF-8 path. |
| 322 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 323 | 2 | hdr | MIME index | [TESTED] Type 1 (image/png). Looks up the content type of this entry. |
| 325 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 326 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 327 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 331 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 335 | 4 | hdr | Blob index | [TESTED] Blob 4. Selects two consecutive offsets within the cluster. |
| 339 | 21 | str | Path | [TESTED] Illustration_48x48@1. NUL-terminated UTF-8 path. |
| 360 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 361 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 363 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 364 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 365 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 369 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 373 | 4 | hdr | Blob index | [TESTED] Blob 5. Selects two consecutive offsets within the cluster. |
| 377 | 9 | str | Path | [TESTED] Language. NUL-terminated UTF-8 path. |
| 386 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 387 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 389 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 390 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 391 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 395 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 399 | 4 | hdr | Blob index | [TESTED] Blob 6. Selects two consecutive offsets within the cluster. |
| 403 | 5 | str | Path | [TESTED] Name. NUL-terminated UTF-8 path. |
| 408 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 409 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 411 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 412 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 413 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 417 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 421 | 4 | hdr | Blob index | [TESTED] Blob 7. Selects two consecutive offsets within the cluster. |
| 425 | 10 | str | Path | [TESTED] Publisher. NUL-terminated UTF-8 path. |
| 435 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 436 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 438 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 439 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 440 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 444 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 448 | 4 | hdr | Blob index | [TESTED] Blob 8. Selects two consecutive offsets within the cluster. |
| 452 | 6 | str | Path | [TESTED] Title. NUL-terminated UTF-8 path. |
| 458 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 459 | 1 | hdr | Cluster information | [TESTED] Uncompressed, 4-byte offsets. Selects the stored form. |
| 460 | 4 | len | Blob 0 offset | [TESTED] 40 bytes. Relative to the byte after the cluster information byte. |
| 464 | 4 | len | Blob 1 offset | [TESTED] 47 bytes. Relative to the byte after the cluster information byte. |
| 468 | 4 | len | Blob 2 offset | [TESTED] 52 bytes. Relative to the byte after the cluster information byte. |
| 472 | 4 | len | Blob 3 offset | [TESTED] 62 bytes. Relative to the byte after the cluster information byte. |
| 476 | 4 | len | Blob 4 offset | [TESTED] 83 bytes. Relative to the byte after the cluster information byte. |
| 480 | 4 | len | Blob 5 offset | [TESTED] 153 bytes. Relative to the byte after the cluster information byte. |
| 484 | 4 | len | Blob 6 offset | [TESTED] 156 bytes. Relative to the byte after the cluster information byte. |
| 488 | 4 | len | Blob 7 offset | [TESTED] 162 bytes. Relative to the byte after the cluster information byte. |
| 492 | 4 | len | Blob 8 offset | [TESTED] 171 bytes. Relative to the byte after the cluster information byte. |
| 496 | 4 | len | End of last blob | [TESTED] 177 bytes. Relative to the byte after the cluster information byte. |
| 500 | 7 | str | Blob 0: a.txt | [TESTED] wave A followed by LF. Stored as 7 bytes. |
| 507 | 5 | str | Blob 1: Creator | [TESTED] Codex. Stored as 5 bytes. |
| 512 | 10 | str | Blob 2: Date | [TESTED] 2026-12-30. Stored as 10 bytes. |
| 522 | 21 | str | Blob 3: Description | [TESTED] A small text archive. Stored as 21 bytes. |
| 543 | 70 | dat | Blob 4: Illustration_48x48@1 | [TESTED] A 48 × 48 greyscale PNG. Stored as 70 bytes. |
| 613 | 3 | str | Blob 5: Language | [TESTED] eng. Stored as 3 bytes. |
| 616 | 6 | str | Blob 6: Name | [TESTED] wave_a. Stored as 6 bytes. |
| 622 | 9 | str | Blob 7: Publisher | [TESTED] CODEX_LMS. Stored as 9 bytes. |
| 631 | 6 | str | Blob 8: Title | [TESTED] Wave A. Stored as 6 bytes. |
| 637 | 16 | chk | MD5 | [TESTED] 4a64a20506954fd381a8c4a50144d2b7. Computed over all preceding archive bytes. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the version and pointers. Main page index zero selects a.txt from the path index.
2. [TESTED] Resolve the MIME types. Follow the first path pointer to the text entry and read its cluster and blob indexes.
3. [TESTED] Read the first two blob offsets. Their difference gives the length of the text.
4. [TESTED] Recompute the stored MD5 over the bytes preceding it.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Clusters can be stored uncompressed or use XZ or Zstandard. For a compressed cluster, blob offsets refer to the decompressed data.
- [SOURCE 1] Extended clusters use eight-byte blob offsets. Regular clusters use four bytes. The cluster information byte selects both compression and offset width.
- [TESTED] This sample uses one regular, uncompressed cluster and the 6.1 header title index. It has neither redirects nor a search index. [SOURCE 1] Later format revisions change the title index convention.

## Questions and answers

**What identifies a ZIM archive?** [SOURCE 1] The first four bytes are `5A 49 4D 04`, the little-endian encoding of `0x044D495A`.

**How do entries name their media type?** [SOURCE 1] An entry stores a numeric index into the MIME type list. The list consists of NUL-terminated strings followed by an empty string.

**How do the two indexes differ?** [SOURCE 1] The path pointer list stores eight-byte offsets to directory entries. The legacy title pointer list stores four-byte indexes into the path pointer list.

**How many offsets describe a cluster's blobs?** [SOURCE 1] One more than the number of blobs. Each blob spans a pair of consecutive offsets. They are relative to the byte after the cluster information byte.

**Which entries are visible as ordinary content?** [SOURCE 1] In the new namespace scheme used here, namespace C holds user content, while M holds archive metadata.

**What does the archive checksum cover?** [SOURCE 1] The final 16 bytes store the MD5 of all the preceding bytes, relative to the start of this archive.

## Web references

- [SOURCE 1] [openZIM File Format](https://wiki.openzim.org/wiki/ZIM_file_format)
- [SOURCE 2] [openZIM Metadata](https://wiki.openzim.org/wiki/Metadata)
- [SOURCE 3] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
- [SOURCE 4] [openZIM Python binding examples](https://raw.githubusercontent.com/openzim/python-libzim/main/README.md)
