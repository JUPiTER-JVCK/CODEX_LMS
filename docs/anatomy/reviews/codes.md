PASS

# Independent review of the `codes` shelf (`codes#codec-files`)

I re-verified the rebuilt `codes#codec-files` shelf and both bundled articles in `src/packs/sheets-data.json.gz` after the fix to `packages/anatomy/english.mjs`. Both prior findings are **resolved**, `0` remaining `"Contents tab"` hits exist across all bundled articles and formats, all placement/prose/cross-link/`data/rfcs.json`/URL/binary-sample checks pass, and no protected files were modified.

## Two prior findings

1. **Resolved — `src/packs/sheets-data.json.gz` → `articles["inside-an-xz-file"]`.**
   - The two sentences referencing `"Contents tab"` were removed cleanly by `packages/anatomy/english.mjs` (`article()` splits strictly on `/(?<=\.)\s+/`).
   - Lines verified in the rebuilt pack:
     - L84: `"An .xz file holds a single file and no name. Folders and names come from the [tar archive](anatomy:tar) inside. A `data.tar.xz` inside a [Debian package](anatomy-article:inside-a-deb-package) opens the same way."`
     - L104: `"A `.tar.lzma` or `.tlz` is a tar packed this way."`
   - *Informational (non-blocking):* L84's `"opens the same way"` now refers back less directly since the preceding sentence was stripped, though it remains clear in context.

2. **Resolved — `src/packs/sheets-data.json.gz` → `articles["inside-a-deb-package"]`.**
   - The two sentences referencing `"Contents tab"` were removed cleanly; `.tar.gz`, `.tar.xz`, `.tar.zst`, and Markdown links remain intact.
   - Verified line in the rebuilt pack:
     - L68: `"Or drop a `.deb` on the [Debian package page](anatomy:deb): the headers, the version member and both tars get a field each, and nothing is uploaded. Members that end in `.tar.zst` are not unpacked. What an XZ member looks like inside is in [Inside an .xz file](anatomy-article:inside-an-xz-file)."`

## Global re-verification

- **Global `"Contents tab"` scan (`src/packs/sheets-data.json.gz`):** `0` hits across all `articles`, `0` hits across all `formats`.
- **Protected files:** `git status --short packages/anatomy/vendor packages/anatomy/imhex packages/fileanatomy src/packs/anatomy.js.gz` returned empty (zero modifications).

## Checks that passed (prior pass, unchanged)

- **Placement and prose (`chapters/ch_found_03_codes.py` lines 189–196):** `H2('Compression codecs', 'codec-files')` stands once directly before `H2('Key terms and what comes next', 'glossary-and-next-steps')`, with a concise one-paragraph intro, a 3-row summary table (`gzip`, `LZMA`, `XZ`), and `SHELF('codes#codec-files', ...)`. Duration updated `120` → `125` matching `docs/anatomy/PLAN.md` section 3. The text is complete without the shelf for terminal-reader users, and spelling conforms to British English (no American spellings introduced).
- **Cross-links:** `#codes/lz` (`chapters/ch_found_03_codes.py` line 62), `#codes/real` (`chapters/ch_found_03_codes.py` line 181), and `#posters/explorer` (`chapters/ch_ref_posters.py` line 20) all exist. `packages/anatomy/formats.json` matches `packages/anatomy/extra.json`: `gzip.home=['codes#lz', 'files#archives']` (`posters=['gzip']`), `lzma.home=[]` (`posters=['lzma', 'lzma-eos']`), and `xz.home=['codes#real', 'posters#explorer']` (`posters=['xz']`).
- **`data/rfcs.json`:** Valid JSON (`python3 -m json.tool`). Adds `"1952": {"title": "GZIP file format specification version 4.3"}` matching the RFC 1952 citation in the section table and `gzip` sheet.
- **Catalogue coverage and `dist/`:** `gzip`, `lzma`, and `xz` are all present in `packages/anatomy/placement.json`, `packages/anatomy/formats.json`, `packages/anatomy/used.json`, and `src/packs/sheets-data.json.gz`. `python3 tools/anatomy_formats.py --check` exited `0` with `41 formats placed; up to date`. `dist/index.html` contains `codes#codec-files` and `Compression codecs`.
- **URLs, Turkish characters, forbidden phrasing, supplementary articles, duplicates:** `0` unbalanced-parenthesis URLs across `links` and `spec.links`, `0` duplicate destination URLs within any format's `links`, `0` Turkish characters, `0` forbidden phrasing (`"this site"`, `"the site"`, `"our site"`, `"this page"`, `"website"`, `"Contents tab"`), and `0` general supplementary articles on `gzip`, `lzma`, or `xz`.

## Recomputed sample byte facts

All facts below were recomputed directly from the primary sample files in `packages/anatomy/vendor/samples/`:

- **gzip (`gzip/sample.txt.gz`, 125 bytes):**
  1. Fixed header `1F 8B 08 1E 00 B8 38 69 02 03`: `ID1=0x1f`, `ID2=0x8b`, `CM=8` (DEFLATE), `FLG=0x1e` (`FHCRC`, `FEXTRA`, `FNAME`, `FCOMMENT` set; `FTEXT` and reserved bits `0xE0` clear), `MTIME=1765324800` (`2025-12-10T00:00:00+00:00`), `XFL=2` (maximum compression), `OS=3` (Unix).
  2. Optional fields and `FHCRC`: `FEXTRA` `XLEN=8` (`46 41 04 00 64 65 6D 6F`, `b'FA\x04\x00demo'`), `FNAME='anatomy.txt'`, `FCOMMENT='made for fileanatomy.com'`, and `FHCRC` stored `0xfc4e` matches `zlib.crc32(data[:pos]) & 0xFFFF == 0xfc4e`.
  3. DEFLATE stream (offset 59, 58 bytes) and trailer `7B E5 37 2D E4 00 00 00`: inflated length `228` bytes matches `ISIZE=228`, and `zlib.crc32(plain) & 0xFFFFFFFF == 0x2d37e57b` matches stored `CRC-32`.
- **LZMA (`lzma/sample.txt.lzma`, 141 bytes):**
  1. 13-byte header `5D 00 00 80 00 FF FF FF FF FF FF FF FF`: properties byte `0x5d` (`93`) decodes to `lc=3, lp=0, pb=2` (`(2*5+0)*9+3 = 93`).
  2. Little-endian dictionary size is `8,388,608` bytes (`8,192 KiB`), and unpacked size is `0xffffffffffffffff` (unknown; end-of-stream marker used).
  3. First byte after the 13-byte header (offset 13) is `0x00` (required range-coder start byte); `lzma.decompress(..., format=lzma.FORMAT_ALONE)` produces `138` bytes starting with `b'File Anatomy maps every byte of a file t'`.
- **XZ (`xz/sample.txt.xz`, 200 bytes):**
  1. Stream Header (offsets 0–11) `FD 37 7A 58 5A 00 00 04 E6 D6 B4 46`: magic `FD "7zXZ" 00`, stream flags `00 04` (check ID `4` = CRC-64), header CRC-32 stored `0x46b4d6e6` matches `zlib.crc32(sflags) & 0xFFFFFFFF`.
  2. Block Header at offset 12 is `(4 + 1) * 4 = 20` bytes (`flags=0xc0`: 1 filter, both compressed and unpacked sizes present), and block header CRC-32 stored `0x24b93211` matches `zlib.crc32(bh[:-4]) & 0xFFFFFFFF`.
  3. Stream Footer (offsets 188–199) `B1 C4 67 FB 02 00 00 00 00 04 59 5A`: footer magic `59 5A` (`YZ`), stream flags `00 04` match header, backward size `2` → Index size `12` bytes (starts at offset 176), footer CRC-32 stored `0xfb67c4b1` matches `zlib.crc32(ft[4:10]) & 0xFFFFFFFF`. `lzma.decompress(..., format=lzma.FORMAT_XZ)` yields `148` bytes starting with `b'File Anatomy maps every byte of a file t'`.

UNVERIFIED / GAPS: External specification URLs (`rfc-editor.org`, `github.com/tukaani-project`, `tukaani.org`, `7-zip.org`) were not fetched live; binary facts were verified directly against the sample files and Python stdlib decoders (`zlib`, `lzma`). Browser visual/a11y tests (`test/anatomyviz.py`, `test/a11y.py`, `test/links.py`, `test/offline.py`) were not run in this review pass.
