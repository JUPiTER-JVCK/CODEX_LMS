PASS

# Independent review: `docs/formats/research/J6b.md` and `J6b-checks.py` (Gate 2)

Independently verified all 9 Gate 2 corrections from Gotti against `docs/formats/research/J6b.md`, `docs/formats/research/J6b-checks.py`, `tools/restructure.py`, and live `DUMP_FIELDS=1` output.

## Automated run

- `python3.12 docs/formats/research/J6b-checks.py` exited **0** (`SUMMARY: 50 checks run, 0 failed`).
- `restructure.in_fives(87.42)` returned **`85`**.
- `DUMP_FIELDS=1` confirmed all updated `iso` (85 fields, 12,288 B slice / 45,056 B virtual) and `dicom` (96 fields, 696 B) offsets and field names.
- All style, hygiene, collision, and link checks remain clean (zero ID/glossary collisions, zero Turkish chars, zero `"this site"`, British spelling, balanced checkpoint options, no em-dashes in reader-visible prose).

## Verification of all 9 Gate 2 corrections

1. **ISO hex folding:** **PASS.** §5 line 91, §6 line 199, §8 item 3, and §10 item 2 specify folding sectors 0–15 into one line (`0x0000 to 0x7FFF: 32,768 zero bytes, not drawn`), starting `hexHTML` with `from: 32768`, keeping `"System area"` in the field table, and ensuring clicking it does not throw.
2. **ISO `select='Standard identifier'`:** **PASS.** §5 line 93 matches `Standard identifier | CD001` in `DUMP_FIELDS=1`.
3. **DICOM `select='DICOM prefix'`:** **PASS.** §5 line 103 matches `DICOM prefix | DICM` in `DUMP_FIELDS=1`.
4. **ECMA-119 L and M path tables in `disc.iso.slice`:** **PASS.** `J6b-checks.py` writes a 10-byte L path table at sector 18 (offset `36864`) and a 10-byte M path table at sector 19 (offset `38912`), slice is `12,288` B (sectors 16–21 of 45,056 B `disc.iso`), `isoinfo -p` exits `0` (`Path table starts at block 18, size 10 | 1:    1 14`), `isoinfo -l` and `7z l` both find `HI.TXT`, and bare slice fails `isoinfo` (`rc=255`).
5. **UDF sector-size formula:** **PASS.** §2, §5 line 97, §7 Q2 explanation, and §8 AVDP glossary all use `256 × sector size` (`131,072` bytes at 512 B, `524,288` bytes at 2,048 B). Zero occurrences of `"over half a megabyte"`.
6. **DICOM UIDs and disclaimer:** **PASS.** Uses deterministic `uuid5`-derived `2.25.` UIDs (zero occurrences of pydicom root `1.2.826.0.1.3680043.8.498`), adds `(0020,000D)` (`474`) and `(0020,000E)` (`526`), moves pixel geometry to `578..667`, `(7FE0,0010)` to `668`, `Pixel data` to `680`, notes PS3.5 B.2 advises against `2.25.` for Implementation Class UID, and states it is a readable Part 10 file, not a complete clinical image. `dcmdump` exits `0`.
7. **Study time rounding:** **PASS.** §1 lines 13 & 19, §8 item 6, and `J6b-checks.py` show `87.42` min → **`85`** via `restructure.in_fives(87.42)`.
8. **UDF heading, field table note, and `thirteen` wording:** **PASS.** §5 line 95 is `UDF (.udf)`, `"Fixed by iso.ts:352 build-time replacement"` is removed from the `iso` field table (line 206), `"eight files"`/`"eight live labs"` are updated to `thirteen` (line 305 only quotes the replacement instruction), and zero IDs change.
9. **Primary specs & 13-parser bundle size:** **PASS.** §9 cites AIFF 1.3, AIFF-C (9/26/91), EBU Tech 3306 v1.1, and ITU-R BS.2088 with no remaining `UNVERIFIED` claims (line 320 only states "no remaining `UNVERIFIED` claims"). `udf.ts` is omitted from the bundle; measured 13-parser pack is `195,854 B` min → **`80,140 B` gz-9** (`+35,752 B` gz-9 / `+47,672 B` base64 over J6a).
