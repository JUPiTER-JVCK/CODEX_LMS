# The sheet: what one file-anatomy widget shows and how it is built

The model is the AAC page in Gotti's reading folder (`Audio/AAC/index.html`). The sheet keeps every part of that page and wears the book's own look (`docs/ui/STYLE.md`).

```
┌ AAC ───────────────────────────────────────────── [Expand] ┐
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
│ ▸ Structure, specification and limits                      │
│ ▸ Questions and answers · 9                                │
│ ▸ Samples to download · 4                                  │
│ ▸ Patterns: aac.ksy, aac.hexpat                            │
│ ▸ Web references · 6 (need the internet)                   │
│ Sheet from File Anatomy (Apache-2.0), changed for this book│
└────────────────────────────────────────────────────────────┘
```

## Files

| File | Holds |
| --- | --- |
| `src/ws-anatomy.js` | the sheet: `window.__widgets.anatomy(args)` and the index: `window.__widgets.anatomyindex(args)` |
| `src/anatomy.add.css` | its styles, only tokens and sizes from `docs/ui/STYLE.md` |
| `test/anatomyviz.py` | the browser test, modelled on `test/apexviz.py` |
| `src/packs/anatomy.js.gz`, `src/packs/anatomy-data.json.gz` | built by `npm run anatomy`, never by hand |

## Data it gets

- `args`: `{id, title, about}` from `SHEET()` in `chapters/anatomy.py`.
- `await __pack('anatomy')`: a script. Put it into a `<script>` element once, as `src/ws-apex.js` does with its pack. It sets `window.__anatomy`: `open(bytes)`, `fieldAt`, `findFields`, `mapSvg`, `bitfield`, `hasBits`, `readings`. The types stand in `packages/anatomy/src/index.ts`.
- `JSON.parse(await __pack('anatomy-data'))[id]`: `name, exts, mime, summary, sampleNote, samples[{id, file, label, note, bytes, b64}], spec{intro, mapped, limits, links}, faq[{q, a}], articles, links[[text, url]], patterns[[name, text]]`.
- `open()` returns `{model, bytes, faults}`. `model.fields[{o, n, k, name, val, desc, gi, bad, bits}]`, `model.groups[{name, o, n, fs}]`, `model.tour[{o, n, say}]`. Fields are sorted and leave no hole.

## Behaviour

1. The sheet unpacks when it comes within 700 px of the screen, not before. Before that it shows its title, `about` and a fixed height. Without `DecompressionStream` it says which browser it needs.
2. A sample opens on byte 0 with nothing selected. Changing the sample resets the tour.
3. One selection for everything: ribbon, byte, map node, field and tour step always show the same field.
4. Bytes: 16 columns, 8 below 600 px, in pages of 256 bytes. The offset box takes decimal and `0x`.
5. Colour is never the only sign. The seven kinds (`sig hdr len dat chk str gap`) map to `--an1` to `--an7` and are named in the legend and in the inspector.
6. A field that the parser marks as wrong (`bad`) says so in words.
7. `[text](url)` in `spec` becomes a link. Everything else from the pack is text: use `textContent`, except for the strings from `mapSvg` and `bitfield`, which escape their values themselves (`esc` in `vendor/src/core/bytes.ts`).
8. **Open a file…** reads up to 16 MiB in the page. A file of another placed format switches to its fields and says so; an unknown one shows raw bytes and the best guess.
9. A sample downloads under its own name through a blob. Samples of programs carry the words "read it, do not run it".
10. Printing opens the details and prints the text, not the bytes.
11. Everything works from the keyboard, every button has a name, and nothing moves with `prefers-reduced-motion`.
12. The terminal reader shows its usual "only in the page" line. Nothing to do there.

## The index (`anatomyindex`)

A search box over name, extension, summary and chapter; one row per placed format with a link to `#CHAPTER/KEY`. It takes its rows as an argument from `packages/anatomy/formats.json` at build time, filtered by `used.json`, so it needs no pack. Below it stands a plain table of the formats marked `link` in `coverage.csv`.

## Tests that must exist

- Every placed sheet starts, in light at 1180 px and dark at 390 px; no wider than its card; no request leaves the page; no button without a name.
- AAC: 5 regions, 20 fields, tour of 6 steps; selecting byte `0x2` selects "Profile and sample rate" with the value "AAC LC, 22050 Hz"; the 9 questions are there.
- A file made of a PNG with bytes added at its end names the added bytes.
- A damaged file (one byte cut from the end of `sample.zip`) says what is wrong and does not throw.
- An empty file, a file of one byte and a file of 16 MiB + 1 each give a sentence, not an error.
- `<img src=x onerror=…>` as a file name inside a ZIP is shown as text.
- Ten sheets in one chapter scroll without unpacking a pack twice.
