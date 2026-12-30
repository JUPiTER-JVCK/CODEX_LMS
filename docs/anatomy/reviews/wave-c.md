PASS

Independent review of **Phase 3, Wave C** and **Wave B corrections (Part A)** on branch `expand/anatomy` (HEAD `335ec17`).

Findings: **0 blocking**, **1 non-blocking**.

## Non-blocking findings

1. **`docs/anatomy/PLAN.md:6`** — *"Phase 3, Wave B complete (`sound#sound-files` 9, `images#picture-files` 25, `video#video-files` 7, `codes#codec-files` 6, `file-reference` 69 across 7 shelves including `fonts` + `#file-reference/find` index; 116 formats placed: 96 vendored + 20 own … stopped at Gate 4, Wave B awaiting Gotti."*
   - What: Status banner still reflects Wave B (`116` / `69`). Expected to be updated after this review clears Gate 4, Wave C. (No stale `116` or `sixty-nine` format counts remain in `chapters/`, `data/placements.json`, `src/ws-9-art-e.js`, or `src/ws-anatomy.js`.)

## Verification summary

### 1. Wave B corrections (Part A, commit `655b4ec`)
- **`packages/anatomy/own/eps.json` / `tools/anatomy_own/eps.py`**: `%%HiResBoundingBox` is removed (`eps.json` contains 0 occurrences).
- **`tools/anatomy_own/own_sheet.py`**: `check_mapped_codes()` checks every backtick token in `spec.mapped` against decoded sample bytes (latin-1, hex, spaced hex, binary bits) and model labels/descriptions/tour text, with a 5-entry reasoned `MAPPED_CODE_EXCEPTIONS` dict (`ttf`/`otf` `checkSumAdjustment`/`indexToLocFormat`, `rpm` `FILERDEVS`/`FILEDEVICES`). Called from `validate_entry()`.
- **`src/ws-anatomy.js`**: `allOwn = options.length > 0 && options.every(option => option.own)` renders `'Sheets made for this book.'` as the default credit on all-own shelves. Confirmed live on `file-reference#fonts` (`Fonts`). Mixed shelves show `'Sheets from File Anatomy (Apache-2.0) and sheets made for this book.'`; vendor-only shelves show `'Sheets from File Anatomy (Apache-2.0), adapted for this book.'`.
- **`packages/anatomy/placement.json` & `docs/anatomy/PLAN.md`**: `PCAPNG` is removed from `file-reference#data` `later`, and `PLAN.md` records why (the vendored `pcap` sheet `"PCAP / pcapng"` already maps pcapng blocks and includes `presets/blocks.pcapng`; own total becomes **39** instead of 40).

### 2. Wave C sheets (8 formats, commit `335ec17`)
Every sentence of `summary`, `sampleNote`, `spec.intro`, `spec.mapped`, `spec.limits`, `faq`, and sample `label`/fields/groups/tour in `packages/anatomy/own/*.json` was compared against `docs/anatomy/research/*.md` and checked independently against the decoded raw sample bytes:

| Key | Bytes | Fields | Raw-byte independent check | ImHex pattern | Notes |
| --- | ---: | ---: | --- | --- | --- |
| `asn1` | 21 | 16 | `30 13`, `02 01 2A`, `01 01 FF`, `04 05 "CODEX"`, `0C 02 "Hi"`, `05 00` verified | `[]` (none staged) | Uses DER; explains how BER differs (indefinite lengths, non-minimal lengths, constructed strings, any non-zero `BOOLEAN TRUE`). |
| `protobuf` | 12 | 7 | `08 96 01` (field 1, varint 150), `12 05 "CODEX"`, `18 01` verified | `patterns/protobuf.hexpat` | States wire bytes carry no field names; shows matching `.proto` (`syntax = "proto3"; message Sample { int32 id = 1; string label = 2; bool active = 3; }`) in `spec.intro` and `faq`. |
| `bson` | 31 | 12 | LE int32 size 31, `0x10 "a\0" 42`, `0x02 "hi\0" 6 "CODEX\0"`, `0x08 "ok\0" 1`, `0x00` verified | `patterns/bson.hexpat` | Matches BSON 1.1 and `bson.md`. |
| `msgpack` | 13 | 11 | `83 a1 "a" 2a a2 "ok" c3 a1 "s" a2 "hi"` verified | `patterns/msgpack.hexpat` | Matches `msgpack.md`. |
| `bencode` | 30 | 12 | `d1:ai42e1:lli1ei2ee1:s5:CODEXe` verified | `patterns/bencode.hexpat` | Matches BEP 3 and `bencode.md`. |
| `bplist` | 81 | 18 | `bplist00` header; decoded independently with `plistlib.loads` to `{"active": True, "count": 42, "name": "CODEX"}` | `patterns/bplist.hexpat` | Matches `bplist.md`. |
| `pickle` | 31 | 14 | Disassembled independently with `pickletools.genops()` (14 opcodes, `PROTO 4`, `FRAME 20`, no callable/import opcodes, `STOP` at 30) | `patterns/pickle.hexpat` | Warns loading a pickle can execute code (`read it, do not run it or load it`); `docs/anatomy/research/pickle-check.py` imports `pickletools` only (never `pickle`). |
| `openssh` | 258 | 25 | `openssh-key-v1\0`, matching `checkint` `0x12345678`, seed `CODEX SAMPLE KEY - DO NOT USE IT` at 161..192, comment `codex-sample-do-not-use`, padding `01..06` verified | `patterns/openssh.hexpat` | Warns never to use the throwaway key across `summary`, `sampleNote`, `spec.intro`, `spec.limits`, `faq`, and field `desc`. |

- **Prose checks across all 8 Wave C JSONs:**
  - Zero `[TESTED]`, `[SOURCE`, or `research` strings in reader-facing text.
  - British spelling clean (`serialise`, `serialisation`, `summarised`).
  - Raw-byte upload message present in `sampleNote` and `spec.limits` for all 8.
  - Credit reads `"Sheet made for this book."` when each sheet is open.
  - ImHex patterns staged for all 7 non-`asn1` formats and exist under `packages/anatomy/imhex/`.

### 3. Counts, placement, prose and art
- `packages/anatomy/placement.json`: **124** formats total (**96** vendor + **28** own), all unique.
- `file-reference`: **77** formats across **7** non-empty shelves.
- `file-reference#data`: **17** formats, `later: []`.
- Remaining `later`: **11** formats under `file-reference#disks` (`28 + 11 = 39` own total).
- `chapters/ch_file_reference.py`, `chapters/ch_found_formats.py`, `data/placements.json`, and `src/ws-9-art-e.js` updated cleanly to `124` / `seventy-seven` / `seventeen`.

### 4. Automated checks & protected paths
All exited `0`:
- All **28** `tools/anatomy_own/*.py --check` under `python3.12 -s`.
- `python3.12 tools/anatomy_formats.py --check` (`124 formats placed; up to date`).
- `node packages/anatomy/vendor.mjs --check` (`1165 files in vendor/ are unchanged`, `369 files in imhex/ are unchanged`).
- `node packages/anatomy/catalogue.mjs --check` (`96 formats, 429 samples, 672 questions, 372 links`).
- `node --test packages/anatomy/test/catalogue.test.mjs` & `npm run test:parsers -w @codex/anatomy` (**126/126 pass**).
- `python3.12 tools/consistency.py` (`problems: 0`).
- `python3.12 tools/restructure.py check --phase 4` (`nothing is missing`).
- `python3.12 tools/ui_style.py --check` (`ok`).
- Empty diffs on `packages/anatomy/vendor/` and `packages/anatomy/imhex/` vs `19b04da`.
- Empty diffs on `packages/fileanatomy/` and `src/packs/anatomy.js.gz` vs `origin/expand/formats-done`.

### 5. Playwright Chromium check (offline, all `<details>` open)
Served `dist/` locally (note: port `8796` reported `Address already in use` on re-bind after the first run, so the final pass ran on `8797`; external requests aborted for offline check).
- Viewports: `1280×800` (light), `390×844` (dark), `320×640` (dark).
- All 8 Wave C sheets opened cleanly with zero console errors, zero page errors, zero horizontal overflow, exact `"Sheet made for this book."` credit, and zero stray markdown backticks in prose. (The only `` ` `` character in rendered `innerText` on `openssh` is byte `0x60` inside the hex dump ASCII column of the Ed25519 public key bytes `60 22 EE D5 60 6A 0D D8`.)
- `file-reference#fonts` default credit confirmed as `"Sheets made for this book."`.

## Gaps / limits of this check
- External specification URLs were not fetched live during this offline verification pass.
- No code was modified and no commits were pushed.
