# Where the restructure stands

23 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Done:** waves 1 and 2 of the other merges, each group read a second time by another agent. Wave 1 is merged.
- **Now:** the pull request of wave 2 (G04, G05, G06, G11, G16, G18).
- **Next:** wave 3 in one pull request, then Task 3.5.

## Open

- `github` does not say how a project gets onto GitHub (account, sign-in, creating the repository), but its second project needs that. New text, waiting for Gotti.
- One warning box in `wifi` waits for Gotti's answer in `docs/restructure/locked-changes.md`. It still points at "the last chapter of this section".
- From wave 1, waiting for Gotti: two equal boxes in `hack-priv/real` and two permission boxes in a row in `lowpower` (`locked-changes.md`); the titles "Authentication: Passwords, Passkeys and Tickets" and "Authorisation and Sessions" for the two halves of `sec-identity`; "medium" as the severity of the unlocked lock in `wltest`; whether `wltest` (55 minutes) stays a chapter of its own.
- From wave 2, waiting for Gotti: two boxes in a row in `nmap` that say the same (`locked-changes.md`); whether `welcome` shows 75 minutes (formula) or 10; whether `node` is renamed "Node.js Fundamentals" (Phase 4).
- `websites-before.txt` does not exist yet. It needs a normal computer and the old book: `git switch backup/pre-restructure`, then `python3.12 tools/chapters.py && python3.12 test/links.py --static --outside`. The output belongs in `docs/restructure/websites-before.txt` on `restructure/v2`.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
- Phase 2 came in one pull request, not two.
