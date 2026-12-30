# Phase 4 Release Review & PR #123 Summary

## 1. Fresh-Reader Review Fixes

An independent fresh-reader subagent (not involved in writing the chapters or sheets) read `chapters/ch_file_reference.py`, the new reference-shelf sections in `chapters/ch_sound.py`, `chapters/ch_images.py`, `chapters/ch_video.py`, and `chapters/ch_found_03_codes.py`, the closing section of `chapters/ch_found_formats.py`, and the new cross-links in `chapters/ch_ref_posters.py`. All locked warning boxes (`CALLOUT('warn', ...)`) and all chapter, section, and widget IDs were left untouched.

Fixed items:
1. **Poster Gallery / Format Explorer count framing (`chapters/ch_ref_posters.py`):** Clarified that Format Explorer holds thirteen live interactive labs *plus one text-only layout guide (`UDF`)*, matching the 14 listed links and table rows.
2. **ImHex pattern qualifier (`chapters/ch_ref_posters.py`, `chapters/ch_file_reference.py`, `chapters/ch_video.py`, `chapters/ch_found_03_codes.py`):** Added "where available" to every reference to ImHex patterns so shelves do not imply every single format has a pattern.
3. **Chapter subtitle (`chapters/ch_file_reference.py`):** Expanded truncated `"specifications and reading."` to `"specifications and reading tours."`
4. **Unglossed acronyms in `Disks and system files` (`chapters/ch_file_reference.py`):** Spelled out `volume boot record (VBR)` and `Update Sequence Array (USA)-protected FILE records in $MFT (NTFS)` so `USA` is not misread as the country; standardised `CRC32` → `CRC-32` to match `CRC-64`.
5. **Terminology & phrasing consistency (`chapters/ch_file_reference.py`):** Standardised `indices` → `indexes`, `cpio` → `CPIO`, and removed `"pack... packs"` repetition in `Game data`.
6. **Removed repetitive lead-in/caption overlap (`chapters/ch_file_reference.py`, `chapters/ch_video.py`, `chapters/ch_found_03_codes.py`):** Removed duplicate trailing `"Pick any format below to inspect..."` sentences immediately above each `SHELF(..., about=...)` caption.
7. **Baseline clarity (`chapters/ch_found_formats.py`):** Clarified that `File Reference` holds 88 formats and indexes all 135 in the book (including the 47 sound, image, video, and compression formats at the ends of their own chapters).
8. **Audio & image table clarity (`chapters/ch_sound.py`, `chapters/ch_images.py`):** Glossed `ADTS` as `Audio Data Transport Stream (ADTS)` and replaced repeated `"brush pixels (GIMP brush)"` with `"pixel stamps (GIMP brush)"`.

---

## 2. Pull Request #123 Description Text

### What is new for a reader
- **135 interactive file-format reference sheets** (96 vendored from File Anatomy + 39 book-authored sheets across Waves A–D), every one working completely offline with a colour-coded byte map, built-in samples, a step-by-step reading tour, specification summary, questions and answers, and ImHex patterns where available.
- **New chapter: [File Reference: Every Format, Byte by Byte](#file-reference)** (`file-reference`, 55 min), featuring a live filterable index across all 135 formats, 7 cross-format reading articles, and 8 shelves covering 88 formats:
  - `Archives and disc images` (9), `Documents` (6), `Data, packets, keys and models` (17), `Programs and packages` (16), `Fonts` (4), `Disks and system files` (11), `3D models` (7), and `Game data` (18).
- **In-chapter reference shelves** at the ends of four existing chapters (47 formats total):
  - `Sound` (`sound#sound-files`, 9), `Digital Images` (`images#picture-files`, 25), `Video` (`video#video-files`, 7), and `Codes` (`codes#codec-files`, 6).
- **Honest, safe synthetic samples:** All 39 book-authored sheets use deterministic synthetic samples verified against official specifications (or clearly named public reverse-engineering documentation where no official specification exists, such as `.DS_Store`, `thumbcache`, and parts of NTFS/EVTX). Every disk/file-system/system-file sheet states whether its sample is a complete file or a cut-out; program, package, firmware, and Pickle samples carry static-inspection warnings; the throwaway OpenSSH key carries a never-use warning.

### What changed in existing chapters
- **`chapters/ch_sound.py`, `chapters/ch_images.py`, `chapters/ch_video.py`, `chapters/ch_found_03_codes.py`:** Added a concise reference section (`H2`, short intro linking earlier lessons and Format Explorer, comparison table, and `SHELF()`) before `glossary-and-next-steps`.
- **`chapters/ch_found_formats.py`:** Updated closing pointer to `File Reference` (88 formats in chapter, 135 indexed across the book).
- **`chapters/ch_ref_posters.py`:** Added one-sentence links from the Poster Gallery and Format Explorer to the reference shelves, and linked all 14 Format Explorer formats from their sheets back to `posters#explorer`.
- **Shared metadata & UI:** Added `src/ws-anatomy.js`, `src/anatomy.add.css`, `packages/anatomy/` (catalogue, bundler, tests, 39 own-sheet generators), `file-reference` opening art in `src/ws-9-art-e.js`, `data/placements.json`, and `test/anatomyviz.py`.

### Sizes
- **`pub.html`:** `15,272,191` bytes (`14.565 MiB`, under the `16 MiB` limit)
- **`dist/index.html`:** `29,417,772` bytes (`28.055 MiB`)
- **`dist/toc.json`:** `553,613` bytes (`540.6 KiB`)
- **Anatomy packs (`src/packs/`):**
  - `sheets.js.gz`: `672,253` bytes (`656.5 KiB`)
  - `sheets-data.json.gz`: `981,091` bytes (`958.1 KiB`)
  - `sheets-imhex.json.gz`: `582,086` bytes (`568.4 KiB`)

### Study times (`dist/toc.json`)
- `file-reference` (*File Reference: Every Format, Byte by Byte*): **55 min**
- `formats` (*File Formats*): **165 min**
- `codes` (*Codes: Shorter, Safer, Repairable*): **125 min**
- `sound` (*Sound: From Air to Numbers*): **125 min**
- `images` (*Digital Images: From Light to Numbers*): **185 min**
- `video` (*Video: Frames and Codecs*): **120 min**
- `posters` (*Poster Gallery: File Formats*): **85 min**

### Licences
- **File Anatomy (CycleChain, 96 vendored formats):** Apache-2.0, kept unchanged in `packages/anatomy/vendor/` with licence and `NOTICE`.
- **ImHex patterns (312 patterns):** GPL-2.0 (unless a file names another licence), kept unchanged in `packages/anatomy/imhex/` and packaged separately in `src/packs/sheets-imhex.json.gz` so a release without GPL files can delete that pack while every sheet continues to work. No book code links against them; `NOTICE.md` records that the repository's MIT licence does not cover them.
- **Book-authored Wave A–D sheets (39 formats) and widget code:** Repository MIT licence.
- **corkami posters:** CC BY 4.0 (unchanged from `main`).

### What was tested by hand and what was not tested
- **Desktop Safari 27.3.1 (hand-tested on `82269ce2`):** Loaded the local HTML from a `file:` URL; tested two sheets per shelf across all 12 shelves in both light and dark themes, verified index jumps, reading-tour stepping, Byte map activation, local sample download (`sample_mbr_lba0.bin`), and **Open a file…** fallback. Finding 33 (tours opening past step 1 on 45 samples across 11 formats) was fixed afterwards and covered across all 472 samples in `test/anatomyviz.py`.
- **iPhone (iOS Safari / touch) was not tested** (Xcode Simulator inventories were empty; desktop Safari network-disconnected repeat was also unverified).
- **External binary viewers unavailable on Linux:** Windows `thumbcache_viewer`, `wtcdbinfo` (`libwtcdb-utils`, not packaged in Ubuntu apt), and macOS Finder were not run locally; `thumbcache` was verified against `read_thumbcache.h`, `thumbcache.hexpat`, `libwtcdb_crc.c`, and `file`, and `.DS_Store` was verified with Python `ds_store`.
- **GitHub Actions-only / extra-package CI jobs** not run locally are listed in the Gate 5 hand-off report (e.g. `tshark`/`nmap`/`scapy`, `restic`/`zsh` project suite, full `blocks.py`, `apexviz.py`, and non-anatomy browser matrix suites).
