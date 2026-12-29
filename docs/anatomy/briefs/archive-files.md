# Brief: Archives and Compressed Files, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `archive-files` |
| Subtitle | Where the list of contents stands, and what happens when it is damaged. |
| Placement | part `algo`, `file='0345-archive-files.gm'`, `after='video-files'`, sidebar group "File anatomy" |
| Needs | `file-anatomy`, `codes` |
| Level and time | intermediate, about 100 minutes by the formula (each sheet counts 5) |
| Sheets | 9 |

## Opening situation

A download broke off at 98 per cent. From one kind of archive you get nearly everything back, from another nothing.

## Sections and their IDs

1. `one-stream`: `gzip`, `lzma`, `xz`
2. `many-files`: `tar`, `zip`, `sevenzip`, `rar`
3. `discs`: `iso`, `udf`
4. `compare`: list at the front, at the end or beside each file; checksums; what a cut file still gives
5. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Read the octal size and check the header sum of a tar entry
- Find the end record of a ZIP that has a comment
- List what survives in a tar and in a ZIP cut at the same place

The builder gives them new IDs that begin with `archive-files-`. An answer may not be readable from the sheet.

## Careful

`codes` is the home of the methods (LZ77, Huffman, CRC). `sec-files` is the home of Zip Slip, bombs and readers that disagree.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| ZIP | `zip` | 6 | 10 | `formats#direction`, `formats#polyglots`, `sec-files#differential`, `sec-files#zipslip` | `zip` |
| gzip | `gzip` | 5 | 11 | `codes#lz`, `files#archives` | `gzip` |
| tar | `tar` | 4 | 8 | `formats#everyday`, `files#archives` | `tar` |
| LZMA | `lzma` | 6 | 6 | new | `lzma`, `lzma-eos` |
| XZ | `xz` | 7 | 7 | `codes#real` | `xz` |
| 7-Zip | `sevenzip` | 6 | 7 | new | `7zip` |
| RAR | `rar` | 4 | 5 | new | `rar`, `rar14`, `rar4`, `rar5` |
| ISO 9660 | `iso` | 3 | 10 | `formats#magic` | – |
| UDF | `udf` | 5 | 7 | new | – |

### What each sheet shows, and where to check it

**ZIP** · `zip` · .zip, .jar, .epub, .odt. Archive with a local header before each file and a central directory at the end.

- Specification: [PKWARE APPNOTE.TXT](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)
- Samples: Stored + deflated (259 bytes); Encrypted (ZipCrypto) (219 bytes); Streamed (data descriptor) (207 bytes); UTF-8 names + comment (350 bytes); ZIP64 local header (460 bytes); Script in front (176 bytes)
- Articles: `compression-inside-files`, `file-forensics-overlays-polyglots-carving`, `file-metadata-and-privacy`, `file-signatures-guide`, `magic-numbers`, `office-files-and-apks-are-zip-packages`, `smallest-valid-files`, `why-zip-is-read-from-the-end`

**gzip** · `gzip` · .gz, .tgz. Single compressed file (RFC 1952): a small header with optional name, comment and extra field, a DEFLATE stream and a CRC-32/size trailer.

- Specification: [RFC 1952 – GZIP file format](https://www.rfc-editor.org/rfc/rfc1952)
- Samples: Every header field (125 bytes); Default (FNAME) (103 bytes); No name (-n) (93 bytes); Stored block (level 0) (347 bytes); Two members (79 bytes)
- Articles: `compression-inside-files`, `file-metadata-and-privacy`, `inside-a-deb-package`, `smallest-valid-files`

**tar** · `tar` · .tar. Uncompressed archive of 512-byte blocks: a header per entry with octal fields and a checksum, followed by the file data.

- Specification: [POSIX.1-2017 pax – ustar Interchange Format](https://pubs.opengroup.org/onlinepubs/9699919799/utilities/pax.html#tag_20_92_13_06), [GNU tar header format](https://www.gnu.org/software/tar/manual/html_node/Standard.html)
- Samples: ustar: directory, file, link (4,096 bytes); ustar prefix (long path) (2,048 bytes); GNU long name (3,072 bytes); PAX long name (3,072 bytes)
- Articles: `file-metadata-and-privacy`, `file-signatures-guide`, `inside-a-deb-package`, `inside-an-xz-file`, `magic-numbers`, `smallest-valid-files`

**LZMA** · `lzma` · .lzma, .tlz. The older LZMA file format, also called LZMA alone: a 13-byte header with the coder settings, the dictionary size and the unpacked size, then one stream of range-coded data. It has no signature and no checksum. A .tar.lzma holds a whole tar archive.

- Specification: [The .lzma File Format](https://github.com/tukaani-project/xz/blob/master/doc/lzma-file-format.txt), [LZMA SDK](https://www.7-zip.org/sdk.html)
- Samples: Text, end marker (141 bytes); Size in the header (136 bytes); .tar.lzma archive (217 bytes); Other settings (629 bytes); Damaged data (141 bytes); Changed, no error (141 bytes)
- Articles: `compression-inside-files`, `inside-an-xz-file`

**XZ** · `xz` · .xz, .txz. LZMA2-compressed data in streams of blocks: each block has a header with its filters, a row of LZMA2 chunks and a check such as CRC-64, and an index of all blocks and a footer close the stream. A .tar.xz holds a whole tar archive.

- Specification: [The .xz File Format 1.2.1](https://tukaani.org/xz/xz-file-format.txt)
- Samples: Text, both sizes given (200 bytes); One thread, CRC-32 (192 bytes); .tar.xz archive (272 bytes); Two blocks, two streams (204 bytes); Three filters, SHA-256 (436 bytes); Stored chunk (188 bytes); Damaged data (200 bytes)
- Articles: `compression-inside-files`, `inside-an-xz-file`

**7-Zip** · `sevenzip` · .7z. 7-Zip archive: a 32-byte signature header with the offset, size and CRC of the header at the end, the packed streams, then the header: pack info, folders with their coder chains (LZMA2, LZMA, BCJ, AES...), unpack sizes, substreams and the file list with names, times and attributes.

- Specification: [7zFormat.txt](https://github.com/ip7z/7zip/blob/main/DOC/7zFormat.txt)
- Samples: LZMA2, plain header (236 bytes); Copy (no compression) (254 bytes); BCJ2, four packed streams (488 bytes); Encoded header (default) (368 bytes); AES-256, encrypted header (254 bytes); Folders and an empty file (241 bytes)
- Articles: `compression-inside-files`, `file-metadata-and-privacy`, `smallest-valid-files`

**RAR** · `rar` · .rar. RAR archive: the signature, then blocks, each with a header CRC, size, type and flags. RAR 5 uses variable-length integers: a main header, file headers (flags, sizes, attributes, time, data CRC, compression, host OS, name) followed by the packed data, service headers and an end block. RAR 4 block headers are mapped too.

- Specification: [RAR 5.0 archive format](https://www.rarlab.com/technote.htm)
- Samples: RAR 5: folder and two files (164 bytes); RAR 5, one stored file (82 bytes); RAR 5 with an extra area (90 bytes); RAR 4 (2.9 format) (207 bytes)
- Articles: `smallest-valid-files`

**ISO 9660** · `iso` · .iso, .img. ISO 9660 disc image: 2048-byte sectors. A 32 KiB system area, volume descriptors from sector 16 (primary, Joliet, El Torito boot record, terminator), L and M path tables, directory records with Rock Ridge entries, and file data on sector boundaries.

- Specification: [ECMA-119](https://ecma-international.org/publications-and-standards/standards/ecma-119/), [IEEE P1281 draft (SUSP)](https://web.archive.org/web/20170404132301/http://www.ymi.com/ymi/sites/default/files/pdf/Systems%20Use%20P1281.pdf), [IEEE P1282 draft (Rock Ridge)](https://web.archive.org/web/20160303170142/http://www.ymi.com/ymi/sites/default/files/pdf/Rockridge.pdf), [hybrid images](https://wiki.syslinux.org/wiki/index.php?title=Isohybrid)
- Samples: ISO 9660 + Joliet (59,392 bytes); Plain ISO 9660 (49,152 bytes); Bootable (El Torito) (55,296 bytes)
- Articles: `file-metadata-and-privacy`, `file-signatures-guide`, `how-udf-disk-images-work`

**UDF** · `udf` · .udf, .iso, .img. UDF disc image with no ISO 9660 part: the volume recognition sequence (BEA01, NSR02 or NSR03, TEA01), the anchor in sector 256, and the main and reserve volume descriptors with their checksums. From there the partition, the file set, the file entries, directories and file data are mapped by name. Metadata, virtual and sparable partitions are followed through their tables, for sectors of 512 to 4096 bytes.

- Specification: [ECMA-167](https://ecma-international.org/publications-and-standards/standards/ecma-167/), [UDF 2.01](https://ecma-international.org/wp-content/uploads/ECMA_TR-112-4_1st_edition_december_2023.pdf)
- Samples: UDF 2.01, one partition (132,096 bytes); UDF 1.02, file cases (132,096 bytes); UDF 2.50, metadata partition (132,096 bytes); UDF 1.50, virtual partition (137,216 bytes); UDF 2.01, sparable partition (132,096 bytes)
- Articles: `how-udf-disk-images-work`
