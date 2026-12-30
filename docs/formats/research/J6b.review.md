PASS

# Independent review: `docs/formats/research/J6b.md` and `J6b-checks.py`

Re-verified after fixes against `docs/formats/PLAN.md` (§3 "What J1 taught", §5 "The viewer"), `docs/formats/research/J6a.md` (form and quality bar), and Gotti's J6b requirements.

## Summary of verification

- `python3.12 docs/formats/research/J6b-checks.py` exited **0** (`SUMMARY: 49 checks run, 0 failed`).
  - Real CLI checks passed: `ffprobe`/`ffmpeg` on `tone.aiff` (86 B), `tone.caf` (100 B), `tone.rf64` (112 B); `isoinfo` and `7z` on full `disc.iso` (40,960 B, `HI.TXT;1` / `HI.TXT`); bare `disc.iso.slice` (8,192 B) rejected by `isoinfo` (`rc=255`) as expected; `dcmdump` on `synth.dcm` (544 B, `EXAMPLE^ADA`, `CODEX-0001`).
  - Combined bundle (14 parsers, J6a + J6b): `233,322 B` min → `94,142 B` gz-9 (`+49,754 B` gz-9 / `+66,340 B` base64 over J6a-only `44,388 B` gz-9), `turkish=0`, `thisSite=False`.
  - Malformed-input harness checked empty (0 B), cut-in-half, and `FF FF FF FF` patches for all 5 labs (`aiff`, `caf`, `rf64`, `iso_full`, `iso_slice_bare`, `dicom`): zero exceptions, zero OOB, zero negative sizes, zero overlaps.
  - Singular `"N byte"` check passed (with build-time fix documented for `iso.ts:352` `'8 byte'` → `'8 bytes'`).
- **ID and glossary collisions:** 0 hits across `chapters/*.py` for all proposed IDs and glossary terms (`ds64`, `both-endian`, `AVDP`, `VR`).
- **Style and hygiene:** zero `[SOURCE]`/`[TESTED]` marks in reader-visible prose, zero Turkish chars, zero `"this site"`, British spelling (`greyscale`), zero em-dashes in reader-visible prose (only in §9 Sources), `×` used in all dimensions (`4 × 4`, `256 × 2048`), all five `select='...'` values match field 0 (`Signature`, `Signature`, `Signature`, `System area`, `Preamble`), all target links (`#system`, `#sound/bits`, `#formats/everyday`, `#formats/magic`, `#formats/packages`, `#sec-files/layouts`) exist and match claims.

## All 5 prior findings verified resolved

1. **Balanced checkpoint options (`J6b.md` §7):** **PASS.**
   - Q1: right `49` chars vs wrongs `[43, 44, 46]` (avg `44.3`, `1.11×`).
   - Q2: right `49` chars vs wrongs `[48, 47, 48]` (avg `47.7`, `1.03×`).
   - Q3: right `39` chars vs wrongs `[36, 35, 36]` (avg `35.7`, `1.09×`).
2. **DICOM offset (`J6b.md` §6):** **PASS.**
   - Now reports `426..515` for image pixel geometry, `516` `Tag (7FE0,0010)`, `520` `VR OB`, `522` `Reserved 0`, `524` `Length 16 bytes`, and `528` `Pixel data` (16 B), matching `DUMP_FIELDS=1` exactly.
3. **Reader-visible text completeness (`J6b.md` §6 & §8):** **PASS.**
   - Full field tables included verbatim for `aiff` (14 rows), `caf` (16 rows), and `rf64` (20 rows), with clear structured tables matching `DUMP_FIELDS=1` for `iso` and `dicom`.
   - §8 item 5 now quotes the exact `posters` subtitle (`f'{len(INDEX)} file formats drawn byte by byte by Ange Albertini, plus thirteen live byte explorers.'`), summary bullet, and closing sentence verbatim.
4. **`posters` minutes formula (`J6b.md` §1 & `J6b-checks.py`):** **PASS.**
   - Both report `55.15` → **`87.42` min** (displayed as **87**; 853 prose/table/heading words = `4.27` min, 5 labs = `25.00` min, 3-Q check = `3.00` min). Well under the 200-minute ceiling.
5. **`images` in §2 "Already in the book":** **PASS.**
   - Explicitly notes zero hits for AIFF, CAF, RF64, ISO 9660, UDF, and DICOM in `chapters/ch_images.py` (noting only TIFF/DNG is covered there).
