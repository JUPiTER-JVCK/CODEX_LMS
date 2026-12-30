PASS

Independent `anatomy-checker` verification of Gate 3 fixes on branch `expand/anatomy` at HEAD `68a127e` (`68a127e72ec4522f911eeef1c689f4acd79cf593`, after `8292a2c`). No code was edited, no commits were made, and no subagents were started.

Blocking findings: 0.
Non-blocking observations: 2 (recorded under C4 below).

## B. Failures

### 1. `tools/restructure.py check --phase 4`, `formats` closing paragraph, and `Compound File Binary` — PASS
- `python3.12 tools/restructure.py check --phase 4` exited `0` with output:
  `check --phase 4: nothing is missing` (no `is gone` lines).
- `chapters/ch_found_formats.py:615` announces `file-reference` next and `codes` after:
  > `Next: [File Reference: Every Format, Byte by Byte](#file-reference) gathers fifty-five more formats and indexes all ninety-six in this book. After that, [Codes: Shorter, Safer, Repairable](#codes) handles both compression and error checks, with check digits and QR codes.`
- `Compound File Binary` is defined only in `chapters/ch_found_formats.py:646` (in `terms`). It was removed from `terms` in `chapters/ch_file_reference.py` (`8292a2c`), where it appears only in the Programs table (`:41`) and as a quiz distractor (`:73`).

### 2. `test/uipolish.py` (`A1`), all-chapter Paste sweep, and `src/ws-0-paste.js` — PASS
- `git diff 19b04da..HEAD -- test/uipolish.py` produced no output, confirming `A1` was neither weakened nor skipped.
- `CODEX_PORT=8791 python3.12 test/uipolish.py` exited `0` with `problems: 0`. All three `A1` assertions passed:
  - `ok   A1: Paste sits inside textarea bottom-right clear of resize handle, Run and Reset {'on': True, 'inside': True, 'rightGap': 8, 'botGap': 18, 'runClear': True, 'rstClear': True}`
  - `ok   A1: Reset button is clickable while code editor has focus ('import sys\nprint("Hello from",')`
  - `ok   A1: Paste overlaps no control across every 4th chapter (53 chapters, 600 fields, hits=[])`
- Independent Playwright sweep across all 209 chapters in `dist/toc.json`:
  `ALL-CHAPTER PASTE SWEEP: 209 chapters, 2343 fields, 0 chapters with hits`.
- `src/ws-0-paste.js:193` calls `restorePadding()` before checking candidate positions, and `:217-220` now hides the button and returns (`btn.classList.remove('on'); return;`) when no non-overlapping slot fits.

## C. Shelves

### 3. Six sheet cross-links, build-script fix, `catalogue.test.mjs`, and `magic-numbers` — PASS
- All six rewritten links exist in `packages/anatomy/formats.json`:
  - `wav.spec.limits`: `[RF64 / BW64](anatomy:rf64)`
  - `rf64.spec.mapped`: `[WAV](anatomy:wav)`
  - `jpeg.spec.mapped`: `[TIFF](anatomy:tiff)`
  - `avif.spec.mapped`: `[HEIC](anatomy:heic)`
  - `iso.spec.limits`: `[its own section](anatomy:udf)`
  - `nbt.spec.limits`: `[Minecraft region](anatomy:mca)`
- `test/anatomyviz.py` `check_sheet_links` clicked all six links in Chromium, confirming each opens the target format sheet (`RF64 / BW64`, `WAV`, `TIFF`, `HEIC`, `UDF`, `Minecraft region`) and does not fall back to Welcome (`#contents`).
- The fix lives in build/source scripts, not `vendor/`: `packages/anatomy/catalogue.mjs` (`rewriteSpecLinks`), `packages/anatomy/build.mjs` (passes `slugSet`), `packages/anatomy/english.mjs` (strips unbundled `anatomy-article:` links to plain label text), and `src/ws-anatomy.js` (runtime guard for unbundled `anatomy-article:` links).
- `packages/anatomy/test/catalogue.test.mjs` test 8 (`every internal link in every sheet resolves to a real format or bundled article`) scans every markdown link across `summary`, `sampleNote`, `spec.intro`, `spec.mapped`, `spec.limits`, and `faq` for all 96 formats and explicitly asserts the 6 `anatomy:` links; test 7 checks blog articles for `anatomy:` and bundled `anatomy-article:` targets. All 9 tests passed.
- Independent check of `src/packs/sheets-data.json.gz` (40 bundled articles): `memory-fill-patterns` is not bundled, `magic-numbers` no longer links to it (`Not every well-known value is a magic number. \`CDCDCDCD\` and \`BAADF00D\` are fill patterns that debugging tools write into memory, and they name no format.`), and there are `[]` dead `anatomy:` links, `[]` dead `anatomy-article:` links, and `[]` raw `#...` links across bundled formats and articles.

### 4. Index jumps from `#file-reference/find` across all 10 shelves — PASS (2 non-blocking observations)
- `CODEX_PORT=8791 python3.12 test/anatomyviz.py` exited `0`, passing `check_index_jumps` for all 10 shelves (`WAV`, `PNG`, `MP4`, `XZ`, `ZIP`, `PDF`, `Safetensors`, `ELF`, `STL`, `Doom WAD`) at both `1280x800` and `390x844` under `reduced_motion='reduce'`.
- Independent default-motion (smooth scroll) Playwright check confirmed all 20 jumps (`10 shelves × 2 viewports`) finish focused on `.an-sheet-title` (`focused=True`) below `#top` (`barBottom=46`, settled `top=126`, `gap=+80`).
- **Non-blocking observation 1 (`src/style.css:336`, `src/anatomy.add.css:71`):** `html { scroll-padding-top: 62px }` and `.an-sheet-title { scroll-margin-top: 64px }` stack to `126px` from the top of the viewport (`80px` gap below the `46px` `#top` bar). The title is visible below `#top` and focused, so it passes; reducing `.an-sheet-title`'s `scroll-margin-top` would remove the double offset if desired.
- **Non-blocking observation 2 (long smooth scroll on `codes#codec-files`):** under default (non-reduced) motion at `1280x800`, jumping to `XZ` kept scrolling smoothly until `t≈3600 ms` while labs above resized `scrollHeight` to `21376px`; it initially read `top=285` at `t≈3.4 s` and settled cleanly at `top=126, focused=True` from `3.6 s` onward.

### 5. All 96 formats at 320 px width with every `<details>` open — PASS
- `test/anatomyviz.py` `check_320px_all_formats` opened all 96 placed formats at `320x640` with every `<details>` open and passed with zero horizontal overflow on `.an-shelf` and `document.documentElement`.
- Independent detailed check at `320x640` with every `<details>` open:
  - `safetensors`: shelf `286/286`, doc `320/320`, sample `<select>` `w=118, right=191`, unclipped overflow `>320px`: `[]`.
  - `mca`: shelf `286/286`, doc `320/320`, sample `<select>` `w=266, right=293`, unclipped overflow `>320px`: `[]`.
  - `wmf`: shelf `286/286`, doc `320/320`, sample `<select>` `w=266, right=293`, unclipped overflow `>320px`: `[]`.
  - `nbt`: shelf `286/286`, doc `320/320`, sample `<select>` `w=266, right=293`, unclipped overflow `>320px`: `[]`.
  - `msi`: shelf `286/286`, doc `320/320`, sample `<select>` `w=266, right=293`.
  - `pud`: shelf `286/286`, doc `320/320`, sample `<select>` `w=266, right=293`.
  - Wide `.an-region` buttons inside the byte map are clipped inside their own horizontally scrollable container.

### 6. `file-reference-check` quiz in `chapters/ch_file_reference.py` — PASS
- Q1 (ZIP reading from the end): right `84 chars / 15 words`; wrongs `85 chars / 14 words` and `85 chars / 14 words`. Both distractors are plausible (the first refers to local headers omitting compressed size "until the end of the archive stream", which is false as stated because data descriptors follow each entry rather than sitting at the end of the stream).
- Q2 (DOCX/XLSX/PPTX/APK container): right `85 chars / 14 words`; wrongs `85 chars / 13 words` (`tar`) and `84 chars / 14 words` (`Compound File Binary`). All three are plausible container formats taught in the book.
- Q3 (program samples rule): right `60 chars / 11 words`; wrongs `62 chars / 11 words` and `60 chars / 10 words`. Comparable lengths and plausible alternatives.

### 7. Zero em dashes in `chapters/ch_file_reference.py` — PASS
- Verified programmatically: `em dashes: 0`, `en dashes: 0`.

### 8. Shelf intro `#posters/explorer-*` links and `extra.json` `home` targets — PASS
- All 14 `posters#explorer-*` sections in `data/new/ch_ref_posters.json` are linked from their exact shelf intro paragraphs:
  - `chapters/ch_sound.py`: `FLAC` (`#posters/explorer-flac`), `Ogg` (`#posters/explorer-ogg`), `AAC` (`#posters/explorer-aac`), `AIFF` (`#posters/explorer-aiff`), `CAF` (`#posters/explorer-caf`), `RF64` (`#posters/explorer-rf64`).
  - `chapters/ch_images.py`: `TIFF` (`#posters/explorer-tiff`), `DICOM` (`#posters/explorer-dicom`).
  - `chapters/ch_video.py`: `Matroska` (`#posters/explorer-mkv`).
  - `chapters/ch_found_03_codes.py`: `XZ` (`#posters/explorer-xz`).
  - `chapters/ch_file_reference.py` (`#archives`): `7-Zip` (`#posters/explorer-sevenzip`), `ISO 9660` (`#posters/explorer-iso`), and `UDF` (`#posters/explorer-udf`, accurately described as a layout guide; `data/new/ch_ref_posters.json` opens `explorer-udf` with prose rather than an immediate `fmtanat` widget).
  - `chapters/ch_file_reference.py` (`#programs`): `Java class` (`#posters/explorer-class`).
- `packages/anatomy/extra.json`:
  - Contains no `formats#jpeg`.
  - `home.jpeg`: `["images#jpeg", "images#which-format", "formats#metadata", "codes#lossy"]`.
  - `home.heic`: `["images#heic", "images#which-format", "formats#metadata"]`.
  - `home.png`: `["images#png", "images#which-format", "formats#chunks", "formats#anatomy", "formats#parse"]`.
  - Every `home` target in `extra.json` exists in the 209 built chapters (`data/new/` overriding `data/base/`): `0` missing.
  - `packages/anatomy/formats.json` `home` entries match `extra.json` with `0` mismatches.

## Additional Checks

- `node packages/anatomy/vendor.mjs --check`: exit `0` (`1165 files in vendor/ are unchanged`, `369 files in imhex/ are unchanged`).
- `node packages/anatomy/catalogue.mjs --check`: exit `0` (`96 formats, 429 samples, 672 questions, 372 links`).
- `python3.12 tools/anatomy_formats.py --check`: exit `0` (`96 formats placed; up to date`).
- `python3.12 tools/consistency.py`: exit `0` (`problems: 0`).
- `python3.12 tools/ui_style.py --check`: exit `0` (`ui_style: ok (116 loose colours / 56 distinct, 28 corner sizes, 39 font sizes, 11 breakpoints)`).
- `npm test`: exit `0` (`94/94` pass, `0` fail, `0` skipped).
- `node --test packages/anatomy/test/catalogue.test.mjs`: exit `0` (`9/9` pass, `0` fail, `0` skipped).
- `test/anatomyviz.py` full output: `light: minimum byte text contrast 5.33:1`, `manual-dark (from system-light): minimum byte text contrast 7.76:1`, `dark: minimum byte text contrast 7.76:1`, `manual-light (from system-dark): minimum byte text contrast 5.33:1`, `20 shelf selections, AAC views, local uploads, PNG/ZIP checks, BMP pixels, cross-links, index jumps and 96x320px passed in Chromium`.
- `git diff --stat 19b04da..HEAD -- packages/anatomy/vendor/ packages/anatomy/imhex/`: empty (no changes).
- `git diff --stat origin/expand/formats-done..HEAD -- packages/fileanatomy/ src/packs/anatomy.js.gz`: empty (no changes).

## Gaps / Not Checked

- External HTTP/HTTPS URLs (format specs, references) were not fetched over the network.
- Native macOS/iOS app (`apple/`) and terminal reader (`apps/tui`) were not launched or tested interactively; only the web build in Chromium was tested (plus the existing static Swift check in `test/uipolish.py`).
- Only the 6 rewritten cross-format links in sheets were clicked live in Chromium; all other internal links across the 96 formats and 40 bundled articles were verified statically.
- `dist/index.html` was not rebuilt from scratch to verify byte-for-byte reproducibility (left untouched because this role does not edit or build outputs).
