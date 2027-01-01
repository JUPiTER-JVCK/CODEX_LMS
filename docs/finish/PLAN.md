# CODEX_LMS: finish the checks, the backlog and the Apple tests

> **For the coding agent.** You are the lead. This file is your only briefing. Read `CLAUDE.md`, `docs/restructure/STYLE.md`, then this file. Go to [Progress](#progress) and start at the first part that is not done. **Stop at Gates A, B, C and D and wait for Gotti.**
>
> **Written** 31 December 2026 against `main` at `b5db276c`. Latest release: v4.6.8. Open branches and pull requests: none.

**Where this file lives:** `docs/finish/PLAN.md`, on the branch `finish/checks`.
**Where you work:** on Gotti's Mac. Phases 2 and 3 need macOS, Safari and Xcode.

## Contents

1. [What this plan does](#1-what-this-plan-does)
2. [Decisions](#2-decisions)
3. [Rules](#3-rules)
4. [Progress](#progress)
5. [Phase 0: local set-up](#phase-0-local-set-up)
6. [Phase 1: quick fixes](#phase-1-quick-fixes)
7. [Phase 2: checks on a real Mac](#phase-2-checks-on-a-real-mac)
8. [Phase 3: Xcode, Mac app and iOS](#phase-3-xcode-mac-app-and-ios)
9. [Phase 4: more practice](#phase-4-more-practice)
10. [Phase 5: structure](#phase-5-structure)
11. [Phase 6: close](#phase-6-close)
12. [Test list](#test-list)
13. [If something goes wrong](#if-something-goes-wrong)
14. [What was not checked](#what-was-not-checked)

## 1. What this plan does

```
PR 1  finish/checks                              PR 2  finish/practice          PR 3  finish/structure
├─ Phase 0  local set-up                         ├─ Phase 4  outlines           └─ Phase 5  three small
├─ Phase 1  quick fixes                          │           ⛔ GATE B                       changes, six
├─ Phase 2  Safari and Mac steps                 ├─ waves 1 to 3                             rows closed
├─ Phase 3  Xcode, Mac app, iOS                  └─ ⛔ GATE C  merge             └─ ⛔ GATE D  merge, release
└─ ⛔ GATE A  merge                                                             Phase 6  close the plan
```

The backlog (`docs/restructure/later.md`) has 54 open rows. All are covered:

| Rows | Where |
| ---: | --- |
| 20 | Phase 1: 2 faults, 16 small edits, 2 that Gotti's decision of 31 December 2026 settled |
| 25 | Phase 4: 9 on "See it for real", 15 on labs and exercises, 1 on the practice terminal |
| 9 | Phase 5: structure |

**Not in this plan:** anything about running or loading `.hexpat` patterns. Gotti set that aside.

## 2. Decisions

**Made by Gotti:** everything in `docs/README.md` and `later.md` goes into one plan. Mac, Xcode and iOS tests are included. No "download all patterns" button.

**Proposed here. Name each one at the gate shown; Gotti can change it there.**

| # | Proposal | Gate |
| --- | --- | --- |
| P1 | Add three posters: `polymock`, `zippng`, `unidoom`. Leave out `otf` and `ttf`: they are 8,707 and 10,831 pixels tall and the book has two TrueType posters | A |
| P2 | `welcome` and `setup` get no "See it for real". One is orientation, the other happens on the reader's Mac already | B |
| P3 | The other 13 chapters get that section although `STYLE.md` says a missing part is not invented to fill the shape. Each one must show something new, or it is dropped | B |
| P4 | The practice terminal does not get `jq`, `rg` or `fzf`: they are separate programs, and `fzf` is interactive | B |
| P5 | Nothing moves between chapters, and CSS stays one chapter | D |

## 3. Rules

`CLAUDE.md` applies in full. These matter most here:

- **IDs are permanent.** A heading may change; its ID may not. Write the ID out before you change a heading.
- **Warning boxes are locked.** Only their place, and link targets, may change.
- **Never invent output.** Run it, or mark it NOT RUN. Give the version of macOS, Safari, Xcode or the tool next to a recorded result.
- **The repository is public.** Before you commit any recorded output, remove serial numbers, hardware UUIDs, MAC and Bluetooth addresses, Wi-Fi names, host names, user names, device names and public IP addresses. Screenshots too.
- **Gotti's Mac is his working computer.** Do not change network, security, privacy or sign-in settings. No `sudo`. No Apple ID, signing certificate or password: where a step needs one, stop and let Gotti do it.
- **His reading progress is real data.** The Mac app and the terminal reader write to `~/Library/Application Support/CODEX_LMS/state.json`. Follow Part 3B.
- **Commits** use his GitHub no-reply address. A push that fails with `GH007` has the wrong address: correct the commits that are not pushed yet, and never print the private one.
- **`dist/`** is committed by the lead only, once per pull request, near its end. Until then two CI jobs may be red: `classic-site` at "dist is up to date" (the steps after it do not run, so run them yourself), and any browser job whose test already expects the new book. No others.
- **An exercise or code block that changes needs a row in `docs/restructure/ledger.csv`.** `python3.12 tools/restructure.py check --phase 4` names it. Never loosen the check.
- **Size:** `pub.html` is 15,283,537 bytes and may not pass 16,777,216. Report the size at every gate.
- **Whoever writes a text does not approve it.** Another agent reviews each pull request.

### Several agents

One agent is enough. If you use more, each works in its own worktree and with its own `CODEX_PORT`. Only the lead changes `dist/`, `ledger.csv`, `later.md`, `src/engine.js`, `data/placements.json`, `ci.yml`, `README.md`, the wiki and this file. Phases 2 and 3 use Safari, Xcode and the simulator, so **one** agent does them. In Phase 4 the three waves can run side by side.

## Progress

Update the row and the log in the same commit as the work. States: `todo` · `doing` · `done` · `waiting` · `blocked`.

| Part | What | Needs | State | Commit |
| --- | --- | --- | --- | --- |
| 0 | Local set-up and baseline | – | done | Phase 0 commit |
| 1A | Two faults | 0 | done | Part 1A commit |
| 1B | Sixteen small edits | 0 | done | Part 1B commit |
| 1C | Repository: folder map, unused script, set-up script | 0 | done | Part 1C commit |
| 1D | Three posters | 0 | done | Part 1D commit |
| 1E | Settled rows and out-of-date notes | 1A to 1D | done | Part 1E commit |
| 2A | Safari S1 to S8 | 0 | done | HTTPS mixed content NOT RUN, optional |
| 2B | Cookie presets in Safari | 0 | done | HTTPS cookies NOT RUN, optional |
| 2C | Mac steps in six chapter groups | 0 | done | Part 2C commit |
| 2D | Correct the text from the results | 2A to 2C | done | Part 2D commit |
| 3A | Rebuild, full test list | 1, 2 | done | Part 3A commit |
| 3B | CodexCore tests and the Mac app | 3A | done | Part 3B commit |
| 3C | iPhone and iPad simulator | 3A | done | Native touch fix and [follow-up results](mac-checks.md#gate-a-follow-up--native-readers) |
| 3D | iOS Simulator S9 and open E129 | 3C | done | Part 3D commit |
| A | Review, **Gate A**, merge PR 1 | 3B to 3D | done | Gotti approved. [PR #128](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/128) merged and [CI on main passed](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/53079859177). |
| 4A | Outlines, **Gate B** | A | done | Gate B approved (P2 yes; P3 yes for `zsh-basics`, `pipes`, `scripting`, `code-debug`, `thinking`, `py-files`; P4 yes). Four outline corrections applied in [outlines.md](outlines.md). |
| 4B | Wave 1: computers and the shell | B | done | `computers` (place-value ex + byte-order lab), `zsh-basics` (2 missions + `#real`), `pipes` (`#real` + `#sim`), `text` (`#sim`), `scripting` (triage options ex + `#real`), `src/sim.js` + `test/sim_options.js`. |
| 4C | Wave 2: programming | B | done | Bit 7 hints reworked, Python tracks for `code-6-ex-evens`/`code-7-ex-total`/`code-9-ex-drain`, `code-debug#real`, `thinking-bfs` + `thinking#real`, `ghactions` aligned, `py-files` mistakes & `#real`. |
| 4D | Wave 3: web, network, data | B | done | `wireshark#tls` loopback fixture (`fetch.py` + `SSLKEYLOGFILE`), `ssh#how` link, `stats` slider to 5,000 (253.9 ms in Chromium, 100% power), `js-data` +2 Qs, `dom#offline`, `node` +3 ex, `ml-linear` project. |
| C | Rebuild, review, **Gate C**, merge PR 2 | 4B to 4D | done | Gotti approved. [PR #129](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/129) merged (`f4c8ae0a`) and [CI on main passed](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/53106429546). |
| 5 | Structure, **Gate D**, merge PR 3 | C | done | Gotti approved and merged [PR #130](https://github.com/JUPiTER-JVCK/CODEX_LMS/pull/130) (`70d766d2`); [CI on main passed](https://github.com/JUPiTER-JVCK/CODEX_LMS/actions/runs/53112297818). |
| 5b | Pre-Phase 6 follow-up | 5 | waiting | `finish/followup`: `pipes#real` direct Terminal + TTY/pipe/unbuffered run, `scripting` triage original headings, `code-debug#real` full Node traceback, `ml-linear` limitation question, native Mac app & iOS Simulator lab check ([mac-checks.md](mac-checks.md)), and [Python Check proposal](dual-lang-check-proposal.md). Waiting for CI and Gotti's review. |
| 6 | Release and close | D | todo | |

### Log

| Date | Who | Part | Result |
| --- | --- | --- | --- |
| 31 December 2026 | Claude | plan written | Start with Phase 0 |
| 31 December 2026 | Codex | 0 | Set-up script already run. Untouched build matched tracked `dist/`. macOS 26.7.5, Safari 27.3.1, Xcode 26.6 (17F113), iOS Simulator runtime 26.5 (23F77), Node 26.13.1, Python 3.12.16. |
| 31 December 2026 | Codex | 1A | Interactive zsh in a temporary home reproduced the Lab Kit error and then reached `Lab ready:` without it. Chromium at 390 px reproduced the dropped smooth scroll in both labs and verified the retry. Phase 4 consistency passed. |
| 31 December 2026 | Codex | 1B | Sixteen edits checked against the chapter sources. Python 3.12.16 confirmed the opening error text. Homebrew’s formula pages confirmed both install commands. The Linux setup paragraph was already present. Phase 4 consistency passed. |
| 31 December 2026 | Codex | 1C | Added the folder map and Mac setup instructions. `git grep -w fix_ascii` found only plan references and the script’s own help. The branch-independent copy passed `bash -n`. |
| 31 December 2026 | Codex | 1D | Inspected the three CC BY 4.0 originals at `669facb`. Pillow 13.0.0 converted the additions in isolation. The previous 126 AVIFs are byte-identical. |
| 31 December 2026 | Codex | 1E | Closed the fixed and decided rows and updated the waiting list. The Stanford HTTPS connection returned no HTTP status, so the link stays on the list. |
| 31 December 2026 | Codex | 2A | Recorded desktop Safari checks in [mac-checks.md](mac-checks.md). The S7 HTTP control ran. HTTPS is NOT RUN and remains optional. The S4 test worker was removed. |
| 31 December 2026 | Codex | 2B | Sent all eight exact presets over HTTP and checked Safari Storage and what the browser sent back. HTTPS is NOT RUN and remains optional. |
| 31 December 2026 | Codex | 2C | Recorded Mac media and inventory results. Safari played the HLS stream. Finder and AVFoundation checked all clips. QuickTime Player checks were partly limited by UI time-outs. Wireshark 5.0 was unavailable. |
| 31 December 2026 | Codex | 2D | Updated the tested chapters and recorded errata E432 to E434. HTTPS and the unconfirmed desktop steps stay open. Phase 4 consistency passed. |
| 31 December 2026 | Codex | 3A | Rebuilt the book and ran the full local test list. All checks passed after correcting the Welcome link label and moving an ignored Finder metadata file out of the ImHex folder. The docs sync had no changes. `pub.html` is 15,285,645 bytes. |
| 31 December 2026 | Codex | 3B | Twenty CodexCore tests passed. Verified the Mac reader and three byte-identical downloads. Fixed and confirmed the native file chooser. Isolated progress survived restart and the original hash matched throughout. |
| 31 December 2026 | Codex | 3C | The Simulator app built and started on both models. Taps inside the native embedded page caused exits. Safari on the iOS Simulator passed File Reference, Python and the tone lab. See [mac-checks.md](mac-checks.md). |
| 31 December 2026 | Codex | 3D | S9 attached to Safari on the iOS Simulator (iPhone 17, iOS 26.5) through Safari’s Develop menu. Stopped the loopback server. Physical-device steps were skipped and E129 stays open. |
| 31 December 2026 | Codex | A | [Independent review](review.md) completed. The native iOS Simulator touch failure is open. Updated the Wave 1 test to verify the documented Safari HTTPS gap. CI status and the Gate A decision are tracked on draft PR #128. |
| 31 December 2026 | Codex | A follow-up | Gotti approved P1. Deferring the shared reader store until the first window appeared resolved the reproduced touch crash on both iOS Simulator models. Parts 2A and 2B are done with optional HTTPS checks NOT RUN. The rebuild left `dist/` byte-identical. Gate A remains open on draft PR #128. |
| 31 December 2026 | Codex | 4A | Confirmed Gate A approval, the PR #128 merge and green CI on main. Retested the Mac AAC import with isolated state. Wrote [25 outlines](outlines.md) for Gate B. |
| 31 December 2026 | Antigravity | 4A | Gate B approved (P2 yes; P3 yes for `zsh-basics`, `pipes`, `scripting`, `code-debug`, `thinking`, `py-files`; P4 yes). Corrected outlines 11, 18, 19 and 21. Starting Wave 1. |
| 31 December 2026 | Antigravity | 4B | Wave 1 complete: `src/sim.js` (here-docs, `>|`/`NO_CLOBBER`, `$pipestatus`/`pipefail`, `find -print0`/`sort -z`/`xargs -0`, `join`, `fold`, `fmt`, `xxd`, `base64`), `src/ws-byteorder.js` verified in Chromium (dark/light, 1280/390 px), `computers`, `zsh-basics`, `pipes`, `text`, `scripting` updated with real macOS 26.7.5 recordings. Static checks passed. |
| 31 December 2026 | Antigravity | 4C | Wave 2 complete: 7 Bit mission hints reworked (logged in `ledger.csv`), Python tracks added to 3 JS-only exercises, `code-debug#real`, `thinking#real`, `src/ws-bfs.js` verified in Chromium (dark/light, 1280/390 px), `ghactions` aligned to Node 24/26 `check`, `py-files#common-mistakes` and `#real` (`lsof`). |
| 31 December 2026 | Antigravity | 4D | Wave 3 complete: `wireshark#tls` loopback fixture (OpenSSL 4.1.1, Python 3.12.16, 6 keylog lines, danger box untouched), `ssh#how` link, `stats` slider to 5,000 (Chromium: n=100 12.5%, n=1000 71.6%, n=1260 79.8%, n=5000 100.0% in 253.9 ms), `js-data` +2 Qs (`ledger.csv`), `dom#offline`, `node` +3 ex (verified in Node v26.13.1), `ml-linear` project (`mllin-pr-compare-linear-models`, sklearn run NOT RUN). |
| 31 December 2026 | Antigravity | C | Final rebuild (`pub.html` 15,320,442 bytes), static & browser tests, `dom#offline` SW test, `swift test` (20/20), Mac & iOS Simulator builds succeeded (`state.json` hash unchanged), independent review fixes applied, `docs/finish/gate-c.md` written. Waiting at Gate C on draft PR #129. |
| 1 January 2027 | Antigravity | C follow-up | Gate C round 2: `W.sim` interactive here-docs (`heredoc>`), UTF-8 `xxd`/`base64`, `$pipestatus` array, `set -o`/`set -euo pipefail`/`setopt CLOBBER`, here-doc `\$` & backquotes, `join -a/-v/-e/-o`, `fold -b`, `fmt -s`/`-p` error; `wireshark#tls` full `lo0` capture + `tshark`/Wireshark decryption; `dom#offline` runnable page & Chromium 153 results; verbatim `#real` recordings & `code-debug` file blocks; dropped `"w"` duplicate in `py-files`; Bit 7 two-press hints; `ml-linear` verified on `scikit-learn 1.10.0` (`alpha = 1/C`); restored `later.md` title/intro. Rebuilt (`pub.html` 15,333,742 bytes), full test suite + `npm ci`/`npm test` + independent reader check (12/12 PASS). Waiting at Gate C on draft PR #129. |
| 1 January 2027 | Antigravity | 5 | PR #129 merged (`f4c8ae0a`, green CI on main). Gate D & P5 approved; applied two book edits (`algorithms#graphs` explicit permanent IDs on all four `H3`s + intro links; `css` stopping-point tip before `#css/display`), kept `Apply a mask to an address` in `py-basics#operators` as the sole copy (already settled by C33, `ledger.csv` `a17af4e6fe3c`), closed all 9 remaining rows in `docs/restructure/later.md`, rebuilt `dist/`, ran full test suite. Waiting on PR #130 for CI and Gotti to merge. |
| 1 January 2027 | Antigravity | 5b | Confirmed PR #130 merged (`70d766d2`) and green CI on main (`53112297818`). On `finish/followup`: recorded direct Terminal + TTY/pipe/`-u` output in `pipes#real` (study time 75 → 80), restored `== top clients ==` and `== status codes ==` in `scripting-ex-triage-with-options`, recorded Node v26.13.1 full stack trace in `code-debug#real`, added limitation step to `mllin-pr-compare-linear-models`, tested new labs in isolated Mac app and iPhone 17 / iPad (A16) iOS 26.5 Simulators (recorded in `mac-checks.md`; `state.json` hash unchanged), and wrote `docs/finish/dual-lang-check-proposal.md`. Rebuilt `dist/` (`pub.html` 15,334,566 bytes). |

## Phase 0: local set-up

Work in `~/Developer/GitHub/CODEX_LMS`. Leave the copies in `~/ao/projects/CODEX_LMS` and `~/Developer/codex-check` alone.

- [x] Run `bash setup-codex-mac.sh` in the clone. It installs what is missing, makes the branch and builds the untouched book. It commits nothing.
- [x] **It must end with "OK: dist/ is unchanged".** The Python it installs carries its own zlib, the same release that reproduced `dist/` on Linux, but nobody has tried it on a Mac yet. If `dist/` differs, see [If something goes wrong](#if-something-goes-wrong) before you change any source.
- [x] In every new shell: `source ~/codex-venv/bin/activate`.
- [x] Put this file at `docs/finish/PLAN.md`. In `docs/README.md` add a row for it, "**Current**". In `CLAUDE.md` and `AGENTS.md` name it as the current plan. Commit, push, open a **draft** pull request.
- [x] Write the versions into the log: macOS, Safari, Xcode, iOS runtime, Node, Python.

## Phase 1: quick fixes

### 1A: two faults

- [ ] **Pasting the Lab Kit prints an error.** `labScript()` in `src/engine.js`, near line 1113, starts with a comment, and an interactive zsh answers `zsh: command not found: #`.
  - **Remove that first line.** The backlog also suggests moving it into the function. That does not work: tried on 31 December 2026, zsh then prints `ppp_lab:1: command not found: #`.
  - In `data/base/setup.json`, near line 975, remove the sentence that prepares the reader for the error. Leave the general explanations of `#` in `fixes`, `zsh-basics` and `welcome`.
  - **Test:** paste the kit into an interactive `zsh -f -i` with `HOME` set to an empty temporary folder. No "not found", and it ends with `Lab ready:`. Never test against the real `~/lab`.
- [ ] **A result can stay out of view on a busy machine.** `setResult()` in `src/ws-winad.js` (near 35) and `reveal()` in `src/ws-forensics.js` (near 199) scroll smoothly once and never look again.
  - Keep the smooth scroll. Afterwards (`scrollend`, or 700 ms if that never comes) check the position again, and if the result is still outside, jump there with `behavior: 'auto'`. Do nothing if the reader has scrolled or moved the focus in the meantime.
  - **Test:** in `test/winad.py` and `test/forensics.py`, replace `scrollIntoView` with one that ignores the first smooth call. The result must still come into view. See it fail first.

### 1B: sixteen small edits

| Where | Do |
| --- | --- |
| `welcome#map`, tip "Short on time?" | Two or three short paths by aim, each one line. The command-line path includes `zsh-basics` |
| `welcome#legend` | Keep the six or seven rows a reader meets first. The others are explained where the element first appears; check that they are before you cut a row |
| `setup`, box "Do not create ~/lab yourself" | Move it, word for word, to directly before the Lab Kit in `setup#lab` |
| `text#shape`, heading | Names six of eleven tools. Use a heading that names the topic, such as "Shaping lines: columns, characters and whole files". The ID stays `shape` |
| `scripting`, start | One or two sentences: for a first reading, `first`, `vars`, `tests` and `loops` are enough |
| `code-debug`, opening picture (`src/ws-9-art-f.js`, near 49) | Shows `KeyError: 'scool'`. Use the example of the text: `enrgy`, with the message Python really prints for it |
| `github#actions` | Show the zsh workflow of `github-project` first, then the Node one |
| `github`, opening picture and caption | Cover both halves: a commit history on the left, the pull request on the right |
| `py-oop`, caption in `data/placements.json` | It fits generators only. Describe the chapter: classes first, the generator chain as its end. Check that picture and caption agree |
| `os-internals#practice` | **Already done:** the paragraph before the project says where Linux comes from. Check and close |
| `routing#practice` and `vpn#practice` | One sentence each that links to that paragraph in `os-internals` |
| `net-local#hardware` | Link to the `wdutil` card, which has a recorded output. No new recording: it needs `sudo` |
| `capture#first` | Say in one sentence each what snaplen and promiscuous mode are; the glossary keeps its entries |
| `datascience`, caption | Mentions how far points lie from "the line". Explain the fitted line in one sentence in `datascience#distribution`, or change the caption |
| `cloud`, card `aws` | Write out `brew install awscli` |
| `containers#practice` | Write out `brew install kind` |

- [x] All sixteen done, each in the style of its chapter. Where a sentence states a fact, open the source or run the command first.

### 1C: the repository itself

- [x] **`README.md`: a map of the folders**, as a table under "Build and test". One line each: `chapters` and `data` (the book), `src` (design and labs), `packages` (parsers, patterns, lab parts), `labs` and `docker` (files for readers), `dist` (the built book, checked by CI), `apps` and `apple` (the terminal, Mac and iOS readers), `tools` and `test`, `docs` (wiki, style, plans). Above it, one sentence: whoever only wants to read downloads `CODEX_LMS.html` from the latest release.
- [x] **Remove `tools/fix_ascii.py`.** Nothing uses it; only an old plan mentions it. Confirm with `git grep -w fix_ascii`.
- [x] **Add `tools/setup_mac.sh`**, the set-up script of Phase 0, once it has worked here. Without the fixed branch name. Mention it in the wiki page on building.

### 1D: posters

Eight posters from Gotti's reading folder that the gallery lacks (three for JPEG, two for PNG, two for PPM, one for TGA) carry **no** CC BY notice, so they stay out. Five unused ones do carry "CC BY 4.0": `binary/otf.png`, `binary/ttf.png`, `binary/weird/polymock.png`, `binary/weird/unidoom.png`, `binary/weird/zippng.png` in `github.com/corkami/pics` at `669facb`.

- [x] Add `polymock`, `zippng` and `unidoom` to `data/posters/list.txt`. Look at each picture before you write its description.
- [x] Run `tools/posters.py` on the three new posters in a temporary folder and append their index entries. Preserve the existing AVIFs byte for byte.
- [x] 126 becomes 129 in `chapters/ch_ref_posters.py`, `README.md` and wherever `git grep` finds that count.
- [x] Link `polymock` and `zippng` from the section on polyglots in `formats`.

### 1E: rows that are settled

- [x] `later.md`: move the finished rows to "Done" with their proof. Close "capture/conversation …" and "xml/mac …" with the decision of 31 December 2026. In the row on `src/sim.js`, remove the four option faults that are mended.
- [x] `docs/README.md`, "Waiting for Gotti": remove the Stanford link if `curl -sIL https://nlp.stanford.edu/IR-book/` answers 200. A stored copy of 21 October 2026 shows that the page works. Remove the poster choice.

## Phase 2: checks on a real Mac

Write every result into `docs/finish/mac-checks.md`: date, versions, step, expected, seen, what changes in the book. **"Different from expected" is a result, not a failure.** Most expectations were recorded with Safari 26.6.2, and this Mac has had Safari 27 since December, so expect differences.

Automate Safari only as far as it goes without changing a setting. If the Develop menu is off, ask Gotti to turn it on.

### 2A: Safari S1 to S8

The full steps are in `docs/expand/plans/devtools.md`, from "Safari and iPhone steps for Gotti". Take the pages from the downloads of the `devtools` chapter and from `labs/devtools-project/`. If a page of the brief is not there, rebuild it from `docs/expand/research/devtools.md`, outside the repository, and say so.

| Step | Checks | Expected in Safari 26.6.2 |
| --- | --- | --- |
| S1 | Console error on the debug page | `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16` |
| S2 | CORS refusal, page and Console | page: `TypeError: Load failed`; write down the Console line |
| S3 | Long tasks | `no long task reported` |
| S4 | Storage and service worker | `indexedDB pi \| cache cached-app`. Remove the worker afterwards |
| S5 | File picker, broken and mended | `window.showOpenFilePicker is not a function`, then the file input |
| S6 | Temporal | `Can't find variable: Temporal` at 11:21 |
| S7 | Mixed content | write down what appears. Change no system setting; the blocked case may stay NOT RUN |
| S8 | Responsive Design Mode | it opens; note the size and whether Simulator is offered |

- [ ] Bind every server to `127.0.0.1` and stop it afterwards.

### 2B: cookies

- [ ] `cookies#anatomy`, "Set-Cookie workbench": send the header of **every** preset, the three "Mistake" ones included, from a small local server and see in Safari's Storage tab what is kept. Once over `http://127.0.0.1`, once over HTTPS with a certificate made for the test. **Do not add that certificate to the keychain:** Gotti accepts it for the visit, or the HTTPS half stays NOT RUN.
- [ ] Compare with the text near lines 53, 58 and 141 of `chapters/ch_9_cookies.py`, which speaks of "Safari before version 27".

### 2C: Mac steps never tried

| Chapter | Run |
| --- | --- |
| `video` | Finder information, QuickTime playback and Movie Inspector on the six clips; `mdls`; `avconvert` as the project describes; whether QuickTime accepts repair C |
| `streaming` | The project on macOS, including the Content-Type of `.ts`; then `live.m3u8` in Safari |
| `ble` | `system_profiler SPBluetoothDataType`. Wireshark 5.0 only if it is installed or Gotti agrees to install it |
| `sound` | `afinfo`, `afplay`, `afconvert` as on their cards |
| `images` | The commands of the last project step, with `sips` and the Display P3 profile |
| `hardware`, `screens` | The read-only inventory commands |

- [ ] Remove private details before anything is written down.
- [ ] A command with sound: tell Gotti first, volume low.

### 2D: correct the book

- [x] Replace NOT RUN with the result and its version, or keep NOT RUN with the reason. Correct wrong text only where a run proves it, in its own commit, and record it in `docs/restructure/errata.md`.

## Phase 3: Xcode, Mac app and iOS

CI builds the Mac app and the iOS app, but nothing ever **starts** the iOS app, and the new downloads in File Reference were never tried in either.

### 3A: rebuild

- [x] Run the [test list](#test-list). Commit `dist/` and the generated tables.

### 3B: core tests and the Mac app

```bash
swift test --package-path apple
(cd apple && xcodegen generate)
DD="$HOME/codex-derived"
xcodebuild -project apple/CODEX_LMS.xcodeproj -scheme CODEX_LMS -configuration Debug \
  -destination 'platform=macOS' -derivedDataPath "$DD" \
  CODE_SIGN_IDENTITY=- CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM= ENABLE_HARDENED_RUNTIME=NO build
```

The project file is generated and ignored by git. Keep build products outside the clone.

- [ ] **Protect the reading progress first.** Quit every CODEX_LMS app and terminal reader. If `state.json` exists, copy it to `~/codex-state-backup/` with a date and note its SHA-256. Start the test app with another home folder:

  ```bash
  T=$(mktemp -d); CFFIXED_USER_HOME="$T" "$DD/Build/Products/Debug/CODEX_LMS.app/Contents/MacOS/CODEX_LMS"
  ```

  This was not tried before. Check at once that `state.json` appears under `$T` and that the hash of the real file is unchanged. If the app writes to the real file, quit it, put the copy back and do the Mac checks by hand with Gotti.
- [ ] Check, in light and dark: start, sidebar, native search, back and forward, section menu, zoom, a deep link to `#file-reference/find`, the filters, one sheet, one pattern.
- [ ] **Downloads:** a sheet's sample, a `.hexpat` pattern and a project kit each open the Save panel, and the saved file is identical to the original.
- [ ] **Open a file…** in a sheet, a Python block, a lab with sound, and an external link, which opens in the browser.
- [ ] Quit and start again: the page and one finished checkpoint are remembered.
- [ ] Afterwards compare the SHA-256 of the real `state.json` with the note.

### 3C: simulator, iPhone and iPad

```bash
xcrun simctl list devices available
xcodebuild -project apple/CODEX_LMS.xcodeproj -scheme CODEX_LMS -derivedDataPath "$DD" \
  -destination "platform=iOS Simulator,id=UDID" CODE_SIGNING_ALLOWED=NO build
xcrun simctl boot UDID; open -a Simulator
xcrun simctl install UDID "$DD/Build/Products/Debug-iphonesimulator/CODEX_LMS.app"
xcrun simctl launch --console-pty UDID io.github.codexlms.reader
xcrun simctl io UDID screenshot ~/codex-shots/NAME.png
```

Use one iPhone and one iPad with the newest installed runtime. If a runtime is missing, ask before downloading it: it is several gigabytes.

- [ ] On both: start without a crash, the contents list, search, a deep link, portrait and landscape, light and dark, the largest text size.
- [ ] File Reference: filters, a sheet with its tour and all views, a pattern, nothing wider than the screen except tables that scroll inside their box.
- [ ] Downloads arrive in **Files, On My iPhone, CODEX_LMS, Downloads**, and a second download of the same name gets a number.
- [ ] Python block, a terminal mission, sound after a tap, progress after a restart.
- [ ] VoiceOver or Accessibility Inspector: names of the filter buttons, the search field and the byte grid.
- [ ] The same book in **Safari** of the simulator: `#file-reference/find`, one lab, one Python block.
- [ ] Mend what you find if it is small. A larger fault goes to Gate A. Add these commands to the wiki page on the Apple app.

### 3D: iOS Simulator and remaining checks

1. **File Reference in Safari.** As part of 3C, serve `dist/` on `127.0.0.1` and open `http://127.0.0.1:8765/#file-reference/find` in Safari on the iOS Simulator. Check filters, a sheet, a tour and a pattern download. Stop the server afterwards.
2. **Skip physical-device app signing and launch.** The 3C simulator run replaces this step.
3. **S9.** Use Safari’s Develop menu on the Mac to inspect the iOS Simulator page. Record the simulator model and iOS version. The cable, Trust and Wi-Fi steps stay NOT RUN.
4. **E129.** Leave open.

Record results as “iOS Simulator” with the model and iOS version. Keep “File Reference and S9 on a real iPhone, optional” under “Waiting for Gotti” in `docs/README.md`.

> **⛔ Gate A.** A fresh agent reviews the pull request against this plan and writes `docs/finish/review.md`. CI is green. Tell Gotti: what readers get, the results of Phases 2 and 3, P1, the size, what stayed NOT RUN. **Stop.** He merges.

## Phase 4: more practice

New branch `finish/practice` from the new `main`.

### 4A: outlines first

For each row below, write 5 to 15 lines in `docs/finish/outlines.md`: what the reader does, what is new compared with the chapter, the ID, where it stands, the check, the time it adds. No chapter text yet.

> **⛔ Gate B.** Gotti reads the outlines and P2 to P4. **Stop.**

**What every item needs**

- **"See it for real":** an `H2` with the ID `real` before the closing section, as in the 122 chapters that have one. Real files or commands on the reader's Mac, read-only or inside `~/lab`, output that was really recorded, and one thing the simulation cannot show.
- **Lab:** its own `src/` file, keyboard and screen reader, both themes, 390 px, offline, an entry in the browser test of its part.
- **Exercise:** steps, hint, solution, why, and a check that accepts every right answer. The solution is run.

### 4B: wave 1, computers and the shell

| Chapter | Add |
| --- | --- |
| `computers` | Two or three conversions with pencil and paper; a small lab for byte order in `numbers`; See it for real |
| `zsh-basics` | Missions for its practice terminal; See it for real |
| `pipes`, `text`, `scripting`, `system` | See it for real |
| `scripting` | An exercise that turns `triage.zsh` from `pipes` into a tool with options |
| `system` | Nothing more: the process simulator covers the practice terminal. Close that half of the row |
| `src/sim.js` | Here-documents, `>\|` and `NO_CLOBBER`, `$pipestatus` and `pipefail`, `find -print0` with `xargs -0`, and `join`, `fold`, `fmt`, `xxd`, `base64`. For each: a case in `test/sim_options.js` that was first run in the real zsh, seen to fail, then mended. Update the paragraphs in `pipes#sim` and `text#sim` |

### 4C: wave 2, programming

| Chapter | Add |
| --- | --- |
| `code-lists`, `code-dicts`, `code-objects`, `code-debug`, `code-capstone`, `thinking`, `py-files` | See it for real. For `code-debug`: read an error from a program of the reader's own. For `thinking`: time `sort`, `uniq` and a set on a large log |
| `code-lists`, `code-dicts`, `code-objects` | The three exercises that exist only in JavaScript (`code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain`) in both languages. The IDs stay |
| Bit's missions | Seven hints give away most of the code (`code-3-pick`, `code-3-wall`, `code-4-corridor`, `code-4-trail`, `code-5-there-back`, `code-5-walk`, `code-5-return`). First hint an idea, second hint the shape, the code only in the solution |
| `thinking#structures` | A small lab for breadth-first search |
| `py-files` | Common mistakes, only from mistakes that were really tried |
| `github#actions` | Lab `ghactions` and the workflow above it show the same jobs and Node versions |

### 4D: wave 3, web, network and data

| Chapter | Add |
| --- | --- |
| `wireshark#tls` | A small HTTPS server the reader can start without `crypto-pki`, bound to `127.0.0.1` |
| `ssh#how` | A link to the lab "SSH transport" in `sec-identity`. No copy of it |
| `stats` | The power lab: slider up to 5,000 trials (`src/ws-9-stats.js`, near 118). Measure that it stays quick; otherwise fewer repetitions above 1,000 |
| `js-data` | One or two more checkpoint questions |
| `dom` | A short section on service workers and offline pages |
| `node#practice` | Exercises on modules, files and npm |
| `ml-linear` | A project on data the book already has |

- [ ] After each wave: `tools/study_times.py --write`, then `tools/chapters.py`, `tools/build.py`, `tools/add_v3_updates.py`, `tools/sync_docs.py`.
- [ ] On the Mac: run every new command in the real zsh, and repeat Parts 3B and 3C for the new labs.

> **⛔ Gate C.** Fresh review, green CI, size, study times before and after. **Stop.** Gotti merges.

## Phase 5: structure

New branch `finish/structure`. Readers' progress hangs on the place and ID of every exercise, so the proposal is to change little:

| Row | Proposal |
| --- | --- |
| `py-basics#operators` repeats the mask anatomy of `computers#numbers` | **Closed (no change):** already settled by C33 (`ledger.csv` `a17af4e6fe3c`); `Apply a mask to an address` in `py-basics#operators` is the only copy |
| `algorithms#graphs` holds four subjects | **Do:** four subheadings inside it. The ID `graphs` stays |
| `css`, 205 minutes | **Do:** a note before `display` that this is a good place to stop. No split |
| Python chapters use addresses and ports as examples | Close: they are explained where they stand |
| C3 and C34, moving pictures and exercises | Close: progress would be lost for little gain |
| `layers`, `handshake`, `dns`, `http` stand twice | Close: overview first, detail later, on purpose |
| `html#validate` holds the HTML and XML table | Close |
| `js-data` holds an exercise of `js-basics` | Close |
| `cookies` holds two subjects | Close until it grows |

> **⛔ Gate D.** Show the nine rows. **Stop.** After the yes: three changes, review, CI, Gotti merges.

## Phase 6: close

- [ ] Wait for CI on `main`. It publishes a prerelease. **Never choose a version yourself.**
- [ ] Download its files, `shasum -a 256 -c SHA256SUMS.txt`, open the page in Safari and start the released Mac app as in Part 3B.
- [ ] Ask Gotti whether it becomes the latest release. After his yes, set `prerelease=false` and `make_latest=true`, nothing else.
- [ ] Last small pull request: this plan finished, `docs/README.md` and `later.md` up to date, no current plan in `CLAUDE.md` and `AGENTS.md`. Gotti merges.

## Test list

Serve the build on its own port: `(cd dist && python3.12 -m http.server 8791 --bind 127.0.0.1 &)` and `export CODEX_PORT=8791`.

```bash
python3.12 tools/chapters.py && python3.12 tools/build.py && python3.12 tools/sync_docs.py
npm test && npx tsc --noEmit -p apps/tui
node test/sim_redir.js && node test/sim_options.js
python3.12 test/sources.py && python3.12 test/consistency.py && python3.12 tools/consistency.py
python3.12 tools/restructure.py check --phase 4 && python3.12 test/restructure.py
python3.12 test/code_pairs.py && python3.12 test/itp_samples.py
python3.12 tools/lint_ascii.py --quiet && python3.12 tools/ui_style.py --check
python3.12 tools/add_v3_updates.py --check
for t in links navviz uipolish artviz a11y offline winad forensics; do python3.12 test/$t.py || break; done
python3.12 test/blocks.py CHAPTERS-YOU-CHANGED
```

Run browser tests one after another. `sound` and `navviz` have failed under load before; repeat a failure alone before you look for a cause. CI runs everything else.

## If something goes wrong

| What | Do |
| --- | --- |
| `dist/` differs after an untouched build | If only packed strings such as `"z":"…"` and `"zsize"` differ, it is zlib. Do not commit `dist/` from this Mac. Do the sources, Safari and Xcode here, and let a **cloud** session build and commit `dist/` with `setup-codex.sh` from the last plan. If other text differs, stop and tell Gotti |
| `restructure.py`: "its content has changed" or "is gone" | A row in `ledger.csv`. For a warning box: undo and ask |
| Push refused with `GH007` | See [Rules](#3-rules) |
| Xcode asks for a team or an Apple ID | For the simulator and the ad-hoc Mac build none is needed: check `CODE_SIGNING_ALLOWED=NO` or `CODE_SIGN_IDENTITY=-` |
| No matching simulator | `xcrun simctl list runtimes`. On an Intel Mac the runtime must be the universal one |
| `Get Info` or Safari automation needs a permission | Ask Gotti. Do not click it away for him |
| Quota or time runs out | Commit, push, write the next step into the log |

## Checks pending when this plan was written

- Phase 3 had yet to run. For the current results, see the [Progress table](#progress) and [Mac and Simulator checks](mac-checks.md).
- The 25 rows of Phase 4 were not checked one by one against today's chapters. Check each before its outline.
