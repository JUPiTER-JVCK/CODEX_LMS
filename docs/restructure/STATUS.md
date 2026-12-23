# Where the restructure stands

23 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Now:** Gotti directed the team to start Phase 4 on 23 December. Tasks 3.3–3.5 are deferred. [PROGRESS](PROGRESS.md) records the working branches and the actual snapshot cutoff.
- **Gate 4 pending:** [PR #55](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/55) contains the three edited pilots. Review files, code-hello and code-vars alongside [U02](changes/U02.md) and [U03](changes/U03.md). Stop until Gotti answers.

## Open

- `github` does not say how a project gets onto GitHub (account, sign-in, creating the repository), but its second project needs that. New text, waiting for Gotti.
- The proposed E045 change in `files` also awaits review. One warning box in `wifi` waits for Gotti's answer in `docs/restructure/locked-changes.md`. It still points at "the last chapter of this section".
- For Phase 3, from the transitions: when `rfdev-layers` is absorbed, the last paragraphs of `lowpower` and `rfdev-nrf` change. `hack-rules` says "the first of twelve chapters", which is true until `hack-identity` and `hack-modern` are absorbed. `sdr-basics` uses the labels [DS] and [LD] before C45 moves their explanation to `rf-physics`.
- [Website checks](websites-before.txt) are provisional Cloud results from the Phase 0 book. Recheck non-responses on ordinary internet before Phase 5.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- BLUEPRINT §7 supersedes the original Task 3.3 group order.
- Phase 2 came in one pull request, not two.
