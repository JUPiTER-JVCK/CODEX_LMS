# Terminal App and Single-File Bundle

Use Node 20.19 or later. Download `CODEX_LMS.html` from [GitHub Releases](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases) and run `node CODEX_LMS.html`. If you download the separate terminal reader, run `node codex-tui.mjs --book path/to/index.html` with a built or extracted copy of the book.

| Key | Action |
| --- | --- |
| `?` | Open the keyboard help |
| `b` | Toggle the book's contents |
| `/` | Search |
| `q` | Quit |

The sidebar docks on wide terminals and opens as a drawer on narrower ones. A part in that list can be collapsed. The TUI includes terminal versions of selected labs. For browser playgrounds, open the same chapter in the browser or Apple reader.

## Build the terminal reader from source

```sh
npm ci
npm run tui:build
node apps/tui/dist/codex-tui.mjs
```

Run `npm run tui` to start it from the workspace during development. On macOS the TUI shares reading state with the [Apple app](Apple-App-macOS-and-iOS.md). Set `CODEX_LMS_STATE` to choose a different file for the TUI.

## Use the single-file release from the terminal

| Command | Result |
| --- | --- |
| `node CODEX_LMS.html --list` | List the chapters. |
| `node CODEX_LMS.html --html` | Serve the page on loopback and open it in a browser. |
| `node CODEX_LMS.html --extract DIR` | Extract the page, Python runtime, terminal reader, and Mac ZIP if included. |
| `node CODEX_LMS.html --app` | Install and open the embedded app on macOS. Add `--to DIR` to choose the installation directory. |
| `node CODEX_LMS.html --version` | Show the version, which is the [number of its CI run](Architecture-Build-and-Testing.md#versions-and-releases). |
| `node CODEX_LMS.html --help` | Show the available options. |

To assemble the single file yourself, build the terminal reader and run `python3 tools/bundle.py --out out/CODEX_LMS.html`. Include a locally built Mac app ZIP with `--app PATH_TO_ZIP`. See [Architecture, Build, and Testing](Architecture-Build-and-Testing.md).
