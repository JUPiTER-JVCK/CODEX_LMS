PASS

Independent review of Wave A on branch `expand/anatomy` at HEAD `8750cc18ee56b9ff038037f4af0964c7864ebd2b`. No code was edited, nothing was committed and no subagents were started. Zero blocking findings (one informational note about `docs/anatomy/PLAN.md` status wording is listed under Notes).

## 1. Per-format verification (`own/KEY.json` vs `research/KEY.md`, `KEY-check.py` and raw bytes)

All nine `tools/anatomy_own/KEY.py --check` commands passed. Every `packages/anatomy/own/KEY.json` matched the sample bytes and every field (`o`, `n`, `k`, `name`, `val`, `desc`, `gi`, `bits`) produced by `docs/anatomy/research/KEY-check.py` with zero diffs, zero holes, zero overlaps, valid kinds (`sig`, `hdr`, `len`, `dat`, `chk`, `str`, `gap`), matching group ranges, field-aligned tour spans, and valid non-overlapping bit ranges within each field's bit width. All `spec.limits` include the same research limits plus one final line noting that opening another file shows raw bytes. All poster IDs match `data/posters/list.txt`.

| Key | Size | Fields / groups / tour / bits | Exts & MIME | FAQ | ImHex staged | Posters | Independent raw-byte check |
| --- | ---: | --- | --- | ---: | --- | --- | --- |
| `qoi` | 36 B | 15 / 8 / 3 / 12 | `.qoi`, `image/qoi` | 7 | `patterns/qoi.hexpat` | `qoi` | `qoif`, 4×2, ch=4, cs=0; replayed all 6 op types to 8 RGBA pixels; pixel 0 slot = `(3·40+5·50+7·60+11·128) mod 64 = 22`; end marker `0000000000000001`. |
| `midi` | 42 B | 24 / 6 / 4 / 20 | `.mid`, `.midi`, `audio/midi` | 6 | `patterns/midi.hexpat` | `midi` | `MThd` len 6, format 0, 1 track, 480 tpq; `MTrk` len 20 ending at byte 42; events: Set Tempo `0x07A120` (500,000 µs), Note On 60 vel 64 at dt 0, Note Off 60 vel 64 at dt 480, End of Track `FF 2F 00` at dt 0. Uses stable `https://midi.org/standard-midi-files-specification` (no `drive.usercontent.google.com`). |
| `jp2` | 175 B | 67 / 11 / 4 / 19 | `.jp2`, `.jpg2`, `image/jp2` | 6 | none | none | Outer boxes `jP  ` (0, 12), `ftyp` (12, 20), `jp2h` (32, 45), `jp2c` (77, 98); `ihdr` 2×2, 1 comp, 8-bit unsigned, compression 7; `colr` method 1, enum 17 (greyscale); `SOT` `Lsot=10`, `Psot=23`, ends at 173; `EOC=FFD9`. |
| `bz2` | 50 B | 11 / 3 / 3 / 9 | `.bz2`, `application/x-bzip2` | 6 | none (`bzip3.hexpat` NOT attached) | `bz2` | `bzip2 -dc` decoded `b'wave A\n'`. Header `BZh1`, block marker `0x314159265359`, block CRC `0xA79EF3B4` (recomputed `0xA79EF3B4`), EOS at bit 317 `0x177245385090`, stream CRC `0xA79EF3B4`, padding `000`. |
| `lz4` | 44 B | 14 / 3 / 3 / 16 | `.lz4`, `application/x-lz4` | 6 | `patterns/lz4.hexpat` | `lz4` | Magic `0x184D2204`, `FLG=0x7C`, `BD=0x40`, content size 17, HC `0xC5` (recomputed XXH32 `0xC5`), block len 13 replayed to `b'ABCDABCDABCDhello'`, block checksum `0x27812680` (match), end mark `0`, content checksum `0x6D80E51E` (match). |
| `zstd` | 20 B | 6 / 3 / 3 / 9 | `.zst`, `application/zstd` | 6 | `patterns/zstd.hexpat` | `zstd`, `zstd-skip` | Magic `0xFD2FB528`, `FHD=0x24`, `FCS=7`, block header `(last=1, type=0 raw, size=7)`, data `b'wave A\n'`, content checksum `0xCE449A8E` (recomputed low 32 bits of XXH64 `0xCE449A8E`). |
| `cab` | 81 B | 27 / 4 / 3 / 18 | `.cab`, `application/vnd.ms-cab-compressed` | 6 | `patterns/cab.hexpat` | `cab` | `MSCF`, size 81, v1.3, `coffFiles=44`, `coffCabStart=66`, `fname=b'a.txt\x00'`, `cbData=7`, `cbUncomp=7`, data `b'wave A\n'`, checksum `0x6551207A` (recomputed `0x6551207A`). |
| `cpio` | 248 B | 33 / 3 / 3 / 0 | `.cpio`, `application/x-cpio` | 6 | `patterns/cpio.hexpat`, `patterns/cpio_new_ascii.hexpat`, `patterns/cpio_portable_ascii.hexpat` | `cpio-bin`, `cpio-ascii` | Entry 1 `070702`, ino 1, mode `0o100644`, `a.txt\0`, 7 bytes `b'wave A\n'`, sum 542 (recomputed 542), next at 124; Entry 2 `070702`, `TRAILER!!!\0`, size 0, sum 0, end at 248. |
| `zim` | 653 B | 128 / 25 / 4 / 3 | `.zim`, `application/x-zim` | 6 | `patterns/zim.hexpat` | none | Magic `0x044D495A`, v6.1, 9 entries, 1 cluster, pathPtr 102, titlePtr 174, clusterPtr 210, mimePtr 80, csumPos 637, cluster 0 at 459 (`cinfo=1`), blob 0 `b'wave A\n'`, blob 4 is valid 48×48 PNG (all CRCs ok, decompressed IDAT 336 B), archive MD5 matches `a8fbd3ab57aeba667141733accdb52ec`. |

Total across Wave A: **1,349 bytes, 325 fields**. All 9 entries are present in `src/packs/sheets-data.json.gz` (105 formats total). Every staged ImHex pattern in `src/packs/sheets-imhex.json.gz` matches disk byte-for-byte; `bzip3` is not referenced in any `own/*.json` file.

## 2. Prose, draft markers and British spelling

- Zero occurrences of `[TESTED]`, `[SOURCE`, or the word `research` (case-insensitive) in any of the 9 `packages/anatomy/own/*.json` files or in their rendered Chromium sheet text.
- Zero `drive.usercontent.google.com` URLs in any `own/*.json` (`midi.json` uses `https://midi.org/standard-midi-files-specification`).
- British spelling check across all 9 JSON files found no American spelling issues (only `byte-aligned`, which is standard technical English).

## 3. Independent Chromium checks and QOI upload

Served `dist/` on spare port `8793` and tested all 9 sheets in Playwright Chromium with **all `<details>` opened**:

- `1280x800` (light): 9/9 sheets ok, 0 overflow, 0 page errors, 0 external requests.
- `390x844` (dark): 9/9 sheets ok, 0 overflow, 0 page errors, 0 external requests.
- `320x640` (dark): 9/9 sheets ok, 0 overflow, 0 page errors, 0 external requests.
- Credit text on every Wave A sheet is literally `"Sheet made for this book."` (no mention of File Anatomy).
- Raw-byte note is shown on every Wave A sheet (`"raw bytes"` and `"no built-in parser"`).
- All 9 staged ImHex patterns (`qoi.hexpat`, `midi.hexpat`, `lz4.hexpat`, `zstd.hexpat`, `cab.hexpat`, `cpio.hexpat`, `cpio_new_ascii.hexpat`, `cpio_portable_ascii.hexpat`, `zim.hexpat`) opened with exact disk text, GPL notice, and working full GNU General Public License modal.
- `jp2` and `bz2` render 0 ImHex pattern items and contain no `.hexpat` or `bzip3` reference.
- Uploading `sample.qoi` on the QOI sheet did not throw and showed status `'Showing raw bytes of sample.qoi (no built-in parser for other files of this format).'` and note `'Showing raw bytes; this sheet has no built-in parser for other files of this format.'`.

## 4. Updated counts and prose across chapters and data

- `chapters/ch_sound.py`: MIDI row added (9 formats); `Format Explorer` wording updated.
- `chapters/ch_images.py`: `25 picture and colour formats` (QOI in Everyday, JPEG 2000 in Desktop and print); `Format Explorer` wording updated.
- `chapters/ch_video.py`: `seven` unchanged; `Format Explorer` wording updated.
- `chapters/ch_found_03_codes.py`: `six single-stream compression formats` (BZIP2, LZ4, Zstandard added to table and shelf about text); `Format Explorer` wording updated.
- `chapters/ch_found_formats.py`: `fifty-eight more formats and indexes all 105 in this book`.
- `chapters/ch_file_reference.py`: `fifty-eight` / `105` in intro, index, metadata and summary; `Nine formats` for archives/disc images with CAB, CPIO, ZIM added to table; `Format Explorer` wording updated; Game data sentence rewritten cleanly into two sentences.
- `data/placements.json`: `105 file formats, each mapped to its bytes, samples, reading tour and specification.`
- `src/ws-9-art-e.js`: 15×7 grid with `Sound (9)`, `Images (25)`, `Video (7)`, `Codecs (6)`, `File reference (58)` (`9+25+7+6+58 = 105`) and label `105 formats mapped byte by byte`.
- `data/rfcs.json`: RFC `8878` added (`"Zstandard Compression and the 'application/zstd' Media Type"`).
- Search for stale `96`, `ninety-six`, `55`, `fifty-five`, `23`, `twenty-three` and `poster explorer` found **0 stale hits** in `chapters/`, `data/`, `src/`, `README.md` or `docs/wiki/`.

## 5. Checks, tests and git diff boundaries

All passed:
- `python3.12 tools/anatomy_own/KEY.py --check` (all 9 keys ok)
- `node packages/anatomy/vendor.mjs --check` (`1165 files in vendor/ are unchanged`, `369 files in imhex/ are unchanged`)
- `node packages/anatomy/catalogue.mjs --check` (`96 formats, 429 samples, 672 questions, 372 links`)
- `python3.12 tools/anatomy_formats.py --check` (`105 formats placed; up to date`)
- `python3.12 tools/consistency.py` (`problems: 0`)
- `python3.12 tools/restructure.py check --phase 4` (`nothing is missing`)
- `python3.12 tools/ui_style.py --check` (`ok`)
- `node --test packages/anatomy/test/catalogue.test.mjs` (`10/10 pass`)
- `npm run test:parsers -w @codex/anatomy` (`107/107 pass`)
- `CODEX_PORT=8791 python3.12 test/anatomyviz.py` (passed; min contrast 5.33:1 light, 7.76:1 dark; 105×320px and Wave A passed)
- `CODEX_PORT=8791 python3.12 test/artviz.py` (`185 opening pictures; problems: 0`)
- `git diff --stat 19b04da -- packages/anatomy/vendor/ packages/anatomy/imhex/`: empty
- `git diff --stat origin/expand/formats-done -- packages/fileanatomy/ src/packs/anatomy.js.gz`: empty
- `git diff --stat origin/anatomy/research-a -- docs/anatomy/research/`: empty

## 6. Notes (non-blocking)

- `docs/anatomy/PLAN.md` line 6 still shows the Phase 2 counts (`images#picture-files 23`, `codes#codec-files 3`, `file-reference 55`, `96/96`) in the status line leading into Wave A; the remaining `96` mentions in `PLAN.md` accurately describe the vendored base (`packages/anatomy/vendor/`). The lead can update line 6 when recording Wave A completion.

## 7. Gaps / not verified

- **External URLs:** not fetched live during this offline check (prior research review `docs/anatomy/research/wave-a.review.md` records opening them).
- **Other readers:** native macOS/iOS app (`apple`) and terminal reader (`apps/tui`) were not run.
- **External format binaries:** not installed in this VM — `magick`, `convert`, `ffmpeg`, `ffprobe`, `lz4`, `zstd`, `cabextract`, `cpio`, `midicsv` and Python `libzim`. Only `bzip2` (`/usr/bin/bzip2`) was present and used to decode the `bz2` sample directly; the other 8 samples were independently verified in Python directly from their raw decoded bytes.
