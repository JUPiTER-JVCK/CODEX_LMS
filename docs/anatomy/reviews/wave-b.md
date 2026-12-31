PASS

Independent check of **Phase 3, Wave B** (`rtf`, `eps`, `ttf`, `otf`, `woff`, `woff2`, `pyc`, `dex`, `rpm`, `hex`, `uf2`) and the **Wave A corrections (A1–A4)** on branch `expand/anatomy` at `18a1a80`.

## Summary

- **Verdict:** `PASS` (0 blocking findings, 2 non-blocking notes).
- **Protected paths:** Empty `git diff --stat` on `packages/anatomy/vendor/` and `packages/anatomy/imhex/` vs `19b04da`, and on `packages/fileanatomy/` and `src/packs/anatomy.js.gz` vs `origin/expand/formats-done`.
- **Tests and checks:** All passed (see table below).
- **Browser check:** All 11 Wave B sheets plus updated `zstd` (both samples) and `zim` checked in Playwright Chromium offline at `1280×800` (light), `390×844` (dark), and `320×640` (dark) with all `<details>` open — 39/39 views passed with 0 console errors, 0 page errors, 0 horizontal overflows, and 0 stray markdown backticks.

## 1. Wave A corrections (A1–A4)

- **A1 (frozen research shape & rebuild):**
  - `tools/anatomy_own/own_sheet.py` (`normalize_samples`) accepts only the `{"samples": [...]}` shape; the old single-sample shape is removed.
  - Independently ran every `docs/anatomy/research/*-check.py` (all 20) and compared raw bytes, `bytes`, and `model` against `packages/anatomy/own/*.json`: **0 mismatches** across all 21 specimens.
  - `zim.json`: 1 sample, **677 bytes**, contains `CODEX Sample` and `a.txt` main page.
  - `zstd.json`: 2 samples — `sample` (20 bytes, `"Single raw block (7 text bytes)"`) and `compressed` (23 bytes, `"Compressed block (24 text bytes)"`) with readable notes. The summary and sample note reflect both blocks. `spec.limits[2]` accurately states: `"The two samples map one raw block and one compressed block with raw literals and one match sequence; run-length blocks, Huffman-coded literals and dictionaries are not shown."`
- **A2 (inline code / backticks):**
  - Verified `src/ws-anatomy.js` renders inline code via `inline(...)` for `summary` (L270), `spec.intro` (L271), `spec.mapped` / `spec.limits` (L273), `spec.links` labels (L276), `faq.q` / `faq.a` (L279), `sample.note` (L285), and `sampleNote` / `sample.note` below the viewer (L724).
  - Scanned all 20 `packages/anatomy/own/*.json`: 0 backticks in non-`inline()` fields (`links` labels, `sample.label`, `field.{name,val,desc}`, `tour.{title,text}`).
  - In `src/packs/sheets-data.json.gz`, the only `deb` backtick is the literal `0x60` end-marker inside `<code>`.
  - In Playwright across 39 sheet views, all `"` ` `"` occurrences outside `<code>`/`<pre>` were strictly raw `0x60` ASCII bytes rendered in the binary hex-viewer ASCII pane (`ttf`, `otf`, `woff`, `woff2`). Zero stray markdown backticks in prose.
- **A3 (CI check of own sheets):**
  - `.github/workflows/ci.yml` `anatomy` job (lines 163–168) loops over `tools/anatomy_own/*.py`, skips `own_sheet.py`, and runs `python "$script" --check`.
  - All 20 scripts passed under `python3.12 -s <script> --check`.
- **A4 (Tika removal):**
  - `rg -n "tika-mimetypes|Apache Tika media type definitions" tools/anatomy_own/ packages/anatomy/own/` returned 0 matches.
- **CPython 3.12 marshal comparison fix:**
  - Confirmed `docs/anatomy/research/pyc-check.py` line 53 uses `marshal.loads(PYC[16:]) == expected` (alongside `importlib.util.MAGIC_NUMBER == MAGIC`).
  - Confirmed `docs/anatomy/research/wave-b.review.md` records the independent check of the fix (lines 51–60).

## 2. Wave B (11 formats)

Formats checked: `rtf`, `eps`, `ttf`, `otf`, `woff`, `woff2`, `pyc`, `dex`, `rpm`, `hex`, `uf2`.

- **Byte maps:** Independently walked all 21 `packages/anatomy/own/*.json` samples (**7,492 bytes**, **1,109 fields**, **138 groups**, **73 tour steps**, **264 bit fields**). Every byte is covered with no holes or overlaps, bit fields stay in bounds and do not overlap, group memberships match, and tour steps are within bounds. **0 problems.**
- **Parity with research:** Exact match (`bytes`, `hex`, `model`) between each `packages/anatomy/own/KEY.json` and `docs/anatomy/research/KEY-check.py`.
- **Wording & style:**
  - 0 occurrences of `[TESTED]`, `[SOURCE`, or `research` in reader-facing text across all 20 own sheets.
  - British spelling checked across all 20 own sheets (0 American spelling hits).
  - Credit `"Sheet made for this book."` rendered on every checked own sheet via `src/ws-anatomy.js` L701.
  - Every Wave B `sampleNote` includes the raw-byte upload message (`"Opening a .<ext> file of your own shows its raw bytes; this sheet has no built-in parser for other <Name> files."`).
  - Safety wording: `pyc`, `dex`, `rpm`, and `uf2` all include `"Read it, do not run it."`; `uf2` additionally includes `"do not flash it"`.
- **ImHex patterns:**
  - Staged and present in `packages/anatomy/own/*.json` and `src/packs/sheets-imhex.json.gz` for `ttf` (`patterns/ttf.hexpat`, 14,825 B), `pyc` (`patterns/pyc.hexpat`, 9,265 B), `dex` (`patterns/dex.hexpat`, 4,436 B), `rpm` (`patterns/rpm.hexpat`, 7,968 B), `hex` (`patterns/intel_hex.hexpat`, 1,674 B), and `uf2` (`patterns/uf2.hexpat`, 4,684 B).
  - Absent (`[]`) for `rtf`, `eps`, `otf`, `woff`, and `woff2`.
- **Prose review:** Read all 11 Wave B sheets plus `zim` and `zstd` as a reader. Text is concise, accurate, free of typos and stale claims.

## 3. Counts, placement, prose and art

- `packages/anatomy/placement.json`:
  - `sound#sound-files`: 9
  - `images#picture-files`: 25
  - `video#video-files`: 7
  - `codes#codec-files`: 6
  - `file-reference#archives`: 9 (`zip`, `tar`, `sevenzip`, `rar`, `cab`, `cpio`, `zim`, `iso`, `udf`)
  - `file-reference#documents`: 6 (`pdf`, `eps`, `docx`, `xlsx`, `pptx`, `rtf`)
  - `file-reference#data`: 9 (`sqlite`, `dbf`, `parquet`, `tsm`, `mo`, `pcap`, `x509`, `gguf`, `safetensors`)
  - `file-reference#programs`: 16 (`elf`, `macho`, `pe`, `coff`, `ar`, `wasm`, `class`, `pyc`, `dex`, `apk`, `deb`, `msi`, `dmg`, `rpm`, `hex`, `uf2`)
  - `file-reference#fonts`: 4 (`ttf`, `otf`, `woff`, `woff2`)
  - `file-reference#disks`: 0
  - `file-reference#models`: 7
  - `file-reference#games`: 18
  - **`file-reference` total:** 69 across 7 active shelves.
  - **Grand total:** 116 unique formats (96 vendor + 20 own), 0 duplicates, 0 unplaced own sheets.
- Updated consistently in `chapters/ch_file_reference.py` (`116`, `sixty-nine`, `seven shelves`, `fonts`, `do not run them or flash them`), `chapters/ch_found_formats.py` (`sixty-nine`, `116`), `data/placements.json` (`116`), and `src/ws-9-art-e.js` (`File reference (69)`, `116 formats mapped byte by byte`).
- Stale-count grep (`\b105\b|fifty-eight|one hundred and five|six shelves`) across `chapters/`, `src/`, `README.md`, and `docs/wiki/`: 0 stale format counts.

## 4. Tests & checks run

| Check | Result |
| --- | --- |
| `python3.12 -s tools/anatomy_own/*.py --check` (20 scripts) | PASS (all 20 `ok`) |
| `python3.12 tools/anatomy_formats.py --check` | PASS |
| `node packages/anatomy/vendor.mjs --check` | PASS |
| `node packages/anatomy/catalogue.mjs --check` | PASS |
| `node --test packages/anatomy/test/catalogue.test.mjs` | PASS |
| `npm run test:parsers -w @codex/anatomy` | PASS (118/118) |
| `python3.12 tools/consistency.py` | PASS (`problems: 0`) |
| `python3.12 tools/restructure.py check --phase 4` | PASS (`nothing is missing`) |
| `python3.12 tools/ui_style.py --check` | PASS |
| Playwright Chromium (`dist/` on `:8795`, offline, 13 sheets × 3 viewports) | PASS (39/39, 0 console/page errors, 0 overflows, 0 stray markdown backticks) |

## Non-blocking notes

1. `docs/anatomy/PLAN.md` still records the Wave A status (`105` / `58` / `6 shelves`) — expected until Gate 4 Wave B is approved and `PLAN.md` is updated.
2. `src/ws-anatomy.js` line 312 renders `format.links` labels with `external(label, url)` rather than `inline(...)`. No current `own/*.json` link label contains backticks, so nothing breaks today, but worth noting if future sheets add inline code to web-reference titles.

## Gaps

- Optional external binary readbacks (`dexdump`, `libzim`, `Mido`, `OpenType Sanitizer`, `rpm2cpio`, `rpmkeys`, `SRecord`, `uf2conv`, `UnRTF`, `zimcheck`) were not re-run in this check environment; prior results are recorded in `docs/anatomy/research/wave-b.review.md`.
- External live URLs in `links` / `spec.links` were not fetched online during this check.
