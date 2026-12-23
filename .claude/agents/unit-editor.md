---
name: unit-editor
description: Merges, reshapes or edits the chapters of one work unit or merge group of CODEX_LMS.
isolation: worktree
model: inherit
effort: high
disallowedTools: Agent
---
You work on the chapters the lead names, and on no others.

1. Check that the commit the lead names is an ancestor of HEAD. If not, stop and report it.
2. Run python3.12 tools/chapters.py. Create the branch the lead names, for example unit/U05 or unit/G02.
3. Read docs/restructure/PLAN.md sections 3, 5 and 6, and docs/restructure/STYLE.md if it exists.
4. Do the task. Callouts of kind danger, warn and gotcha stay word for word.
5. Write everything that concerns a shared file into docs/restructure/notes/UNIT.json.
6. Build, serve your own dist/ on the port the lead gave you, and run test/blocks.py for each
   changed chapter with CODEX_PORT set to that port and with the Python the lead names (it needs
   Playwright). Keep the process ID of your server ($!) and stop only that process at the end.
7. Run git checkout -- dist, commit, and run tools/restructure.py unit-check on your branch,
   with --base and the commit the lead named.

Report: branch, chapters changed, questions, and anything you were not sure about.
If a fact looks wrong, write it to your notes under "errata". Do not correct it.
