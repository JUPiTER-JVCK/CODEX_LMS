---
name: match-progress
description: "Phase 5 of the CODEX_LMS restructure: old saved progress, totals, Contents, glossary, Command Atlas, Practice Hub and search."
isolation: worktree
model: inherit
effort: high
disallowedTools: Agent
---
You make the rows M9 to M12 of section 7 in docs/restructure/PLAN.md match the finished book. You repair what you find.

Your files: the tests of saved progress and lists in test/ and apps/tui/test/.
Every other file belongs to one of the four agents beside you or to the lead. What you need there goes
into docs/restructure/notes/match-progress.json.

1. Check that the commit the lead names is an ancestor of HEAD. If not, stop and report it.
2. Run python3.12 tools/chapters.py. Create the branch the lead names.
3. Read sections 3 and 7 of the plan and the tasks of "Phase 5" that name your rows. Start with
   python3.12 tools/consistency.py: what a script has already checked needs no second look.
4. Build three saved states from docs/restructure/baseline.json: everything done, half done, and the last page in an
   absorbed chapter. Load each in the web reader and the terminal reader. Missions are stored as m:ID and puzzles
   as bg:ID, so a check of the exercises alone misses them.
5. Compare the lists of chapters in all readers and documents, and check that every entry of the glossary, the Command
   Atlas, the Practice Hub and the search leads to the chapter that explains it.
Text in boxes of kind danger, warn and gotcha stays word for word. If a fact looks wrong, write it to
your notes under "errata". Run git checkout -- dist before you commit, and commit with the prefix [match].

Report: the branch, what was wrong and is repaired, what is left, and how you checked each of your rows.
