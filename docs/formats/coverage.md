# Coverage map: File Anatomy's 86 formats against the book

Checked against `main` at `223c728` (29 December 2026, 208 chapters) and `File Anatomy` (`fileanatomy` 0.1.0, 86 formats in `reading material.zip`).

**86 formats:** 23 🟢 already taught (skip) · 13 🟡 partly there (extend or explorer) · 50 🔴 missing

- 🟢 **skip**: the book explains the format. Link to the named `chapter#section`; do not write it again.
- 🟡 **extend / explorer**: part of the format is taught, or it is named in a table or passing sentence without its byte layout. Add only what is missing.
- 🔴 **missing**: not taught in the book (some have a poster in `data/posters/` only, with no prose).

Every 🟢 row names an existing `chapter#section` anchor verified against `test/links.py`. Entries marked `(new)` name sections to be created in Phases 2 and 3.

## Images (22)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| PNG | `png` | 🟢 | `formats#anatomy` | — | `fmtanat` parser, `formats#chunks`, `formats#parse`, `itp-magic#crc`, `png`/`pngplus` posters |
| JPEG | `jpeg` | 🟢 | `formats#jpeg` | — | `fmtanat` parser, `formats#anatomy`, `formats#metadata`, DCT/progressive/Exif labs, `jpg` poster |
| GIF | `gif` | 🟢 | `formats#anatomy` | — | `fmtanat` parser, `formats#chunks`, `gif`/`gif87`/`gif89` posters |
| WebP | `webp` | 🟢 | `formats#everyday` | — | `fmtanat` parser, `formats#chunks` (RIFF) |
| BMP | `bmp` | 🟡 | `formats#anatomy` | J2 (one sentence) | `fmtanat` parser and `bmp1`/`bmp3`/`bmp5` posters; `formats#anatomy` states bottom-up rows without explaining why (OS/2 compatibility; verify Raymond Chen source) |
| ICO | `ico` | 🔴 | — | — (later explorer or leave out) | `/favicon.ico` named in `web-intro`; `ico-bmp`/`ico-png` posters only; no layout taught |
| SVG | `svg` | 🟢 | `xml#svg` | — | Dedicated section in `xml#svg` plus `images#raster-vector` |
| TGA | `tga` | 🔴 | — | — (later explorer or leave out) | Not in book |
| DDS | `dds` | 🔴 | — | — (later explorer or leave out) | Not in book |
| AVIF | `avif` | 🟡 | `formats#heic` (new) | J3 (`avif` lab) | One table row in `formats#jpeg`, `Accept` header in `web-intro`; ISO box layout not taught |
| HEIC | `heic` | 🟡 | `formats#heic` (new) | J3 | Table rows in `formats#chunks`, `formats#everyday`, `formats#metadata` and one sentence in `images#raw`; ISO item/box layout not taught |
| DICOM | `dicom` | 🟡 | `posters#explorer` (new) | J6 (group 2) | `sec-files#layouts` and `sec-files#wild` show the `dicom` poster and explain the 128-byte free preamble and `DICM` signature; data elements, VR and tags not taught (use an invented patient in J6) |
| TIFF | `tiff` | 🟡 | `posters#explorer` (new) | J6 (group 1) | Exif IFDs in `formats#metadata`, little-endian TIFF/DNG `II*\0` header and IFD parsing in `images#practice`, `tiff-be`/`tiff-le` posters; no standalone `fmtanat` viewer |
| GIMP brush | `gbr` | 🔴 | — | Leave out | Not in book |
| ICC profile | `icc` | 🟢 | `images#profiles` | — | Full section on colour profiles, assign against convert, rendering intent, `cICP`, `exiftool` (binary 128-byte header not taught; no job planned) |
| NITF | `nitf` | 🔴 | — | Leave out | Not in book (Section 4 of `PLAN.md` takes DICOM only) |
| PCX | `pcx` | 🔴 | — | Leave out | `pcx16`/`pcx256` posters only; no prose |
| DCX | `dcx` | 🔴 | — | Leave out | Not in book |
| PIF | `pif` | 🔴 | — | Leave out | `pif`/`pifdos` posters only; no prose |
| PSX TIM | `tim` | 🔴 | — | Leave out | Not in book |
| WMF | `wmf` | 🔴 | — | Leave out | `wmf`/`wmf2` posters only; no prose |
| XWD | `xwd` | 🔴 | — | Leave out | Not in book |

## Audio (8)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| WAV | `wav` | 🟢 | `formats#everyday` | — | `fmtanat` parser, Python WAV exercise in `formats#practice`, `sound#pcm`, `wav`/`wav101`/`wav2` posters |
| RF64 / BW64 | `rf64` | 🔴 | `posters#explorer` (new) | J6 (group 2) | Not in book (`wav` taught; 64-bit `ds64` extension not taught) |
| AIFF | `aiff` | 🔴 | `posters#explorer` (new) | J6 (group 2) | `aiff`/`aiffc` posters only and two passing `say` mentions in `system`; no layout taught |
| CAF | `caf` | 🔴 | `posters#explorer` (new) | J6 (group 2) | Only `-f caff` in `sound#reference` (`afconvert` card); no layout taught |
| FLAC | `flac` | 🟡 | `posters#explorer` (new) | J6 (group 1, pilot) | `sound#smaller` teaches FLAC lossless prediction and residuals; container and metadata blocks not taught |
| MP3 | `mp3` | 🟢 | `formats#everyday` | — | `fmtanat` parser (frames and ID3v1/v2), `formats#metadata`, `sound#smaller` |
| Ogg | `ogg` | 🔴 | `posters#explorer` (new) | J6 (group 1) | Not in book |
| AAC | `aac` | 🟡 | `posters#explorer` (new) | J6 (group 1) | Named as codec in `sound#reference` (`afconvert` card) and `ble#practice` (optional A2DP codec); ADTS framing not taught |

## Video (5)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| MP4 | `mp4` | 🟢 | `formats#everyday` | — | `fmtanat` parser (`ftyp`/`moov`/`mdat`), `formats#chunks`, `video#containers`, `streaming#play-early`, `mp4` poster |
| AVI | `avi` | 🟡 | `formats#everyday` | — (later explorer or skip) | RIFF chunk structure taught alongside WAV and WebP in `formats#chunks` and `formats#everyday`; AVI-specific `hdrl`/`movi` chunks not shown |
| Matroska | `mkv` | 🟡 | `posters#explorer` (new) | J6 (group 1, pilot) | Named in `video#containers` with RFC 9559 link plus `mkv` poster; EBML layout not taught |
| WebM | `webm` | 🟡 | `video#containers` | — (Matroska profile; later explorer or skip) | `video#containers` explains WebM is built on Matroska and links the WebM Project; no separate lab |
| QuickTime | `mov` | 🟢 | `video#containers` | — | `video#containers` and `formats#everyday` teach box/atom container alongside MP4, link Apple's spec, and `video#practice` inspects and edits `.mov` `elst` box bytes |

## Archives (9)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| ZIP | `zip` | 🟢 | `formats#direction` | — | `fmtanat` parser, `formats#anatomy`, `formats#magic`, `sec-files#differential`, `sec-files#zipslip`, `zip` poster |
| gzip | `gzip` | 🟢 | `formats#anatomy` | — (`codes#lz` table with J2) | `fmtanat` parser, `formats#magic`, `files#archives`, `codes#lz`, `gzip` poster; J2 adds raw DEFLATE/zlib/gzip table in `codes#lz` |
| XZ | `xz` | 🔴 | `posters#explorer` (new) | J6 (group 1) | Named only as `xz -9` in `codes#practice` plus `xz` poster; stream/block/index layout not taught |
| tar | `tar` | 🟢 | `formats#everyday` | — | `fmtanat` parser (512-byte octal headers), `formats#magic`, `files#archives`, `tar` poster |
| 7-Zip | `sevenzip` | 🔴 | `posters#explorer` (new) | J6 (group 1) | `7zip` poster only; no prose |
| RAR | `rar` | 🔴 | — | — (later explorer or leave out) | `rar`/`rar14`/`rar4`/`rar5` posters only; no prose |
| ISO 9660 | `iso` | 🟡 | `posters#explorer` (new) | J6 (group 2) | `formats#magic` names `CD001` at 32,769 and `sec-files#layouts` notes the 32 KB cavity; volume/directory layout not taught |
| UDF | `udf` | 🔴 | `posters#explorer` (new) | J6 (group 2) | Not in book |
| ar archive | `ar` | 🔴 | `formats#packages` (new) | J1 (≤2 sentences) | `c-memory#compile` says the linker joins libraries without explaining the archive format; `ar` poster only |

## Executables and packages (9)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| ELF | `elf` | 🟢 | `formats#executables` | — | `fmtanat` parser, `formats#anatomy`, `itp-binary#formats`, `re-malware#opening`, `elf101` poster |
| PE / EXE | `pe` | 🟢 | `formats#executables` | — | `fmtanat` parser, `formats#anatomy`, `itp-binary#formats`, `pe101`/`pe102`/`exe`/`peeks` posters |
| Mach-O | `macho` | 🟢 | `formats#executables` | — | `fmtanat` parsers (`macho` and `fat`), `formats#anatomy`, `formats#mac-formats`, `itp-binary#formats`, `macho*` posters |
| WebAssembly | `wasm` | 🟢 | `formats#anatomy` | — | `fmtanat` parser (78-byte sample), `formats#magic`, `formats#chunks` (LEB128 sections), `wasm` poster |
| Java class | `class` | 🔴 | `posters#explorer` (new) | J6 (group 1) | `class`/`class101` posters only; no prose |
| Debian package | `deb` | 🔴 | `formats#packages` (new) | J1 (pilot, `deb` lab) | Not in book |
| APK | `apk` | 🟢 | `formats#everyday` | — (linked from J1) | Taught as a ZIP package in `formats#everyday` and `formats#magic` (APK Signing Block not taught; J1 links here) |
| DMG | `dmg` | 🟡 | `formats#packages` (new) | J1 | `formats#mac-formats` has a table row naming `.dmg`'s 512-byte `koly` trailer at the end (`hdiutil imageinfo`, `hdiutil attach`), and `system#disks` and `crypto-symmetric` create and mount `.dmg` images with `hdiutil`; J1 builds on that row to explain the internal layout |
| MSI | `msi` | 🔴 | `formats#packages` (new) | J1 | Single `AlwaysInstallElevated` registry mention in `hack-priv` and `cfb` poster; compound file layout not taught |

## Documents (4)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| PDF | `pdf` | 🟢 | `formats#direction` | — | `fmtanat` parser, `formats#anatomy`, `formats#metadata`, `formats#polyglots`, `pdf101` poster |
| DOCX | `docx` | 🟢 | `formats#everyday` | — | `fmtanat` parser, `formats#metadata`, `xml#what`, `docx` poster |
| XLSX | `xlsx` | 🟢 | `formats#everyday` | — | Taught as an OOXML ZIP package alongside DOCX in `formats#everyday`, `formats#metadata`, `xml#what` |
| PPTX | `pptx` | 🟢 | `formats#everyday` | — | Taught as an OOXML ZIP package alongside DOCX in `formats#everyday` and `formats#metadata` |

## Databases (4)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| SQLite | `sqlite` | 🟡 | `db-engine#pages` (subsection `page-bytes`) | J5 (`sqlite` lab) | `formats#magic` gives the signature, `db-engine#pages` teaches 4 KB pages, `itp-phone#practice` (`itp-phone-ex2`) reads the first 100 bytes (page size, page count, free pages, WAL byte) in Python, and `itp-phone#deleted` explains pages, cell pointers and deleted rows; J5 links both and walks one table leaf page of rows byte by byte |
| dBASE DBF | `dbf` | 🔴 | — | Leave out | Not in book |
| gettext MO | `mo` | 🔴 | — | Leave out | Not in book |
| InfluxDB TSM | `tsm` | 🔴 | — | Leave out | Not in book |

## Certificates and keys (1)

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| X.509 / PEM | `x509` | 🟢 | `itp-cert#der` | — | `itp-cert#der` ("Read a certificate as bytes") and its `itpder` lab show every byte of four real certificates; `crypto-pki#x509` and `crypto-pki#real` teach fields, PEM and DER (`crypto-pki#x509` gets at most two sentences and a link to `itp-cert#der`, placed by the lead with J5) |

## 3D models (6)

Decision 3 and Section 4 of `PLAN.md` leave all 3D model formats out (last, or never).

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| OBJ | `obj` | 🔴 | — | Leave out | Not in book |
| glTF | `gltf` | 🔴 | — | Leave out | Not in book |
| FBX | `fbx` | 🔴 | — | Leave out | Not in book |
| Blender | `blend` | 🔴 | — | Leave out | Not in book |
| 3DS | `max3ds` | 🔴 | — | Leave out | Not in book |
| Granny 3D | `gr2` | 🔴 | — | Leave out | Not in book |

## Game data (18)

Decision 3 and Section 4 of `PLAN.md` leave all game data formats out (last, or never).

| Format | Key | State | Home | Job | In the book today |
| --- | --- | --- | --- | --- | --- |
| Doom WAD | `wad` | 🔴 | — | Leave out | Not in book (Section 4: if one game format is ever wanted, take this one) |
| Quake PAK | `quakepak` | 🔴 | — | Leave out | Not in book |
| Heaps PAK | `heapspak` | 🔴 | — | Leave out | Not in book (also depends on File Anatomy site code per `gate1-review.md`) |
| Gran Turismo VOL | `gtvol` | 🔴 | — | Leave out | Not in book |
| Saints Row 2 VPP_PC | `vpp` | 🔴 | — | Leave out | Not in book |
| Allegro DAT | `allegro` | 🔴 | — | Leave out | Not in book |
| Quake II MD2 | `md2` | 🔴 | — | Leave out | Not in book |
| Quake MDL | `mdl` | 🔴 | — | Leave out | Not in book |
| Warcraft II PUD | `pud` | 🔴 | — | Leave out | Not in book |
| Minecraft NBT | `nbt` | 🔴 | — | Leave out | Not in book |
| Minecraft region | `mca` | 🔴 | — | Leave out | Not in book |
| Heroes of Might and Magic BMP | `homm2bmp` | 🔴 | — | Leave out | Not in book |
| Dune II PAK | `dune2pak` | 🔴 | — | Leave out | Not in book |
| Heroes of Might and Magic AGG | `agg` | 🔴 | — | Leave out | Not in book |
| Fallout DAT | `fallout1dat` | 🔴 | — | Leave out | Not in book |
| Fallout 2 DAT | `fallout2dat` | 🔴 | — | Leave out | Not in book |
| FTL DAT | `ftldat` | 🔴 | — | Leave out | Not in book |
| RenderWare binary stream | `rws` | 🔴 | — | Leave out | Not in book |

## Check of the 32 articles in PLAN.md

Every row in Section 4 of `docs/formats/PLAN.md` was checked against `chapters/`, `data/base/`, `data/blocks/` and `dist/toc.json` on `main` (`223c728`) and updated after `phase0-review.md` (29 December 2026). The overall split is now **10 🟢 taught, 5 🟡 partly there, 17 🔴 missing** (7 used and 10 left out), and every job assignment (`J1`–`J3`, `J5` and `J6`; **J4 was dropped**) holds. The specific disagreements and clarifications below are flagged for the Phase 1 briefs:

1. **Inside an AAC file (`🟡`, J6):** Section 4 cites `sound#smaller, ble`. `sound#smaller` actually names FLAC, MP3 and Opus, not AAC; AAC is named in `sound#reference` (`afconvert` card) and `ble#practice` (optional A2DP codec). State and job still hold.
2. **DICOM and NITF (`🔴`, J6 group 2, DICOM only):** Section 4 prints `–` under "In the book today". `sec-files#layouts` and `sec-files#wild` already show the `dicom` poster and explain DICOM's 128-byte free preamble, the `DICM` signature at offset 128, and the 2019 DICOM/PE polyglot. At the format level, DICOM is 🟡 (preamble and signature taught; data elements, VR and tags missing) while NITF is 🔴. The job (`J6`, group 2, DICOM only) still holds.
3. **Inside DMG and MSI installers (`🔴`, J1):** `formats#mac-formats` already has a table row naming `.dmg`'s 512-byte `koly` trailer at the end (`hdiutil imageinfo`, `hdiutil attach`), alongside `system#disks` and `crypto-symmetric` (making DMG 🟡 at the format level), and `hack-priv` mentions `.msi` once (`AlwaysInstallElevated`) alongside the `cfb` poster. Neither internal binary layout is taught, so J1 builds on that row.
4. **Inside TIFF, EXIF and ICC profiles (`🟢`, skip):** `images#practice` also parses a little-endian TIFF/DNG `II*\0` header and IFD entries. Standalone multi-IFD TIFF is scheduled under `J6` (group 1), and the binary 128-byte ICC header is intentionally left out.
5. **Office files and APKs are ZIP packages (`🟢`, skip):** `xml#what` names `.docx` and `.xlsx` alongside `formats#everyday` and `formats#metadata`. Android's `AndroidManifest.xml`, `classes.dex` and APK Signing Block are not taught; leaving them out is reasonable (`J1` links to `formats#everyday`).
6. **AIFF, CAF and RF64 (`🔴`, J6 group 2) and How UDF disk images work (`🔴`, J6 group 2):** Minor additions to "In the book today": `sound#reference` names `-f caff`, `system` mentions `.aiff` twice, and `posters` holds `aiff`/`aiffc`; `sec-files#layouts` also notes ISO 9660's 32 KB cavity alongside `formats#magic`.
7. **Inside an X.509 certificate (`🟢`, skip; J4 dropped):** Phase 0 review caught that `itp-cert#der` ("Read a certificate as bytes") and its `itpder` lab already show every byte of four real certificates. `J4` was dropped (number retired); `crypto-pki#x509` gets at most two sentences and a link to `itp-cert#der`, placed by the lead with `J5`.
8. **SQLite note for J5 (not one of the 32 articles, but relevant to J5):** `itp-phone#practice` (`itp-phone-ex2`) already reads the page size, page count, free pages and WAL byte from the first 100 bytes in Python, while `itp-phone#deleted` explains pages, cell pointers and deleted rows. `J5` (`db-engine#pages`, subsection `page-bytes`) is smaller as a result: it links both and walks only one table leaf page of rows, byte by byte.
9. **Remaining 24 rows:** Verified accurate against `main` at `223c728` (including all 10 leave-out articles: DBF/MO/TSM, PCX/DCX/TIM/XWD, WMF/GBR/PIF, binary 3D models, Quake/RenderWare models, Doom WAD/game archives, Heaps/Allegro/Gran Turismo, Fallout/FTL/Saints Row, Minecraft region, and Minecraft NBT/Warcraft PUD/Heroes BMP).
