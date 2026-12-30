PASS

## Summary

Final verification of `file-reference` (6 shelves, 55 formats) and `#file-reference/find` (96-format index + 7 general articles) on branch `expand/anatomy`.

**Verdict: `PASS`** — Both prior findings are fixed and verified in `src/ws-anatomy.js` and rebuilt `dist/index.html`. Zero blocking or minor findings remain (1 informational note retained).

---

## Findings Status

### 1. [FIXED] `markdown(...)` → `article(...)` in `#file-reference/find`
- **Place:** `src/ws-anatomy.js:850` and `dist/index.html`
- **Verified code:** `box.append(closeBtn, article(text, nextSlug => {`
- **Evidence:** Confirmed `article(text,` present and `markdown(text` absent in both `src/ws-anatomy.js` and `dist/index.html`.

### 2. [FIXED] `ar` per-sheet `"Read it, do not run it."` warning on `file-reference#programs`
- **Place:** `src/ws-anatomy.js:227`, `:288`, `:703` and `dist/index.html`
- **Verified code:**
  - `function reference(format, catalogue, shelfId)` (line 227)
  - `if (format.category === 'executables' || shelfId === 'file-reference#programs') samples.insertBefore(el('p', '', 'Read it, do not run it.'), downloads);` (line 288)
  - `const refs = reference(format, catalogue, args.id);` (line 703)
- **Evidence:** All three exact lines confirmed present in both `src/ws-anatomy.js` and rebuilt `dist/index.html`. Old `format.shelf==='file-reference#programs'` guard is gone.

### 3. [INFO] Non-ASCII characters in `udf.sampleNote`
- **Place:** `packages/anatomy/formats.json` and `src/packs/sheets-data.json.gz` (`formats.udf.sampleNote`)
- **Status:** Unchanged; intentional filename `güneş.txt`. No action required.

---

## Previously Verified Items (Unchanged)
- No `fonts` or `disks` headings in `chapters/ch_file_reference.py`.
- All 55 `file-reference` formats (`archives` 6, `documents` 4, `data` 9, `programs` 11, `models` 7, `games` 18) and 96 total placed formats match `packages/anatomy/used.json` and `src/packs/sheets-data.json.gz`.
- Zero bad/unbalanced URLs, zero duplicate destination URLs per format, zero disallowed phrases (`this site`, `this page`, `website`, `Contents tab`) across formats and the 7 general articles.
- All 7 general articles are present in `sheets-data.json.gz['articles']` and appear on zero single-format sheets.
- Independent binary verification of 3 facts each for `zip/sample.zip`, `pdf/sample.pdf`, `sqlite/sample.sqlite`, `elf/exit42.elf`, `stl/sample.stl`, and `wad/sample.wad` passed.
- Zero modifications to protected files (`packages/anatomy/vendor/`, `packages/anatomy/imhex/`, `packages/fileanatomy/`, `src/packs/anatomy.js.gz`).
