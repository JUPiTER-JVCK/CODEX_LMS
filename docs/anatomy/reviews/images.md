PASS

# Independent review of the `images` shelf (`images#picture-files`)

I re-verified the rebuilt `images#picture-files` shelf against `docs/anatomy/SHEET.md`, `docs/anatomy/briefs/images.md`, `docs/anatomy/PLAN.md` (section 8), `packages/anatomy/placement.json`, `packages/anatomy/formats.json`, `packages/anatomy/extra.json`, `src/packs/sheets-data.json.gz` and `dist/index.html`. All four prior findings are resolved, all 23 formats pass the checks, the six recomputed binary sample checks match, and no protected files were modified.

## Four prior findings

1. **Resolved — `bmp.spec.links` URL.** Now `https://learn.microsoft.com/en-us/previous-versions/windows/embedded/aa452885(v=msdn.10)` with balanced parentheses in `src/packs/sheets-data.json.gz`, `packages/anatomy/formats.json` and `docs/anatomy/briefs/images.md` line 76.
2. **Resolved — `ico.links` and `ico.spec.links` URL.** Both now `https://learn.microsoft.com/en-us/previous-versions/ms997538(v=msdn.10)` with balanced parentheses in `src/packs/sheets-data.json.gz`, `packages/anatomy/formats.json` and `docs/anatomy/briefs/images.md` line 81.
3. **Resolved — `dicom.links` URL.** Now `https://dicom.nema.org/medical/dicom/current/output/html/part03.html#sect_C.12.1.1.2` with no stray trailing parenthesis.
4. **Resolved — `psd.faq[1].a` website wording.** Now reads: `"On this sheet you see the layer names, channels, masks and metadata of the file, but not the picture."` A regex scan across all 23 image formats in `src/packs/sheets-data.json.gz` found `0` remaining `"this site"` / `"the site"` / `"our site"` / `"this page"` / `"website"` occurrences.

*Informational (non-blocking):* `psd.links` is empty (`0` web references), though the Adobe Photoshop specification link appears inside `psd.spec.links`.

## Checks that passed

- **Placement and prose (`chapters/ch_images.py` lines 648–657):** `H2('Picture files', 'picture-files')` stands directly before `H2('Key terms and what comes next', 'glossary-and-next-steps')`, with a one-paragraph intro, a compact 5-row table matching the 5 groups in `placement.json`, and `SHELF('images#picture-files', ...)`. British spelling (`colour`) is used throughout. The section is complete without the shelf for terminal-reader users.
- **Cross-links:** The intro paragraph links to `#images/png`, `#images/jpeg`, `#images/heic`, `#images/which-format` and `#posters/explorer` (TIFF), matching `docs/anatomy/SHEET.md` item 15 and `docs/anatomy/briefs/images.md`.
- **Catalogue coverage (23 formats):** All 23 keys (`png`, `jpeg`, `gif`, `webp`, `heic`, `avif`, `svg`, `bmp`, `ico`, `tiff`, `psd`, `icc`, `dicom`, `nitf`, `dds`, `tga`, `tim`, `pcx`, `dcx`, `pif`, `wmf`, `xwd`, `gbr`) are present in `placement.json`, `formats.json` and `sheets-data.json.gz`. `tools/anatomy_formats.py --check` returned `31 formats placed; up to date`, and `dist/index.html` contains `images#picture-files`.
- **URL balance, reading articles, language and duplicates:** `0` unbalanced-parenthesis URLs remain across the 23 image formats (`links` and `spec.links`). No general supplementary articles from `extra.json` appear on any single image sheet. No Turkish characters appear in metadata or articles used by the `images` formats. No duplicate destination URLs appear within any format's `links`. `home` and `posters` in `formats.json` match `extra.json` (absent keys correctly default to `[]`).
- **Protected files:** `git diff --stat` confirms zero modifications to `packages/anatomy/vendor/`, `packages/anatomy/imhex/`, `packages/fileanatomy/` or `src/packs/anatomy.js.gz`.

## Recomputed sample byte facts (6 representative formats)

All facts below were recomputed directly from the primary sample files in `packages/anatomy/vendor/samples/`:

- **PNG (`png/sample.png`, 137 bytes):** Signature `89 50 4e 47 0d 0a 1a 0a` at offset 0. Four chunks with valid CRC-32 checksums: `IHDR` at offset 8 (13 bytes, CRC `0x26930929`, 4×4, 8-bit RGB colour type 2, compression 0, filter 0, interlace 0), `tEXt` at offset 33 (27 bytes, CRC `0x36cda604`), `IDAT` at offset 72 (41 bytes, CRC `0x59a80b3a`), `IEND` at offset 125 (0 bytes, CRC `0xae426082`).
- **JPEG (`jpeg/sample.jpg`, 810 bytes):** `SOI` `FF D8` at offset 0, `EOI` `FF D9` at offset 808. `APP0` (`FF E0`, `JFIF\x00`, length 16) at offset 2, `APP1` (`FF E1`, `Exif\x00\x00`, length 72) at offset 20, `SOF0` (`FF C0`, baseline) at offset 255 (16×8, 8-bit precision, 3 components), 2 `DQT` (`FF DB`), 4 `DHT` (`FF C4`), `SOS` (`FF DA`) at offset 706 with 88 bytes of entropy-coded scan data.
- **HEIC (`heic/sample.heic`, 2,080 bytes):** Three top-level ISO BMFF boxes: `ftyp` at offset 0 (size 32, major brand `heic`, minor 0, compatible `['mif1', 'miaf', 'MiHB', 'heic']`), `meta` at offset 32 (size 881), `mdat` at offset 913 (size 1,167). Total `32 + 881 + 1167 = 2,080`.
- **TIFF (`tiff/sample.tif`, 496 bytes):** Little-endian (`II`), magic number `42`, IFD0 at offset 8 with 15 entries. `ImageWidth` (`0x0100`) = 8, `ImageLength` (`0x0101`) = 4, `SamplesPerPixel` (`0x0115`) = 3, `Compression` (`0x0103`) = 1 (uncompressed), `PhotometricInterpretation` (`0x0106`) = 2 (RGB), `StripOffsets` (`0x0111`) = 400, `StripByteCounts` (`0x0117`) = 96 (`8 × 4 × 3 = 96`, `400 + 96 = 496`), Exif IFD (`0x8769`) at offset 260, GPS IFD (`0x8825`) at offset 362.
- **BMP (`bmp/sample.bmp`, 94 bytes):** Signature `BM`, declared file size `94` (matches file length), pixel offset `70`. `BITMAPINFOHEADER` size `40` bytes, 5×3, 1 plane, 8 bpp, compression `0` (`BI_RGB`). 16 bytes between header end (54) and pixel offset (70) hold the 4-entry palette; 8-byte padded row stride × 3 rows = 24 bytes (`70 + 24 = 94`).
- **DICOM (`dicom/sample.dcm`, 764 bytes):** 128-byte all-zero preamble, `DICM` prefix at offset 128. First tag `(0002,0000)` File Meta Information Group Length, VR `UL`, value `196` bytes. Transfer Syntax UID `(0002,0010)` is `1.2.840.10008.1.2.1\x00` (Explicit VR Little Endian); Implementation Version Name `(0002,0013)` is `FILE_ANATOMY`.
