# CODEX_LMS: review and clean-up plan

> **Status:** Finished and released in [v4.6.8](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases/tag/v4.6.8) on 31 December 2026 ([PR #126](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/126)). [Progress](#progress) records the completed tasks. Pending owner checks are in [the plans index](../README.md#waiting-for-gotti).

**Goal:** build the one feature that was planned but never built, close a gap in CI, and make every plan, document, branch and release show the real state.
**Based on:** `main` at `3146fbe` (v4.3.8, CI run 438, all jobs green). Run 440, on this branch with only this file added, is red: `sound` failed on timing. Part 5C mends that, so it comes first.
**Branch:** `claude/loving-fermi-n3tks3`, deleted by GitHub after the merge.
**Pull request:** [#126](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/126), merged at `f4969392`.
**Owner:** Gotti. Only Gotti approves a merge, a release or a change to a locked box.

## Progress

The work is cut into parts that each fit into one sitting and end with a push. A part never depends on something that only the last agent knew.

| Part | What | Needs | State | Commit |
| --- | --- | --- | --- | --- |
| 0 | [Set up](#task-0-set-up) (repeat on every new machine) | – | – | – |
| 5C | [Timing test](#part-5c-the-timing-test-testsoundpy). **First, or CI stays red at random** | 0 | done | `56e1040e` |
| 1A | [`docs/README.md`](#task-1-the-state-of-every-plan) | 0 | done | `ccbda798` |
| 1B | Status lines of six plans | 1A | done | `d941cd13` |
| 1C | `CLAUDE.md` and `AGENTS.md` | 1A | done | `0198a939` |
| 2A | [Index](#task-2-the-pattern-index-and-filters): data in `INDEX()` | 0 | done | `3a04ba6a` |
| 2B | Index: one shared pattern loader | 0 | done | `a1f2357b` |
| 2C | Index: buttons, filters and panel, with the test | 2A, 2B | done | `d7aa05f3` |
| 2D | Index: text, `SHEET.md`, pictures | 2C | done | `ea0e0f17` |
| 3 | [CI rebuilds the pack](#task-3-ci-rebuilds-the-format-explorer-pack) | 0 | done | `0ca041d9` |
| 4A | [`README.md`](#task-4-readme-wiki-and-package-documents) | 0 | done | `541face8` |
| 4B | Wiki | 3 | done | `c8d88eb4` |
| 4C | Package documents | 0 | done | `6bfc3692` |
| 5A | [Text, ledger and opening pictures](#task-5-small-fixes) | 0 | done | `9abb59ed` |
| 5B | Practice terminal | 0 | done | `de223cc9` |
| 6 | [Backlog](#task-6-sort-the-backlog) | 5A to 5C | done | `f7bee66a` |
| 7A | [Rebuild and test](#task-7-finish-the-branch-gate-a) | 1A to 6 | done | `a7d604f0` |
| 7B | Independent review (another agent) | 7A | done | `1955151f` |
| 7C | Pull request and **Gate A** | 7B | done | `f4969392` |
| 8 | [Old branches](#task-8-old-branches) | Gotti merged | done | [Archive tags](../ui/BRANCHES.md#branches-with-unique-work) |
| 9 | [Release](#task-9-release-gate-b) and **Gate B** | 8 | done | [v4.6.8](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases/tag/v4.6.8) |

**States:** `todo` · `doing` · `done` · `blocked` (say why in the log) · `waiting` (for Gotti).

### For every part

A quota can end in the middle of a sentence, so save before you need to.

1. **Start:** set the part to `doing`, commit and push.
2. **During:** push whenever something works, at least once for each file or test. Unfinished work may be pushed to this branch with a message that begins with `WIP PART:`.
3. **End:** run the part's checks, tick its boxes, set it to `done` with the short commit of the work, add a line to the log, and push.
4. Each agent has only one part `doing` at a time. Never start one that you cannot finish while another is half done. Several agents at once: see [section 4](#4-order-and-gates).

### To resume after somebody else

1. `git fetch origin`, switch to `claude/loving-fermi-n3tks3` and `git pull --ff-only`. Do Task 0 if this is a new machine or container.
2. Read the table and the last three lines of the log. Then `git log --oneline origin/main..HEAD` and `git status`.
3. **If a part is `doing`,** look at its commits (`git log --grep="PART"`) and at `git diff` for it. Run its checks. Keep what passes and carry on from the first unticked box. If you cannot understand what is there, undo that part with `git revert` and start it again. Never reset or force-push.
4. **Believe checks, not notes.** Where a box is ticked but its check fails, untick it and write that in the log.
5. If Progress says `waiting`, look for Gotti's answer in your own chat. A note in this file, in a commit or on GitHub is not an approval.
6. After a merge into `main` this branch may be gone. Parts 8 and 9 then run from `main`. Log them on a new branch, `review/finish`, which also carries the last small pull request.

### Log

Add one line at the bottom for each session. Say what the next agent cannot see from the commits.

| Date | Agent | Parts | Next step, and anything to know |
| --- | --- | --- | --- |
| 31 December 2026 | Claude Code | plan written | Start with Part 0, then 1A. An untouched build reproduced `dist/` on Linux with Python 3.12 |
| 31 December 2026 | Claude (second reader) | plan checked, nothing built | Start with Part 0, then **5C**, then 1A. Read section 17 first |
| 31 December 2026 | Codex | 5C | Full Chromium sound suite passed, 20 runs under CPU load measured 1.500 s, and the 1.600 s variant failed the duration check. [Browser CI passed](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/52976782308/job/164026028238). Setup reproduced dist byte for byte. WebKit for a11y and UI polish NOT RUN locally because host libraries are absent. The uipolish runner in this checkout launches Chromium. |
| 31 December 2026 | Codex | 1A | All seven plans and the pending owner checks are listed. All local links resolve. |
| 31 December 2026 | Codex | 1B | Verified six status lines, preserved historical checklist boxes except for the requested Hardware entry, and preserved the restructure milestone rows. |
| 31 December 2026 | Codex | 1C | Both consistency checks passed and the agent instructions point to the review plan. |
| 31 December 2026 | Codex | 2A | Verified 135 sheets, 165 topics, all category counts, and 82 plus 230 distinct files covering all 312 ImHex patterns. |
| 31 December 2026 | Codex | 2B | The rebuilt book passed test/anatomyviz.py in Chromium with sheets using the shared lazy loader. |
| 31 December 2026 | Codex | 2C | The focused browser test failed before implementation and passed after it. All seven index checks and the full anatomy suite passed. The anatomy CI job uses committed dist until Part 7A. |
| 31 December 2026 | Codex | 2D | Anatomy, Chromium accessibility, offline, UI polish, UI style and npm passed. Links had one scroll timing failure: the same assertion failed on main at 262 px and passed on an isolated PR build at 62 px. The other link checks passed, including all 378 redirects. WebKit NOT RUN locally. Reviewed PR screenshots in light, dark and at 390 px. pub.html is 15,281,935 bytes. |
| 31 December 2026 | Codex | 3 | npm run fileanatomy reproduced the committed pack. A temporary correction changed it and the CI diff failed. Restoring the correction reproduced the original pack again. |
| 31 December 2026 | Codex | 4A | Documentation sync, Phase 9 audit and consistency checks passed. |
| 31 December 2026 | Codex | 4B | Documentation sync, Phase 9 audit and consistency checks passed. |
| 31 December 2026 | Codex | 4C | Documentation sync, Phase 9 audit and consistency checks passed. |
| 31 December 2026 | Codex | 5A | The ledger check passed after adding rows for the two affected tables. All 185 opening pictures passed artviz, and the three Bit pictures were reviewed in light and dark. Loopback binding also covers the runnable Python Modules example. |
| 31 December 2026 | Codex | 5B | Seven new simulator cases failed first and passed after the fixes. Redirection and ledger checks passed. Number and count spacing checked against Apple BSD source, macOS execution NOT RUN. |
| 31 December 2026 | Codex | 6 | All 70 original rows and sources are present, with the new media row and both Gate A questions. The terminal options and the remaining ML project are recorded on their respective mixed rows. |
| 31 December 2026 | Codex | 7A | PASS: rebuild, study times, docs sync, npm, sim_redir, sim_options, links, anatomyviz, formatsviz (17 non-cryptanalytic browser cases), Chromium a11y, offline, navviz, uipolish, artviz, sound, blocks (18 chapters), sources, both consistency checks, ledger, restructure, code_pairs, itp_samples, add_v3_updates, both pack rebuilds and their diff, lint_ascii and ui_style. Sound and navviz passed on sequential retry after capture and navigation failures under parallel load. The link suite passed in full on this build. NOT RUN locally: WebKit for a11y and UI polish, actual Safari/iPhone/macOS checks, crypto and crypto-symmetric runnable blocks, and the full formatsviz invocation including its cryptanalytic cases. [CI passed on the rebuilt commit](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/52982055032). |
| 31 December 2026 | Codex | 7B | Independent review passed. Verified the pattern inventory and Chromium index behaviour, terminal and redirection cases, the ledger and documentation checks. No source changes were needed. |
| 31 December 2026 | Codex | 7C | Updated draft PR #126 with reader changes, screenshots, tests and local exceptions. The rebuilt commit passed all 17 applicable CI jobs. The Gate A handoff waits for CI on this final revision and Gotti’s answer. |
| 31 December 2026 | Codex | Gate A follow-up | Clarified the zlib header and recorded the practice-site decision. Rebuilt the reader. Codes, source, static link, documentation, consistency and Phase 4 ledger checks passed. Gotti will merge after CI passes. |
| 31 December 2026 | Codex | 8 | All 33 branch tips matched. Verified all 13 archive tags on GitHub, deleted the 33 branches individually and checked that all 42 screenshots linked from PRs #112 and #114 still loaded. |
| 31 December 2026 | Codex | 9 and Gate B | [CI run 468](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/53028171469) passed. The downloaded files passed `shasum -a 256 -c SHA256SUMS.txt`, and the published wiki contained the Task 4 changes. In Safari, the local HTML opened at `#file-reference/find`. The category filters and search worked, the PNG sheet advanced to its IHDR chunk, and the ZLIB ImHex pattern opened. All seven `nl`, `uniq`, `grep` and `paste` cases from `test/sim_options.js` matched in macOS `zsh`, including spacing. Gotti approved promotion. The latest release URL opened v4.6.8, no Publish release files run started, and the description now says 209 chapters. |

## Contents

1. [What the review found](#1-what-the-review-found)
2. [What Gotti decided](#2-what-gotti-decided)
3. [Rules](#3-rules)
4. [Order and gates](#4-order-and-gates)
5. [Task 0: set up](#task-0-set-up)
6. [Task 1: the state of every plan](#task-1-the-state-of-every-plan)
7. [Task 2: the pattern index and filters](#task-2-the-pattern-index-and-filters)
8. [Task 3: CI rebuilds the Format Explorer pack](#task-3-ci-rebuilds-the-format-explorer-pack)
9. [Task 4: README, wiki and package documents](#task-4-readme-wiki-and-package-documents)
10. [Task 5: small fixes](#task-5-small-fixes)
11. [Task 6: sort the backlog](#task-6-sort-the-backlog)
12. [Task 7: finish the branch, Gate A](#task-7-finish-the-branch-gate-a)
13. [Task 8: old branches](#task-8-old-branches)
14. [Task 9: release, Gate B](#task-9-release-gate-b)
15. [If something goes wrong](#15-if-something-goes-wrong)
16. [What was not checked](#16-what-was-not-checked)
17. [Second review, 31 December 2026](#17-second-review-31-december-2026)

## 1. What the review found

The book itself is healthy. There was no open pull request or issue, all 209 chapters are released, and the counts in the README and wiki are right.

| # | Finding | Where | Task |
| --- | --- | --- | --- |
| 1 | **A planned feature was never built.** The index of File Reference should also list the formats that have only an ImHex pattern, and have five category filters. It has neither. 230 of the 312 patterns that ship with the book cannot be opened anywhere. No review mentions it | `docs/anatomy/SHEET.md`, "The index"; 157 rows marked `pattern` in `docs/anatomy/coverage.csv` | 2 |
| 2 | **A promised CI check is missing.** `docs/formats/PLAN.md`, section 5, says that CI rebuilds `src/packs/anatomy.js.gz` and compares it. No job does | `.github/workflows/ci.yml` | 3 |
| 3 | `CLAUDE.md` and `AGENTS.md` call the finished anatomy plan current, on a branch that no longer exists. Agents start from the wrong plan | first paragraph of each | 1 |
| 4 | The anatomy plan still says "stopped at Gate 5", but v4.3.8 released it. The media, UI and restructure plans have no released status. The expansion plan calls the media plan current | top of each `PLAN.md` | 1 |
| 5 | The formats plan lists game and 3D formats as open. File Reference shipped them | `docs/formats/PLAN.md`, Status | 1 |
| 6 | No page lists all plans and what still waits for Gotti | – | 1 |
| 7 | The README and wiki leave out newer chapters, two packages, two build commands, one CI job and the GPL licence of the patterns | see Task 4 | 4 |
| 8 | Small mistakes were written down in reviews and left | see Task 5 | 5 |
| 9 | `test/sound.py` fails at random: 1.506 s against a limit of 1.501 s. Seen in PR #123 and again in CI run 440. The fault is in the recorder of the test, not in the lab | `heard()` in `test/sound.py` | 5C |
| 10 | `docs/restructure/later.md` mixes finished and open ideas | 70 rows | 6 |
| 11 | 33 old branches are left. `docs/ui/BRANCHES.md` lists 23 of them | GitHub | 8 |
| 12 | "Download the latest release" leads to v1.5.1. The repository description says 208 chapters | GitHub | 9 |
| 13 | Changing an exercise or a code block without a row in `docs/restructure/ledger.csv` fails the CI step "Nothing of the old book is lost". The first version of this plan did not say so | `tools/restructure.py` | 5A |
| 14 | The mistakes of Part 5A stand in more chapters: `http.server` without `--bind`, powers written `2^32`, two long dashes in prose | see Part 5A | 5A |
| 15 | Six branches that were to be deleted without a tag hold commits that are in no pull request | Task 8, group 3 | 8 |

## 2. What Gotti decided

31 December 2026:

1. **Pattern index:** build it, with the filters.
2. **Branches:** tag the 7 with unique content, then delete all 33.
3. **Release:** the build that contains these fixes becomes the latest release, after a final yes.
4. **Backlog:** sort it, and fix only small, clear mistakes. Larger content waits.

**Changed since that decision, so point it out at Gate A:** the index gets **165** pattern rows, not 157. The 8 extra are formats whose pattern would otherwise still be impossible to open: ZLIB, CHM, DOS MZ, NE, NRO, PEF, IP and Ethernet, PCAPNG.

**Added by the second review, and approved by Gotti on 31 December 2026:**

5. The small mistakes of Part 5A are mended in every chapter that has them, not only where they were first seen (follows from decision 4).
6. Branches whose commits are kept nowhere else get a tag first, and then all 33 are deleted. That makes 13 tags instead of 7. The deletion still waits for the merge (Task 8).

**Gate A decision:** Gotti approved ordinary one-off requests to the public services listed in Task 6. Rule 2 applies only to sites readers practise on. Gotti deferred the choice of the next backlog plan and will merge PR #126 after the two follow-up changes and green CI.

## 3. Rules

`CLAUDE.md` applies in full. The points that matter most here:

- **Never merge into `main`, publish a release or delete a branch before the gate that allows it.**
- IDs are permanent. The text of `warn`, `danger` and `gotcha` boxes is locked.
- British spelling. No long dash (`—`) in text that a reader of the book sees.
- Never edit by hand: `dist/`, `pub.html`, `data/new/`, `src/packs/`, `packages/*/vendor/`, `packages/anatomy/imhex/`.
- Never weaken, skip or delete a test to make it pass.
- Reviews, briefs, research and `errata.md` are records of their day. Leave them as they are, even where the first line says `FIX`. The plans say that those corrections went in.
- Use existing colours, sizes and button styles (`docs/ui/STYLE.md`). No new libraries.
- Write only what you ran and saw. Mark everything else NOT RUN.
- At least one commit for each part. Its message begins with the part, for example `2C: filters in the format index`. End every session with a push.
- `dist/` and the generated tables go into one commit at the end (Part 7A). Until then these jobs may be red, and no others:
  - `classic-site`, at the step "dist is up to date". **The steps after it do not run,** so run them yourself: they are in the list of Part 7A.
  - `anatomy`, from Part 2C on. The browser jobs test the committed `dist/` and never rebuild it, so the new test meets the old index.

## 4. Order and gates

```
0 set up ─▶ 1 plans ─▶ 2 index ─▶ 3 CI ─▶ 4 README, wiki ─▶ 5 fixes ─▶ 6 backlog ─▶ 7 finish ─⛔ Gate A
                                                                                                  │ Gotti merges
                                                             9 release ─⛔ Gate B ◀─ 8 branches ◀──┘
```

The table in [Progress](#progress) says what each part needs. Whatever is not named there can be done in any order.

**One agent** is enough: 0, 5C, 1A to 4C, 5A, 5B, 6, 7. **With several agents,** each works in its own worktree, on its own branch from this one and with its own `CODEX_PORT`. The lead merges the branches into `claude/loving-fermi-n3tks3`:

| Agent | Parts, in this order | Files that only this agent changes |
| --- | --- | --- |
| Lead | 0, 5C, 1A to 1C, 3, 4A to 4C, then 6 and 7 | `test/sound.py`, all plans, `CLAUDE.md`, `AGENTS.md`, `README.md`, `docs/wiki/`, `package.json`, `ci.yml`, `ledger.csv`, `SHEET.md`, `dist/` |
| Index | 2A to 2D | `chapters/anatomy.py`, `chapters/ch_file_reference.py`, `src/ws-anatomy.js`, `src/anatomy.add.css`, `test/anatomyviz.py` |
| Fixes | 5A, 5B | the chapters named in 5A, `src/ws-9-art-f.js`, `src/sim.js`, `test/sim_options.js` |
| Reviewer | 7B, a fresh agent that built nothing | `docs/review/review.md` |

A worker that needs a line in a file of the lead (`ledger.csv`, `ci.yml`, `SHEET.md`, the table in this file) sends the exact text.

---

## Task 0: set up

**Needs:** Python 3.12, Node 22, internet access to npm, PyPI and the Playwright download hosts (`cdn.playwright.dev`, `playwright.download.prss.microsoft.com`).

- [ ] Get the branch and its full history. `tools/restructure.py` and `test/consistency.py` read old commits.

```bash
git fetch origin claude/loving-fermi-n3tks3 main
git switch claude/loving-fermi-n3tks3
[ "$(git rev-parse --is-shallow-repository)" = true ] && git fetch --unshallow origin
git log --oneline origin/main -1      # 3146fbe, or newer
```

- [ ] If `main` is newer than `3146fbe`, merge it into the branch and read what changed before going on.
- [ ] Install and build:

```bash
npm ci
python3.12 -m pip install playwright==1.63.0 cryptography      # in a virtual environment outside the repo
python3.12 -m playwright install --with-deps chromium webkit
python3.12 tools/chapters.py && python3.12 tools/build.py
git diff --exit-code -- dist
```

**Expected:** 209 chapters, and no difference in `dist/`. The review got exactly that on Linux with Python 3.12. If only packed strings such as `"z":"…"` and their `"zsize"` differ, your Python uses another zlib (`python3.12 -c "import zlib; print(zlib.ZLIB_RUNTIME_VERSION)"` prints `zlib-ng`). Take a Python with the classic zlib. This one gave no difference on 31 December 2026 (3.12.16, zlib 1.4):

```bash
uv python install 3.12 --install-dir ~/uvpy
~/uvpy/cpython-3.12*/bin/python3.12 tools/chapters.py
~/uvpy/cpython-3.12*/bin/python3.12 tools/build.py
git diff --exit-code -- dist
```

Use it for every build. If the difference stays, go on, but **do not commit `dist/`** from this machine, and say so.

---

## Task 1: the state of every plan

**Create** `docs/README.md`. **Change** `CLAUDE.md`, `AGENTS.md` and the top of six plans.

### Part 1A: the list of plans

- [x] **`docs/README.md`**, with this table and the list below it. Link each path.

| Plan | What it did | State | Released in |
| --- | --- | --- | --- |
| `docs/review/PLAN.md` | this clean-up | **current** | – |
| `docs/anatomy/PLAN.md` | File Reference, 135 formats | finished | v4.3.8 (PR #123) |
| `docs/formats/PLAN.md` | packages, carving, HEIC, PNG, Format Explorer | finished | v4.1.6 and v4.1.9 (PRs #124, #125) |
| `docs/media/PLAN.md` | sound, pictures, video, screens, hardware | finished | v3.9.4 (PR #121) |
| `docs/ui/PLAN.md` | interface batches A to D | finished, except section 8 | v3.5.4, v3.5.7, v3.5.9, v3.6.1, v3.6.7 (PRs #116 to #120) |
| `docs/expand/PLAN.md` | twelve subjects, from C and memory to the cloud | finished | v3.1.4, v3.3.3, v3.4.5 |
| `docs/restructure/PLAN.md` | the order and shape of the book | finished | v2.4.3 (PR #83) |

  **Waiting for Gotti** (nobody else can do or decide these):
  - The Safari and iPhone checks S1 to S9, and File Reference on a real iPhone.
  - The Safari check of the cookie presets (`cookies`), and E129 in `docs/restructure/errata.md`.
  - The link `https://nlp.stanford.edu/IR-book/` in `pr-search`, which did not open in December.
  - Mac steps still marked NOT RUN: `video` (Finder, QuickTime, Movie Inspector, `avconvert`), `streaming` (the project and Safari), `ble` (`system_profiler SPBluetoothDataType`; Wireshark 5.0).
  - Corkami posters: 46 names in the archive are not in `data/posters/list.txt`. He chooses, and only from those with a CC BY notice.
  - The open rows of `docs/restructure/later.md`.

### Part 1B: the six finished plans

- [x] **Status lines.** Directly under the title of each finished plan, add one line. Pattern: `> **Status:** finished, released in vX (PR #N) on DATE. The state of all plans is in [docs/README.md](../README.md).` Dates (UTC): restructure v2.4.3, 25 December 2026; expand v3.4.5, 27 December; ui v3.6.7, 28 December; media v3.9.4, 29 December; formats v4.1.9, 30 December; anatomy v4.3.8, 31 December.
- [x] Where a finished plan has unticked boxes, add: "Boxes were not all ticked during the work; the release is the record." **Do not tick old boxes.**
- [x] `docs/anatomy/PLAN.md`: replace the whole long **Status** paragraph. Add to Gate 5: approved, merged on 31 December 2026 as `3146fbe`.
- [x] `docs/formats/PLAN.md`: in "Still open", remove game and 3D formats and say that `#file-reference` has them. Keep the poster choice. Put "Historical: this message was sent and answered." above the message in section 9.
- [x] `docs/ui/PLAN.md`, section 8: mark the text of the Hardware chapter as done (v3.9.4). The description and latest release are done in Task 9.
- [x] `docs/expand/PLAN.md`: replace "the current plan is in `docs/media/PLAN.md`" with a pointer to `docs/README.md`.
- [x] `docs/restructure/PLAN.md`: change only the top. `test/consistency.py` reads the rows that start with `| M`.
### Part 1C: the two files every agent reads first

- [x] **`CLAUDE.md`**, first paragraph, becomes:

```markdown
The state of every plan, and what waits for Gotti, is in `docs/README.md`. The current plan is `docs/review/PLAN.md`; all others are finished. Stop at every gate and wait for Gotti.
```

  In the second paragraph, keep the first sentence and the last two. Remove the one about finished plans and deleted branches.

- [x] **`AGENTS.md`**, first paragraph, becomes the same pointer. In the second, name all six files in `.claude/agents/`, and say that they were written for the media and anatomy plans, so the current plan wins where they differ. Leave the six files themselves as they are. Keep the third paragraph. Name no tool as the lead in either file.

**Check:** `python3.12 tools/consistency.py && python3.12 test/consistency.py` both pass. `grep -nE "Gemini|Antigravity|expand/anatomy" CLAUDE.md AGENTS.md` finds nothing.

---

## Task 2: the pattern index and filters

**Change** `chapters/anatomy.py` (`INDEX`), `src/ws-anatomy.js` (`reference()` and `widgets.anatomyindex`), `src/anatomy.add.css`, `chapters/ch_file_reference.py` (section `find`), `docs/anatomy/SHEET.md`. **Test** `test/anatomyviz.py`.

### How it works today

- `INDEX(about)` in `chapters/anatomy.py` passes `entries` (135 sheets) and `generalArticles` to the widget `anatomyindex`.
- `packages/anatomy/imhex.json` maps 241 topics, named `Folder/Topic`, to 312 pattern files. All 312 texts are already in the pack `sheets-imhex`, so nothing has to be added to it.
- `pattern(title, name, load, print)` in `src/ws-anatomy.js` draws one pattern with source, licence and download. The loop that loads ImHex files stands inside `reference()`, near line 294.

### Which rows

A topic gets a row if none of its files is shown by a sheet. Compute this when the book is built, from `imhex.json` and `FORMATS`. Do not read `docs/`: `tools/restructure.py` builds old versions without it. The numbers to expect:

| | Sheets | Pattern-only topics |
| --- | ---: | ---: |
| **All** | 135 | 165 |
| Images | 25 | 5 |
| Video | 7 | 5 |
| Sound | 9 | 9 |
| Codecs | 10 | 3 |
| File formats | 88 | 143 |

The sheets add up to 139 because FLAC, MP3, AAC and Ogg count under both Sound and Codecs. The 165 topics hold 230 files: 149 topics have one file, and `Game data/Final Fantasy X` has 28. With the 82 files on sheets, that makes all 312.

### Categories

| Source | Category |
| --- | --- |
| shelves `images#…`, `video#…`, `sound#…`, `codes#…` | Images, Video, Sound, Codecs |
| the group `Codecs` of `sound#sound-files` | Sound and Codecs |
| shelves `file-reference#…` | File formats |
| topic folders `Images`, `Video`, `Audio`, `Compression` | Images, Video, Sound, Codecs |
| every other topic folder | File formats |

### Interface

`INDEX(about)` keeps its signature. The widget receives:

```text
entries:  [{id, name, exts, group, shelf, shelfTitle, cats: ["Sound", "Codecs"]}]
patterns: [{topic: "Audio/APE", folder: "Audio", name: "APE", cat: "Sound", files: ["patterns/…"]}]
```

### Part 2A: the data

- [x] In `INDEX`, build `patterns` and the `cats` of each entry as described above.
- [x] Compare the numbers with the two tables: 135 sheets, 165 topics, 230 files, 312 files together, and each category. A short script is enough; Part 2C puts the numbers into the test.

**Safe to stop here:** the page ignores the new data, and nothing looks different.

### Part 2B: one loader

- [x] Move the ImHex part of `reference()` into a helper, `imhexPattern(path)`, that returns the element from `pattern(…)`. Sheets and index both use it, so there is one loader and one place for the licence text.
- [x] `python3.12 test/anatomyviz.py` still passes after a rebuild. Sheets show their patterns as before.

**Safe to stop here:** nothing looks different.

### Part 2C: buttons, filters and panel

- [x] **Test first.** Add `check_pattern_index(browser, track, errors)` to `test/anatomyviz.py`, call it from `main()`, run it and see it fail. At 1280 and at 390 px it checks:
  1. 135 sheet buttons and 165 pattern buttons. The files on all sheets and all rows together are exactly the 312 in `imhex.json`.
  2. Each filter shows the numbers in the table above. FLAC appears under Sound and under Codecs. Filter and search work together. **All** shows everything again.
  3. Before a pattern is opened, `sheets-imhex` has not been unpacked. After two patterns, it has been unpacked once.
  4. An opened pattern shows its text, path, source link, licence line, **Full licence text** and download button. `Final Fantasy X` lists its 28 files.
  5. Opening a second pattern replaces the first. A search without a match says "No format matches".
  6. When the pack cannot be loaded, a sentence says so, and a sheet still opens. `docs/anatomy/PLAN.md`, section 5, promises that a release without the GPL files works.
  7. Everything works from the keyboard. Filters have `aria-pressed`. Nothing scrolls sideways at 320 px, and no request leaves the page.
- [x] In `widgets.anatomyindex`:
  - six filter buttons (**All** and the five categories) above the list;
  - pattern rows under their own heading, **Pattern only**, grouped by folder;
  - each button named `NAME (ImHex pattern)`, so that it cannot be mistaken for a sheet in `check_index_jumps`;
  - the opened pattern in a panel under the list, with the focus on its title;
  - the count line `135 formats · 165 more as ImHex patterns`.
- [x] The new test passes, and the rest of `test/anatomyviz.py` too.

**If you stop here,** say in the log which of the seven points of the test pass.

### Part 2D: text and a last look

- [x] Text in `#file-reference/find`: one or two sentences that say what a pattern is, that these formats have no byte map and no sample, and that the patterns are GPL-2.0 unless a file names another licence. Keep the words "any of the 135 formats": `check_format_counts_sync` looks for them.
- [x] Bring "The index" in `docs/anatomy/SHEET.md` up to date, with the 8 extra topics.


**Check:** serve `dist/` (see Task 7), then run `test/anatomyviz.py`, `a11y`, `offline`, `links` and `uipolish`; also `python3.12 tools/ui_style.py --check` and `npm test`. `pub.html` must stay under 16,777,216 bytes (it was 15,272,035 in PR #123). Look at the index in light, in dark and at 390 px, and keep the pictures for the pull request.

---

## Task 3: CI rebuilds the Format Explorer pack

`packages/fileanatomy/` makes `src/packs/anatomy.js.gz`. It is a different package from `packages/anatomy/`, and has no `package.json` of its own.

- [x] In the root `package.json`, beside `"anatomy"`: `"fileanatomy": "node packages/fileanatomy/build.mjs"`.
- [x] Run `npm run fileanatomy`. It must print `(unchanged)`, and `git diff --exit-code -- src/packs/anatomy.js.gz` must pass. **If the pack changes, stop and find out why.** Do not commit a new pack without telling Gotti.
- [x] In `.github/workflows/ci.yml`, job `labs`, after "File anatomy packs and placement are up to date":

```yaml
      - name: The Format Explorer pack is up to date
        run: |
          npm run fileanatomy
          git diff --exit-code -- src/packs/anatomy.js.gz
```

- [x] Prove that it can fail: change one string in `packages/fileanatomy/corrections.mjs`, run both commands, see the difference, and undo the change.

---

## Task 4: README, wiki and package documents

Edit the wiki in `docs/wiki/`, never on GitHub. A build of `main` publishes it.

### Part 4A: README

- [x] **`README.md`, table of parts** (the "Focus" text is written by hand, the numbers are generated):
  - Data Representation and Algorithms: add sound, pictures and video, and the reference of 135 file formats.
  - Hardware and Operating Systems: add screens, HDMI and circuits.
  - Networking: add streaming.
- [x] **`README.md`, "What to try first":** one line for File Reference (`#file-reference`): open a sample file and step through its bytes.
- [x] **`README.md`, "License":** the ImHex patterns are GPL-2.0 unless a file names another licence, and the MIT licence does not cover them. Name them in the sentence about `NOTICE.md`.
### Part 4B: wiki

- [x] **`Architecture-Build-and-Testing.md`:**
  - path table: `packages/anatomy/` (sheets of File Reference) and `packages/fileanatomy/` (parsers of the Format Explorer);
  - pack table: `npm run anatomy` writes `src/packs/sheets*.gz` and `packages/anatomy/used.json`; `npm run fileanatomy` writes `src/packs/anatomy.js.gz`;
  - CI table: a row for the job `anatomy` (own sheets match their source, every sheet opens in Chromium).
- [x] **`Security-Ethical-Hacking-and-Wireless.md`:** the bullet "File formats appear three times" is out of date. Add `#file-reference` and the shelves at the ends of `#sound`, `#images`, `#video` and `#codes`.
- [x] **`Authoring-Style-Guide.md`:** add `SHELF(place, about)` and `INDEX(about)` to the table of helpers. Both are in `chapters/anatomy.py`.
### Part 4C: package documents

- [x] **`packages/anatomy/README.md`:** 96 vendored formats and 39 of our own make 135. Add a row for `own/`, written by `tools/anatomy_own/KEY.py`.
- [x] **`docs/anatomy/SHEET.md`**, "Sheets of our own": 40 becomes 39. **`docs/anatomy/coverage.csv`**, row PCAPNG: the `pcap` sheet covers it.

**Check after each part:** `python3.12 tools/sync_docs.py --check`, `python3.12 tools/audit_phase9.py` and `python3.12 tools/consistency.py`.

---

## Task 5: small fixes

Confirm each mistake before you change it. If it is already fixed, note that and go on.

### Part 5A: text and opening pictures

**Text**

- [x] `chapters/ch_found_03_codes.py`, table "Three wrappers around DEFLATE": `2^32` → `2³²`. Say in a few words that `CMF` and `FLG` are the two header bytes, and that Adler-32 is a checksum.
- [x] `chapters/ch_images.py`, near line 273: say in a few words what LZW is.
- [x] `chapters/ch_ref_posters.py`, near line 89: "when a reader drops a matching file" reads as if the file were thrown away. Say that the file is opened in the lab. Near line 102: `2x2` → `2 × 2`.
- [x] `chapters/ch_found_formats.py`, near line 605: `EXIF` → `Exif`.
- [x] **Add `--bind 127.0.0.1`** to the `http.server` commands that the reader is told to run. Without it the folder is visible to everybody on the network:
  - `data/base/js-deeper.json`, near lines 1550 and 1565 (the section itself already uses it);
  - `data/base/dom.json`, near 2075 and 2083; `data/base/web-capstone.json`, near 944; `data/base/system.json`, near 1510;
  - `chapters/ch_itp_03_pcap.py`, near 123; `chapters/ch_http_explore.py`, near 594; `chapters/ch_pr_02_game.py`, near 81.

  **Leave alone:** `fixes` (its subject is two servers on one port), `system.json` near 1435 and `ch_itp_06_inventory.py` (they explain the danger), and every place that only names the module.
- [x] **Powers in prose:** `2^8`, `2^12` and `2^32` → `2⁸`, `2¹²`, `2³²` in `data/base/computers.json` (near 54), `data/base/addressing.json` (477, 1291), `chapters/ch_sec_04_symmetric.py` (491, 518) and `chapters/ch_sec_01_foundations.py` (173, 175; leave `2^(n/2)`). Not in code or program output, such as `ch_sec_03_hashing.py`.
- [x] **Two long dashes in prose:** `chapters/ch_data_03b_stats.py`, near 150, and `chapters/ch_net_02_webproto.py`, near 196. Titles of labs and an empty table cell shown as `—` stay.

**Ledger.** CI compares every exercise and code block with the old book. In the same commit, add these rows to `docs/restructure/ledger.csv`:

```text
js-deeper-ex-modules-over-http-and-why-file-fails,exercise,js-deeper/practice,js-deeper/practice,changed,"Review clean-up: both http.server commands bind to 127.0.0.1"
dom-ex-break-it-on-your-mac-a-script-in-the-head,exercise,dom/practice,dom/practice,changed,"Review clean-up: both http.server commands bind to 127.0.0.1"
15eb9b249a16,code,itp-pcap/real,itp-pcap/real,merged,"Review clean-up: same command, bound to 127.0.0.1"
```

- [x] `python3.12 tools/chapters.py && python3.12 tools/restructure.py check --phase 4` says "nothing is missing". The second review tried the text edits of this part and the sentence of Part 5B with these three rows, and it passed. If it names something else, add a row that says what changed. Never loosen the check.

**Opening pictures, `src/ws-9-art-f.js`**

- [x] `code-hello` shows `roll(3)` and `deliver()`, and `code-loops` shows `roll(3)`. Bit knows neither. Use commands from the two chapters, such as `move()`, `turn_right()` and `say()`. Keep picture and label consistent: `code-loops` says "three lines instead of eight".
- [x] `code-objects` names the robots Bit, Ada and Rex. The text has Bit, **Pip** and **Dot**.
- [x] Run `test/artviz.py` and look at all three pictures, light and dark.

### Part 5B: practice terminal, `src/sim.js`

Seen on 31 December 2026 with Node, in a folder with the files named here:

| Command | Now | Should print |
| --- | --- | --- |
| `nl -ba n.txt` (`a`, empty line, `b`) | nothing | numbers 1, 2 and 3, the empty line included |
| `nl -ba -s': ' n.txt` | ignores both options | the same, with `: ` instead of the tab |
| `uniq -f 1 u.txt` (`1 x`, `2 x`, `3 y`) | `uniq: 1: No such file or directory` | `1 x` and `3 y` |
| `uniq -f 1 -c u.txt` | the same error | the same two lines, with counts 2 and 1 |
| `grep -rn --include='*.log' timeout d` | `illegal option` | only matches in files that end in `.log` |
| `seq 1 9 \| paste - - -` | each line three times | three rows of three numbers |

- [x] Create `test/sim_options.js` on the model of `test/sim_redir.js`, with these six cases and one more: `seq 1 4 | paste - - -` fills the last row with empty columns. See it fail.
- [x] Mend the four commands. Where the fault lies: `nl` declares `a` as an option of its own, so `-ba` never reaches the numbering. `uniq` declares `f` without a value. `grep` has no `include` among its long options, and it needs a value that may be repeated. `paste` reads all of stdin for each `-`, instead of one line in turn.
- [x] Check the exact spacing against macOS or the BSD manual. If you have no Mac, say that it was NOT RUN there.
- [x] Add the test to `ci.yml`, beside "The practice terminal follows redirection order".
- [x] In `data/base/text.json`, section `sim`, remove the sentence part that calls these four missing. Leave the list of commands that really are missing. `pipes/sim` names none of the four and needs no change.

### Part 5C: the timing test, `test/sound.py`

**Do this part first.** It made CI run 440 red on a change that holds only this plan.

**Cause, found on 31 December 2026.** The lab is right: `src/ws-sound.js` makes a buffer of exactly 1.5 s and calls `source.stop(end)`. The recorder in the test joins its blocks of 2,048 samples by `playbackTime`. In Chromium that value wobbles by multiples of 128 samples, and `heard()` (near line 206) takes a jump of 1,024 or more for a silent gap and fills it with zeros. With the processor kept busy, 1 of 70 runs measured 1.523 s although all 33 blocks were there. The 1.506 s in CI is 1.5 s and 256 samples at 44,100 Hz: probably one lost block, filled with 2,304 zeros instead of 2,048.

- [x] In `RECORDER`, count the calls of `onaudioprocess` for each recorder node, silent ones included, and store `count * 2048` in place of `playbackTime`. In `heard()`, fill every gap by that number and remove the threshold of 1,024 and its comment. A lost block can then make a recording shorter, never longer. Rounding the gap to whole blocks is not enough: a wobble of more than 1,024 would add a whole block.
- [x] **Keep the limit of 1.5 s.** 20 runs with the processor kept busy pass, and a lab changed to 1.6 s still fails. In the second review a trial of the counter gave 1.494 to 1.500 s in 110 runs and 1.594 to 1.600 s in 12 runs with a lab of 1.6 s. The old way did not fail in those 110 runs either, so the proof is how the counter works, not the number of runs.
- [x] The rest of `test/sound.py` passes, and the job `browser` that holds `sound` is green in CI.

---

## Task 6: sort the backlog

**Rewrite** `docs/restructure/later.md`. It has 70 rows. Work from top to bottom and push after every 20 rows; until all are sorted, keep the rest in a table **Not sorted yet**.

- [x] Three tables: **Open**, **Done**, **Dropped**. Keep every idea and its source. Open rows get a size (small, medium, large). Done rows name the proof. Dropped rows name the decision.
- [x] Compare every row with the book of today. The review found the following. Confirm each one:

| Row | Probable state |
| --- | --- |
| overlap of `access.log` and `ips.txt`; redirections; picture of `algorithms` | done, the row says so |
| 422 in `http/methods` | done, `data/base/http.json`, near line 796 |
| second exercise in `webproto` | done: five exercises, among them "Read a varint" and "Nine bytes of HTTP/2" |
| `ml-linear` has one exercise | exercises done (five); the project is still open |
| `pr-search` needs The DOM | done, the box says "for the page The DOM" |
| `troubleshoot/netdoctor`: a link to `py-net` | done by the last paragraph of the chapter, if that is enough |
| `xml` and `dom` stay one chapter | dropped, Gotti decided on 24 December 2026 |
| "Common mistakes" was not invented | dropped by ruling, unless Gotti wants the sections |
| pictures of `code-hello`, `code-loops`, `code-objects`; `js-deeper` without `--bind`; four options in `sim.js` | done by Task 5 |
| install lines for `awscli` and `kind` | open, small: no chapter has either |

- [x] Add one row from `docs/media/PLAN.md`, Phase 4: on a very busy machine, the smooth scroll to a result is sometimes lost in the labs of `winad` and `forensics`.
- [x] Add a short list, **Questions for Gotti**:
  - Rule 2 in `CLAUDE.md` allows only `badssl.com` and `toscrape.com` as practice sites. Commands in the book also contact other sites: `developer.apple.com` (`xml/mac`), `example.com` (`capture`, the trace-url project and others), and, found by the second review, `api.github.com`, `github.com`, `raw.githubusercontent.com`, `captive.apple.com`, `www.apple.com`, `rdap.org`, `www.iana.org`, `stat.ripe.net` and `cloudflare.com`. At Gate A, Gotti confirmed that the rule applies only to sites readers practise on and that ordinary one-off requests to these services are allowed. Keep the book commands as written.
  - Gotti deferred choosing the open rows for the next plan.

**Check:** 70 old rows and the new one are all there. Count them.

---

## Task 7: finish the branch, Gate A

### Part 7A: rebuild and test

- [x] Before the merge, bring `docs/ui/BRANCHES.md` up to date: add the 10 branches of Task 8, group 1, with their commits, the 13 tags, and the decision of 31 December 2026 in place of "no remote branches were deleted".
- [x] Rebuild and sync:

```bash
python3.12 tools/chapters.py && python3.12 tools/build.py
python3.12 tools/sync_docs.py
python3.12 tools/consistency.py
git status --short
```

- [x] Commit `dist/` and the generated tables together, as one commit after all sources.
- [ ] Run everything below. Independent suites may run side by side, each with its own port.

```bash
(cd dist && python3.12 -m http.server 8765 >/dev/null 2>&1 &)
npm test
node test/sim_redir.js && node test/sim_options.js
for t in links anatomyviz formatsviz a11y offline navviz uipolish artviz sound; do python3.12 test/$t.py || echo "FAILED $t"; done
python3.12 test/blocks.py file-reference codes images posters formats js-deeper text dom system web-capstone computers addressing itp-pcap httpclient-explore pr-game stats webproto crypto crypto-symmetric
python3.12 test/sources.py && python3.12 test/consistency.py
python3.12 tools/restructure.py check --phase 4 && python3.12 test/restructure.py
python3.12 test/code_pairs.py && python3.12 test/itp_samples.py && python3.12 tools/add_v3_updates.py --check
npm run anatomy && npm run fileanatomy && git diff --exit-code -- src/packs packages/anatomy/used.json
python3.12 tools/lint_ascii.py --quiet && python3.12 tools/ui_style.py --check
```

- [x] Write the result of each suite into the log, so that a second agent repeats only what is missing. After any later change to a source, rebuild and run the suites that it touches again.

### Part 7B: independent review

- [x] A **different** agent or a fresh session compares the new texts with Tasks 2, 4 and 5 (rule 4 in `CLAUDE.md`). Its result goes into `docs/review/review.md`, first line `PASS` or `FIX`.
### Part 7C: pull request

- [x] Push. Update the draft pull request #126. Its text: what changed for a reader, the 165 against 157, points 5 and 6 of section 2, pictures of the index (light, dark, 390 px), tests run, and everything NOT RUN.
- [x] Wait for CI. All jobs must be green, except `prerelease` and `wiki`, which run only on `main`.

> **⛔ Gate A. Stop.** Report to Gotti in one screen:
> 1. the link to the pull request and the CI result;
> 2. how to try the index: `#file-reference/find`;
> 3. the questions from Task 6;
> 4. everything NOT RUN.
>
> Gotti approved the merge after the two Gate A follow-ups and green CI. Gotti will merge the PR himself.

---

## Task 8: old branches

**Only after the merge.** 33 branches go. `main` and any branch not listed here stay. GitHub deletes the branch of this plan by itself when the pull request is merged (a setting of the repository).

- [x] Run `git ls-remote --heads origin` and compare each commit. **If a branch has moved, leave it alone and report it.**

**Group 1: fully merged (10). Delete.**

| Branch | Commit |
| --- | --- |
| `anatomy/research-a` | `daa83f427b1e43317ee2367b2ebc5ae045929ea1` |
| `anatomy/research-b` | `28f609cff656d8c7608372455e70c058e94b0399` |
| `anatomy/research-c` | `7c7ddcc55ab84823aa9a8b673b7524d274536bdb` |
| `anatomy/research-d` | `2fac0d02c4eb6633a9cfe017c76eedf47737696a` |
| `expand/formats-done` | `8f08eaf4706a27e3652b62abd6064d27714a17fb` |
| `media/wave-b` | `0eeb093ed9b0a43177c701a978f1140d46086e32` |
| `media/wave-c` | `a400b521b36afdb14debe94c5f09f4461240be13` |
| `media/wrapup-codex` | `92e7f52b13023ed70f2f5964cdcc8176b208fa87` |
| `media/wrapup-codex-2` | `caccd5a6b6bc043f0b2e8fb25ad55c7c8d3a404b` |
| `media/wrapup-codex-3` | `313ecd7dfba3deff00dc91380c6053d73764a28c` |

**Group 2: unique content (13). Tag first, then delete.**

| Branch | Commit | Holds |
| --- | --- | --- |
| `cursor/step3-captures-f98c` | `e1d08d8f4851989da652c9f4891a0d11aeca7c91` | capture workflow and two C programs |
| `cursor/step4-captures-f98c` | `2b96e6ddbe75da0e721bce0b1b8689b9ee456c12` | capture workflow and EDID script |
| `cursor/foundry-capture-fc86` | `f04750b7a8cafe374a5caa4942b852d4c0b12314` | Foundry capture and scoring |
| `cursor/docker-linux-check-3f50` | `33b50874be4af7d5954cdef9057a10d3bdc72a28` | Docker check on Linux |
| `cursor/wave2-screenshots-fc86` | `c3c98bca92e4360dda4ec9e38ec1994bb40842a7` | pictures in PR #112 |
| `cursor/wave2-cleanup-screenshots` | `a11486e882c2b711d397d893800e1b15282eef85` | pictures in PR #114 |
| `claude/sharp-brahmagupta-cii00z` | `a14943551fccee9861f71118216f4e68f928b61d` | old light and dark app icon |
| `cursor/step3-forensics-f98c` | `c7796d756ce2f227db3dbea48e6defd865940040` | earlier versions of `forensics`; in no pull request |
| `cursor/step3-remal-f98c` | `9b1a170f91e28e4e125e50de63a8868b681d9291` | earlier versions of `remal`; in no pull request |
| `cursor/step3-winad-f98c` | `466b16313892a5543920ad862f9e2bf5d01dfa8c` | earlier versions of `winad`; in no pull request |
| `unit/G02` | `4a35b401f34dc16fd5df39eff33c6d8d91eab6e2` | audit notes; in no pull request |
| `unit/G03` | `96cafab60e8dd2b6785a91bb6ce441f1c3cd147f` | audit notes; in no pull request |
| `unit/G17` | `b4b824b32fd9b78bf976ac1eb1b06e8dc3387a93` | audit notes; in no pull request |

**Group 3: replaced work (10). Delete.** GitHub keeps these commits, because closed pull requests hold them (#55, #57 to #62, #66). Commits are in `docs/ui/BRANCHES.md`, first table: `unit/U02`, `unit/U02b`, `unit/U02c`, `unit/U02d`, `unit/U03`, `unit/U03b`, `unit/U03c`, `claude/phase4-wave1`, `codex/restructure-continuation` and `phase4-pilot`.

- [x] Tag group 2, by commit and not by branch name:

```bash
git fetch origin BRANCH
git tag archive/BRANCH COMMIT
git push origin refs/tags/archive/BRANCH
```

- [x] `git ls-remote --tags origin 'refs/tags/archive/*'` shows all 13 new tags with the right commits (`archive/restructure-notes` was there before). **Only then** delete.
- [x] Delete by full name, one at a time: `git push origin --delete BRANCH`. Never use a wildcard or a loop over "all branches".
- [x] Open PR #112 and PR #114 and check that their pictures still load. They are linked by commit, so the tags should keep them. If not, push the branch again from its tag.

**When resuming:** `git ls-remote` shows which tags and deletions are already done. Do only the rest.

---

## Task 9: release, Gate B

- [x] Wait for the CI run on `main` after the merge. Run 468 published prerelease v4.6.8.
- [x] Download the files and run `shasum -a 256 -c SHA256SUMS.txt` on macOS. Open `CODEX_LMS.html` from disk and try the new index. Check that the wiki on GitHub shows the changes of Task 4.

> **Gate B passed.** Gotti approved promotion of v4.6.8 on 31 December 2026.

After the yes:

- [x] On that release, clear **Set as a pre-release** and tick **Set as the latest release**, or:

```bash
gh api -X PATCH repos/JUPiTER-JVCK/CODEX_LMS/releases/RELEASE_ID -F prerelease=false -f make_latest=true
```

- [x] `https://github.com/JUPiTER-JVCK/CODEX_LMS/releases/latest` opens this build, and the workflow "Publish release files" has not started.
- [x] In the repository description, change 208 to 209 chapters. Nothing else.
- [x] From the new `main`, open a final documents-only pull request on `review/finish` to record the release and close the plan. Stop before merging. That merge makes one more prerelease.

---

## 15. If something goes wrong

| What you see | What to do |
| --- | --- |
| `dist/` differs after an untouched build | Your zlib is different. Use the Python of Task 0 |
| `restructure.py`: "its content has changed" or "is gone and not in the ledger" | Add a row to `docs/restructure/ledger.csv`, see Part 5A. For a warning box, undo the change and ask Gotti |
| "the book of … cannot be read" from `tools/restructure.py` | The clone is shallow. `git fetch --unshallow origin` |
| A test says that the server shows another book | Another checkout has the port. Start your own and set `CODEX_PORT` |
| `tshark` tests fail on your machine | They are written for tshark 4.2 on Ubuntu 24.04. Leave them to CI and write NOT RUN |
| A test fails that you did not touch | Run it on `origin/main`. If it fails there too, report it. Never loosen it |
| You have no right to push tags, delete branches or edit releases | Give Gotti the exact commands and stop |
| A task grows far beyond its description | Leave it out, say why, and add it to `later.md` |

## 16. What was not checked

These were the limits of the initial review. The [log](#log) records later checks.

- The full test suite was not run by hand. CI run 440 ran it on this branch: all jobs passed except the one with `sound`.
- Only some rows of `later.md` were compared with the book. Task 6 checks all of them.
- The chapters were searched for known kinds of mistakes. They were not read from beginning to end.
- Links to other websites were not opened.
- Nothing was looked at on a Mac, an iPhone or in Safari.

## 17. Second review, 31 December 2026

A second reader compared this plan with the repository. It changed no chapter, code or test, only this file.

**Confirmed:** all numbers of Task 2 (135 sheets, 165 topics, 230 and 82 files, every category), the six terminal faults, the mistakes in Part 5A, the 70 rows of `later.md`, all 33 branches and their commits, the releases, the unchanged Format Explorer pack, and `dist/` byte for byte.

**Changed:**

| Before | Now |
| --- | --- |
| The sound test failed once, cause unknown, may be left open | It failed again and blocks Gate A. Cause found. Part 5C comes first |
| Part 5A changed an exercise without a ledger row. CI would have failed, and Part 7A did not run that check | Rows given and tried; the check is in Part 7A |
| Only the `dist` check is red before the end | `anatomy` is red as well from Part 2C on, and the later steps of `classic-site` do not run |
| A machine with another zlib cannot commit `dist/` | Task 0 names a Python that can |
| `--bind`, powers and long dashes mended in one place, or not at all | In every place found |
| 7 branches tagged, 26 deleted without a tag | 13 tagged, 20 deleted without one; the commits of all 20 are in `main` or in a pull request |
| The question on outside sites named two | It names all that were found |
| One agent only | Also a split for several agents |
