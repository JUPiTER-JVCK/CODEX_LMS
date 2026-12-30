# Research brief: Format Explorer, group 1 (J6a), for chapter `posters`

**[TESTED]**: run by `docs/formats/research/J6a-checks.py` (Python 3.12.16, Pillow 13.0.0, XZ Utils 5.4.5, OpenJDK `javac` 21.0.13, Node.js 22.23.5, `esbuild`, `typescript`). Sources read 30 December 2026.

> **Reference note:** File Anatomy's parser sources (`flac.ts`, `ogg.ts`, `aac.ts`, `mkv.ts`, `xz.ts`, `sevenzip.ts`, `javaClass.ts`, `jvm-ops.ts`, `tiff.ts`, plus helpers `id3.ts`, `bmp.ts`, `jpeg.ts`, `core/{bytes,i18n,model,listing,lzma}.ts`) will be bundled through `packages/fileanatomy/` into `src/packs/anatomy.js.gz` under Apache-2.0 (Copyright 2026 CycleChain). All explanatory prose below is written anew for the book. Every offset, size, checksum, field name and malformed-input result is verified by running the compiled parsers inside `J6a-checks.py`.

## 1. Identity

- **Job:** J6a (J6, first group: 8 formats)
- **Chapter:** `posters` (*Poster Gallery: File Formats*), placed in part `ref` (`data/placements.json` `file: 1870`; chapter 207 of 208, before `fixes`, so every linked chapter is earlier in the book)
- **Section:** new section **`explorer`** (*Format Explorer: eight files byte by byte*), placed immediately **before `read`** (right after `GALLERY()`)
- **Needs:** unchanged (`formats`)
- **Estimated minutes (`tools/restructure.py` formula):** **5 → 55 minutes** [TESTED]:
  - `posters` today: **5.79** minutes (505 words; shown as **5**)
  - New section `explorer`: prose, 8 short format blurbs and summary table (**1,065 words** / 200 = **5.33** minutes; lab titles/subtitles count inside each flat 5-minute widget)
  - 8 new `fmtanat` labs (`flac`, `ogg`, `aac`, `mkv`, `xz`, `sevenzip`, `class`, `tiff`): 8 × 5.0 = **40.00** minutes
  - New checkpoint `posters-explorer-check` (4 questions): **4.00** minutes
  - Subtitle, goal, summary and glossary additions do not count toward `minutes(blocks)`; closing sentence adds **~0.05** minutes
  - Total for `posters`: **55.17** minutes (shown as **55**; well under the 200-minute ceiling)
- **Trial pack & 8-format bundle size (`src/packs/anatomy.js.gz`):**
  - **Existing trial (FLAC + Matroska only, 6 raw TS files, 126.2 KB):** **`24,599`** JS characters (`24,642 B` UTF-8) minified → **`11,384 B` (`11.1 KB`)** gzipped level 9 (`0` Turkish chars, `"this site"` → `"this viewer"`, `fflate` unused and tree-shaken to `0 B`, `tour()` stripped, `f.k` mapped to `mg`/`ln`/`da`/`ck`/`pd`/`me`).
  - **Trial-based estimate for all 8 J6a parsers** (`491.6 KB` raw TS including helpers): **~`93.2 KB`** minified / **~`43.1 KB`** gzipped (~`57.5 KB` base64 in `pub.html`).
  - **Measured directly in `J6a-checks.py` (all 8 parsers, `fflate` and `wasm-ops` stubbed, Turkish and `tour()` stripped, runtime text fixes included):** **`103,039 B` (`100.6 KB`)** minified → **`44,251 B` (`43.2 KB`)** gzipped level 9 (~`59.0 KB` base64 in `pub.html`, well within the 500,000-byte round budget).

## 2. Already in the book

Every chapter below comes earlier than `posters` (ch. 207 of 208). J6a links to them and does **not** repeat what they already teach:

| Format | Already in the book (exact section) | What it already says | What J6a adds (and does not repeat) |
| --- | --- | --- | --- |
| **FLAC** | `sound#smaller`, `sound#practice` (checkpoint), `sound#glossary-and-next-steps`, `formats#magic` (`664c6143`) | Lossless prediction and residuals, RFC 9639 link, signature in `magicid` | Container framing: `fLaC`, `STREAMINFO`, `VORBIS_COMMENT`, audio frame header, CRC-8 and CRC-16, MD5 |
| **Ogg** | `formats#magic` (`4f676753`) | Signature in `magicid` only; no prose anywhere in `chapters/` | Page header (`OggS`), flags (`BOS`/`EOS`), granule position, lacing table, non-reflected CRC-32, Opus header pair |
| **AAC** | `sound#practice` & `sound#reference` (`afconvert` card), `ble#a2dp` & `ble#practice` | Named as a lossy codec (`aac` in `afconvert`, optional A2DP codec); no ADTS layout | ADTS framing: 7-byte header, 12-bit `0xFFF` sync word, profile, sample rate index, 13-bit frame length, VBR `0x7FF` |
| **Matroska** | `video#containers`, `formats#magic` (`1a45dfa3`), poster `mkv` | Container role, WebM relationship, RFC 9559 link, signature, poster | EBML tree (`ID`, variable-length size, payload): `EBML` header, `Segment`, `Info`, `Tracks`, `Cluster`, `SimpleBlock` |
| **XZ** | `formats#packages` (suffix list), `codes#real` (`xz -9` benchmark), `formats#magic` (`fd377a585a00`), poster `xz` | Named as a compression tool/suffix, signature, poster | Stream header/footer (`YZ`), stream flags, LZMA2 block header and stored chunk, index, backward size, CRC-32 and CRC-64 |
| **7-Zip** | `formats#magic` (`magicid` `SIGS`: `377abcaf271c`), poster `7zip` | Signature in `magicid` (`src/ws-9-fmt-a.js:595`) and poster in this gallery; no prose anywhere in `chapters/` | 32-byte signature header with two CRC-32s, `Next header offset` pointing to the end directory, property IDs, folder coder table |
| **Java class** | `formats#magic` (`magicid` `SIGS`: `cafebabe` for dropped files), `formats#mac-formats` (`cafe babe` in `TERM` and `macho` parser note), posters `class`/`class101` | Shared magic note and posters; no class-file structure prose | Big-endian header, minor/major version (`65` = Java 21), constant pool, access flags, methods, decoded JVM bytecode |
| **TIFF** | `formats#metadata` (Exif TIFF in JPEG `APP1`), `images#profiles`, `images#raw` (DNG), `images#practice` (`II*\0` and 12-byte entries in a directory), `sec-files#layouts` (DICOM/TIFF polyglot poster), `formats#magic`, posters `tiff-le`/`tiff-be`/`exif` | Single-directory layout, byte-order mark, tag types, Exif/DNG context | Standalone multi-page TIFF chaining `IFD0` to `IFD1` through `Next IFD offset`, out-of-line tag values and pixel strips |

## 3. After this chapter the reader can

(Keep the existing three goals and add:)

- Read the headers, checksums and index pointers of eight common binary formats in the interactive explorer, including containers that place their directory at the end or chain directories together.
- Tell apart formats that share framing ideas, such as variable-length sizes in Matroska and 7-Zip, chained metadata blocks in FLAC and TIFF, and the `CAFEBABE` signature shared by Java class files and Mach-O universal binaries.

## 4. Sections

### `explorer` (placed after `GALLERY()`, before `read`): Format Explorer: eight files byte by byte

**Intro draft.** The posters above are static drawings of minimal files. Below them sit eight live labs, each opening a tiny, valid file built for this book so you can click any byte and see what field it belongs to. Earlier chapters already introduce most of these names for their codecs, tools or signatures; here you look strictly at the bytes that wrap them.

**Summary table (`TABLE`, caption: *Eight formats at a glance*):**

| Format | Starts with | Layout model | Built-in checks | Poster / earlier link |
| --- | --- | --- | --- | --- |
| FLAC (`.flac`) | `fLaC` | Metadata block chain, then audio frames | MD5, frame CRC-8 and CRC-16 | [Sound](#sound/smaller), [File Formats](#formats/magic) |
| Ogg (`.ogg`) | `OggS` | Fixed-header pages with lacing table | Page CRC-32 (`0x04C11DB7`) | [File Formats](#formats/magic) |
| AAC ADTS (`.aac`) | `FF F1` (12-bit `0xFFF`) | Repeating 7-byte (or 9-byte) frame headers | Optional CRC-16 (off here) | [Sound](#sound/reference), [Bluetooth](#ble/a2dp) |
| Matroska (`.mkv`) | `1A 45 DF A3` | Nested EBML elements (ID, size, value) | None in this sample | [Video](#video/containers), poster `mkv` |
| XZ (`.xz`) | `FD 37 7A 58 5A 00` | Header, blocks, index, footer (`YZ`) | Header, block, index, footer CRC-32; CRC-64 | [Codes](#codes/real), poster `xz` |
| 7-Zip (`.7z`) | `37 7A BC AF 27 1C` | 32-byte header pointing to end directory | Start and next header CRC-32; file CRC-32 | Poster `7zip` |
| Java class (`.class`) | `CA FE BA BE` | Header, constant pool, tables, bytecode | None (verified by JVM loader) | [File Formats](#formats/magic), poster `class` |
| TIFF (`.tiff`) | `II*\0` (or `MM\0*`) | Header pointing to chained 12-byte tag IFDs | None | [Images](#images/practice), poster `tiff-le` |

#### `explorer-flac` (H3): FLAC (`.flac`)

Earlier in [Sound](#sound/smaller), you saw how FLAC compresses sound losslessly by predicting samples and storing the miss. On disk, a native FLAC file begins with `fLaC` followed by metadata blocks, each starting with a byte whose top bit marks the last block and whose lower seven bits give the type [SOURCE 1, 2]. First comes the mandatory 34-byte `STREAMINFO` block (rate, channels, bit depth, sample count and an MD5 hash of the decoded audio), then here a `VORBIS_COMMENT` block whose string lengths switch to little-endian, and finally one audio frame guarded by CRC-8 on its header and CRC-16 over the whole frame [TESTED] [SOURCE 1, 2].

#### `explorer-ogg` (H3): Ogg (`.ogg`)

Ogg is a codec-independent wrapper that carries streams as self-contained **pages** rather than one big block; each page starts with `OggS`, a version byte (`0`) and header flags marking the start (`BOS`, `0x02`) or end (`EOS`, `0x04`) of a logical stream [SOURCE 3]. A 64-bit **granule position** tracks progress in codec units (sample counts for Opus), and a **segment table** chops packets into 255-byte pieces so long packets can span pages [SOURCE 3]. Every page carries a non-reflected CRC-32 using polynomial `0x04C11DB7`, computed with the checksum field zeroed; the sample wraps an `OpusHead` and `OpusTags` pair plus one tiny Opus packet [TESTED] [SOURCE 3].

#### `explorer-aac` (H3): AAC ADTS (`.aac`)

Earlier chapters name AAC as a lossy audio codec in [Sound](#sound/reference) and [Bluetooth](#ble/a2dp). When streamed without an MP4 wrapper, AAC uses **ADTS** (Audio Data Transport Stream): a repeating 7-byte header whose fields pack across byte boundaries, starting with twelve 1-bits (`0xFFF`). An optional 16-bit CRC extends the header, though it is absent here [SOURCE 4]. The sample holds two identical mono AAC-LC frames at 44,100 Hz with `protection_absent` set to `1` (no CRC) and buffer fullness set to `0x7FF`, which signals variable bit rate [TESTED] [SOURCE 4]. ISO/IEC 13818-7 itself is not free to read; the bit layout was confirmed against the public MultimediaWiki ADTS reference [SOURCE 4].

#### `explorer-mkv` (H3): Matroska (`.mkv`)

[Video](#video/containers) introduced Matroska as the container behind WebM. Its bytes follow **EBML** (Extensible Binary Meta Language), a binary tree where every element is a variable-length ID, a variable-length size and a payload [SOURCE 5]. The sample opens with an `EBML` header naming `docType` `"matroska"`, then one `Segment` containing `Info` (timestamp scale and app names), `Tracks` (one uncompressed PCM audio track) and a `Cluster` holding one `SimpleBlock` frame [TESTED] [SOURCE 5].

#### `explorer-xz` (H3): XZ (`.xz`)

Earlier in [Codes](#codes/real), `xz -9` appeared as a compression benchmark, and [File Formats](#formats/packages) listed `.xz` as a Debian archive wrapper. An `.xz` stream begins with a 12-byte header (`FD 37 7A 58 5A 00`) and ends with a 12-byte footer (`YZ`, `59 5A`). Every section in between is padded to a multiple of 4 bytes [SOURCE 6]. The footer stores a **backward size** so a reader can jump straight back to the `Index` of blocks without scanning forward, and five checksums protect the stream: four CRC-32s plus a block CRC-64 [TESTED] [SOURCE 6]. Because the sample payload is only 17 bytes, LZMA2 stores it uncompressed inside a stored chunk (`0x01`), making the framing easy to read [TESTED].

#### `explorer-sevenzip` (H3): 7-Zip (`.7z`)

A `.7z` archive begins with a 32-byte signature header (`37 7A BC AF 27 1C` and format version `0.4`), yet its file directory normally sits at the end so the writer can stream packed data in a single pass [SOURCE 7] [TESTED]. A `Next header offset` (counted from byte 32) jumps past the packed bytes to the directory, while two CRC-32s guard both the start header fields and the end directory [TESTED]. Inside the directory, single-byte property IDs introduce `Pack info`, `Unpack info` (a folder chain using the `Copy` coder here) and `Files info` carrying the UTF-16LE file name `note.txt` [TESTED].

#### `explorer-class` (H3): Java class (`.class`)

In [File Formats](#formats/mac-formats), a Mach-O universal binary opens with `CA FE BA BE`, and the [signature lab](#formats/magic) flags those same four bytes when a reader drops a matching file because Java class files share them. Readers inspect the next four bytes to tell them apart: `minor_version` (`0`) and `major_version` (`65`, meaning Java 21) [SOURCE 8]. Every multi-byte integer is big-endian, followed by a 1-based **constant pool** holding class names, descriptors and strings, then access flags, fields, methods and attributes [SOURCE 8]. In the `Code` attribute of each method, the explorer decodes the JVM **bytecode** instructions one by one, showing the `add` method as `iload_0`, `iload_1`, `iadd`, `ireturn` [TESTED].

#### `explorer-tiff` (H3): TIFF (`.tiff`)

[File Formats](#formats/metadata) showed a single TIFF structure inside a photo's Exif block, and [Digital Images](#images/practice) parsed an `II*\0` header and 12-byte tag entries inside a DNG raw file. A standalone TIFF uses the exact same 8-byte header (`II` for little-endian or `MM` for big-endian, magic `42`, and the offset of `IFD0`), but adds a **Next IFD offset** at the end of every directory to chain multiple pages in one file [SOURCE 9]. Here `IFD0` points to `IFD1` at offset `0x86`, `IFD1` ends with `0`, and values larger than four bytes (such as `BitsPerSample` and `ImageDescription`) live out of line and are reached by offset [TESTED] [SOURCE 9].

**Claims.**
- FLAC signature, mandatory `STREAMINFO`, metadata block header flag/type, MD5, CRC-8/16: [SOURCE 1, 2] and [TESTED].
- Ogg `OggS`, version 0, `BOS`/`EOS` flags, 64-bit granule position, segment table, non-reflected CRC-32 (`0x04C11DB7`): [SOURCE 3] and [TESTED].
- ADTS 7/9-byte header, 12-bit `0xFFF` sync word, bit packing, `0x7FF` VBR fullness: [SOURCE 4] and [TESTED]; ISO/IEC 13818-7 itself is paywalled.
- Matroska EBML header, `docType`, `Segment`, `Info`, `Tracks`, `Cluster`, `SimpleBlock`: [SOURCE 5] and [TESTED].
- XZ stream header/footer magic, 4-byte alignment, stream flags, LZMA2 stored chunk, index, backward size, CRC-32/64: [SOURCE 6] and [TESTED].
- 7-Zip `37 7A BC AF 27 1C`, version `0.4`, 32-byte signature header, `Next header offset` from byte 32, property IDs, UTF-16LE names: [SOURCE 7] (`UNVERIFIED` full raw text; key header fields confirmed by search snippet and parser) and [TESTED].
- Java class `0xCAFEBABE`, big-endian `ClassFile`, `major_version` 65 = Java 21, constant pool indexing from 1, `Code` attribute: [SOURCE 8] and [TESTED].
- TIFF 6.0 `II`/`MM`, magic `42`, 12-byte IFD entries, out-of-line values > 4 bytes, `NextIFD` chaining, 4 GiB limit (BigTIFF `43`): [SOURCE 9, 10] and [TESTED].

## 5. Labs

All 8 samples below are **small, deterministic and built from scratch** inside `J6a-checks.py` (invented names, fixed values; **none** written into `data/samples/` yet). All 8 parse cleanly with **zero errors, zero `bad` fields, zero `short` flags, zero out-of-bounds fields and zero overlapping fields** [TESTED].

### Sample table

| Lab ID | File name | Bytes | Fields | SHA-256 | Built with (recipe) |
| --- | --- | ---: | ---: | --- | --- |
| `flac` | `tone.flac` | 90 | 24 | `1d977527d68cf742abe2e9556501262cfc5446095a8dc287a3ce141ea2474d7b` | Python stdlib `struct` + `hashlib.md5` + CRC-8/16: `fLaC`, `STREAMINFO` (8 kHz mono 16-bit, 16 samples), `VORBIS_COMMENT` (`codex`, `TITLE=Test tone`), 1 CONSTANT audio frame |
| `ogg` | `tone.ogg` | 141 | 41 | `692a3cd147cda34411d90d4ab5f1d1cadd36865f2f1458884f3bda96ad4408b8` | Python stdlib `struct` + non-reflected CRC-32 (`0x04C11DB7`): 3 pages (serial `0x20260314`), `OpusHead` (`BOS`), `OpusTags` (`codex`, `TITLE=Test`), 1 Opus packet (`EOS`, TOC `0xB8`, config 23 CELT WB 20 ms) |
| `aac` | `tone.aac` | 22 | 8 | `5c4db90f6a59bdde7dbe18a648993716957a9cfff198aa87bf8f2f9e1baeee15` | Python stdlib bit packer: 2 ADTS frames (MPEG-4, AAC-LC, 44.1 kHz, mono, no CRC, VBR `0x7FF`, 1 RDB, 4-byte placeholder payload `01 40 22 80`) |
| `mkv` | `clip.mkv` | 145 | 74 | `99fe719ab6863804e93a57c3a1bc7f833778dfb858c1642a2efcb103f62cdf9b` | Python stdlib EBML VINT builder: `EBML` header (`matroska` v4), `Segment` with `Info` (`codex` / `make_samples`), `Tracks` (`A_PCM/INT/LIT` 8 kHz mono 16-bit), `Cluster` + 1 `SimpleBlock` |
| `xz` | `note.txt.xz` | 76 | 25 | `afc4c1285c0e7e9a2bfbf66f877d7558402520f1421befdb6200689c90f7940a` | Python stdlib `lzma.compress(b'hello from codex\n', format=FORMAT_XZ, check=CHECK_CRC64, preset=0)`; verified with `xz -t` and `xz -d` |
| `sevenzip` | `note.7z` | 101 | 35 | `ec9ad9a5b433b9713d3572ca8e0ff2680e4ecced65d9eed361d2b286eda2a353` | Python stdlib `struct` + `zlib.crc32`: v0.4 32-byte sig header, 17-byte stored `Copy` payload (`hello from codex\n`), uncompressed `kHeader` (`note.txt` UTF-16LE, file CRC-32 `0xAA6EBA66`) |
| `class` | `Hello.class` | 164 | 71 | `77b52b0980376c0717ee67c82fb28d764126354540616934251a2ea9d70946d5` | `javac -g:none --release 21 Hello.java` (`class Hello { static int add(int a, int b) { return a + b; } }`); verified byte-for-byte deterministic across two compiles |
| `tiff` | `pages.tiff` | 304 | 92 | `1ea721e59a7868c3fd91085fa4c176b9a52286c906f5465e2299318274e21b71` | Python stdlib `struct`: 2-page little-endian TIFF 6.0 (2×2 RGB uncompressed per page, `IFD0` → `IFD1` → `0`, `ImageDescription` `Page 1`/`Page 2`); verified with Pillow 13.0.0 (`n_frames == 2`) |

### Planned `WIDGET('fmtanat', ...)` blocks

- `flac`: title `'Inside a FLAC file'`, sub `'A 90-byte native FLAC file: fLaC signature, STREAMINFO, VORBIS_COMMENT and one 16-sample constant audio frame with valid CRC-8 and CRC-16.'`
- `ogg`: title `'Inside an Ogg stream'`, sub `'A 141-byte Ogg file with three CRC-checked pages carrying an OpusHead, OpusTags and one Opus packet.'`
- `aac`: title `'Inside an ADTS AAC stream'`, sub `'A 22-byte ADTS stream with two 11-byte mono AAC-LC frames at 44,100 Hz (no CRC, VBR fullness 0x7FF).'`
- `mkv`: title `'Inside a Matroska file'`, sub `'A 145-byte Matroska container built from nested EBML elements: EBML header, Segment, Info, Tracks and one Cluster.'`
- `xz`: title `'Inside an XZ file'`, sub `'A 76-byte .xz file made with Python lzma: stream header, LZMA2 stored block, CRC-64, index and YZ footer.'`
- `sevenzip`: title `'Inside a 7-Zip archive'`, sub `'A 101-byte uncompressed .7z archive: 32-byte signature header pointing past the data to the end directory naming note.txt.'`
- `class`: title `'Inside a Java class file'`, sub `'A 164-byte Java 21 class file compiled from a four-line class, with its constant pool and decoded add bytecode.'`
- `tiff`: title `'Inside a two-page TIFF file'`, sub `'A 304-byte little-endian TIFF 6.0 file chaining IFD0 to IFD1, with out-of-line tag data and two uncompressed 2x2 pixel strips.'`

### Exact corrected fields emitted by all 8 File Anatomy parsers [TESTED]

Every row below comes directly from running the compiled File Anatomy parser with the J6a correction pipeline (Turkish stripped, `tour()` body emptied without dropping call-site arguments, `"this site"` → `"this viewer"`, `serialization` → `serialisation`, `by()` pluralisation fixed, bare em-dash `—` removed).

#### `flac` (`tone.flac`, 90 bytes, 24 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | Signature | `fLaC` | Every native FLAC stream starts with these 4 ASCII bytes. |
| 4 | 1 | `me` | Last-block flag / type | `more follow · 0 STREAMINFO` | Bit 7 is set on the last metadata block; the low 7 bits give the block type. Stream properties: block sizes, sample rate, channels, length and MD5 of the decoded audio. Always first. |
| 5 | 3 | `ln` | Block length | `34 bytes` | 24-bit big-endian size of the block data. |
| 8 | 2 | `me` | Minimum block size | `16 samples` | |
| 10 | 2 | `me` | Maximum block size | `16 samples` | Equal minimum and maximum means a fixed block size. |
| 12 | 3 | `ln` | Minimum frame size | `12 bytes` | 0 means unknown. |
| 15 | 3 | `ln` | Maximum frame size | `12 bytes` | 0 means unknown. |
| 18 | 8 | `me` | Stream properties | `8000 Hz · 1 ch · 16 bit · 16 samples · 0.002 s` | Bit-packed: 20 bits sample rate, 3 bits channels − 1, 5 bits bits per sample − 1, 36 bits total samples per channel (0 = unknown). |
| 26 | 16 | `ck` | MD5 | `70bc8f4b72a86921468bf8e8441dce51` | MD5 of the decoded samples; lets a decoder verify the whole stream. All zeros means not set. |
| 42 | 1 | `me` | Last-block flag / type | `last · 4 VORBIS_COMMENT` | Bit 7 is set on the last metadata block; the low 7 bits give the block type. Tags as NAME=value pairs (Vorbis comment, little-endian lengths). |
| 43 | 3 | `ln` | Block length | `32 bytes` | 24-bit big-endian size of the block data. |
| 46 | 4 | `ln` | Length | `5 bytes` | 32-bit little-endian, unlike the rest of FLAC. |
| 50 | 5 | `me` | Vendor string | `codex` | Name and version of the encoder library. |
| 55 | 4 | `ln` | Comment count | `1` | Number of NAME=value comments that follow. |
| 59 | 4 | `ln` | Length | `15 bytes` | 32-bit little-endian, unlike the rest of FLAC. |
| 63 | 15 | `me` | Comment | `TITLE=Test tone` | Field name, “=”, UTF-8 value. Names are case-insensitive ASCII. |
| 78 | 2 | `mg` | Sync code | `0xFFF8 · fixed block size` | 15-bit sync code 0b111111111111100, then the blocking strategy bit. |
| 80 | 1 | `me` | Block size / sample rate | `16 samples · 8000 Hz` | High nibble codes the block size, low nibble the sample rate (0 = take it from STREAMINFO). Codes 6, 7, 12-14 store the value after the coded number. |
| 81 | 1 | `me` | Channels / sample size | `1 channel, independent · 16 bit` | High nibble: channel assignment (8-10 are stereo decorrelation modes). Next 3 bits: sample size code. Last bit reserved. |
| 82 | 1 | `me` | Frame number | `0` | UTF-8 style variable-length number, 1 to 7 bytes. |
| 83 | 1 | `me` | Explicit block size / rate | `1 byte` | Block size − 1 and/or sample rate stored outside the code table. |
| 84 | 1 | `ck` | CRC-8 | `0xCE · valid` | CRC-8 (polynomial 0x07) of the frame header. This viewer recomputes it to find frames. |
| 85 | 3 | `da` | Subframes | `3 bytes` | One subframe per channel: constant, verbatim, fixed or LPC prediction plus Rice-coded residual. |
| 88 | 2 | `ck` | CRC-16 | `0xE85 · valid` | CRC-16 (polynomial 0x8005) of the whole frame before it. This viewer recomputes and compares it. |

#### `ogg` (`tone.ogg`, 141 bytes, 41 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | Capture pattern | `OggS` | Marks the start of every page; lets a reader resynchronise after damage. |
| 4 | 1 | `me` | Stream structure version | `0` | Always 0. |
| 5 | 1 | `me` | Header type | `0x2 · first page (BOS)` | Bit 0: page continues a packet; bit 1: first page of a stream; bit 2: last page. |
| 6 | 8 | `me` | Granule position | `0` | Codec-defined position of the last packet that ends on this page; for Opus and Vorbis, a sample count. |
| 14 | 4 | `me` | Stream serial number | `0x20260314` | Identifies the logical stream this page belongs to. |
| 18 | 4 | `me` | Page sequence number | `0` | Counts pages per stream; a gap reveals lost pages. |
| 22 | 4 | `ck` | CRC-32 | `0x99570C98 · valid` | CRC-32 (polynomial 0x04C11DB7, not reflected) over the whole page with this field set to zero. This viewer recomputes and compares it. |
| 26 | 1 | `ln` | Page segments | `1` | Number of entries in the lacing table. |
| 27 | 1 | `ln` | Segment table | `19 bytes` | Lacing values: packets are runs of 255s ended by a value below 255. |
| 28 | 8 | `mg` | Opus magic | `OpusHead` | Identification header of an Opus stream (RFC 7845). |
| 36 | 1 | `me` | Version | `1` | |
| 37 | 1 | `me` | Channel count | `1` | |
| 38 | 2 | `me` | Pre-skip | `312 samples` | Samples at 48 kHz to drop from the start of the decoded output. |
| 40 | 4 | `me` | Input sample rate | `48000 Hz` | Rate of the original audio; informational, Opus always decodes at 48 kHz. |
| 44 | 2 | `me` | Output gain | `0.00 dB` | Q7.8 gain to apply when decoding. |
| 46 | 1 | `me` | Channel mapping family | `0 · mono/stereo` | |
| 47 | 4 | `mg` | Capture pattern | `OggS` | Marks the start of every page; lets a reader resynchronise after damage. |
| 51 | 1 | `me` | Stream structure version | `0` | Always 0. |
| 52 | 1 | `me` | Header type | `0x0` | Bit 0: page continues a packet; bit 1: first page of a stream; bit 2: last page. |
| 53 | 8 | `me` | Granule position | `0` | Codec-defined position of the last packet that ends on this page; for Opus and Vorbis, a sample count. |
| 61 | 4 | `me` | Stream serial number | `0x20260314` | Identifies the logical stream this page belongs to. |
| 65 | 4 | `me` | Page sequence number | `1` | Counts pages per stream; a gap reveals lost pages. |
| 69 | 4 | `ck` | CRC-32 | `0xC27BDBD5 · valid` | CRC-32 (polynomial 0x04C11DB7, not reflected) over the whole page with this field set to zero. This viewer recomputes and compares it. |
| 73 | 1 | `ln` | Page segments | `1` | Number of entries in the lacing table. |
| 74 | 1 | `ln` | Segment table | `35 bytes` | Lacing values: packets are runs of 255s ended by a value below 255. |
| 75 | 8 | `mg` | Opus tags magic | `OpusTags` | Comment header of an Opus stream. |
| 83 | 4 | `ln` | Vendor length | `5 bytes` | |
| 87 | 5 | `me` | Vendor | `codex` | Name of the encoder library. |
| 92 | 4 | `ln` | Comment count | `1` | |
| 96 | 4 | `ln` | Comment length | `10 bytes` | |
| 100 | 10 | `me` | Comment | `TITLE=Test` | NAME=value pair, e.g. TITLE=… or ARTIST=…; UTF-8. |
| 110 | 4 | `mg` | Capture pattern | `OggS` | Marks the start of every page; lets a reader resynchronise after damage. |
| 114 | 1 | `me` | Stream structure version | `0` | Always 0. |
| 115 | 1 | `me` | Header type | `0x4 · last page (EOS)` | Bit 0: page continues a packet; bit 1: first page of a stream; bit 2: last page. |
| 116 | 8 | `me` | Granule position | `960` | Codec-defined position of the last packet that ends on this page; for Opus and Vorbis, a sample count. |
| 124 | 4 | `me` | Stream serial number | `0x20260314` | Identifies the logical stream this page belongs to. |
| 128 | 4 | `me` | Page sequence number | `2` | Counts pages per stream; a gap reveals lost pages. |
| 132 | 4 | `ck` | CRC-32 | `0xC85281A8 · valid` | CRC-32 (polynomial 0x04C11DB7, not reflected) over the whole page with this field set to zero. This viewer recomputes and compares it. |
| 136 | 1 | `ln` | Page segments | `1` | Number of entries in the lacing table. |
| 137 | 1 | `ln` | Segment table | `3 bytes` | Lacing values: packets are runs of 255s ended by a value below 255. |
| 138 | 3 | `da` | Packet | `3 bytes · TOC 0xB8 · config 23 · CELT WB 20 ms` | Codec data: one compressed audio or video packet, or part of one. |

#### `aac` (`tone.aac`, 22 bytes, 8 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 2 | `mg` | Sync word | `FFF, MPEG-4, no CRC` | 12 bits of 1, then the MPEG version bit, layer (always 00) and protection_absent (1 means no CRC). |
| 2 | 1 | `me` | Profile and sample rate | `AAC LC, 44100 Hz` | 2 bits of audio object type minus 1, 4 bits of sampling frequency index, the private bit and the top bit of the channel configuration. |
| 3 | 4 | `ln` | Channels and frame length | `1 channel (mono), 11 bytes, VBR, 1 block` | Channel configuration, four copyright bits, the 13-bit frame length including this header, the 11-bit buffer fullness (0x7FF means variable bit rate) and the number of raw data blocks minus 1. |
| 7 | 4 | `da` | Raw data block | `4 bytes` | Encoded AAC audio: 1024 samples per channel for each block. |
| 11 | 2 | `mg` | Sync word | `FFF, MPEG-4, no CRC` | *(Abbreviated; parser emits the same note as frame 0.)* |
| 13 | 1 | `me` | Profile and sample rate | `AAC LC, 44100 Hz` | *(Abbreviated; parser emits the same note as frame 0.)* |
| 14 | 4 | `ln` | Channels and frame length | `1 channel (mono), 11 bytes, VBR, 1 block` | *(Abbreviated; parser emits the same note as frame 0.)* |
| 18 | 4 | `da` | Raw data block | `4 bytes` | Encoded AAC audio: 1024 samples per channel for each block. |

#### `mkv` (`clip.mkv`, 145 bytes, 74 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | EBML | `0x1A45DFA3` | EBML header: says how to read the rest and which document type it is. |
| 4 | 1 | `ln` | Element size | `35 bytes` | |
| 5 | 2 | `mg` | EBMLVersion | `0x4286` | |
| 7 | 1 | `ln` | Element size | `1 byte` | |
| 8 | 1 | `me` | EBMLVersion value | `1` | |
| 9 | 2 | `mg` | EBMLReadVersion | `0x42F7` | |
| 11 | 1 | `ln` | Element size | `1 byte` | |
| 12 | 1 | `me` | EBMLReadVersion value | `1` | |
| 13 | 2 | `mg` | EBMLMaxIDLength | `0x42F2` | |
| 15 | 1 | `ln` | Element size | `1 byte` | |
| 16 | 1 | `me` | EBMLMaxIDLength value | `4` | |
| 17 | 2 | `mg` | EBMLMaxSizeLength | `0x42F3` | |
| 19 | 1 | `ln` | Element size | `1 byte` | |
| 20 | 1 | `me` | EBMLMaxSizeLength value | `8` | |
| 21 | 2 | `mg` | DocType | `0x4282` | "matroska" or "webm". WebM is the Matroska subset that browsers play. |
| 23 | 1 | `ln` | Element size | `8 bytes` | |
| 24 | 8 | `me` | DocType value | `matroska` | |
| 32 | 2 | `mg` | DocTypeVersion | `0x4287` | |
| 34 | 1 | `ln` | Element size | `1 byte` | |
| 35 | 1 | `me` | DocTypeVersion value | `4` | |
| 36 | 2 | `mg` | DocTypeReadVersion | `0x4285` | |
| 38 | 1 | `ln` | Element size | `1 byte` | |
| 39 | 1 | `me` | DocTypeReadVersion value | `2` | |
| 40 | 4 | `mg` | Segment | `0x18538067` | The single top-level element that holds everything else. |
| 44 | 1 | `ln` | Element size | `100 bytes` | |
| 45 | 4 | `mg` | Info | `0x1549A966` | Segment information: timestamp scale, duration, title, writing apps. |
| 49 | 1 | `ln` | Element size | `30 bytes` | |
| 50 | 3 | `mg` | TimestampScale | `0x2AD7B1` | Nanoseconds per timestamp unit; 1 000 000 means milliseconds. |
| 53 | 1 | `ln` | Element size | `3 bytes` | |
| 54 | 3 | `me` | TimestampScale value | `1000000` | |
| 57 | 2 | `mg` | MuxingApp | `0x4D80` | |
| 59 | 1 | `ln` | Element size | `5 bytes` | |
| 60 | 5 | `me` | MuxingApp value | `codex` | |
| 65 | 2 | `mg` | WritingApp | `0x5741` | |
| 67 | 1 | `ln` | Element size | `12 bytes` | |
| 68 | 12 | `me` | WritingApp value | `make_samples` | |
| 80 | 4 | `mg` | Tracks | `0x1654AE6B` | One TrackEntry per audio, video or subtitle track. |
| 84 | 1 | `ln` | Element size | `42 bytes` | |
| 85 | 1 | `mg` | TrackEntry | `0xAE` | |
| 86 | 1 | `ln` | Element size | `40 bytes` | |
| 87 | 1 | `mg` | TrackNumber | `0xD7` | |
| 88 | 1 | `ln` | Element size | `1 byte` | |
| 89 | 1 | `me` | TrackNumber value | `1` | |
| 90 | 2 | `mg` | TrackUID | `0x73C5` | |
| 92 | 1 | `ln` | Element size | `1 byte` | |
| 93 | 1 | `me` | TrackUID value | `1` | |
| 94 | 1 | `mg` | TrackType | `0x83` | 1 video, 2 audio, 17 subtitle. |
| 95 | 1 | `ln` | Element size | `1 byte` | |
| 96 | 1 | `me` | TrackType value | `2 (audio)` | |
| 97 | 1 | `mg` | CodecID | `0x86` | Codec, such as V_VP8, V_MJPEG, A_OPUS or S_TEXT/UTF8. |
| 98 | 1 | `ln` | Element size | `13 bytes` | |
| 99 | 13 | `me` | CodecID value | `A_PCM/INT/LIT` | |
| 112 | 1 | `mg` | Audio | `0xE1` | |
| 113 | 1 | `ln` | Element size | `13 bytes` | |
| 114 | 1 | `mg` | SamplingFrequency | `0xB5` | |
| 115 | 1 | `ln` | Element size | `4 bytes` | |
| 116 | 4 | `me` | SamplingFrequency value | `8000` | |
| 120 | 1 | `mg` | Channels | `0x9F` | |
| 121 | 1 | `ln` | Element size | `1 byte` | |
| 122 | 1 | `me` | Channels value | `1` | |
| 123 | 2 | `mg` | BitDepth | `0x6264` | |
| 125 | 1 | `ln` | Element size | `1 byte` | |
| 126 | 1 | `me` | BitDepth value | `16` | |
| 127 | 4 | `mg` | Cluster | `0x1F43B675` | A run of blocks sharing one base timestamp. |
| 131 | 1 | `ln` | Element size | `13 bytes` | |
| 132 | 1 | `mg` | Timestamp | `0xE7` | |
| 133 | 1 | `ln` | Element size | `1 byte` | |
| 134 | 1 | `me` | Timestamp value | `0` | |
| 135 | 1 | `mg` | SimpleBlock | `0xA3` | One frame: track number, timestamp relative to the cluster, flags, then the codec data. |
| 136 | 1 | `ln` | Element size | `8 bytes` | |
| 137 | 1 | `me` | Track number | `1` | |
| 138 | 2 | `me` | Relative timestamp | `0` | Added to the cluster's Timestamp. |
| 140 | 1 | `me` | Block flags | `0x80 keyframe` | |
| 141 | 4 | `da` | Frame data | `4 bytes` | Codec data of the frame (or of several laced frames). |

#### `xz` (`note.txt.xz`, 76 bytes, 25 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 6 | `mg` | Signature | `FD 37 7A 58 5A 00` | FD, “7zXZ” and a zero byte: every XZ stream starts with them. |
| 6 | 2 | `me` | Stream flags | `00 04 · CRC-64` | The first byte is 0. The low half of the second names the check of the unpacked data in every block: 0 none, 1 CRC-32, 4 CRC-64, A SHA-256; the other values are reserved. |
| 8 | 4 | `ck` | Header CRC-32 | `0x46B4D6E6 · valid` | CRC-32 of the two stream flags bytes. This viewer recomputes and compares it. |
| 12 | 1 | `ln` | Header size | `12 bytes` | Size of the block header with its CRC-32, stored as a quarter of it minus 1. |
| 13 | 1 | `me` | Block flags | `0x0 · 1 filter` | How many filters the data went through, and which sizes this header gives. |
| 14 | 1 | `me` | Filter 1: ID | `0x21 · LZMA2` | Filters are listed in the order of compressing. LZMA2 comes last; Delta and the BCJ filters before it only rearrange the data so that it packs better. |
| 15 | 1 | `ln` | Filter 1: size of properties | `1 byte` | Bytes of properties that follow. |
| 16 | 1 | `me` | Filter 1: properties | `dictionary of 262144 bytes` | For LZMA2, the size of the dictionary a reader needs; for Delta, how far back the byte to add stands; for BCJ, the address the code is taken to start at. |
| 17 | 3 | `me` | Header padding | `3 bytes` | Zero bytes up to a multiple of 4. |
| 20 | 4 | `ck` | Block header CRC-32 | `0x9C41988F · valid` | CRC-32 of the block header before it. This viewer recomputes and compares it. |
| 24 | 1 | `me` | Chunk 1: control | `0x1 · stored, dictionary reset` | What the chunk holds: 01 and 02 are stored data; from 80 on it is LZMA data, bits 5 and 6 say what to reset, and the low 5 bits start the unpacked size. |
| 25 | 2 | `ln` | Chunk 1: unpacked size | `17 bytes` | Big-endian, minus 1. In LZMA chunks the low 5 bits of the control byte come before it, so a chunk unpacks to at most 2 MB. |
| 27 | 17 | `da` | Chunk 1: stored data | `17 bytes` | Data that would not have become smaller, kept as it is. |
| 44 | 1 | `me` | End of the chunks | `0x00` | A zero control byte ends the LZMA2 data. |
| 45 | 3 | `me` | Block padding | `3 bytes` | Zero bytes up to a multiple of 4. |
| 48 | 8 | `ck` | CRC-64 | `0x3D9ADB07748E2E32 · valid` | CRC-64 of the block's unpacked data. This viewer unpacks the block, recomputes it and compares. |
| 56 | 1 | `me` | Index indicator | `0x00` | Zero where a block header would have its size: the blocks are over and the index starts. |
| 57 | 1 | `ln` | Number of records | `1` | One record for each block of the stream. |
| 58 | 1 | `ln` | Block 1: unpadded size | `41 bytes` | Size of the block in the file: its header, compressed data and check, without the padding. |
| 59 | 1 | `ln` | Block 1: unpacked size | `17 bytes` | Size of the block's data after unpacking. |
| 60 | 4 | `ck` | Index CRC-32 | `0xE700A32 · valid` | CRC-32 of the index from its indicator to its padding. This viewer recomputes and compares it. |
| 64 | 4 | `ck` | Footer CRC-32 | `0x7DF3B61F · valid` | CRC-32 of the backward size and the stream flags after it. This viewer recomputes and compares it. |
| 68 | 4 | `ln` | Backward size | `8 bytes` | Size of the index, stored as a quarter of it minus 1: a reader that starts at the end of the file steps back this far. |
| 72 | 2 | `me` | Stream flags (copy) | `00 04 · as in the header` | The same two bytes as in the stream header. |
| 74 | 2 | `mg` | Footer signature | `59 5A · YZ` | “YZ” ends every XZ stream. |

#### `sevenzip` (`note.7z`, 101 bytes, 35 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 6 | `mg` | Signature | `37 7A BC AF 27 1C` | "7z" followed by BC AF 27 1C. |
| 6 | 2 | `me` | Format version | `0.4` | Major and minor version; 0.4 for files made by current 7-Zip. |
| 8 | 4 | `ck` | Start header CRC | `0xA263A3E7 · valid` | CRC-32 of the next 20 bytes. |
| 12 | 8 | `me` | Next header offset | `0x11` | Counted from byte 32; the header sits at the end so the archive can be written in one pass. |
| 20 | 8 | `ln` | Next header size | `52 bytes` | |
| 28 | 4 | `ck` | Next header CRC | `0xB250AC87 · valid` | |
| 32 | 17 | `da` | Packed data | `17 bytes` | Compressed file contents, one packed stream per folder, in the order the header lists them. |
| 49 | 1 | `mg` | Property ID | `0x1 · Header` | |
| 50 | 1 | `mg` | Property ID | `0x4 · Main streams info` | |
| 51 | 1 | `mg` | Property ID | `0x6 · Pack info` | |
| 52 | 1 | `me` | Pack position | `0` | Where the packed streams start, counted from byte 32. |
| 53 | 1 | `ln` | Pack streams | `1` | |
| 54 | 1 | `mg` | Property ID | `0x9 · Sizes` | |
| 55 | 1 | `ln` | Pack sizes | `17` | |
| 56 | 1 | `me` | Property ID | `0x0 · End` | |
| 57 | 1 | `mg` | Property ID | `0x7 · Unpack info` | |
| 58 | 1 | `mg` | Property ID | `0xB · Folder` | |
| 59 | 1 | `ln` | Folders | `1` | A folder is one chain of coders that produces one or more files. |
| 60 | 1 | `me` | External | `0` | |
| 61 | 3 | `me` | Folder 0 | `Copy` | Coder count, then each coder: ID size and flags, method ID, properties (such as the dictionary size), then bind pairs. |
| 64 | 1 | `mg` | Property ID | `0xC · Coder unpack sizes` | |
| 65 | 1 | `ln` | Unpack sizes | `17` | |
| 66 | 1 | `me` | Property ID | `0x0 · End` | |
| 67 | 1 | `mg` | Property ID | `0x8 · Substreams info` | |
| 68 | 1 | `mg` | Property ID | `0xA · CRC` | |
| 69 | 5 | `ck` | CRC-32 values | `0xAA6EBA66` | |
| 74 | 1 | `me` | Property ID | `0x0 · End` | |
| 75 | 1 | `me` | Property ID | `0x0 · End` | |
| 76 | 1 | `mg` | Property ID | `0x5 · Files info` | |
| 77 | 1 | `ln` | File count | `1` | |
| 78 | 1 | `mg` | Property ID | `0x11 · Names` | |
| 79 | 1 | `ln` | Property size | `19` | |
| 80 | 19 | `me` | Names | `note.txt` | |
| 99 | 1 | `me` | Property ID | `0x0 · End` | |
| 100 | 1 | `me` | Property ID | `0x0 · End` | |

#### `class` (`Hello.class`, 164 bytes, 71 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | Magic | `CA FE BA BE` | 0xCAFEBABE identifies a Java class file. |
| 4 | 2 | `me` | minor_version | `0` | |
| 6 | 2 | `me` | major_version | `65 · Java 21` | Lowest JVM release that can load the class. |
| 8 | 2 | `ln` | constant_pool_count | `12 (entries 1 to count-1)` | Pool size plus one; index 0 is never used. |
| 10..88 | 79 | `me`/`ln` | Constant pool `#1`..`#11` | `Methodref`, `Class`, `NameAndType`, `Utf8` (`java/lang/Object`, `<init>`, `()V`, `Hello`, `Code`, `add`, `(II)I`) | Each `Utf8` entry has `tag` (1 B), `length` (2 B `ln`), `bytes` (`me`). Full 33 rows printed by `DUMP_FIELDS=1 python3.12 docs/formats/research/J6a-checks.py`. |
| 89 | 2 | `me` | access_flags | `0x20 · super` | |
| 91 | 2 | `me` | this_class | `#7 → Hello` | This class, as a Class pool entry. |
| 93 | 2 | `me` | super_class | `#2 → java/lang/Object` | Direct superclass. |
| 95 | 2 | `ln` | interfaces_count | `0` | |
| 97 | 2 | `ln` | fields_count | `0` | |
| 99 | 2 | `ln` | methods_count | `2` | |
| 101 | 2 | `me` | access_flags | `0x0` | (Bare `· —` stripped by adapter fix.) |
| 103 | 2 | `me` | name_index | `#5 → <init>` | |
| 105 | 2 | `me` | descriptor_index | `#6 → ()V` | Type descriptor, e.g. I for int, (Ljava/lang/String;)V for a method. |
| 107 | 2 | `ln` | attributes_count | `1` | |
| 109 | 2 | `me` | attribute_name_index | `#9 → Code` | |
| 111 | 4 | `ln` | attribute_length | `17 bytes` | |
| 115 | 2 | `me` | max_stack | `1` | Deepest operand stack the code needs. |
| 117 | 2 | `me` | max_locals | `1` | Local variable slots, parameters included. |
| 119 | 4 | `ln` | code_length | `5 bytes` | |
| 123 | 1 | `da` | `aload_0` | `pc 0` | reference: Pushes a local variable. (slot 0) |
| 124 | 3 | `da` | `invokespecial #1 java/lang/Object.<init>:()V` | `pc 1` | Calls a constructor, a private method or a superclass method directly. |
| 127 | 1 | `da` | `return` | `pc 4` | Returns void from the method. |
| 128 | 2 | `ln` | exception_table_length | `0` | |
| 130 | 2 | `ln` | attributes_count | `0` | |
| 132 | 2 | `me` | access_flags | `0x8 · static` | |
| 134 | 2 | `me` | name_index | `#10 → add` | |
| 136 | 2 | `me` | descriptor_index | `#11 → (II)I` | Type descriptor, e.g. I for int, (Ljava/lang/String;)V for a method. |
| 138 | 2 | `ln` | attributes_count | `1` | |
| 140 | 2 | `me` | attribute_name_index | `#9 → Code` | |
| 142 | 4 | `ln` | attribute_length | `16 bytes` | |
| 146 | 2 | `me` | max_stack | `2` | Deepest operand stack the code needs. |
| 148 | 2 | `me` | max_locals | `2` | Local variable slots, parameters included. |
| 150 | 4 | `ln` | code_length | `4 bytes` | |
| 154 | 1 | `da` | `iload_0` | `pc 0` | int: Pushes a local variable. (slot 0) |
| 155 | 1 | `da` | `iload_1` | `pc 1` | int: Pushes a local variable. (slot 1) |
| 156 | 1 | `da` | `iadd` | `pc 2` | int: Adds the top two values. |
| 157 | 1 | `da` | `ireturn` | `pc 3` | int: Returns the top value from the method. |
| 158 | 2 | `ln` | exception_table_length | `0` | |
| 160 | 2 | `ln` | attributes_count | `0` | |
| 162 | 2 | `ln` | attributes_count | `0` | |

#### `tiff` (`pages.tiff`, 304 bytes, 92 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 2 | `me` | Byte order | `II · little-endian` | II (Intel) means every number in the file is little-endian, MM (Motorola) big-endian. |
| 2 | 2 | `mg` | TIFF magic | `42` | Always 42, in the byte order just given: 2A 00 or 00 2A. BigTIFF uses 43. |
| 4 | 4 | `ln` | IFD0 offset | `0x8` | Offset of the first image file directory, counted from the byte-order field. |
| 8 | 2 | `ln` | Entry count | `10` | Number of 12-byte entries in this directory; entries are sorted by tag. |
| 10..129 | 120 | `me`/`ln`/`da` | 10 tags in `IFD0` (`ImageWidth` `2 px`, `ImageLength` `2 px`, `BitsPerSample` `8, 8, 8 bit` @ `0x104`, `Compression` `1 · none`, `PhotometricInterpretation` `2 · RGB`, `ImageDescription` `Page 1` @ `0x10A`, `StripOffsets` `280`, `SamplesPerPixel` `3`, `RowsPerStrip` `2 rows`, `StripByteCounts` `12`) | Each tag emits 4 fields: Tag (2 B `me`, note `Tag 0x... in IFD0.`), Type (2 B `me`, note `1 BYTE, 2 ASCII, 3 SHORT, 4 LONG, 5 RATIONAL, 7 UNDEFINED, 13 IFD; the size of one value follows from it.`), Count (4 B `ln`, note `Number of values of that type, not bytes.`), Value / Value offset (4 B `da`/`ln`). | |
| 130 | 4 | `ln` | Next IFD offset | `0x86` | Offset of the next image directory (the next page or a thumbnail); 0 ends the chain. |
| 134 | 2 | `ln` | Entry count | `10` | Number of 12-byte entries in this directory; entries are sorted by tag. |
| 136..255 | 120 | `me`/`ln`/`da` | 10 tags in `IFD1` (same layout; `ImageDescription` `Page 2` @ `0x111`, `StripOffsets` `292`) | Same 4-field pattern per tag as `IFD0`. | |
| 256 | 4 | `ln` | Next IFD offset | `0 · none` | Offset of the next image directory (the next page or a thumbnail); 0 ends the chain. |
| 260 | 6 | `da` | BitsPerSample data | `8, 8, 8 bit` | |
| 266 | 7 | `me` | ImageDescription data | `Page 1` | |
| 273 | 7 | `me` | ImageDescription data | `Page 2` | |
| 280 | 12 | `da` | Strip | `#0 · 12 bytes` | Compressed or raw pixel rows, as the Compression tag says; StripOffsets and StripByteCounts (or the Tile pair) give its place and size. |
| 292 | 12 | `da` | Strip | `#0 · 12 bytes` | Compressed or raw pixel rows, as the Compression tag says; StripOffsets and StripByteCounts (or the Tile pair) give its place and size. |

### Malformed-input test results (`PLAN.md` §7.3) [TESTED]

All 8 compiled parsers were invoked directly on an empty file (`new Uint8Array(0)`, with no short-circuit), the valid sample cut in half, and a copy with a primary 4-byte length/offset field (or segment table for `ogg`) patched to `FF FF FF FF`. `class` additionally tests 2-byte `constant_pool_count` = `FF FF`. **Zero exceptions thrown, zero out-of-bounds fields, zero negative sizes, zero overlapping fields** across all 25 test runs:

| Format | Empty (0 B, parser called directly) | Cut in half | `FF FF FF FF` patch target & result |
| --- | --- | --- | --- |
| `flac` | `0` fields, `short=0` | `10` fields, `short=42`, `bad=0` | `STREAMINFO` length `[5:8]` = `FF FF FF`: `10` fields, `short=90`, `bad=0` |
| `ogg` | `0` fields, `short=None` | `17` fields, `short=70`, `bad=0` | Page 0 segment count `[26]` = `FF` + `[27:31]`: `9` fields, `short=141`, `bad=0` |
| `aac` | `0` fields, `short=None` | `4` fields, `short=None`, `bad=0` | Frame 0 bytes `[3:7]` = `FF FF FF FF`: `4` fields, `short=None`, `bad=1` |
| `mkv` | `0` fields, `short=0` | `36` fields, `short=None`, `bad=3` | EBML header size `[4:8]` = `FF FF FF FF`: `5` fields, `short=145`, `bad=0` |
| `xz` | `0` fields, `short=None` | `13` fields, `short=38`, `bad=0` | Footer backward size `[-8:-4]` = `FF FF FF FF`: `25` fields, `short=None`, `bad=2` |
| `sevenzip` | `0` fields, `short=None` | `8` fields, `short=None`, `bad=1` | `NextHeaderSize` `[20:24]` = `FF FF FF FF`: `35` fields, `short=None`, `bad=2` |
| `class` | `0` fields, `short=0` | `33` fields, `short=81`, `bad=0` | `attribute_length` `[111:115]` = `FF FF FF FF`: `56` fields, `short=4294967410`, `bad=1` (bonus `cp_count` `[8:10]` = `FF FF`: `36` fields, `short=None`, `bad=0`) |
| `tiff` | `0` fields, `short=0` | `51` fields, `short=152`, `bad=2` | `IFD0` offset `[4:8]` = `FF FF FF FF`: `4` fields, `short=304`, `bad=1` |

Remember from `PLAN.md` §3.8: `fmtanat` ignores `res.err`, so `adapter.ts` renders any empty-file, truncation, invalid or checksum-mismatch message via `esc()` inside `render(el)`. Clamp `Math.min(model.short, data.length)` in that message so `class`'s `short=4294967410` (`115 + 0xFFFFFFFF`) reports an end-of-file truncation cleanly.

## 6. Project

No standalone `PROJECT` block. `posters` is a reference gallery chapter; readers inspect the 8 embedded offline samples directly inside `posters#explorer`. No macOS-only command output is invented.

## 7. Practice

New checkpoint `CHECK('posters-explorer-check', 'Format Explorer check', ...)` in `posters#explorer`, immediately after the 8th lab (before `read`):

1. **Q1 (End-of-file directory):** "Which two formats in the explorer jump to a directory or index near the end of the file to read their contents without scanning every data byte?"
   - **XZ and 7-Zip** (right): "An XZ footer's backward size jumps back to its Index, and a 7-Zip signature header's Next header offset jumps past the packed data to its directory."
   - "FLAC and AAC ADTS": "Both are sequential streams of headers followed by audio frames."
   - "Ogg and TIFF": "Ogg is a sequence of self-contained pages; TIFF starts at byte 0 and chains IFDs forward via Next IFD offsets."
   - "Matroska and Java class": "Matroska streams EBML elements sequentially, and a Java class file stores its constant pool near the start."
2. **Q2 (Multi-page TIFF):** "In the `pages.tiff` sample, how does a reader locate the second image after reading `IFD0`?"
   - **Follow `Next IFD offset` to `IFD1`** (right): "TIFF chains pages as linked directories: `IFD0` points to `IFD1` at offset `0x86`, and `IFD1` ends with `0` to terminate the chain."
   - "Read `ImageLength` as a byte offset": "`ImageLength` gives pixel height, not a file offset."
   - "Scan for a second `II*\\0` header": "A multi-page TIFF has only one file header at offset 0."
   - "Double the `StripOffsets` value": "Strips belong to the image described by their own IFD."
3. **Q3 (Shared signature):** "A file begins with `CA FE BA BE`. How do you tell a Java class file from a Mach-O universal binary?"
   - **Read the four version bytes after it** (right): "Both formats share `CAFEBABE` at offset 0, so readers inspect the next four bytes: a class file stores `minor_version` and `major_version` (such as `0` and `65` for Java 21)."
   - "Check if byte order is little-endian": "Both Java class headers and Mach-O fat headers are big-endian."
   - "Check the last two bytes for `YZ`": "`YZ` is the footer signature of an `.xz` stream."
   - "Count `OggS` pages in the header": "`OggS` belongs to Ogg streams, not executables."
4. **Q4 (Checksums inside containers):** "Which statement about integrity checks in the explorer samples is true?"
   - **FLAC checks headers and whole frames** (right): "FLAC protects frame headers with CRC-8 and whole frames with CRC-16, while Ogg and XZ recompute CRC-32 values over pages or headers. AAC ADTS leaves its optional CRC off when `protection_absent` is `1`, and TIFF and Java class carry no file checksums."
   - "Every format here has a mandatory CRC-32": "Matroska (in this sample), Java class, TIFF and CRC-less ADTS have no CRC."
   - "FLAC hashes only its comment tags": "FLAC's MD5 covers the decoded PCM audio samples, not `VORBIS_COMMENT`."
   - "7-Zip checks only the packed file bytes": "Its 32-byte signature header carries both `Start header CRC` and `Next header CRC`."

## 8. Build spec

**Fixes found during J6a verification for `packages/fileanatomy/` (must be applied before building all 8 parsers):**

1. **`ogg.ts` `tour()` deletion bug (critical):** `packages/fileanatomy/build.mjs` currently deletes every `tour(...)` call statement. In `ogg.ts` line 250, `tour(b, B, pages, walk(b, B, pages));` contains the call to `walk()`, so deleting it left `ogg` returning **0 fields**. **Fix:** keep `tour(...)` call statements and only empty `function tour(...)`'s body (esbuild still removes dead code inside the emptied body).
2. **Missing helper `wasm-ops.ts`:** `javaClass.ts` imports `floatText` from `./wasm-ops` (listed in `docs/formats/sources.md` line 57; absent from the trial scratch directory). Copy `wasm-ops.ts` into `packages/fileanatomy/vendor/src/formats/` (no need to stub it in production).
3. **Surviving Turkish text (`209` Turkish chars found in the 8-format bundle before fixing):**
   - `xz.ts`: helper calls `badStep(o, en, tr)`, `broken(en, tr)`, and `name(en, tr)` bypass `t(en, tr)`. Strip their Turkish arguments in `build.mjs`.
   - `javaClass.ts`: `ACC_*` tuples `[mask, name, en, tr]` hold Turkish descriptions. Strip the 4th element.
   - `jvm-ops.ts`: `OPS`/`COND` entries `[en, tr]` hold Turkish descriptions. Strip the 2nd element.
4. **Nested `"this site"` inside template expressions:** `xz.ts:401` embeds `'. This site unpacks the block, recomputes it and compares.'` inside a ternary inside a `t()` template literal. `build.mjs` must recurse into `ConditionalExpression` branches inside `TemplateExpression` spans (as `J6a-checks.py` now does).
5. **Add to `packages/fileanatomy/corrections.mjs` (and run on emitted field text in `adapter.ts` to catch bare literals not wrapped in `t()`):**
   - `['serialization', 'serialisation']` (found in `javaClass.ts` `ACC_TRANSIENT`)
   - `[' · —', '']` (bare em-dash placeholder in `javaClass.ts` `access_flags` when value is `0x0`)
   - `by()` singular bug in `core/bytes.ts:43`: replace `x + ' byte'` with `x === 1 ? '1 byte' : x + ' bytes'` so `'141 byte'` becomes `'141 bytes'`.
6. **`fflate`:** `sevenzip.ts` imports `inflate` (via `fflate` `Unzlib`) only for Deflate-compressed `.7z` archives. For `Copy`/LZMA/LZMA2 `.7z` archives it is unused; keep the stub or include `fflate` if reader-supplied Deflate `.7z` files should unpack.

**Chapter edits (`chapters/ch_ref_posters.py`, by J6a builder):**

- Insert `H2('Format Explorer: eight files byte by byte', 'explorer')`, intro `P`, summary `TABLE`, and the 8 `H3` blurbs + `WIDGET('fmtanat', ...)` labs immediately after `GALLERY()` and before `H2('How to read one', 'read')`.
- Insert `CHECK('posters-explorer-check', 'Format Explorer check', ...)` right after the 8th lab (before `read`).
- Update subtitle (`f'{len(INDEX)} file formats drawn byte by byte by Ange Albertini, plus eight live byte explorers.'`), add the two goals from Section 3, add one summary bullet (`'The Format Explorer opens eight small valid files (FLAC, Ogg, AAC, Matroska, XZ, 7-Zip, Java class and TIFF) byte by byte using the same viewer engine offline.'`), and extend the closing sentence of `glossary-and-next-steps` with `', or inspect any of the eight sample files above.'`
- Add 5 new glossary terms (all verified unused across all 208 chapters; `IFD` is already defined in `formats` and is **not** duplicated here):
  - `('EBML', 'Extensible Binary Meta Language: a binary tree encoding used by Matroska and WebM where every element carries a variable-length ID, size and payload')`
  - `('ADTS', 'Audio Data Transport Stream: a 7- or 9-byte self-synchronising header placed in front of each raw AAC audio frame')`
  - `('granule position', 'a 64-bit counter in each Ogg page header that tracks playback progress in units defined by the codec inside')`
  - `('constant pool', 'the 1-based lookup table near the start of a Java class file holding names, type descriptors and constants referenced by bytecode')`
  - `('bytecode', 'compact stack-machine instructions stored inside a Java class file\'s Code attribute for the JVM to execute')`

**Other files (J6a builder / lead):**

- `tools/make_samples.py`: add generators for the 8 samples above (note `Hello.class` uses `javac -g:none --release 21`, or embed its exact 164 verified bytes so builds without a JDK still produce identical bytes).
- `chapters/samples.py`: register `flac`, `ogg`, `aac`, `mkv`, `xz`, `sevenzip`, `class`, `tiff`.
- `packages/fileanatomy/`: copy the 8 parsers + helpers (including `wasm-ops.ts`), apply the 6 fixes above, clamp `Math.min(model.short, data.length)` in `adapter.ts`, rebuild `src/packs/anatomy.js.gz`.
- `test/formatsviz.py`: add 8 cases covering valid fields, zero OOB/overlap, empty/half/`FF FF FF FF`, keyboard access, 390 px layout and offline `file://`.
- **Lead-only:** raise `ITEMS` in `test/navviz.py` from `1659` to **`1660`** (for `posters-explorer-check`); update `posters` study time (`5 → 55`), generated tables and `dist/`.

**Links out:** `#sound/smaller`, `#sound/reference`, `#video/containers`, `#ble/a2dp`, `#codes/real`, `#formats/magic`, `#formats/mac-formats`, `#formats/packages`, `#formats/metadata`, `#images/practice`. **Links in:** none required (optional future single links from `sound`, `video`, `forensics` per `PLAN.md` §4).

## 9. Open questions for Gotti

1. **`Hello.class` generation without a JDK:** CI/contributor machines may lack `javac`. Should `tools/make_samples.py` emit the verified 164-byte `Hello.class` from a base64 constant (with the Java source and `javac -g:none --release 21` command documented beside it), or require `javac` when regenerating samples?
2. **`fflate` for `sevenzip`:** Our `note.7z` sample uses the `Copy` coder, so `fflate` stays unused. Should `packages/fileanatomy/` keep `fflate` stubbed (smaller pack) or bundle `fflate` `Unzlib` so reader-dropped Deflate `.7z` archives also unpack?
3. **`IFD` glossary term:** `formats` already defines `IFD` (`chapters/ch_found_formats.py`). `tools/consistency.py` checks per-chapter duplicates (line 337) and maps glossary keys globally via `R.term_key` (line 359), so §8 removes `IFD` from `posters`'s glossary and reuses `formats`'s entry (`CLAUDE.md` rule 5). Confirm?
4. **`7-Zip` `7zFormat.txt` primary text:** Raw GitHub could not be fetched by the web tool during research; the 32-byte header fields were confirmed via search snippets and our real `sevenzip.ts` parser + bytes. Acceptable, or wait for manual review of `DOC/7zFormat.txt`?

## 10. Sources

Opened/read 30 December 2026:

1. IETF RFC 9639 — *Free Lossless Audio Codec (FLAC)* (December 2024): https://www.rfc-editor.org/info/rfc9639/
2. Library of Congress FDD `fdd000657` — *FLAC (Free Lossless Audio Codec) Family*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000657.shtml
3. IETF RFC 3533 — *The Ogg Encapsulation Format Version 0* (May 2003, read in full): https://www.rfc-editor.org/rfc/rfc3533.txt
4. MultimediaWiki — *ADTS* (public reference used because ISO/IEC 13818-7 is paywalled; read in full): https://wiki.multimedia.cx/index.php/ADTS
5. IETF RFC 9559 — *Matroska Media Container Format Specification* (October 2024) & RFC 8794 (*EBML*): https://www.rfc-editor.org/rfc/rfc9559.html
6. Tukaani Project — *The .xz File Format* v1.2.1 (2024-04-08, read in full): https://tukaani.org/xz/xz-file-format.txt
7. 7-Zip `DOC/7zFormat.txt` (`ip7z/7zip` on GitHub; raw file inaccessible to browse, header fields confirmed from search snippet and real parser): https://github.com/ip7z/7zip/blob/main/DOC/7zFormat.txt
8. Oracle — *The Java Virtual Machine Specification, Java SE 21 Edition*, Chapter 4 (*The class File Format*): https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-4.html
9. Library of Congress FDD `fdd000022` — *TIFF, Revision 6.0*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000022.shtml
10. Library of Congress FDD `fdd000328` — *BigTIFF*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000328.shtml
