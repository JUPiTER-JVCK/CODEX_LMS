PASS

# Independent review of the `video` shelf (`video#video-files`)

I re-verified the rebuilt `video#video-files` shelf against `.claude/agents/anatomy-checker.md`, `docs/anatomy/SHEET.md`, `docs/anatomy/briefs/video.md`, `docs/anatomy/PLAN.md` (section 8), `chapters/ch_video.py`, `packages/anatomy/placement.json`, `packages/anatomy/formats.json`, `packages/anatomy/extra.json`, `src/packs/sheets-data.json.gz` and `dist/index.html`. Both prior findings are resolved, all 7 formats pass the checks, all seven recomputed sample byte checks match, and no protected files were modified.

## Two prior findings

1. **Resolved — `mp4.links[9]` `"website"` wording.** Now `['Bento4 project', 'https://www.bento4.com', 'bento4.com']` in both `packages/anatomy/formats.json` and `src/packs/sheets-data.json.gz`. A full scan across all 7 video formats returned `0` remaining `"this site"` / `"this page"` / `"website"` occurrences.
2. **Resolved — SWF `Contents` tab references.**
   - `swf.spec.mapped` now has 5 entries; the `"Contents tab: ..."` entry is removed in both `formats.json` and `sheets-data.json.gz`.
   - `swf.faq[3].a` now reads: `"The sheet maps the DefineBitsJPEG, DefineSound and DefineBinaryData tags directly in the byte map of an uncompressed (FWS) movie; for a compressed CWS or ZWS file, unpack the zlib or LZMA stream after the 8-byte header first. Vector shapes and zlib-packed bitmaps have no standalone file format of their own. To extract everything as files, use a tool such as JPEXS Free Flash Decompiler."`
   - `swf.samples[1].note` (`zlib`) now reads: `"The same movie packed with zlib: only the first 8 bytes stay readable before the compressed stream."`
   - A full scan across all 7 video formats returned `0` remaining `"Contents tab"` references.

## Informational (non-blocking)

- **`mp4.faq[7].q` wording:** Reads `"Can I inspect an MP4 file in this lab?"` — carryover phrasing from File Anatomy; this is a reference sheet/shelf rather than a lab.
- **`mp4.articles` cross-format article:** Links `inside-an-aac-file` (`"Inside an AAC file, byte by byte"`), which focuses on ADTS `.aac` files rather than MP4 itself (though it mentions `mp4` 6 times and `m4a` 3 times).
- **`swf.links` empty:** `swf` has `0` web references under `links`, though the SWF 19 specification URL is present in `swf.spec.links`.

## Checks that passed

- **Placement and prose (`chapters/ch_video.py`, lines 315–322):** `H2('Video files', 'video-files')` stands once, directly before `H2('Key terms and what comes next', 'glossary-and-next-steps')`, with a concise one-paragraph intro, a 2-row table matching the two groups in `placement.json` (`Containers` and `Flash`), and `SHELF('video#video-files', ...)`. Chapter reading time updated from `115` to `120` minutes. Complete without the shelf for terminal-reader users.
- **Cross-links:** The intro paragraph links to `#video/containers`, `#video/timestamps`, and `#posters/explorer` (noting the interactive lab for Matroska), matching `docs/anatomy/SHEET.md` item 15 and `docs/anatomy/briefs/video.md`.
- **Catalogue coverage (7 formats):** All 7 keys (`mp4`, `mov`, `mkv`, `webm`, `avi`, `flv`, `swf`) are present in `placement.json`, `formats.json`, `packages/anatomy/used.json`, and `src/packs/sheets-data.json.gz`. `tools/anatomy_formats.py --check` reported `38 formats placed; up to date`. `dist/index.html` contains `video#video-files` once (`"id":"video-files"` plus widget arg `"id":"video#video-files"`).
- **Spelling, encoding and URLs:** Zero American spellings flagged across all 7 video formats in `sheets-data.json.gz`. Zero Turkish characters (`ğĞıİöÖşŞüÜçÇ`) in metadata or the three linked articles. Zero malformed, non-HTTP, unbalanced-parenthesis, or duplicate destination URLs within any single format's `links`.
- **Protected files:** `git status -s -- packages/anatomy/vendor/ packages/anatomy/imhex/ packages/fileanatomy/ src/packs/anatomy.js.gz` returned empty with exit code `0`.

## Recomputed binary facts (all 7 primary samples)

All facts below were recomputed directly from the raw bytes in `packages/anatomy/vendor/samples/`:

- **MP4 (`mp4/sample.mp4`, 1,451 bytes):** Four top-level ISO BMFF boxes: `ftyp` at `0` (32 bytes), `moov` at `32` (772 bytes), `free` at `804` (8 bytes), `mdat` at `812` (639 bytes); `moov` precedes `mdat` (fast start). `ftyp`: major brand `'isom'`, minor `512`, compatible `['isom', 'iso2', 'avc1', 'mp41']`. `mvhd` v0: timescale `1000`, duration `1000` (`1.00 s`); `tkhd` v0: `16×16`.
- **QuickTime (`mov/sample.mov`, 1,414 bytes):** Four top-level atoms: `ftyp` at `0` (20 bytes), `wide` at `20` (8 bytes), `mdat` at `28` (705 bytes), `moov` at `733` (681 bytes); `mdat` precedes `moov` (media first). `ftyp`: major brand `'qt  '`, minor `512`, compatible `['qt  ']`. `mvhd` v0: timescale `1000`, duration `1000` (`1.00 s`).
- **Matroska (`mkv/sample.mkv`, 1,241 bytes):** Top-level EBML header `0x1a45dfa3` at `0` (payload 35 bytes) and `Segment` `0x18538067` at `40` (payload 1,189 bytes). `DocType` (`0x4282`) = `'matroska'`. `TimestampScale` (`0x2ad7b1`) = `1,000,000 ns`, `Duration` (`0x4489`) = `1000.0` ticks (`1.000 s`). `CodecID` = `['V_MJPEG']`.
- **WebM (`webm/sample.webm`, 2,255 bytes):** Top-level EBML header `0x1a45dfa3` at `0` (payload 31 bytes) and `Segment` `0x18538067` at `36` (payload 2,207 bytes). `DocType` (`0x4282`) = `'webm'`. `TimestampScale` (`0x2ad7b1`) = `1,000,000 ns`, `Duration` (`0x4489`) = `1008.0` ticks (`1.008 s`). `CodecID` = `['V_VP8', 'A_OPUS']`.
- **AVI (`avi/sample.avi`, 18,894 bytes):** `RIFF` header with size `18,886` (`18,886 + 8 = 18,894`, matching file size) and form `'AVI '`. `avih` (56 bytes): `500,000 µs/frame` (`2.00 fps`), `2` total frames, `2` streams, `16×16`. First `strh`: type `'vids'`, handler `'MJPG'`.
- **FLV (`flv/sample.flv`, 3,174 bytes):** Header signature `'FLV'`, version `1`, flags `0x05` (audio + video), `DataOffset` = `9`, `PreviousTagSize0` = `0`. First 6 tags start with script (`18`, 268 bytes at `0 ms`), video (`9`, 52 bytes at `0 ms`), audio (`8`, 7 bytes at `0 ms`), video (`9`, 316 bytes at `0 ms`), audio (`8`, 109 bytes at `77 ms`), video (`9`, 35 bytes at `100 ms`); every trailing `PreviousTagSize` equals `data_size + 11`.
- **SWF (`swf/sample.swf`, 1,491 bytes):** Header signature `'FWS'` (uncompressed), version `8`, `FileLength` = `1,491` (matches actual size). Bit-packed `RECT` (`nbits=13`, 8 bytes): `(0, 3200, 0, 2400)` twips = `160×120 px`. Frame rate = `12.0 fps` (8.8 fixed-point), frame count = `2`.

UNVERIFIED / GAPS: External specification URLs were not fetched over the network in this offline review.
