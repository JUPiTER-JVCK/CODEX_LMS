# Research brief: Format Explorer, group 2 (J6b), for chapter `posters`

**[TESTED]**: run by `docs/formats/research/J6b-checks.py` (Python 3.12, `ffmpeg`/`ffprobe` 6.1.1, `isoinfo` 1.1.11, `7z` 23.01, `dcmdump` 3.6.7, Node.js 22, `esbuild`, `typescript`). Sources read 30 December 2026.

> **Reference note:** File Anatomy's parser sources (`aiff.ts`, `caf.ts`, `wav.ts`, `iso.ts`, `dicom.ts`) were inspected from the extracted scratch directory outside the repo and will be added to `packages/fileanatomy/` under Apache-2.0 (Copyright 2026 CycleChain). **`udf.ts` is omitted from the bundle** (UDF is text-only). All explanatory prose below is written anew for the book. Every offset, size, field name, CLI verdict and malformed-input result is verified by `J6b-checks.py`.

## 1. Identity

- **Job:** J6b (J6, second group: 6 formats; 5 live labs + 1 text-only entry for UDF)
- **Chapter:** `posters` (*Poster Gallery: File Formats*), placed in part `ref` (`data/placements.json` `file: 1870`; chapter 207 of 208)
- **Section:** appended inside existing section **`explorer`** (*Format Explorer: thirteen files byte by byte*), **after** the first 8 labs (`flac` through `tiff`) and `posters-explorer-check`, followed by the second checkpoint `posters-explorer-j6b-check` before `where`. **No ID changes.**
- **Needs:** unchanged (`formats`)
- **Estimated minutes (`tools/restructure.py` formula):** **55 → 85 minutes** [TESTED]:
  - `posters` today (with J6a): **55.15** minutes (displayed as **55**)
  - Compact grouped jump list + transition + 6 H3 blurbs + summary table rows (**853** words / 200): **4.27** minutes
  - 5 new `fmtanat` labs (`aiff`, `caf`, `rf64`, `iso`, `dicom`): 5 × 5.00 = **25.00** minutes
  - New checkpoint `posters-explorer-j6b-check` (3 questions): **3.00** minutes
  - **UDF** has text only (no lab), because even the smallest valid UDF image is over 128 KB, nearly all of it empty
  - Total for `posters`: **87.42** minutes (`restructure.in_fives(87.42)` → displayed as **85**; well under the 200-minute ceiling)
- **Combined bundle size (`src/packs/anatomy.js.gz`, 13 parsers: 8 J6a + 5 J6b, `udf.ts` omitted):** [TESTED]
  - J6a only (8 parsers): **`103,591 B`** minified → **`44,388 B`** gzipped level 9 (`turkish=0`, `thisSite=False`)
  - J6a + J6b (13 parsers, `udf.ts` omitted): **`195,854 B`** minified → **`80,140 B`** gzipped level 9 (`turkish=0`, `thisSite=False`)
  - Delta for adding J6b (5 parsers): **`+35,752 B`** gzipped level 9 (**`+47,672 B`** base64 in `pub.html`, well within the 500,000-byte round budget)

## 2. Already in the book

Every chapter below comes earlier than `posters`. Note that `chapters/ch_images.py` has **zero hits** for AIFF, CAF, RF64, ISO 9660, UDF and DICOM (only TIFF/DNG is covered in `images`). J6b links to the locations below and does **not** repeat what they already teach:

| Format | Already in the book (exact location) | What it already says | What J6b adds (and does not repeat) |
| --- | --- | --- | --- |
| **AIFF** | `data/base/system.json` (`say -o file.aiff`), `data/posters/list.txt` (`aiff`, `aiffc`) | `say` can write an AIFF file; posters `aiff` and `aiffc` note big-endian WAV equivalent and compression variant | `FORM`/`AIFF` chunk layout, `COMM` with 80-bit extended-precision sample rate, `SSND` offset and block size |
| **CAF** | None (`café` hits in `html`, `js-basics`, `py-files`, `ch_found_formats.py`, `ch_ai_02_apis.py` are unrelated) | Nothing | `caff` header, signed 64-bit chunk sizes, `desc` (64-bit float sample rate, FourCC, format flags) and `data` (`mEditCount`) |
| **RF64 / BW64** | None directly (related: `formats#everyday` WAV, `sound#bits` PCM) | Standard WAV/PCM concepts only | Breaking WAV's 4 GiB 32-bit size limit with `RF64`, `0xFFFFFFFF` sentinels and the mandatory `ds64` chunk |
| **ISO 9660** | `formats#magic` (`CD001` at 32,769), `sec-files#layouts` (32 KB cavity), `src/ws-9-fmt-a.js` | Signature offset and 32 KB system area cavity | Primary Volume Descriptor (`CD001`), L and M path tables, both-endian (`LSB`/`MSB`) integers, 34-byte directory records and volume terminator |
| **UDF** | None (contrast with Apple's **UDIF** `.dmg` in `formats#packages`) | Nothing on UDF; `UDIF` is Apple's unrelated disk image trailer | ECMA-167 volume recognition sequence (`BEA01`/`NSR02`/`TEA01`), Anchor Volume Descriptor Pointer at sector 256 (`256 × sector size`) and descriptor tag CRCs |
| **DICOM** | `formats#magic` (`DICM` at 128), `sec-files#layouts` (poster `dicom`, 2019 polyglot), `data/posters/list.txt` | 128-byte preamble cavity, `DICM` at offset 128, polyglot note | Part 10 File Meta Information (`0002,xxxx`), explicit VR encoding (`UL`, `OB`, `UI`, `PN`, `US`), invented patient tags and `4 × 4` pixel data |

## 3. Keeping `posters#explorer` easy to use with 14 entries

With 13 live labs (8 from J6a + 5 from J6b) plus 1 text-only entry (UDF), update the `#explorer` heading to **`Format Explorer: thirteen files byte by byte`** and its intro to say **`thirteen live labs`** (no ID changes). Add a compact grouped **jump list** paragraph right after the intro (links to existing H3 IDs, **zero new JS required**):

- **Audio:** [FLAC](#posters/explorer-flac), [Ogg](#posters/explorer-ogg), [AAC](#posters/explorer-aac), [AIFF](#posters/explorer-aiff), [CAF](#posters/explorer-caf), [RF64](#posters/explorer-rf64)
- **Video and images:** [Matroska](#posters/explorer-mkv), [TIFF](#posters/explorer-tiff), [DICOM](#posters/explorer-dicom)
- **Archives:** [XZ](#posters/explorer-xz), [7-Zip](#posters/explorer-sevenzip)
- **Code and discs:** [Java class](#posters/explorer-class), [ISO 9660](#posters/explorer-iso), [UDF](#posters/explorer-udf)

Also add a short transition sentence before `explorer-aiff`:
`The six formats below form the second group: three uncompressed audio wrappers, two optical-disc layouts and one medical image format.`

## 4. After this chapter the reader can

(Add one goal to the existing `posters` goals:)

- Compare how audio wrappers (AIFF, CAF, RF64), optical-disc layouts (ISO 9660, UDF) and medical images (DICOM) solve byte order, 64-bit file sizes and reserved leading cavities.

## 5. Sections

### Summary table rows (appended to `posters#explorer` table, caption updated to *Explorer formats at a glance*)

| Format | Starts with | Layout model | Built-in checks | Poster / earlier link |
| --- | --- | --- | --- | --- |
| AIFF (`.aiff`) | `FORM` ... `AIFF` | Big-endian IFF chunks (`COMM`, `SSND`) | None | [System](#system), posters `aiff`/`aiffc` |
| CAF (`.caf`) | `caff` | Header plus chunks with signed 64-bit sizes | None | None |
| RF64 (`.rf64`) | `RF64` ... `WAVE` | Little-endian RIFF with `ds64` 64-bit sizes | None | [File Formats](#formats/everyday) |
| ISO 9660 (`.iso`) | 32 KB system area, then `CD001` at 32,769 | 2,048-byte sectors, path tables, both-endian fields | None | [File Formats](#formats/magic), [Strange Files](#sec-files/layouts) |
| UDF (`.udf`) | 32 KB system area, then `BEA01` | ECMA-167 descriptors anchored at sector 256 | Tag checksum and CRC-16 (`0x1021`) | Contrast with UDIF in [File Formats](#formats/packages) |
| DICOM (`.dcm`) | 128-byte preamble, then `DICM` | Part 10 meta header, tagged explicit-VR elements | None | [File Formats](#formats/magic), poster `dicom` |

### H3 blurbs and `WIDGET('fmtanat', ...)` blocks

#### `explorer-aiff` (H3): AIFF (`.aiff`)

On macOS, `say -o file.aiff` in [System, Processes and macOS Tools](#system) writes this format, and posters `aiff` and `aiffc` draw its minimal layout. AIFF is a big-endian subtype of Electronic Arts' IFF wrapper: it begins with `FORM`, a 32-bit body size and the form type `AIFF` (or `AIFC` for compressed audio). The mandatory `COMM` chunk stores channels, frame count, sample size and an unusual 80-bit IEEE 754 extended float for the sample rate (`8000 Hz` in the sample). The `SSND` chunk holds a 4-byte offset, a 4-byte block size and the interleaved big-endian PCM samples.

- **Widget:** `lab='aiff'`, `select='Signature'`, `title='Inside an AIFF file'`, `sub='An 86-byte big-endian AIFF file: FORM header, COMM chunk with 80-bit sample rate and 16 silent 16-bit PCM frames.'`

#### `explorer-caf` (H3): CAF (`.caf`)

Apple's Core Audio Format (`.caf`) was designed to avoid the 4 GiB limit of 32-bit chunk sizes in AIFF and WAV. Every file opens with `caff`, a 16-bit version (`1`) and reserved flags (`0`). Each chunk begins with a four-character type and a signed **64-bit** big-endian size; only the `data` chunk may store `-1` to mean the audio runs to the end of the file. First comes the mandatory `desc` chunk (64-bit float sample rate, codec FourCC such as `lpcm`, format flags and packet sizing), followed by `data`, which starts with a 4-byte edit count before the audio frames.

- **Widget:** `lab='caf'`, `select='Signature'`, `title='Inside a CAF file'`, `sub='A 100-byte Core Audio Format file: caff header, desc chunk and data chunk with 16 silent 16-bit PCM frames.'`

#### `explorer-rf64` (H3): RF64 (`.rf64`)

A classic WAV file stores its total size and `data` chunk size in 32-bit unsigned fields, so it stops just under 4 GiB. RF64 (and its ITU-R BS.2088 successor BW64) keeps the familiar little-endian `WAVE` chunks but replaces the top signature with `RF64` and puts `0xFFFFFFFF` as a sentinel in any 32-bit size field that overflows. The very first chunk is `ds64`, which holds the real 64-bit file size, `data` size and sample count. The sample uses `0xFFFFFFFF` in both size fields even though it holds only 32 bytes of PCM, so you can see the pointer jump straight to `ds64`.

- **Widget:** `lab='rf64'`, `select='Signature'`, `title='Inside an RF64 file'`, `sub='A 112-byte RF64/WAVE file: 0xFFFFFFFF sentinels pointing to the mandatory ds64 chunk for 64-bit sizes.'`

#### `explorer-iso` (H3): ISO 9660 (`.iso`)

Earlier chapters note that an ISO 9660 disc image puts `CD001` at byte `32,769` ([File Formats](#formats/magic)) after a 32 KB system area ([Strange Files](#sec-files/layouts)). Everything sits in 2,048-byte sectors. At sector 16 (`0x8000` = `32,768`), the Primary Volume Descriptor holds volume names, total sector count, pointers to little-endian (`L`) and big-endian (`M`) path tables, and a 34-byte root directory record. Many numeric fields are **both-endian**: stored twice, once little-endian and once big-endian, so both kinds of CPU can read them without swapping bytes. To keep this book small, the lab stores only a **slice** of sectors 16 to 21 (`12,288` bytes, no 32 KB block of zeros); the viewer restores those 32,768 zero bytes in memory so every offset matches a real disc image, and folds the empty system area into one line instead of drawing 32,768 hex cells.

- **Widget:** `lab='iso'`, `select='Standard identifier'`, `title='Inside an ISO 9660 slice (sectors 16 to 21)'`, `sub='A 12,288-byte slice of a 45,056-byte ISO 9660 image with L and M path tables; the 32 KB zero system area is restored in memory so CD001 sits at real offset 32,769.'`

#### `explorer-udf` (H3): UDF (`.udf`)

Do not confuse Universal Disk Format (**UDF**) with Apple's **UDIF** `.dmg` container in [File Formats](#formats/packages). UDF is a cross-platform optical-disc file system based on ECMA-167. Like ISO 9660, it leaves the first 32 KB empty for boot code, then places volume recognition descriptors (`BEA01`, `NSR02` or `NSR03`, and `TEA01`) starting at sector 16. Unlike ISO 9660, its main entry point is the **Anchor Volume Descriptor Pointer** (AVDP) at sector **256** (`256 × sector size`, for example `131,072` bytes with 512-byte sectors or `524,288` bytes with 2,048-byte sectors), with descriptor tags checked by a byte sum and a 16-bit CRC (`0x1021`). Because even the smallest valid UDF image is over 128 KB and nearly all of it is empty, this book explains the layout in text and omits a UDF sample file.

#### `explorer-dicom` (H3): DICOM (`.dcm`)

Poster `dicom` and [Strange Files](#sec-files/layouts) show the 128-byte free preamble before `DICM` at offset `128`, which a 2019 researcher used to build a valid Windows/DICOM polyglot. After `DICM`, a Part 10 file carries File Meta Information (group `0x0002`, here Explicit VR Little Endian), followed by tagged data elements where each tag is two 16-bit numbers `(group, element)`, a two-letter **Value Representation** (`VR`) such as `PN` (person name) or `US` (unsigned short), a length and the value. Certain VRs such as `OB` and `OW` add two reserved zero bytes and a 32-bit length. This sample contains **invented** patient data only (`EXAMPLE^ADA`, ID `CODEX-0001`), UUID-derived `2.25.` UIDs (including, for demonstration only, the Implementation Class UID), and a tiny `4 × 4` 8-bit greyscale gradient. It is a readable Part 10 file, not a complete clinical image.

- **Widget:** `lab='dicom'`, `select='DICOM prefix'`, `title='Inside a synthetic DICOM file'`, `sub='A 696-byte DICOM Part 10 file with invented patient EXAMPLE^ADA (CODEX-0001), 2.25. UIDs and a 4 × 4 8-bit greyscale image.'`

**Claims.**
- AIFF `FORM`/`AIFF`, `COMM` with 80-bit extended sample rate, `SSND` offset/block size, EA IFF 85 parent: [SOURCE 1, 2, 3, 4] and [TESTED] (`ffprobe`, `ffmpeg`).
- CAF `caff`, version 1, signed 64-bit chunk size (`-1` allowed for `data`), `desc` 64-bit float rate and FourCC, `data` `mEditCount`: [SOURCE 5, 6] and [TESTED] (`ffprobe`, `ffmpeg`).
- RF64 `RF64`/`WAVE`, `0xFFFFFFFF` sentinels, `ds64` chunk with 64-bit sizes, BW64 / ITU-R BS.2088 successor: [SOURCE 7, 8, 9] and [TESTED] (`ffprobe`, `ffmpeg`).
- ISO 9660 2,048-byte sectors, 32 KB system area, `CD001` at sector 16 + 1 (`32,769`), L and M path tables, both-endian fields, volume terminator `255`: [SOURCE 10] and [TESTED] (`isoinfo -p`, `isoinfo -l`, `7z l`).
- UDF ECMA-167 recognition sequence (`BEA01`/`NSR02`/`TEA01`), AVDP at sector 256 (`256 × sector size`), descriptor tag checksum and CRC-16 (`0x1021`): [SOURCE 11, 12].
- DICOM PS3.10 128-byte preamble, `DICM` at 128, group `0x0002` File Meta Information, explicit VR encoding, `OB` reserved bytes + 32-bit length, `2.25.` UID rule (PS3.5 B.2 advises against `2.25.` for Implementation Class UID): [SOURCE 13] and [TESTED] (`dcmdump`).

## 6. Samples and real tool verdicts

All samples are deterministic, small and built from scratch inside `J6b-checks.py` (none written into `data/samples/` yet).

| Lab ID | File name | Bytes | Fields | SHA-256 | Real CLI tool verdict |
| --- | --- | ---: | ---: | --- | --- |
| `aiff` | `tone.aiff` | 86 | 14 | `b633df2b4cd81ecc5ae9f33352653a1d6af346e073e892f840068333f6cc5f24` | `ffprobe` OK (`pcm_s16be`, 8000 Hz, 1 ch, 0.002 s); `ffmpeg` decode `rc=0` |
| `caf` | `tone.caf` | 100 | 16 | `b1716106c4cccb7dd9a12eabcad4511fa683f6a98c0328400ae8f2889c82349f` | `ffprobe` OK (`pcm_s16be`, 8000 Hz, 1 ch, 0.002 s); `ffmpeg` decode `rc=0` |
| `rf64` | `tone.rf64` | 112 | 20 | `d05797e9122999f42d7323f8f145ec736ba9a62cdab2621edb359abf874badc1` | `ffprobe` OK (`pcm_s16le`, 8000 Hz, 1 ch, 0.002 s); `ffmpeg` decode `rc=0` |
| `iso` | `disc.iso.slice` (from 45,056 B `disc.iso`) | 12,288 (slice) | 85 (with 32 KB prefix) | `9d8f0962379a4efd358b87693af0265fd5806e800465b875bc600d9969b692e5` | Full `disc.iso` (`6f42bcc2fdf92328788a06e452eae99725111d5a08bf2a66d14aff005f365c97`): `isoinfo -p` `rc=0` (`Path table starts at block 18, size 10 \| 1:    1 14`), `isoinfo -l` `rc=0` (`HI.TXT;1`), `7z l` `rc=0` (`HI.TXT`). Bare slice fails `isoinfo` (`rc=255`). |
| `udf` | *Omitted* | N/A | N/A | N/A | Even the smallest valid UDF image is over 128 KB, nearly all of it empty; text-only entry, `udf.ts` omitted from pack. |
| `dicom` | `synth.dcm` | 696 | 96 | `ba67859dc9ea556b85a20eb346fffe73112e6244a253ea1ff1ffcc75c6164eda` | `dcmdump` `rc=0` (`EXAMPLE^ADA`, `CODEX-0001` verified) |

### Exact emitted fields matching `DUMP_FIELDS=1` [TESTED]

Every row below comes verbatim from running the compiled parsers inside `J6b-checks.py` with the Turkish/tour stripping and `corrections.mjs` pipeline (`DUMP_FIELDS=1 python3.12 docs/formats/research/J6b-checks.py`). Zero fields omitted for `aiff`, `caf`, and `rf64`; concise summary rows used only for repetitive fields/padding in `iso` and `dicom` where explicitly noted.

#### `aiff` (`tone.aiff`, 86 bytes, 14 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | Signature | `FORM` | An EA IFF 85 container, big-endian. |
| 4 | 4 | `ln` | FORM size | `78 bytes` | Size of everything after this field: the form type and all chunks. |
| 8 | 4 | `mg` | Form type | `AIFF` | AIFF is the original format with plain PCM; AIFC is AIFF-C, which adds a compression type. |
| 12 | 4 | `me` | Chunk ID | `COMM` | Common chunk: channels, frame count, sample size and sample rate; in AIFF-C the compression type too. |
| 16 | 4 | `ln` | Chunk size | `18 bytes` | Size of the chunk data, excluding this header and the pad byte. |
| 20 | 2 | `me` | Channels | `1` | 1 mono, 2 stereo; samples of all channels are interleaved. |
| 22 | 4 | `me` | Sample frames | `16` | Sample frames in the sound data. A frame holds one sample of every channel. |
| 26 | 2 | `me` | Sample size | `16 bit` | Bits per sample, 1 to 32 for PCM, stored in whole bytes. For compressed sound, the size before compression. |
| 28 | 10 | `me` | Sample rate | `8000 Hz` | Sample frames per second, as an 80-bit extended float: a sign bit, a 15-bit exponent and a 64-bit mantissa. |
| 38 | 4 | `me` | Chunk ID | `SSND` | Sound data chunk: the audio itself. |
| 42 | 4 | `ln` | Chunk size | `40 bytes` | Size of the chunk data, excluding this header and the pad byte. |
| 46 | 4 | `ln` | Offset | `0 bytes` | Bytes to skip before the first frame; zero unless the sound is aligned to disk blocks. |
| 50 | 4 | `ln` | Block size | `0 bytes` | Size of the blocks the sound is aligned to; zero when it is not aligned. |
| 54 | 32 | `da` | Sound data | `32 bytes · 16 frames · 0.002 s` | PCM, big-endian. Channels are interleaved, one sample of each at a time. |

#### `caf` (`tone.caf`, 100 bytes, 16 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | Signature | `caff` | File type of a Core Audio Format file. All fields are big-endian; the audio may be either. |
| 4 | 2 | `me` | File version | `1` | 1 for files that follow the CAF 1.0 specification. |
| 6 | 2 | `me` | File flags | `0x0` | Reserved by Apple; 0 in version 1. Readers ignore other values. |
| 8 | 4 | `me` | Chunk type | `desc` | Audio Description chunk: sample rate, format, packet size and channels. It must come first. |
| 12 | 8 | `ln` | Chunk size | `32 bytes` | Size of the data after this 12-byte header, a signed 64-bit number. Only the data chunk may say -1, and then it is the last one. |
| 20 | 8 | `me` | Sample rate | `8000 Hz` | Frames per second, as a 64-bit float. |
| 28 | 4 | `me` | Format ID | `lpcm · Linear PCM` | Codec of the data chunk, as a four-character code. |
| 32 | 4 | `me` | Format flags | `0x0 · signed integer, big-endian` | Its meaning depends on the format: two bits for PCM, the MPEG-4 audio object type for AAC, the source bit depth for Apple Lossless. |
| 36 | 4 | `me` | Bytes per packet | `2 bytes` | 0 when packets differ in size; the pakt chunk then lists them. |
| 40 | 4 | `me` | Frames per packet | `1` | 1 for PCM; 0 when it differs from packet to packet. |
| 44 | 4 | `me` | Channels per frame | `1` | A frame holds one sample of every channel. |
| 48 | 4 | `me` | Bits per channel | `16 bit` | Bits of one sample; the specification sets 0 for compressed formats. |
| 52 | 4 | `me` | Chunk type | `data` | Audio Data chunk: an edit count and then the audio itself. |
| 56 | 8 | `ln` | Chunk size | `36 bytes` | Size of the data after this 12-byte header, a signed 64-bit number. Only the data chunk may say -1, and then it is the last one. |
| 64 | 4 | `me` | Edit count | `0` | Goes up each time the audio changes; the ovvw and peak chunks keep the count they were made from. |
| 68 | 32 | `da` | Audio data | `32 bytes · 16 frames · 0.002 s` | Packets one after another, in the format the desc chunk gives. In PCM a packet is one frame, the samples of all channels interleaved. |

#### `rf64` (`tone.rf64`, 112 bytes, 20 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 4 | `mg` | Signature | `RF64` | RIFF with 64-bit sizes, for audio over 4 GiB: the same chunks as WAV, plus ds64. Little-endian. |
| 4 | 4 | `ln` | RF64 size | `0xFFFFFFFF · in ds64` | FFFFFFFF means that the size is in the ds64 chunk, which must come first. |
| 8 | 4 | `mg` | Form type | `WAVE` | WAVE marks a waveform audio file. |
| 12 | 4 | `me` | Chunk ID | `ds64` | 64-bit sizes: the ones that do not fit the 32-bit fields of an RF64 or BW64 file. |
| 16 | 4 | `ln` | Chunk size | `28 bytes` | Size of the chunk data, excluding this header and the pad byte. |
| 20 | 8 | `ln` | RF64 size (64-bit) | `104 bytes` | File size minus 8. Used when the 32-bit size at offset 4 is FFFFFFFF. |
| 28 | 8 | `ln` | data size (64-bit) | `32 bytes` | Size of the audio. Used when the 32-bit size of the data chunk is FFFFFFFF. |
| 36 | 8 | `me` | Sample count (64-bit) | `16` | Used when the 32-bit sample count in the fact chunk is FFFFFFFF. |
| 44 | 4 | `ln` | Table length | `0` | Entries that follow: the 64-bit sizes of chunks other than data. |
| 48 | 4 | `me` | Chunk ID | `fmt ` | Format chunk: codec, channels, sample rate and sample size. |
| 52 | 4 | `ln` | Chunk size | `16 bytes` | Size of the chunk data, excluding this header and the pad byte. |
| 56 | 2 | `me` | Format tag | `0x1 · PCM` | Codec of the data chunk. 1 is plain PCM, 0xFFFE means the real codec is the sub-format GUID below. |
| 58 | 2 | `me` | Channels | `1` | 1 mono, 2 stereo; samples of all channels are interleaved. |
| 60 | 4 | `me` | Sample rate | `8000 Hz` | Samples per second per channel. |
| 64 | 4 | `me` | Byte rate | `16000 byte/s` | Sample rate × block align; lets players compute durations. |
| 68 | 2 | `me` | Block align | `2 bytes` | Bytes in one sample frame (all channels). |
| 70 | 2 | `me` | Bits per sample | `16 bit` | |
| 72 | 4 | `me` | Chunk ID | `data` | The audio samples themselves. |
| 76 | 4 | `ln` | Chunk size | `0xFFFFFFFF · 32 bytes (ds64)` | Size of the chunk data, excluding this header and the pad byte. |
| 80 | 32 | `da` | Sample data | `32 bytes · 16 frames · 0.002 s` | Interleaved samples, one block-align sized frame at a time. PCM above 8 bits is signed little-endian. |

#### `iso` (`disc.iso.slice` with 32,768 zero bytes restored in memory, 45,056 bytes virtual, 85 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 32768 | `da` | System area | `zeros` | Sectors 0 to 15, 32 KiB the ISO 9660 standard leaves to the system: zeros, or an MBR and partition table on hybrid images that also boot from USB. Not drawn in the hex view (folded to one line). |
| 32768 | 1 | `mg` | Descriptor type | `1 · Primary volume descriptor` | |
| 32769 | 5 | `mg` | Standard identifier | `CD001` | |
| 32774 | 1 | `me` | Version | `1` | |
| 32775 | 1 | `me` | Volume flags | `0` | |
| 32776 | 32 | `me` | System identifier | `CODEX` | |
| 32808 | 32 | `me` | Volume identifier | `CODEX_DEMO` | The name of the volume. Windows and macOS usually give the disc this name. |
| 32840 | 8 | `me` | Unused | `8 bytes` | |
| 32848 | 8 | `ln` | Volume space size | `22 sectors (45056 bytes)` | Stored twice: little-endian, then big-endian. |
| 32856 | 32 | `me` | Escape sequences | `none` | %/@, %/C or %/E mark a Joliet descriptor with UCS-2 names (levels 1 to 3). |
| 32888 | 4 | `ln` | Volume set size | `1` | Stored twice: little-endian, then big-endian. |
| 32892 | 4 | `ln` | Volume sequence number | `1` | Stored twice: little-endian, then big-endian. |
| 32896 | 4 | `ln` | Logical block size | `2048 bytes` | Stored twice: little-endian, then big-endian. |
| 32900 | 8 | `ln` | Path table size | `10 bytes` | Stored twice: little-endian, then big-endian. |
| 32908 | 4 | `me` | L path table | `sector 18` | Little-endian path table. |
| 32912 | 4 | `me` | Optional L path table | `0` | |
| 32916 | 4 | `me` | M path table | `sector 19` | Big-endian path table. |
| 32920 | 4 | `me` | Optional M path table | `0` | |
| 32924..32957 | 34 | `ln`/`me` | Root directory record (10 fields) | extent `sector 20 (0xA000)`, length `2048 bytes`, `2026-01-01 00:00:00 +0000`, flags `0x2 directory`, id `.` | Identical layout to sector 20 `.` entry below. |
| 32958..33650 | 693 | `me` | PVD text IDs, timestamps & flags (12 fields) | Publisher `CODEX`, Data preparer `make_samples`, Creation/Mod `2026-01-01 00:00:00`, Version `1`, Reserved `0` | |
| 33651..34815 | 1165 | `da` | Application use (`512 bytes`) & Reserved (`653 bytes`) | | |
| 34816 | 1 | `mg` | Descriptor type | `255 · Volume descriptor set terminator` | |
| 34817 | 5 | `mg` | Standard identifier | `CD001` | |
| 34822 | 1 | `me` | Version | `1` | |
| 34823 | 2041 | `da` | Reserved | `2041 bytes` | |
| 36864 | 10 | `me` | Directory 1 (L path table) | `(root) · sector 20 · parent 1` | Name length, extended attribute length, extent location, parent directory number, name. |
| 36874 | 2038 | `da` | Sector padding | `2038 bytes` | |
| 38912 | 10 | `me` | Directory 1 (M path table) | `(root) · sector 20 · parent 1` | Name length, extended attribute length, extent location, parent directory number, name. |
| 38922 | 2038 | `da` | Sector padding | `2038 bytes` | |
| 40960..40993 | 34 | `ln`/`me` | Dir record `.` (10 fields) | extent `sector 20 (0xA000)`, `2048 bytes`, `0x2 directory` | |
| 40994..41027 | 34 | `ln`/`me` | Dir record `..` (10 fields) | extent `sector 20 (0xA000)`, `2048 bytes`, `0x2 directory` | |
| 41028..41068 | 41 | `ln`/`me` | Dir record `HI.TXT;1` (10 fields) | extent `sector 21 (0xA800)`, `17 bytes`, flags `0x0`, id `HI.TXT;1` | |
| 41069 | 1 | `me` | Padding | `1 byte` | |
| 41070 | 1938 | `da` | Sector padding | `1938 bytes` | |
| 43008 | 17 | `da` | File data | `17 bytes` | `hello from codex\n` |
| 43025 | 2031 | `da` | Sector padding | `2031 bytes` | |

#### `dicom` (`synth.dcm`, 696 bytes, 96 fields)

| Offset | Size | Group | Name | Value | Note |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 128 | `da` | Preamble | `128 zero bytes` | 128 bytes for application use, usually zero; a TIFF header here lets one file be both TIFF and DICOM. |
| 128 | 4 | `mg` | DICOM prefix | `DICM` | The four letters "DICM" mark a DICOM Part 10 file. |
| 132 | 12 | `me`/`ln` | `(0002,0000)` File Meta Info Group Length | `UL`, `4 bytes`, `180 bytes` | Tag (132), VR (136), Length (138), Value (140). |
| 144 | 14 | `me`/`ln`/`da` | `(0002,0001)` File Meta Info Version | `OB`, Reserved `0` (150), `2 bytes`, `00 01` | Two zero reserved bytes before 32-bit length. |
| 158..271 | 114 | `me`/`ln` | `(0002,0002)`, `(0002,0003)`, `(0002,0010)` | Secondary Capture (`1.2.840.10008.5.1.4.1.1.7`), SOP UID (`2.25.333677724817519430117745131501966788079`), Explicit VR Little Endian (`1.2.840.10008.1.2.1`) | Each emits Tag (4 B), VR `UI` (2 B), Length (2 B), Value. |
| 272..323 | 52 | `me`/`ln` | `(0002,0012)` Implementation Class UID | `UI`, `44 bytes`, `2.25.108200458153000713003058600364275496316` | Demo only; PS3.5 B.2 advises against `2.25.` for Implementation Class UID. |
| 324..409 | 86 | `me`/`ln` | `(0008,0016)` SOP Class UID & `(0008,0018)` SOP Instance UID | Same UIDs as group `0x0002` | |
| 410..435 | 26 | `me`/`ln` | `(0008,0020)` Study Date & `(0008,0060)` Modality | `DA` `2026-01-01`, `CS` `OT` | |
| 436 | 20 | `me`/`ln` | `(0010,0010)` Patient Name | `PN`, `12 bytes`, `EXAMPLE^ADA` | Invented patient. Tag (436), VR (440), Length (442), Value (444). |
| 456 | 18 | `me`/`ln` | `(0010,0020)` Patient ID | `LO`, `10 bytes`, `CODEX-0001` | Invented ID. Tag (456), VR (460), Length (462), Value (464). |
| 474 | 52 | `me`/`ln` | `(0020,000D)` Study Instance UID | `UI`, `44 bytes`, `2.25.283040356164495291649081734920018472266` | |
| 526 | 52 | `me`/`ln` | `(0020,000E)` Series Instance UID | `UI`, `44 bytes`, `2.25.296153704439951436789046538315904255971` | |
| 578..667 | 90 | `me`/`ln` | Image pixel geometry (7 tags, 4 fields each) | `(0028,0002)` `1`, `(0028,0004)` `MONOCHROME2`, `(0028,0010)` `4 px`, `(0028,0011)` `4 px`, `(0028,0100)` `8 bit`, `(0028,0101)` `8 bit`, `(0028,0102)` `7`, `(0028,0103)` `0` | Tag `(0028,0103)` ends at offset `667` (Value `0` at `666..667`). |
| 668 | 4 | `me` | Tag | `(7FE0,0010)` | Group and element number, two 16-bit values; odd groups are private. |
| 672 | 2 | `me` | VR | `OB · other byte` | Value representation: the data type of the value, as two letters. |
| 674 | 2 | `me` | Reserved | `0` | Two zero bytes before the 32-bit length of OB, OW, SQ, UN, UT and similar VRs. |
| 676 | 4 | `ln` | Length | `16 bytes` | Value length in bytes; always even. |
| 680 | 16 | `da` | Pixel data | `4 × 4 px × 8 bit · 16 bytes` | Uncompressed pixels, row by row; Bits Allocated bits per sample. |

### Malformed-input test results (`PLAN.md` §7.3) [TESTED]

**Zero exceptions, zero OOB, zero negative sizes, zero overlapping fields** across all cases:

| Format | Valid | Empty (0 B) | Cut in half | `FF FF FF FF` patch |
| --- | --- | --- | --- | --- |
| `aiff` | 14 fields, `bad=0` | 0 fields | 10 fields (`short=43`) | 14 fields (`short=None`) |
| `caf` | 16 fields, `bad=0` | 0 fields | 12 fields (`short=None`) | 6 fields (`short=None`) |
| `rf64` | 20 fields, `bad=0` | 0 fields | 11 fields (`short=None`) | 10 fields (`short=None`) |
| `iso` (full / prefixed slice) | 85 fields, `bad=0` | 0 fields | 1 field (`short=22528`) | 85 fields (`short=None`) |
| `iso` (bare 12 KB slice, no prefix) | 1 field (`short=12288`) | 0 fields | 1 field (`short=6144`) | 1 field (`short=12288`) |
| `dicom` | 96 fields, `bad=0` | 0 fields | 31 fields (`short=348`) | 6 fields (`short=696`) |

## 7. Practice

New checkpoint `CHECK('posters-explorer-j6b-check', 'Format Explorer check: audio, discs and DICOM', ...)` placed after the DICOM lab (before `where`):

1. **Q1 (Breaking 4 GiB in audio):** "How does RF64 store an audio file larger than 4 GiB while keeping standard WAV chunks?"
   - **`0xFFFFFFFF` sentinels pointing to a `ds64` chunk** (right)
   - `Switching every integer field to big-endian`
   - `Adding a 128-byte preamble before the header`
   - `Storing sizes in both byte orders side by side`
   - Explanation: "RF64 keeps WAV's little-endian chunk layout, writes `0xFFFFFFFF` in any 32-bit size field that overflows, and puts a mandatory `ds64` chunk first to hold the real 64-bit file, data and sample counts. Big-endian integers belong to AIFF, the 128-byte preamble to DICOM Part 10, and both-endian fields to ISO 9660."
2. **Q2 (Optical-disc cavities):** "Why does the ISO 9660 lab slice start at offset `32,768` (`0x8000`)?"
   - **The first 16 sectors are the reserved system area** (right)
   - `The first 32 KB are compressed with LZMA2 chunks`
   - `The UDF anchor pointer occupies sectors 0 to 15`
   - `DICOM stores its file preamble in that 32 KB gap`
   - Explanation: "ISO 9660 reserves sectors 0 to 15 (32,768 bytes) for the system area, so the Primary Volume Descriptor (`CD001`) starts at sector 16 (`0x8000`). The book omits those 32 KB of zeros and restores them in memory so every offset matches a real disc image. In UDF, the AVDP sits at sector 256 (`256 × sector size`), and DICOM's preamble is 128 bytes."
3. **Q3 (DICOM structure):** "In a DICOM Part 10 file, what immediately follows the 128-byte preamble and `DICM` prefix?"
   - **File Meta Information in group `0x0002`** (right)
   - `The raw pixel array without a header`
   - `A 2,048-byte disc volume descriptor`
   - `An 80-bit floating-point sample rate`
   - Explanation: "Group `0x0002` holds File Meta Information (storage class, instance UID and transfer syntax, here Explicit VR Little Endian) before the patient and image tags. Pixel data sits near the end under tag `(7FE0,0010)`, volume descriptors belong to ISO 9660 and UDF, and the 80-bit float sample rate belongs to AIFF's `COMM` chunk."

## 8. Build spec & glossary

**Build-time fixes needed in `packages/fileanatomy/`:**
1. **`iso.ts:352` hardcoded singular:** replace `'8 byte'` with `'8 bytes'` in `build.mjs` (caught by `J6b-checks.py`).
2. **`dicom.ts` `VRS` table:** strip the Turkish 2nd element of every `[en, tr]` 2-tuple in `VRS` (same pattern as `jvm-ops.ts`).
3. **`iso` adapter wrapper & hex drawing:** in `packages/fileanatomy/src/adapter.ts`, prepend `new Uint8Array(32768)` when adapting `iso` so the 12,288-byte slice displays real disc offsets (`CD001` at `32769`). In `fmtanat`, **do not draw the 32,768 zero bytes** (avoids ~100k DOM nodes / ~2.6 s on a slow phone): fold the system area into one line (`0x0000 to 0x7FFF: 32,768 zero bytes, not drawn`), and start `hexHTML` with `from: 32768` (`0x8000`) at the real offsets. Keep `"System area"` in the field table; clicking it must not throw an error.
4. **Omit `udf.ts`:** do not copy or bundle `udf.ts` into `src/packs/anatomy.js.gz` (13 parsers total: 8 J6a + 5 J6b).
5. **`bytes.ts`:** `H2` is **already exported** (no change needed).
6. **Exact chapter metadata updates in `chapters/ch_ref_posters.py`:**
   - Heading: `H2('Format Explorer: thirteen files byte by byte', 'explorer')` (keep ID `'explorer'`).
   - Intro: replace `'eight live labs'` with `'thirteen live labs'`.
   - Subtitle: `f'{len(INDEX)} file formats drawn byte by byte by Ange Albertini, plus thirteen live byte explorers.'`
   - Minutes: `85` (`87.42` via `restructure.in_fives`).
   - Add the goal from §4.
   - Summary bullet: replace `'eight small valid files'` wording to match thirteen labs (and add `'A second group covers big-endian AIFF, 64-bit CAF and RF64 audio, an ISO 9660 disc slice, UDF structure in text, and a synthetic DICOM image.'`).
   - Update closing sentence of `glossary-and-next-steps`: `'Back to the [Contents](#contents), or on to the [Cheat Sheets](#cheats), or inspect any of the thirteen sample files above.'`

**New glossary terms (none collide with existing chapters):**
- `('ds64', 'the mandatory first chunk in an RF64 or BW64 audio file holding 64-bit sizes that overflow WAV\'s 32-bit fields')`
- `('both-endian', 'an ISO 9660 integer stored twice side by side: once little-endian and once big-endian')`
- `('AVDP', 'Anchor Volume Descriptor Pointer: the entry-point descriptor in a UDF disc image, placed at sector 256 (byte 256 × sector size)')`
- `('VR', 'Value Representation: a two-letter data-type code (such as PN, US or OB) inside each explicit-VR DICOM element')`

## 9. Sources

Fetched/checked 30 December 2026 (all **HTTP 200 OK**; no remaining `UNVERIFIED` claims):
1. Apple Computer — *Audio Interchange File Format (AIFF), Version 1.3* (58,965 B PDF, HTTP 200): https://mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-1.3.pdf
2. Apple Computer — *AIFF-C Draft Specification (9/26/91)* (91,987 B PDF, HTTP 200): https://mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-C.9.26.91.pdf
3. Library of Congress FDD `fdd000005` — *AIFF (Audio Interchange File Format)*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000005.shtml
4. Library of Congress FDD `fdd000115` — *IFF (EA Interchange File Format 1985)*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000115.shtml
5. Apple Developer Archive — *Core Audio Format Specification 1.0*: https://developer.apple.com/library/archive/documentation/MusicAudio/Reference/CAFSpec/CAF_spec/CAF_spec.html
6. Library of Congress FDD `fdd000591` — *Apple Core Audio Format (CAF)*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000591.shtml
7. EBU — *Tech 3306 v1.1: MBWF / RF64: An extended File Format for Audio* (196,286 B PDF, HTTP 200): https://tech.ebu.ch/docs/tech/tech3306v1_1.pdf
8. ITU-R — *Recommendation BS.2088: Long-form file format for the international exchange of audio programme materials with metadata* (HTML, HTTP 200): https://www.itu.int/rec/R-REC-BS.2088/en
9. Library of Congress FDD `fdd000356` / `fdd000357` / `fdd000607` — *Broadcast WAVE & ADM (references RF64/BW64)*: https://www.loc.gov/preservation/digital/formats/fdd/fdd000356.shtml
10. Ecma International — *ECMA-119 (ISO 9660)*, 4th edition (June 2019): https://ecma-international.org/publications-and-standards/standards/ecma-119/
11. Ecma International — *ECMA-167* (*Volume and file structure for write-once and rewritable media*): https://ecma-international.org/publications-and-standards/standards/ecma-167/
12. Ecma International — *ECMA TR/112-1 / TR/112-2* (*UDF Specification*, December 2023): https://ecma-international.org/wp-content/uploads/ECMA_TR-112-2_1st_edition_december_2023.pdf
13. DICOM Standards Committee / NEMA — *PS3.10: Media Storage and File Format for Media Interchange* (and PS3.5 B.2 UID rules): https://dicom.nema.org/medical/dicom/current/output/html/part10.html

*(Note: `pdftotext` is not installed in this VM; PDF availability, HTTP 200 status, exact byte size and `%PDF` headers were verified directly with `curl`, and the ITU-R BS.2088 HTML title was verified.)*

## 10. Gate 2 decisions (approved by Gotti, 30 December 2026)

1. **UDF:** text-only; **`udf.ts` omitted** from `src/packs/anatomy.js.gz`.
2. **ISO 9660 slice:** store the 12,288-byte slice (sectors 16–21 with L and M path tables) in `data/samples/`; restore the 32,768 zeros in memory inside `adapter.ts`; fold the system area in `fmtanat` (`from: 32768`) so it is not drawn as 32,768 hex cells; explain plainly to readers.
3. **Second checkpoint:** `posters-explorer-j6b-check` (3 questions) after the DICOM lab; `posters-explorer-check` stays untouched.
4. **Bundle:** approved (`+35,752 B` gz-9 / `+47,672 B` base64 in `pub.html` for the 13-parser pack).
