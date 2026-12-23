# Where the restructure stands

23 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2, rows C1 and C30).
- **Now:** Gate 3. Gotti reads "Git and GitHub" and "Thinking Like a Programmer" in pull request 54.
- **Next:** sort the groups of Task 3.3 again, then the other merges, with whatever Gotti changed in the pilot.

## Open

- `github` does not say how a project gets onto GitHub (account, sign-in, creating the repository), but its second project needs that. New text, so Gotti decides at Gate 3.
- One warning box in `wifi` waits for Gotti's answer in `docs/restructure/locked-changes.md`. It still points at "the last chapter of this section".
- For Phase 3, from the transitions: when `rfdev-layers` is absorbed, the last paragraphs of `lowpower` and `rfdev-nrf` change. `hack-rules` says "the first of twelve chapters", which is true until `hack-identity` and `hack-modern` are absorbed. `sdr-basics` uses the labels [DS] and [LD] before C45 moves their explanation to `rf-physics`.
- `websites-before.txt` does not exist yet. It needs a normal computer and the old book: `git switch backup/pre-restructure`, then `python3.12 tools/chapters.py && python3.12 test/links.py --static --outside`. The output belongs in `docs/restructure/websites-before.txt` on `restructure/v2`.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
- Phase 2 came in one pull request, not two.
