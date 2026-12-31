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
│ [Bytes] [Structure map] [Byte map] │ Raw data block        │
│ [Entropy graph] [Block sizes]      │                       │
│ [Strings] [Pixels, if available]   │                       │
│ 0000  FF F1 5C 40 1A 3F FC 01 …    │ 202 bytes at 0x7      │
│ 0010  E7 38 F5 CF 8F F1 AB 93 …    │ 01 34 55 2A 69 77 …   │
│ [←] 0x0 – 0xFF [→]  Go to [0x20]   │ bits · as a number    │
│ ● signature ● header ● size …      │ [Find a field…] list  │
├────────────────────────────────────┴───────────────────────┤
│ ▸ Reading · 1                                              │
│ ▸ Structure, specification and limits                      │
│ ▸ Questions and answers · 9                                │
│ ▸ Samples to download · 4                                  │
│ ▸ Patterns: aac.ksy, aac.hexpat, ImHex adts.hexpat         │
│ ▸ Web references · 4 (need the internet)                   │
│ Sheet from File Anatomy (Apache-2.0), changed for this book│
└────────────────────────────────────────────────────────────┘
```

## Files

| File | Holds |
| --- | --- |
| `src/ws-anatomy.js` | the shelf: `window.__widgets.anatomy(args)`, and the index: `window.__widgets.anatomyindex(args)` |
| `src/ws-anatomy-views.js` | map, entropy, block-size, string and pixel views linked to the selected byte |
| `src/anatomy.add.css` | its styles, only tokens and sizes from `docs/ui/STYLE.md` |
| `test/anatomyviz.py` | the browser test, modelled on `test/apexviz.py` |
| `src/packs/sheets.js.gz`, `sheets-data.json.gz`, `sheets-imhex.json.gz` | built by `npm run anatomy`, never by hand |

## Data it gets

- `args`: `{id, title, about, groups: [[group, [{id, name, exts}]]]}` from `SHELF()` in `chapters/anatomy.py`. The list of formats needs no pack.
- `await __pack('sheets')`: a script. Put it into a `<script>` element once, as `src/ws-apex.js` does with its pack. It sets `window.__anatomy`, including `open(bytes)`, `fieldAt`, `findFields`, `mapSvg`, `bitfield`, `hasBits`, `readings` and the vendored visual, string and raster helpers. The exports stand in `packages/anatomy/src/index.ts`.
- `JSON.parse(await __pack('sheets-data'))` is `{formats, articles}`. `formats[id]`: `name, exts, mime, summary, sampleNote, samples[{id, file, label, note, bytes, b64}], spec{intro, mapped, limits, links}, faq[{q, a}], articles[{slug, title}], links[[title, url, site]], patterns[[name, text]], imhex[path]`. `articles[slug]` is Markdown (headings, lists, tables, code, links); a link to `anatomy:KEY` opens a sheet, one to `anatomy-article:SLUG` an article.
- `JSON.parse(await __pack('sheets-imhex'))`: `{licence, topics{topic: [path]}, files{path: text}}`. Unpacked only when somebody opens a pattern.
- `window.__anatomyOpen(id)` goes to the shelf that holds the format and opens its sheet. The index and links from posters use it.
- `open()` returns `{model, bytes, faults}`. `model.fields[{o, n, k, name, val, desc, gi, bad, bits}]`, `model.groups[{name, o, n, fs}]`, `model.tour[{o, n, say}]`. Fields are sorted and leave no hole.

## Behaviour

1. The shelf shows its list at once and unpacks nothing until a format is picked. It remembers the last pick for the visit. Without `DecompressionStream` it says which browser it needs.
2. A sample opens with its first field selected. Changing the sample resets the tour and selection.
3. The ribbon, byte grid, structure map, field list, tour and visual views share one byte and field selection. Clicking a visible mark selects its byte or the first byte of its field. The tour identifies selections outside its steps.
4. Bytes has 16 columns, 8 at 600 px and below, and pages of 256 bytes. The offset box takes decimal and `0x`. The searchable field list sits below the inspector above 700 px and opens as a Fields tab on narrower screens.
5. The seven kinds (`sig hdr len dat chk str gap`) use distinct, solid fills and text contrast of at least 4.5:1 in both themes. Neighbouring ribbon regions have different fills. Names in the legend and inspector, byte labels and a selection outline convey the same information without relying on colour.
6. A field that the parser marks as wrong (`bad`) says so in words.
7. `[text](url)` in `spec` becomes a link. Articles sit under one **Reading · N** disclosure, with format-focused reading before related material. The catalogue omits passing mentions. Web references show a readable title and site, with one link per destination page. The Markdown renderer builds elements. Text from the packs is inserted as text except for the vendored renderers (`mapSvg`, `bitfield`, `entropySvg`, `byteMapLegend` and `blocksHtml`), which escape their values.
8. **Open a file…** reads up to 16 MiB in the page. A file of another placed format switches to its fields and says so; an unknown one shows raw bytes and the best guess.
9. A sample downloads under its own name through a blob. Samples of programs carry the words "read it, do not run it".
10. An ImHex pattern is shown unchanged, with its path, a link to its source, its licence line, and a button for the full licence text. It downloads as a file of its own.
11. Printing opens the details and prints the text, not the bytes.
12. Everything works from the keyboard, every button has a name, and nothing moves with `prefers-reduced-motion`.
13. The parser source and its tests are not offered to readers.
14. The terminal reader shows its usual "only in the page" line. Nothing to do there.
15. Cross-links to the rest of the book: JPEG and HEIC (with AVIF) are taught in `images#jpeg` and `images#heic`, PNG also in `images#png`, and `images#which-format` compares them. FLAC, Ogg, AAC, Matroska, XZ, 7-Zip, Java class and TIFF also have labs in `posters#explorer`, and their sheets or shelves may link there in one sentence.

### Views

- **Structure map** opens on the selected region, fitted in full from its left edge. Select **Full map** to see the file tree. **Rotate** changes the direction of the tree. **Zoom out**, **Zoom in** and **Fit** control its scale. The vendored map's node limits still apply, with all fields searchable.
- **Byte map** offers **Byte class** and **Entropy** colour modes. Squares follow a Hilbert curve. Path selection is by byte or by the start of the square's block if it covers several bytes.
- **Entropy graph** plots Shannon entropy in bits per byte over windows and shows the selected offset and its window value.
- **Block sizes** displays region sizes as **Bars** or a **Treemap** on a log scale and reports the payload and structure totals.
- **Strings** lists and filters printable ASCII and UTF-16LE runs with their byte offsets.
- **Pixels** appears only when the parser describes a raster. It displays the stored pixels with their byte offsets. Large rasters use a sampled preview.
- The byte and pixel maps use Canvas for the cells and a separate selection marker. Keyboard arrows traverse those cells and the entropy graph. The inspector and field list provide a text path to the same data.

## The index (`anatomyindex`)

Search by name, extension or group and filter by **All**, **Images**, **Video**, **Sound**, **Codecs** or **File formats**. The 135 placed formats open their sheets through `__anatomyOpen`. FLAC, MP3, AAC and Ogg appear under both Sound and Codecs.

**Pattern only** lists 165 topics whose ImHex files do not appear on any sheet. This includes ZLIB, CHM, DOS MZ, NE, NRO, PEF, IP and Ethernet, and PCAPNG. The 165 topics cover 230 files. Together with the 82 files on sheets, they account for all 312 patterns. The panel opens patterns as text and includes the source, licence and download. Both the index and the sheets unpack `sheets-imhex` on demand.

The build derives these lists from `placement.json`, the format catalogue and `imhex.json`. The topic folders Images, Video, Audio and Compression map to the corresponding categories. All other topics fall under File formats.

## Sheets of our own

The 39 formats marked `write` in `coverage.csv` have no parser. Each is one program in `tools/anatomy_own/KEY.py` that writes the sample and its fields **in the same step**, so that they cannot disagree, into `packages/anatomy/own/KEY.json`: the same keys as an entry of `sheets-data.json`, and in each sample a `model` with `fields`, `groups` and `tour`. `build.mjs` merges them; the sheet uses `sample.model` instead of `open()`. A file that the reader opens is then shown as raw bytes, and the sheet says so. A test checks that the fields cover each sample without a hole and that `--check` reproduces every file.

## Tests that must exist

- Every format of every placed shelf opens, in light at 1180 px and dark at 390 px; no wider than its card; no request leaves the page; no button without a name.
- AAC has 5 regions, 20 fields and 6 tour steps. The first field is selected on open. Byte `0x2` selects "Profile and sample rate" with the value "AAC LC, 22050 Hz" and tour step 2. The 9 questions and the article are under their own disclosures.
- Exercise both byte-map modes, the entropy graph, both block-size views, Strings and a raster fixture. Verify shared selection, the fitted region and full map controls, the desktop field list, and all seven colour pairs in both themes.
- A file made of a PNG with bytes added at its end names the added bytes.
- A damaged file (one byte cut from the end of `sample.zip`) says what is wrong and does not throw.
- An empty file, a file of one byte and a file of 16 MiB + 1 each give a sentence, not an error.
- `<img src=x onerror=…>` as a file name inside a ZIP is shown as text.
- Opening ten formats one after the other unpacks each pack once, and leaves one sheet in the page.
