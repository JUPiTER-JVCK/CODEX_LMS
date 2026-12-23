# Restructure progress

Updated 2026-12-23 UTC by the Codex lead. The lead owns this file and the shared files in [CLAUDE.md](../../CLAUDE.md). Use [PLAN](PLAN.md) with [BLUEPRINT](BLUEPRINT.md) §§2–7 overriding the original order, consolidation map and wave table. Keep [STATUS](STATUS.md) as the gate summary.

## Phase 4, wave 1

Updated 2026-12-23 by the Claude lead of `claude/phase4-wave1`, which starts from 8918d28 (#55 with wave 1 of Phase 3). Gotti's direction, 22:42 UTC: "phase 3 is being completed by another agent, i want you to continue phase 4 that is in draft". Gate 4 has no answer yet; this wave follows STYLE.md as drafted.

| Unit | Chapters | Edit | Second reader answered | Changed claims |
| --- | --- | --- | --- | --- |
| U02b | computers, zsh-basics | b367460, 7dc8386, 36a80f7 | 57e5991 | [U02b](changes/U02b.md) |
| U02c | pipes, text | dd3e72e, aea3574 | 35841dd | [U02c](changes/U02c.md) |
| U02d | scripting | 1f410d1, a0f5f23 | 2e85ff6 | [U02d](changes/U02d.md) |
| U03b | code-decide, code-loops, code-funcs | 9f30a31, 197db16 | dab0ea3 | [U03b](changes/U03b.md) |
| U03c | code-lists, code-dicts, code-objects | b6d1536, 01d9802 | 2daf5b0 | [U03c](changes/U03c.md) |

Lead: 14 ledger rows from the notes, 176 rows for prose rewritten in place (so the Phase 3 check in CI stays clean), E340 to E348 in errata.md, 13 lines in later.md, Welcome map and times by `add_v3_updates.py`, dist rebuilt.

Checks on the integrated branch: `check --phase 3` nothing missing; `check --phase 4` 230 findings, the same as at 8918d28; test/sources.py, test/code_pairs.py (70 pairs), test/restructure.py, sync_docs --check pass; consistency.py passes except M11, which needs `npm ci`. Not run here: test/blocks.py and the browser tests (no Playwright browser can be downloaded in this environment) and every zsh example (no zsh). CI runs the browser tests.

Waiting for Gotti: Gate 4; E060 has proposed words for its locked box in changes/U03b.md; a zsh run of the `scripting` trap fixes (E002, E003) on a Mac.

Next waves, in reading order: code-debug and code-capstone, thinking and github (U04), then the Python chapters that Phase 3 no longer touches.

## Gate 4 handoff

[PR #55](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/55) is open into restructure/v2. No merge performed. Next task for the lead is to collect Gotti’s explicit review of the shape and voice in the browser at `#files`, `#code-hello`, `#code-vars` and the claims below. Review the latest PR checks. Apply corrections to the pilots and STYLE.md, rerun affected tests and record the decision here. Do not start 4.4 before approval. Do not infer permission to merge. Reconcile any remaining PR work before opening another integration PR.

| Unit | Shape, edit and review | Changed claims |
| --- | --- | --- |
| unit/U02 files | aa9d3e2, d606af9, notes a29dd16, review fix 7f774b1, integration cceacd0 | [U02](changes/U02.md) |
| unit/U03 code-hello and code-vars | 0466b4f, ffdc089, review fix 8404b0f, integration b1b31d7 | [U03](changes/U03.md) |

49b835f rebuilt dist and recorded the claims and ledger. E046, E047, the code-hello portion of E057, E058 and E059 addressed under Q6. Leave E057 in code-capstone for its unit. E048 requires macOS evidence. E045 is proposed only in locked-changes.md (73d948d). Neither the files nor wifi box has an answer. No warning wording changed.

## Resume here

Integration is `origin/restructure/v2` at 0e603b6. The lead branch is `codex/restructure-continuation`. The only extra commit on `claude/wonderful-newton-kegzrp` was 89f3688, recovered as 08b45fc (E334, no change to the CA project). The other divergent head `claude/sharp-brahmagupta-cii00z` belongs to the old icon work. No open PRs at takeover. Both main and backup/pre-restructure point to 2cefb87. Leave both untouched.

**Direction change, 2026-12-23** — Gotti instructed “no start at phase 4”. 4.1 and 4.2 are implemented. 4.3 is ready for review. **STOP at Gate 4.** No further cross-chapter moves. Phase 3 is incomplete. The phase3.json snapshot records the actual cutoff at 08b45fc for loss detection, not completion of 3.5. The Phase 4 check already reports 234 repeated terms before editing. Preserve that evidence and compare new findings separately. Do not suppress the check.

The Codex lead owns web, build, validation and coordination. Pilot delivered terminal features (92249ea). Audit and g02 drafted and cross-reviewed the 18 part openers (42f54b3). STYLE draft 38a4e22. Pilot editors were audit on unit/U02 (files) and g02 on unit/U03 (code-hello and code-vars). Pilot reviewed both units as independent reader. No active unit assignments. The following Phase 3 assignments are closed and deferred. No chapter changes were made.

| Unit | Scope from Blueprint §7 | Assignment and state |
| --- | --- | --- |
| G02 | C4, C7–9, C25, C37 MAC | unit/G02 inventory 4a35b40 |
| G03 | C2, C24, C33–34 | unit/G03 inventory 96cafab. Carry E069 from G01 |
| G17 | C27–29 | unit/G17 inventory b4b824b |
| G09 | C14, C44 envelope and sharing, C46 hashing | Unassigned |
| G10 | C15–16 and S3 | Unassigned. Keep both warning copies pending decision |
| G13 | C19–20, C23, C45 | Unassigned. Preserve the unique RF warning |
| Wave 2 | G04–06, G11, G16, G18 | Pending wave 1 |
| Wave 3 | G07–08, G12, G14–15, G19–20 | Pending wave 2 |

Use isolated unit worktrees based on 08b45fc for the first three inventories. Verify ancestry, run python3.12 tools/chapters.py, use separate CODEX_PORT values and run `python3.12 tools/restructure.py unit-check unit/G02 --base 08b45fc` (substitute unit). Updating chapter references beyond a unit belongs in its notes for lead integration. Recheck remote heads and open PRs before assigning work.

## Evidence and remaining tasks

| Phase | Evidence and disposition |
| --- | --- |
| 0 · [#51](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/51) 42ea202 | 0.1 backup and clean build, 0.2 snapshot and checks e6021ae, 0.3 chapter extraction 4e81b65, 0.4 test isolation a38b383 delivered. 0.5 consistency tooling delivered. See external baseline below. |
| 1 · [#52](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/52) a534d14 | 1.1 U06 pilot 8b15fdb and 34 audit records covering 2,006 sections of 187 chapters. 1.2–1.3 proposal and map review by 18 sceptics. 1.4 time formula 5543b67. 1.5 blueprint aeab5a2. Complete. |
| 2 · [#53](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/53) b3f5d80 | 2.1–2.2 order and consumers b6b0a5b. 2.3 transitions through e2c4ae4. 2.4 secondary listings and project boxes. 2.5 collapsible parts and navigation tests. Complete in one PR. See STATUS for exceptions and transition follow-ups. |
| 3 · [#54](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/54) 0e603b6 | 3.1 redirects 5ba2fc0. 3.2 G01 C1/C30 through 7506b15, 39 ledger rows and 38 redirects reconciled. 3.3 deferred above. C21 rejected. 3.4 pending within G10 (S3), G18 (S1/S4/S6), G19 (S2). 3.5 C22 and terms including branch (Git) deferred, early snapshot above. |
| 4 | 4.1 reader features built, 4.2 STYLE drafted, 4.3 files/code-hello/code-vars pilot and claims ready for review, Gate 4, 4.4 remaining units in waves. Include Q5–8 and G01 headings. |
| 5 | Pending. Match links, saved progress, readers, README, wiki and leftovers. Integrate and retest. |
| 6 | Pending. 6.1 full CI, three fresh readers, decisions on errata and warnings, urgent main changes. 6.2 REPORT and Gate 5. 6.3 only after authorized merge, verify wiki, prerelease and readers, review metadata, clean up and hand over later.md. Hardware remains Gotti’s. |

## Decisions

Gotti confirmed **“Confirm all three gates”** in this Codex conversation on 2026-12-23, in response to the question naming each decision below. No approval inferred from merging or CI. PR reviews and comments did not contain the original chat.

| Gate | Scope | Supporting record |
| --- | --- | --- |
| 1 approved | Blueprint including all eight recommendations | e866d15, BLUEPRINT §1 |
| 2 approved | Order | 2264c39 version of STATUS and PR #53 description |
| 3 approved | Git and debugging pilot | e0d20c9, STATUS and BLUEPRINT §7 |
| 4 pending | Shape and voice of three chapters | Stop after 4.3 |
| 5 pending | Explicit permission to merge into main | Stop after 6.2 |

D13 still requires specific answers in [locked-changes](locked-changes.md). GitHub account/setup text also awaits Gotti. See [errata](errata.md) through E334, especially the first 33 under Q6. Do not correct factual issues in moves. Revisit hack-rules, lowpower, rfdev-nrf and sdr-basics with their dependencies in STATUS.

## Validation

Each merged PR head had 16 successful checks and two skipped. On 08b45fc the regenerated 188-chapter book matched dist, phase 3 conservation, consistency and both Python regression suites reported no problems. Workspace tests passed (2,414 Apex, 30 widgets, 81 terminal). Full release CI has not been run locally.

Playwright 1.63.0 test/links.py passed (6,085 baseline destinations checked, 38 redirects opened). Unit ownership checks passed on all three inventory commits.

Task 0.5 — [website observations](websites-before.txt) are provisional. The static test at #51 checks the same dist as 2cefb87. Five sites returned non-200 or no response from Cloud. Verify from ordinary internet before classifying dead links in Phase 5.

Reader checks at 38a4e22 plus the assembly fix passed in Chromium at 390 and 1180 px in light and dark mode. A mismatch in 143 closing headings was fixed by normalising them in assemble(). Consistency passed again, phase 3 conservation passed and Phase 4 findings matched the initial 234 exactly.

### Integrated verification

- Ownership and facts checks run for both units against 38a4e22 and the phase3 snapshot respectively. The authors addressed the independent review, including restoring shell examples and removing a mission spoiler. All five pilot exercise solutions passed and starters failed as intended.
- Reader workspace tests passed (2,414 Apex, 30 widgets, 82 terminal), plus terminal typecheck and bundle. Reran all 82 terminal tests against the pilot book. Navigation, theme, offline, source, restructure and consistency regression suites passed. An initial concurrent browser scroll check failed. Isolated test/links.py passed on the pilot, including 6,085 old destinations and 38 redirects.
- Pilot build and sync_docs --check, consistency, 163 diagram checks, 70 code pairs and Phase 3 conservation passed. Phase 4 still exits 1, exactly 234 pre-existing duplicate-term findings. The complete output compared byte-for-byte equal to the pre-edit run. The ledger includes the pilot prose replacements for the stricter pre-edit prose check still in CI. No checks disabled.
- Browser tests used Python 3.12, Playwright 1.63.0 and Chromium. Serve dist, set CODEX_PORT to that port and run test/shapeviz.py and test/codeviz.py. All four theme/width combinations passed. Real pilot preparation links, summaries, terms and widths checked at 390 and 1180 px. All 29 missions, 43 steppers and 16 paired editors passed. Full remote CI pending at handoff. Check PR #55 for the latest results.
