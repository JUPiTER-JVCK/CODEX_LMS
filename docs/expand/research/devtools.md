# Research brief: Browser DevTools, expanded

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Browser runs marked **TESTED** were run on the research machine on 25 December 2026. The practice server behind the book’s own exercises was not started. Values taken from that chapter’s checks are named as the chapter’s values.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is an **expansion** of the existing chapter `#devtools`, not a second DevTools chapter. Chapter ID stays `devtools`. The source read for this brief is `data/base/devtools.json`.

The reader’s machine is a Mac. The expanded chapter uses Chrome and Safari, and shows the two side by side. The project serves a page on `127.0.0.1`.

---

## 1. Goals, prerequisites and position in the book

### Position

The current chapter is **Browser DevTools**, `#devtools`, curriculum number 069. It sits after `#js-async` and before `#dom`. The expansion stays in that place.

The `needs` list is `js-deeper`, `css` and `http`. Keep those needs.

`#dom` is the next chapter. `#cookies` follows `#dom`. Its source is `chapters/ch_9_cookies.py`. `data/base/` has no `cookies.json`. The expansion keeps cookie inspection and does not reteach tracking.

### After the expanded chapter the reader can

Keep the six current goals, and add these:

- Name the Chrome panel and the Safari tab that answer the same question, including Safari’s Timelines tab where Chrome has Performance, and Safari’s Storage tab where Chrome has Application.
- Say why the summary stays at `loading...` when `app.js` throws, and read the Chrome message and the Safari message for that bug.
- Tell a `200` with a body from a `304` with no body.
- Read a CORS failure in both browsers, and say that the other origin answered and the browser still hid the body.
- Say what mixed content is, and that a page on `http://127.0.0.1` is not the HTTPS case.
- Find IndexedDB, cache storage and a service worker in Chrome’s Application panel and in Safari’s Storage tab.
- Inspect a page on an iPhone from a Mac, using Apple’s current steps, when a phone is available.
- Say why the research page broke only in Safari 26.6.2, and recheck that page on the Safari in front of them.

### Before this chapter

`#js-deeper`, `#css`, `#http`.

### Time and level

Current chapter time in `data/base/devtools.json`: **115 minutes**. The current chapter has no project. Expanded plan: **178 minutes**, inside the 160–180 band. New project: **90 minutes**, outside that total. Level stays core.

### What this chapter is not

Not a second JavaScript course. Not a cookie-tracking chapter. Not an attack lab. A HAR file and a copied `curl` command are treated as secrets. The chapter does not teach how to disable the browser’s cross-origin check.

---

## 2. What stays, what changes, and what is new

### Stays

These are already in `data/base/devtools.json`.

- One inspector per tab. Chrome DevTools is switched on. Safari needs **Show features for web developers**. Apple’s page, accessed 25 December 2026, says: if the Develop menu is missing, choose Safari > Settings, click Advanced, then select “Show features for web developers.” https://support.apple.com/guide/safari/use-the-developer-tools-in-the-develop-menu-sfri20948/mac
- The Console as a REPL, the Console utilities, and the router drill. The scrape stays an exercise. It is no longer Lab 2.
- Live edits that disappear on reload.
- Elements, Styles, the box model and device mode.
- Network records only while it is open. Preserve log. Disable cache. Copy as cURL. Save all as HAR.
- The debug page, breakpoints, stepping, Scope and the call stack.
- Source maps, and the note that publishing a map publishes the source.
- `localStorage`, `sessionStorage` and cookies. `HttpOnly` hides a cookie from `document.cookie`.
- The long-task rule: a task longer than 50 ms.
- The five current exercises and the five current checkpoint questions. The scrape check values stay: four clients; the second client is `pi` at `192.168.1.50`; the fourth link is `wired`; the third MAC is `3c:2a:f4:12:34:70`. The retry values stay: the first status is `503`, the second is `200`, and the successful body is `{"ok":true,"attempt":2}`.

### Changes

- Chapter time stays inside the band. The plan is 176.
- The chapter gains a project of 90 minutes. The question becomes **Why does this page break only in Safari?**
- Lab 1 was a four-question quiz, and Lab 2 repeated the scrape exercise. Both are replaced with investigations.
- Every panel is shown with the Chrome name and the Safari name.
- Checkpoint questions: the five current questions stay. Three questions are added, so the expansion has eight.

### New

- A side-by-side panel table, including Timelines, Storage, Graphics, Layers and Audit.
- Inspecting an iPhone from a Mac, from Apple’s current page. No iPhone was connected for this brief.
- CORS and mixed-content errors.
- IndexedDB, cache storage and service workers.
- Eight labs. The replaced Lab 1 compares the two browsers’ names. The replaced Lab 2 investigates the CORS failure.
- A 90-minute project that builds a page which breaks only in Safari and records both browsers.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 10,400 words | 10,400 / 200 = **52** |
| Code | 60 lines | 60 / 6 = **10** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| JavaScript exercises | 3 | 3 × 12 = **36** |
| Terminal or thinking | 6 | 6 × 5 = **30** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **178** |

**52 + 10 + 2 + 40 + 36 + 30 + 8 = 178 minutes.**

The three JavaScript exercises are the kept scrape, the kept four-bug hunt and the kept retry. The six terminal or thinking exercises are the kept Network reading, the kept copy-as-cURL task, and the four new thinking tasks in section 6.

### Section budgets (must sum to 178)

| Section | Words | Code lines | Runnables | Labs | JS | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening, and the two inspectors | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Panels side by side, including Timelines and Storage | 1,400 | 0 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Console, the debug page, and the Safari-only page | 1,400 | 18 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Network, the cache, CORS and mixed content | 1,500 | 12 | 1 | 2 | 0 | 0 | 0 | 20.000 |
| Sources and breakpoints, kept | 900 | 12 | 1 | 0 | 0 | 0 | 0 | 7.000 |
| Storage: cookies, IndexedDB, cache storage, service workers | 1,400 | 12 | 1 | 2 | 0 | 0 | 0 | 19.500 |
| Inspect an iPhone from a Mac | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Performance, and Safari’s Timelines tab | 600 | 6 | 0 | 1 | 0 | 0 | 0 | 9.000 |
| Common mistakes, See it for real, terms | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| Practice | 800 | 0 | 0 | 0 | 3 | 6 | 8 | 78.000 |
| **Sum** | **10,400** | **60** | **4** | **8** | **3** | **6** | **8** | **178** |

Word check: 1200+1400+1400+1500+900+1400+700+600+500+800 = 10,400. Line check: 18+12+12+12+6 = 60.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real keeps the reader’s own browsers. The project serves the page locally.

---

## 4. Research notes per section, with sources

### Panels side by side

Chrome’s DevTools overview names the Elements, Console, Sources, Network, Performance and Application panels. The Security panel is the Chrome panel that debugs mixed content and certificate problems. https://developer.chrome.com/docs/devtools/overview, accessed 25 December 2026. The Application panel inspects the manifest, service workers, storage and cache data. It lists IndexedDB and Cache storage. https://developer.chrome.com/docs/devtools/application, accessed 25 December 2026. That page was updated on 16 November 2026.

Apple’s Web Inspector page names these tabs: Elements, Console, Sources, Network, Timelines, Storage, Graphics, Layers and Audit. Timelines plots network requests, layout and rendering, JavaScript events, memory and CPU. Storage holds cookies, databases, indexed databases, local storage and session storage. https://developer.apple.com/documentation/safari-developer-tools/web-inspector, accessed 25 December 2026.

| Question | Chrome | Safari |
| --- | --- | --- |
| The live DOM and CSS | Elements | Elements |
| Messages, and running JavaScript | Console | Console |
| Files and breakpoints | Sources | Sources |
| Requests | Network | Network |
| Load and runtime activity | Performance | Timelines |
| Cookies, IndexedDB, cache storage, service workers | Application | Storage |
| Animations | not given a top-level name on the overview page fetched here | Graphics |
| Compositing layers | not given a top-level name on the overview page fetched here | Layers |
| A page audit | Lighthouse is a separate Chrome tool; this brief did not re-fetch its panel name | Audit |

The chapter shows this table. It does not pretend the two products use the same names.

### The debug page

**TESTED** earlier for this brief. Chrome reported `TypeError: Cannot read properties of undefined (reading 'online')` in `countOnline` at `app.js` line 12. Safari 26.6.2 reported `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16`. The summary stayed `loading...`. The loop with `i < list.length` printed `3 of 4`.

### Network and the cache

**TESTED** earlier. `curl` of `app.js` printed `200 text/javascript 675`. Revalidation printed status `304` and size `0`.

Chrome’s Network reference says a failed CORS request can show `CORS error` in the Status column. https://developer.chrome.com/docs/devtools/network/reference, accessed 25 December 2026.

### CORS

MDN: browsers restrict cross-origin HTTP requests initiated from scripts. `fetch()` can read a response from another origin only when that response includes the right CORS headers. https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS, accessed 25 December 2026. If `Access-Control-Allow-Origin` is missing, MDN’s error page says the response is missing that header. https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS/Errors/CORSMissingAllowOrigin, accessed 25 December 2026.

**TESTED.** A page on `http://127.0.0.1:8777` called `fetch("http://127.0.0.1:8778/data.json")`. The other server returned status 200 and `{"ok":true}`, and sent no `Access-Control-Allow-Origin` header. Chrome 159’s console said: `Access to fetch at 'http://127.0.0.1:8778/data.json' from origin 'http://127.0.0.1:8777' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.` The page’s `catch` received `TypeError: Failed to fetch`. Safari 26.6.2’s page `catch` received `TypeError: Load failed`. Safari’s console line was not copied from Web Inspector. The different port is a different origin.

### Mixed content

MDN: mixed content is a securely loaded page that fetches a resource over HTTP. Browsers upgrade some image, audio and video requests from HTTP to HTTPS, and block other insecure requests, including scripts and `fetch()`. The developer console shows warnings when mixed content is upgraded or blocked. Local addresses such as `http://127.0.0.1/` are treated as secure origins, and a local file that loads an insecure `http:` resource is still mixed content. https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Mixed_content, accessed 25 December 2026.

The mixed-content warning was **not reproduced** on this machine. The test pages were served over HTTP on `127.0.0.1`. The chapter teaches the MDN rule and does not invent a console line.

### IndexedDB, cache storage and service workers

MDN: IndexedDB stores structured data in the browser, and it follows the same-origin policy. https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API, accessed 25 December 2026.

Apple’s iPhone inspection page says service workers are inspectable separately from webpages, and only while they are running. https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios, accessed 25 December 2026.

**TESTED** on `http://127.0.0.1`. The page opened database `lab`, stored `pi` under the key `router`, wrote `cached-app` into cache `lab-cache`, and registered `/sw.js`. Chrome 159 and Safari 26.6.2 both finished with `indexedDB pi | cache cached-app`. Chrome’s service-worker scope was `http://127.0.0.1:8790/`. Safari’s service-worker scope was `http://127.0.0.1:8777/`. The ports differ because the two runs used the server that was free at the time. The stored values matched.

### Inspect an iPhone from a Mac

Apple’s page, accessed 25 December 2026, says web content on iOS and iPadOS is inspectable when the device is connected to a Mac. The steps on that page are:

1. Open the Settings app.
2. Go to Apps > Safari.
3. Scroll down to Advanced.
4. Enable the Web Inspector toggle.

Then connect the device to the Mac with a cable. The device appears in Safari’s Develop menu. The phone may ask the reader to trust the Mac. After a cable connection, Connect via Network can allow inspection on the same network. https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios

No iPhone was connected for this brief. The chapter quotes these steps and does not invent a screenshot.

### The Safari-only page

The research page calls `Temporal.Now.plainDateISO()`. Compatibility tables fetched on 25 December 2026 say Temporal shipped in Chrome 144 and in Safari 27.3. https://caniuse.com/temporal and https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Temporal. This Mac has Safari 26.6.2, which is earlier than 27.3.

**TESTED.** Chrome 159 set the status to `today 2026-12-25`. Safari 26.6.2 reported `ReferenceError: Can't find variable: Temporal` at `safari-only.html` line 11, column 21. The page broke only in Safari on this machine. The coding agent must run the same page on the Safari being used for the chapter. If that Safari is 27.3 or later, this Temporal page may no longer break, and the project needs a different page that does break only in that Safari. The brief does not claim that every current Safari lacks Temporal.

### What is simplified

The book’s drawer is not Chrome and not Safari. A lab that needs a breakpoint says so. No iPhone was attached.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

DevTools is a window into the page that is already running. Chrome and Safari are two windows with different labels on the same kinds of question.

### Pictures

Original drawings: the side-by-side panel table; the CORS request that the other server answered; the Safari error beside the Chrome date. Do not copy Chrome or Safari screenshots.

### Accessibility rules for every lab

Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab needs a real browser.

### Lab 1 — The same question in both browsers (investigation)

- **Teaches:** the panel name depends on the browser.
- **Reader controls:** choose a question: a request, stored data, or a performance recording. Name the Chrome panel and the Safari tab.
- **On screen:** the two names.
- **Rules:** a request is Network in both. Stored data is Application in Chrome and Storage in Safari. A performance recording is Performance in Chrome and Timelines in Safari. Answering Timelines for Chrome fails. Answering Application for Safari fails.
- **Failure to discover:** use the Chrome name in Safari.
- **Sketch:** one question and two name fields.
- **Simplified:** the names in the table in section 4.

### Lab 2 — The other server answered, and the page still failed (investigation)

- **Teaches:** a CORS failure is not the same as a server that sent nothing.
- **Reader controls:** send the cross-origin `fetch`; read the status the other server returned; read the browser message.
- **On screen:** status 200 from the other origin, and the browser’s refusal.
- **Rules:** the other server returned 200 and `{"ok":true}`. Chrome’s console said the request was blocked by CORS policy because no `Access-Control-Allow-Origin` header was present. The Chrome page catch was `TypeError: Failed to fetch`. The Safari page catch was `TypeError: Load failed`. Treating status 200 as proof that the page read the body fails.
- **Failure to discover:** read the 200 on the other server and conclude the page received the JSON.
- **Sketch:** two origin cards and the message.
- **Simplified:** one GET, no preflight. The ports in the lab follow the ports the coding agent uses, and the brief’s recorded ports were 8777 and 8778.

### Lab 3 — The edit disappears (adjust)

- **Teaches:** a Console edit lives in memory.
- **Reader controls:** change the heading; reload.
- **On screen:** the heading before and after the reload.
- **Rules:** the changed heading is visible before the reload and gone after it.
- **Failure to discover:** reload and expect the edit to remain.
- **Sketch:** heading and a Reload button.
- **Simplified:** one text change.

### Lab 4 — Why the summary stays loading (step-through)

- **Teaches:** the script stops at the throw.
- **Reader controls:** step the loop; watch `i` and `list[i]`.
- **On screen:** `i`, the device, and the summary.
- **Rules:** the list length is `4`. When `i` is `4`, `list[i]` is `undefined` and the read of `online` throws. The summary stays `loading...`. Changing the loop to `i < list.length` makes the summary `3 of 4 online`.
- **Failure to discover:** change the summary line and leave the loop as it is.
- **Sketch:** loop table and the summary.
- **Simplified:** this one bug.

### Lab 5 — First load and revalidation (investigation)

- **Teaches:** a `304` is a response with no body.
- **Reader controls:** request `app.js`; request it again with the saved `Last-Modified` value.
- **On screen:** status, content type and size.
- **Rules:** the first request is `200 text/javascript` and size `675`. The revalidated request is `304` and size `0`.
- **Failure to discover:** read `304` as a failed download.
- **Sketch:** two request rows.
- **Simplified:** one file.

### Lab 6 — What the HAR leaves out (investigation)

- **Teaches:** a sanitised HAR is not a full recording.
- **Reader controls:** look for the cookie headers in the sanitised export notes.
- **On screen:** whether `Cookie`, `Set-Cookie` and `Authorization` are present.
- **Rules:** the sanitised export leaves those three headers out.
- **Failure to discover:** treat a sanitised HAR as safe to publish.
- **Sketch:** header list.
- **Simplified:** the three header names from the Chrome page.

### Lab 7 — The cookie the script cannot read (adjust)

- **Teaches:** `HttpOnly` hides a cookie from `document.cookie`.
- **Reader controls:** set a readable cookie and an `HttpOnly` cookie; read `document.cookie`; open the cookie list in Application or Storage.
- **On screen:** both places.
- **Rules:** `document.cookie` shows the readable cookie and does not show the `HttpOnly` cookie. The cookie list shows both.
- **Failure to discover:** conclude that a cookie missing from `document.cookie` was not stored.
- **Sketch:** two cookie rows.
- **Simplified:** two cookies.

### Lab 8 — Three stores, two browsers (investigation)

- **Teaches:** IndexedDB, cache storage and a service worker are stored by the origin, and the panel name differs.
- **Reader controls:** run the store page; open Application in Chrome or Storage in Safari.
- **On screen:** the database value, the cache body and the service-worker scope.
- **Rules:** the recorded result in both browsers was `indexedDB pi | cache cached-app`. The service worker registered. Looking only in Local Storage fails to find the IndexedDB value.
- **Failure to discover:** open Local Storage and decide the page stored nothing.
- **Sketch:** three store cards.
- **Simplified:** one database, one cache, one worker, on `127.0.0.1`.

Eight labs. Kinds: investigation, adjust, step-through.

---

## 6. Exercises and checkpoint questions with answers

### Kept JavaScript exercises

The scrape, the four-bug hunt and the retry stay, with the check values in section 2.

### New thinking 1

**Task.** The debug page throws, and the summary stays `loading...`. Which line failed to run?

**Answer.** The line that sets the summary text. The throw happens inside `countOnline`, before `render` writes the summary.

### New thinking 2

**Task.** A second request for `app.js` returns `304` and size `0`. Did the file fail to download?

**Answer.** No. The server said the saved copy is still current, so it sent no body.

### New thinking 3

**Task.** Chrome calls the performance tab Performance. What does Safari call that tab?

**Answer.** Timelines.

### New thinking 4

**Task.** The other server returned 200. The page’s `fetch` still failed. What was missing?

**Answer.** The `Access-Control-Allow-Origin` header. The browser hid the body.

### Checkpoint

1. **What does `$0` refer to?** The element selected in Elements.
2. **Which timing phase mostly measures the server’s own processing?** Waiting for server response.
3. **How do you stop only on offline devices?** A conditional breakpoint.
4. **Can page JavaScript read an `HttpOnly` cookie?** No.
5. **Why does a Styles edit disappear on reload?** The edit lived in memory.
6. **The debug loop uses `i <= list.length`. What is `list[i]` on the last pass?** `undefined`.
7. **Where does Safari show IndexedDB?** The Storage tab.
8. **On the research Mac, which browser threw on `Temporal.Now.plainDateISO()`?** Safari 26.6.2. Chrome 159 printed the date.

---

## 7. The project

**Question.** Why does this page break only in Safari?

**Level.** Core.  
**Time.** 90 minutes.  
**Needs.** This chapter. Chrome and Safari. The page is served on `127.0.0.1`.

### Files to ship

- The page that works in Chrome and fails in Safari, and the fixed page.
- The Chrome result and the Safari result, recorded from the browsers used for the project.
- The research recording, labelled with the versions: Chrome 159 printed `today 2026-12-25`. Safari 26.6.2 reported `ReferenceError: Can't find variable: Temporal` at line 11, column 21.
- A note that Safari 27.3 is reported to support Temporal, so the page must be rechecked.
- Hashes of the two pages.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Serve the page. Record Chrome and Safari before changing anything.
3. **Inspect.** Use the Console in both browsers. Name the missing API, or the other difference the recheck found.
4. **Explain.** Say why Chrome succeeded and Safari failed, on those versions. Say what a newer Safari might do.
5. **Report.** The question, both recordings, the fix, and the hashes.

### Rubric

The report records both browsers. It does not claim a Web Inspector screenshot that was not taken. It rechecks the page instead of copying the research result as if every Safari were 26.6.2.

### Offline route

The supplied Chrome line and the supplied Safari line, labelled with those versions. The reader still opens both browsers when they are available.

### iTERMiNAL

Do not claim a panel that the fact sheet does not list.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Safari-only page | Chrome 159 printed `today 2026-12-25`. Safari 26.6.2 reported `ReferenceError: Can't find variable: Temporal` at line 11, column 21. | The project uses this page only after a recheck on the Safari in use. |
| CORS | The other server returned 200. Chrome’s console named the missing `Access-Control-Allow-Origin` header. Chrome’s catch was `TypeError: Failed to fetch`. Safari’s catch was `TypeError: Load failed`. | Lab 2 uses those messages. |
| Storage | Both browsers stored IndexedDB `pi` and cache body `cached-app`, and registered a service worker. | Lab 8 uses those values. |
| Debug page | The earlier Chrome and Safari messages still stand. | Keep them. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Safari 27.3 | Not installed. Compatibility tables say that version supports Temporal. | Do not say current Safari lacks Temporal. |
| Mixed-content console line | Not reproduced. The pages were HTTP on `127.0.0.1`. | Teach the MDN rule. Do not invent the warning text. |
| iPhone inspection | No iPhone was connected. | Quote Apple’s steps only. |
| Safari Web Inspector CORS line | The Safari CORS result is the page catch, `TypeError: Load failed`. | Do not invent the Web Inspector wording. |
| The book’s practice server | Not started. | Scrape and retry values are the chapter’s check values. |

### Risks

- A Safari-only bug can disappear when Safari updates. The project requires a fresh recording.
- CORS and mixed content are easy to “fix” by turning a browser check off. The chapter does not teach that.
- A service worker on `127.0.0.1` can keep serving an old file. The lab says to unregister it after the check.

### Easy to oversimplify

- “Safari uses the Chrome panel names.” False. Performance is Timelines, and Application is Storage.
- “Status 200 means the page read the body.” False for the CORS case recorded here.
- “This page fails in every Safari.” False. It failed in Safari 26.6.2 on this Mac.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Chapter ID `devtools` stays.

### Decisions already made

1. Expand `#devtools` in place.
2. Position stays after `#js-async` and before `#dom`.
3. Needs stay `js-deeper`, `css` and `http`.
4. Project: 90 minutes. Question: Why does this page break only in Safari? Record both browsers.
5. Planned time: 178 minutes.
6. Lab 1 and Lab 2 are investigations. The scrape stays an exercise.

### Still open

The coding agent recounts the finished chapter. Recheck the Safari-only page on the Safari used for the chapter.

### Deliverables

1. **Expanded chapter shell.**
2. **Labs 1 to 8**.
3. **The three kept JavaScript exercises**, six thinking or terminal exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 178.
6. **Links** to `#js-deeper`, `#css`, `#http`, `#dom` and `#cookies`.

### Dependencies

- 2 after the sections they test.
- 4 after the Console and the Safari-only page.
- 5 last.

---

*End of brief. Browser DevTools expansion only.*
