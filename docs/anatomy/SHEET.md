# The shelf and its sheets: what the widget shows and how it is built

A **shelf** is one widget in one reference section. It lists formats in groups; the reader picks one and its **sheet** opens in the same place. The model of a sheet is the AAC page in Gotti's reading folder (`Audio/AAC/index.html`). It keeps every part of that page and wears the book's own look (`docs/ui/STYLE.md`).

```
┌ Sound files ──────────────────────────────────── [Expand] ┐
│ Plain samples  [WAV] [RF64] [AIFF] [CAF]                   │
│ Codecs         [FLAC] [MP3] [AAC] [Ogg]                    │
├ AAC ───────────────────────────────────────────────────────┤
│ Sample [LC mono 22 kHz ▾]   [Open a file…]                 │
│ sample.aac · AAC · 766 bytes · 20 fields · 5 regions       │
│ ▌Frame 0▐ ▌Frame 1▐ ▌Frame 2▐ ▌Frame 3▐ ▌Frame 4▐  ribbon  │
│ [← Back]  Step 2 of 6: Next byte, 0x5C: profile 1 … [Next →]│
│ [Bytes] [Structure map]            │ Raw data block        │
│ 0000  FF F1 5C 40 1A 3F FC 01 …    │ 202 bytes at 0x7      │
│ 0010  E7 38 F5 CF 8F F1 AB 93 …    │ 01 34 55 2A 69 77 …   │
│ [←] 0x0 – 0xFF [→]  Go to [0x20]   │ bits · as a number    │
│ ● signature ● header ● size …      │ [Find a field…] list  │
├────────────────────────────────────┴───────────────────────┤
│ ▸ Reading: Inside an AAC file, byte by byte                │
│ ▸ Structure, specification and limits                      │
│ ▸ Questions and answers · 9                                │
│ ▸ Samples to download · 4                                  │
│ ▸ Patterns: aac.ksy, aac.hexpat, ImHex adts.hexpat         │
│ ▸ Web references · 6 (need the internet)                   │
│ Sheet from File Anatomy (Apache-2.0), changed for this book│
└────────────────────────────────────────────────────────────┘
```

## Files

| File | Holds |
| --- | --- |
| `src/ws-anatomy.js` | the shelf: `window.__widgets.anatomy(args)`, and the index: `window.__widgets.anatomyindex(args)` |
| `src/anatomy.add.css` | its styles, only tokens and sizes from `docs/ui/STYLE.md` |
| `test/anatomyviz.py` | the browser test, modelled on `test/apexviz.py` |
| `src/packs/anatomy.js.gz`, `anatomy-data.json.gz`, `anatomy-imhex.json.gz` | built by `npm run anatomy`, never by hand |

## Data it gets

- `args`: `{id, title, about, groups: [[group, [{id, name, exts}]]]}` from `SHELF()` in `chapters/anatomy.py`. The list of formats needs no pack.
- `await __pack('anatomy')`: a script. Put it into a `<script>` element once, as `src/ws-apex.js` does with its pack. It sets `window.__anatomy`: `open(bytes)`, `fieldAt`, `findFields`, `mapSvg`, `bitfield`, `hasBits`, `readings`. The types stand in `packages/anatomy/src/index.ts`.
- `JSON.parse(await __pack('anatomy-data'))` is `{formats, articles}`. `formats[id]`: `name, exts, mime, summary, sampleNote, samples[{id, file, label, note, bytes, b64}], spec{intro, mapped, limits, links}, faq[{q, a}], articles[{slug, title}], links[[text, url]], patterns[[name, text]], imhex[path]`. `articles[slug]` is Markdown (headings, lists, tables, code, links); a link to `anatomy:KEY` opens a sheet, one to `anatomy-article:SLUG` an article.
- `JSON.parse(await __pack('anatomy-imhex'))`: `{licence, topics{topic: [path]}, files{path: text}}`. Unpacked only when somebody opens a pattern.
- `window.__anatomyOpen(id)` goes to the shelf that holds the format and opens its sheet. The index and links from posters use it.
- `open()` returns `{model, bytes, faults}`. `model.fields[{o, n, k, name, val, desc, gi, bad, bits}]`, `model.groups[{name, o, n, fs}]`, `model.tour[{o, n, say}]`. Fields are sorted and leave no hole.

## Behaviour

1. The shelf shows its list at once and unpacks nothing until a format is picked. It remembers the last pick for the visit. Without `DecompressionStream` it says which browser it needs.
2. A sample opens on byte 0 with nothing selected. Changing the sample resets the tour.
3. One selection for everything: ribbon, byte, map node, field and tour step always show the same field.
4. Bytes: 16 columns, 8 below 600 px, in pages of 256 bytes. The offset box takes decimal and `0x`.
5. Colour is never the only sign. The seven kinds (`sig hdr len dat chk str gap`) map to `--an1` to `--an7` and are named in the legend and in the inspector.
6. A field that the parser marks as wrong (`bad`) says so in words.
7. `[text](url)` in `spec` becomes a link, and an article is rendered from its Markdown by building elements. Everything else from the pack is text: use `textContent`, except for the strings from `mapSvg` and `bitfield`, which escape their values themselves (`esc` in `vendor/src/core/bytes.ts`).
8. **Open a file…** reads up to 16 MiB in the page. A file of another placed format switches to its fields and says so; an unknown one shows raw bytes and the best guess.
9. A sample downloads under its own name through a blob. Samples of programs carry the words "read it, do not run it".
10. An ImHex pattern is shown unchanged, with its path, a link to its source, its licence line, and a button for the full licence text. It downloads as a file of its own.
11. Printing opens the details and prints the text, not the bytes.
12. Everything works from the keyboard, every button has a name, and nothing moves with `prefers-reduced-motion`.
13. The parser source and its tests are not offered to readers.
14. The terminal reader shows its usual "only in the page" line. Nothing to do there.

## The index (`anatomyindex`)

A search box over name, extension and shelf, filtered by **Images · Video · Codecs · Sound · File formats**. Codecs are the group "Codecs" of `sound#sound-files` and all of `codes#codec-files`; FLAC, MP3, AAC and Ogg answer to Sound as well. File formats are the shelves of `file-reference`. One row per placed format opens its sheet through `__anatomyOpen`. The formats marked `pattern` in `coverage.csv` have a row too: it opens the ImHex pattern as text. The rows are an argument made at build time from `placement.json`, `formats.json` and `imhex.json`.

## Sheets of our own

The 40 formats marked `write` in `coverage.csv` have no parser. Each is one program in `tools/anatomy_own/KEY.py` that writes the sample and its fields **in the same step**, so that they cannot disagree, into `packages/anatomy/own/KEY.json`: the same keys as an entry of `anatomy-data.json`, and in each sample a `model` with `fields`, `groups` and `tour`. `build.mjs` merges them; the sheet uses `sample.model` instead of `open()`. A file that the reader opens is then shown as raw bytes, and the sheet says so. A test checks that the fields cover each sample without a hole and that `--check` reproduces every file.

## Tests that must exist

- Every format of every placed shelf opens, in light at 1180 px and dark at 390 px; no wider than its card; no request leaves the page; no button without a name.
- AAC: 5 regions, 20 fields, tour of 6 steps; selecting byte `0x2` selects "Profile and sample rate" with the value "AAC LC, 22050 Hz"; the 9 questions and the article are there.
- A file made of a PNG with bytes added at its end names the added bytes.
- A damaged file (one byte cut from the end of `sample.zip`) says what is wrong and does not throw.
- An empty file, a file of one byte and a file of 16 MiB + 1 each give a sentence, not an error.
- `<img src=x onerror=…>` as a file name inside a ZIP is shown as text.
- Opening ten formats one after the other unpacks each pack once, and leaves one sheet in the page.
