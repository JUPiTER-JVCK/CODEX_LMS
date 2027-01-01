# Phase 4A outlines for Gate B

These 25 items follow the Phase 4 scope in the finish plan. Each proposed addition has an anchor or ID. Existing IDs are marked where they already own the material.

Times estimate the extra minutes a reader would spend. The project has its own time, and fixes to material readers already do have zero added time unless the outline adds a task. Recalculate stated chapter times with the repository formula after the waves. Output and performance checks below are acceptance checks for those waves.

## Wave 1 · Computers and the shell

### 1. Welcome · See it for real

- The reader keeps using Welcome to choose a path and try the page’s controls.
- The chapter already asks the reader to use their actual shell prompt and manual pages in Practice.
- A proposed native prompt or manual-page demo would repeat those observations.
- ID and place if reconsidered: `welcome#real`, after Practice and before `next`.
- Check the existing Practice once against the duplicate proposal. Recommend dropping the new section.
- Added time: 0 minutes.

### 2. Setting Up Your Lab · See it for real

- The reader verifies the installed toolchain and starts the lab using the chapter’s checklist.
- The chapter already works in Terminal and PyCharm on the reader’s Mac and inspects the files created by the Lab Kit.
- A second setup or file verification would repeat a task the reader has already done.
- ID and place if reconsidered: `setup#real`, after the practice terminal and before `next`.
- Check the setup checklist and verification exercise against the proposal. Recommend dropping the new section.
- Added time: 0 minutes.

### 3. How Computers Work and zsh Fundamentals · See it for real

- `computers`: drop a proposed native byte inspection. The reader already dumps text, a lab file and a Mac executable, sees the kernel’s script marker and compares tool layouts.
- `computers#real` would go before `next` if revived. The acceptance check is a distinct observation beyond `tools` and `programs`.
- `zsh-basics`: run disposable login, interactive and non-interactive shells with marker files under a temporary `ZDOTDIR`.
- The startup section lists which files zsh reads. This would show the actual sequence for each invocation on the reader’s Mac, without editing their profile.
- ID and place: `zsh-basics#real`, after the practice terminal and before `next`. Recommend keeping it.
- Record zsh and macOS versions and the ordered markers. Check normal shells against `zsh -f` and clean up only the disposable folder.
- Added time: `computers` 0 minutes, `zsh-basics` 6 minutes.

### 4. How Computers Work · Pencil-and-paper conversions

- Convert a small unsigned binary value to decimal, convert a different decimal value to hex, and regroup a binary sequence into hex digits.
- The existing converter lets readers observe the result. The exercise asks them to produce it through place value and grouping before checking it.
- Use fresh unsigned integers. The signed-eight-bit and packet-byte exercises already own their respective cases.
- Proposed ID and place: `computers-ex-convert-by-place-value`, in `computers#practice` before the existing byte exercises.
- Outline a place-value hint and a worked answer. Accept leading zeroes and either hex letter case.
- Check each answer independently by converting back. Add 5 minutes.

### 5. How Computers Work · Byte order lab

- Give the reader one 16-bit number and a two-byte tray. Ask them to arrange and read it in each byte order.
- Base conversion changes how a number is written. This lab keeps its value fixed and changes only the order of stored bytes.
- Proposed widget ID `computers-byte-order` in `computers#numbers`, immediately after `byte-order-endianness`. Use its own source file.
- Test a value with distinct bytes, a repeated-byte value and an input with a zero high byte. Swapping twice must restore the original order.
- Provide labelled controls, byte positions, and a result with the decoded value. Check keyboard, screen reader, both themes, 390 px, offline and the chapter browser suite.
- Added time: 5 minutes.

### 6. zsh Fundamentals · Practice-terminal missions

- Add two missions. Find a lab file with a space in its name using correct quoting, then narrow a wildcard to the intended files.
- Practice already asks readers to predict and repair quoting. Missions add feedback on a running shell task and exercise completion within the practice terminal.
- Proposed mission IDs `zsh-basics-quote-path` and `zsh-basics-match-files` under `zsh-basics#sim`. Use existing lab fixtures where their names fit.
- Ask for the selected paths or file contents. Give a hint about word boundaries and pattern scope, then a tested solution and why it works.
- Check at least two correct ways to quote the spaced path and reject a wildcard that returns extra files. Run solutions in real zsh on temporary copies and in the simulator.
- Added time: 8 minutes.

### 7. Streams and The Text-Processing Toolkit · See it for real

- `pipes`: send the same short, staggered Python output to a Terminal and to a pipe. Repeat with unbuffered output and watch when individual lines arrive.
- The chapter describes kernel back-pressure. This run shows user-space output buffering changing when stdout is connected to a terminal or a pipe on the reader’s Mac.
- ID and place: `pipes#real`, after the practice terminal and before `next`. Recommend keeping it.
- Check with fixed input and delays, compare the sequence of arrivals and final bytes, and record the Mac and Python versions. Use only a short-lived process.
- `text`: drop a proposed locale or BSD-tool demo. The existing chapter already covers C-locale ordering and runs the native commands with lab files.
- `text#real` would go before `next` if revived. Require a new observation beyond `model`, `order` and Practice.
- Added time: `pipes` 6 minutes, `text` 0 minutes.

### 8. Shell Scripting in zsh · Turn triage into a tool

- Start with the reader’s `triage.zsh` from the log-triage kit in `pipes#practice`. Add help, a result limit, and a log-file operand.
- The existing argument parser uses a practice input. This extends a report the reader has already built while preserving its output for the original invocation.
- Proposed ID and place: `scripting-ex-triage-with-options`, in `scripting#practice`. Link back to the kit and to `scripting#options`.
- Outline the option-parsing hint, usage, tested solution, and how the report is separated from argument validation.
- Check the default, help, a new limit, a path with spaces, an invalid option and a missing argument. Accept solutions with matching output and exit behaviour.
- Added time: 5 minutes.

### 9. Practice terminal · Shell options and text tools

- Let the reader use here-documents, `>|` and `NO_CLOBBER`, `$pipestatus` and `pipefail`, and NUL-delimited `find -print0` with `xargs -0`.
- Add the selected text tools `join`, `fold`, `fmt`, `xxd` and `base64`. Recommend leaving `jq`, `rg` and `fzf` outside the simulator under P4.
- Existing anchors `pipes#sim` and `text#sim` own the coverage notes. Update only claims proved by the new cases.
- Add a named case for each feature in `test/sim_options.js`. First record real zsh behaviour on disposable fixtures, observe the simulator fail, then verify the correction.
- Cover literal versus expanded here-documents, refused overwrite with a force override, status order across a failed pipeline and names containing spaces or newlines. Include encoding round trips and default tool conventions.
- Added time: 0 required minutes. The update improves existing practice commands.

### 10. Shell Scripting and System Tools · See it for real

- `scripting`: run the same harmless script from a different working folder in a disposable, stripped-down environment, then correct its path to the input.
- The scheduling section describes the reduced environment. This would reproduce and diagnose the failure on the reader’s Mac without creating any scheduled jobs.
- ID and place: `scripting#real`, after the practice terminal and before `next`. Recommend keeping it. Record failure and recovery with an absolute path.
- `system`: drop a separate See it for real section. Practice already starts, finds, stops and resumes an owned process on the Mac and inspects native state.
- `system#real` would go before `next` if revived. The process simulator in `system#signals` and the chapter’s native Practice cover the proposed general terminal.
- Close the general-terminal half in the later wave after checking the existing simulator against its stated tasks.
- Added time: `scripting` 6 minutes, `system` 0 minutes.

## Wave 2 · Programming

### 11. Bit’s missions · Rework seven hints

- The reader gets a first hint about the idea and a second about the structure. Runnable code stays in the solution.
- In `code-decide#sensors` (there is no `code-decide#bit`), retain `code-3-pick` and `code-3-wall`. Guide the reader to the tile or wall condition and its two outcomes.
- In `code-loops#bit`, retain `code-4-corridor` and `code-4-trail`. Guide the reader to a stopping condition and to advancing the robot once per repeat.
- In `code-funcs#bit`, retain `code-5-there-back`, `code-5-walk` and `code-5-return`. Distinguish repeated behaviour, a parameter and a returned result.
- The existing hints give away much of the program. Read each new first hint without the solution, then confirm the second hint still leaves a decision for the reader.
- Run the existing solutions in both supported language tracks and confirm mission completion with the same IDs. Added time: 0 minutes.

### 12. Lists, Dictionaries and Objects · Both language tracks

- The reader does the evens filter, totals and drain exercises in the language they chose for the chapter.
- Keep `code-6-ex-evens` in `code-lists#practice`, `code-7-ex-total` in `code-dicts#practice` and `code-9-ex-drain` in `code-objects#practice`.
- Supply Python starter, steps, hints, solution and explanation beside the existing JavaScript route. One logical exercise owns the saved completion ID.
- Match existing inputs and observable requirements. Check empty and mixed list input, reordered dictionary entries, and the drain boundary under the existing battery contract.
- Run both reference solutions and a second valid solution in each language. Reload after switching languages to verify progress uses the original IDs.
- Added time: 0 minutes per chapter when the reader chooses one language. Trying both is optional.

### 13. Lists, Dictionaries and Objects · See it for real

- `code-lists`: drop a separate list-filter run. Existing steps and Practice expose mutation, aliasing and filtered results with editable inputs.
- `code-dicts`: drop a separate lookup or totals run. Existing examples already expose missing keys, counts, distinct values and nested records.
- `code-objects`: drop an extra class demo. The chapter already compares instances and observes state across method calls.
- The three proposed anchors would be `code-lists#real`, `code-dicts#real` and `code-objects#real`, before each `next`.
- Check that the two-language exercises in item 12 preserve those observable contrasts. None of these native reruns adds a new observation.
- Added time: 0 minutes in each chapter.

### 14. Debugging and the Capstone · See it for real

- `code-debug`: run a tiny scratch program of the reader’s own from the real shell. Trigger one exception, identify their own file and line in the trace, fix it, and verify the output and exit status.
- The chapter shows a supplied mistake in a controlled program. The reader would get a trace from their own file and experience the shell’s failure and recovery.
- ID and place: `code-debug#real`, after Practice and before `next`. Recommend keeping it. Provide a short recorded version for each language with the path anonymised.
- `code-capstone`: drop a separate delivery-log demo. The project already asks readers to write and run their own program on the Mac and optionally round-trip a JSON file.
- `code-capstone#real` would go before `next` if revived. Check the project’s native run instructions against any proposed example first.
- Added time: `code-debug` 8 minutes, `code-capstone` 0 minutes.

### 15. Computational Thinking · See it for real

- Expand the bundled synthetic log into a large scratch input. Count the same distinct keys with a sorted stream followed by `uniq`, and with a set that stores the keys.
- The lab racer models growth. The real run shows elapsed time on this Mac and how equal answers come from an ordered stream or retained state.
- ID and place: `thinking#real`, after Practice and before `next`. Recommend keeping it.
- Time the methods on identical input at two sizes using repeat runs. Include sorting in the pipeline’s time and keep extraction consistent.
- Verify equal counts. Record sizes, tool versions and timings without claiming that one method always wins. Keep all generated data in scratch space.
- Added time: 8 minutes.

### 16. Computational Thinking · Breadth-first search lab

- Let the reader step through a small graph, predict the next queue entry and see each node’s distance from the start.
- The current section describes and runs breadth-first search. The new view exposes the pending queue, visited set and parent links together at every step.
- Proposed widget ID `thinking-bfs` in `thinking#structures`, directly after the existing search example. Use its own source file.
- Check a graph with a cycle, equal-length routes and a disconnected node. Record a fixed neighbour order for a reproducible trace.
- Provide labelled step/reset controls and a textual queue and traversal. Check keyboard, screen reader, both themes, 390 px, offline and the chapter browser suite.
- Added time: 5 minutes.

### 17. GitHub · Align the Actions lab with the workflow

- The reader traces the Node workflow shown immediately above the lab and sees the same jobs and matrix entries in the interactive view.
- The lab shows lint, test on Node 22 and 24, and package. Align it to the displayed check job on Node 24 and 26. Preserve the separate zsh example.
- Keep `github#actions` and the existing `ghactions` widget. Update its data and the explanatory sentence at that point.
- Compare the displayed job keys, dependencies and Node versions with the rendered workflow. Update the first-failure walkthrough to follow the failing matrix job and remove the obsolete package dependency from that walkthrough.
- Run GitHub Actions browser checks offline with both themes, a 390 px viewport, keyboard operation and labelled status.
- Added time: 0 minutes.

### 18. Files and Regular Expressions · Common mistakes and See it for real

- Try new candidate mistakes on temporary files before selecting them for the chapter (for example, resolving a relative path from the wrong working folder, or opening a file for writing and truncating it). Do **not** include a second read at end of file: that is already on the `file.read()` card.
- Keep a mistake only if the chapter does not already show it and the trial supplies a distinct symptom and correction. Proposed `py-files#common-mistakes` goes before the summary and Practice; leave it out if no new mistake warrants it.
- For the real section, inspect the process’s own open fixture with the Mac’s `lsof` while inside a `with` block and again immediately after it.
- The chapter explains descriptor lifetime and shows an in-memory object closing. Here the reader sees the native descriptor disappear while the process keeps running.
- ID and place: `py-files#real`, after the reference and before `glossary-and-next-steps`. Recommend keeping it.
- Confirm presence and absence for the same scratch filename. Record the Python and macOS versions and strip user paths and process IDs. Use no elevated privileges.
- Added time: 2 minutes for the mistakes and 6 for the real check.

## Wave 3 · Web, network and data

### 19. Wireshark · A self-contained loopback HTTPS fixture

- Start the tiny server on `127.0.0.1` so it works with `fetch.py` and `SSLKEYLOGFILE`, allowing the reader to decrypt their own request and see `GET /`.
- The chapter has a recording that depends on material from `crypto-pki`. This gives the reader a reproducible local endpoint using the standard TLS stack and disposable certificate files.
- Retain `wireshark#tls`. Place the fixture instructions beside the existing recording, keep the recording as a fallback, and leave the locked danger box unchanged.
- Check the listener is loopback-only, that certificate verification succeeds for the fixture, that `fetch.py` with `SSLKEYLOGFILE` produces a key log Wireshark can use to decrypt `GET /`, and that the response matches. Repeat using a temporary folder and record tool versions.
- Tell the reader to delete the key log and test key afterwards. Observe the loopback handshake and application-data records. Keep the exercise on the reader’s own test traffic and leave system trust settings alone.
- Added time: 8 minutes.

### 20. SSH · Link to the existing transport lab

- Follow one link from the transport explanation to **SSH transport** in the identity chapter.
- The explanation in `ssh#how` is already present. The reader gains the existing interactive view of the sequence.
- Keep the source anchor `ssh#how` and link to `sec-identity#ssh`, which contains the existing `ssh` widget. Place the link immediately after the transport overview.
- Verify the link resolves in the offline book and lands beside the lab. Check that the link name describes the destination.
- The lab remains at its current home and is optional here. Added time: 0 required minutes.

### 21. Statistics · Raise the power-lab slider limit

- Increase the **Trials each** slider from 1,000 to 5,000. “Trials each” is the sample size of A and B, not the number of comparisons.
- The lesson of a higher limit is statistical power: a larger sample finds a smaller difference.
- Keep `stats#tests` and the existing `statsim` widget in A/B mode. Update the paragraph in `stats#tests` that says to go as far as the slider goes, gives 71% at 1,000, and says about 1,250 trials is something “this lab cannot set”.
- Check every figure both by calculation and in the running lab. Time the default, 1,000 and 5,000 settings in the browser and verify the displayed sample size matches the trials actually run.
- **Never run fewer trials than the slider shows.** If 5,000 trials stall input or paint on the test Mac, report it rather than silently reducing the simulation count. Check keyboard, accessible values, both themes, 390 px and offline.
- Added time: 0 required minutes.

### 22. JavaScript Data · Two more checkpoint questions

- Predict the effect of a JSON round trip on a date value and decide when grouping data needs an object versus an array.
- The chapter already teaches dates and collection shape. The added questions test applying those rules to a fresh input without another lab.
- Keep checkpoint `js-data-ch-javascript-data-checkpoint` in `js-data#practice`. Append both questions and preserve existing entries and progress.
- Explain why each answer follows from the example and why the distractors fail. Check the date result without relying on a machine’s local time zone.
- Run the short reference examples in Node and verify answers and persisted checkpoint scoring in the browser.
- Added time: 2 minutes.

### 23. The DOM · A short offline-page section

- Start a local practice page, load it once online, then switch the browser’s test tab offline and reload. Compare a warm cache and a first visit with no cache.
- `dom#storage` introduces service workers and caching. This section would show a controlled page surviving a navigation and the visible fallback when the page has never been cached.
- Proposed `dom#offline` immediately after `storage`. Keep the introduction there and cross-link to the one demonstration.
- Use a disposable loopback origin and browser context. Check same-origin scope, offline reload, a cold-cache failure, and cleanup by unregistering the worker.
- Keep the section short given the chapter’s current 205 minutes. Verify Chromium and Safari with no external requests, both themes, 390 px and accessible status text.
- Added time: 5 minutes.

### 24. Node.js · Exercises on modules, files and npm

- Split a small report into an importable module and a command-line entry point, then read a bundled fixture and run the report through a local npm script.
- The modules, files and npm sections show those tools individually. The current two exercises focus on a top-talkers tool. These tasks check module boundaries and repeatable invocation.
- Proposed IDs `node-ex-module-boundary`, `node-ex-file-errors` and `node-ex-npm-script`, appended in `node#practice`.
- Give each exercise a hint, a working solution, and an explanation of what its interface promises. Use a scratch package and the built-in Node APIs so npm installs nothing.
- Run alternate correct implementations. Check import without output, error handling for a missing file, and the same report and exit status when run directly or via npm.
- Added time: 15 minutes total.

### 25. Linear Models · A project on the chapter’s existing data

- Reuse the packaged scikit-learn dataset already used by the chapter. Compare the supplied baseline with one regularisation change, and report a confusion matrix on a fixed held-out split.
- The existing run reports one accuracy and shows coefficients. The project adds class-by-class error counts and an explanation of what a single accuracy hides.
- Proposed ID `mllin-pr-compare-linear-models` in `ml-linear#practice`, before `ml-linear#real`.
- Require both versions to learn preprocessing from training data only. Keep the split, label interpretation and metric definitions fixed.
- Check that prediction count equals the test set size, the confusion-matrix counts sum correctly, and the report identifies label meanings and one limitation. Run offline with the chapter’s installed dependency.
- Added time: 25 minutes of project time, stated separately from chapter reading time.

## Gate B summary

- **P2.** Approve keeping Welcome and Setting Up Your Lab without a new See it for real section. Their existing native tasks cover the proposed observations.
- **P3.** Approve each section on its own merit. Keep the proposals for `zsh-basics`, `pipes`, `scripting`, `code-debug`, `thinking` and `py-files`. Drop the proposals for `computers`, `text`, `system`, `code-lists`, `code-dicts`, `code-objects` and `code-capstone`. Close the separate `system` practice-terminal request once its existing process simulator coverage has been checked.
- **P4.** Approve keeping `jq`, `rg` and `fzf` outside the practice terminal. Focus the emulator work on the listed shell semantics and text tools.

| Chapter | Extra reader time |
| --- | ---: |
| `welcome`, `setup` | 0 each |
| `computers` | 10 min |
| `zsh-basics` | 14 min |
| `pipes` | 6 min |
| `text`, `system` | 0 each |
| `scripting` | 11 min |
| `code-decide`, `code-loops`, `code-funcs` | 0 each |
| `code-lists`, `code-dicts`, `code-objects` | 0 each |
| `code-debug` | 8 min |
| `code-capstone` | 0 |
| `thinking` | 13 min |
| `github` | 0 |
| `py-files` | 8 min |
| `wireshark` | 8 min |
| `ssh`, `stats` | 0 each |
| `js-data` | 2 min |
| `dom` | 5 min |
| `node` | 15 min |
| `ml-linear` | 25 min project |
| **Total** | **100 min of chapter activity + 25 min project** |
