# Architecture, Build, and Testing

| Path | Role |
| --- | --- |
| `chapters/` | Python chapter sources and authoring helpers. |
| `data/` | The older chapters (`base/`), `parts.json`, `placements.json`, `redirects.json`, `part_openers.json`, expected output cache, practice databases, posters, and sample data. |
| `labs/` | Files the reader downloads: build projects, Field Projects, containers, radio, and wireless captures. |
| `src/` | Reader, styles, browser runtime bridges, widget integrations, and the packs the page unpacks on demand. |
| `packages/widgets/`, `packages/labs/` | Shared widget logic and browser views. |
| `packages/apex/` | The vendored protocol and system labs of [Apex](https://github.com/penpalabs/apex) and the frame they run in. |
| `packages/anatomy/` | File Reference sheets. |
| `packages/fileanatomy/` | Format Explorer parsers. |
| `dist/` | Reader HTML, structured table of contents, and offline Python runtime. |
| `apps/tui/` | Terminal reader and terminal widgets. |
| `apple/` | SwiftUI reader and the CodexCore library. |
| `test/`, `tools/` | Integration tests, generators, and packaging. |

Sources of material from other projects and their licenses are listed in [NOTICE.md](../../NOTICE.md).

## Build from a checkout

Use Python 3 and Node 20.19 or later. CI uses Python 3.12 and Node 22. From a clean Mac checkout, run [`bash tools/setup_mac.sh`](../../tools/setup_mac.sh) to prepare the tools, test browsers and baseline build. Then use `source ~/codex-venv/bin/activate` in each new shell.

```sh
npm ci
python3 tools/chapters.py
python3 tools/build.py
npm test
```

`tools/chapters.py` writes generated chapters to `data/new/`. `tools/build.py` merges those chapters with the older ones in `data/base/`, one file for each chapter, and with the values, lab files and missions in `data/book.json`. It orders them using `data/parts.json`, applies `data/placements.json`, reads `data/redirects.json` and `data/part_openers.json`, then writes `dist/index.html`, `dist/toc.json`, and the artifact-host fragment `pub.html`. Review changes to the committed HTML and table of contents whenever the sources change.

`data/placements.json` holds what does not belong in a chapter source. `move` puts a chapter into another part or changes its place in the order, `sections` groups neighbouring chapters under a heading in the sidebar, `also` lists a chapter under a second part without moving it, `art` holds the caption of a chapter's opening picture (`src/ws-9-art-*.js` draws it), and `add` appends labs, posters, or paragraphs to the end of a section. The build stops if a section names chapters that are not next to each other. `data/redirects.json` maps an old chapter or section address to the place that holds that content now. `data/part_openers.json` holds the opening text of each part, shown on Contents and above the first chapter of the part.

The browser styles set the main reading column to a maximum of 856 CSS px and use a 15 px body font. Inter and JetBrains Mono are bundled. The tests check that terminal output and ASCII diagrams keep their alignment.

## Rebuild the packs

The page carries larger pieces as compressed packs in `src/packs/` and opens them when a lab needs them. Each has a generator. Run one after changing what it reads, then build the book again.

| Command | Writes |
| --- | --- |
| `python3 tools/officelab.py` | The practice database `office` from the logs of the detective project. |
| `python3 tools/sqllab.py` | SQLite and the practice databases in `data/sqllab/`. |
| `python3 tools/sqllab.py --results` | The query results that a chapter shows before anything runs. Run `tools/chapters.py` before and after it. |
| `npm run apex` | `src/ws-apex.js` and the pack with the Apex labs that some chapter uses. |
| `npm run labs` | `src/ws-labs.js` from `packages/widgets` and `packages/labs`. |
| `npm run anatomy` | `src/packs/sheets*.gz` and `packages/anatomy/used.json`. |
| `npm run fileanatomy` | `src/packs/anatomy.js.gz`. |
| `python3 tools/models/train_bitgpt.py` | The small language model, trained on the text of the book. It needs numpy and PyTorch and takes about ten minutes, so run it only after large changes to the text. |
| `python3 tools/models/train_digits.py`, `python3 tools/models/embed_handbook.py` | The digit classifier and the search index of the retrieval lab. |

## Check generated placements and pages

```sh
for script in add_hack_lab officelab apex_labs sqllab; do
  python3 "tools/${script}.py" --check || exit
done
python3 tools/consistency.py
python3 test/sources.py
```

`tools/sync_docs.py` writes the counts and tables of the README, the [curriculum map](Curriculum-and-Book-Map.md), the [lab index](Learn-to-Code-and-Interactive-Labs.md), [Protocol and System Labs](Protocol-and-System-Labs.md), [Projects](Projects.md), and [Field Projects](Field-Projects-and-iTERMiNAL.md). Run it without `--check` after a build. `tools/add_v3_updates.py` writes the map and the study hours in Welcome. `tools/consistency.py` runs that check and many more: links and their texts, chapter addresses in the wiki, tests and labs, old addresses, saved progress, the chapter lists of all readers, study times, and retired chapter IDs. It needs `npm ci`, because it asks the terminal reader for its list. With `--fix` it repairs link texts after a retitle, counts, and tables. `tools/restructure.py` snapshots the book, checks that nothing listed in the baseline vanished without a ledger row, and compares two versions of a chapter. `tools/audit_phase9.py` checks the README counts, Welcome map, chapter and lab indexes, AI terms, documentation links, and iTERMiNAL version references.

## GitHub Actions

The [CI workflow](../../.github/workflows/ci.yml) is the source for exact commands.

| Job | What it checks or makes |
| --- | --- |
| `version` | The version of this build, made from the number of the run. |
| `classic-site` | Placement checks, Field Project samples, deterministic book build, documentation, Python/JavaScript output pairs, capture and filter fixtures, the consistency of everything that names a chapter, the restructure tool, and cookie rules in Chromium. |
| `browser` | The suites that drive the built page in Chromium, in four shares: labs, links, themes, and offline behavior. |
| `examples` | Every runnable block prints what the chapter shows, every solution passes its check, and every starter fails it. |
| `apex` | Every protocol and system lab starts, reacts, and fits its frame, in both themes, on a desktop and on a phone. |
| `projects` | The code of the build projects, including backup, DNS server, database, certificate authority, and the published site. |
| `labs` | Shared widget and view type checks, JavaScript tests, and rebuilds of the browser lab bundles and packs. |
| `anatomy` | The book’s own sheets match their sources and every sheet opens in Chromium. |
| `tui` | Type checks, unit tests, and pseudo-terminal checks against both the source and the built reader. |
| `apple-app` | CodexCore tests, a signed universal Mac Release build, bundled resources, and an iOS Simulator build. |
| `bundle` | The browser and Node behavior of the single-file release, including embedded Python, archive extraction, and terminal interaction. |
| `package` | The all-in-one package for the Mac, unpacked again, with its signature and all checksums. |
| `prerelease` | A prerelease from a build of `main`, once all the jobs above have passed. |
| `wiki` | Copies `docs/wiki/` to the GitHub wiki from a build of `main`, under the same condition. |

For local browser checks, install the Playwright version pinned in the workflow, install Chromium with `python3 -m playwright install chromium`, and serve `dist/` on port 8765. To test two checkouts at the same time, give each server a port of its own and set `CODEX_PORT` for the tests: `CODEX_PORT=8766 python3 test/links.py`. A test stops if the server shows another book than its own checkout. For local native builds, see the [Apple app guide](Apple-App-macOS-and-iOS.md).

```sh
python3 test/blocks.py ai-rag sql          # the examples of two chapters
python3 test/blocks.py --all --jobs 4      # all of them, about ten minutes
python3 test/apexviz.py 1/3                # a third of the Apex labs
python3 test/links.py --outside            # also asks every external address once
python3 test/projects.py                   # skips what this machine cannot run and says so
```

## Versions and releases

The version is the number of the CI run with a dot between the digits, so run 149 is 1.4.9. Nobody writes it by hand. The terminal reader, the single file, and the Apple app receive it when CI builds them, and a build from a checkout calls itself a development build. If an older release already has the number, the run takes the next free one.

Every run on `main` that passes becomes a prerelease with that number and the files CI has tested. To make it a release, open it on the [Releases page](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases), choose **Edit**, clear **Set as a pre-release**, tick **Set as the latest release**, and update it. Nothing is built again.

The [second workflow](../../.github/workflows/release-mac.yml) builds the files for a release that you publish by hand under a tag of your own.

## The GitHub Wiki

The wiki on GitHub is a copy of `docs/wiki/`. Each build of `main` that passes every check publishes it, so edit the files here and not the wiki itself: the next build writes over changes made there.

### Preview or copy by hand

Use a separate checkout of the repository's Wiki after the first Wiki page exists. Run these commands from the repository root.

```sh
tools/sync_wiki.sh /path/to/CODEX_LMS.wiki
tools/sync_wiki.sh --apply /path/to/CODEX_LMS.wiki
git -C /path/to/CODEX_LMS.wiki diff
git -C /path/to/CODEX_LMS.wiki status --short
```

The script copies the managed pages, converts links between them to page routes, and links to repository files at the current checkout's commit. Use a commit available on GitHub before publishing the Wiki. Review and commit the resulting Wiki changes in its own checkout before publishing.
