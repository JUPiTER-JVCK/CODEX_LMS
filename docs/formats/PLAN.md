# CODEX_LMS: file formats from `reading material.zip`

> **For agents:** read `CLAUDE.md` first, then this file. Do one phase at a time. Stop at every gate and wait for Gotti.
> Nothing merges into `main` without his explicit approval. **Status: Gate 1 approved and Phase 0 checked on 29 December 2026.
> Gotti approved the brief for J1 at Gate 2 the same day, and J1 is built. Next: the five findings in [research/J1.build-review.md](research/J1.build-review.md), then Gate 3.**

**Goal:** add what the archive teaches and the book does not, rewritten so that a reader cannot tell it came from elsewhere.
**Based on:** `main` at `223c728` (29 December 2026) and the Gate 1 artefact, reviewed in [gate1-review.md](gate1-review.md).

**In one paragraph.** The archive is a source, not a delivery. Nothing is copied from it into the book as it is. Its articles become
new or longer sections in chapters that exist. Its viewer becomes more formats in the lab the book already has. Its samples are made
again by our own script. Each piece passes through a brief, an independent check and Gotti before it is built.

## 1. Decisions

Gotti accepted all six as recommended on 29 December 2026. After Phase 0 he decided a seventh on the same day.

| # | Question | Decision |
| --- | --- | --- |
| 1 | One viewer or two? | **One.** Extend the lab `fmtanat`. Do not ship File Anatomy's own interface |
| 2 | Where do formats go that no chapter teaches? | A new section, `explorer`, in the chapter `posters`. It is already the reference place for formats, so no new chapter is needed |
| 3 | How many formats? | The ones in section 4 first. Then the explorer in groups of at most 12, each with its own gate. Game data and 3D models last, or never |
| 4 | Missing Corkami posters? | Yes, but only those with a CC BY notice, and you pick from the list |
| 5 | Branch? | `expand/formats` from `main`. Until pull request 122 is merged, start it from `expand/media`, which is `main` plus these two documents |
| 6 | The exclusions of the artefact? | Confirm all. Also ship no `.ksy`, no `.hexpat` and no preset file |
| 7 | Do J4 and J5 repeat the book? | **J4 is dropped**, because `itp-cert#der` already teaches it. **J5 is smaller:** one page of rows, without the file header |

## 2. Rules for this round

1. The rules in `CLAUDE.md`, `docs/restructure/STYLE.md` and `docs/ui/STYLE.md` apply unchanged.
2. **The archive stays outside the repo.** No file in it is executed. The 36 files in `Safety-Labels.csv` are not opened, not even in a
   preview: all of them are already unpacked, five without the warning in their name.
3. **GPL material is not a source.** Do not translate, port or paraphrase an ImHex pattern. Write a parser from the specification, or from
   a File Anatomy source file. The folders are mixed: **only folders named `File Anatomy` are a source**, never `ImHex` or `Corkami` beside them.
4. **An article is a claim, not a fact.** Every number, offset and field name is confirmed at the specification or by reading a real file.
   What cannot be confirmed is left out.
5. **Budget:** `pub.html` grows by at most 500,000 bytes in the whole round (today 12,008,577; the build stops at 16,777,216).
6. **Existing chapters stay at or under 200 minutes** by the formula. A lab counts 5, a Python exercise 12.
7. New warning boxes are locked text. Propose the exact words in the brief and wait. Otherwise use a `tip`.

## 3. How each kind of material is converted

| In the archive | In the book | How it is corrected or made again |
| --- | --- | --- |
| Markdown article | `P`, `TABLE`, `UL` in a chapter that exists | Written anew in the book's voice, British spelling, terms explained where they first appear. It opens from the section before it. No sentence is copied, and nothing says "this site". Every offset is read again in our own sample |
| HTML study page | Nothing | It repeats the article and the viewer. Never embed a page or a frame |
| Interactive viewer | `WIDGET('fmtanat', ...)` with a new parser | The book's own colours, light and dark, keyboard and phone. The text of every field is written and checked like prose |
| Diagram or picture | `ASCII(...)`, on the grid that `tools/lint_ascii.py` checks | Redrawn. Left out where the lab beside it shows the same |
| Sample file or preset | A file in `data/samples/`, made by `tools/make_samples.py` | Made again, as small as possible, with invented names and fixed dates. If it cannot be made, the format gets text and no lab. |
| `.ksy`, `.hexpat` | Nothing | May confirm a field after its licence header is read. GPL files are not opened |
| Table of web links | Sources in the brief, and links under "See it for real" | Each link opened and read. Only those that a claim needs |
| Commands and their output | `TERM` or a command card | Run it. A Mac command that was not run is marked NOT RUN, and Gotti is asked for its output |
| Quiz or question | `Q` or `EX` with a new, permanent ID | Try at least three wrong solutions against the check |
| Corkami poster | AVIF through `tools/posters.py` | Only with a CC BY notice; new row in `data/posters/list.txt` |

## 4. Where everything goes

🟢 taught, skip · 🟡 partly there, extend · 🔴 missing

### All 32 articles

| Article | State | In the book today | What to do |
| --- | --- | --- | --- |
| Why ZIP is read from the end | 🟢 | `formats#direction` | Skip |
| PE, ELF, Mach-O compared | 🟢 | `formats#executables` | Skip |
| Office files and APKs are ZIP packages | 🟢 | `formats#everyday`, `xml` | Skip |
| File metadata and privacy | 🟢 | `formats#metadata` | Skip |
| Magic numbers | 🟢 | `formats#magic` | Skip |
| Smallest valid files | 🟢 | `formats#anatomy` | Skip |
| Container formats: chunks, boxes, atoms | 🟢 | `formats#chunks` | Skip |
| Inside TIFF, EXIF and ICC profiles | 🟢 | `formats#metadata`, `images#profiles` | Skip |
| File forensics: overlays, polyglots, carving | 🟡 | Polyglots: `formats#polyglots`, `sec-files`. Carving: one sentence, although `forensics` names `formats` as its home | **J2** |
| Inside a HEIC photo | 🟡 | Two table rows and one sentence | **J3** |
| Inside an X.509 certificate | 🟢 | `itp-cert#der`, with a lab that shows every byte of four certificates | Skip. `crypto-pki#x509` gets at most two sentences and a link to it; the lead places them with J5 |
| Inside an AAC file | 🟡 | `sound#smaller`, `ble` name the codec | **J6**, explorer |
| Compression inside files | 🟡 | `codes#lz` names DEFLATE in ZIP, gzip and PNG. zlib is mentioned, its two header bytes are not | One table in `codes#lz`: raw DEFLATE, zlib and gzip side by side. The lead places it with J2; no lab |
| Why BMP images are stored upside down | 🟡 | `formats#anatomy` says that, not why | One sentence. The article cites Raymond Chen of Microsoft: compatibility with OS/2, where y counts from the bottom. Read that source first |
| Inside a DEB package | 🔴 | – | **J1** |
| Inside DMG and MSI installers | 🔴 | `system` makes a disk image; no layout is taught | **J1** |
| File signatures guide | 🟢 | `formats#magic`, `itp-magic` | Skip |
| Inside a static library | 🔴 | `c-memory` says that the linker joins libraries, not what one is | **J1**: at most two sentences. It is the same `ar` container as a DEB |
| Inside an XZ file | 🔴 | Named as a tool only | **J6**, first group |
| AIFF, CAF and RF64 | 🔴 | WAV is taught | **J6**, second group |
| How UDF disk images work | 🔴 | `formats#magic` names `CD001` | **J6**, second group, with ISO 9660 |
| DICOM and NITF | 🔴 | – | **J6**, second group, DICOM only, with an invented patient |
| DBF, MO and TSM | 🔴 | – | Leave out: three rare formats, and `db-engine` teaches lookup better |
| PCX, DCX, TIM and XWD | 🔴 | – | Leave out |
| WMF, GIMP brush and PIF | 🔴 | – | Leave out |
| Binary 3D models | 🔴 | – | Leave out |
| Quake and RenderWare models | 🔴 | – | Leave out |
| Doom WAD and other game archives | 🔴 | – | Leave out. If you want one game format, take this one |
| Heaps, Allegro and Gran Turismo | 🔴 | – | Leave out |
| Fallout, FTL and Saints Row | 🔴 | – | Leave out |
| Minecraft region file | 🔴 | – | Leave out |
| Minecraft NBT, Warcraft PUD, Heroes BMP | 🔴 | – | Leave out |

**The count:** 10 taught, 5 partly there, 17 missing. Of the 17, 7 are used and 10 are left out. "Missing" means that a search of `chapters/`,
`data/base/` and `data/blocks/` found no explanation.

### The jobs

| Job | Chapter (minutes today) | New section, after | Adds | Lab |
| --- | --- | --- | --- | --- |
| J1, pilot | `formats` (145) | `packages`, after `mac-formats` | Programs that arrive in a package: DEB is an `ar` archive with two tar files, MSI a compound file, DMG a disk image with its description at the end. Links to `xar` and APK | `deb` |
| J2 | `formats` | `carving`, after `polyglots` | Find a file by its signature alone; why carving fails on scattered pieces; data after the end of a file | One Python exercise, no lab |
| J3 | `formats` | `heic`, after `jpeg` | A photo as items in ISO boxes: which box says where the picture is | `avif`: the same boxes, and more browsers can show it |
| J5 | `db-engine` (155) | Subsection `page-bytes` in `pages` | One table page, byte by byte: its header, the list of cell pointers and one row. The file header is not repeated: link to `itp-phone#practice`, and to `itp-phone#deleted` for deleted rows | `sqlite` |
| J6 | `posters` (5) | `explorer`, before `read` | Formats no chapter needs, beginning with FLAC, Ogg, AAC, Matroska, XZ, 7-Zip, Java class, TIFF. Second group: AIFF, CAF, RF64, ISO 9660, UDF, DICOM | Up to 12 in each group |

J4 was dropped, and its number is not used again. J1 to J3 together may add at most 55 minutes to `formats`. `sec-supply` gets at most two sentences and a link to `formats#packages`:
installer scripts run with the rights of the installer. `sound`, `video` and `forensics` get at most one link each.

## 5. The viewer

A parser is a function `P.ID(bytes)` that returns `{kind, fields}`. A field is made with `F(list)(offset, size, name, value, group, note)`.
`src/ws-9-fmt-c.js` is the model.

- **J1, J3 and J5** use short parsers written by hand in the new file `src/ws-9-fmt-e.js`. They belong to the lesson, so they show only the fields
  that the text explains.
- **J6** uses File Anatomy's parsers through an adapter. `packages/fileanatomy/` builds `src/packs/anatomy.js.gz`, on the pattern of
  `packages/apex/`, with only the parsers that a page uses. CI rebuilds it and compares.

A parser there is `parser(b: Uint8Array, B: Builder)`, and `builder(translator('en')).done(b)` returns its fields. The adapter maps them:

| File Anatomy | `fmtanat` |
| --- | --- |
| `o`, `n`, `name`, `val`, `desc` | `o`, `n`, `name`, `val`, `note` |
| kind `sig`, `len`, `dat`, `chk`, `gap` | group `mg`, `ln`, `da`, `ck`, `pd` |
| kind `hdr`, `str` | group `me` |
| `bad` | a note in words: the stored checksum does not match |
| `tour`, Turkish text | dropped in the build |

- **Start with FLAC and Matroska.** If either cannot be built this way, stop and report. Do not fall back to embedding the interface.
- **Every name and description is prose.** It is checked for style, British spelling and truth like a chapter. Corrections go into a list in
  `packages/fileanatomy/`, not into the copied source.
- The first eight formats need about 560 KB of source with their helpers, both groups about 940 KB, in both languages. Measure the pack after two formats, before the other six.
- `NOTICE.md` names CycleChain and Apache-2.0. The `LICENSE` and `NOTICE` files stay in the package, and changed files say that they were
  changed. `pe-traits.ts` is not used; it would also need the MIT notice of `pefile`.

## 6. Phases and gates

```
 Gate 1 (this plan) ─⛔─ P0 inventory ─▶ P1 briefs ─⛔ 2─ P2 pilot J1 ─⛔ 3─ P3 J2–J6 ─⛔ 4─ P4 release ─⛔ 5
```

### Phase 0: inventory (lead; changes no chapter)

- [ ] Create the branch `expand/formats` as decision 5 says. Build, and check that `git diff --exit-code -- dist` is empty.
- [ ] Point `AGENTS.md` and the first line of `CLAUDE.md` at this plan. Add fflate to `NOTICE.md`.
- [ ] Write `docs/formats/coverage.md`: all 86 formats, with state, home and job. Section 4 already has the 32 articles; check its rows and
      report any you disagree with.
- [ ] Write `docs/formats/sources.md`: for each File Anatomy file that will be used, its path, version or commit, licence header and
      checksum. Name every excluded file.
- **Accept:** 86 rows, none without a state. Every 🟢 names a section that `test/links.py` finds.

### Phase 1: briefs

- [ ] J1 first. The other briefs follow once its check says PASS, so that they copy a form that works. J6 gets one brief for each group.
- [ ] One agent writes `docs/formats/research/JOB.md` and `JOB-checks.py`, following `.claude/agents/researcher.md`. Where that file
      or `brief-checker.md` says `docs/media/`, read `docs/formats/`.
- [ ] Another agent checks it, following `brief-checker.md`: `JOB.review.md`, first line PASS or FIX.
- **Accept:** each printed offset, size and number stands in the checks file, which exits 0. Each brief has the minutes by the formula, the new
  IDs, the exact text of every field, the changes for the lead and its sources.
- **⛔ Gate 2:** one screen for each job. Gotti approves each separately.

### Phase 2: the pilot, J1

- [ ] `tools/make_samples.py` makes `hello.deb` with the Python standard library; it installs one text file. Register it in `chapters/samples.py`.
- [ ] Write the test `deb` in `test/formatsviz.py` first and see it fail. It expects the signature `!<arch>` and a line feed in 8 bytes at offset 0,
      the members `debian-binary`, `control.tar.gz` and `data.tar.gz` in this order, and the content `2.0`.
- [ ] Add the parser to `src/ws-9-fmt-e.js` and the section to `chapters/ch_found_formats.py`.
- [ ] A different agent compares the result with the brief: `docs/formats/research/J1.build-review.md`.
- **Accept:** section 7, and screenshots in light, dark and at 390 px.
- **⛔ Gate 3:** Gotti reads the section. His corrections go into section 3 before anyone builds more.

### Phase 3: the other jobs

- [ ] J2, then J3, one after the other, because they edit the same chapter. J5 can run beside them.
- [ ] J6 last: FLAC and Matroska first, then groups of at most 12 formats.
- [ ] Each job repeats the steps of the pilot.
- **⛔ Gate 4:** one for J2, J3 and J5, and one for each group of J6.

### Phase 4: release

- [ ] The poster list, if Gotti wants it: 46 poster names in the archive are not in `data/posters/list.txt`. Look for the CC BY notice in each. Then study times, `dist/`, generated tables, `NOTICE.md` and the glossary.
- [ ] An agent that has seen neither brief nor code reads each new section as a learner.
- **⛔ Gate 5:** pull request into `main` with green CI. Merging publishes a prerelease, so wait for a second clear yes.

## 7. Tests

Every new parser gets a case in `test/formatsviz.py` that checks:

1. The fields named in the brief have the right offset, size and value.
2. No field lies outside the file, and no two fields overlap.
3. **A file cut in half, an empty file and a length field of `FF FF FF FF`** give a message or fewer fields. The page neither stops nor hangs.
4. The table of fields works with the keyboard, and nothing scrolls sideways at 390 px.
5. The lab works from `file://` and without a network.

Before each gate, with the page served as `CLAUDE.md` describes:

```bash
python3.12 tools/chapters.py && python3.12 tools/build.py
```

```bash
python3.12 test/sources.py && python3.12 tools/consistency.py && python3.12 tools/lint_ascii.py --quiet && python3.12 tools/ui_style.py --check
```

```bash
for t in links formatsviz a11y offline navviz uipolish studioviz; do python3.12 test/$t.py || break; done
```

```bash
python3.12 test/blocks.py formats && npm test
```

New exercises and questions raise `ITEMS` in `test/navviz.py`; the lead changes it. The terminal reader has no `fmtanat`, so read each new
section there too: the text must be complete without the lab.

## 8. Files and ownership

| Path | Written by |
| --- | --- |
| `docs/formats/research/` | researcher, checker |
| `src/ws-9-fmt-e.js`, the sections in `chapters/`, `data/samples/`, `chapters/samples.py`, `tools/make_samples.py`, the new cases in `test/formatsviz.py` | builder of the job |
| `packages/fileanatomy/`, `src/packs/anatomy.js.gz` | builder of J6 |
| `src/ws-9-fmt-a.js`, `NOTICE.md`, `AGENTS.md`, `docs/formats/coverage.md`, `sources.md`, and everything `CLAUDE.md` reserves | lead only |

## 9. Message for Antigravity

```text
The build of J1 is checked: it follows the brief and works. Five corrections are left. Four of them are faults
of the brief that you copied correctly.

1. On the branch expand/formats, run git fetch origin, then git merge origin/expand/media.
2. Read docs/formats/research/J1.build-review.md and carry out all five findings, as it says under "Needed":
   - The sentence on the linker and C and Memory promises something that chapter does not teach.
   - The chapter summary and the first new goal say that a DMG has install-time actions. It has none.
   - Make the MSI and DMG paragraphs simpler, with at most two or three figures in a sentence.
   - The DEB line of the picture leaves out the 60-byte header of data.tar.gz.
   - Remove the dead function tarHint() and its call.
   If you disagree with one, leave the text as it is and give me the source.
3. Change nothing else in the section. Use no long dash. Leave docs/formats/research/ as it is.
4. Commit the sources. Then, as the lead, run study_times.py --write, chapters.py, build.py, add_v3_updates.py
   and sync_docs.py, and commit dist/ and whatever these changed.
5. Run every command in section 7 of the plan with the page served. Also run tools/add_v3_updates.py --check
   and tools/study_times.py --check. Never skip or loosen a test to make it pass.

Commit and push expand/formats. Do not push to main and do not merge into it. Then stop and report: the
commits, the old and the new wording for each finding, the result of every command, the minutes of formats and
the size of pub.html. J1 then waits at Gate 3. Do not start J2, J3, J5 or J6.
```
