# Where the restructure stands

23 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Done:** wave 1 of the other merges (G02, G03, G09, G10, G13, G17), each read a second time by another agent, merged in PR #56.
- **Gate 4:** Gotti has not yet reviewed the three pilots (files, code-hello, code-vars; [U02](changes/U02.md), [U03](changes/U03.md)). On 23 December (22:42 UTC) he wrote: "phase 3 is being completed by another agent, i want you to continue phase 4 that is in draft". Phase 4 therefore goes on before his review; his corrections go into STYLE.md and are carried into every chapter already edited.
- **Phase 4, wave 1 (draft, branch `claude/phase4-wave1`, no pull request yet):** computers, zsh-basics, pipes, text, scripting (U02b to U02d) and code-decide to code-objects without code-debug (U03b, U03c). Each unit was edited, compared by a second reader and answered; the changed claims are in changes/U02b.md to changes/U03c.md. Chosen because no group of Phase 3 waves 2 and 3 touches them. `files` (G12), `code-vars` (G04), `system` (G12) and `welcome`/`setup` (G04) wait for those groups.
- **Phase 3:** waves 2 and 3 and Task 3.5 are being done by another agent, not in PR #55 or in Phase 4 wave 1. Task 3.5 changes cards and terms in many chapters, so it will meet the Phase 4 edits when both come in.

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
