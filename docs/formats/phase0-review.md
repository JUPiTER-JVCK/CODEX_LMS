FIX

# Review of Phase 0

Checked 29 December 2026: `expand/formats` at `854d379`, against a fresh build of the book and the unpacked archive on Gotti's Mac.
`sources.md` passes. `coverage.md` needs three small corrections. **One finding changed the plan. Gotti decided it on the same day, as recommended.**

## What holds

- Only five files changed, none of them a chapter, code or `dist/`. The build gives an identical `dist/`.
- `test/links.py --static`, `test/sources.py`, `tools/lint_ascii.py`, `tools/ui_style.py` and `tools/consistency.py` report no problem. The last
  one was not run in Phase 0. Run it at every gate, after `npm ci` in `apps/tui`.
- `coverage.md` has 86 rows: 22 taught, 14 partly, 50 missing. Every section it names exists.
- `sources.md`: the checksums of all 51 indexed files it uses match the Mac copy. So do 1,256 of the 1,259 File Anatomy files; the other three
  are flagged and were not opened. The 25 code files for J6 are exactly what the 14 parsers need. Only `fflate` comes from outside.
- The pointers in `AGENTS.md` and `CLAUDE.md` and the line in `NOTICE.md` are right.

## For Gotti: J4 would teach something twice

The plan and `coverage.md` say that the book shows no DER bytes. That is wrong. `itp-cert#der`, "Read a certificate as bytes", explains tag,
length and value, and its lab `itpder` shows every item of four real certificates with its bytes. The mistake began in the plan.

| Job | Recommendation |
| --- | --- |
| J4 | **Drop the new section and the lab.** `crypto-pki#x509` gets at most two sentences and a link to `itp-cert#der`. It has no link there today |
| J5 | **Keep, but smaller.** An exercise in `itp-phone#practice` already reads the page size, page count and free pages from the first 100 bytes. J5 links to it and shows only what is missing: one page of rows, byte by byte |

## To fix in `coverage.md`

1. **X.509 / PEM:** replace "no DER bytes shown". Name `itp-cert#der` and its lab. It is taught (🟢), with no job.
2. **DMG:** the `koly` trailer is not unknown to the book. `formats#mac-formats` has a table row for it: 512 bytes, at the end. J1 builds on that row.
3. **SQLite:** the header is read in the exercise in `itp-phone#practice`, not in `itp-phone#deleted`.

**Not checked:** the 22 generated guides, the lists of excluded tests and samples name by name, and whether the parsers build.
