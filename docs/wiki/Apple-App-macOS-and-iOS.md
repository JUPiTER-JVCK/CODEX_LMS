# Apple App for macOS and iOS

The Apple reader pairs a SwiftUI sidebar and native search with the same offline book in WKWebView. Parts in the sidebar open and close. It includes per-chapter progress, back and forward navigation, a section menu, text zoom, and light, dark, and system appearance.

On macOS, the title bar sits over a page-coloured strip that fades smoothly into the page, keeps Back and Forward visible, and fades the Sections and Appearance buttons away as you scroll down a chapter (bringing them back when you scroll up or move the pointer near the top of the window). As you scroll through or jump to a section, its heading replaces the second line beneath the chapter title, returning to the chapter subtitle at the top of the page. When VoiceOver or Reduce Transparency is enabled, the title bar keeps its standard solid appearance while still showing the current section on the second line.

When you download a capture or project kit, macOS opens a Save panel. On iPhone and iPad, the reader saves files in its **Downloads** folder in Files. The Mac reader and terminal app use `~/Library/Application Support/CODEX_LMS/state.json` by default.

## Install or build

Download the universal Mac ZIP from [GitHub Releases](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases) or use the Mac artifact from a successful [CI run](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/workflows/ci.yml).

Build the app on macOS with Xcode 26 and XcodeGen. The generated Xcode project bundles the contents of `dist/`.

```sh
python3 tools/chapters.py
python3 tools/build.py
(cd apple && xcodegen generate)
open apple/CODEX_LMS.xcodeproj
```

Choose the CODEX_LMS scheme and the intended Mac or iOS device in Xcode. For the command-line Simulator build, install a compatible iOS Simulator runtime and run the following command.

```sh
xcodebuild -project apple/CODEX_LMS.xcodeproj -scheme CODEX_LMS \
  -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```

Run `swift test --package-path apple` for CodexCore tests that cover saved state, search, and the table of contents.
