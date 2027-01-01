# Gate A review

## Follow-up after P1 approval

Gotti approved P1. The original iOS Simulator tap crash was reproduced on the iPhone 17 (iOS 26.5). After deferring the shared reader store until its first window appeared, the bookmark and Sound filter taps worked on the iPhone 17 and iPad (A16), both running iOS 26.5, before and after relaunch. The independent follow-up review found no blocking code issues. It verified that the menu actions are guarded before the shared store exists and the document build is byte-identical. The full retest record lists the observed results and remaining gaps. [Native reader retest](mac-checks.md#gate-a-follow-up--native-readers)

Parts 2A and 2B are done. The optional Safari HTTPS checks remain NOT RUN. The book size stays at **15,285,645 bytes**.

## Original review

Reviewed the Phase 0–3 changes through `679c0137` against the finish plan and the iOS Simulator instructions for draft PR #128. The native iOS Simulator input failure is open for Gate A. The interactive results come from the recorded Mac and Simulator runs.

## Findings

- **Native reader exits after a tap in the embedded book.** On the iOS Simulator (iPhone 17, iOS 26.5), tapping the Sound filter twice ended the native app with SIGABRT during UIKit gesture handling. On the iOS Simulator (iPad (A16), iOS 26.5), tapping **Bookmark this chapter** returned to the Home Screen. The iPad exception type is unknown. Both apps launched and displayed the book. The cause and whether the failure is a regression remain unconfirmed. [Run notes](mac-checks.md#3c--ios-simulator)
- **CI exposed an outdated DevTools test assertion.** The Wave 1 suite forbids any `NOT RUN` in the chapter. The documented Safari mixed-content HTTPS cases meet the plan’s exception because Safari rejected the test certificate. The updated test requires that specific recorded gap and checks for other occurrences separately. Final CI status is on draft PR #128.
- The patch passes `git diff --check` and syntax checks on the changed JavaScript helper, illustration files and Mac setup script. The Lab Kit keeps its existing-folder guard. The moved warning is byte-identical and now immediately precedes the kit. The generated table of contents keeps the heading ID `shape`. The root setup script is absent from the branch changes, and the branch commits reviewed use GitHub no-reply author addresses.
- The Mac file chooser is confined to the bundled main frame in the macOS build. The run notes report that the rebuilt app opened a supplied AAC sample and that the reading-state backup matched the original before and after testing. The published notes omit machine-specific inventory and state contents. [Mac reader checks](mac-checks.md#3b--codexcore-and-mac-reader)

## What readers get

The Lab Kit pastes without the interactive zsh comment error. The two lab result panels have a fallback when smooth scrolling is missed. The chapter edits give readers shorter starting paths, clearer examples and diagrams, and versioned Safari and Mac observations. The Mac reader opens a local file chooser from File Reference.

**P1.** The gallery adds the CC BY 4.0 `polymock`, `zippng` and `unidoom` posters and reaches 129 entries. The existing 126 AVIFs are byte-identical. The OpenType and TrueType additions remain outside P1. The lead committed `dist/` once. The generated `pub.html` is **15,285,645 bytes**, under the **16,777,216-byte** limit.

## Results and open checks

- **Desktop Safari and Mac.** The Safari 27.3.1 record covers S1–S8, including a successful Temporal call, the repaired chooser and the S7 HTTP control. The cookie workbench covered all eight presets over loopback HTTP, with three retained. HTTPS mixed content and HTTPS cookies are NOT RUN. Optional S3 timeline capture, S4 separate worker and cache inspection, remaining QuickTime playback and Inspector pairs, Preview comparisons and Wireshark 5.0 are unconfirmed or NOT RUN. HLS played in Safari, the Mac media commands produced recorded results, and the read-only inventory checks completed. [Phase 2 checks](mac-checks.md#2a--safari-web-inspector)
- **Native Apple readers.** The lead recorded a clean local test list, twenty CodexCore tests, the Mac reader navigation and saved state, and three byte-identical native downloads. The Mac sound lab reported playback without independent audio capture. The embedded-page failure still leaves native iOS Simulator checks open for the File Reference views and layout, downloads and duplicate naming, Python, the terminal mission, sound, checkpoint persistence and accessibility names. The iPad run also leaves navigation and display variants open. [Native reader checks](mac-checks.md#3b--codexcore-and-mac-reader)
- **Safari on the iOS Simulator (iPhone 17, iOS 26.5).** File Reference filtering, AAC sheet and tour advance, APE pattern download, an in-page Python block and a tone lab interaction were observed. S9 attached to the simulated Safari page from the Mac Safari Develop menu and displayed its Storage panel. The run used a loopback server, which the lead stopped. Physical-device signing and launch were skipped. The S9 cable, Trust and Wi-Fi steps are NOT RUN. E129 stays open. The optional File Reference and S9 check on a real iPhone remains in the waiting list. [Simulator checks](mac-checks.md#3c--ios-simulator) · [Waiting for Gotti](../README.md#waiting-for-gotti)
