# CODEX_LMS

The plan is in docs/restructure/PLAN.md. Stop at every gate.

CODEX_LMS is one book with several readers: a web page (`dist/index.html`), a terminal reader (`apps/tui`) and a Mac and iOS app (`apple`). The restructure happens on `restructure/v2`. The old book stays on `backup/pre-restructure`, and nobody commits there.

## Rules for every phase

Section 3 of the plan, word for word. Section numbers and task numbers refer to the plan.

1. **Nothing disappears silently.** Every exercise, checkpoint, project, card, lab, code block and table of the baseline is in the new book or in `docs/restructure/ledger.csv` with a reason.
2. **IDs are permanent.** Chapter, heading, exercise, checkpoint, project, mission, puzzle and card IDs keep their value when their content moves. `hack-identity-ex-mfa` keeps that name inside `sec-identity`. Readers' progress is stored under these IDs. The one exception: if a moved heading's ID already exists in its new chapter (`real`, `practice`), give the moved heading a new ID and a redirect.
3. **One concept, one home.** The home explains it. Every other chapter gets at most two sentences and a link.
4. **These are not duplicates:** the gentle version in the Bit chapters and the full version in the Python chapters; an attack and its defence, unless the mechanism itself is explained twice; an entry in Reference.
5. **Moving and rewriting are separate commits.** Prefix commits with `[audit]`, `[move]`, `[merge]`, `[shape]`, `[edit]`, `[match]` or `[tool]`.
6. **Chapters take 45 to 180 minutes**, measured with the one formula from Phase 1. Orientation, project and Reference chapters are exempt. If a merge would exceed that, propose a split at the gate.
7. **Suspected factual errors go to `docs/restructure/errata.md`.** Do not correct them inside a move or merge.
8. **Practice sites:** only `badssl.com` and `toscrape.com`, each with its local fallback.
9. **One integration pull request at a time**, into `restructure/v2`, opened by the lead. Never commit to `main`.
10. **Warning boxes are locked (D13).** Only three things may change without asking: the target of a link, the title inside a link, and the place where the box stands. Everything else goes into `docs/restructure/locked-changes.md` and waits for Gotti.
11. **Whoever changes something updates what points at it, in the same commit.** Phase 5 checks this. It is not the place to start doing it.
12. **Whoever writes a text does not approve it.** Every merged or edited section is compared with its old version by a different agent.

## Build

```bash
npm ci
python3.12 tools/chapters.py && python3.12 tools/build.py
```

- Edit `chapters/` and `data/`. Never edit `data/new/`, `dist/` or `pub.html`: the build writes them. `data/new/` is ignored by git, so run `tools/chapters.py` first in a new checkout.
- CI compares `dist/index.html` byte for byte. If it differs without a source change, read trap 1 at the end of the plan.
- After a build, `python3.12 tools/sync_docs.py` writes the generated tables in `README.md` and `docs/wiki/`.
- `data/base/CHAPTER.json` holds an older chapter, `chapters/ch_*.py` a newer one. `BLOCKS('NAME')` in a Python chapter reads `data/blocks/NAME.json`.

## Restructure tools

```bash
python3.12 tools/restructure.py check --phase N    # nothing of the old book is lost
python3.12 tools/consistency.py                    # everything that names a chapter matches the book
```

In `docs/restructure/ledger.csv`, `merged` (with the place under `to`) and `dropped` say that an item is gone. `changed` says that an exercise, card, project or other item with an ID, or a glossary term, is still there with other content on purpose. Its ID and the readers' progress stay protected.

In `data/redirects.json`, the redirect of a chapter alone covers only the places that have the same ID in the new chapter. A reader that follows it has to keep the section (Task 3.1). Every other place of the old chapter needs a redirect of its own, and `check` says where its content stands now.

`python3.12 tools/restructure.py --help` lists the other commands: `read`, `concepts`, `audit`, `facts`, `snapshot`, `unit-check`.

## Test

```bash
(cd dist && python3.12 -m http.server 8765 &)
python3.12 test/links.py
python3.12 test/blocks.py CHAPTER
npm test
```

Two checkouts can test at the same time: give each server its own port and set `CODEX_PORT` for the tests.

The browser tests need Playwright in the version that `.github/workflows/ci.yml` installs.

## Files only the lead changes

- `data/parts.json`
- `data/placements.json`
- `data/redirects.json`
- `data/part_openers.json`
- Everything in `dist/`
- The generated tables in `README.md` and `docs/wiki/`
- `docs/restructure/ledger.csv`
- `CLAUDE.md`
- `src/engine.js`
- `src/style.css`

A unit agent that needs a change there writes it into `docs/restructure/notes/UNIT.json`.
