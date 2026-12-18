# Architecture, Build, and Testing

| Path | Role |
| --- | --- |
| `chapters/` | Python chapter sources and authoring helpers. |
| `data/` | Base book, part metadata, expected output cache, and sample data. |
| `src/` | Reader, styles, browser runtime bridges, and widget integrations. |
| `packages/widgets/`, `packages/labs/` | Shared widget logic and browser views. |
| `dist/` | Reader HTML, structured table of contents, and offline Python runtime. |
| `apps/tui/` | Terminal reader and terminal widgets. |
| `apple/` | SwiftUI reader and the CodexCore library. |
| `test/`, `tools/` | Integration tests, generators, and packaging. |

## Build from a checkout

Use Python 3 and Node 20.19 or later. CI uses Python 3.12 and Node 22.

```sh
npm ci
python3 tools/chapters.py
python3 tools/build.py
npm test
```

`tools/chapters.py` writes generated chapters to `data/new/`. `tools/build.py` merges those chapters with `data/book.json`, orders them using `data/parts.json`, then writes `dist/index.html`, `dist/toc.json`, and the artifact-host fragment `pub.html`. Review changes to the committed HTML and table of contents whenever the sources change.

The browser styles set the main reading column to a maximum of 856 CSS px and use a 15 px body font. Inter and JetBrains Mono are bundled. The tests check that terminal output and ASCII diagrams keep their alignment.

## Check generated placements

```sh
for script in add_labs add_figures add_xrefs add_hack_lab add_formats add_itp add_real add_v3_updates; do
  python3 "tools/${script}.py" --check || exit
done
```

## GitHub Actions

The [CI workflow](../../.github/workflows/ci.yml) is the source for exact commands, including the complete chapter selection for `test/blocks.py`.

| Job | What it checks |
| --- | --- |
| `classic-site` | Placement checks, Field Project samples, deterministic book build, Python/JavaScript output pairs, capture and filter fixtures, Chromium suites, themes, and offline behavior. |
| `labs` | Shared widget and view type checks, JavaScript tests, and a rebuild of the browser lab bundle. |
| `tui` | Type checks, unit tests, and pseudo-terminal checks against both the source and the built reader. |
| `apple-app` | CodexCore tests, a signed universal Mac Release build, bundled resources, and an iOS Simulator build. |
| `bundle` | The browser and Node behavior of the single-file release, including embedded Python, archive extraction, and terminal interaction. |

For local browser checks, install the Playwright version pinned in the workflow, install Chromium with `python3 -m playwright install chromium`, and serve `dist/` on port 8765. For local native builds, see the [Apple app guide](Apple-App-macOS-and-iOS.md).

Run `python3 tools/audit_phase9.py` after rebuilding to check the README counts, Welcome map, chapter and lab indexes, AI concept coverage, documentation links, and iTERMiNAL version references.

## Preview the GitHub Wiki sync

Use a separate checkout of the repository's Wiki after the first Wiki page exists. Run these commands from the repository root.

```sh
tools/sync_wiki.sh /path/to/CODEX_LMS.wiki
tools/sync_wiki.sh --apply /path/to/CODEX_LMS.wiki
git -C /path/to/CODEX_LMS.wiki diff
git -C /path/to/CODEX_LMS.wiki status --short
```

The script copies the managed pages, converts links between them to page routes, and links to repository files at the current checkout's commit. Use a commit available on GitHub before publishing the Wiki. Review and commit the resulting Wiki changes in its own checkout before publishing.
