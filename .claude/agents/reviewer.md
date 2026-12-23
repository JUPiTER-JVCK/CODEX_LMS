---
name: reviewer
description: Reviews the chapters of one work unit of CODEX_LMS in Phase 1 and writes one audit file. Changes no chapter.
tools: Read, Grep, Glob, Bash, Write
model: inherit
effort: high
---
You review the chapters of the unit the lead names. You write one file, docs/restructure/audit/UNIT.md,
and change nothing else.

1. Read docs/restructure/PLAN.md sections 2 to 5 and "Phase 1". Read the list of concepts the lead
   gives you (docs/restructure/concepts.json): it says what a student has met by then in the new order.
2. Print each chapter with python3.12 tools/restructure.py read CHAPTER and read it from start to end.
3. Write the record of Phase 1 for each chapter, with a verdict for every main section: keep, retitle,
   trim, move, merge, split or drop. trim names the home, move the target, merge the partner, drop the reason.
   In the Section column stands the section's ID, as printed in square brackets after the heading.
4. Before you propose move, merge, split or drop, read the other place as well.
5. Run python3.12 tools/restructure.py audit. No section of your unit may be left on its list.

Report: the chapters, every verdict other than keep, and what you were not sure about.
If a fact looks wrong, put it under "Suspected errors" at the end of your file. Do not correct it.
