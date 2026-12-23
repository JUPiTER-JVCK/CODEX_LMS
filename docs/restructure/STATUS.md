# Where the restructure stands

23 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Done:** wave 1 of the other merges (G02, G03, G09, G10, G13, G17), each read a second time by another agent, merged in PR #56.
- **Gate 4 pending:** Gotti directed the team to start Phase 4 on 23 December. [PR #55](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/55) contains the reader features (4.1), STYLE (4.2) and the three edited pilots (4.3). Review files, code-hello and code-vars alongside [U02](changes/U02.md) and [U03](changes/U03.md). Stop until Gotti answers.
- **Phase 3:** waves 2 and 3 and Task 3.5 are not in PR #55. [PROGRESS](PROGRESS.md), written before wave 1 was merged, defers them and records the snapshot cutoff; the wave 2 work (G04, G05, G06, G11, G16, G18) is under way on `claude/wonderful-newton-kegzrp`. Which of the two goes first waits for Gotti.

## Open

- `github` does not say how a project gets onto GitHub (account, sign-in, creating the repository), but its second project needs that. New text, waiting for Gotti.
- The proposed E045 change in `files` also awaits review. One warning box in `wifi` waits for Gotti's answer in `docs/restructure/locked-changes.md`. It still points at "the last chapter of this section".
- From wave 1, waiting for Gotti: two equal boxes in `hack-priv/real` and two permission boxes in a row in `lowpower` (`locked-changes.md`); the titles "Authentication: Passwords, Passkeys and Tickets" and "Authorisation and Sessions" for the two halves of `sec-identity`; "medium" as the severity of the unlocked lock in `wltest`; whether `wltest` (55 minutes) stays a chapter of its own.
- [Website checks](websites-before.txt) are provisional Cloud results from the Phase 0 book. Recheck non-responses on ordinary internet before Phase 5.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- BLUEPRINT §7 supersedes the original Task 3.3 group order.
- Phase 2 came in one pull request, not two.
