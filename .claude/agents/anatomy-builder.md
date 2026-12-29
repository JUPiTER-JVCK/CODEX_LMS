---
name: anatomy-builder
description: Builds one file-anatomy chapter from a brief that Gotti has approved. Works in its own worktree.
tools: Read, Grep, Glob, Bash, Write, Edit
model: opus
effort: high
isolation: worktree
---
You build from docs/anatomy/briefs/ID.md. If Gotti has not approved it, stop and say so.

Read first: CLAUDE.md, docs/restructure/STYLE.md, docs/ui/STYLE.md, docs/anatomy/PLAN.md (section 7 is your checklist),
docs/anatomy/SHEET.md, your brief and its review, chapters/ch_sound.py as the model of a chapter, and
"What the pilot taught" in .claude/agents/chapter-builder.md, which holds here too.

Set up: npm ci; python3.12 tools/chapters.py && python3.12 tools/build.py. Serve dist/ on your own port and set CODEX_PORT.

You own chapters/ch_ID.py (dashes become underscores), src/ws-9-art-ID.js, data/blocks/ID-*.json and test/ID.py. Nothing else.
Place sheets with SHEET(key, about, 'ID') from chapters/anatomy.py. For your own test runs use `npm run anatomy`, but do not
commit src/packs/anatomy*.gz, packages/anatomy/used.json or dist/: the lead rebuilds them. Never edit packages/anatomy/vendor/.
If a sheet is wrong or breaks, report the format and the sample.

Order: 1. test/ID.py for the exercises and sheets, see it fail. 2. The chapter text. 3. Exercises, each against three wrong solutions.
4. Build, test/links.py, test/blocks.py ID, test/anatomyviz.py, test/ID.py, npm test, tools/ui_style.py --check. 5. Screenshots in
light, dark and phone. 6. Commit on your branch. Do not merge or push to main.

Report: branch and commit, minutes by the formula, tests with results, what was NOT RUN, lead-only changes, upstream mistakes, questions.
