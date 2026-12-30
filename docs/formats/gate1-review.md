FIX

# Review of Gate 1: `reading material.zip`

Checked 29 December 2026 against `main` at `223c728`. The artefact's scope and exclusions are sound. Its integration design is not
ready to build. [PLAN.md](PLAN.md) replaces its section 5.

The archive itself was read on the same day, unpacked on Gotti's Mac. Nothing in it was run or changed.

## What the archive shows

- **The articles are careful work.** All 32 were listed; 12 were read in full, the others by their headings. They print 395 lines of hex, and
  394 stand at the same offset in one of the archive's own sample files. The last comes from a file that the article joins from two samples.
- **They still cannot be copied.** They speak about "this site", its tabs and its links, and every offset belongs to a sample that the book
  will not ship. With our own samples, every number has to be read again.
- **The parsers can be used without the interface.** Each is a function from bytes to a list of fields with offset, length, kind, name, value
  and description. A search found no page or network access in the ones the plan uses; one
  game parser (`heapspak.ts`) depends on the site's own code. This was read in the source, not yet built.
- **The licences are clean.** All 86 `.ksy` and 86 `.hexpat` files of File Anatomy say Apache-2.0. The folder has a `LICENSE` and a `NOTICE`
  (CycleChain, 2026). One helper, `pe-traits.ts`, also credits `pefile` (Ero Carrera, MIT).
- **The folders are mixed.** GPL patterns and Corkami files lie beside the File Anatomy files of the same format, for example in
  `Audio/FLAC/Patterns/ImHex`. Only folders named `File Anatomy` are a source.
- **Flagged files are unpacked.** All 36 files of `Safety-Labels.csv` lie in the folder. Five have lost the warning in their name, for example
  `[AV TEST] eicar14.rar`, which is there as `eicar14.rar`. (Corrected after Phase 0: an earlier version said that these five were not found.)

**Not checked:** the claims in the articles' prose, the 526 web links, whether each poster carries a CC BY notice, and the parsers in a build.

## What holds

- Keeping the archive out of the repo, and leaving out the ImHex patterns, the YARA rules, the raw Corkami programs and the 36 flagged files.
- File Anatomy as the only source worth working from. Its 86 formats add up by category (5+22+8+5+10+4+1+4+3+6+18).
- The poster count (126), the size of `apex.js.gz` (932 KB), and the statement that the Corkami material is already in the book.

## To fix

| # | The artefact says | What the book shows | Change |
| --- | --- | --- | --- |
| 1 | A new "86-format Byte Explorer" with its own interface | The book has that lab: `fmtanat` (`src/ws-9-fmt-a.js`, `-c.js`) shows 22 kinds of file byte by byte. At least 17 of the 86 are among them. A second viewer breaks rule 5 and brings a second look | One viewer. New formats become parsers for `fmtanat` |
| 2 | Weave "non-duplicate explanations" from 32 articles into chapters | It names only 16 of the 32. Over all 32, 9 are taught, 6 partly and 17 not at all. Of those 17, the plan leaves out 10: games, 3D models and rare old formats | Section 4 of the plan has a row for each. Skip what is taught |
| 3 | `sound`, `images` and `video` are "planned" | All three are written, approved and in `main` since pull request 121, merged 29 December 2026 | Treat them as finished chapters. Change them only through a brief |
| 4 | Branch: new, or align with `expand/media`? | `expand/media` is merged | New branch `expand/formats`; the plan says where it starts |
| 5 | One reviewer at the end | The book works in the order brief, independent check, Gotti's approval, build, comparison with the brief | Use the three roles in `.claude/agents/` |
| 6 | "Rule 6: British prose" is the only step for style | Nothing says how a web page, article, diagram, sample or link becomes book material. That is what Gotti asked for | Section 3 of the plan |
| 7 | 373 presets go into the pack, minus 3 | The notes and articles I read call them made for the site, but no file states origin and licence for each sample. `NOTICE.md` promises that samples not listed there were made for the book | Make our own samples. `test/sources.py` accepts only `data/samples/` and `data/corkami/` |
| 8 | 87 `.ksy` and `.hexpat` files are "authored under Apache-2.0" | **Correct, apart from the count of 86.** Every header says so. The GPL patterns are a separate collection | Nothing to fix. The book still has no use for them |
| 9 | "Excluding the 3 flagged archive presets" | They are `encrypted.7z`, `encrypted.zip` and `damaged.xz`, all harmless by design. The artefact does not name them | It stops mattering if no preset ships |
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
