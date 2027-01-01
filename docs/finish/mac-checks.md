# Mac checks

31 December 2026. macOS 26.7.5 and Safari 27.3.1. All fixture servers listened on loopback.

## 2A · Safari Web Inspector

The debug page came from the chapter’s files and both picker pages came from `labs/devtools-project/`. The CORS, Long Task, storage, Temporal and mixed-content fixtures were rebuilt outside the repository from the [research notes](../expand/research/devtools.md).

| Step | Expected from the brief | Seen in Safari 27.3.1 | Book follow-up |
| --- | --- | --- | --- |
| S1 · Debug console | `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16`, page stays at `loading...` | Same error and page text. The Inspector source link points to `app.js:12:17`. | Preserve the historical recording and add the observed column. |
| S2 · CORS | Page catch `TypeError: Load failed`. Console wording needed. | Catch matched. The fixture server returned 200 with no `Access-Control-Allow-Origin` header. Console: `Origin [requesting origin] is not allowed by Access-Control-Allow-Origin. Status code: 200`, `Fetch API cannot load [fixture URL] due to access control checks.`, and `Failed to load resource: Origin [requesting origin] is not allowed by Access-Control-Allow-Origin. Status code: 200`. | Add the Console wording as a versioned recording. |
| S3 · Long tasks | `no long task reported` | The 80 ms busy-loop fixture showed that line on the page and in the Console. Optional timeline recording NOT RUN. | The observer example still applies. |
| S4 · Storage | `indexedDB pi \| cache cached-app`, database `lab` stores `pi` under `router` | Page output matched. Storage showed `lab` → `devices`, key `router`, value `pi`. The cache body matched on the page. The Service Workers submenu was present. A separate worker inspection and a Cache Storage entry were NOT RUN. Cleanup reported zero registrations. | Keep the page output and add the IndexedDB inspection result. |
| S5 · File picker | Missing `showOpenFilePicker` and a working file-input fallback | Original button logged `Unhandled Promise Rejection: TypeError: window.showOpenFilePicker is not a function. (In 'window.showOpenFilePicker()', 'window.showOpenFilePicker' is undefined)`. The shipped fixed page opened the native file chooser through its hidden input. | Record the chooser opened by the shipped page. |
| S6 · Temporal | Safari 26.6.2 raised `ReferenceError: Can't find variable: Temporal` at line 11, column 21 | `Temporal.Now.plainDateISO()` succeeded and the fixture printed `today 2026-12-31`. A first reconstruction attempt used string concatenation and called `PlainDate.valueOf`, so the fixture was corrected to use a template literal and rerun. | Keep the historical error and record that the API now works in this Safari version. |
| S7 · Mixed content | Compare the HTTP control with a loopback HTTPS page and a host-name HTTPS page | The HTTP control printed `loaded http script`. Both HTTPS cases are NOT RUN and optional. Safari showed a certificate warning. | Keep the HTTPS recordings open. |
| S8 · Responsive Design Mode | The mode opens. Record the viewport and simulator option. | The mode opened with a custom 75 × 75 CSS-pixel viewport at 2× pixel ratio. The `Open with Simulator` control was present. | Record the mode and simulator option. |

## 2B · Set-Cookie workbench

Safari 27.3.1 received the eight exact workbench headers over loopback HTTP in a private window. Storage and a follow-up request to `/account/check` agreed on the retained presets.

| Preset | What the HTTP run showed |
| --- | --- |
| Login session | Absent. This host-only `Secure` cookie was refused over HTTP. |
| Preference | Retained with `SameSite=Lax` and the configured one-year expiry. |
| Tracking ID | Absent. The preset’s domain also differs from the loopback host, so this result cannot isolate the `Secure` attribute. |
| Cross-site widget | Absent. This host-only `Secure` cookie was refused over HTTP. |
| No attributes | Retained as a session cookie with default path `/account` and no stored SameSite attribute. |
| Mistake · None without Secure | Retained as a session cookie. Storage showed a dash in SameSite. This run did not measure cross-site delivery. |
| Mistake · Someone else’s domain | Absent. |
| Mistake · __Host- with Domain | Absent. The loopback run also supplies a mismatched domain and uses HTTP, so it cannot isolate the prefix rule. |

The two host-only Secure presets support the plain-HTTP finding for Safari 27.3.1 as well as the chapter’s older Safari observation. The None-without-Secure result supports separating cookie retention from cross-site delivery. HTTPS is NOT RUN and optional.

## 2C · Mac chapter steps

| Chapter | Expected | Seen on macOS 26.7.5 | Book follow-up |
| --- | --- | --- | --- |
| Video | Finder identifies six QuickTime movies. Inspect playback and metadata, repair C, and transcode the original. | Finder showed all six QuickTime movies. QuickTime Player 10.5 playback and Movie Inspector were verified for the original and A. Both showed H.264 at 160 × 120 with 8 kHz 16-bit linear PCM. The one-entry repair opened and played, and Movie Inspector confirmed both tracks. The remaining individual QuickTime playback and Inspector pairs could not all be confirmed after the UI tool timed out. AVFoundation decoded picture and sound for all six files and both repairs. The Python measurement moved C’s first beep from 1.5001 s to 1.0001 s for both repairs. The absolute-path `mdls` call returned null for all four fields under the temporary folder. `avconvert` produced a 45,699-byte, 15 fps copy from the 68,251-byte, 24 fps original. | Record the confirmed results. Keep unverified QuickTime cases open. |
| Streaming | The three known faults are measurable. The live window advances and Safari requests playlists and segments. | Python 3.12.16 served `.ts` as `video/mp2t`. The high peak was 130,096 bit/s against 41,109 declared, mid segment 4 returned 404, and only low segments 0 and 3 started with a key frame. The live sequence advanced and emitted a discontinuity at rollover. Safari 27.3.1 displayed Live Broadcast and requested repeated playlists and segments. | Add the Mac content type and Safari result. |
| Bluetooth | The read-only profiler accepts the Bluetooth selector. Wireshark 5.0 is optional if installed. | `system_profiler SPBluetoothDataType` returned the Bluetooth inventory. Wireshark 4.6.9 is installed. Wireshark 5.0 was NOT RUN. | Record the profiler run without device data. |
| Sound | Report the six headers, play briefly at low gain, and convert to 8 kHz PCM WAV and 128 kbit/s AAC. | `afinfo` reported 48 kHz for the original and copies A and B, 8 kHz for C and D, and 44.1 kHz and about 0.544 s for E. All six `afplay` 2.0 commands exited successfully at gain 0.1. Both `afconvert` commands completed. The generated 129,172-byte speech WAV became 24,942 bytes at 8 kHz PCM and 27,375 bytes as AAC for this run. | Replace the untested-command notes with the observed formats and the version. |
| Images | `sips` reads the developed PNG and writes a Display P3 copy of the same size. | Used the research reference implementation to develop the supplied DNG. `sips` read a 64 × 48 sRGB PNG and wrote a 64 × 48 PNG tagged Display P3. The source was kept. `sips` identified the synthetic DNG as TIFF but returned no dimensions. Preview's visual comparison was NOT RUN. | Record the profile conversion and leave Preview open. |
| Hardware and screens | The commands read inventory without changing it. | `sysctl` returned the three requested values. The read-only hardware and storage, type-list, USB tree, interface options, disk information and display queries all completed. The interface output included both interface options and a separate IPv6 options line. The display report included resolution and a main-display marker. | Record that the commands ran. Omit machine-specific output. |

## 3B · CodexCore and Mac reader

31 December 2026, macOS 26.7.5, Xcode 26.6 (17F113). All 20 CodexCore tests passed. The ad-hoc Debug build and the build with the picker fix both succeeded.

- The existing reading state was backed up to a dated folder under `~/codex-state-backup/` with a local SHA-256 record. The test app wrote `state.json` under the temporary `CFFIXED_USER_HOME`. The original state matched the backup before launch and after both exits.
- Verified startup, sidebar, native search, Back and Forward, the section menu, zoom from 100% to 110%, light and dark selection, the `#file-reference/find` route, the Sound filter, AAC sheet and APE pattern. The AAC sheet exposed the byte view and six-step reading tour.
- `sample.aac`, `ape.hexpat` and the video project’s `clips.zip` each opened a native Save panel. All three files saved to a temporary folder and matched their repository originals byte for byte.
- The first build’s **Open a file…** control did not open a chooser. The Mac WebKit delegate now presents a native file picker for the bundled book. The rebuilt app loaded the verified AAC download as **Opened file**, with 766 bytes and five regions. [WKUIDelegate file-picker documentation](https://developer.apple.com/documentation/webkit/wkuidelegate/webview(_:runopenpanelwith:initiatedbyframe:completionhandler:))
- The Python example printed `PACKET 6 tekcap`. The sound lab reported playback after the tone button was pressed. Audible output was not independently captured. The Web Audio reference opened in Safari.
- After relaunch, the native reader restored the Sound chapter and the completed Welcome checkpoint remained in the progress count.

## 3C · iOS Simulator

Xcode 26.6 (17F113). An unsigned x86_64 Debug build installed and launched in two dedicated iOS Simulator devices.

| iOS Simulator | Native reader observations |
| --- | --- |
| iPhone 17, iOS 26.5 (23F77) | Welcome, contents, native search, the File Reference deep link and its section picker loaded in light portrait. After relaunch, File Reference reopened. The page also rendered in dark landscape with the largest Dynamic Type setting. Tapping the embedded Sound filter exited the app twice, including after relaunch. The crash reported SIGABRT from `-[__NSArrayM insertObject:atIndex:]` during UIKit’s gesture handling. |
| iPad (A16), iOS 26.5 (23F77) | Welcome loaded in light portrait with the native sidebar and progress count. Tapping **Bookmark this chapter** in the embedded page returned to the Home Screen. Further navigation and display variants were NOT RUN. |

The native File Reference tour and view sweep, overflow checks, downloads and duplicate naming, Python, terminal mission, sound, finished-checkpoint persistence and accessibility names are NOT RUN or unconfirmed. The embedded-page touch failure goes to Gate A.

Safari on the iOS Simulator (iPhone 17, iOS 26.5) opened the same local build from a server bound to `127.0.0.1`. The Sound filter showed 9 of 135 formats. The AAC sheet opened and advanced to step 2 of its six-step tour. Safari downloaded the APE pattern as `ape.hexpat.txt` and its bytes matched the repository pattern. The Python block printed `PACKET 6 tekcap`. The tone lab changed from 440 Hz to 1270 Hz and its graph updated from 2.27 ms to 0.79 ms.

## 3D · S9 and remaining checks

S9 passed in Safari 27.3.1 using **Develop → Inspect Apps and Devices**. Selected the iOS Simulator (iPhone 17, iOS 26.5) and opened the Safari loopback page in a separate Web Inspector window. The window identified the simulated device and Safari target, and its Storage panel listed the inspected page’s cookies, local storage and session storage. The File Reference interaction run is recorded under 3C. The loopback server was then stopped.

Physical-device app signing and launch were skipped. S9’s cable, Trust and Wi-Fi steps are NOT RUN. E129 remains open.

## Gate A follow-up · native readers

The original build exited after **Bookmark this chapter** on the iOS Simulator (iPhone 17, iOS 26.5). The fresh crash report showed SIGABRT and `-[__NSArrayM insertObject:atIndex:]` in `-[UIGestureRecognizer _delayTouchesForEvent:inPhase:]`. The rebuilt app creates its shared store and WebKit view when its first window appears. [Blanc lifecycle fix](https://github.com/bnfy/blanc/pull/1147) · [MINDS lifecycle fix](https://github.com/gari01234/minds/pull/271)

| Check | iOS Simulator (iPhone 17, iOS 26.5) | iOS Simulator (iPad (A16), iOS 26.5) |
| --- | --- | --- |
| Tap regression | Bookmark saved and still present after restart. After relaunch, repeated the bookmark and Sound filter taps. | Bookmarked Welcome before restart and File Reference after restart. Repeated the Sound filter tap. |
| Navigation and display | Restored File Reference on the first relaunch and Sound on the second. Verified section navigation, light portrait, and dark landscape at the largest Dynamic Type setting. | Opened File Reference and **Find a format** from the sidebar. Restored Sound in dark landscape at the largest Dynamic Type setting. Several narrow sidebar titles were truncated at that size. |
| File Reference | Sound showed 9 of 135 formats. In the native WebKit Inspector, searching AAC found one format, all seven AAC views rendered, and the tour reached step 6 of 6. | Sound showed 9 of 135 formats. In the native WebKit Inspector, searching AAC found one format, all seven view controls selected, and the tour reached step 6 of 6. |
| Pattern and downloads | Opened APE and saved `ape.hexpat` and `ape 2.hexpat` in the app’s Documents/Downloads folder. Both matched the bundled pattern. | Opened APE and saved the pattern more than once, including by tapping its download button. The numbered copies in Documents/Downloads matched the bundled pattern. |
| Python, terminal and sound | The Python block printed `PACKET 6 tekcap`. Completed **How long is the log?** in the practice terminal. A real tap reported playback of the 440 Hz tone. | The Python block printed `PACKET 6 tekcap`. Completed the same terminal mission, and it remained complete after relaunch. A real tap reported playback of the 440 Hz tone. |
| Progress | The saved mission and Welcome exercise were in the test state. The native sidebar showed one checked practice item after restart. | The native sidebar showed one checked practice item after restart. |

The WebKit Inspector exposed the visible names of all six category buttons, the search field label **Search formats**, and the grid label **File bytes** on both models. The iPad portrait document reported equal viewport and scroll widths (490 CSS pixels). The full table overflow sweep, a separate VoiceOver or Accessibility Inspector pass, and independent audio capture remain unconfirmed. The Files app browse UI was not checked separately from the Downloads folder in each Simulator container.

The Mac reading-state backup was refreshed before opening the ad-hoc build. The original SHA-256 matched while and after the app used a fresh temporary home. Welcome opened, the Go menu opened Contents, Back returned to Welcome, Forward restored Contents, and View’s Zoom In increased the text. The restarted app reopened Sound. A Welcome practice item was then checked in the temporary home. After a second restart, Sound reopened and the item was still checked.

The follow-up Mac **Open a file…** control was reached, but the computer-use connection timed out on the chooser. The completed Part 3B import above is from the prior build.

## Gate B preparation · Mac file chooser retest

31 December 2026. The macOS 26.7.5 Debug build from merged `main` at `890d2312` succeeded with Xcode 26.6 (17F113). The original reading state was backed up with a dated SHA-256 record before launch. The test reader wrote its own state under a fresh `CFFIXED_USER_HOME`. The original hash matched before and after the reader quit.

From File Reference, **Find a format → AAC → Open a file…** opened the native macOS chooser. I selected a temporary copy of the bundled `sample.aac`. The sheet changed its Sample selector to **Opened file** and displayed `sample.aac · AAC · 766 bytes · 20 fields · 5 regions`. The import passed.

## Phase 4 (Gate C) native and browser checks

- **macOS 26.7.5 (25G450), zsh 5.9, Python 3.12.16, Node.js v26.13.1, OpenSSL 4.1.1, Xcode 26.6.**
- `state.json` backed up to `~/codex-state-backup/` with SHA-256 `7a97d18746c6826e218a38a216f79ffd3198dae72eb9f2c34e339cd6efdaa096` (verified unchanged after tests and builds).
- `swift test --package-path apple`: 20/20 passed (0 failures).
- Mac app (`xcodegen generate` + ad-hoc `xcodebuild` into `~/codex-derived`): `** BUILD SUCCEEDED **`.
- iOS Simulator app (`iPhone 17 Pro`, `CODE_SIGNING_ALLOWED=NO` into `~/codex-derived`): `** BUILD SUCCEEDED **`.
- Interactive GUI walkthroughs of the new labs inside the native Mac app, iOS Simulator, and desktop Safari: **NOT RUN** (requires GUI interaction beyond automated CLI/Chromium checks).
- `dom#offline` service worker warm-cache reload offline vs cold uncached failure + unregister cleanup: passed in Chromium on loopback HTTP.
- `statsim` A/B power lab in Chromium (all trials run, never fewer than slider): `n=100` 12.5% (145.2 ms), `n=1,000` 71.6% (110.3 ms), `n=1,260` 79.8% (114.7 ms), `n=5,000` 100.0% (253.9 ms).
- `computers-byte-order` and `thinking-bfs` verified in Chromium (dark/light themes, 1280 px & 390 px, no overflow, no console errors).

## Pre-Phase 6 follow-up · native Mac app and iOS Simulator lab check

1 January 2027. macOS 26.7.5 (25G450), Xcode 26.6 (17F113), iOS Simulator runtime 26.5 (23F77).

- **Reading-state protection:** Backed up `~/Library/Application Support/CODEX_LMS/state.json` to `~/codex-state-backup/` before launching. SHA-256 before and after every launch: `7a97d18746c6826e218a38a216f79ffd3198dae72eb9f2c34e339cd6efdaa096` (unchanged).
- **Builds & unit tests:** `swift test --package-path apple` passed (20/20). Ad-hoc macOS Debug build and unsigned iOS Simulator Debug build both succeeded (`** BUILD SUCCEEDED **`) against the updated `dist/`.
- **iOS Simulator — `CODEX LMS checks – iPhone 17` (iOS 26.5):** Installed and launched the rebuilt app seeded via the Simulator container's `state.json` to `#computers/numbers`, `#thinking/structures`, `#stats/tests`, and `#pipes/sim`. All four routes loaded cleanly into WKWebView with zero crashes and persisted WebKit bridge state (`"open"` parts) back to `state.json`. Screenshots confirmed `statsim` (`#stats/tests`) and the practice terminal (`#pipes/sim`) rendered cleanly in dark portrait with no horizontal overflow.
- **iOS Simulator — `CODEX LMS checks – iPad (A16)` (iOS 26.5):** Installed and launched on `#computers/byte-order-endianness` and `#thinking/structures`. Screenshot confirmed `computers-byte-order` (**Two-byte memory tray**, presets, `Address 0x0100`/`0x0101`, big/little-endian readout) rendered cleanly in dark portrait with the sidebar open and no overflow. On `#thinking/structures`, the viewport showed the top of the section above the fold, so `thinking-bfs` was **not seen on screen** in either native app.
- **Mac app (isolated `CFFIXED_USER_HOME`):** Launched on `#computers/numbers`, `#thinking/structures`, and `#stats/tests`. All three launches stayed alive without crashing and wrote updated WebKit bridge state (`"last"` and `"open"` parts) into the temporary home's `state.json`. Neither `thinking-bfs` nor the other new labs were visually captured or clicked inside the Mac app window.
- **Not seen / not clicked in native apps (NOT RUN):** `thinking-bfs` was not seen on screen in either the Mac app or the iOS Simulator, and **no new lab was clicked or typed into** in either native app (swapping bytes in `computers-byte-order`, stepping `thinking-bfs`, dragging `statsim` to 5,000, typing a here-doc in `pipes#sim`) because driving native UI events requires macOS Accessibility/UI-automation permission or manual WebKit Inspector interaction; full interactive DOM/key-press testing of all four labs ran in Chromium 153.0.8010.12 (1280 px and 390 px, light and dark).
