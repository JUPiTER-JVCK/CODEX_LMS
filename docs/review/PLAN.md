# CODEX_LMS: repository review and clean-up plan

> **For the coding agent:** you are the lead. Read `CLAUDE.md` first, then do the tasks in order and tick the boxes. Use superpowers:executing-plans. Stop at both gates and wait for Gotti.

## Context

Gotti asked for a review of the repository, branches, README, wiki and plans, to find anything left out, skipped, outdated or disorganised. The review was made on 31 December 2026 at `main` = `3146fbe` (v4.3.8, CI run 438, all jobs green).

**The book is healthy.** No pull request or issue is open, all 209 chapters are released, and the counts in the README and wiki are right. The problems are one feature that was planned but never built, one missing CI check, and records that stopped being updated after each release.

**Goal:** build the missing feature, close the CI gap, and make every plan, document and branch show the real state.

## Findings

| # | Finding | Evidence | Task |
| --- | --- | --- | --- |
| 1 | **Skipped feature.** The File Reference index should also list the pattern-only formats and have five category filters. It has neither. 230 of the 312 shipped ImHex patterns cannot be opened anywhere in the book | `docs/anatomy/SHEET.md`, "The index"; 157 `pattern` rows in `coverage.csv`; `INDEX()` in `chapters/anatomy.py`. No review mentions it | 2 |
| 2 | **Missing CI check.** `docs/formats/PLAN.md` section 5 says CI rebuilds `src/packs/anatomy.js.gz` and compares it. Nothing does | no `fileanatomy` in `ci.yml` or `package.json` | 3 |
| 3 | `CLAUDE.md` and `AGENTS.md` call the finished anatomy plan current, on a branch that no longer exists, and name different leads from the plan | first paragraph of each | 1 |
| 4 | `docs/anatomy/PLAN.md` still says "stopped at Gate 5". It was released in v4.3.8 | PR #123 | 1 |
| 5 | The media, UI, formats and restructure plans have no released status or have boxes never ticked. `docs/expand/PLAN.md` calls the media plan current | 101 open boxes in `docs/restructure/PLAN.md` alone | 1 |
| 6 | `docs/formats/PLAN.md` lists game and 3D formats as open. File Reference shipped them. The Corkami poster choice is still open | its Status | 1 |
| 7 | No page lists the seven plans (this one included) and their state | – | 1 |
| 8 | The wiki omits both anatomy packages, their build commands and the `anatomy` CI job. It says file formats appear in three places | `Architecture-Build-and-Testing.md`, `Security-Ethical-Hacking-and-Wireless.md` | 4 |
| 9 | The README part table leaves out sound, images, video, File Reference, screens, HDMI, circuits and streaming. Its licence section does not mention the GPL-2.0 ImHex patterns | `README.md` lines 36–38 and 79 | 4 |
| 10 | `packages/anatomy/README.md` says 96 formats and omits `own/`. `SHEET.md` and `coverage.csv` still count 40 own sheets. There are 39 | `packages/anatomy/own/` | 4 |
| 11 | `docs/restructure/later.md` mixes finished and open ideas. For example, 422 is in the HTTP table but listed as missing | `data/base/http.json:796` | 5 |
| 12 | Small known mistakes were noted in reviews and left | see Task 5 | 5 |
| 13 | `test/sound.py` failed once on timing (1.506 s, limit 1.501 s) and passed on the second run | body of PR #123 | 5 |
| 14 | 33 old branches. `docs/ui/BRANCHES.md` lists only 23, and its approved clean-up was never done | `git ls-remote --heads origin` | 6 |
| 15 | "Download the latest release" gives v1.5.1. The repository description says 208 chapters | GitHub API | 7 |

## Decisions (Gotti, 31 December 2026)

1. Build the pattern index and the filters.
2. Tag the 7 branches with unique content, then delete all 33 old branches.
3. The build with these fixes becomes the latest release, after his final yes.
4. Triage `later.md` and fix only small, clear errors. Larger content waits for him.

## Global constraints

- Work on `claude/loving-fermi-n3tks3`, from `main`. One draft pull request. **Never merge without Gotti's yes.**
- IDs are permanent. Locked warning boxes do not change. British spelling, and no long dash in text a reader sees.
- Never edit `packages/*/vendor/`, `packages/anatomy/imhex/`, `data/new/` or `dist/` by hand.
- Never weaken a test to make it pass.
- Research, briefs, reviews and `errata.md` are historical records. Do not rewrite them, even where the first line says `FIX`.
- `pub.html` must stay under 16,777,216 bytes (15,272,035 now).
- Commit sources first, then `dist/` and generated tables in a second commit.

## Task 0: baseline

- [ ] `git fetch --unshallow origin` if the clone is shallow; `tools/restructure.py` reads old commits.
- [ ] `npm ci`, then `python3.12 tools/chapters.py && python3.12 tools/build.py`. `git diff --exit-code -- dist` must be empty. If only compressed strings differ, the local zlib is different: do not commit `dist/` from this machine, and tell Gotti.
- [ ] Copy this plan to `docs/review/PLAN.md` and commit.

## Task 1: one true state for every plan

**Create** `docs/README.md`. **Modify** `CLAUDE.md`, `AGENTS.md` and the top of six plans.

- [ ] `docs/README.md`: one table with plan, state, release, and what is still open. Rows:

| Plan | State | Release |
| --- | --- | --- |
| `docs/review/PLAN.md` | current | – |
| `docs/anatomy/PLAN.md` | finished | v4.3.8 (PR #123) |
| `docs/formats/PLAN.md` | finished | v4.1.6 and v4.1.9 (PRs #124, #125) |
| `docs/media/PLAN.md` | finished | v3.9.4 (PR #121) |
| `docs/ui/PLAN.md` | finished, except section 8 | v3.5.4 to v3.6.7 (PRs #116 to #120) |
| `docs/expand/PLAN.md` | finished | v3.1.4, v3.3.3, v3.4.5 |
| `docs/restructure/PLAN.md` | finished | v2.4.3 (PR #83) |

- [ ] Below the table, a list **Waiting for Gotti**:
  - Corkami posters: 46 names are not in `data/posters/list.txt`.
  - E129, the Safari check of the cookie presets, and the Stanford link in `pr-search`.
  - Safari and iPhone checks S1 to S9, and File Reference on a real iPhone.
  - Mac output still marked NOT RUN in `sound`, `images`, `video`, `streaming` and `ble`. Search each chapter and list the exact commands.
- [ ] Each finished plan gets a **Status** line at the top with its release. Where boxes are unticked, add: "Boxes were not ticked during the work; the release is the record." Do not tick old boxes yourself.
- [ ] `docs/anatomy/PLAN.md`: replace the long Status and mark Gate 5 as passed. `docs/formats/PLAN.md`: move game and 3D formats out of "Still open" (now in `#file-reference`), and mark section 9 as a historical message. `docs/expand/PLAN.md`: point at `docs/README.md`, not at the media plan.
- [ ] `docs/restructure/PLAN.md`: change only the top. `test/consistency.py` reads its `| M… |` rows.
- [ ] `CLAUDE.md` (first two paragraphs) and `AGENTS.md`: point at `docs/README.md` for the state of all plans and at `docs/review/PLAN.md` as current. Name no tool as lead. Keep every rule. In `AGENTS.md`, keep the instruction to read your role file, for all six files in `.claude/agents/`.
- [ ] Verify: `python3.12 tools/consistency.py && python3.12 test/consistency.py`.

## Task 2: the pattern index and filters

**Modify** `chapters/anatomy.py`, `src/ws-anatomy.js`, `src/anatomy.add.css`, `chapters/ch_file_reference.py`, `docs/anatomy/SHEET.md`. **Test** `test/anatomyviz.py`.

**Which rows:** every topic in `packages/anatomy/imhex.json` whose files no sheet shows. That is **165 topics**: the 157 marked `pattern`, plus 8 whose pattern would otherwise stay unreachable (ZLIB, CHM, DOS MZ, NE, NRO, PEF, IP and Ethernet, PCAPNG). Compute them at build time from `imhex.json` and `FORMATS`. Do not read `docs/`, because `tools/restructure.py` builds without it.

**Interfaces**

- `INDEX(about)` keeps its signature. Each entry gains `cats`, a list. The widget gains `patterns: [{topic, name, folder, cat, files}]`.
- Categories are `Images`, `Video`, `Codecs`, `Sound`, `File formats`:

| Source | Category |
| --- | --- |
| shelves `images#…`, `video#…`, `sound#…`, `codes#…` | Images, Video, Sound, Codecs |
| group `Codecs` of `sound#sound-files` | Sound **and** Codecs |
| shelves `file-reference#…` | File formats |
| topic folders `Images`, `Video`, `Audio`, `Compression` | Images, Video, Sound, Codecs |
| every other topic folder | File formats |

- [ ] Write `check_pattern_index(browser, track, errors)` in `test/anatomyviz.py`, call it from `main()`, and see it fail. At 1280 and 390 px it asserts:
  - 135 sheet buttons and 165 pattern buttons. The files behind the sheets and patterns together equal all 312.
  - Each filter shows exactly the entries of its category. FLAC appears under both Sound and Codecs. Filter and search work together, and **All** resets the filter.
  - `sheets-imhex` is not unpacked until a pattern is opened, and then only once. No request leaves the page.
  - Opening a pattern shows its text, path, source link, licence line, full licence button and download. One topic with several files lists all of them.
  - Opening a second pattern replaces the first. A search without a match shows the existing "No format matches" sentence.
  - If the ImHex pack is missing, a sentence appears and sheets still open. `docs/anatomy/PLAN.md` section 5 promises this.
  - Everything works by keyboard, filters have `aria-pressed`, and nothing scrolls sideways at 320 px.
- [ ] Move the ImHex loading in `reference()` (`src/ws-anatomy.js:294–310`) into one helper, `imhexPattern(path)`, which returns the `pattern(...)` element. Sheets and the index both use it.
- [ ] In `widgets.anatomyindex`, add the filter buttons above the list, and the pattern rows under their own heading, "Pattern only", grouped by folder. A pattern button is named `NAME (ImHex pattern)`, so it never collides with a sheet in `check_index_jumps`. The pattern opens in a panel below the list.
- [ ] Count line: `135 formats · 165 more as ImHex patterns`. Keep the wording "any of the 135 formats", which `check_format_counts_sync` tests.
- [ ] Extend the paragraph and `about` text of `#file-reference/find`: say in one or two sentences what a pattern is, that these formats have no byte map or sample, and that the text is GPL-2.0 unless a file names another licence.
- [ ] Update "The index" in `SHEET.md` to match what was built, including the 8 extra topics.
- [ ] Verify: `test/anatomyviz.py`, `a11y`, `offline`, `links`, `uipolish`, `python3.12 tools/ui_style.py --check`, `npm test`, and the size of `pub.html`. Look at it in light, dark and at 390 px.

## Task 3: CI rebuilds the Format Explorer pack

**Modify** `package.json` and `.github/workflows/ci.yml` (job `labs`).

- [ ] Add the script `"fileanatomy": "node packages/fileanatomy/build.mjs"`.
- [ ] Run it once locally. `src/packs/anatomy.js.gz` must not change. If it does, stop, find out why, and report before committing a new pack.
- [ ] Add a step beside "File anatomy packs and placement are up to date": `npm run fileanatomy`, then `git diff --exit-code -- src/packs/anatomy.js.gz`.
- [ ] Prove that the check can fail: change one string in `corrections.mjs` locally, see the diff, and revert it.

## Task 4: README, wiki and package documents

- [ ] `README.md`, part table: **Data Representation** adds sound, images, video and a reference of 135 file formats. **Hardware** adds screens, HDMI and circuits. **Networking** adds streaming.
- [ ] `README.md`, "What to try first": one line for `#file-reference`. Licence section: the ImHex patterns are GPL-2.0 and the MIT licence does not cover them.
- [ ] Wiki `Architecture-Build-and-Testing.md`: add `packages/anatomy/` and `packages/fileanatomy/` to the path table, `npm run anatomy` and `npm run fileanatomy` to the pack table, and the job `anatomy` to the CI table.
- [ ] Wiki `Security-Ethical-Hacking-and-Wireless.md`: correct the "File formats" bullet, and add `#file-reference` and the shelves in sound, images, video and codes.
- [ ] Wiki `Authoring-Style-Guide.md`: add `SHELF(place, about)` and `INDEX(about)` to the helper table.
- [ ] `packages/anatomy/README.md`: 96 vendored + 39 own = 135 formats, and a row for `own/` (written by `tools/anatomy_own/KEY.py`). `SHEET.md`: 40 → 39 own sheets. `coverage.csv`: say in the PCAPNG row that the `pcap` sheet covers it.
- [ ] Verify: `python3.12 tools/sync_docs.py --check`, `python3.12 tools/audit_phase9.py`, `python3.12 tools/consistency.py`.

## Task 5: backlog and small fixes

- [ ] Rewrite `docs/restructure/later.md` with a **State** column: `done` (name the place that proves it), `open`, or `dropped` (name the decision). Check every row in the current book. Keep every row. Put the open rows first, grouped by small, medium and large.
- [ ] Add open items that stand only in reviews: smooth scrolling sometimes lost in the labs of `winad` and `forensics` on a busy machine (`docs/media/PLAN.md`, Phase 4).
- [ ] Flag for Gotti: `xml/mac` fetches from `developer.apple.com` and `capture` from `example.com`. Rule 2 in `CLAUDE.md` allows only two practice sites. Change neither.
- [ ] Fix only these. Confirm each mistake first, and skip any already fixed:

| Place | Fix |
| --- | --- |
| `chapters/ch_found_03_codes.py:89–90` | `2^32` → `2³²`; say in a few words what `CMF`, `FLG` and Adler-32 are |
| `chapters/ch_images.py:273` | explain LZW in a few words |
| `chapters/ch_ref_posters.py:89, 102` | "drops a matching file" → clear wording; `2x2` → `2 × 2` |
| `chapters/ch_found_formats.py:605` | `EXIF` → `Exif` |
| `src/ws-9-art-f.js:11, 31, 59` | opening pictures use only commands Bit knows, and the robots of the text (Bit, Pip, Dot) |
| `src/sim.js` | `nl -ba`, `uniq -f 1`, `grep --include` and `paste - - -` behave as on macOS. Write a failing test for each first, following `test/sim_redir.js`, and run it in CI. Then correct the paragraphs in `pipes/sim` and `text/sim` |

- [ ] `test/sound.py:255`: find out why the recording can be 5 ms too long. Measure the sound that the lab schedules, not the time the browser takes. Keep the 1.5 s limit. If that needs a looser limit, stop and ask.
- [ ] A different agent compares the changed text with this plan (rule 4 in `CLAUDE.md`).

## Finish the branch

- [ ] Rebuild, run `tools/sync_docs.py`, and commit `dist/`. Run `python3.12 tools/study_times.py --write` only if a stated time no longer matches.
- [ ] Run the suites named above, plus `navviz`, `formatsviz`, `artviz` and `test/blocks.py` for each changed chapter. Run independent suites side by side, each with its own `CODEX_PORT`.
- [ ] Push and open a draft pull request with screenshots of the new index in light, dark and at 390 px, and a list of everything not run.

> **⛔ Gate A.** Green CI, then stop. Gotti reads the index, `docs/README.md` and the open rows of `later.md`. Merge only after his yes.

## Task 6: branches (after the merge)

- [ ] Compare every branch with its recorded commit again. If one has moved or is new, leave it alone and report it.
- [ ] Before the pull request is merged, add the 10 merged branches to `docs/ui/BRANCHES.md`: `anatomy/research-a` to `-d`, `expand/formats-done`, `media/wave-b`, `media/wave-c`, `media/wrapup-codex`, `-2` and `-3`. Record the decision and the date.
- [ ] Tag these 7 at their recorded commits as `archive/BRANCH` and push the tags:
  - `cursor/step3-captures-f98c`, `cursor/step4-captures-f98c`, `cursor/foundry-capture-fc86`, `cursor/docker-linux-check-3f50`
  - `cursor/wave2-screenshots-fc86`, `cursor/wave2-cleanup-screenshots`
  - `claude/sharp-brahmagupta-cii00z`
- [ ] Check with `git ls-remote --tags origin` that all 7 tags exist. Only then delete the 33 branches, one by one by name. Never use a pattern.
- [ ] Check that the pictures in PRs #112 and #114 still load. They link to commits `c3c98bc` and `a11486e`. If one fails, restore that branch from its tag.

## Task 7: release and repository page (after the merge)

- [ ] Wait for the CI run on `main`. Its prerelease gets the run number as its version. Never choose a version by hand.
- [ ] Check that the prerelease has all files, that `SHA256SUMS.txt` matches, and that the wiki shows the changes of Task 4.

> **⛔ Gate B.** Give Gotti the link to the prerelease and stop. After his yes:

- [ ] Clear the prerelease flag and mark that build as latest. Check that `/releases/latest` opens it and that no second release workflow started.
- [ ] Change 208 to 209 chapters in the repository description, and nothing else.
- [ ] In a small follow-up pull request, set this plan to finished in `docs/README.md`, with its release number.

## Verification, end to end

1. Open the built book from disk with the network off. In `#file-reference/find`, choose **Sound**, open FLAC, go back, choose **File formats**, and open one pattern-only format.
2. A new reader of `CLAUDE.md` reaches the right current plan in one click.
3. `git ls-remote --heads origin` shows `main` and only branches still in use.
4. The README download link opens the new build.

## Not checked in this review

The full test suite was not run again: CI run 438 passed on this exact commit. Of the roughly 70 rows in `later.md`, only a sample was compared with the book, so Task 5 checks all of them.
