FIX

# Review of Gate 1: `reading material.zip`

Checked 29 December 2026 against `main` at `223c728`. The artefact's scope and exclusions are sound. Its integration design is not
ready to build. [PLAN.md](PLAN.md) replaces its section 5.

**Not checked:** the archive itself. It is 588 MB and the Drive connector stops at 10 MB. Everything below about the inside of the
ZIP is the artefact's own claim. Everything about the book was checked in the source or in a fresh build.

## What holds

- Keeping the archive out of the repo, and leaving out the ImHex patterns, the YARA rules, the raw Corkami programs and the 36 flagged files.
- File Anatomy as the only source worth working from. Its 86 formats add up by category (5+22+8+5+10+4+1+4+3+6+18).
- The poster count (126), the size of `apex.js.gz` (932 KB), and the statement that the Corkami material is already in the book.

## To fix

| # | The artefact says | What the book shows | Change |
| --- | --- | --- | --- |
| 1 | A new "86-format Byte Explorer" with its own interface | The book has that lab: `fmtanat` (`src/ws-9-fmt-a.js`, `-c.js`) shows 22 kinds of file byte by byte. At least 17 of the 86 are among them. A second viewer breaks rule 5 and brings a second look | One viewer. New formats become parsers for `fmtanat` |
| 2 | Weave "non-duplicate explanations" from 32 articles into chapters | It names only 16 of the 32. Of those, 8 are already taught, 6 partly, 2 not at all (section 4 of the plan) | A row for all 32 before anything is written. Skip what is taught |
| 3 | `sound`, `images` and `video` are "planned" | All three are written, approved and in `main` since pull request 121, merged 29 December 2026 | Treat them as finished chapters. Change them only through a brief |
| 4 | Branch: new, or align with `expand/media`? | `expand/media` is merged | New branch `expand/formats` from `main` |
| 5 | One reviewer at the end | The book works in the order brief, independent check, Gotti's approval, build, comparison with the brief | Use the three roles in `.claude/agents/` |
| 6 | "Rule 6: British prose" is the only step for style | Nothing says how a web page, article, diagram, sample or link becomes book material. That is what Gotti asked for | Section 3 of the plan |
| 7 | 373 presets go into the pack, minus 3 | Not one has a stated origin. Game data can be copyrighted, a DICOM file can hold a patient's data. `NOTICE.md` promises that samples not listed there were made for the book | Make our own samples. `test/sources.py` accepts only `data/samples/` and `data/corkami/` |
| 8 | 87 `.ksy` and `.hexpat` files are "authored under Apache-2.0" | `.hexpat` is ImHex's language, and the ImHex pattern collection is the GPL-2.0 source the artefact excludes. Kaitai's own collection states a licence per file | Read the header of each file. Ship none of them |
| 9 | "Excluding the 3 flagged archive presets" | Its own safety table lists 4 encrypted archives and 3 damaged or scanner-limit files. The three are not named | Name them. It stops mattering if no preset ships |
| 10 | The pack is small, so it fits | The build stops when `pub.html` passes 16 MiB. It stands at 12,008,577 bytes, 4,768,639 below the limit. The pack is stored as base64, so 0.84 MB becomes about 1.12 MB, a quarter of what is left | A budget of 500 KB in `pub.html` for the whole round |
| 11 | Home chapter `sqlite` | No such chapter. `sql` and `db-engine` exist | `db-engine` |
| 12 | The tests to pass: four | Missing: `test/formatsviz.py`, `test/sources.py`, `tools/lint_ascii.py`, `tools/ui_style.py --check`, `test/a11y.py`, `test/offline.py`, `ITEMS` in `test/navviz.py` | Section 7 of the plan |
| 13 | A web lab carries the teaching | The terminal reader has no `fmtanat`. It shows only the text around the lab | The text must teach on its own |
| 14 | Poster diff: add "any worthwhile missing posters" | `data/posters/list.txt` takes only posters that carry a CC BY notice | List candidates with their notice; Gotti picks |

## Small points

- The bundle table adds up to 6,348 files, not 6,353, and 383 + 86 + 32 pages is 501, not 506. No decision depends on it.
- The links start with `file:///home/antigravity/` and open only on that machine. Use paths from the root of the repo.
- `AGENTS.md`, which Antigravity reads first, still names the finished `docs/expand/PLAN.md` as the current plan.
- `tools/bundle/inflate.min.js` is already fflate 0.8.3 (MIT). `NOTICE.md` does not list it. This is an old gap; fix it in Phase 0.
