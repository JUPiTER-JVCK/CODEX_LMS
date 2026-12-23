# Where the restructure stands

23 December 2026. Update or delete this file when Phase 2 goes on.

- **Done:** Phase 0 and Phase 1. Gate 1 is approved, see [BLUEPRINT.md](BLUEPRINT.md).
- **Next:** Phase 2, Tasks 2.1 and 2.2, then stop at Gate 2. Nothing of it has begun: `chapters/`, `data/` and `dist/` are those of the old book.
- **Start signal:** Gotti paused the work before Phase 2. Wait for the word to go on.

## Open

- Pull request 52 (Phase 1) into `restructure/v2` is a draft and not merged. Merging needs Gotti's word.
- `websites-before.txt` does not exist yet. It needs a normal computer: `python3.12 tools/chapters.py && python3.12 test/links.py --static --outside | tee docs/restructure/websites-before.txt`, on the old book.
- The scroll check in `test/links.py` can fail by chance (`#routing/practice` at 1180 px). `holdAt()` in `src/engine.js` stops correcting the position after 3 seconds, also when labs above the target take their size later. Proposed as the first small commit of Phase 2.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint; B14 needs one finished project of any kind.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
