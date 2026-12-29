# CODEX_LMS: file anatomy

> **For agents:** read `CLAUDE.md` first. Do one phase at a time. Stop at every gate and wait for Gotti.
> Nothing merges into `main` without his explicit approval. Tick the boxes as you go.

**Goal:** bring the file-anatomy pages of Gotti's reading folder into *Data Representation and Algorithms*: 96 formats, each with an interactive map of its bytes, a reading tour, sample files, specification, questions and answers, patterns and web references.
**How:** one widget (the *sheet*) fed by two compressed packs, in ten new chapters that teach around it.
**Based on:** `main` at `223c728` (29 December 2026, 208 chapters). **Branch:** `expand/anatomy`.
**Read with it:** [SHEET.md](SHEET.md) (the widget), [coverage.csv](coverage.csv) (every topic of the folder), [briefs/](briefs) (one per chapter), [packages/anatomy](../../packages/anatomy/README.md) (the staged source).

## Contents

1. [What is staged](#1-what-is-staged)
2. [Findings](#2-findings)
3. [Decisions](#3-decisions)
4. [Where everything goes](#4-where-everything-goes)
5. [Shared files that change](#5-shared-files-that-change)
6. [Phases and gates](#6-phases-and-gates)
7. [Checklist for every chapter](#7-checklist-for-every-chapter)
8. [How to run it](#8-how-to-run-it)

## 1. What is staged

| Staged | Where | State |
| --- | --- | --- |
| Parsers, samples, texts, patterns, articles, upstream tests (1,165 files, 9 MB) | `packages/anatomy/vendor/` | unchanged copy, SHA-256 of each file in `MANIFEST.json` |
| Catalogue: 96 formats, 429 samples, 672 questions, 395 web links | `packages/anatomy/formats.json` | generated in English; 4 tests pass |
| Bundler for the two packs | `packages/anatomy/build.mjs` | builds all 96: 653 KB + 705 KB packed |
| `SHEET()` for chapters, and the list of placed sheets | `chapters/anatomy.py`, `tools/anatomy_formats.py` | run with no sheet placed |
| Test that opens all samples | `packages/anatomy/test/parsers.mjs` | **NOT RUN**, see Phase 0 |
| Ten briefs | `docs/anatomy/briefs/` | formats, homes, posters and samples are filled in; the prose is a first proposal |
| Agent files | `.claude/agents/anatomy-*.md` | ready |

`dist/` and the book are unchanged. No sheet is placed, so no pack is built into the page yet.

## 2. Findings

- **The folder is seven open projects, sorted by topic.** The interactive pages come from one of them, File Anatomy. The folder's copy equals its commit `19c07e8` in all 1,259 files.
- **A newer version has ten more formats** (`a501cd2`, 29 December 2026): FLV, SWF, STL, PSD, GGUF, safetensors, Parquet, PCAP, LZMA and COFF. Nine of them are topics in the folder without an interactive page.
- **Licences decide what may be copied.** The book is MIT.

| Source | Licence | What happens |
| --- | --- | --- |
| File Anatomy | Apache-2.0 | used, with its licence and NOTICE |
| corkami/pics | CC BY 4.0 | 126 posters are in the book already |
| corkami/mitra; `mini/` of corkami/pocs | MIT | may be used |
| ImHex-Patterns | GPL-2.0 | not copied, linked |
| the rest of corkami/pocs, formats, and the mixed research | none found in the folder | not copied |
| YARA rules | GPL-2.0 | not copied: detection rules, not formats |

  For AAC that means: 11 of the 13 listed source files come from File Anatomy and are on the branch. `adts.hexpat` and its 3 MB test file come from ImHex-Patterns and are linked.
- **Coverage of the 384 topics:** 96 sheet, 4 covered by a sheet, 19 taught already, 36 in the poster gallery, 163 linked, 40 for later, 26 skipped.
- **Ten new chapters, not longer old ones.** `formats` stands at 145 minutes and `images` at 135; the ceiling is 200 and a sheet counts 5.
- **Size:** the packs add about 1.8 MB to the page. `pub.html` is 12.0 MB and may be 16.8 MB.

## 3. Decisions

Defaults that hold unless Gotti says otherwise. He answers by number at Gate 1.

| # | Question | Default |
| --- | --- | --- |
| 1 | Ten new chapters in a new sidebar group "File anatomy", after `video`? | yes; the teaching chapters stay as they are |
| 2 | Use the newer version with 96 formats instead of the folder's 86? | yes |
| 3 | Leave the ImHex patterns and their test files out and link to them? | yes, because of the GPL |
| 4 | Include all 18 game formats and the 12 special picture formats? | yes |
| 5 | Shorter chapters allowed (the repo's floor of 45 minutes, not 90)? | yes; `model-files` is about 75 |
| 6 | Short sheets of our own for the 40 topics marked `later` (MIDI, fonts, BZIP2, NTFS …)? | not now: Phase 5 |

## 4. Where everything goes

```
Data Representation and Algorithms
   Data structures and algorithms   structures · algorithms
   Representing data                formats · codes · sound · images · video
   File anatomy  [new group]        file-anatomy
                                    sound-files · picture-files · picture-files-special · video-files
                                    archive-files · document-files · program-files
                                    model-files · game-files
```

| Chapter | `file=` | `after=` | Sheets | Minutes (estimate) |
| --- | --- | --- | ---: | ---: |
| `file-anatomy` | `0340-file-anatomy.gm` | `video` | index | 75 |
| `sound-files` | `0341-sound-files.gm` | `file-anatomy` | 8 | 90 |
| `picture-files` | `0342-picture-files.gm` | `sound-files` | 11 | 110 |
| `picture-files-special` | `0343-picture-files-special.gm` | `picture-files` | 12 | 110 |
| `video-files` | `0344-video-files.gm` | `picture-files-special` | 7 | 80 |
| `archive-files` | `0345-archive-files.gm` | `video-files` | 9 | 100 |
| `document-files` | `0346-document-files.gm` | `archive-files` | 13 | 125 |
| `program-files` | `0347-program-files.gm` | `document-files` | 11 | 110 |
| `model-files` | `0348-model-files.gm` | `program-files` | 7 | 75 |
| `game-files` | `0349-game-files.gm` | `model-files` | 18 | 140 |

`after=` names a chapter that must exist when the build runs. A builder whose predecessor is not merged yet uses the last merged one; the lead sets the final value.

**One concept, one home:** `formats`, `codes`, `sound`, `images`, `video` and `sec-files` stay the homes of the ideas. The new chapters explain only how bytes are laid out. The column "Already in the book" in each brief says where to link.

## 5. Shared files that change

Only the lead changes these.

| File | Change | When |
| --- | --- | --- |
| `tools/restructure.py`, line 81 | the `git archive` of an old commit must also take `packages/anatomy`, **but only if that commit has it** | before the first chapter; otherwise `restructure.py` cannot load any newer snapshot |
| `chapters/more.py` | re-export `SHEET` beside `LAB` | Phase 2 |
| `data/placements.json` | `move`, the group "File anatomy" in `sections`, a caption in `art` | each chapter |
| `data/rfcs.json` | RFC 1421, 1950, 1951, 1952, 3533, 5334, 5915, 5958, 6713, 7468, 7845, 8017, 8018, 8410, 8794, 9649: the sheets name them and the file lacks them. Add the ones the chapter text names | before that builder starts |
| `test/uipolish.py`, `test_rfcs` | the chapter count, if a new chapter names an RFC | each such chapter |
| `docs/restructure/BLUEPRINT.md`, `test/navviz.py` (`ITEMS`), `apple/Tests/CodexCoreTests/CodexCoreTests.swift` (208, plus one per chapter) | counts | each merge |
| `.github/workflows/ci.yml` | `npm run anatomy` with `git diff --exit-code` beside the Apex step; `anatomy_formats.py --check`; a job for `test/anatomyviz.py`; the chapter suites | Phase 2, then each chapter |
| `data/part_openers.json` (`algo`), `README.md`, `docs/wiki/` | what the part now holds | Phase 4 |

## 6. Phases and gates

```
 P0 setup ─▶ ⛔ Gate 1 ─▶ P1 sheet ─▶ P2 pilot ─⛔─ P3 waves A·B·C ─⛔─ P4 release ─⛔⛔   (P5 optional)
```

### Phase 0: setup (lead only)

- [ ] `npm ci`, then the build from `CLAUDE.md`. `git diff -- dist` must be empty in CI. **A difference inside a `"z":"…"` string is your Python's zlib, not the book:** it was seen here with zlib-ng 1.3.1, together with 16 "is gone" lines from `restructure.py check --phase 4` on an untouched `main`. Compare with CI before you believe either.
- [ ] `npm test`. Expected for this package: 1,165 files unchanged, 4 tests pass.
- [ ] `npm run test:parsers -w @codex/anatomy`. Expected: 96 pass. This runs third-party code for the first time. If your session asks for permission, show Gotti this line and wait. A failure is a finding: report the format, do not edit `vendor/`.
- [ ] After it passes, add it to `test` in `packages/anatomy/package.json`.
- [ ] Look for open pull requests that touch the files in section 5.
- **⛔ Gate 1:** report the results and ask the six questions of section 3.

### Phase 1: the sheet (one builder)

Owns `src/ws-anatomy.js`, `src/anatomy.add.css`, `test/anatomyviz.py`.

- [ ] Write `test/anatomyviz.py` from "Tests that must exist" in `SHEET.md`. See it fail.
- [ ] Build the sheet against a page with the AAC sheet only, then `anatomyindex`.
- [ ] `python3.12 tools/ui_style.py --check` passes without `--update`.
- [ ] Screenshots: light, dark, phone, one flags field with its bits, one damaged file.
- **Accept:** the tests pass; every part of the AAC page named in `SHEET.md` is there. No gate: it is shown with the pilot.

### Phase 2: the pilot

- [ ] `anatomy-researcher` completes `briefs/file-anatomy.md` and `briefs/sound-files.md`; `anatomy-checker` reviews them.
- [ ] `anatomy-builder` builds `file-anatomy`, then `sound-files`. `npm run anatomy` writes the packs.
- [ ] A different agent compares both with their briefs. The lead makes the changes of section 5 and rebuilds `dist/`.
- **Accept:** `test/links.py`, `test/blocks.py` for both, `test/anatomyviz.py`, `npm test`, `tools/consistency.py`; the size of `pub.html` is reported.
- **⛔ Gate 2:** Gotti reads both chapters and tries the AAC sheet. His corrections go into `anatomy-builder.md` before anybody else builds.

### Phase 3: waves

Research for a wave may start while the wave before it is built. Three builders at most, each in its own worktree with its own `CODEX_PORT`.

| Wave | Builders in parallel | Sheets |
| --- | --- | ---: |
| A | `picture-files` · `picture-files-special` · `video-files` | 30 |
| B | `archive-files` · `document-files` · `program-files` | 33 |
| C | `model-files` · `game-files` | 25 |

- [ ] **Brief approval, once per chapter:** one screen with minutes, sections, exercises and open questions. The builder starts after his yes.
- [ ] The lead merges one branch at a time in the order of section 4, runs `npm run anatomy`, and commits packs and `dist/`. **Builders do not commit packs or `used.json`:** two branches would always collide there.
- **⛔ Gates A, B, C:** pull request, CI result, screenshots, size of the page.

### Phase 4: integrate and release

- [ ] Forward links from the homes: at most one sentence each in `formats`, `codes`, `sound`, `images`, `video`, `sec-files`, `xml`, `db-engine`, `crypto-pki`, `ai-inference`, `itp-binary`.
- [ ] The poster gallery and the sheets link to each other through the column "Posters".
- [ ] `fresh-reader` reads each new chapter; fix what it trips on.
- [ ] Counts, part opener, wiki, `python3.12 tools/sync_docs.py`, full CI.
- **⛔ Gate 4:** final pull request into `main`. Merging publishes a prerelease, so wait for a second clear yes.

### Phase 5: short sheets (only if Gotti asks)

The 40 topics marked `later` in `coverage.csv`: text from the public specification, a sample made by a program in `tools/`, no copied pattern. A chapter about disks (MBR, FAT32, exFAT, ext4, NTFS, APFS) would be the largest gain.

## 7. Checklist for every chapter

- [ ] Every sheet of the brief is placed once, through `SHEET()`, under an `H3` whose ID is the format key.
- [ ] The paragraph before a sheet says what to look for. It does not repeat the sheet.
- [ ] Three facts per format are recomputed from the sample's bytes, and each claim in the text is checked against the specification, not against File Anatomy. A mistake found upstream is corrected in the text and noted in the report.
- [ ] Every exercise rejects at least three wrong solutions. Its answer is not on the sheet.
- [ ] Words adapted from an article in `vendor/content/blog` are credited in the closing section.
- [ ] No new sample file without its program, and no file of a real game, patient, person or company.
- [ ] A new `warn` box waits for Gotti.
- [ ] Minutes by the formula lie between 45 and 200.
- [ ] Light, dark and phone screenshots.

## 8. How to run it

**Tool:** Claude Code, a cloud session on this repository, branch `expand/anatomy`. It does not need the Mac or the reading folder: everything used is on the branch.
**Lead:** Opus, high effort. The agent files set the others.
**Network:** as in the last round: package managers, plus `cdn.playwright.dev` and `playwright.download.prss.microsoft.com`. Researchers need web access for the specifications.
**Length:** the media round with nine chapters ran from 27 to 29 December 2026. This one has ten chapters and one new widget.

Paste:

```text
You are the lead. Work on the existing branch expand/anatomy and commit there.
Read CLAUDE.md, docs/anatomy/PLAN.md, docs/anatomy/SHEET.md and packages/anatomy/README.md.
The source, the catalogue, the briefs and the agent files are staged. Do Phase 0,
report the results, ask me the six questions of section 3, and stop at Gate 1.
Never merge into main without my yes.
```
