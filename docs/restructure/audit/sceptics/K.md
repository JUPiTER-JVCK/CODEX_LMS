# Sceptic, group K

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** web-intro, html, css, devtools, dom, cookies, xml, js-basics, sec-web, hack-web, http

**Tested:**

- K1 Opening DevTools: home `web-intro/tools`. K2 When a script runs: home `html/scripts`. K3 HTML against XML: from `html/validate` to `xml`. K4 Cookie attributes: home `cookies/anatomy`. K5 Layout thrashing: home `dom/perf`. K6 C17 in the changed form (`dom/xss` home of XSS in the page, `sec-web` of CSP, Trusted Types, CSRF). K7 Card `sqlite3` to `sql`; cards `python3 -m http.server` and `open`.

**Result:**

**K1** KEEP. Home `web-intro/tools`. `devtools/open` keeps docking and "One inspector per tab". The Safari half of the box in `js-basics/where` and the inspector column in `cookies/inspect` become links.
Decides: `css/debug-css`, before `devtools`, already uses "⇧⌘P, "Show Changes"", which only `devtools/open` explains.
Not listed:
- These cells differ too and move along: Chrome [[⇧⌘M]] and [[⇧⌘C]] "inside DevTools", Safari [[⌃⌘R]] and [[⌥⌘R]].
- The subtitle of `devtools` ("Open the developer tools in Safari and Chrome") and its opening ("you will open it in Safari and Chrome").
- `cheats`: "Taught in [DevTools and the console](#devtools)" stands above these shortcuts.

**K2** KEEP. Home `html/scripts`. In `dom/events` only the table of four script tags goes, replaced by one sentence that names `defer` and `type="module"`, plus a link. The bug, its message, the event table and the playground stay.
Decides: all four rows stand in `html/scripts`, which adds inline scripts and a page that proves the order.
Must survive in `dom`: "With `defer` or `type="module"` you do not need `document.addEventListener('DOMContentLoaded', ...)` at all." `html` never says it.
Not listed: the lead-in "The fixes, best first:" goes with the table. The first bullet of `dom/mistakes` stays.

**K3** CHANGE. Home `xml/what` and `xml/anatomy`, but nothing moves into `xml`. The table in `html/validate` goes (ledger: `merged`, to `xml/anatomy`). Two sentences and the link stay in `html`, with "more than 2,000 named references". The paragraph on the validator stays.
Decides: the table would stand directly behind nine rules that already say it: "Names are **case-sensitive**", "or is self-closed: `<backup/>`", then "`&nbsp;` ... is an error". `xml/compare` has "repair and continue". It would only lengthen a chapter of 190 minutes.
The HTML half of `<div/>` is safe in the locked box in `html/elements`.
Not listed: the title "HTML, XML and checking your markup" becomes "Checking your markup"; the ID stays.

**K4** CHANGE, smaller. Home `cookies/anatomy`. In `devtools/storage` the attribute table and its lead-in go. The tip "Cookies in depth" already is the link; add one to `http/headers`. Nothing moves.
Decides: U13b says the localhost exception "stands only here". It does not. The card `curl -c` in `cookies/inspect` says "curl, like browsers, accepts and sends `Secure` cookies over plain http to `localhost`".
The checkpoint question on `HttpOnly` stays prepared: "JavaScript too unless `HttpOnly`" in the table of stores, and `http/headers`.
Not listed: nothing.

**K5** KEEP. Home `dom/perf`. `devtools/performance` keeps two sentences and the link; its program is `dropped`. "Forced reflow" in step 2 and the 300 ms task stay.
Decides: `dom/perf` has the same mechanism plus the drawing, a measurable playground, and the way back to the panel: "a wall of purple "Layout" blocks with a "Forced reflow" warning". No exercise or question in `devtools` uses it.
The places differ slightly: `devtools` lists `getComputedStyle`, `dom` lists `getComputedStyle().width`. `dom` is right, because reading the value forces the layout (from memory).
Not listed: nothing.

**K6** KEEP C17 as U13b, U20 and U23b have it. `dom/xss`: XSS in the page. `sec-web`: encoding per place, CSP, Trusted Types, CSRF. The three kinds go to `sec-web/injection`, the token sentence to `sec-web/csrf`. `hack-web` keeps two sentences, links, the box and the question.
Decides: `xml` links to `#dom/xss` in part 8, and the locked box "Rules that prevent XSS" stands there.
Not listed:
- `hack-web` credits `dom` and `cookies` with "what a `Content-Security-Policy` blocks"; that link must be `sec-web/csp`.
- `next`: "[Web and API Attacks](#hack-web) walks through them", including XSS and request forgery, becomes false.
- `hack-identity/fixation` (later `sec-access`) credits `cookies` and `dom` with CSRF and XSS. Leave it: `sec-web` comes after `sec-access`.

**K7** CHANGE. `cmd-sqlite3` goes to `sql/model`, before the fixture, with syntax, dot commands and options only. The copy rule, epochs, both Firefox examples and the cautions stay in `cookies/forensics` as text and blocks, with a link back.
Decides: `sql/model` says "open `sqlite3 :memory:`" and never how to leave; `.quit` stands only in this card. But "Times are the hard part" prepares the epoch exercise in `cookies`.
Not listed: the card's lead ("the tool for browser cookie stores"), "See ... curl -c", one neutral example (`sqlite3 catalogue.db < schema.sql`, from `sql/real`), a `changed` ledger line, a redirect.
`python3 -m http.server` and `open`: REJECT merging. Both pairs differ (origin and `Content-Type`; `file://` limits) and already link back.
