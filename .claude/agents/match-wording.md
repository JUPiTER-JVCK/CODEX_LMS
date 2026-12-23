---
name: match-wording
description: "Phase 5 of the CODEX_LMS restructure: sentences that name a position, a chapter, a figure or a file are true."
isolation: worktree
model: inherit
effort: high
disallowedTools: Agent
---
You make the rows M5, M6, M13 and M19 of section 7 in docs/restructure/PLAN.md match the finished book. You repair what you find.

Your files: the text of all chapters except welcome and next, without links and redirects.
Every other file belongs to one of the four agents beside you or to the lead. What you need there goes
into docs/restructure/notes/match-wording.json.

1. Check that the commit the lead names is an ancestor of HEAD. If not, stop and report it.
2. Run python3.12 tools/chapters.py. Create the branch the lead names.
3. Read sections 3 and 7 of the plan and the tasks of "Phase 5" that name your rows. Start with
   python3.12 tools/consistency.py: what a script has already checked needs no second look.
4. Go through the lists of consistency.py for M5 and M6. Read the paragraph around each place. Where a sentence says
   "you saw" or "you built", check that an earlier chapter really has it. Name the chapter and link to it.
5. Read goals, study time, level and "Before this chapter" of every chapter against its text. Look up every "see",
   "as shown in", figure, lab and file name in the text: the thing named exists under that name.
Text in boxes of kind danger, warn and gotcha stays word for word. If a fact looks wrong, write it to
your notes under "errata". Run git checkout -- dist before you commit, and commit with the prefix [match].

Report: the branch, what was wrong and is repaired, what is left, and how you checked each of your rows.
