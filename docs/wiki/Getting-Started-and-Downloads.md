# Getting Started and Downloads

Choose a file on the [GitHub Releases page](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases). **Latest** is the release to use. **Pre-release** marks a newer build that has passed all checks and has not been released yet.

| File | What to do with it |
| --- | --- |
| `CODEX_LMS.html` | Open it in a browser for the full offline book, including Python. Run `node CODEX_LMS.html` for the terminal reader. |
| `CODEX_LMS-all.zip` | Extract it on a Mac and open `Start CODEX_LMS.command` to choose between the browser, terminal, and Mac app. |
| `CODEX_LMS-mac.zip` | Extract it and open the universal `CODEX_LMS.app`. See the [Apple app guide](Apple-App-macOS-and-iOS.md). |
| `codex-tui.mjs` | Run `node codex-tui.mjs --book path/to/index.html` with a built or extracted copy of the book. |
| `SHA256SUMS.txt` | Download it alongside the files you want to verify. |

To verify all files listed in `SHA256SUMS.txt`, put them in the same directory and run `shasum -a 256 -c SHA256SUMS.txt` on macOS or `sha256sum -c SHA256SUMS.txt` on Linux. For one download, compute its SHA-256 and compare it with the matching line.

## Preview a checkout

```sh
python3 -m http.server --directory dist 8765
```

Open [localhost:8765](http://localhost:8765/). This serves the page and its separate Python runtime files from `dist/`. To open the complete book directly from disk with Python, use the release HTML.

New learners can start with **Welcome**, then **Setting Up Your Lab**. The [curriculum map](Curriculum-and-Book-Map.md) lists the chapter route and other starting points.
