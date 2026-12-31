# ZIM

**Summary.** [SOURCE 1] ZIM stores content and metadata in a single archive for offline readers. A directory entry uses a cluster number and a blob number to find its content.

**Extension and MIME type.** [SOURCE 4] `.zim`. [SOURCE 3] Commonly `application/x-zim`.

**Specification.** [SOURCE 1] openZIM's *ZIM File Format*. [SOURCE 2] The openZIM metadata document lists the required metadata and illustration.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 677-byte ZIM 6.1 sample is titled CODEX Sample. It uses a.txt as its main page and has eight required metadata entries, including a fixed 48 × 48 PNG. The checker walks the indexes and blob offsets and verifies the archive and PNG checksums.

Run `python3 docs/anatomy/research/zim-check.py` to emit and check this specimen.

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
| 72 | 8 | len | Checksum offset | [TESTED] Byte 661. Start of the final MD5 checksum. |
| 80 | 11 | str | MIME type 0 | [TESTED] text/plain. NUL-terminated MIME type. |
| 91 | 10 | str | MIME type 1 | [TESTED] image/png. NUL-terminated MIME type. |
| 101 | 1 | str | MIME list terminator | [TESTED] Empty string. Marks the end of the MIME list. |
| 102 | 8 | len | Directory entry pointer 0 | [TESTED] Byte 218. Absolute offset of the directory entry. |
| 110 | 8 | len | Directory entry pointer 1 | [TESTED] Byte 253. Absolute offset of the directory entry. |
| 118 | 8 | len | Directory entry pointer 2 | [TESTED] Byte 278. Absolute offset of the directory entry. |
| 126 | 8 | len | Directory entry pointer 3 | [TESTED] Byte 300. Absolute offset of the directory entry. |
| 134 | 8 | len | Directory entry pointer 4 | [TESTED] Byte 329. Absolute offset of the directory entry. |
| 142 | 8 | len | Directory entry pointer 5 | [TESTED] Byte 367. Absolute offset of the directory entry. |
| 150 | 8 | len | Directory entry pointer 6 | [TESTED] Byte 393. Absolute offset of the directory entry. |
| 158 | 8 | len | Directory entry pointer 7 | [TESTED] Byte 415. Absolute offset of the directory entry. |
| 166 | 8 | len | Directory entry pointer 8 | [TESTED] Byte 442. Absolute offset of the directory entry. |
| 174 | 4 | hdr | Title entry index 0 | [TESTED] Entry 0. Index into the path pointer list. |
| 178 | 4 | hdr | Title entry index 1 | [TESTED] Entry 1. Index into the path pointer list. |
| 182 | 4 | hdr | Title entry index 2 | [TESTED] Entry 2. Index into the path pointer list. |
| 186 | 4 | hdr | Title entry index 3 | [TESTED] Entry 3. Index into the path pointer list. |
| 190 | 4 | hdr | Title entry index 4 | [TESTED] Entry 4. Index into the path pointer list. |
| 194 | 4 | hdr | Title entry index 5 | [TESTED] Entry 5. Index into the path pointer list. |
| 198 | 4 | hdr | Title entry index 6 | [TESTED] Entry 6. Index into the path pointer list. |
| 202 | 4 | hdr | Title entry index 7 | [TESTED] Entry 7. Index into the path pointer list. |
| 206 | 4 | hdr | Title entry index 8 | [TESTED] Entry 8. Index into the path pointer list. |
| 210 | 8 | len | Cluster pointer | [TESTED] Byte 465. Absolute offset of the first data cluster. |
| 218 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 220 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 221 | 1 | hdr | Namespace | [TESTED] C. C is content and M is metadata. |
| 222 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 226 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 230 | 4 | hdr | Blob index | [TESTED] Blob 0. Selects two consecutive offsets within the cluster. |
| 234 | 6 | str | Path | [TESTED] a.txt. NUL-terminated UTF-8 path. |
| 240 | 13 | str | Title | [TESTED] CODEX Sample. NUL-terminated UTF-8 title. |
| 253 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 255 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 256 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 257 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 261 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 265 | 4 | hdr | Blob index | [TESTED] Blob 1. Selects two consecutive offsets within the cluster. |
| 269 | 8 | str | Path | [TESTED] Creator. NUL-terminated UTF-8 path. |
| 277 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 278 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 280 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 281 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 282 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 286 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 290 | 4 | hdr | Blob index | [TESTED] Blob 2. Selects two consecutive offsets within the cluster. |
| 294 | 5 | str | Path | [TESTED] Date. NUL-terminated UTF-8 path. |
| 299 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 300 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 302 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 303 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 304 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 308 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 312 | 4 | hdr | Blob index | [TESTED] Blob 3. Selects two consecutive offsets within the cluster. |
| 316 | 12 | str | Path | [TESTED] Description. NUL-terminated UTF-8 path. |
| 328 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 329 | 2 | hdr | MIME index | [TESTED] Type 1 (image/png). Looks up the content type of this entry. |
| 331 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 332 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 333 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 337 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 341 | 4 | hdr | Blob index | [TESTED] Blob 4. Selects two consecutive offsets within the cluster. |
| 345 | 21 | str | Path | [TESTED] Illustration_48x48@1. NUL-terminated UTF-8 path. |
| 366 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 367 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 369 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 370 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 371 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 375 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 379 | 4 | hdr | Blob index | [TESTED] Blob 5. Selects two consecutive offsets within the cluster. |
| 383 | 9 | str | Path | [TESTED] Language. NUL-terminated UTF-8 path. |
| 392 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 393 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 395 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 396 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 397 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 401 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 405 | 4 | hdr | Blob index | [TESTED] Blob 6. Selects two consecutive offsets within the cluster. |
| 409 | 5 | str | Path | [TESTED] Name. NUL-terminated UTF-8 path. |
| 414 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 415 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 417 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 418 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 419 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 423 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 427 | 4 | hdr | Blob index | [TESTED] Blob 7. Selects two consecutive offsets within the cluster. |
| 431 | 10 | str | Path | [TESTED] Publisher. NUL-terminated UTF-8 path. |
| 441 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 442 | 2 | hdr | MIME index | [TESTED] Type 0 (text/plain). Looks up the content type of this entry. |
| 444 | 1 | len | Parameter length | [TESTED] 0 bytes. No entry parameters follow the strings. |
| 445 | 1 | hdr | Namespace | [TESTED] M. C is content and M is metadata. |
| 446 | 4 | hdr | Revision | [TESTED] 0. Unused revision field. |
| 450 | 4 | hdr | Cluster index | [TESTED] Cluster 0. Selects the sole cluster. |
| 454 | 4 | hdr | Blob index | [TESTED] Blob 8. Selects two consecutive offsets within the cluster. |
| 458 | 6 | str | Path | [TESTED] Title. NUL-terminated UTF-8 path. |
| 464 | 1 | str | Title | [TESTED] Empty string. NUL-terminated UTF-8 title. |
| 465 | 1 | hdr | Cluster information | [TESTED] Uncompressed, 4-byte offsets. Selects the stored form. |
| 466 | 4 | len | Blob 0 offset | [TESTED] 40 bytes. Relative to the byte after the cluster information byte. |
| 470 | 4 | len | Blob 1 offset | [TESTED] 53 bytes. Relative to the byte after the cluster information byte. |
| 474 | 4 | len | Blob 2 offset | [TESTED] 58 bytes. Relative to the byte after the cluster information byte. |
| 478 | 4 | len | Blob 3 offset | [TESTED] 68 bytes. Relative to the byte after the cluster information byte. |
| 482 | 4 | len | Blob 4 offset | [TESTED] 89 bytes. Relative to the byte after the cluster information byte. |
| 486 | 4 | len | Blob 5 offset | [TESTED] 159 bytes. Relative to the byte after the cluster information byte. |
| 490 | 4 | len | Blob 6 offset | [TESTED] 162 bytes. Relative to the byte after the cluster information byte. |
| 494 | 4 | len | Blob 7 offset | [TESTED] 174 bytes. Relative to the byte after the cluster information byte. |
| 498 | 4 | len | Blob 8 offset | [TESTED] 183 bytes. Relative to the byte after the cluster information byte. |
| 502 | 4 | len | End of last blob | [TESTED] 195 bytes. Relative to the byte after the cluster information byte. |
| 506 | 13 | str | Blob 0: a.txt | [TESTED] CODEX Sample followed by LF. Stored as 13 bytes. |
| 519 | 5 | str | Blob 1: Creator | [TESTED] Codex. Stored as 5 bytes. |
| 524 | 10 | str | Blob 2: Date | [TESTED] 2026-12-30. Stored as 10 bytes. |
| 534 | 21 | str | Blob 3: Description | [TESTED] A small text archive. Stored as 21 bytes. |
| 555 | 70 | dat | Blob 4: Illustration_48x48@1 | [TESTED] A 48 × 48 greyscale PNG. Stored as 70 bytes. |
| 625 | 3 | str | Blob 5: Language | [TESTED] eng. Stored as 3 bytes. |
| 628 | 12 | str | Blob 6: Name | [TESTED] codex_sample. Stored as 12 bytes. |
| 640 | 9 | str | Blob 7: Publisher | [TESTED] CODEX_LMS. Stored as 9 bytes. |
| 649 | 12 | str | Blob 8: Title | [TESTED] CODEX Sample. Stored as 12 bytes. |
| 661 | 16 | chk | MD5 | [TESTED] c70f85cb7fd2a7445dc0ad8d8d47f306. Computed over all preceding archive bytes. |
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
