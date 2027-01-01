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

Choose the CODEX_LMS scheme and the intended Mac or iOS device in Xcode.

### Run in the iOS Simulator

Install a compatible iOS Simulator runtime and choose a test iPhone or iPad from the available devices. Set `DEVICE` to that device’s identifier and use a dedicated derived-data directory.

```sh
xcrun simctl list devices available
DEVICE='replace-with-test-device-identifier'
BUILD_DIR="$(mktemp -d)"
xcodebuild -project apple/CODEX_LMS.xcodeproj -scheme CODEX_LMS \
  -derivedDataPath "$BUILD_DIR" \
  -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
xcrun simctl boot "$DEVICE"
open -a Simulator
xcrun simctl install "$DEVICE" "$BUILD_DIR/Build/Products/Debug-iphonesimulator/CODEX_LMS.app"
xcrun simctl launch --console-pty "$DEVICE" io.github.codexlms.reader
```

In another terminal, set `DEVICE` to the same identifier before taking a screenshot or opening the web build.

```sh
xcrun simctl io "$DEVICE" screenshot /tmp/codex-lms-simulator.png
python3 -m http.server 8765 --directory dist --bind 127.0.0.1
```

While the server runs, open `http://127.0.0.1:8765/#file-reference/find` in Safari on the simulator. Stop the server with Control-C when finished.

Run `swift test --package-path apple` for CodexCore tests that cover saved state, search, and the table of contents.
