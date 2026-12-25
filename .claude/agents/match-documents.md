---
name: match-documents
description: "Phase 5 of the CODEX_LMS restructure: Welcome, the last chapter, README, wiki and screenshots describe the new book."
isolation: worktree
model: inherit
effort: high
disallowedTools: Agent
---
You make the rows M14 to M17 of section 7 in docs/restructure/PLAN.md match the finished book. You repair what you find.

Your files: the chapters welcome and next, README.md, docs/wiki/ and docs/screenshots/.
Every other file belongs to one of the four agents beside you or to the lead. What you need there goes
into docs/restructure/notes/match-documents.json.

1. Check that the commit the lead names is an ancestor of HEAD. If not, stop and report it.
2. Run python3.12 tools/chapters.py. Create the branch the lead names.
3. Read sections 3 and 7 of the plan and the tasks of "Phase 5" that name your rows. Start with
   python3.12 tools/consistency.py: what a script has already checked needs no second look.
4. Read README.md, every page in docs/wiki/, _Sidebar.md and _Footer.md line by line against the new book.
   A sentence is right only if you have seen the thing it names. Do not edit the tables that tools/sync_docs.py writes.
5. Rewrite the seven reading paths, the column "Focus" and "What to try first". Take the four screenshots again,
   light and dark, under the same names. Keep the names of the wiki pages.
Text in boxes of kind danger, warn and gotcha stays word for word. If a fact looks wrong, write it to
your notes under "errata". Run git checkout -- dist before you commit, and commit with the prefix [match].

Report: the branch, what was wrong and is repaired, what is left, and how you checked each of your rows.
