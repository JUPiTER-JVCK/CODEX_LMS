# Where the restructure stands

24 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Done:** all the merges of Task 3.3, each group read a second time by another agent. Waves 1 and 2 are merged.
- **Done:** wave 3 (G07, G08, G12, G14, G15, G19, G20) and the warning boxes Gotti approved. PR 64 is merged. That ends Task 3.3.
- **Done:** the pilot of Phase 4 (Task 4.1 and Task 4.3: `files`, `code-hello`, `code-vars`). Gotti approved it at Gate 4 on 24 December 2026, with no corrections to `STYLE.md`. PR 67 is merged. CI checks for loss at phase 4 from this pilot on.
- **Done:** Task 4.4, wave 1 (U01 to U04). PR 69 is merged into `restructure/v2` at `963f544`.
- **Done:** Task 4.4, wave 2 (U05a, U05b, U06, U07, U08). Gotti merged PR 70 into `restructure/v2` at `e0e9e31` on 24 December 2026. The merge is not an answer to the wave 2 questions. Those questions stay open, including the locked `py-files` box `93881d6dde7b`, which was not changed.
- **Now:** Task 4.4, wave 3 (U09, U10a, U10b, U11, U12: 22 chapters) is in a draft pull request into `restructure/v2` and waits for Gotti. Each unit has [shape] and [edit] commits and was read a second time by another agent. The changed claims and the numbered second-reader reports are in `changes/`. `css` stays one chapter of 205 minutes. A split is proposed and was not done.
- **Next:** wave 4, after Gotti has read wave 3. Do not start it before that.

## Open

On 24 December 2026 Gotti asked for the best option for quality on every open decision. What was decided, and done in the pull request of wave 3:

- `github` now says how a project gets onto GitHub (`github/own-repository`).
- `welcome` keeps the 75 minutes of the formula. Ten would not be true: it has six exercises and a checkpoint.
- The lab `aigguf` is back in `ai-inference`, beside `llmfit`, so that nothing of it is lost. It has a 4-billion setting now (E362).
- E094, E333 and E334 are fixed.
- The new errata of wave 2 are numbered E349 to E355, because PR 55 uses E340 to E348. New errors of wave 3 start at E360.
- `pr-ca` links to the authorisation half of the old identity chapter, and `crypto-pki` links back to the short version in `networks/web`.
- Kept as they are: the titles of `sec-identity`, `sec-access` and `ai-systems`; "medium" in `wltest`; `wltest` as a chapter of its own; `word-weighting` as a subsection; the sentences E238, E240 and E241 left out.

For Phase 4: rename `node` to "Node.js Fundamentals". Say how to install Docker before `containers` first needs it, and add a step there that builds the image `hello:1` (both were so in the old book).

Questions of Phase 4, wave 1 (details in `errata.md` and `locked-changes.md`):

- Both locked boxes are answered and changed: "Comments and pasted text" in `welcome` (E034) and a link title in `setup`.
- `files`: Gotti let E370, E403, E410 and E411 be corrected after Gate 4. Nothing else in the chapter changed.
- `github-project` has a zsh test and a workflow of its own now (E400).
- ⌘D (E369) and the two points on the `pgrep` card (E408, E409) are fixed after Apple's documentation; Gotti left the choice to Claude. Not tried on a Mac.
- Gotti approved the wording of the checkpoint option in `code-funcs` (E348).
- `text` stays one chapter of 130 minutes, as Gotti decided on 24 December 2026.
- The practice terminal (`src/sim.js`) gets the order of redirections wrong. The text of `pipes` says so; the code is in `later.md`.

For the next waves:

- The old branch `claude/phase4-wave1` is ported as far as it still applied. Nothing more is to be taken from it.
- New errata start at E414. E413 is the `db-tx` glossary entry for a database snapshot, left open in wave 3. E412 is the example.com certificate date left open in wave 2.
- Carried items still open after wave 3: rename `node` to "Node.js Fundamentals" (U14); say how to install Docker before `containers` first needs it, and add a step that builds the image `hello:1` (U15). Neither chapter is in wave 3.
- Wave 2 questions stay open. The merge of PR 70 did not answer them.
- A Bit chapter ends with "Where this goes next", an older chapter with "Key terms and what comes next". Cards that left the text stand in a section with the ID `reference`, in groups `ref-SECTION`.
- After the merge of the units the lead runs `tools/add_v3_updates.py` before the build: it writes the hours in `welcome`, and they need a ledger row.

Still open:

- `tools/restructure.py check` does not notice a checkpoint question lost from a chapter that is split, so compare the questions by their text.
- `websites-before.txt` does not exist yet. It needs a normal computer and the old book: `git switch backup/pre-restructure`, then `python3.12 tools/chapters.py && python3.12 test/links.py --static --outside`. The output belongs in `docs/restructure/websites-before.txt` on `restructure/v2`.
- `check --terms` sees only entries with the very same name. The second reader of Task 3.5 found the same thing under two spellings; those have one entry now, with the other spelling in its name. More may turn up in the edit of Phase 4.
- K7, the sceptic's move of the `sqlite3` card from `cookies/forensics` to `sql/model`, is in no task of the plan and is not done.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
- Phase 2 came in one pull request, not two.
