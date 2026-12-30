PASS

# J6a build review

Independent review of J6a (`ab190d1`, `1c44ce5`, and the `padChecksums()` fix in `packages/fileanatomy/src/adapter.ts` / `src/packs/anatomy.js.gz` / `test/formatsviz.py`) against `docs/formats/research/J6a.md`, `docs/formats/PLAN.md` §3 ("What J1 taught"), and Gotti's Gate 2 notes. No chapter or code file was modified by the reviewer and nothing was committed.

## Summary

All checks pass. The single finding from the first pass (`sevenzip` offset 69 `CRC-32 values` over-padded to 10 hex digits) is resolved: `padChecksums()` now derives the hex width from the checksum name (`CRC-8` → 2, `CRC-16` → 4, `CRC-32` → 8, `CRC-64` → 16) before falling back to `fieldBytes * 2`, `src/packs/anatomy.js.gz` (`45,245 B` gz) emits `0xAA6EBA66`, and `test/formatsviz.py` `explorer` asserts `0xAA6EBA66`.

## Checklist

1. **Samples & `ffmpeg`:** PASS
   - `tone.aac` is 26 bytes (`FF F1 50 40 01 BF FC 00 C8 00 80 23 80 FF F1 50 40 01 BF FC 00 C8 00 80 23 80`), both frame payloads `00 C8 00 80 23 80`.
   - `ffmpeg -v error -i data/samples/<f> -f null -` succeeds with no errors for `tone.aac`, `tone.flac`, `tone.ogg`, and `clip.mkv`.
   - All 8 sample sizes and SHA-256 hashes match `J6a.md` §5 exactly.
   - Running all 8 compiled parsers from `src/packs/anatomy.js.gz` in Node.js emits the exact expected field counts (`24`, `41`, `8`, `74`, `25`, `35`, `71`, `92`) with zero OOB/overlap and zero `truncated`/`mismatch`/`invalid` states on valid samples.
2. **Placement of `explorer`:** PASS
   - Confirmed in both `chapters/ch_ref_posters.py` and `dist/toc.json`: `read` → `explorer` → `posters-explorer-check` → `where` → `posters-check` → `glossary-and-next-steps`.
   - `dist/toc.json` shows `posters` `time: 55`; `test/navviz.py` has `ITEMS = 1661`.
3. **Banned text / research marks:** PASS
   - Zero occurrences of `13818-7`, `[SOURCE`, `[TESTED]`, or `this site` in `chapters/ch_ref_posters.py`, `src/ws-9-fmt-e.js` (J6a loader), `src/packs/anatomy.js.gz`, and all emitted field text.
4. **Checksum zero-padding outside `vendor/`:** PASS (re-verified after fix)
   - Padding lives in `packages/fileanatomy/src/adapter.ts:54-62`, not `vendor/`.
   - `flac` `CRC-8` is `0xCE · valid`, `CRC-16` is `0x0E85 · valid`.
   - `ogg` `CRC-32` values are `0x99570C98 · valid`, `0xC27BDBD5 · valid`, `0xC85281A8 · valid`.
   - `xz` `Header CRC-32` is `0x46B4D6E6 · valid`, `Block header CRC-32` is `0x9C41988F · valid`, `CRC-64` is `0x3D9ADB07748E2E32 · valid`, `Index CRC-32` is `0x0E700A32 · valid`, `Footer CRC-32` is `0x7DF3B61F · valid`.
   - `sevenzip` `Start header CRC` is `0xA263A3E7 · valid`, `Next header CRC` is `0xB250AC87 · valid`, and `CRC-32 values` is `0xAA6EBA66` (8 hex digits, matching `J6a.md` §5 line 366).
   - `test/formatsviz.py` `explorer` now asserts `0xAA6EBA66` for `sevenzip`.
5. **Gate 2 choices (`Hello.class`, `fflate`, `IFD`):** PASS
   - `tools/make_samples.py` embeds `Hello.class` as base64 with Java source and `javac -g:none --release 21 Hello.java` documented.
   - `packages/fileanatomy/build.mjs` stubs `fflate` (`Unzlib` stub present in `src/packs/anatomy.js.gz`).
   - `chapters/ch_ref_posters.py` does not duplicate `IFD` in its glossary (adds `EBML`, `ADTS`, `granule position`, `constant pool`, `bytecode`).
6. **§8 fixes, bundle hygiene, `src/ws-9-fmt-a.js`, em-dashes:** PASS
   - Fix 1 (`ogg.ts` `tour()` body emptied while keeping call site): `ogg` emits 41 fields.
   - Fix 2 (`wasm-ops.ts` copied to `vendor/` and `floatText` extracted in `build.mjs`): present.
   - Fix 3 & 4 (Turkish and nested `"this site"` stripping): `0` Turkish chars and `0` `"this site"` hits in rebuilt `src/packs/anatomy.js.gz` (`45,245 B` gzipped, `105,030 B` minified).
   - Fix 5 (`serialization` → `serialisation`, ` · —` stripped, `by()` singular/plural fix at build time): all verified; zero `serialization`, zero `color`, zero pluralisation errors, and zero em-dashes (`—`) in emitted fields (the 3 `—` chars inside `src/packs/anatomy.js.gz` are source literals in `javaClass.ts`'s fallback and `adapter.ts`'s `cleanText()` regex).
   - Fix 6 (`fflate` stubbed): verified.
   - `src/ws-9-fmt-a.js`: untouched in `6c8b1f3..HEAD`.
   - `chapters/ch_ref_posters.py` and `src/ws-9-fmt-e.js` (J6a loader): zero em-dashes (`—`).
   - Malformed-input clamping (`Math.min(model.short, data.length)`) is present in `adapter.ts:110`; empty inputs return 0 fields and half-truncated inputs stay in bounds with no overlap.
