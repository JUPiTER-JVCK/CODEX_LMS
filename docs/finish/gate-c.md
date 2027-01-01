# Gate C report — Phase 4 (`finish/practice`, draft PR #129)

- **Branch:** `finish/practice` (PR #129: https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/129)
- **Final commit:** recorded on the commit that adds this report and `dist/` (check `git log -1` / PR #129 head).
- **CI:** https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/129/checks
- **`pub.html` size:** `15,320,442` bytes (limit `16,777,216`; baseline `15,285,645`, delta `+34,797` bytes).

## Added and dropped by chapter

| Chapter | Added (IDs) | Dropped (Gate B) |
| --- | --- | --- |
| `welcome`, `setup` | — | `#real` (P2) |
| `computers` | `computers-ex-convert-by-place-value`, widget `computers-byte-order` (`src/ws-byteorder.js`) | `#real` (P3) |
| `zsh-basics` | missions `zsh-basics-quote-path`, `zsh-basics-match-files`; `zsh-basics#real` | — |
| `pipes` | `pipes#real`; updated `pipes#sim` | — |
| `text` | updated `text#sim` | `#real` (P3); `jq`/`rg`/`fzf` (P4) |
| `scripting` | `scripting-ex-triage-with-options`; `scripting#real` | — |
| `system` | closed terminal row (`procsim` covers it) | `#real` (P3) |
| `src/sim.js` | here-docs (`<<`, `<<-`), `>\|` & `NO_CLOBBER`, `$pipestatus` & `pipefail`, `find -print0`/`sort -z`/`xargs -0`, `join`, `fold`, `fmt`, `xxd`, `base64` | `jq`, `rg`, `fzf` (P4) |
| `code-decide`, `code-loops`, `code-funcs` | 7 Bit hints reworked (`code-3-pick`, `code-3-wall` in `#sensors`; `code-4-corridor`, `code-4-trail`; `code-5-there-back`, `code-5-walk`, `code-5-return`) | — |
| `code-lists`, `code-dicts`, `code-objects` | Python counterparts inside `code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain` (same IDs) | `#real` (P3) |
| `code-debug` | `code-debug#real` (Python 3.12.16 & Node v26.13.1) | — |
| `code-capstone` | — | `#real` (P3) |
| `thinking` | widget `thinking-bfs` (`src/ws-bfs.js`), `thinking#real` (`sort+uniq` vs `set`) | — |
| `github` | `ghactions` aligned to `check / Node 24` & `check / Node 26` | — |
| `py-files` | `py-files#common-mistakes` (no EOF re-read), `py-files#real` (`lsof`) | — |
| `wireshark` | `loopback_tls.py` fixture in `wireshark#tls` (`fetch.py` + `SSLKEYLOGFILE`, cleanup noted; danger box unchanged) | — |
| `ssh` | link in `ssh#how` to `#sec-identity/ssh` | — |
| `stats` | `statsim` slider max `5000` (all trials run); updated `stats#tests` power figures | — |
| `js-data` | 2 questions appended to `js-data-ch-javascript-data-checkpoint` | — |
| `dom` | `dom#offline` (service worker warm/cold reload) | — |
| `node` | `node-ex-module-boundary`, `node-ex-file-errors`, `node-ex-npm-script` | — |
| `ml-linear` | `mllin-pr-compare-linear-models` | — |

## Study times (minutes, before → after)

`computers` 115 → 125 · `zsh-basics` 95 → 100 · `pipes` 70 → 75 · `scripting` 105 → 115 · `code-debug` 85 → 90 · `thinking` 70 → 80 · `py-files` 145 → 150 · `wireshark` 145 → 150 · `js-data` 90 → 95 · `node` 100 → 115.
Unchanged: `text` (130), `system` (80), `code-decide` (85), `code-loops` (105), `code-funcs` (95), `code-lists` (105), `code-dicts` (115), `code-objects` (85), `code-capstone` (60), `github` (130), `ssh` (95), `stats` (110), `dom` (205), `ml-linear` (110).

## Verification & NOT RUN

- **Passed:** `sim_redir.js`, `sim_options.js`, `sources.py`, `restructure.py check --phase 4`, `restructure.py`, `code_pairs.py` (70/70), `itp_samples.py`, `lint_ascii.py`, `ui_style.py`, `add_v3_updates.py --check`, `links.py` (3,233), `uipolish.py`, `artviz.py`, `a11y.py`, `offline.py`, `winad.py`, `forensics.py`, `navviz.py` (after updating `ITEMS` 1663 → 1668), `dom#offline` Chromium SW test, `statsim` 5,000-trial Chromium check (253.9 ms, 100.0% power), `computers-byte-order` & `thinking-bfs` Chromium (dark/light, 1280/390 px), `swift test --package-path apple` (20/20), Mac & iOS Simulator `xcodebuild` succeeded, `state.json` SHA-256 unchanged.
- **NOT RUN locally:**
  - `npm test`, `npx tsc --noEmit -p apps/tui`, and `consistency.py` M11 (`node_modules` not installed locally; CI runs `npm ci`).
  - `ml-linear` live `scikit-learn` output (`scikit-learn` not installed in `~/codex-venv`).
  - Interactive GUI walkthroughs inside the native Mac app, iOS Simulator app, and desktop Safari.

## Three things I am least sure about

1. **Dual-language exercises (`code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain`):** Python starter/solution/checks are provided alongside the JS exercise under the same ID rather than as a second interactive Python runner tab, so Python readers still see the JS editor box.
2. **`ml-linear` project (`mllin-pr-compare-linear-models`):** The project code follows the chapter's existing `load_breast_cancer` pipeline verbatim, but live execution was not run in this environment because `scikit-learn` is absent.
3. **Interactive Safari & native app UI checks for the new labs:** Both native apps built cleanly and Chromium verified all new labs at 1280/390 px in both themes, but tapping through them in Safari, the Mac app window, and the iOS Simulator UI was not automated here.
