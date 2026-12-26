# Build plan: Browser DevTools

This plan is for chapter `devtools`. It is a build plan, not chapter prose. Gotti approved it on 26 December 2026, with the changes in that approval. The chapter may now be built from this plan. Safari and iPhone results stay NOT RUN until Gotti sends them.

Brief: `docs/expand/research/devtools.md`. Checks: `docs/expand/research/devtools-checks.py`. The brief is unverified in places. Every claim below was rechecked against a source, a repository file, or a run that this plan names. Browser output that was not captured is marked **NOT RUN**. Do not invent browser output.

The plan uses British spelling. Code, commands, product names, quotations and interface labels stay as they are.

Repository checkout for this plan: `/tmp/codex-v4`, branch `cursor/step4-wave1-plans-f98c`, based on `main` at `6ecac82`. Chapter source read: `data/base/devtools.json`.

## Identity

| Item | Value |
| --- | --- |
| ID | `devtools` |
| Title | Browser DevTools |
| Part | Web Development (`web`) |
| Place | After `#js-async`, before `#dom` |
| Kind | Expansion of the existing chapter |
| Placement file | `0680` in `data/placements.json`. Stays. |
| Chapter file field | `34-devtools.gm`. Stays. |
| Level | core |
| Current stated time | 115 minutes. Formula on the current text: 115.882, which `in_fives` stores as 115. |
| Planned time | 173.323 minutes. Recount after the text exists. Stay inside 160–180. |
| Project time | 90 minutes, stated on the project. Not in the 173. |

`needs` stay `js-deeper`, `css` and `http`.

Current curriculum number, from `dist/toc.json` on this checkout: `#js-async` is 70, `#devtools` is 71, `#dom` is 72. The brief’s “curriculum number 069” is out of date.

The lead leaves the place unchanged. `#js-async` already points onward through the book order. The chapter’s own Next link still names `#dom`. Links stay to `#js-deeper`, `#css`, `#http`, `#dom` and `#cookies`.

## What the reader can do

Keep the six current goals. Add these:

- Name the Chrome panel and the Safari tab that answer the same question, including Timelines where Chrome has Performance, and Storage where Chrome has Application.
- Say why the summary stays at `loading...` when `app.js` throws, and read the Chrome message and the Safari message for that bug.
- Tell a `200` with a body from a `304` with no body.
- Read a CORS failure in both browsers, and say that the other origin answered and the browser still hid the body.
- Say what mixed content is, and that a page served as `http://127.0.0.1` is a different case from an HTTPS page that fetches `http:`.
- Find IndexedDB, cache storage and a service worker in Chrome’s Application panel and in Safari’s Storage tab.
- Inspect a page on an iPhone from a Mac, using Apple’s current steps, when a phone is available.
- Recheck a page that failed in one Safari version, rather than treating that recording as every Safari.

The taught path in the page needs no second browser. See it for real uses the reader’s own Chrome and Safari. The project serves a page on `127.0.0.1`.

## What this chapter does not do

- Not a second JavaScript course. `#js-deeper` and `#js-async` stay the homes of those ideas.
- Not a cookie-tracking chapter. Keep cookie inspection. Link `#cookies`. Do not reteach tracking.
- Not an attack lab. A HAR file and a copied `curl` command are treated as secrets.
- Do not teach how to disable the browser’s cross-origin check, and do not teach how to turn mixed-content blocking off.
- Do not pretend the book’s drawer is Chrome or Safari. A lab that needs a breakpoint, Performance or a real CORS line says so.
- Do not claim an iTERMiNAL panel. `docs/itp-facts.md` lists no DevTools panel.
- The locked danger box `Never keep secrets in localStorage` stays. Only a link target, a link title, or the place of the box may change without asking.

## What stays, what changes, and what is new

Keep every existing ID. The practice-server files and the exercise IDs already in the chapter are permanent. Nothing already in `data/base/devtools.json` is removed.

The brief said Lab 1 was a four-question quiz and Lab 2 repeated the scrape exercise. The current chapter has neither of those labs. It has one widget that the formula counts as a lab: `netwaterfall`. The scrape stays the exercise `devtools-ex-scrape-the-client-table-to-json`.

### Chapter, sections, exercises, checkpoint, widgets, files and cards

| ID | Kind | Decision |
| --- | --- | --- |
| `devtools` | Chapter | Stays. Title stays Browser DevTools. |
| `open` | Section | Stays. Heading may gain the Safari setting already taught in `#web-intro/tools`. |
| `panels` | Section | Changes. The table gains Timelines, Storage, Graphics, Layers and Audit beside the Chrome names. The ID stays. |
| `console` | Section | Stays. |
| `levels-filters-and-context` | Section | Stays. |
| `console-api` | Section | Stays. |
| `tables-groups-counters-and-assertions` | Section | Stays. |
| `utilities` | Section | Stays. |
| `drill-scrape-a-router-status-page` | Section | Stays. The scrape stays a drill and an exercise. |
| `live` | Section | Changes. Lab 3 sits here. The ID stays. |
| `elements` | Section | Stays. |
| `network` | Section | Changes. CORS and mixed content get their own section. The ID stays. `netwaterfall` stays. |
| `reading-the-timing-breakdown` | Section | Stays. |
| `replay-export-and-block` | Section | Changes. Lab 5 and Lab 6 sit here. The ID stays. |
| `drill-requests-that-went-wrong` | Section | Stays. The practice page and `https://nocors.example` stay. |
| `debugger` | Section | Changes. Lab 1 and Lab 4 sit here. The two file blocks stay. |
| `kinds-of-breakpoint` | Section | Stays. |
| `stepping` | Section | Stays. |
| `minified-code-and-source-maps` | Section | Stays. |
| `storage` | Section | Changes. IndexedDB, cache storage and service workers are inspected here. Lab 7 and Lab 8 sit here. The ID stays. |
| `performance` | Section | Changes. Safari’s Timelines tab is named beside Performance. Lab 9 sits here. The ID stays. |
| `recipe` | Section | Stays. |
| `mistakes` | Section | Changes. Add the CORS and mixed-content mistakes. The ID stays. |
| `practice` | Section | Changes. The project and two checkpoint questions are added. Existing exercise IDs stay. |
| `reference` | Section | Stays. |
| `ref-console-api` | Section | Stays. |
| `ref-utilities` | Section | Stays. |
| `real` | Section | Changes. See it for real keeps the reader’s own browsers, and names Safari’s Storage tab beside Application. The ID stays. |
| `glossary-and-next-steps` | Section | Changes. New terms may be added. Next still names `#dom`. The ID stays. |
| `devtools-ex-scrape-the-client-table-to-json` | Exercise, JavaScript | Stays. Check values stay: four clients; second client `pi` at `192.168.1.50`; fourth link `wired`; third MAC `3c:2a:f4:12:34:70`. |
| `devtools-ex-debugging-hunt-four-bugs-one-page` | Exercise, JavaScript | Stays. |
| `devtools-ex-read-the-network-pane` | Exercise, thinking | Stays. |
| `devtools-ex-copy-as-curl-against-your-own-server` | Exercise, terminal | Stays. |
| `devtools-ex-break-it-then-make-it-survive-retry-api-flaky` | Exercise, JavaScript | Stays. Check values stay: first status `503`, second `200`, body `{"ok":true,"attempt":2}`. |
| `devtools-ch-devtools-checkpoint` | Checkpoint | Changes. The six current questions stay. Two questions are added. The ID stays. |
| widget `netwaterfall` | Widget, counted as a lab | Stays. |
| widget `art` | Opening picture, placed from `data/placements.json` | Stays. The lead owns that file. Caption stays unless the lead changes it. |
| file `index.html` | Named file block | Stays. Permanent debug page. |
| file `app.js` | Named file block | Stays. Permanent debug script. 675 bytes as stored in the chapter. |
| `devtools-copy-as-curl` | Command card | Stays. |
| `js-debugger-statement` | Command card | Stays. |
| `document-cookie` | Command card | Stays. |
| `console-table` | Command card | Stays. |
| `console-dir` | Command card | Stays. |
| `console-group` | Command card | Stays. |
| `console-count` | Command card | Stays. |
| `console-time` | Command card | Stays. |
| `console-assert` | Command card | Stays. |
| `console-trace` | Command card | Stays. |
| `console-dollar-zero` | Command card | Stays. |
| `console-dollar` | Command card | Stays. |
| `console-xpath` | Command card | Stays. |
| `console-copy` | Command card | Stays. |
| `console-inspect` | Command card | Stays. |
| `console-monitor-events` | Command card | Stays. |

Practice pages already in the chapter have titles, not IDs. They stay: `gw-01 router status (practice page)`, `Change it from the Console`, `Requests to read`, `What does this page remember?`, `Debugging hunt`.

Practice-server routes already used by the chapter stay, in `src/sbsrc.js`: `/api/devices`, `/api/status`, `/api/flaky`, `/api/echo`, `https://nocors.example`, `http://lab.local`. The coding agent does not rename them. A change to `src/sbsrc.js` is a lead-visible engine change only if the mock itself must change. New labs that need a second origin on `127.0.0.1` use files the project ships, not a rewrite of `lab.local`.

Callout titles stay: `Two places to practise`, `One inspector per tab`, `Cookies in depth`, `Never keep secrets in localStorage`, `Asking an AI inside DevTools`.

### New IDs

These IDs are proposed. They stay as written only after Gotti approves this plan. None of them exists in the checkout today.

| ID | Kind |
| --- | --- |
| `cors-and-mixed-content` | Section |
| `iphone` | Section |
| `in-short` | Section |
| `lab-devtools-consoles` | Lab 1 |
| `lab-devtools-cors` | Lab 2 |
| `lab-devtools-edit` | Lab 3 |
| `lab-devtools-summary` | Lab 4 |
| `lab-devtools-cache` | Lab 5 |
| `lab-devtools-har` | Lab 6 |
| `lab-devtools-cookie` | Lab 7 |
| `lab-devtools-stores` | Lab 8 |
| `lab-devtools-longtask` | Lab 9 |
| `devtools-project` | Project |

No new exercise ID. The brief’s four thinking tasks are taught in the labs and in the two new checkpoint questions, so the chapter stays inside 180 minutes. The five current exercises stay.

## Section outline with minutes

Formula, from `tools/restructure.py`: words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0. `netwaterfall` is a widget whose name is not `poster` or `art`, so it counts as a lab.

Current chapter, measured on this checkout:

- 5,643 words / 200 = 28.215
- 169 code lines / 6 = 28.167
- 5 runnables × 0.5 = 2.5
- 3 JavaScript exercises × 12 = 36
- 1 terminal exercise × 5 = 5
- 1 thinking exercise × 5 = 5
- 6 checkpoint questions × 1 = 6
- 1 lab (`netwaterfall`) × 5 = 5
- 28.215 + 28.167 + 2.5 + 36 + 5 + 5 + 6 + 5 = **115.882**

The brief planned 180 with 9,800 words, 60 code lines, 9 labs, 6 terminal or thinking exercises and 8 questions. That mix does not match the current chapter: the current text already has 169 code lines, and `netwaterfall` already counts as a lab. Adding the brief’s four new thinking exercises on top of nine new labs would pass 180 if the current teaching stayed. This plan keeps the current teaching, keeps the five current exercises, adds nine labs, adds two checkpoint questions, and leaves the four thinking tasks inside the labs.

### Planned mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 7,098 words | 7,098 / 200 = **35.490** |
| Code | 182 lines | 182 / 6 = **30.333** |
| Runnable examples | 7 | 7 × 0.5 = **3.500** |
| Labs | 10 | 10 × 5 = **50** |
| JavaScript exercises | 3 | 3 × 12 = **36** |
| Terminal or thinking | 2 | 2 × 5 = **10** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **173.323** |

**35.490 + 30.333 + 3.500 + 50 + 36 + 10 + 8 = 173.323 minutes.**

The ten labs are `netwaterfall` plus the nine new labs. The two terminal or thinking exercises are the kept Network reading and the kept copy-as-cURL task. The eight checkpoint questions are the six current questions plus two new ones.

### Section budgets

Word check and line check are in the Sum row. Each row uses the same formula. Command cards inside a section count 0.

| Section ID | Heading | Labs | Words | Code | Run | Lab n | JS | Term | Q | Minutes |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| opening | Opening prose and the two callouts | | 220 | 0 | 0 | 0 | 0 | 0 | 0 | 1.100 |
| `open` | Opening the tools on your Mac | | 160 | 0 | 0 | 0 | 0 | 0 | 0 | 0.800 |
| `panels` | The panels and the questions they answer | | 280 | 11 | 0 | 0 | 0 | 0 | 0 | 3.233 |
| `console` | The Console is a REPL for the page | | 240 | 0 | 0 | 0 | 0 | 0 | 0 | 1.200 |
| `levels-filters-and-context` | Levels, filters and context | | 142 | 0 | 0 | 0 | 0 | 0 | 0 | 0.710 |
| `console-api` | The Console API | | 253 | 6 | 1 | 0 | 0 | 0 | 0 | 2.765 |
| `tables-groups-counters-and-assertions` | Tables, groups, counters and assertions | | 204 | 18 | 3 | 0 | 0 | 0 | 0 | 5.520 |
| `utilities` | Console utilities | | 243 | 0 | 0 | 0 | 0 | 0 | 0 | 1.215 |
| `drill-scrape-a-router-status-page` | Drill: scrape a router status page | | 271 | 18 | 0 | 0 | 0 | 0 | 0 | 4.355 |
| `live` | Changing the page live | `lab-devtools-edit` | 290 | 7 | 0 | 1 | 0 | 0 | 0 | 7.617 |
| `elements` | Elements: the live DOM, its styles and its box | | 291 | 0 | 0 | 0 | 0 | 0 | 0 | 1.455 |
| `network` | Network: every request, timed | `netwaterfall` | 300 | 0 | 0 | 1 | 0 | 0 | 0 | 6.500 |
| `reading-the-timing-breakdown` | Reading the timing breakdown | | 134 | 6 | 0 | 0 | 0 | 0 | 0 | 1.670 |
| `replay-export-and-block` | Replay, export and block | `lab-devtools-cache`, `lab-devtools-har` | 240 | 6 | 1 | 2 | 0 | 0 | 0 | 12.700 |
| `drill-requests-that-went-wrong` | Drill: requests that went wrong | | 176 | 23 | 0 | 0 | 0 | 0 | 0 | 4.713 |
| `cors-and-mixed-content` | CORS and mixed content | `lab-devtools-cors` | 420 | 6 | 1 | 1 | 0 | 0 | 0 | 8.600 |
| `debugger` | Sources and the debugger | `lab-devtools-consoles`, `lab-devtools-summary` | 400 | 33 | 0 | 2 | 0 | 0 | 0 | 17.500 |
| `kinds-of-breakpoint` | Kinds of breakpoint | | 209 | 0 | 0 | 0 | 0 | 0 | 0 | 1.045 |
| `stepping` | Stepping | | 119 | 0 | 0 | 0 | 0 | 0 | 0 | 0.595 |
| `minified-code-and-source-maps` | Minified code and source maps | | 91 | 0 | 0 | 0 | 0 | 0 | 0 | 0.455 |
| `storage` | Storage: what the site remembers | `lab-devtools-cookie`, `lab-devtools-stores` | 520 | 12 | 1 | 2 | 0 | 0 | 0 | 15.100 |
| `iphone` | Inspect an iPhone from a Mac | | 360 | 0 | 0 | 0 | 0 | 0 | 0 | 1.800 |
| `performance` | Performance, Timelines and Lighthouse | `lab-devtools-longtask` | 580 | 6 | 0 | 1 | 0 | 0 | 0 | 8.900 |
| `recipe` | A debugging recipe | | 261 | 30 | 0 | 0 | 0 | 0 | 0 | 6.305 |
| `mistakes` | Common mistakes | | 250 | 0 | 0 | 0 | 0 | 0 | 0 | 1.250 |
| `in-short` | In short | | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0.500 |
| `practice` | Practice | | 80 | 0 | 0 | 0 | 3 | 2 | 8 | 54.400 |
| `reference` | Command reference | | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 0.130 |
| `ref-console-api` | Console API | | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0.020 |
| `ref-utilities` | Console utilities | | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0.020 |
| `real` | See it for real | | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0.700 |
| `glossary-and-next-steps` | Key terms and what comes next | | 90 | 0 | 0 | 0 | 0 | 0 | 0 | 0.450 |
| **Sum** | | | **7,098** | **182** | **7** | **10** | **3** | **2** | **8** | **173.323** |

If the finished text misses 160–180, cut new prose before cutting a kept section. Do not drop below seven working labs. Do not add a thinking exercise to buy minutes.

The two new runnable examples are the CORS `fetch` on the local pair of ports, and the store page that writes IndexedDB, cache storage and a service worker. Existing `jsrun` examples stay.

## Labs

Nine new labs, plus the kept `netwaterfall`. Each new lab works offline in the page. Keyboard. One column near 390 px. Light and dark. State not by colour alone. Step buttons when motion is reduced. The lab shows the evidence and hides only the answer. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value. Check sits directly under the button. A wrong answer says which box is wrong and where to look. Letter case is ignored unless the box asks for a browser message. A lab that quotes Safari uses the labelled recording until Gotti rechecks Safari. Every Safari and iPhone result stays NOT RUN until Gotti sends it. The book’s drawer is not Chrome and not Safari.

`netwaterfall` stays as it is. `test/labs.py` already checks that Slow database query says the server is the bottleneck and shows `time_total`.

### Lab 1 — `lab-devtools-consoles`

The same broken page in both browsers.

- **Evidence the reader sees:** the debug page `index.html` and `app.js`; the summary `loading...`; the Chrome line captured on this Mac; the labelled Safari line, marked NOT RUN until Gotti sends it.
- **Question.** The error lines are evidence. Ask what caused the summary to stay at `loading...`, and what the reader should change in `app.js`. These are choices. The Chrome sentence or the Safari sentence alone is not a choice.
- **Choices, the cause.** Correct: the loop reads past the last device, so `list[i]` is `undefined` and the read of `online` throws before the summary is written. Wrong: `render` never runs because the summary starts as `loading...`. Message: “The summary is written only after `countOnline` returns. Look at the loop bound.” Wrong: the Chrome error line is the cause, and nothing in the loop is wrong. Message: “The error line is the evidence. The loop bound is the cause.”
- **Choices, the change.** Correct: change `i <= list.length` to `i < list.length`. Wrong: change only the summary line. Message: “Changing the summary line leaves the loop as it is.” Wrong: copy the error line into the change box. Message: “Copying the error line does not say what to edit.”

On this planning Mac, Playwright Chromium 153.0.8010.12 and Chrome 159.0.8154.113 both left the summary at `loading...`. CDP reported `Uncaught` and `TypeError: Cannot read properties of undefined (reading 'online')` at `app.js:12:17`. Safari was **NOT RUN**.

### Lab 2 — `lab-devtools-cors`

The other server answered, and the page still failed.

- **Evidence the reader sees:** origin `http://127.0.0.1:8777`; request `http://127.0.0.1:8778/data.json`; the other server’s `200` and `{"ok":true}`; the browser’s refusal. Ports in the shipped lab follow the files the coding agent ships. The ports 8777 and 8778 are the capture ports in this plan.
- **Question.** The status, the body and the browser refusal are evidence. Ask why this page failed even though the other server answered, and what the other server would have to send. These are choices. Safari’s own line stays NOT RUN until Gotti sends it.
- **Choices, why the page failed.** Correct: the browser hid the body because the other origin sent no `Access-Control-Allow-Origin` header. Wrong: the other server did not answer, because the page failed. Message: “The other server’s card shows 200, and this page still failed. Look at the missing header.” Wrong: status 200 means this page already read the JSON. Message: “Status 200 is not permission for this page to read the body.”
- **Choices, what the other server must send.** Correct: `Access-Control-Allow-Origin` naming this page’s origin. Wrong: the same `200` and `{"ok":true}` again. Message: “The other server already sent that body. The page still could not read it.” Wrong: a mixed-content warning. Message: “Both URLs in this lab are HTTP. Look at the missing CORS header.”

Captured on this Mac: `curl -sI http://127.0.0.1:8778/data.json` showed `200` and no `Access-Control-Allow-Origin`. Chromium 153 and Chrome 159 both printed the CORS console line above. Both page catches were `TypeError: Failed to fetch`. CDP `Network.loadingFailed` reported `corsError: MissingAllowOriginHeader`.

### Lab 3 — `lab-devtools-edit`

The edit disappears.

- **Evidence the reader sees:** a heading; a changed heading; the heading after Reload.
- **Answer:** the changed heading is visible before the reload and gone after it. The file on the server did not change.
- **Wrong-answer messages:** “The before-reload box is wrong. The heading card still shows the edit.” “The after-reload box is wrong. Reload puts the original heading back.” 
- **Accepts:** the original heading text; the edited heading text; `gone`; `the original heading`; `the file did not change`. Expecting the edit to remain after reload fails.

### Lab 4 — `lab-devtools-summary`

Why the summary stays loading.

- **Evidence the reader sees:** `i`, `list[i]`, the device or `undefined`, and the summary.
- **Answer:** the list length is 4. When `i` is 4, `list[i]` is `undefined` and the read of `online` throws. The summary stays `loading...`. Changing the loop to `i < list.length` makes the summary `3 of 4 online`.
- **Wrong-answer messages:** “The length box is wrong. Count the devices in `app.js`.” “The `list[i]` box is wrong. When `i` is 4 the list has no item 4.” “The summary box is wrong. The throw happens before `render` writes the summary.” “Changing only the summary line leaves the loop as it is.”
- **Accepts:** `4`; `undefined`; `loading...`; `3 of 4 online`; `3 of 4`. Changing the summary line and leaving `i <= list.length` fails.

`devtools-checks.py` ran the inclusive loop and the exclusive loop on the four devices. The inclusive loop raised. The exclusive loop returned 3. On this Mac, evaluating the exclusive loop in Chromium set the summary to `3 of 4 online`.

### Lab 5 — `lab-devtools-cache`

First load and revalidation.

- **Evidence the reader sees:** two request rows for `app.js`: status, content type and size.
- **Question.** The two rows are evidence. Ask what the second response means, and whether the file failed to download. These are choices. `304` alone is not a choice.
- **Choices, what the second response means.** Correct: a revalidation. The browser can use the copy it already has, and a 304 sends no body. Wrong: the file failed, because the second size is 0. Message: “A 304 is not a failed download. Read the second row.” Wrong: the server sent the whole file again. Message: “The second row has no body. The browser already had the file.”
- **Choices, did the file fail.** Correct: no. Wrong: yes, because the status is not 200. Message: “Read the second row, then say what it means for the download.” Wrong: yes, because the Console is empty. Message: “An empty Console does not mean the download failed.”

Captured on this Mac with `python3.12 -m http.server` serving the chapter’s `app.js`:

```
200 text/javascript 675
304 0
```

### Lab 6 — `lab-devtools-har`

What the HAR leaves out.

- **Evidence the reader sees:** a sanitised export note, and a list of header names that stayed in the file.
- **Question.** Ask what a reader must still do before sharing the export, and why leaving those headers out is not enough. These are choices. The three header names alone are not a choice.
- **Choices, what to do next.** Correct: do not publish the HAR until the URLs and bodies have been checked. Wrong: publish it, because Cookie, Set-Cookie and Authorization are already gone. Message: “A sanitised HAR is still not safe to publish.” Wrong: copy the three header names and stop. Message: “Copying the three header names does not say whether the file is safe to share.”
- **Choices, why the header list is not enough.** Correct: the export can still hold URLs, bodies and other secrets. Wrong: the sanitised export holds no page data. Message: “Leaving cookies and Authorization out is not a publish check.” Wrong: a HAR is only a status list. Message: “The export can still hold bodies. Look at what the sanitised note leaves in.”

Chrome’s Network reference, fetched on 26 December 2026, says a default sanitised HAR excludes `Cookie`, `Set-Cookie` and `Authorization`. A Playwright HAR of the debug page on this Mac is not a Chrome DevTools export. Headed Chrome HAR export: **NOT RUN**.

### Lab 7 — `lab-devtools-cookie`

The cookie the script cannot read.

- **Evidence the reader sees:** `document.cookie`, and the cookie list in Application or Storage.
- **Answer:** `document.cookie` shows the readable cookie and does not show the `HttpOnly` cookie. The cookie list shows both.
- **Wrong-answer messages:** “The `document.cookie` box is wrong. That string shows only cookies scripts can read.” “The cookie-list box is wrong. Application or Storage lists the `HttpOnly` cookie as well.” “A cookie missing from `document.cookie` can still be stored.”
- **Accepts:** the readable cookie name and value used on the lab page; `HttpOnly`; `not shown`; `both`. Concluding that a cookie missing from `document.cookie` was not stored fails.

The current chapter already teaches this rule. This lab is the investigation. A live `HttpOnly` set from the practice server was **NOT RUN** as a new capture for this plan. The lab uses the teaching rule already in the chapter.

### Lab 8 — `lab-devtools-stores`

Three stores, two browsers.

- **Evidence the reader sees:** the page line, the database value, the cache body, and the service-worker scope. Chrome’s panel is Application. Safari’s tab is Storage.
- **Question.** The page line is evidence. Ask where `pi` is stored, and what to do with the service worker after the check. These are choices. The page line alone is not a choice. Safari storage stays NOT RUN until Gotti sends it.
- **Choices, where `pi` is stored.** Correct: IndexedDB, not Local Storage. Wrong: Local Storage, because the page line mentions storage. Message: “Open IndexedDB, not Local Storage.” Wrong: only in the cache named on the page line. Message: “The cache holds `cached-app`. `pi` is the database value.”
- **Choices, what to do next.** Correct: unregister the worker, because a leftover worker can serve an old file. Wrong: leave the worker, because the check is finished. Message: “Remove the test service worker after the check.” Wrong: clear Local Storage and leave the worker. Message: “The leftover worker is the thing that can serve an old file.”

Captured on this Mac, page served at `http://127.0.0.1:8790/`: Chromium 153 and Chrome 159 both printed `indexedDB pi | cache cached-app`. Both registered scope `http://127.0.0.1:8790/`. IndexedDB held `pi` under `router`. Cache `lab-cache` held `cached-app`. Safari storage: **NOT RUN**. After the check, the lab says to unregister the worker. A worker on `127.0.0.1` can keep serving an old file.

### Lab 9 — `lab-devtools-longtask`

Find the long task.

- **Evidence the reader sees:** the supplied page, which blocks for about 80 ms; the observer line; a recording bar, or the statement that this browser did not report a long task.
- **Answer:** a task longer than 50 ms is a long task. Chrome’s Performance reference says long tasks are highlighted, and the part over 50 milliseconds is shaded. On this Mac, Chromium 153 and Chrome 159 both printed `long tasks ms: 80`. The Safari 26.6.2 recording in the brief is `no long task reported`. That Safari line is not proof that Safari has no long tasks.
- **Wrong-answer messages:** “The duration box is wrong. The observer card shows 80.” “The 50 ms box is wrong. 80 is over 50.” “The Safari box is wrong. Use the labelled Safari recording, and do not treat a missing observer report as a short loop.”
- **Accepts:** `80`; `80 ms`; `long tasks ms: 80`; `over 50`; `no long task reported`. Treating 80 ms as under the 50 ms line fails.

The lab needs Chrome for the Performance mark. Safari is the comparison. Safari’s long-task page: **NOT RUN** on this planning pass.

## Practice

| ID | Kind | Decision |
| --- | --- | --- |
| `devtools-ex-scrape-the-client-table-to-json` | JavaScript | Stays |
| `devtools-ex-debugging-hunt-four-bugs-one-page` | JavaScript | Stays |
| `devtools-ex-read-the-network-pane` | Thinking | Stays |
| `devtools-ex-copy-as-curl-against-your-own-server` | Terminal | Stays |
| `devtools-ex-break-it-then-make-it-survive-retry-api-flaky` | JavaScript | Stays |
| `devtools-ch-devtools-checkpoint` | Checkpoint | Changes: six current questions stay, two added |
| `devtools-project` | Project | New |

On 26 December 2026, `CODEX_PORT=8776 python3.12 test/blocks.py devtools` ran against this checkout’s `dist/`. The three JavaScript solutions passed. The three starters failed. Five runnables ran. Problems: 0. That run started the book’s practice server. The brief had left it unstarted.

### Checkpoint

Keep the six current questions:

1. `$0` is the element selected in Elements.
2. Waiting for server response mostly measures the server’s own processing.
3. A conditional breakpoint stops only on the offline devices.
4. Page JavaScript cannot read an `HttpOnly` cookie.
5. A Styles edit disappears on reload because the edit lived in memory.
6. `debugger` pauses when DevTools is open.

Add:

7. Where does Safari show IndexedDB? The Storage tab.
8. How should a page check for a feature before it uses that feature? Check that the feature exists, for example with `typeof window.showOpenFilePicker === 'function'`, and use another path when it does not. Do not assume one browser name.

The brief listed five current checkpoint questions. The current checkpoint has six. The sixth, `debugger`, stays.

## Project

**Question.** Why does this page work in Chrome but break in Safari?

**ID.** `devtools-project`.  
**Time.** 90 minutes, stated on the project.  
**Needs.** This chapter. Chrome and Safari. The page is served on `127.0.0.1`.

### Files to ship

- `picker.html`: calls `window.showOpenFilePicker`. Works in the Chromium captured here. Firefox on 26 December 2026 printed `showOpenFilePicker type: undefined` and threw. Safari stays NOT RUN until Gotti sends the result.
- `picker-fixed.html`: checks `typeof window.showOpenFilePicker !== 'function'` and uses a normal file input.
- Labelled recordings: Chrome or Chromium line, and Safari line, each with the version that produced it.
- Temporal page `safari-only.html`, labelled as the example of a bug an update fixes. It is not the project bug.
- SHA-256 of each shipped file, recorded on the day of writing. The hashes in this plan are of the capture copies, not of the finished project files.

Capture copies used on 26 December 2026, not yet the shipped project:

- debug `index.html`: `df4617a4f3fdc1c100e71c4a9944d2a7bae89b6f3e4f1aa897b91ef92033c985`
- debug `app.js`: `c29ee54c24880fd8398787087b3cadaddfeda8f14d390fafc6bdf7f6e2d44cf9`

On this Mac, Chromium 153 and Chrome 159 both printed `showOpenFilePicker type: function`. The fixed page printed `picker available`. Safari: **NOT RUN**.

Firefox was checked on 26 December 2026 with Playwright Firefox. On `picker.html`, Firefox printed `showOpenFilePicker type: undefined` and threw `window.showOpenFilePicker is not a function`. The fixed page printed `missing: using file input` and showed the file input. MDN, fetched the same day, says `showOpenFilePicker` is not Baseline. caniuse, fetched the same day, marks Firefox and Safari as not supporting the File System Access API, and marks Chrome as supporting it. Safari itself stays NOT RUN until Gotti sends the result. The project question is therefore “Why does this page work in Chrome but break in Safari?”, not “only in Safari”.

The Temporal page on this Mac printed `today 2026-12-26` in both Chromium 153 and Chrome 159. The brief recorded Chrome 159 as `today 2026-12-25` on 25 December 2026. The date in that line is the day of the run. caniuse, fetched on 26 December 2026, still says Safari 27.3 supports Temporal and Safari 27.2 does not. This Mac’s Safari is 26.6.2. Do not say current Safari lacks Temporal. Recheck the page on the Safari used for the chapter.

### Loop

1. Write the question.
2. Serve the page on `127.0.0.1`. Record Chrome and Safari before changing anything.
3. Use the Console in both browsers. Name the missing `showOpenFilePicker` function, or the other difference the recheck found.
4. Explain why Chrome succeeded and Safari failed, on those versions. The fix is feature detection and a normal file input. Temporal is not this bug.
5. Report the question, both recordings, the fix, and the hashes.

### Rubric

The report records both browsers. It does not claim a Web Inspector screenshot that was not taken. It rechecks the page instead of copying the research result as if every Safari were 26.6.2.

### Offline route

The project works with no internet.

1. The reader unpacks the shipped files into a folder.
2. In Terminal: `python3 -m http.server 8765 --bind 127.0.0.1`.
3. Open `http://127.0.0.1:8765/picker.html` in Chrome and in Safari.
4. `127.0.0.1` is this Mac. No practice site and no network beyond the loopback is required.
5. If a browser is missing, the labelled recordings in the chapter are the offline stand-in. The report says which browser was not opened.

`file://` is not the route for the live page. `#web-intro` already teaches that a `file://` page has no proper origin, and `fetch()` and module scripts fail there. `showOpenFilePicker` needs a secure context. On this Mac, opening a `file://` page that fetched `http://127.0.0.1:8000/app.js` printed a CORS error from origin `null`, not a mixed-content warning.

Downloads of the project files still work from `file://`. The book page itself opens from `file://`. Each download uses the method in `src/ws-7-pktlab.js`, including the copy fallback. The downloaded bytes keep the exact name and the recorded SHA-256. A browser test repeats the download from `file://`. Large files, if any, are stored compressed only. The project files here are small HTML pages.

MDN, fetched on 26 December 2026, says `showOpenFilePicker` needs a secure context and a user gesture. Checking `typeof window.showOpenFilePicker` does not open the picker, so the capture pages did not need a click.

## Safari and iPhone steps for Gotti

This planning agent cannot finish the Safari or iPhone steps. Safari 26.6.2 is installed on this Mac, and the steps below are still for Gotti, on his own Mac. Every step is **NOT RUN** until Gotti runs it.

Turn the Develop menu on first, if it is missing: Safari > Settings, Advanced, select “Show features for web developers.” Apple’s page, fetched on 26 December 2026, still gives that path.

### S1. Safari Console, debug page — NOT RUN

1. Serve the chapter’s debug folder: `python3 -m http.server 8000 --bind 127.0.0.1` from the folder that holds `index.html` and `app.js`.
2. Open `http://127.0.0.1:8000/` in Safari.
3. Develop > Show JavaScript Console, or Option-Command-C.
4. Write down the full error, the file, the line and the column, and the summary text.
5. Confirming result: `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16`, summary `loading...`.
6. Correcting result: any other wording, line or summary. The chapter then uses what Safari printed.

### S2. Safari CORS page catch and Web Inspector line — NOT RUN

This repeats the brief’s Safari 26.6.2 CORS recording. The brief copied the page catch and did not copy the Web Inspector line.

1. Serve the CORS page on `http://127.0.0.1:8777` and `data.json` on `http://127.0.0.1:8778`, with no `Access-Control-Allow-Origin` header.
2. Confirm with `curl -sI http://127.0.0.1:8778/data.json` that the other server returns 200 and no such header.
3. Open `http://127.0.0.1:8777/` in Safari.
4. Develop > Show JavaScript Console.
5. Write down the page text, the catch message, and the full Console line.
6. Confirming result for the catch: `TypeError: Load failed`.
7. Correcting result: any other catch. The Web Inspector line is written down even if it differs from Chrome. Do not invent that line.

### S3. Safari long-task page — NOT RUN

This repeats the brief’s Safari 26.6.2 long-task recording.

1. Serve the long-task page on `http://127.0.0.1:8767/`.
2. Open that URL in Safari.
3. Develop > Show JavaScript Console.
4. Write down the line the page prints.
5. Optional: Develop > Show Web Inspector, Timelines, record a reload, look for a task over 50 ms. Write down what Timelines shows.
6. Confirming result for the observer page: `no long task reported`.
7. Correcting result: `long tasks ms:` with a number, or a Timelines mark. Lab 9 then uses the new Safari line, labelled with the Safari version.

### S4. Safari Storage — NOT RUN

This repeats the brief’s Safari 26.6.2 storage recording.

1. Serve the store page on `http://127.0.0.1:8790/`. The page needs `sw.js` beside it.
2. Open `http://127.0.0.1:8790/` in Safari.
3. Write down the page line. Confirming result: `indexedDB pi | cache cached-app`.
4. Develop > Show Web Inspector, Storage tab.
5. Open Indexed Databases, `lab`, and write down the value stored under `router`. Confirming result: `pi`.
6. Look for cache storage if this Safari shows it, and write down the body `cached-app` if it is there.
7. Develop menu: look for the service worker for this origin. Write down the scope. Confirming result on the brief’s Safari run used port 8777; this plan’s capture used 8790. The scope follows the port.
8. After the check, remove the worker. A leftover worker can serve an old file.
9. Correcting result: Local Storage showing `pi`, or a missing database. Lab 8 then follows what Storage actually showed.

### S5. Safari file-picker page — NOT RUN

1. Serve the picker folder on `http://127.0.0.1:8765`.
2. Open `http://127.0.0.1:8765/picker.html` in Safari. Develop > Show JavaScript Console.
3. Write down the Console line and the page text.
4. Open `http://127.0.0.1:8765/picker-fixed.html`. Write down the page text and whether a file input is visible.
5. Confirming result for Safari 26.6.2: `TypeError: window.showOpenFilePicker is not a function.` Fixed page: `missing: using file input`, file input shown.
6. Correcting result: Safari exposes the function. The project bug has gone. Recheck, and do not keep the old Safari line as if it were current.

### S6. Safari Temporal page — NOT RUN

1. Serve `safari-only.html` on `http://127.0.0.1:8766`.
2. Open `http://127.0.0.1:8766/safari-only.html` in Safari. Develop > Show JavaScript Console.
3. Write down the status text, the error, the line and the column, and the Safari version from Safari > About Safari.
4. Confirming result for Safari 26.6.2: `ReferenceError: Can't find variable: Temporal` at line 11, column 21.
5. Correcting result: a date line such as `today 2026-12-26`. Then this Safari has Temporal, and the page is no longer a Safari-only bug.

### S7. Safari mixed content — NOT RUN

A script from `http://127.0.0.1` on an HTTPS page is the loopback case. In Chrome 159 on 26 December 2026 that script loaded, the page text was `loaded http script`, and the Console printed no mixed-content line. That is allowed browser behaviour, not a failed test.

The blocked case uses a host name that is not loopback. Chrome 159, with `--host-resolver-rules="MAP example.test 127.0.0.1"`, opened `https://example.test:8444/host.html`, which requested `http://example.test:8002/mixed-probe.js`. The page text was `http script did not run`. The Console printed: `Mixed Content: The page at 'https://example.test:8444/host.html' was loaded over HTTPS, but requested an insecure script 'http://example.test:8002/mixed-probe.js'. This request has been blocked; the content must be served over HTTPS.`

Safari on this planning Mac is not the book result. Every Safari result stays NOT RUN until Gotti sends it. The kit does not change system settings. If `localtest.me` does not open, the blocked Safari case stays NOT RUN.

1. Serve the kit. Open `https://127.0.0.1:8743/` in Safari. Continue only for this local certificate.
2. Write the page text and every Console warning. If the Console prints no warning, write that.
3. If `localtest.me` resolves, open `https://localtest.me:8743/host.html` and write the page text and every Console warning. If the name does not open, write NOT RUN.
4. Also open `http://127.0.0.1:8777/` and write what that HTTP page prints.

### S8. Safari Responsive Design Mode — NOT RUN

1. Open any local page in Safari.
2. Develop > Enter Responsive Design Mode, or Control-Command-R.
3. Write down the viewport size shown, and whether the menu offers Open with Simulator.
4. Confirming result: the mode opens, and Apple’s page still describes presets as an approximation.

### S9. iPhone inspection — NOT RUN

This step needs an iPhone, a cable, a Mac, and Safari’s Develop menu. This planning agent has no iPhone attached.

1. On the iPhone: Settings > Apps > Safari > Advanced. Enable Web Inspector.
2. Connect the iPhone to the Mac with a cable. Trust the Mac if the phone asks.
3. On the Mac, in Safari: Develop. The iPhone should appear in that menu.
4. The iPhone cannot open the Mac’s `127.0.0.1`. On the Mac, find the Wi-Fi address (`ipconfig getifaddr en0`, or System Settings > Wi-Fi > Details). Serve the debug page on every interface: `python3 -m http.server 8000 --bind 0.0.0.0`. On the iPhone, open Safari to `http://MAC-WIFI-ADDRESS:8000/`. If the phone cannot reach the Mac, use a page already on the phone. Write down which URL the phone opened.
5. On the Mac: Develop > [iPhone name] > the page. Web Inspector opens for that tab.
6. Write down the Console error if the debug page is the one inspected.
7. Optional, after the cable has worked: Develop > [iPhone name] > Connect via Network. Then unplug and inspect again.
8. Confirming result: the iPhone is listed under Develop, and Web Inspector shows the phone’s page.
9. Correcting result: the phone does not appear. Write down whether Web Inspector was on, whether the cable was connected, and whether Trust was accepted.

Service workers on the phone, if a store page is used: Develop > [iPhone name] > Service Workers. Apple’s page says they are inspectable separately, and only while they are running.

## Claims checked, with sources and corrections

Access date for pages fetched for this plan: **26 December 2026** (America/New_York). Brief access date: 25 December 2026.

| Claim | Result | Source |
| --- | --- | --- |
| Chapter ID stays `devtools`. Place stays after `#js-async` and before `#dom`. | Confirmed. | `data/base/devtools.json`; `data/placements.json`; `dist/toc.json` |
| Current time 115 minutes | Confirmed as the stated time. Formula 115.882. | `data/base/devtools.json`; `tools/restructure.py` |
| `needs` are `js-deeper`, `css`, `http` | Confirmed. | `data/base/devtools.json` |
| `data/base/` has no `cookies.json`. Cookies live in `chapters/ch_9_cookies.py`. | Confirmed. | checkout listing |
| Curriculum number 069 | **Correction.** Current number is 71. | `dist/toc.json`; wiki map |
| Five current checkpoint questions | **Correction.** The checkpoint has six questions. The sixth is `debugger`. | `data/base/devtools.json` |
| Lab 1 was a four-question quiz and Lab 2 repeated the scrape | **Correction for the current text.** Those labs are not in `data/base/devtools.json`. `netwaterfall` is the only lab widget. The scrape is already an exercise. | `data/base/devtools.json` |
| Chrome panels: Elements, Console, Sources, Network, Performance, Application, Security | Confirmed. The overview also names Device Mode, Recorder and Memory. | https://developer.chrome.com/docs/devtools/overview |
| Application inspects IndexedDB and Cache storage | Confirmed. Page last updated 16 November 2026. | https://developer.chrome.com/docs/devtools/application |
| Safari tabs: Elements, Console, Sources, Network, Timelines, Storage, Graphics, Layers, Audit | Confirmed. Apple’s Audit sentence currently says “Preform audits”. | https://developer.apple.com/documentation/safari-developer-tools/web-inspector |
| Animations opens from More tools > Animations | Confirmed, with the current menu name Customize and control DevTools > More tools > Animations. The panel is a drawer tab. | https://developer.chrome.com/docs/devtools/css/animations |
| Layers opens from More tools > Layers panel and shows a 3D diagram | Confirmed. | https://developer.chrome.com/docs/devtools/layers |
| Lighthouse reports Performance, Accessibility, Best Practices and SEO | Confirmed. Page last updated 15 October 2025. | https://developer.chrome.com/docs/devtools/lighthouse |
| Device mode is a first-order approximation and does not run the code on a mobile device | Confirmed. | https://developer.chrome.com/docs/devtools/device-mode |
| Safari Responsive Design Mode: Develop > Enter Responsive Design Mode, Control-Command-R; presets are an approximation | Confirmed. | https://developer.apple.com/documentation/safari-developer-tools/responsive-design-mode |
| If Develop is missing: Safari > Settings, Advanced, “Show features for web developers.” | Confirmed. | https://support.apple.com/guide/safari/use-the-developer-tools-in-the-develop-menu-sfri20948/mac |
| Failed CORS can show `CORS error` in the Status column | Confirmed on the Network reference. Headed Status column: **NOT RUN**. CDP reported `MissingAllowOriginHeader`. | https://developer.chrome.com/docs/devtools/network/reference |
| Sanitised HAR leaves out `Cookie`, `Set-Cookie` and `Authorization` | Confirmed on the Network reference. Headed export: **NOT RUN**. | same page |
| Long tasks: part over 50 milliseconds shaded | Confirmed. | https://developer.chrome.com/docs/devtools/performance/reference |
| CORS: `fetch()` reads another origin only with the right headers | Confirmed. | https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS |
| Missing `Access-Control-Allow-Origin` | Confirmed. | https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS/Errors/CORSMissingAllowOrigin |
| Mixed content: HTTPS page fetching HTTP; some media upgraded; scripts and `fetch()` blocked; console warnings; `127.0.0.1` treated as a secure origin | Confirmed on MDN. | https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Mixed_content |
| Mixed-content console line not reproduced | **Correction.** A script tag from `http://127.0.0.1` on an HTTPS page is allowed. On 26 December 2026, Chrome 159 loaded `http://127.0.0.1:8002/mixed-probe.js` from `https://127.0.0.1:8444/loopback.html`, the page text was `loaded http script`, and the Console printed no mixed-content line. The earlier `fetch()` capture printed a mixed-content line and a CORS line. That fetch is not the script-tag case. The blocked case needs a host name that is not loopback. Chrome 159 with `--host-resolver-rules="MAP example.test 127.0.0.1"` blocked `http://example.test:8002/mixed-probe.js` and printed `requested an insecure script` and `This request has been blocked`. Safari’s wording stays NOT RUN until Gotti sends it. An HTTP page on `127.0.0.1:8777` fetching `8778` printed the CORS line and no mixed-content line. | this plan’s run |
| A `file://` page loading `http:` is mixed content | **Correction for the case run here.** Chromium printed CORS from origin `null`, and no mixed-content line. | this plan’s run |
| IndexedDB follows the same-origin policy | Confirmed. | https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API |
| iPhone: Settings > Apps > Safari > Advanced > Web Inspector; cable; Develop menu; trust; Connect via Network after a cable connection | Confirmed on Apple’s page. No iPhone was connected. | https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios |
| Service workers inspectable separately, only while running | Confirmed. | same page |
| Temporal in Chrome 144 and Safari 27.3 | Confirmed on caniuse on 26 December 2026. caniuse also marks Temporal Baseline 2026. Safari iOS 27.3 is still marked not supported. | https://caniuse.com/temporal |
| `showOpenFilePicker` is not Baseline; secure context; user gesture | Confirmed. | https://developer.mozilla.org/en-US/docs/Web/API/Window/showOpenFilePicker |
| Debug page Chrome message, line 12, summary `loading...` | Rechecked in Chromium 153 and Chrome 159. Matched. | this plan’s run |
| Debug page Safari message | **NOT RUN** here. Brief recording stands until Gotti runs S1. | brief |
| `curl` `200 text/javascript 675`; revalidation `304` size `0` | Rechecked. Matched. | this plan’s run |
| CORS Chrome console line and `TypeError: Failed to fetch` | Rechecked in Chromium 153 and Chrome 159. Matched, including the brief’s ports 8777 and 8778. | this plan’s run |
| Safari CORS catch `TypeError: Load failed` | **NOT RUN** here. | brief |
| Storage line `indexedDB pi \| cache cached-app` | Rechecked in Chromium 153 and Chrome 159 on port 8790. Matched. | this plan’s run |
| File picker Chrome `showOpenFilePicker type: function`; fixed page `picker available` | Rechecked. Matched. | this plan’s run |
| Temporal Chrome `today 2026-12-25` | **Correction of the date.** On 26 December 2026 Chromium and Chrome printed `today 2026-12-26`. | this plan’s run |
| Long task Chrome `long tasks ms: 80` | Rechecked. Matched. | this plan’s run |
| Safari 27.3 | **NOT RUN.** Not the Safari on this Mac. | caniuse; `Safari.app` version 26.6.2 |
| Practice-server scrape and retry values | Rechecked by `test/blocks.py devtools`. Solutions passed. | this plan’s run |
| `devtools-checks.py` | `all checks passed` | this plan’s run |
| iTERMiNAL DevTools panel | No such panel on the fact sheet. Do not claim one. | `docs/itp-facts.md` |

### Most important corrections

1. Curriculum number is 71, not 069.
2. The current checkpoint has six questions, not five.
3. The current chapter has no quiz Lab 1 and no scrape Lab 2. The scrape is already an exercise. `netwaterfall` already counts as a lab.
4. The brief’s 180-minute mix does not fit the current 169 code lines plus nine new labs plus four new thinking exercises. This plan lands at 173.323 with nine new labs and no new exercise IDs.
5. Mixed content was reproduced on HTTPS. The brief’s HTTP pages were the wrong case for that warning.
6. The Temporal success line carries the date of the run.
7. A `file://` fetch of an `http:` URL printed CORS from origin `null` in this run, not a mixed-content warning.

## Real output to capture, and how

**Already captured on 26 December 2026, planning Mac**

- `python3.12 docs/expand/research/devtools-checks.py` → `all checks passed`
- Playwright Chromium 153.0.8010.12 and Google Chrome 159.0.8154.113, headless, against local pages on `127.0.0.1`
- Debug page, CORS, file picker, Temporal, long task, stores, as quoted above
- `curl` of `app.js`: `200 text/javascript 675` and `304 0`
- Mixed content on a local HTTPS page, Chromium and Chrome
- `file://` fetch of `http://127.0.0.1:8000/app.js`
- `test/blocks.py devtools` on `dist/` served at port 8776

**Still to capture on the day of writing**

- Headed Chrome DevTools: Console text, Network Status column `CORS error`, sanitised HAR export, Application panel showing IndexedDB, cache storage and the worker, Performance mark of the 80 ms task
- The same pages in Safari, steps S1 to S8
- iPhone inspection, step S9
- SHA-256 of the finished project files
- `file://` download of each project file, name and hash
- Recheck of Temporal and `showOpenFilePicker` on the Safari used for the chapter

**NOT RUN**

- Every Safari step S1 to S8
- Every iPhone step S9
- Headed Chrome DevTools UI, including HAR export and the Network Status column
- Safari 27.3
- A live `HttpOnly` cookie set for Lab 7
- Mixed content in Safari
- iPhone Web Inspector screenshot

Do not paste a **NOT RUN** line into the chapter as if it had been captured. Safari recordings already in the brief may be quoted only when labelled with Safari 26.6.2 and the date 25 December 2026, and only until Gotti’s recheck replaces them.

## Step 3 rules, applied here

1. Labs show the evidence and hide only the answer. Text outside a lab is always visible.
2. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names.
3. Accept reasonable answers: letter case, common names and paths. A wrong answer says which box is wrong and where to look.
4. Every download works from `file://` and keeps its exact name and hash. Store large files compressed only.
5. Never invent output. Run it, or mark it NOT RUN.
6. No filler. Sources and “read on” dates stand in one place at the end.
7. This is an expansion, not a new chapter. The same commit that changes the chapter updates the ledger, study times after the text exists, closing links and glossary homes. `BLUEPRINT.md` already places `devtools` between `js-async` and `dom`. The chapter count does not change.
8. Tests must not depend on random values. `/api/flaky` stays the deterministic first-fail, second-success route.
9. Run every step of the classic-site job locally before pushing.
10. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value.

## Pictures

Original drawings only: the side-by-side panel table; the CORS request that the other server answered; the Safari error beside the Chrome date. Do not copy Chrome or Safari screenshots. The existing `art` picture stays unless the lead changes the caption.

## Links

`#js-deeper`, `#css`, `#http`, `#js-async`, `#dom`, `#cookies`, `#web-intro`, `#web-intro/tools`, `#web-intro/origins`, `#py-errors`. At most two sentences and a link where another chapter already owns the idea.

## Files the build would touch

The chapter builder writes the expanded `data/base/devtools.json`, or the `chapters/` file if the lead has moved the chapter, the lab widget in its own `src/ws-devtools.js` or the name the lead assigns, `test/devtools.py`, and the project files. The lead rebuilds `dist/`, runs `tools/study_times.py --write` after the text exists, and updates the generated tables. `src/engine.js` and `src/style.css` stay with the lead. New interface features go in their own `src/` files.

`data/placements.json` already places `devtools`. The lead changes that file only if the opening picture or an added block must move.

## Who builds each piece, and the test

The chapter builder writes the chapter, the lab widget, the page test and the project files. The lead rebuilds `dist/` and updates the generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| Nine new labs | Chapter builder | `test/devtools.py`, against the evidence, answers and wrong-answer messages in this plan |
| `netwaterfall` | Already in the book | `test/labs.py` |
| Five kept exercises | Already in the book | `python3.12 test/blocks.py devtools` |
| `devtools-ch-devtools-checkpoint` | Chapter builder | Independent reviewer, eight answers |
| `devtools-project` | Chapter builder | Independent reviewer, against the shipped files, the rubric and the offline route |
| Project downloads | Chapter builder | A browser test downloads each file and checks the SHA-256, including from `file://` |
| Safari and iPhone recordings | Gotti, steps S1 to S9 | The written notes from those steps. Until then, NOT RUN |

`python3.12 docs/expand/research/devtools-checks.py` proves the brief’s rules. It does not test a finished lab.

## Sources and dates

Fetched for this plan on 26 December 2026, America/New_York:

- https://developer.chrome.com/docs/devtools/overview
- https://developer.chrome.com/docs/devtools/application — last updated 16 November 2026
- https://developer.chrome.com/docs/devtools/css/animations — last updated 16 April 2024
- https://developer.chrome.com/docs/devtools/layers — last updated 25 September 2024
- https://developer.chrome.com/docs/devtools/lighthouse — last updated 15 October 2025
- https://developer.chrome.com/docs/devtools/device-mode — last updated 20 February 2024
- https://developer.chrome.com/docs/devtools/network/reference
- https://developer.chrome.com/docs/devtools/performance/reference
- https://developer.apple.com/documentation/safari-developer-tools/web-inspector
- https://developer.apple.com/documentation/safari-developer-tools/responsive-design-mode
- https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios
- https://support.apple.com/guide/safari/use-the-developer-tools-in-the-develop-menu-sfri20948/mac
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS/Errors/CORSMissingAllowOrigin
- https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Mixed_content
- https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API
- https://developer.mozilla.org/en-US/docs/Web/API/Window/showOpenFilePicker
- https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Temporal
- https://caniuse.com/temporal

Read on 26 December 2026: `CLAUDE.md`, `docs/expand/PLAN.md`, `docs/expand/research/devtools.md`, `docs/expand/research/devtools-checks.py`, `docs/expand/plans/hw-embedded.md`, `data/base/devtools.json`, `tools/restructure.py` (`minutes`), `data/placements.json`, `dist/toc.json`, `src/sbsrc.js`, `docs/itp-facts.md`, `docs/restructure/STYLE.md`.

Brief browser runs: 25 December 2026. This plan’s Chromium, Chrome, `curl` and `blocks.py` runs: 26 December 2026. Safari 26.6.2 and iPhone: **NOT RUN**.
