# CODEX_LMS

The current plan is in `docs/anatomy/PLAN.md`: a quick reference of file formats inside the chapters, on the branch `expand/anatomy` (now led by Antigravity after taking over from Gemini). The file-formats plan in `docs/formats/PLAN.md` (file formats from `reading material.zip`, merged from `expand/formats` into `main`) is finished and released in v4.1.9; section 2 of `docs/anatomy/PLAN.md` says how the two plans fit. The UI plan is in `docs/ui/PLAN.md`, and the finished plans are in `docs/media/PLAN.md` and `docs/expand/PLAN.md`. Stop at every gate and wait for Gotti.

CODEX_LMS is one book with several readers: a web page (`dist/index.html`), a terminal reader (`apps/tui`) and a Mac and iOS app (`apple`). The restructure, the expansion and the first UI polish plan are finished, and the `restructure/v2`, `expand/v3` and `expand/v4` branches no longer exist. Work now starts from `main` on a new branch. `main` changes only with Gotti's explicit approval.

## Rules that still apply

1. **IDs are permanent.** Chapter, heading, exercise, checkpoint, project, mission, puzzle and card IDs keep their value. Never rename or reuse an ID. Readers' progress is stored under these IDs.
2. **Practice sites:** only `badssl.com` and `toscrape.com`, each with its local fallback.
3. **Warning boxes are locked.** Only three things may change without asking: the target of a link, the title inside a link, and the place where the box stands. Anything else waits for Gotti.
4. **Whoever writes a text does not approve it.** A different agent compares the result with the brief or the outline.
5. **One concept, one home.** The home explains it. Every other chapter gets at most two sentences and a link.
6. **British spelling in prose.** Code, commands, product names, quotations, interface labels and locked warning boxes stay as they are. See `docs/restructure/STYLE.md`.
7. **Everything works offline.** Never invent program output: run it, or mark it as not run.
8. **Whoever changes something updates what points at it, in the same commit.**

## Build

```bash
npm ci
python3.12 tools/chapters.py && python3.12 tools/build.py
```

- Edit `chapters/` and `data/`. Never edit `data/new/`, `dist/` or `pub.html`: the build writes them. `data/new/` is ignored by git, so run `tools/chapters.py` first in a new checkout.
- CI compares `dist/index.html` byte for byte. Only the lead commits `dist/`.
- After a build, `python3.12 tools/sync_docs.py` writes the generated tables in `README.md` and `docs/wiki/`.
- `data/base/CHAPTER.json` holds an older chapter, `chapters/ch_*.py` a newer one. `BLOCKS('NAME')` in a Python chapter reads `data/blocks/NAME.json`.
- `packages/anatomy/vendor/` and `packages/anatomy/imhex/` are unchanged copies of other projects. Never edit them: `node packages/anatomy/vendor.mjs --check` fails.
- Lab files, including `access.log` and `ips.txt`, live in `data/book.json`.

## Test

```bash
(cd dist && python3.12 -m http.server 8765 &)
python3.12 test/links.py
python3.12 test/blocks.py CHAPTER
npm test
```

Two checkouts can test at the same time: give each server its own port and set `CODEX_PORT` for the tests.

The browser tests need Playwright in the version that `.github/workflows/ci.yml` installs.

Study time is the formula in `tools/restructure.py`. After practice changes, run `python3.12 tools/study_times.py --write`, then rebuild, then `tools/add_v3_updates.py` and `tools/sync_docs.py`. `tools/consistency.py` fails when a stated time does not match the formula.

## Files only the lead changes

- `data/parts.json`
- `data/placements.json`
- `data/redirects.json`
- `data/part_openers.json`
- Everything in `dist/`
- The generated tables in `README.md` and `docs/wiki/`
- `CLAUDE.md`
- `src/engine.js`
- `src/style.css`

A work agent that needs a change there sends the lead the exact change. New interface features go in their own `src/` files.
