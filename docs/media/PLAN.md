# CODEX_LMS: sound, pictures, screens and hardware

> **Status:** finished, released in v3.9.4 (PR #121) on 29 December 2026. The state of all plans is in [docs/README.md](../README.md).
> Boxes were not all ticked during the work; the release is the record.

> **For agents:** read `CLAUDE.md` first. Do one phase at a time. Stop at every gate and wait for Gotti.
> Nothing merges into `main` without his explicit approval.

**Goal:** teach every item on Gotti's list that the book does not already teach.
**Based on:** `main` at `3179942` (27 December 2026). Item-by-item detail is in `coverage.md`.

## Contents

1. [Your decisions](#1-your-decisions)
2. [Who does what](#2-who-does-what)
3. [Findings](#3-findings)
4. [Where everything goes](#4-where-everything-goes)
5. [Repo rules that change](#5-repo-rules-that-change)
6. [Phases and gates](#6-phases-and-gates)
7. [Files and ownership](#7-files-and-ownership)
8. [How to run it](#8-how-to-run-it)

## 1. Your decisions

Answered 27 December 2026. These override older plans in the repo.

| # | Question | Decision |
| --- | --- | --- |
| 1 | May agents write the reserved `hardware` chapter? | ✅ Yes |
| 2 | Give DisplayPort a real section? | ✅ Yes |
| 3 | New part, or spread over existing parts? | ✅ Spread them where they belong. No new part |
| 4 | Extend topics that are only mentioned? | ✅ Yes |
| 5 | How long? | ✅ 90 to 200 minutes, set by how dense the topic is and how much there is to report |
| 6 | One approval per topic (research and build spec together)? | ✅ Yes |

## 2. Who does what

**Research first, then build, with different agents.** A third agent checks the research.

```
                        ┌──────────────────────────┐
                        │  LEAD  (your session)    │  owns shared files, merges, stops at gates
                        └────────────┬─────────────┘
              ┌──────────────────────┼──────────────────────┐
              ▼                      ▼                      ▼
      ┌──────────────┐      ┌────────────────┐     ┌──────────────────┐
      │  researcher  │ ───▶ │ brief-checker  │ ──▶ │ chapter-builder  │
      │  (parallel)  │ .md  │ PASS or FIX    │ ⛔  │ (own worktree)   │
      └──────────────┘      └────────────────┘ you └──────────────────┘
        facts, drafts,        sources, sums,         code, labs, tests,
        lab specs             repeats, IDs           screenshots
```

| Why split | What it buys |
| --- | --- |
| Research fills an agent's context with web pages | The builder starts clean, with only the checked brief |
| Each researcher writes its own two files | Many can run at once with no merge conflicts |
| `CLAUDE.md` rule 4: a writer does not approve their own text | The checker is that second agent |
| You approve facts before any code exists | A wrong idea costs a brief, not a chapter |
| The brief is a file in the repo | A dead session loses little |

**Exception:** a row that needs only a sentence or a link (for example naming E-EDID) gets no
research agent. The builder of that chapter does it.

## 3. Findings

- **69 rows from your list:** 17 🟢 already taught, 22 🟡 partly there, 30 🔴 missing.
- **Biggest gaps:** sound, video and streaming, image sensors and colour, touch and screen types.
- **Already strong:** HDMI, HDR video formats, EDID, Wi-Fi adapters, radio, Bluetooth Low Energy.
- **You have run this method before:** 12 briefs and 12 build plans in `docs/expand/`, about
  144,000 words together. This round is lighter: one file per topic, with word limits.
- **Worktrees are ready:** `.claude/settings.json` sets `worktree.baseRef` to `head`, so builders
  start from the working branch. Uncommitted files still do not travel.

## 4. Where everything goes

`[new]` new chapter · `+` existing chapter, extended · `CAPS` your placeholder, to be written

```
Data Representation and Algorithms
   structures · algorithms · formats · codes · [sound] · [images] · [video]

Hardware and Operating Systems
   machine · HARDWARE · [screens] · hdmi+ · hw-embedded · [circuits] · os-internals · c-memory

Networking
   … dns · http · webproto · [streaming] · capture …

Wireless and Radio
   … wifi … ble+ …
```

| Job | Chapter | Part (ID) | `file=` | `after=` | Why there |
| --- | --- | --- | --- | --- | --- |
| R1 | `sound` 🔴 *Sound: From Air to Numbers* | `algo` | `0332-sound.gm` | `codes` | how a signal becomes bytes, next to `formats` |
| R2 | `images` 🔴 *Digital Images: From Light to Numbers* | `algo` | `0334-images.gm` | `sound` | the same, for light |
| R3 | `video` 🔴 *Video: Frames and Codecs* | `algo` | `0336-video.gm` | `images` | needs both of the above |
| R4 | `screens` 🔴 *Screens and Touch* | `found` | `0351-screens.gm` | `hardware` | a physical part, just before TV, HDMI and DisplayPort |
| R5 | `circuits` 🔴 *Circuits: What Moves the Current* | `found` | `0357-circuits.gm` | `hw-embedded` | that chapter teaches voltage, current and ground |
| R6 | `streaming` 🔴 *Streaming and Live Video* | `net` | `0455-streaming.gm` | `webproto` | runs on HTTP, UDP and WebRTC |

**Existing chapters:**

| Job | Chapter | File | Today | Add |
| --- | --- | --- | --- | --- |
| R7 | `hdmi` | `chapters/ch_found_hdmi.py` | 135 min | A DisplayPort section, DisplayID, HDMI Ethernet Channel, AV.link |
| R8 | `ble` | `chapters/ch_wl_02_ble.py` | 125 min | A section on Bluetooth Classic: protocols, A2DP, SBC, VDP, controller and host |
| R9 | `hardware` | `chapters/ch_found_04_hardware.py` | empty (written in wave C) | RAM, disks, SSD links, CPU, GPU, NIC, USB, plug and play, from `docs/expand/outlines/hardware.md` |

**What goes in each new chapter** is listed row by row in `coverage.md`.

**One concept, one home:** `hdmi` stays the home of HDR video, EDID and the LCD-against-OLED lab.
`screens` links to them. The `sound` brief must settle how its sampling lesson relates to
`sdr-basics#rate`.

**Length:** the researcher sets each new chapter between 90 and 200 minutes. Never pad. If honest
content falls under 90, or runs over 200, say so in the brief and propose a merge or a split.

## 5. Repo rules that change

Your decisions clash with four things the repo enforces or records. The lead changes them; builders
do not.

| Change | Files | If missed |
| --- | --- | --- |
| Ceiling rises from 180 to 200 minutes | `tools/restructure.py` (`LONG`), rule 6 in `docs/restructure/PLAN.md`, its mention in `docs/restructure/BLUEPRINT.md` (Q2) | long chapters are reported as outside the range |
| `hardware` is now written | the "Do not fill it" note in `chapters/ch_found_04_hardware.py`; `UNWRITTEN` in `tools/consistency.py`; `OUTSIDE` in `tools/restructure.py`; `SKIP` in `test/paths.py` | the new chapter is skipped by the checks |
| `hardware` will have many sections | `test/uipolish.py` expects it to have one | that test fails; point it at another one-section page |
| Older written decisions | "do not write `hardware`" and "one sentence of DisplayPort" in `docs/expand/PLAN.md`; the ‡ note in `BLUEPRINT.md`; the header of `tools/study_times.py` | a later agent follows the old rule |

The repo's floor stays at 45 minutes. The 90-minute floor is for this round's new chapters.

## 6. Phases and gates

```
 P0 setup ──▶ P1 research ─⛔─ P2 pilot ─⛔─ P3 waves A·B·C ─⛔─ P4 release ─⛔⛔
```

### Phase 0: setup (lead only)

- [x] Branch `expand/media` from `main`.
- [x] Add `docs/media/PLAN.md`, `docs/media/coverage.md` and the three files in `.claude/agents/`.
- [x] Point the first line of `CLAUDE.md` at `docs/media/PLAN.md` (it names `docs/ui/PLAN.md` today).
- [x] List open pull requests and branches. Report any that touch the same files, including
      unfinished batches of `docs/ui/PLAN.md`. **28 December 2026:** only #120 (`ui/style`, Batch D) was open. It shares no
      file with this plan. It is merged into `main` and into this branch, so new CSS must pass `tools/ui_style.py --check`.
- [x] Run the build and tests from `CLAUDE.md` before changing content. **28 December 2026:** `main` at `66af28e` merged in,
      `dist/` identical, `npm test` and 59 of 60 suites pass. NOT RUN here: the WebKit half of `test/a11y.py` (no WebKit).
- [x] Make the changes in section 5, except those for `hardware` (they land with R9).
- **Accept:** tests pass, and `git diff -- dist` is empty after the baseline build.
- **Continue** to Phase 1. Stop here only if something fails or an open branch collides.

### Phase 1: research (parallel)

- [ ] Start `researcher` for R1 (`sound`) first, then R2 to R9, at most four at a time.
- [ ] After each, start a `brief-checker`. On FIX, send the findings back to that researcher once.
      A second FIX goes to Gotti.
- [ ] Commit each brief and its review.
- **Accept:** ten headings, checks file exits 0, review says PASS, within the word limit.
- **⛔ Gate 1, once per topic:** show one screen (minutes, sections and where each goes, labs,
  project, open questions). Gotti approves research and build spec together. Other research carries on meanwhile.

| Brief | Approved by Gotti | Answers |
| --- | --- | --- |
| `sound` | 28 December 2026 | `sound` is the home of sampling, aliasing and clipping, with the exception for `sdr-basics#direct`. Copies of the Intel documents may be cited. Six WAV files (about 278 KB) may go into the page. His Mac output is asked for once the chapter exists |
| `circuits` | 28 December 2026 | The new `warn` box "Read and simulate; leave equipment closed." goes in with exactly the text of the brief (section 9), and is locked from then on. `circuits` is the home of resistance, Ohm's law and power |
| `screens` | 28 December 2026 | The two changes to `hdmi` in section 8, item 3 of the brief may be made. Correction after approval: the brief wants its section pictures as `art` widgets, which the build does not allow. They become `ASCII(...)` blocks, so the chapter will take longer than 105 minutes |
| `images` | 28 December 2026 | A made-up raw file only. The edits in section 8, items 2 to 10 of the brief may be made. The builder must add the extra exercise checks in `images.review.md`, "For the builder", 1, 2 and 6. Mac output for step 6 is asked for once the chapter exists |
| `hardware` | 28 December 2026 | The brief as checked, 130 minutes. USB is split with `rfdev-alfa` as the brief says, and USB devices are shown with `ioreg`. The points in `hardware.review.md`, "For the builder", are carried out |
| `hdmi` | 28 December 2026 | All additions, 175 minutes, with every extra in section 9 of the brief kept. The title becomes "TV, HDMI and DisplayPort"; the ID stays `hdmi`. The builder changes every place that section 9, question 2 lists, and new links from other chapters use the new title |
| `video` | 28 December 2026 | The brief as checked, 115 minutes. The motion lab `interframe` in `codes` is corrected as `video.review.md` says (in `packages/apex/build.mjs`) and may stay in `codes`. The link sentences in section 8, items 2 and 4 to 8 may be added, item 4 with the wording of the review. Mac output is asked for once the chapter exists |
| `ble` | 28 December 2026 | Two sections and the project, 145 minutes. "Four PHYs" is corrected in the four places of section 8, one of them in `ch_rf_05_nrf.py`, which the lead edits |
| `streaming` | 28 December 2026 | The brief as checked, 120 minutes. The changes in section 8 may be made. Mac output, Safari included, is asked for once the chapter exists |

Gate 2: Gotti approved the `sound` pilot on 28 December 2026 as the model for the other chapters, without corrections. What the review of the pilot taught stands in `.claude/agents/chapter-builder.md`.

### Phase 2: pilot, one chapter end to end

- [x] One `chapter-builder` builds `sound`. A different agent compared it with the brief:
      `docs/media/research/sound.build-review.md`; its one fix and the small points are in.
- [x] Lead merges it and, in the same commit: adds it to `move` and to the "Representing data"
      group in `data/placements.json`, adds its picture caption, and repoints the closing link of
      `codes`.
- **Accept:** chapter tests and `npm test` pass; light, dark and phone screenshots.
- **⛔ Gate 2:** Gotti reads the chapter. His corrections go into `chapter-builder.md`
  before anyone else builds.

### Phase 3: waves

| Wave | Builders in parallel | Why this order |
| --- | --- | --- |
| A | `images`, `screens`, `circuits` | independent of each other |
| B | `video`, `streaming` | build on images and screens |
| C | `hdmi`, `ble`, `hardware` | edit existing files, so they go last |

**Wave A** is merged: `images` (135 minutes), `screens` (120) and `circuits` (115). A different agent
compared each with its brief (`*.build-review.md`), and the corrections are in. Gate A: Gotti approved it
on 28 December 2026, including the moved sentence about transfer functions in `hdmi#chroma`. This is no
approval to merge into `main`.

**Wave B** is built by another agent on `media/wave-b` (Gotti, 28 December 2026). When Gotti says it is
ready, a different agent checks each chapter against its brief, and the lead makes the lead-only changes.
Gotti said so the same day. `video` (115 minutes) is merged first and `streaming` (120) second. A
different agent compared each with its brief (`*.build-review.md`), and the corrections are in. The
builder's own report is `docs/media/research/wave-b-report.md`. Gate B: Gotti approved it on
29 December 2026 and asked for a stricter `test/video.py`. This is no approval to merge into `main`.

**Wave C** is merged: `hdmi` (175 minutes), `ble` (145, project 60) and `hardware` (135, project 60). A
different agent compared each with its brief (`*.build-review.md`), and the corrections are in. Gate C: Gotti approved it on
29 December 2026. This is no approval to merge into `main`.

- [x] Start a builder only for a topic Gotti has approved, and commit its brief first.
- [x] No empty stubs. A chapter links only to chapters already in the branch.
- [x] Lead merges one branch at a time into `expand/media`, applies lead-only changes and the
      closing links, then rebuilds `dist/`. In wave B, `video` is merged before `streaming`.
- [x] Each merge of a new chapter also changes: the row in `docs/restructure/BLUEPRINT.md`, the
      chapter count in `apple/Tests/CodexCoreTests/CodexCoreTests.swift`, `ITEMS` in
      `test/navviz.py`, the suite in `.github/workflows/ci.yml`, and `data/rfcs.json` for each
      RFC it names (before the builder starts). A new chapter that names an RFC also raises the
      chapter count in `test_rfcs` in `test/uipolish.py`.
- [x] After each build, a different agent compares the chapter with its brief before the gate.
- **Accept:** each report lists tests run and anything NOT RUN; length by the formula is in range;
  every 🟡 and 🔴 row for it is covered.
- **⛔ Gate A, B, C:** pull request, CI result, screenshots.

### Phase 4: integrate and release

- [x] Add the forward links that could not exist while chapters were being built. The last one missing was from the
      touchscreen in `screens` to the voltage divider in `circuits`.
- [x] `fresh-reader` reads each new chapter; fix what it trips on. For `sound`, `images`, `screens` and `circuits`
      Codex did the reading (`docs/media/research/fresh-read-codex.md`) and the fixes (`fresh-fix-codex.md`). A
      different agent checked them (`fresh-fix-codex.review.md`), and its corrections are in. For `video`,
      `streaming`, `hdmi` and `ble` see `fresh-read-video-streaming.md` and `fresh-read-hdmi-ble.md`; the
      corrections are in. Codex read and fixed `hardware` too (`fresh-hardware-codex.md`), checked in the same way
      (`fresh-hardware-codex.review.md`).
- [x] Update counts and records: Apple test chapter count (202 → 208), `test/navviz.py`,
      `docs/restructure/BLUEPRINT.md`, the ledger, glossary homes.
- [x] `test/forensics.py` sometimes stopped while it waited for a download. Codex's fix (`92e7f52`) is merged after a
      check by a different agent (`docs/media/research/forensics-fix.review.md`). Seen there and left for later: on a very
      busy machine the smooth scroll to a result is sometimes lost in the labs of `winad` and `forensics`.
- [x] Style the plain download buttons (Gotti, 29 December 2026). One change in `src/ws-wavedl.js` covers 16 chapters.
- [ ] `python3.12 tools/sync_docs.py`; full CI.
- **⛔ Gate 4:** final pull request into `main`. Merging publishes a prerelease, so wait for a
  second clear yes before merging.

## 7. Files and ownership

| Path | Written by |
| --- | --- |
| `docs/media/research/ID.md`, `ID-checks.py` | `researcher` |
| `docs/media/research/ID.review.md` | `brief-checker` |
| the chapter file, `src/ws-ID.js`, `src/ws-9-art-ID.js`, `src/ID.add.css`, `data/blocks/ID-*.json`, `labs/ID/`, `test/ID.py` | `chapter-builder` |
| `data/parts.json`, `placements.json`, `redirects.json`, `part_openers.json`, `src/engine.js`, `src/style.css`, `CLAUDE.md`, `dist/`, generated tables, shared files in `tools/` and `test/` | lead only |

## 8. How to run it

**Tool:** Claude Code. **Where:** a cloud session on this repo, on the `expand/media` branch, so
work carries on with the Mac closed.
**Lead:** Opus, high effort. The agent files set the others: researcher Sonnet, checker and
builder Opus, all high.

**Network:** keep the environment on Limited access with package managers allowed, and add these
to Allowed domains, so the browser tests can download their browser:

```text
cdn.playwright.dev
playwright.download.prss.microsoft.com
```

If a research source is blocked, add its domain the same way.

Start the session and paste:

```text
You are the lead. Work on the existing branch expand/media and commit there.
Read CLAUDE.md, docs/media/PLAN.md and docs/media/coverage.md.
The plan and agent files are already in place. Do the rest of Phase 0, then
Phase 1 with sound first. Stop at Gate 1 for each topic. Build nothing before
I approve its brief, and never merge into main without my yes.
```
