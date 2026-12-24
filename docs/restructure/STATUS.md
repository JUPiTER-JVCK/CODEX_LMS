# Where the restructure stands

24 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Done:** all the merges of Task 3.3, each group read a second time by another agent. Waves 1 and 2 are merged.
- **Now:** the pull request of wave 3 (G07, G08, G12, G14, G15, G19, G20). It also holds the warning boxes Gotti approved.
- **Next:** Task 3.5, only after Gotti says so.

## Open

- `github` does not say how a project gets onto GitHub (account, sign-in, creating the repository), but its second project needs that. New text, waiting for Gotti.
- Gotti approved the locked-box requests of waves 1 and 2 on 24 December 2026: the `wifi` link, one copy each in `hack-priv/real` and `nmap` deleted. Both permission boxes in `lowpower` stay. New requests are asked first.
- From wave 1, waiting for Gotti: the titles "Authentication: Passwords, Passkeys and Tickets" and "Authorisation and Sessions" for the two halves of `sec-identity`; "medium" as the severity of the unlocked lock in `wltest`; whether `wltest` (55 minutes) stays a chapter of its own.
- From wave 2, waiting for Gotti: whether `welcome` shows 75 minutes (formula) or 10; whether `node` is renamed "Node.js Fundamentals" (Phase 4).
- From wave 3, waiting for Gotti: one box in `httpclient-explore` that says "this chapter" (`locked-changes.md`); the drawing in `hack-web/uploads` that still says "one decision from the bytes" (E094); whether merging the lab `aigguf` into `llmfit` may lose the free memory field and the 4-bit and 7-billion settings; whether `ai-systems` keeps its new title.
- PR 55 (open) numbers its new errata E340 to E348, which this branch already uses for others. One set has to be renumbered before both are merged. `tools/restructure.py check` also does not notice a checkpoint question lost from a chapter that is split, so compare the questions by their text.
- `websites-before.txt` does not exist yet. It needs a normal computer and the old book: `git switch backup/pre-restructure`, then `python3.12 tools/chapters.py && python3.12 test/links.py --static --outside`. The output belongs in `docs/restructure/websites-before.txt` on `restructure/v2`.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
- Phase 2 came in one pull request, not two.
