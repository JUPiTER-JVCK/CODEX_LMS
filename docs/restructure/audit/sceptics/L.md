# Sceptic, group L

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** js-basics, js-deeper, node, apis, web-intro, css, dom, xml

**Tested:**

- L1 S4 with `python` to `js-data`. L2 S1 with `debug` and `npm/scripts-and-watch-mode` to `node-servers`. L3 S6: `js-deeper` split into `js-deeper` and `js-async`. L4 CORS: home `web-intro/origins`. L5 Tasks and microtasks: home `js-deeper/event-loop`. L6 `fetch` and HTTP errors: home `js-deeper/fetch`, `apis/fetch` shrinks.
- L7 `css` (205 minutes), `dom` (205) and `xml` (190) are over 180 minutes: is there a natural cut in any of them, or is it better to leave them whole? Answer for each.

**Result:**

**L1 (S4)** CHANGE. `js-data` gets `arrays`, `objects`, `json`, `dates`, `python`, plus one exercise more than U13a moves: `js-basics-ex-format-a-port-table-with-padstart`. The rest is as in U13a.
Decides: the check of that exercise says "Do not reorder the input array; sort a copy". Its solution is `toSorted`, `map`, `join`, all taught only in `arrays`. For `python`: "list comprehension", "loop over a dict", "sorting numbers".
Time by my section sums: about 100 and 90 minutes. Cost: `js-basics` keeps two exercises (terminal, think), neither checked in the page.
Not listed: a redirect for this exercise.

**L2 (S1)** KEEP. `debug` goes between `cors` and `testing`, `npm/scripts-and-watch-mode` after `http-server`.
Decides: `debug` runs `node --inspect express-server.js` with a breakpoint "inside the `/api/ports/:port` handler". The watch text says "restarted the server when `app.js` changed". Neither file exists in the first half.
Time: about 100 and 125 minutes.
Not listed: all nine npm cards stand behind the heading `scripts-and-watch-mode`. Only `npm run` and `node --watch` move. The other seven (`init`, `pkg`, `install`, `ci`, `outdated`, `audit`, `npx`) must first be placed under `updates-audits-and-the-supply-chain`, or they go along.

**L3 (S6)** KEEP. `js-async`, directly after `js-deeper`, gets `event-loop`, `promises`, `async`, `fetch`.
Decides: `js-deeper` takes 240 minutes, the longest in the group. The cut gives about 135 and 105. Exercises and checkpoint both divide three to three. `regex` and `modern` contain no `await` or `fetch`, so closing the gap breaks nothing.
Not listed: `code-objects/next` ("prototypes, modules, async"), `code-funcs/next` ("closures, `async`"), the subtitle of `js-deeper`, and the chapter count in D1 and section 4 (one more, last number 189).

**L4 (CORS)** KEEP. Home `web-intro/origins`. In `node-servers/cors` the first two paragraphs shrink to two sentences and a link, and the playground goes (`dropped`).
Stays: "The CORS middleware in `express-server.js` answers both kinds", transcript, diagram, "not authentication", the card.
Decides: the home already runs the same two requests to `cors.example` and `nocors.example`. The two places also differ. `node` says a preflight comes for "requests that could change data". `web-intro` names methods, custom headers and JSON, and is right: a plain form POST changes data without a preflight.
Not listed: the link must be `#web-intro/origins`, today `#web-intro`.

**L5 (tasks, microtasks)** KEEP. Home `js-deeper/event-loop`, after S6 `js-async/event-loop`. In `node-timer-delay` only `order.mjs` and the paragraph after it shrink to two sentences and a link.
Decides: "The reaction to the resolved promise runs as a microtask before the timer callback gets its turn" is the home's box again.
Must survive: "A large calculation performed directly inside the handler occupies the thread", because the SQLite paragraph builds on it. The loop diagram in `node/what` stays: it shows Node's phases, which the home leaves to Node.
Not listed: nothing.

**L6 (`fetch`, HTTP errors)** KEEP. Home `js-deeper/fetch`, after S6 `js-async/fetch`. In `apis/fetch` the opening and the first box shrink to two sentences and a link. The POST box, `api()`, the Python client and the exercise stay.
Decides: "`fetch` only rejects when the network fails", then `?type=server` and a missing device, as in the home.
Must survive: "These boxes run against `lab.local`; relative URLs like `/api/devices` go to it" (only there). The link must stand before "Because every caller needs the same checks".
Correction to U13a: `web-intro/request` also has a full box of its own. It stays as the first, gentle version.

**L7 `css`** Leave whole, as a recorded exception to rule 6.
A cut before `display` looks natural (about 95 and 110 minutes), but it is not clean:
- The checkpoint divides five to one.
- The locked box in `cascade` promises "the reduced-motion reset at the end of this chapter". `reset` needs `motion` and media queries, so it belongs to the second half. The box would then be false and need Gotti's approval.
- `debug-css` covers both halves ("does it **win**", "`flex` or `grid` badge").

Of the 205 minutes, 77 are the seven exercises. If Gotti wants the cut, it is before `display`.

**L7 `dom`** Leave whole, as a recorded exception.
The only place for a cut is before `forms` (about 110 and 90 minutes). All six checkpoint questions belong to the first half (`querySelectorAll`, `textContent`, `currentTarget`, attribute against property, `tbody`, `focusin`), so the second would have none without new text. The opening promises one product across both: "the pieces of a live device dashboard", with list, form, polling and search. Of the 205 minutes, 65 are exercises. The trim in `dom/events` saves a minute or two, not enough.

**L7 `xml`** Leave whole, as a recorded exception.
It is only 10 minutes over. `svg` and `mac` could leave together, but they make about 45 minutes with their two exercises, have two unrelated subjects, and would take two of the six questions. `mac` also depends on `xpath`: "The XPath pattern `//key[.='X']/following-sibling::*[1]` is the standard way to read a plist". A cut before `xpath` separates the parser from its main use.
Note: U12's row that moves the HTML table into `xml/anatomy` adds a little more time.
