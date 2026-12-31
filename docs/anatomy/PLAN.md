# CODEX_LMS: file anatomy, a quick reference inside the chapters

> **For agents:** read `CLAUDE.md` first. Do one phase at a time. Stop at every gate and wait for Gotti.
> Nothing merges into `main` without his explicit approval. Tick the boxes as you go.
>
> **Status:** Phase 3, Wave D complete (`sound#sound-files` 9, `images#picture-files` 25, `video#video-files` 7, `codes#codec-files` 6, `file-reference` 88 across 8 shelves including `fonts` and `disks` + `#file-reference/find` index; 135 formats placed: 96 vendored + 39 own, 0 remaining in `later`; [wave-a.md](reviews/wave-a.md) `PASS`, [wave-b.md](reviews/wave-b.md) `PASS`, [wave-c.md](reviews/wave-c.md) `PASS`, [wave-d.md](reviews/wave-d.md) `PASS`). Gemini leads `expand/anatomy` and `anatomy/research-d` (taking over from Antigravity). `docs/formats/PLAN.md` is finished and released in v4.1.9. Gate 3, Gate 4 Wave A, Gate 4 Wave B and Gate 4 Wave C (with corrections) approved by Gotti (30 December 2026); Gate 4 Wave D approved by Gotti (30 December 2026); Phase 4 release preparation complete ([release.md](reviews/release.md)); stopped at Gate 5 awaiting approval to merge into `main`.

**Goal:** put the file-anatomy pages of Gotti's reading folder into *Data Representation and Algorithms* as a quick reference: each format with an interactive map of its bytes, a reading tour, samples, specification, questions and answers, its article, patterns and web references. Everything but the web pages behind the links works offline.
**How:** one widget (the *shelf*) at the end of `sound`, `images`, `video` and `codes`, and one new chapter, `file-reference`, for the formats that fit none of them.
**Based on:** `main` at `4e678e7` (v4.1.9, merged via `origin/expand/formats-done` at `8f08eaf`; originally `223c728`). **Branch:** `expand/anatomy`.
**Read with it:** [SHEET.md](SHEET.md) (the widget), [coverage.csv](coverage.csv) (all 384 topics), [briefs/](briefs) (one per chapter), [packages/anatomy](../../packages/anatomy/README.md) (the staged source).

## Contents

1. [Gotti's decisions](#1-gottis-decisions)
2. [The other plan for the same material](#2-the-other-plan-for-the-same-material)
3. [Where everything goes](#3-where-everything-goes)
4. [What is staged](#4-what-is-staged)
5. [Licences](#5-licences)
6. [Shared files that change](#6-shared-files-that-change)
7. [Phases and gates](#7-phases-and-gates)
8. [Checklist for every shelf](#8-checklist-for-every-shelf)
9. [How to run it](#9-how-to-run-it)

## 1. Gotti's decisions

Answered 29 December 2026.

| # | Question | Decision |
| --- | --- | --- |
| 1 | New chapters or existing ones? | Additions are fine. He asked whether they go into existing sections: so the shelves stand in the existing chapters, and only what fits none gets one new chapter |
| 2 | Which version of the source? | The best one: 96 formats |
| 3 | ImHex files offline? | Yes, unless there is a problem. Patterns: copied. Their test files: a problem, see section 5 |
| 4 | Game data and special pictures? | Yes, all |
| 5 | How much text? | Little. It is a **quick reference** to the categories, not a set of lessons |
| 6 | Sheets of our own for 40 more formats? | Yes |
| – | Categories | Images, video, **codecs** (not "codes"), sound, file formats |
| 7 | Drop J6 of the other plan? | **No. J6 is finished as planned there**, by Antigravity (he first said yes, then decided otherwise the same day) |
| 8 | Who builds? | Codex starts. Antigravity may join later, see section 9 |
| 9 | Show readers the parser source and its tests? | Left to the plan: no. They stay in `packages/anatomy/vendor/`; a reference needs the format, not our code |
| 10 | How many stops? | Left to the plan: a gate for each wave, because a small review finds more. The next wave may start while he reads |
| 11 | The five briefs that Codex wrote for the media plan (`68860c2` to `9f5c7e9`)? | Not used. They were never pushed, and all nine topics are finished in `main` |
| – | The chapter "Codes: Shorter, Safer, Repairable" | Keeps its title and ID. "Codes" in his first message was a slip for "codecs", the category |

## 2. The other plan for the same material

`docs/formats/PLAN.md` (formerly on `expand/media` and `expand/formats`) is now finished and released in v4.1.9. It teaches; this one looks things up. Its jobs J1, J2, J3 and J5 add lessons to `formats` and `db-engine` and do not collide. Four of its decisions did, and **Gotti settled them on 29 December 2026**:

| `docs/formats` | Here | Settled |
| --- | --- | --- |
| J6: an explorer of up to 24 formats in `posters` | shelves with 96 | **both are built.** J6 keeps its place, its lab `fmtanat`, its samples and its gates. FLAC, Ogg, AAC and the others then stand in both places on purpose, and link to each other |
| Decision 1: only the lab `fmtanat` | the shelf is a second viewer | `fmtanat` stays the lab inside lessons; the shelf serves only reference sections. Same colours, same byte grid |
| Decision 3: games and 3D models last or never | all | decision 4 above |
| Decisions 5 and 6, rule 5: 500 KB, no patterns, no samples of others | about 2.8 MB, patterns and samples included | decisions 2 and 3 above |

**Names:** J6 owns `packages/fileanatomy/` and `src/packs/anatomy.js.gz`. This plan owns `packages/anatomy/` and `src/packs/sheets*.gz`. Neither writes the other's files. Together they need about 3.4 MB of the 4.7 MB that `pub.html` has left.

**The branches stay apart.** Neither is merged into the other, so that each can be released without waiting. The settlements above are for this branch only: `docs/formats` keeps its own rules for J1 to J6, its budget of 500 KB included. The one that is released second first takes in the new `main`, then rebuilds `dist/` and the counts.

## 3. Where everything goes

```
Data Representation and Algorithms
├─ Data structures and algorithms
│  ├─ structures
│  └─ algorithms
└─ Representing data
   ├─ formats                         (unchanged here; J1 to J3 of the other plan)
   ├─ file-reference        NEW       find · archives · documents · data · programs · fonts · disks · models · games
   ├─ codes                 + section codec-files
   ├─ sound                 + section sound-files
   ├─ images                + section picture-files
   └─ video                 + section video-files
```

| Section | Staged | To write | Minutes today → about |
| --- | ---: | ---: | --- |
| `sound#sound-files` | 8 | 1 | 120 → 125 |
| `images#picture-files` | 23 | 2 | 135 → 140 |
| `video#video-files` | 7 | 0 | 115 → 120 |
| `codes#codec-files` | 3 | 3 | 120 → 125 |
| `file-reference` (new) | 55 | 34 | 50 |
| **Together** | **96** | **40** | |

- `file-reference`: part `algo`, `file='0321-file-reference.gm'`, `after='formats'`, in the group "Representing data", needs `formats`. No exercises; one checkpoint. If it falls under the floor of 45 minutes, add it to `OUTSIDE` in `tools/restructure.py` rather than padding it.
- Each new section stands before `glossary-and-next-steps`: an `H2`, one paragraph, one small table that compares the formats, the shelf.
- **No empty stubs:** `fonts` and `disks` get their headings only in Phase 3, when their sheets exist.
- Every section that teaches a format stays its home. The brief lists them; the sheet links there.

## 4. What is staged

| Staged | Where | State |
| --- | --- | --- |
| 96 parsers, 429 samples, texts, 41 articles, upstream tests | `packages/anatomy/vendor/` | unchanged copy, each file with its SHA-256 |
| 312 ImHex patterns, their helper files and includes | `packages/anatomy/imhex/`, by topic in `imhex.json` | unchanged copy, equal to the folder's |
| Catalogue with 672 questions and 374 distinct web references | `packages/anatomy/formats.json` | generated in English from 395 imported links |
| The shelves | `packages/anatomy/placement.json` | 6 tests pass |
| Bundler | `packages/anatomy/build.mjs` | everything: 653 + 844 + 568 KB packed, 2.8 MB in the page. `pub.html` would grow from 12.0 to about 14.9 MB; the build stops at 16.8 MB |
| `SHELF()` and the list of placed formats | `chapters/anatomy.py`, `tools/anatomy_formats.py` | tried with no shelf placed |
| Test that opens every sample | `packages/anatomy/test/parsers.mjs` | 96 cases covering 429 samples pass and run in `npm test` |
| Briefs, coverage, agent files | `docs/anatomy/`, `.claude/agents/anatomy-*.md` | ready |

The book and `dist/` are unchanged.

## 5. Licences

| Source | Licence | What happens |
| --- | --- | --- |
| File Anatomy (CycleChain) | Apache-2.0 | used, with licence and NOTICE |
| ImHex patterns | GPL-2.0 unless a file names another | copied as text, unchanged, in a folder and a pack of their own with the full licence. No code of the book uses them. `NOTICE.md` says that the MIT licence does not cover them |
| **ImHex test files** (43 MB) | not stated file by file | **not copied.** Many come from games and programs (saves, maps, executables), and they are larger than the whole book may be. Every sheet has its own samples |
| corkami/pics | CC BY 4.0 | in the poster gallery already |
| the rest of corkami/pocs and formats, mixed research | none found in the folder | not copied |
| YARA rules | GPL-2.0 | not copied: rules that detect malware, not file formats |

Whoever wants a release without GPL files deletes `src/packs/sheets-imhex.json.gz`; the sheet must work without it.

## 6. Shared files that change

Only the lead changes these.

| File | Change |
| --- | --- |
| `tools/restructure.py`, line 81 | the `git archive` of an old commit must also take `packages/anatomy`, **but only if that commit has it**. Do this before the first shelf |
| `chapters/more.py` | re-export `SHELF` beside `LAB` |
| `data/placements.json` | `move`, `sections` and `art` for `file-reference` |
| `docs/restructure/BLUEPRINT.md`, `apple/Tests/CodexCoreTests/CodexCoreTests.swift` (208 → 209), `test/navviz.py` (`ITEMS`) | counts |
| `.github/workflows/ci.yml` | `npm run anatomy` with `git diff --exit-code` beside the Apex step, `anatomy_formats.py --check`, a job for `test/anatomyviz.py` |
| `data/rfcs.json` | only for an RFC that the text of a chapter names |

## 7. Phases and gates

```
 P0 setup ─⛔1─▶ P1 widget + sound ─⛔2─▶ P2 other shelves ─⛔3─▶ P3 forty own sheets ─⛔4─▶ P4 release ─⛔⛔
```

### Phase 0: setup (lead only)

- [x] `npm ci`, `tools/chapters.py`, `tools/build.py` and `tools/anatomy_formats.py --check`. The build reproduced `dist/index.html` and `dist/toc.json` byte for byte with Python 3.12.14 and zlib 1.3.2. The shelf check found zero placed formats, as expected for setup. An earlier run with zlib-ng saw differences in `"z":"…"` strings and 16 "is gone" lines from `restructure.py check --phase 4` on an untouched `main`. Compare any repeat with CI.
- [x] `npm run test:parsers -w @codex/anatomy`. All 96 cases passed, covering 429 samples. The text assertion now accepts the count of undefined Mach-O symbols and the DICOM undefined-length marker. The parser suite runs as part of `npm test`. Correct test expectations when a sample is legitimately recognised as a neighbouring format or displays "NaN" on purpose. Keep `vendor/` untouched.
- [x] `npm test` with the parser suite included. All 2,640 tests passed locally with Node 24.22.3. The vendor and ImHex integrity checks passed.
- **⛔ Gate 1:** the results.

### Phase 1: the widget and the pilot

- [x] Write `test/anatomyviz.py` from `SHEET.md`, see it fail, then build `src/ws-anatomy.js` and `src/anatomy.add.css`. The initial Chromium run found zero shelves. The pilot run passed at desktop and phone widths, including the PNG and ZIP cases with a test-only parser pack.
- [x] Add `sound#sound-files`. The [independent review](reviews/sound.md) compared the pilot with the brief, `SHEET.md` and the staged AAC article and sample. It recorded six findings. The pilot now prepares reading and pattern text for print, syncs the tour with selection and exercises the corrected WAV fixture and the PNG and ZIP cases. The book's catalogue corrects the WAV and MP3 generalisations. The original reading-folder page and external specifications were unavailable to the reviewer.
- [x] Apply the Gate 2 feedback: add the remaining views, strengthen colours, select the first field on open and fit the selected region. Group the focused reading, tidy the reference titles and destinations, and correct the AAC specification note. The [second independent review](reviews/sound-gate-2.md) covers the six prior findings and the revised checklist.
- [x] **⛔ Gate 2:** Approved by Gotti (29 December 2026), with six viewer fixes applied before Phase 2.

### Phase 2: the other shelves

- [x] In parallel: `images`, `video`, `codes`. Then `file-reference` with its index.
- [x] The lead alone runs `npm run anatomy` and commits packs, `used.json` and `dist/`.
- [x] **⛔ Gate 3:** Approved by Gotti (30 December 2026), with Gate 3 corrections and [gate-3-fixes.md](reviews/gate-3-fixes.md) `PASS`.

### Phase 3: forty sheets of our own

| Wave | Formats |
| --- | --- |
| A | MIDI, QOI, JPEG 2000, BZIP2, LZ4, Zstandard, CAB, CPIO, ZIM |
| B | RTF, EPS, TrueType, OpenType, WOFF, WOFF2, PYC, DEX, RPM, Intel HEX, UF2 |
| C | PCAPNG, ASN.1, Protocol Buffers, BSON, MessagePack, Bencode, binary property list, Pickle, OpenSSH key |
| D | MBR, FAT32, exFAT, ext4, NTFS, APFS, VHD, EVTX, LNK, .DS_Store, thumbcache |

- [x] Method: "Sheets of our own" in `SHEET.md`. Facts from the public specification, never from an ImHex pattern. Where a format has no public specification (.DS_Store, thumbcache, parts of NTFS), the sheet says so and names the research it follows. (Wave A uses Codex's reviewed research in `docs/anatomy/research/`, merged from `origin/anatomy/research-a` at `05a6879`.)
- [x] Try one of wave A first. If its sample cannot be made small and honest, the format gets text and its ImHex pattern, without a map. (`qoi` built and verified first, followed by `midi`, `jp2`, `bz2`, `lz4`, `zstd`, `cab`, `cpio`, `zim`.)
- [x] When a wave is ready, its keys move from `later` to `groups` in `placement.json`, and `build.mjs`, `SHELF()` and the tests learn the folder `own/`. (Done for Wave A: 96 → 105 formats; [wave-a.md](reviews/wave-a.md) `PASS`.)
- **⛔ Gate 4:** one per wave. Research for the next wave may go on meanwhile; nothing of a later wave is merged before the earlier one is approved. (Wave A, Wave B, Wave C and Wave D approved; **PCAPNG** gets no own sheet because the vendored `pcap` sheet `"PCAP / pcapng"` already maps pcapng blocks and includes `presets/blocks.pcapng`, so our own sheets total **39** instead of 40.)

### Phase 4: release

- [x] Take in the new `main`, `docs/formats` included if it was released first (`origin/main` `4e678e72` confirmed already contained in `expand/anatomy`).
- [x] Links between the poster gallery, J6's explorer and the sheets; at most one sentence in each home.
- [x] `fresh-reader` on the five chapters and `File Reference`, counts, wiki, `tools/sync_docs.py`, local CI (`docs/anatomy/reviews/release.md`).
- **⛔ Gate 5:** pull request into `main`. Merging publishes a prerelease, so wait for a second clear yes.

## 8. Checklist for every shelf

- [ ] It stands once, through `SHELF()`, in the section that `placement.json` names.
- [ ] The text around it is short, and complete without the shelf: the terminal reader shows only the text.
- [ ] Three facts per format are recomputed from its sample and checked against the specification. A mistake upstream goes into the report, and its correction into a list in `packages/anatomy/`, never into `vendor/`.
- [ ] Words of the sheets that the reader sees are read once as prose.
- [ ] Samples of programs say "read it, do not run it". A new `warn` box waits for Gotti.
- [ ] `test/links.py`, `test/anatomyviz.py`, `test/a11y.py`, `test/offline.py`, `npm test`, `tools/consistency.py`, `tools/ui_style.py --check`.

## 9. How to run it

**Codex starts as the lead.** Everything it needs is on the branch; neither the Mac nor the reading folder is used.

Setup script for the Codex environment, which runs with internet access before the agent starts:

```bash
npm ci
python3.12 -m pip install playwright==1.63.0 cryptography
python3.12 -m playwright install --with-deps chromium webkit
```

The agent itself has no internet access unless the environment allows it. Phases 0, 1, 2 and 4 do not need it. **Phase 3 does**, for the specifications: turn it on for that phase, or let another agent do the research and commit it to `docs/anatomy/research/`.

Start with:

```text
You are the lead. Work on the existing branch expand/anatomy and commit there.
Read AGENTS.md, CLAUDE.md, docs/anatomy/PLAN.md, docs/anatomy/SHEET.md and packages/anatomy/README.md.
Everything is staged. Do Phase 0, report the results and stop at Gate 1.
Never write to expand/formats or expand/media, and never merge into main without my yes.
```

**Handing over, to Antigravity or anybody else:**

- One lead at a time. The lead alone writes to `expand/anatomy` and to the files in section 6.
- A second tool takes a whole job on a branch of its own: a wave of Phase 3 (`anatomy/wave-c`), or the check of something the lead built. A check by a different tool is the best form of rule 4 in `CLAUDE.md`.
- Before a session ends, it commits, pushes, ticks its boxes and rewrites the line **Status** at the top. What is not pushed does not exist for the next one.
