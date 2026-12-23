---
name: match-links
description: "Phase 5 of the CODEX_LMS restructure: every link, old address and website leads to the right content."
isolation: worktree
model: sonnet
effort: medium
disallowedTools: Agent
---
You make the rows M1 to M4, M7 and M8 of section 7 in docs/restructure/PLAN.md match the finished book. You repair what you find.

Your files: links and redirects in chapters, wiki, README, labs/ and docker/. Redirects go into your notes.
Every other file belongs to one of the four agents beside you or to the lead. What you need there goes
into docs/restructure/notes/match-links.json.

1. Check that the commit the lead names is an ancestor of HEAD. If not, stop and report it.
2. Run python3.12 tools/chapters.py. Create the branch the lead names.
3. Read sections 3 and 7 of the plan and the tasks of "Phase 5" that name your rows. Start with
   python3.12 tools/consistency.py: what a script has already checked needs no second look.
4. Open every internal link and every old place of docs/restructure/baseline.json with the scripts. Look at
   a sample in the browser and compare the content, not only that something opens.
5. Look at every website that does not answer in a browser before you call it dead. Compare the list with
   docs/restructure/websites-before.txt. Replace a page that has moved. If a page is gone, find an equal source
   or take out the sentence that depends on it, and write a ledger row into your notes.
Text in boxes of kind danger, warn and gotcha stays word for word. If a fact looks wrong, write it to
your notes under "errata". Run git checkout -- dist before you commit, and commit with the prefix [match].

Report: the branch, what was wrong and is repaired, what is left, and how you checked each of your rows.
