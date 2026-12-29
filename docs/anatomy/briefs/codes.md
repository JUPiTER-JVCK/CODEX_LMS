# Reference section for "Codecs and Codes" (ID `codes`)

Chapter: Codecs and Codes: Shorter, Safer, Repairable, until now "Codes: …" (exists: it gets the new title and the section below). Generated from `packages/anatomy` on 29 December 2026.

## Compression codecs · `#codes/codec-files`

3 formats staged, 3 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| One compressed stream | gzip | `gzip` | 5 | 11 | `codes#lz`, `files#archives` | `gzip` |
| One compressed stream | LZMA | `lzma` | 6 | 6 | – | `lzma`, `lzma-eos` |
| One compressed stream | XZ | `xz` | 7 | 7 | `codes#real` | `xz` |

**To write:** BZIP2, LZ4, ZSTD.

<details><summary>What each sheet shows, and where to check it</summary>

**gzip** · .gz, .tgz. Single compressed file (RFC 1952): a small header with optional name, comment and extra field, a DEFLATE stream and a CRC-32/size trailer.

- Specification: [RFC 1952 – GZIP file format](https://www.rfc-editor.org/rfc/rfc1952)
- Samples: Every header field (125 bytes); Default (FNAME) (103 bytes); No name (-n) (93 bytes); Stored block (level 0) (347 bytes); Two members (79 bytes)

**LZMA** · .lzma, .tlz. The older LZMA file format, also called LZMA alone: a 13-byte header with the coder settings, the dictionary size and the unpacked size, then one stream of range-coded data. It has no signature and no checksum. A .tar.lzma holds a whole tar archive.

- Specification: [The .lzma File Format](https://github.com/tukaani-project/xz/blob/master/doc/lzma-file-format.txt), [LZMA SDK](https://www.7-zip.org/sdk.html)
- Samples: Text, end marker (141 bytes); Size in the header (136 bytes); .tar.lzma archive (217 bytes); Other settings (629 bytes); Damaged data (141 bytes); Changed, no error (141 bytes)

**XZ** · .xz, .txz. LZMA2-compressed data in streams of blocks: each block has a header with its filters, a row of LZMA2 chunks and a check such as CRC-64, and an index of all blocks and a footer close the stream. A .tar.xz holds a whole tar archive.

- Specification: [The .xz File Format 1.2.1](https://tukaani.org/xz/xz-file-format.txt)
- Samples: Text, both sizes given (200 bytes); One thread, CRC-32 (192 bytes); .tar.xz archive (272 bytes); Two blocks, two streams (204 bytes); Three filters, SHA-256 (436 bytes); Stored chunk (188 bytes); Damaged data (200 bytes)

</details>
