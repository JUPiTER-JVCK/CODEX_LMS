PASS

Re-checked `docs/formats/research/J6a.md` and `docs/formats/research/J6a-checks.py` after the revision on branch `expand/formats` (no other files modified, nothing committed).

`python3.12 docs/formats/research/J6a-checks.py` exits `0` (`Checks run: 2662, failed: 0`). Bundle build (`103,039 B` minified, `44,251 B` gzipped level 9; `0` Turkish chars, `0` `"this site"`), all 8 valid sample parses, and all 25 malformed-input runs pass with zero exceptions, zero out-of-bounds fields and zero overlapping fields.

All 5 items from the first review are resolved:

1. **Checkpoint option-length balance (§7):** Verified verbatim parity and single right answer per question, zero style hits:
   - **Q1:** right `12` chars, wrong `[17, 12, 23]` (ratio `0.52`).
   - **Q2:** right `34` chars, wrong `[35, 33, 31]` (ratio `0.97`).
   - **Q3:** right `36` chars, wrong `[36, 33, 32]` (ratio `1.00`).
   - **Q4:** right `36` chars, wrong `[40, 33, 39]` (ratio `0.90`).
   Technical detail moved cleanly into the explanation strings.

2. **Duplicate glossary term `IFD` and global checks (§8, §9 Q3, `J6a-checks.py:801-821`):**
   - §8 now lists **5** new glossary terms (`EBML`, `ADTS`, `granule position`, `constant pool`, `bytecode`) and explicitly notes that `IFD` is already defined in `formats` and is **not** duplicated in `posters`.
   - §9 Q3 now cites `tools/consistency.py` (line 337 per-chapter check, line 359 global `R.term_key`) rather than the non-existent `tools/restructure.py --terms`.
   - `J6a-checks.py` now checks all 10 new IDs and 5 new glossary terms globally across all 208 chapters, and asserts that `IFD` already lives in `formats`.

3. **`J6a-checks.py` malformed-input coverage (`J6a-checks.py:475-477, 569-590`):**
   - Early return for `0 B` removed: all 8 compiled parsers are invoked directly on `new Uint8Array(0)` (zero exceptions; `flac`, `mkv`, `class`, `tiff` return `fields=0, short=0`; `ogg`, `aac`, `xz`, `sevenzip` return `fields=0, short=None`), and the empty-file message is generated afterward when `data.length === 0 && fields.length === 0`.
   - `class` now tests 4-byte `attribute_length` `[111:115] = FF FF FF FF` (`56` fields, `short=4294967410`, `bad=1`) plus bonus 2-byte `cp_count` `[8:10] = FF FF` (`36` fields, `short=None`, `bad=0`), and §5 line 457 instructs `adapter.ts` to clamp `Math.min(model.short, data.length)`.

4. **Figure density per prose sentence (§4, `PLAN.md` §3.4):**
   - `explorer-aac` (line 76) split into two sentences (`7-byte`, `twelve 1-bits`, `0xFFF` in sentence 2; `16-bit` in sentence 3; unshown `9 bytes` figure removed from prose).
   - `explorer-xz` (line 84) split into two sentences (`12-byte` + `FD 37 7A 58 5A 00` and `12-byte` + `59 5A` in sentence 2; `4 bytes` padding moved to sentence 3).

5. **Minor factual, link-precision and §5 parity fixes:**
   - §1 line 10 and §2 line 27 now state `chapter 207 of 208, before fixes`.
   - §2 line 36 (`7-Zip`) now notes `formats#magic` (`magicid` `SIGS`: `377abcaf271c`, `src/ws-9-fmt-a.js:595`).
   - §2 line 38 (`TIFF`) now accurately describes `images#practice` as `II*\0 and 12-byte entries in a directory`.
   - §4 line 92 (`explorer-class`) now leads with `#formats/mac-formats` for `CA FE BA BE` and clarifies that `#formats/magic` flags it when a reader drops a matching file.
   - §5 field tables match `DUMP_FIELDS=1` verbatim for `flac` (`24/24`), `ogg` (`41/41`), `mkv` (`74/74`), `xz` (`25/25`) and `sevenzip` (`35/35`); `aac` rows 4–6 now explicitly mark their abbreviation (`*(Abbreviated; parser emits the same note as frame 0.)*`).

Timing, style and repo state remain clean:
- `tools/restructure.py` formula: `5.79` base + ~`5.3–5.4` prose/table/headings + `40.00` (8 labs) + `4.00` (4-Q checkpoint) + `0.05` closing ≈ `55.17–55.25` min (shown **`55`**, well under `200`).
- `ITEMS` in `test/navviz.py`: `1659` -> `1660`.
- All 6 `packages/fileanatomy/` build findings verified; no premature edits to `chapters/`, `data/`, `test/`, or hand-written `src/` files; zero references to `expand/anatomy`, `packages/anatomy/`, or `src/packs/sheets*.gz`.
