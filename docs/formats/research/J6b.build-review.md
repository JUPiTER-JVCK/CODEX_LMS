PASS

# J6b Build Review (`expand/formats-2`, commits `021d84f`, `5d1c42e`, `7c981f3`)

Independent review of the J6b build against `docs/formats/research/J6b.md` and the Gate 2 decisions. Both findings from the first pass were fixed and rebuilt in `7c981f3`.

## Check summary

| Check | Result | Evidence |
| --- | --- | --- |
| UDF text-only, heading `UDF (.udf)`, `udf.ts` omitted | PASS | `chapters/ch_ref_posters.py:164` has `H3('UDF (\`.udf\`)', 'explorer-udf')` with no widget. `packages/fileanatomy/vendor/src/formats/udf.ts` does not exist. `__fmtAnatomy` in `src/packs/anatomy.js.gz` exports 13 parsers (no `udf` key); the 13 `UDF`/`BEA01`/`NSR02`/`NSR03`/`TEA01` string hits inside the bundle come from `iso.ts` (describing UDF volume-recognition sectors next to ISO 9660). |
| `src/packs/anatomy.js.gz` clean | PASS | `81,007` B gz (`197,175` B minified). `0` Turkish diacritics (`[ığüşöçİĞÜŞÖÇ]`). `0` hits for `"this site"`. |
| ISO 9660 slice, zero restoration, fold, `Standard identifier`, clickable `System area` | PASS | `data/samples/disc.iso.slice` is `12,288` B (SHA-256 `9d8f0962379a4efd358b87693af0265fd5806e800465b875bc600d9969b692e5`, matches brief). `adapter.ts` prepends `new Uint8Array(32768)`, sets `hexFrom = 32768`, `foldNote = '0x0000 to 0x7FFF: 32,768 zero bytes, not drawn'`, and returns `res.data`. `src/ws-9-fmt-a.js` has a minimal 3-line change for `res.data`, `from: res.hexFrom || 0`, and `.fm-blk`. `select='Standard identifier'` opens on `CD001`. `test/formatsviz.py` verifies fold text, first hex offset `8000`, `12288` hex nodes, and `Enter` on `tr[data-row="0"]` (`System area`). |
| DICOM `DICOM prefix`, `2.25.` UIDs, PS3.5 B.2 note, clinical caveat | PASS | `data/samples/synth.dcm` is `696` B (SHA-256 `ba67859dc9ea556b85a20eb346fffe73112e6244a253ea1ff1ffcc75c6164eda`, matches brief). Opens on `DICOM prefix`. Uses deterministic UUIDv5 `2.25.` UIDs (`tools/make_samples.py`); no pydicom root `1.2.826.0.1.3680043.8.498` in `synth.dcm` or `anatomy.js.gz`. Explicitly states `It is a readable Part 10 file, not a complete clinical image.` Fixed in `7c981f3`: `chapters/ch_ref_posters.py:168` and `dist/index.html` now state `PS3.5 B.2 advises against 2.25. for an Implementation Class UID, so it is used here for a teaching sample only`. |
| Sample sizes & SHA-256s match brief | PASS | `tone.aiff` (86 B), `tone.caf` (100 B), `tone.rf64` (112 B), `disc.iso.slice` (12,288 B), `synth.dcm` (696 B) all match `J6b.md` §6 verbatim. |
| `"eight"` → `"thirteen"`, no ID changes | PASS | Heading (`explorer`), intro, subtitle, summary bullet, closing sentence, and (fixed in `7c981f3`) the fourth learning goal (`chapters/ch_ref_posters.py:219`, rebuilt in `dist/index.html`) all say `thirteen`; `0` remaining `eight` matches in `chapters/ch_ref_posters.py`. All IDs preserved. |
| Checkpoints (`posters-explorer-check` untouched, `posters-explorer-j6b-check` balanced) | PASS | `posters-explorer-check` untouched. `posters-explorer-j6b-check` has 3 questions with 4 balanced options each (Q1: 48/44/44/45, Q2: 46/45/45/46, Q3: 38/36/36/37 chars). |
| `test/formatsviz.py` initial selections | PASS | `aiff`, `caf`, and `rf64` updated to `'Signature'` in `7c981f3` to match `J6b.md`. |
| Prose rules (no `—`, British spelling, `×`, no `[SOURCE]`/`[TESTED]`) | PASS | `0` em-dashes, `0` `[SOURCE]`/`[TESTED]` marks, British spelling (`greyscale`, `recognise`; no US hits), `×` used for dimensions (`4 × 4`, `256 × sector size`). |
| Untouched paths (`expand/anatomy`, `packages/anatomy/`, `src/packs/sheets*.gz`) | PASS | None touched in `021d84f..7c981f3`. |
| Study time & `ITEMS` | PASS | `chapters/ch_ref_posters.py:215` study time is `85`; `test/navviz.py:15` `ITEMS` is `1662`. |

## Hex header alignment fix review

**PASS** (commits `ea61c6b` sources, `04b1824` rebuilt `dist/index.html`)

| Check | Result | Evidence |
| --- | --- | --- |
| `src/formats.add.css` scoped rule | PASS | Line 54 adds `.fm-hex>.fm-hd{font-size:inherit;min-width:100%}` right after `.fm-hd{color:var(--dim);font-size:11px}`. `.fm-hd` itself is unchanged, leaving the loading and error headers in `src/ws-9-fmt-e.js:658,663` untouched. |
| `src/ws-9-fmt-a.js` ASCII header placeholders | PASS | Lines 466–468 append `cols` `<i class="fm-x"> </i>` placeholders inside `<span class="fm-as">` in `.fm-hd` so the sticky header row matches the byte rows' exact intrinsic width. |
| `test/formatsviz.py` `hexalign` check | PASS | Added to `CASES`; verifies `posters`, `formats` and `crypto-collisions` at `1280px` and `390px` (every column label centred within 2px of its byte cell, and header width at least byte row width). |
| Rebuilt `dist/index.html` & live test run | PASS | `04b1824` rebuilds `dist/index.html`. Ran `CODEX_PORT=8791 python3.12 test/formatsviz.py hexalign`: `posters` (13 views), `formats` (6 views) and `crypto-collisions` (2 views) all passed at both `1280px` and `390px` (`bad=[]`, zero page/console errors, `problems: 0`). |
