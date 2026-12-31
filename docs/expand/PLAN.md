# CODEX_LMS expansion plan

> **Status:** finished, released in v3.4.5 on 27 December 2026. The state of all plans is in [docs/README.md](../README.md).

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

Work happens in four steps. Stop at every gate and wait for Gotti. A separate research agent writes the briefs.

Steps 1 to 4 are released, and the whole expansion plan is finished. Step 4 Wave 1 was released as v3.3.3 from `8f56569` (198 chapters). Step 4 Wave 2 was released as v3.4.5 from `main` at `b2e573d` (202 chapters). The first UI polish plan is also finished and released (v3.5.2).

The restructure, the expansion and the first UI plan are finished, and `restructure/v2`, `expand/v3` and `expand/v4` no longer exist. See [docs/README.md](../README.md) for the current plan and the state of all finished plans. The rules on permanent IDs, locked warning boxes, practice sites and independent review still apply. Those rules, the build and the tests are in `CLAUDE.md`. The text rules are in `docs/restructure/STYLE.md`. Ideas that were left for later are in `docs/restructure/later.md`.

Nobody merges into `main` or publishes a release without Gotti's explicit approval.

## File ownership

| Path | Who edits it | Notes |
| --- | --- | --- |
| `dist/` | Lead only | Rebuild after merges. Never merge `dist/` by hand. |
| `data/parts.json` | Lead only | Part order and titles. |
| `data/placements.json` | Lead only | Chapter order, added blocks and captions. |
| `data/redirects.json` | Lead only | Old links and old IDs. |
| `data/part_openers.json` | Lead only | Part opening text. |
| `src/engine.js` | Lead only | Page engine and saved progress. Work agents send the exact change. |
| `src/style.css` | Lead only | Base stylesheet. A new feature may add its own `src/*.add.css`. |
| `CLAUDE.md` | Lead only | |
| `AGENTS.md` | Lead only | Points at `CLAUDE.md`. |
| `README.md` and `docs/wiki/` generated tables | Lead only | Written by `tools/sync_docs.py`. |
| `docs/expand/PLAN.md` | Lead only | |
| `docs/expand/research/` | Lead copies approved briefs | Do not merge the research pull requests. |
| `docs/expand/plans/` | Lead | Build plan for a chapter that has a brief. Shown to Gotti before that chapter is built. |
| `docs/expand/outlines/` | Step 1 outline agent | Outlines only. No chapter text for `hardware`. |
| `chapters/`, `data/base/`, `data/book.json` | The work agent named for that chapter or file | New IDs only. Existing IDs stay. |
| `apps/tui/`, `apple/` | The work agent for a reader change | Must still open old saves. |
| Other `src/` files | The work agent for that feature | New interface features go in their own files. |

## Research briefs

Approved and copied onto `expand/v3`, without merging their pull requests:

- `docs/expand/research/docker.md` and `docker-checks.py` from `cursor/docker-research-brief-1f56` (PR #85)
- `docs/expand/research/hw-embedded.md` and `hw-embedded-checks.py` from `cursor/hw-embedded-research-brief-1f56` (PR #86)
- `docs/expand/research/win-ad.md` and `win-ad-checks.py` from `cursor/win-ad-research-brief-1f56` (PR #87)
- `docs/expand/research/re-malware.md` and `re-malware-checks.py` from `cursor/re-malware-research-brief-1f56` (PR #88)
- `docs/expand/research/forensics.md` and `forensics-checks.py` from `cursor/forensics-research-brief-1f56` (PR #89)

Those pull requests stay unmerged.

Approved for Step 4 and copied onto `expand/v4`, without merging their pull requests:

- `docs/expand/research/docker.md` and `docker-checks.py` from `cursor/docker-research-brief-1f56` (PR #85). These files were already on `main` and match that pull request.
- `docs/expand/research/cloud.md` and `cloud-checks.py` from `cursor/cloud-research-brief-1f56` (PR #90)
- `docs/expand/research/devtools.md` and `devtools-checks.py` from `cursor/devtools-research-brief-1f56` (PR #91)
- `docs/expand/research/hdmi.md` and `hdmi-checks.py` from `cursor/hdmi-research-brief-1f56` (PR #92)
- `docs/expand/research/aws.md` and `aws-checks.py` from `cursor/aws-research-brief-1f56` (PR #95)
- `docs/expand/research/gcp.md` and `gcp-checks.py` from `cursor/gcp-research-brief-1f56` (PR #96)
- `docs/expand/research/foundry.md` and `foundry-checks.py` from `cursor/foundry-research-brief-1f56` (PR #97)
- `docs/expand/research/cloudflare.md` and `cloudflare-checks.py` from `cursor/cloudflare-research-brief-1f56` (PR #98)

Those pull requests stay unmerged. Before coding a Step 4 chapter, write `docs/expand/plans/NAME.md` and wait for Gotti.

Chapters 2C, 3A, 3B, 3C and all of Step 4 need an approved brief. Briefs are unverified: check key claims against the linked sources and run every command that can be run. Before coding such a chapter, write `docs/expand/plans/NAME.md` and wait for Gotti.

Chapters 2C, 3A, 3B and 3C must measure 160 to 180 minutes with the formula in `tools/restructure.py`, and have at least 7 working labs and its project. A Step 4 chapter may measure 120 to 180 minutes. Never add text to reach a number. If a chapter runs over 180, propose a split.

## Step 1: foundation and fixes

Lead first: `expand/v3` from `main`, this plan, `CLAUDE.md` and `AGENTS.md`.

Then, in parallel:

| Task | Work | Practice target |
| --- | --- | --- |
| 1A | Export and import of saved progress in the web book. Validate, preview, never overwrite without asking. Optional completion dates. Web, terminal and Apple readers keep the new field and still open old saves. The lead applies the `engine.js` changes. | |
| 1B | `access.log` and `ips.txt` in `data/book.json` share no addresses. Fix the data so the comparisons and exercises give useful answers, then update every affected output, solution and test. | |
| 1C | Practice in `crypto-collisions`, `crypto-modern`, `sec-privacy`, `tls`. | At least 5 practice items each. |
| 1D | Practice in `sql-analytics`, `db-engine`, `stats`, `data-stream`, `ml-linear`. | At least 5 practice items each. |
| 1E | Practice in `sec-memory`, `webproto`, `ai-images`, `computers`. | At least 5 practice items each. |
| 1F | Outlines only: `c-memory`, `ml-maths`, and the empty `hardware` chapter. Gotti writes `hardware`. Do not write its text. | |

A practice item is an exercise, a checkpoint, or a project, as the Practice section of the chapter counts them. Each new exercise needs a starter that fails, a solution that passes, and a hint that does not give the answer away. Existing IDs stay. New IDs are never reused.

GATE 1: show the pull request, the CI result, the saved-progress format and all outlines. Stop.

## Step 2: core chapters and interface

Start only after Gate 1 is approved.

| Task | Work |
| --- | --- |
| 2A | Chapter `c-memory`, from the Step 1 outline. No brief needed. |
| 2B | Chapter `ml-maths`, from the Step 1 outline, placed before `ml-linear`. No brief needed. |
| 2C | Chapter `hw-embedded`, from its brief, after a build plan Gotti has approved. |
| 2D | Review queue and Practice Hub. |
| 2E | Learning paths. |
| 2F | Notes and bookmarks, included in export. |
| 2G | Search that tolerates small typos, and the phone search placeholder. |

GATE 2: show the pull request, the CI result, and light, dark and phone screenshots of each interface change. Stop.

## Step 3: advanced chapters, full test and release

Released as prerelease v3.1.4 from `main` at `6ecac82`. That prerelease stays a prerelease until Gotti marks a release as latest. The notes below are the record of the step.

Start only after Gate 2 is approved. 3A, 3B and 3C each need an approved brief and a build plan. Gate 2 was approved on 26 December 2026, and the three build plans were approved the same day.

| Task | Work |
| --- | --- |
| 3A | Chapter `win-ad`, from its brief and `docs/expand/plans/win-ad.md`. |
| 3B | Chapter `re-malware`, from its brief and `docs/expand/plans/re-malware.md`. |
| 3C | Chapter `forensics`, from its brief and `docs/expand/plans/forensics.md`. |
| 3D | Accessibility and devices: keyboard only, screen reader labels, contrast, reduced motion, 200% zoom, and phone, tablet and desktop widths in Chromium and WebKit. Start on the Step 2 pages, then repeat for the new chapters. |
| 3E | Upgrade: load saved progress made in v1.5.1 and v2.4.6 into the new build. Nothing may be lost in the web or terminal reader. Start now. |
| 3F | Final review, after 3A to 3E. Two reviewers who did not build the chapters read them as new readers. Fix what they find, then update the README, wiki, counts and Welcome hours. |

Captures for 3A, 3B and 3C run on GitHub-hosted runners from a branch that is never merged into `expand/v3` or `main`. Publish only the filtered results.

GATE 3: show the pull request into `expand/v3`, the CI result, reader findings and everything not tested. Stop. Only after Gotti approves, open the final pull request from `expand/v3` into `main`, and wait for a second approval before merging.

## Step 4: cloud, Docker, HDMI and developer tools

A Step 4 chapter may measure 120 to 180 minutes with the formula in `tools/restructure.py`. Never add text to reach a number.

Wave 1 is released: `docker`, `cloud`, `devtools` and `hdmi`, in v3.3.3 from `main` at `8f56569`. Gotti approved the four Wave 1 plans on 26 December 2026, with the changes in that approval. `docker` is a new chapter after `#containers` and before `#cloud`. `hdmi` is a new chapter after `#hardware`. The HDMI ID is `hdmi`. DisplayPort gets one sentence and no lesson (replaced on 27 December 2026: `docs/media/PLAN.md` gives it a section). `cloud` and `devtools` keep every existing ID. Do not write the `hardware` chapter.

Wave 2 is released: `aws`, `gcp`, `cloudflare` and `foundry`, in v3.4.5 from `main` at `b2e573d` (202 chapters). Step 4 and the whole expansion plan are finished. All four briefs were approved, in PRs #95 to #98; those research pull requests, PRs #85 to #92, and the capture branches stay unmerged. Gotti approved the four plans on 26 December 2026, with the corrections in that approval. The plans are `docs/expand/plans/aws.md`, `gcp.md`, `foundry.md` and `cloudflare.md`.

Approved reading order: `aws`, `gcp` and `cloudflare` after `#cloud` and before `#terraform`; `foundry` after `#ai-evals` and before `#ai-security`. With the four chapters released on `main`, the book has 202 chapters. Permanent IDs stay.

The rules below apply to every new chapter and to every expanded chapter in this step.

GATE 4: show the draft pull request, the CI result, measured time per chapter, lab screenshots, and everything not run. Stop.

## Rules from Step 3, for every new chapter

1. Labs show the evidence and hide only the answer. Text outside a lab is always visible.
2. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names.
3. Accept reasonable answers: letter case, common names and paths. A wrong answer says which box is wrong and where to look.
4. Every download works from `file://` and keeps its exact name and hash. Store large files compressed only.
5. Never invent output. Run it, or mark it NOT RUN.
6. No filler. Put sources and "read on" dates in one place at the end.
7. When you add a chapter, update in the same commit: the target order in `BLUEPRINT.md`, the ledger, the chapter count in the Apple test, the item count in `test/navviz.py`, closing links and glossary homes.
8. Tests must not depend on random values.
9. Run every step of the classic-site job locally before pushing.
10. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value.

## Rules learned in Wave 1

These ten rules apply to every Wave 2 chapter. Where a Step 3 rule and a Wave 1 rule both speak, follow the Wave 1 rule.

1. Every file a project names can be downloaded from the book. Before the chapter is reported, do each project from the built book, start to finish, using only those downloads.
2. Every lab control changes the evidence. A control shows its result at once. The question asks what that result means in a new case. The text just above the lab does not give that answer away. A prediction lab may keep its result until Check.
3. Typed boxes are only for numbers, checksums and short names. Everything else is a choice. Check that exactly one option is right. Accept sensible rounding and common names.
4. Wrong-answer messages are plain English. They say where to look, not the answer.
5. Teach before you test.
6. Define a term only if no earlier chapter teaches it and the paragraph needs it. Define it once, inside the sentence that uses it.
7. No notes about the writing in the reader's text.
8. A name that must be unique uses `YOURNAME`.
9. Use one fresh reader per chapter. Ask only where they got stuck, not for every unknown term.
10. 120 to 180 minutes per chapter. The briefs say 162 minutes and 12,000 words. That is not a target. Never add text to reach a number.

## Rules learned for Wave 2

These rules apply to every Wave 2 chapter, together with the Wave 1 rules above.

1. A lab control shows its result at once. The question asks what that result means in a new case.
2. Vary the position of the right answer in the labs and in the checkpoint, in a fixed order.
3. Every platform chapter shows real commands and their recorded output.
4. Look at every picture in a screenshot, light and dark, before you report.

## Saved progress, Step 1

The readers store one JSON object. Existing fields stay:

- `vals`: placeholder values
- `done`: practice IDs. An item is done when its value is present and not `false`.
- `theme`, `last`, and on the web `open`

Step 1 adds one optional field, `completed`: an object from practice ID to the date the item was first marked done, as `YYYY-MM-DD`. Old saves without `completed` still open. Marking an item done does not depend on `completed`. Unmarking an item leaves any earlier date in place, so a later review can still see that the item was finished once.

Items already done in an old save have no completion date. Readers leave that date empty. They do not invent one.

Every reader keeps fields it does not know. Load, save, export and import must write those fields back.

Export writes a format version, `format`, as a whole number. The current format is `1`. A file with no `format` is accepted. A file whose `format` is newer than the reader is refused with a clear message, and nothing is written.

Import validates the file, shows a preview, and writes nothing until the reader chooses one of two actions:

- **Merge** adds finished items from the file. It never unmarks an item that is already finished. It keeps values the reader has already set, and fills in only values that are still empty.
- **Replace** writes the file over the current progress.

The preview shows what merge would change and what replace would change. A bad file changes nothing.

These optional fields are reserved. Step 1 does not build them:

- `reviews`: an object from practice ID to `{ "last": "YYYY-MM-DD", "due": "YYYY-MM-DD", "count": number }`
- `notes` and `bookmarks`, reserved for task 2F
