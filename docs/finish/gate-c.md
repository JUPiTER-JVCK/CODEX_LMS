# Gate C report — Phase 4 (`finish/practice`, draft PR #129)

- **Branch:** `finish/practice` (PR #129: https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/129)
- **Final code & `dist/` commit:** `dfb8f5fe` (`dfb8f5fe4c03e8da02f000ebbb58545554bf656c`)
- **CI:** Passed — 17/17 checks green, 0 failing (`wiki` & `prerelease` skipped on PR): https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/53100894544
- **`pub.html` size:** `15,333,742` bytes (limit `16,777,216`; baseline `15,285,645`, delta `+48,097` bytes).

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
| `src/sim.js`, `src/engine.js` | here-docs (`<<`, `<<-`, typed line-by-line at `heredoc>` prompt, `\$` & backquotes), `>\|`, `setopt NO_CLOBBER`/`CLOBBER`, `set -o noclobber`/`pipefail`/`set -euo pipefail`, refused overwrite continues after `;`, `$pipestatus` 1-indexed array (`$pipestatus[1]`, `${pipestatus[2]}`, `${#pipestatus}`), `find -print0`/`sort -z`/`xargs -0`, `join` (`-a`, `-v`, `-e`, `-o`), `fold` (`-b`), `fmt` (`-s`, `-p` error), UTF-8 `xxd`/`xxd -r`/`base64` | `jq`, `rg`, `fzf` (P4) |
| `code-decide`, `code-loops`, `code-funcs` | 7 Bit hints reworked into two-press disclosures (idea first, shape on second press; plain phrasing "a loop that repeats while the path is clear") (`code-3-pick`, `code-3-wall`; `code-4-corridor`, `code-4-trail`; `code-5-there-back`, `code-5-walk`, `code-5-return`) | — |
| `code-lists`, `code-dicts`, `code-objects` | Python counterparts inside `code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain` (same IDs) | `#real` (P3) |
| `code-debug` | `code-debug#real` (`buggy.py` & `buggy.js` as separate code blocks, recorded on Python 3.15.3 & Node v26.13.1) | — |
| `thinking` | widget `thinking-bfs` (`src/ws-bfs.js`), `thinking#real` (`sort+uniq` vs `set`) | — |
| `github` | `ghactions` aligned to `check / Node 24` & `check / Node 26` | — |
| `py-files` | `py-files#common-mistakes` (relative path only; `"w"` truncation kept on `open()` card), `py-files#real` (`lsof`) | — |
| `wireshark` | `loopback_tls.py` + parameterised `fetch.py` in `wireshark#tls` (`port.txt` wait, `dumpcap -i lo0`, `SSLKEYLOGFILE`, `tshark` & Wireshark app decryption of `GET /`, cleanup; danger box untouched) | — |
| `ssh` | link in `ssh#how` to `#sec-identity/ssh` | — |
| `stats` | `statsim` slider max `5000` (all trials run); updated `stats#tests` power figures | — |
| `js-data` | 2 questions appended to `js-data-ch-javascript-data-checkpoint` | — |
| `dom` | `dom#offline` (complete `index.html` + `sw.js`, `127.0.0.1` server command, offline steps, warm reload vs cold visit recorded in Chromium 153.0.8010.12, Safari NOT RUN, unregister steps) | — |
| `node` | `node-ex-module-boundary`, `node-ex-file-errors`, `node-ex-npm-script` | — |
| `ml-linear` | `mllin-pr-compare-linear-models` (verified on `scikit-learn 1.10.0`: `alpha=1.0`/`C=1.0` → `0.958`, `[[50, 3], [3, 87]]`; `alpha=20.0`/`C=0.05` → `0.958`, `[[48, 5], [1, 89]]`; handles `C` → `alpha = 1/C` deprecation) | — |
| `docs/restructure/later.md` | Restored `# Later` heading and intro; synced Done rows | — |

## Study times (minutes, before → after)

`computers` 115 → 125 · `zsh-basics` 95 → 105 · `pipes` 70 → 75 · `scripting` 105 → 115 · `code-debug` 85 → 90 · `thinking` 70 → 80 · `py-files` 145 → 150 · `wireshark` 145 → 155 · `js-data` 90 → 95 · `dom` 205 → 210 · `node` 100 → 115.
Unchanged: `text` (130), `system` (80), `code-decide` (85), `code-loops` (105), `code-funcs` (95), `code-lists` (105), `code-dicts` (115), `code-objects` (85), `code-capstone` (60), `github` (130), `ssh` (95), `stats` (110), `ml-linear` (110).

## Verification & NOT RUN

- **Passed:** `npm ci`, `npm test` (anatomy 147/147, apex, TUI 94/94), `npx tsc --noEmit -p apps/tui`, `sim_redir.js` (4/4), `sim_options.js` (45/45), `sources.py`, `test/consistency.py` (including M11), `tools/consistency.py`, `restructure.py check --phase 4`, `test/restructure.py`, `code_pairs.py`, `itp_samples.py`, `lint_ascii.py`, `ui_style.py`, `add_v3_updates.py --check`, `links.py` (3,233), `navviz.py`, `uipolish.py`, `artviz.py`, `a11y.py`, `offline.py`, `winad.py`, `forensics.py`, `blocks.py` on all 12 modified chapters (0 errors), browser key-press test for here-docs (`heredoc>` prompt, history Up/Down, mission completion) and Bit two-press hints (`code-decide`, `code-loops`, `code-funcs`), `wireshark#tls` live `lo0` capture + `tshark 4.6.9` decryption (`GET / HTTP/1.1`), `dom#offline` Chromium 153.0.8010.12 warm/cold reload & unregister test, `ml-linear` throwaway venv run on `scikit-learn 1.10.0`.
- **Independent reader verification (separate agent):** Followed all 12 new/updated sections literally by pasting the printed commands into real macOS zsh. Result: **12/12 PASS**. Found two minor stale notes in `docs/restructure/later.md` (`py-files` Done row still mentioned `"w"` truncation; `ml-linear` Done row still said `sklearn run NOT RUN`); both were corrected before committing.
- **NOT RUN locally:**
  - `dom#offline` in Safari (noted as NOT RUN in the section).
  - Interactive GUI walkthroughs inside desktop Safari, the Mac app window, and the iOS Simulator UI (previous Gate C round verified `swift test` 20/20 and both Xcode builds with `state.json` SHA-256 unchanged).

## Three things I am least sure about

1. **Dual-language exercises (`code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain`):** Python starter/solution/checks are provided alongside the JS exercise under the same ID rather than as a second interactive Python runner tab, so Python readers still see the JS editor box.
2. **Here-document history recall in `<input type="text">`:** Recalling a completed here-document with `ArrowUp` restores its opening command line (e.g. `name=codex; cat <<EOF`) because single-line `<input>` elements strip embedded newlines.
3. **Interactive Safari & native app UI checks:** Browser checks ran in Chromium 153.0.8010.12; `dom#offline` in Safari and interactive tapping in the Mac/iOS app windows stay NOT RUN.
