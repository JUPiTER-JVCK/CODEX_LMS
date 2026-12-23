# Where the restructure stands

23 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phase 0, Phase 1, and Tasks 2.1 and 2.2: the 188 chapters stand in the new order, and everything that has the order built in follows it.
- **Next:** Gate 2. Gotti reads the new Contents page once as a student. After his word come Tasks 2.3 to 2.5, in parallel.

## Open

- The last paragraph of 52 chapters still names the old next chapter. That is Task 2.3, after the gate. `python3.12 tools/restructure.py check --phase 2` lists them, and the project boxes of Task 2.4.
- Sentences that name an old part or a position ("the Python part", "ten chapters later") are Task 2.3 as well.
- CI still runs `check --phase 1`. The lead raises the number at the end of Phase 2.
- `websites-before.txt` does not exist yet. It needs a normal computer and the old book: `git switch backup/pre-restructure`, then `python3.12 tools/chapters.py && python3.12 test/links.py --static --outside`. The output belongs in `docs/restructure/websites-before.txt` on `restructure/v2`.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
