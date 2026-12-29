# Brief: Open Any File: How to Read a Sheet

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `file-anatomy` |
| Subtitle | One lab, 96 formats: open a file, follow a reader through it, and say what every byte is for. |
| Placement | part `algo`, `file='0340-file-anatomy.gm'`, `after='video'`, sidebar group "File anatomy" |
| Needs | `formats`, `codes`, `py-files` |
| Level and time | intermediate, about 75 minutes by the formula (each sheet counts 5) |
| Sheets | 0 |

## Opening situation

A file arrives with the wrong name and no explanation. The reader has seen formats one at a time; this chapter gives the method that works on all of them, and the lab that the next nine chapters use.

## Sections and their IDs

1. `sheet`: the parts of a sheet, on the AAC sample described in words and one picture (the sheet itself stands in `sound-files`): ribbon, tour, bytes, fields, samples, questions
2. `tour`: read order is not byte order. Two short tours side by side: AAC runs forwards, ZIP starts at the end. Link to `formats#direction`
3. `find`: the index of all sheets (lab `anatomyindex`: search by name, extension, first bytes or chapter, then jump), and a table of the formats marked `link` in `coverage.csv`, each with its ImHex pattern on GitHub
4. `own`: open a file of your own; what the lab does not do (limits, 16 MiB, nothing leaves the page)
5. `left-over`: bytes that nothing points to: overlays, padding, embedded files, memory fill patterns. Link to `sec-files`
6. `pattern`: describe a format so that a tool can read it: the AAC `.ksy` and `.hexpat` side by side, line by line. **New to the book**
7. `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Write the ten-line Python reader that walks a chain of length-prefixed records (a made-up format, given as bytes in the exercise), and stops cleanly on a length that is too large
- Write the Kaitai description of a 12-byte header and compare its result with a table
- Name a file from its first 16 bytes: six cases, two of them ambiguous

The builder gives them new IDs that begin with `file-anatomy-`. An answer may not be readable from the sheet.

## Careful

The general articles overlap with `formats`, `codes` and `sec-files`, which stay the homes. Take only what those chapters do not say.

## Articles to draw on

- `packages/anatomy/vendor/content/blog/magic-numbers/en.md`
- `packages/anatomy/vendor/content/blog/file-signatures-guide/en.md`
- `packages/anatomy/vendor/content/blog/container-formats-chunks-boxes-atoms/en.md`
- `packages/anatomy/vendor/content/blog/compression-inside-files/en.md`
- `packages/anatomy/vendor/content/blog/file-forensics-overlays-polyglots-carving/en.md`
- `packages/anatomy/vendor/content/blog/file-metadata-and-privacy/en.md`
- `packages/anatomy/vendor/content/blog/smallest-valid-files/en.md`
- `packages/anatomy/vendor/content/blog/memory-fill-patterns/en.md`
