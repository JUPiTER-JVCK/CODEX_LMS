# Research brief: Browser DevTools, expanded

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Commands and browser runs marked **TESTED** were run on the research machine on 25 December 2026. The practice server behind the book’s own exercises was not started. Values taken from that chapter’s checks are named as the chapter’s values.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is an **expansion** of the existing chapter `#devtools`, not a second DevTools chapter. Chapter ID stays `devtools`. The source read for this brief is `data/base/devtools.json`.

The reader’s machine is a Mac. The expanded chapter uses Chrome and Safari. The project works against a page served on `127.0.0.1`.

---

## 1. Goals, prerequisites and position in the book

### Position

The current chapter is **Browser DevTools**, `#devtools`, curriculum number 069. It sits after `#js-async` and before `#dom`. The expansion stays in that place.

The opening sentence already points back to asynchronous JavaScript and `fetch`. The `needs` list is `js-deeper`, `css` and `http`. Keep those needs. Do not add `#js-async` unless the lead asks. The opening link can stay.

`#dom` is the next chapter. The expansion links it for `textContent` and for layout. It does not teach the DOM again.

`#cookies` follows `#dom`. Its source is `chapters/ch_9_cookies.py`. `data/base/` has no `cookies.json`. The DevTools chapter already shows cookie columns and links that chapter. The expansion keeps the inspection and does not reteach tracking.

### After the expanded chapter the reader can

Keep the six current goals, and add these:

- Say why the summary stays at `loading...` when `app.js` throws, and read the Chrome message and the Safari message for that bug.
- Stop on the line that reads `list[i].online`, and say that the loop ran while `i` was equal to `list.length`.
- Tell a `200` with a body from a `304` with no body, using the chapter’s own `app.js` request.
- Say that a sanitised HAR leaves out `Cookie`, `Set-Cookie` and `Authorization`, and that a copied `curl` command still contains those headers.
- Say that `Waiting for server response` includes one round trip and the server’s own time, and that Chrome’s page calls that wait Time To First Byte.

### Before this chapter

`#js-deeper`, `#css`, `#http`. Read from `data/base/js-deeper.json`, `data/base/css.json` and `data/base/http.json`. `#files` is `data/base/files.json` and is not a need of this chapter.

### Time and level

Current chapter time in `data/base/devtools.json`: **115 minutes**. The current chapter has no project. Expanded plan: **176 minutes**, inside the 160–180 band. New project: **90 minutes**, outside that total. Level stays core.

### What this chapter is not

Not a second JavaScript course. Not a cookie-tracking chapter. Not an attack lab. The current drill already names one unsafe `innerHTML` example and points at `#dom`. The expansion does not add a payload or a bypass. A HAR file and a copied `curl` command are treated as secrets.

---

## 2. What stays, what changes, and what is new

### Stays

These are already in `data/base/devtools.json`. The expansion links them or keeps them. It does not teach them again as if they were new.

- One inspector per tab. Chrome DevTools is switched on. Safari needs **Show features for web developers**. Apple’s page, accessed 25 December 2026, says: if the Develop menu is missing, choose Safari > Settings, click Advanced, then select “Show features for web developers.” https://support.apple.com/guide/safari/use-the-developer-tools-in-the-develop-menu-sfri20948/mac
- The panel table: Elements, Console, Network, Sources, Application or Storage, Performance.
- The Console as a REPL inside the page. Format specifiers, `console.table`, `console.group`, `console.count`, `console.assert`, `console.time`. The Console utilities `$0`, `$$`, `$x`, `copy` and `inspect`. Chrome’s Console API page, accessed 25 December 2026, confirms those methods and their levels. https://developer.chrome.com/docs/devtools/console/api
- The router status drill, including `$$('#clients tbody tr').length` and `copy(rows)`.
- Live edits that disappear on reload. Local Overrides and Workspaces, named and not turned into a second lesson.
- Elements as the live tree, Styles, the box model, and device mode.
- Network records only while it is open. The column table. Preserve log. Disable cache. Throttling. Headers, payload, preview, initiator and timing.
- The timing phases, linked to `curl -w` in `#http`.
- Copy as cURL. Save all as HAR, with the warning that addresses and bodies can still hold tokens.
- The two-file debug page, the breakpoint, stepping, Scope and the call stack. Conditional breakpoints. The `debugger` statement, with the note to remove it before committing.
- Source maps, and the note that publishing a map publishes the source.
- `localStorage`, `sessionStorage` and cookies. Cookies are the only store the server sees. `HttpOnly` hides a cookie from `document.cookie`. DevTools still shows it.
- The long-task rule: a task longer than 50 ms. The Performance flame chart. The link to `#dom` for layout thrashing.
- The five current exercises: scrape the client table, the four-bug hunt, read the Network pane, copy as cURL, and retry `/api/flaky`.
- The five current checkpoint questions.

### Changes

- Chapter time moves from 115 minutes to the recounted total. The plan is 176.
- The chapter gains a project of 90 minutes. The current chapter has none.
- The debug-page error messages were rechecked. They stay, with the captured wording in section 4.
- The copy-as-cURL exercise expects `200 text/javascript`. On this machine, Python’s server labelled `app.js` as `text/javascript`. The chapter’s note about older Python versions stays.
- The HAR sentence stays, and the expansion adds the Chrome page’s current names: a sanitised export is the default, and an export with sensitive data is a separate choice. https://developer.chrome.com/docs/devtools/network/reference, accessed 25 December 2026.
- Checkpoint questions: the five current questions stay. Three questions are added, so the expansion has eight.

### New

- Eight labs. The book’s drawer has Console, Elements, Network and Storage. The debugger, Performance and Lighthouse still need a real browser. The labs say which tool they need.
- A lab that stops on the failing line of the debug page and shows `i` equal to `4` when `list.length` is `4`.
- A lab that compares a first request with a revalidated request.
- A lab that shows an `HttpOnly` cookie in the cookie table and not in `document.cookie`.
- A lab that opens a sanitised HAR and finds that the cookie headers are absent.
- One new JavaScript exercise is not added. The three current JavaScript exercises already fill that part of the time budget. The new depth is in the labs.
- A 90-minute project: diagnose one broken local page and write what the panels showed.

The scrape exercise’s check values, from the chapter, stay: four clients; the second client is `pi` at `192.168.1.50`; the fourth link is `wired`; the third MAC is `3c:2a:f4:12:34:70`. The retry exercise’s check values stay: the first status is `503`, the second is `200`, and the successful body is `{"ok":true,"attempt":2}`. Those values were read from the chapter. The practice server was not started.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 10,000 words | 10,000 / 200 = **50** |
| Code | 60 lines | 60 / 6 = **10** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| JavaScript exercises | 3 | 3 × 12 = **36** |
| Terminal or thinking | 6 | 6 × 5 = **30** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **176** |

**50 + 10 + 2 + 40 + 36 + 30 + 8 = 176 minutes.**

The three JavaScript exercises are the kept scrape, the kept four-bug hunt and the kept retry. The six terminal or thinking exercises are the kept Network reading, the kept copy-as-cURL task, and the four new thinking tasks in section 6.

### Section budgets (must sum to 176)

| Section | Words | Code lines | Runnables | Labs | JS | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening, panels and the Console, kept | 1,600 | 12 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Router drill and live edits, kept | 900 | 12 | 1 | 1 | 0 | 0 | 0 | 12.000 |
| Elements, kept | 700 | 0 | 0 | 1 | 0 | 0 | 0 | 8.500 |
| Network, timing, HAR and the cache | 1,400 | 12 | 1 | 2 | 0 | 0 | 0 | 19.500 |
| Sources and the debug page | 1,200 | 18 | 1 | 1 | 0 | 0 | 0 | 14.500 |
| Storage and the HttpOnly cookie | 900 | 6 | 0 | 1 | 0 | 0 | 0 | 10.500 |
| Performance, kept short, and the link to the DOM | 700 | 0 | 0 | 1 | 0 | 0 | 0 | 8.500 |
| Common mistakes, See it for real, terms | 600 | 0 | 0 | 0 | 0 | 0 | 0 | 3.000 |
| Practice | 2,000 | 0 | 0 | 0 | 3 | 6 | 8 | 84.000 |
| **Sum** | **10,000** | **60** | **4** | **8** | **3** | **6** | **8** | **176** |

Word check: 1600+900+700+1400+1200+900+700+600+2000 = 10,000. Line check: 12+12+12+18+6 = 60.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real keeps the reader’s own browser. The project serves the page locally.

---

## 4. Research notes per section, with sources

### The debug page

The chapter’s `app.js` counts online devices with `for (let i = 0; i <= list.length; i++)` and then reads `list[i].online`. The devices are `router`, `pi`, `nas` and `printer`. Three are online. `nas` is offline.

**TESTED.** The page was served on `127.0.0.1`. Chrome, through the debugging protocol, reported `Uncaught` and `TypeError: Cannot read properties of undefined (reading 'online')` in `countOnline` at `app.js` line 12. The protocol’s line number is zero-based, so the captured line `11` is line 12 in the file. The summary stayed `loading...`.

**TESTED.** Safari 26.6.2, with an error listener on a wrapper page, reported `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16`. The summary stayed `loading...`. This capture is the page’s error event, not a screenshot of Web Inspector.

**TESTED.** The same loop with `i < list.length` printed `fixed 3 of 4`. Node printed `TypeError: Cannot read properties of undefined (reading 'online')` for the buggy loop. Node is not the browser message the chapter quotes.

The chapter’s Chrome wording is `Uncaught TypeError: Cannot read properties of undefined (reading 'online')` with `at countOnline (app.js:12:17)`. The captured description matches the message. The column in the chapter is 17. The protocol column was 16, which is zero-based, so the displayed column is 17. The expansion may keep the chapter’s line.

### Network and the cache

**TESTED.** `curl` of `http://127.0.0.1:8765/app.js` printed `200 text/javascript 675`. The file is 675 bytes. A request with `If-Modified-Since` set to the response’s `Last-Modified` printed status `304` and size `0`.

Chrome’s Network reference, accessed 25 December 2026: Disable cache makes DevTools disable the browser cache while it is open. Waiting for server response is the wait for the first byte, also called Time To First Byte, and it includes one round trip and the time the server took to prepare the response. A HAR export is sanitised by default and leaves out `Cookie`, `Set-Cookie` and `Authorization`. Exporting with sensitive data is a separate option. https://developer.chrome.com/docs/devtools/network/reference

The chapter says browsers allow about 6 connections per host on HTTP/1.1. The Chrome page says six TCP connections for the origin, for HTTP/1.0 and HTTP/1.1 only. The expansion can keep the chapter’s sentence and cite that limit.

### Cookies

MDN, `Set-Cookie`, accessed 25 December 2026: `HttpOnly` forbids JavaScript from accessing the cookie through `document.cookie`. The cookie is still sent with requests that JavaScript starts, including `fetch`. https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie

`#cookies` teaches what a cookie is and how tracking uses it. This chapter shows where the cookie appears in the browser. One link.

### What is simplified

The book’s drawer is not Chrome and not Safari. A lab that needs a breakpoint says so. Timing numbers from one load are not a promise about the next load.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

DevTools is a window into the page that is already running. Say once that the window does not change the file on the server unless the reader saves the edit.

### Pictures

Original drawings: the panel that answers each question; the loop index one past the last device; a `200` beside a `304`; an `HttpOnly` cookie in the table and absent from `document.cookie`. Do not copy Chrome or Safari screenshots.

### Accessibility rules for every lab

Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab is the book’s drawer and when it needs a real browser.

### Lab 1 — Which panel answers the question (investigation)

- **Teaches:** the panel follows the question.
- **Reader controls:** choose a question: the live text, a thrown error, a failed request, a stored value.
- **On screen:** the panel name.
- **Rules:** live text is Elements. A thrown error is Console. A failed request is Network. A stored value is Application or Storage.
- **Failure to discover:** open Console for every question.
- **Sketch:** four question cards.
- **Simplified:** one panel per question. Some questions need two panels; the lab says so after the first answer.

### Lab 2 — Scrape the client table (build)

- **Teaches:** `$$` returns the body rows, not the header.
- **Reader controls:** run the scrape; include or exclude the header row.
- **On screen:** the JSON array.
- **Rules:** four clients. The second client is `pi` at `192.168.1.50`. The fourth link is `wired`. The third MAC is `3c:2a:f4:12:34:70`. Including the header makes five rows and fails.
- **Failure to discover:** select `tr` and count the header as a client.
- **Sketch:** the table and the JSON.
- **Simplified:** the chapter’s four-row table. The values are the chapter’s check values.

### Lab 3 — The edit disappears (adjust)

- **Teaches:** a Console edit lives in memory.
- **Reader controls:** change the heading; reload.
- **On screen:** the heading before and after the reload.
- **Rules:** the changed heading is visible before the reload and gone after it. The file on the server does not change.
- **Failure to discover:** reload and expect the edit to remain.
- **Sketch:** heading and a Reload button.
- **Simplified:** one text change. Overrides are named and not required.

### Lab 4 — Why the summary stays loading (step-through)

- **Teaches:** the script stops at the throw, so the line that writes the summary never runs.
- **Reader controls:** step the loop; watch `i` and `list[i]`.
- **On screen:** `i`, the device, and the summary.
- **Rules:** the list length is `4`. When `i` is `4`, `list[i]` is `undefined` and the read of `online` throws. The summary stays `loading...`. Changing the loop to `i < list.length` makes the summary `3 of 4 online`.
- **Failure to discover:** change the summary line and leave the loop as it is.
- **Sketch:** loop table and the summary.
- **Simplified:** this one bug. The four-bug hunt stays an exercise.

### Lab 5 — First load and revalidation (investigation)

- **Teaches:** a `304` is a response with no body.
- **Reader controls:** request `app.js`; request it again with the saved `Last-Modified` value.
- **On screen:** status, content type and size.
- **Rules:** the first request is `200 text/javascript` and size `675`. The revalidated request is `304` and size `0`. Disable cache makes the browser ask again instead of using its own copy.
- **Failure to discover:** read `304` as a failed download.
- **Sketch:** two request rows.
- **Simplified:** one file. The sizes are the sizes recorded for this brief’s copy of `app.js`.

### Lab 6 — What the HAR leaves out (investigation)

- **Teaches:** a sanitised HAR is not a full recording.
- **Reader controls:** export the sanitised HAR; look for the cookie headers.
- **On screen:** whether `Cookie`, `Set-Cookie` and `Authorization` are present.
- **Rules:** the sanitised export leaves those three headers out. The lab does not ask the reader to export the sensitive form. The chapter still says addresses and bodies can hold tokens.
- **Failure to discover:** treat a sanitised HAR as safe to publish.
- **Sketch:** header list with the three names marked absent.
- **Simplified:** the three header names from the Chrome page.

### Lab 7 — The cookie the script cannot read (adjust)

- **Teaches:** `HttpOnly` hides a cookie from `document.cookie` and does not hide it from the cookie table.
- **Reader controls:** set a readable cookie and an `HttpOnly` cookie; read `document.cookie`; open the cookie table.
- **On screen:** both places.
- **Rules:** `document.cookie` shows the readable cookie and does not show the `HttpOnly` cookie. The cookie table shows both. A `fetch` to the same site still sends the `HttpOnly` cookie.
- **Failure to discover:** conclude that a cookie missing from `document.cookie` was not stored.
- **Sketch:** two cookie rows and the `document.cookie` line.
- **Simplified:** two cookies on the local page.

### Lab 8 — The long task (investigation)

- **Teaches:** a task longer than 50 ms holds the main thread.
- **Reader controls:** run a short task and a task the page marks as longer than 50 ms; read the Performance recording or the supplied recording.
- **On screen:** the task length and whether it is a long task.
- **Rules:** a task of 50 ms is not over the line. A task over 50 ms is a long task. The offline route uses a supplied recording, labelled as a recording, if Performance is not available.
- **Failure to discover:** call every script a long task.
- **Sketch:** two task bars.
- **Simplified:** the chapter’s 50 ms line. The lab does not claim a measured phone.

Eight labs. Kinds: investigation, build, step-through, adjust.

---

## 6. Exercises and checkpoint questions with answers

### Kept JavaScript exercises

The scrape, the four-bug hunt and the retry stay, with the check values in section 2. The expansion does not replace them.

### New thinking 1

**Task.** The debug page throws, and the summary stays `loading...`. Which line failed to run?

**Answer.** The line that sets the summary text. The throw happens inside `countOnline`, before `render` writes the summary.

### New thinking 2

**Task.** A second request for `app.js` returns `304` and size `0`. Did the file fail to download?

**Answer.** No. The server said the saved copy is still current, so it sent no body.

### New thinking 3

**Task.** `document.cookie` does not show `lab_session`. The cookie table does. What does that show?

**Answer.** The cookie can be `HttpOnly`. Scripts cannot read it. The browser still stores it and still sends it.

### New thinking 4

**Task.** A sanitised HAR has no `Authorization` header. Does that prove the request had none?

**Answer.** No. The sanitised export leaves that header out.

### Checkpoint

The five current questions stay. Their answers stay:

1. **What does `$0` refer to?** The element selected in Elements.
2. **Which timing phase mostly measures the server’s own processing?** Waiting for server response. The answer also says the wait includes one round trip.
3. **How do you stop only on offline devices?** A conditional breakpoint.
4. **Can page JavaScript read an `HttpOnly` cookie?** No.
5. **Why does a Styles edit disappear on reload?** The edit lived in memory.

Three new questions:

6. **The debug loop uses `i <= list.length`. What is `list[i]` on the last pass?** `undefined`.
7. **What status does a current copy produce when the request sends `If-Modified-Since`?** `304`.
8. **Which three headers does a sanitised Chrome HAR leave out?** `Cookie`, `Set-Cookie` and `Authorization`.

---

## 7. The project

**Question.** Why does this local page show the wrong summary, and what did each panel show?

**Level.** Core.  
**Time.** 90 minutes.  
**Needs.** This chapter. A real browser. The page is served on `127.0.0.1`.

### Files to ship

- The broken page and the fixed page.
- A short note of the Console message, the Network status of each request, the breakpoint line, and the storage the page wrote.
- A sanitised HAR, or a statement that the offline notes were used instead.
- Hashes of the two pages.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Serve the page. Record the Console message before changing anything.
3. **Inspect.** Use Network for the requests, a breakpoint for the wrong value, and the storage panel for what the page kept.
4. **Explain.** Name the bug, the line, and the panel that showed it. Say what a sanitised HAR does not contain.
5. **Report.** The question, the messages, the fix, and the hashes.

### Rubric

The report does not include a cookie value or an `Authorization` header. It says whether the debugger ran in a real browser.

### Offline route

The supplied Console text, the supplied request rows and the supplied breakpoint notes. The commands are still taught.

### iTERMiNAL

Do not claim a panel that the fact sheet does not list.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Chrome error | `Uncaught` and `TypeError: Cannot read properties of undefined (reading 'online')` in `countOnline` at line 12. Summary stayed `loading...`. | Keep the chapter’s Chrome message. |
| Safari error | Safari 26.6.2 reported `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16`. Summary stayed `loading...`. | Keep the chapter’s Safari message. |
| Fixed loop | `3 of 4`. | Lab 4 uses that summary. |
| `app.js` request | `200 text/javascript 675`. Revalidation with `If-Modified-Since` gave `304` and size `0`. | Lab 5 uses those values. The check script reads them from this brief. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| The book’s practice server | Not started. | Scrape and retry values are the chapter’s check values, not a new run. |
| Safari Web Inspector itself | The Safari message came from the page’s error event. Web Inspector was not opened. | Do not claim a Web Inspector screenshot. |
| A HAR export on this machine | Not exported. | The three omitted headers come from the Chrome page. |
| Performance recording | Not recorded. | Lab 8 may use a labelled recording. |
| Source map round trip | Not built. | Keep the current source-map paragraph. |

### Risks

- The expansion can reteach cookies or the DOM. The handoff keeps those as links.
- A HAR or a copied `curl` command can hold a session. The project forbids publishing one.
- The drawer cannot set a breakpoint. Labs that need Sources say so.

### Easy to oversimplify

- “The Console shows every cookie.” False for `HttpOnly` when the reader uses `document.cookie`. The cookie table still shows it.
- “`304` means the request failed.” False.
- “A sanitised HAR is safe to publish.” False. Bodies and addresses can still hold tokens.
- “An edit in Elements changes the file.” False, unless Overrides or Workspaces saved it.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Chapter ID `devtools` stays. This is an expansion of the existing chapter.

### Decisions already made

1. Expand `#devtools` in place. Do not add a second DevTools chapter.
2. Position stays after `#js-async` and before `#dom`.
3. Needs stay `js-deeper`, `css` and `http`.
4. Project: 90 minutes. Offline route required.
5. Planned time: 176 minutes.

### Still open

The coding agent recounts the finished chapter. The lead may later decide that 176 is the wrong length. The brief does not change the chapter ID.

### Deliverables

1. **Expanded chapter shell.** Keep the stays list. Apply the changes list. Add the new sections.
2. **Labs 1 to 8**, with the rules above.
3. **The three kept JavaScript exercises**, six thinking or terminal exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 176.
6. **Links** to `#js-deeper`, `#css`, `#http`, `#dom` and `#cookies`.

### Dependencies

- 2 after the sections they test.
- 4 after the debug page, Network and Storage.
- 5 last.

---

*End of brief. Browser DevTools expansion only.*
