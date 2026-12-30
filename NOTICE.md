# Work by others in this repository

CODEX_LMS is under the [MIT License](LICENSE). It contains or builds on the following work. Thank you to everybody who made it and let others use it.

| Work | By | Licence | Where |
| --- | --- | --- | --- |
| [Apex](https://github.com/penpalabs/apex), 313 interactive protocol and system labs | pen-pal and the Apex contributors | MIT, [full text](packages/apex/vendor/LICENSE) | `packages/apex/`, `src/ws-apex.js`, `src/packs/apex.js.gz` |
| [File Anatomy](https://github.com/CycleChain/fileanatomy), 96 file-format parsers with their samples, texts, patterns and articles. The copy is unchanged; the build takes the English texts only and lets them speak of this book's lab | Copyright 2026 CycleChain. This product includes software developed at CycleChain (https://github.com/CycleChain) | Apache-2.0, [full text](packages/anatomy/vendor/LICENSE), [NOTICE](packages/anatomy/vendor/NOTICE) | `packages/anatomy/` |
| [ImHex-Patterns](https://github.com/WerWolv/ImHex-Patterns), 312 patterns that describe file formats, with their helper files and includes. Unchanged, kept apart from the code of this book, and shown as text | WerWolv and the ImHex-Patterns contributors, named in each file | GPL-2.0, [full text](packages/anatomy/imhex/LICENSE), unless a file names another licence. **The MIT licence of this book does not cover them** | `packages/anatomy/imhex/` |
| [fflate](https://github.com/101arrowz/fflate) 0.7.5, used by those parsers | Arjun Barrett | MIT | installed by npm for `packages/anatomy/` |
| File Anatomy format parsers (FLAC, Ogg, AAC, Matroska, XZ, 7-Zip, Java class, TIFF), adapted to strip Turkish text and tour code and run inside `fmtanat` | CycleChain | Apache-2.0, [full text](packages/fileanatomy/LICENSE) and [notice](packages/fileanatomy/NOTICE) | `packages/fileanatomy/`, `src/packs/anatomy.js.gz` |
| [corkami/pics](https://github.com/corkami/pics), posters of file formats, reduced in size and converted to AVIF. Every card in the book names the author and links to the original | Ange Albertini | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `data/posters/` |
| The idea of the poster generator, and the method of the polyglot builder, which follows [mitra](https://github.com/corkami/mitra). The code was written for this book | Ange Albertini | mitra: MIT | `labs/projects/poster/`, `src/ws-9-polybuild.js` |
| [sql.js](https://github.com/sql-js/sql.js), SQLite compiled to WebAssembly | the sql.js authors. [SQLite](https://www.sqlite.org/copyright.html) itself is in the public domain | MIT | `src/packs/sqljs.js.gz`, `src/packs/sqlite.wasm.gz` |
| [fflate](https://github.com/101arrowz/fflate) 0.8.3 (`gunzipSync` only), decompression for the single-file bundle | Arjun Barrett | MIT | `tools/bundle/inflate.min.js` |
| [Pyodide](https://pyodide.org/), Python compiled to WebAssembly | the Pyodide contributors | MPL-2.0 | `dist/py/` |
| Inter and JetBrains Mono | the Inter and JetBrains Mono project authors | SIL Open Font License 1.1 | embedded in `dist/index.html` |
| MNIST, handwritten digits. The two digit readers were trained on it, and a few sample pictures are included | Yann LeCun, Corinna Cortes and Christopher J. C. Burges, from data of the US National Institute of Standards and Technology | CC BY-SA 3.0 for the pictures | `src/packs/digits.bin.gz`, `labs/projects/digits/` |
| [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). The book contains the vectors it computed for the search lab and not the model | the sentence-transformers authors | Apache-2.0 | `data/raglab/` |
| [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily), temperatures of six weather stations, condensed to one figure per year | M. J. Menne and others, NOAA National Centers for Environmental Information, [doi:10.7289/V5D21VHZ](https://doi.org/10.7289/V5D21VHZ) | public domain in the United States | `labs/projects/climate/years.json` |

BitGPT, the small language model in the AI chapters, was trained for this book on the text of this book (`tools/models/train_bitgpt.py`).

All other sample files, captures, logs, keys and certificates were made for the book by the programs in `tools/`. The names, addresses and events in them are invented.
