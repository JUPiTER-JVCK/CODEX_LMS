# U12 second-reader report

The second reader compared the unit chapters at e0e9e31 with the first-pass unit HEAD. The reader did not edit the chapters. This numbered report is the reader's own text.

| No. | Chapter | Section | Old claim | New claim | Kind |
|---|---|---|---|---|---|
| R1 | web-intro | Chapter metadata | Level is `basics`. | Level is `core`. | CHANGED |
| R2 | web-intro | Chapter metadata | No `needs` list. | Needs `http`, `code-objects`, and `dns`. | ADDED |
| R3 | web-intro | Chapter metadata | No chapter summary. | Summary states the browser engines, URL parts and base URL, browser request behaviour and `fetch()`, origin and CORS, and that `file://` makes `fetch()` and module scripts fail. | ADDED |
| R4 | web-intro | Opening | The chapter starts from HTTP requests typed with `curl`. | Also: streams kept counters and the database chapters kept tables, and the data had no page in front of them. | ADDED |
| R5 | web-intro | How to use the web chapters | Grey JavaScript boxes run when you press Run; playgrounds have the listed panes and talk to `lab.local`. | Also: variables, functions, loops, arrays and objects are known from the Bit chapters; `await` is known from Python for networking; `(d) => d.name` takes `d` and returns `d.name`; `fetch()` returns a promise and `await` waits for it. | ADDED |
| R6 | web-intro | What a browser is made of | Scripts reach the network through `fetch()`. | `fetch()` is a script's way of sending an HTTP request. | ADDED |
| R7 | web-intro | HTML, CSS, JavaScript and the server | Console drill uses `$('h1')`; Elements drill says to read the button's box model. | `$` finds the first matching element; the box model is content, padding, border and margin. | ADDED |
| R8 | web-intro | A local server and live reload | The `python3 -m http.server` card is below. | That card also shows that `python3 -m http.server` serves the folder and `open -a` opens a URL in a named browser. | ADDED |
| R9 | web-intro | Practice: Slow Wi-Fi or slow server? | Fixes for a slow network include a CDN. | A CDN is a content delivery network that answers from a nearby site. | ADDED |
| R10 | web-intro | The source | Press Cmd+Option+U (Chrome) to see the HTML the server sent. | In a browser, press Option+Cmd+U. The Chrome-only limit is gone. | CHANGED |
| R11 | html | Chapter metadata | No `needs` list. | Needs `web-intro`, `http`, and `code-objects`. | ADDED |
| R12 | html | Chapter metadata | No chapter summary. | Summary states the document start, parser repair, landmarks versus `article` and heading roles, form sending, validation, and that a click outside a modal closes it only with `closedby="any"`. | ADDED |
| R13 | html | Opening | The chapter starts from what HTML means on a page. | Also: you have just served a two-page site in How the Web Works. | ADDED |
| R14 | html | Terms: top layer | The top layer is above the whole page, whatever the `z-index`. | `z-index` is the CSS stacking order. | ADDED |
| R15 | html | How the parser builds the tree | Drills use `$$`, `$`, and click paragraphs in Elements. | `$` finds the first match, `$$` finds every match, `$0` is the last element selected in Elements, and `copy()` puts a value on the clipboard. | ADDED |
| R16 | html | Semantic elements | The roles column is headed "Landmark role it gives", including `article` and `heading`. | The column is headed "Role it gives". | CHANGED |
| R17 | html | Semantic elements | `section` is `region` only when it has a name, for example via `aria-labelledby`. | `aria-labelledby` takes the accessible name from another element. | ADDED |
| R18 | html | Tables for real data | Wrap the table array in `copy(...)` to put it on the clipboard as JSON. | `copy` is a Console helper. | ADDED |
| R19 | html | A form you can watch | The drill paragraph only says to watch the Network pane. | The `<form>`, `<input>` and `<label>` cards stand in the Command reference. | ADDED |
| R20 | html | Dialogs, menus and folding text | The section starts with the element table. The dialog card says `showModal()` puts the dialog above every `z-index`. | A new paragraph says `z-index` is the CSS stacking order and that modal dialogs and popovers ignore it and sit in the top layer. | ADDED |
| R21 | html | Dialogs, menus and folding text | A dialog closes with Esc or a form with `method="dialog"`. | A click outside closes a modal dialog only when it has `closedby="any"`. | ADDED |
| R22 | html | Dialogs, menus and folding text | Close the dialog with a button, with Esc, and with a click on the dark area. | The click on the dark area works because this dialog has `closedby="any"`; without that attribute a modal dialog ignores a click outside it. | CHANGED |
| R23 | html | Accessibility basics | Use ARIA sparingly. | ARIA means Accessible Rich Internet Applications and is the set of attributes that fill gaps in the accessibility tree. | ADDED |
| R24 | html | Scripts and the head | A defer script runs after parsing, before `DOMContentLoaded`. | `DOMContentLoaded` is the event fired when the document has been parsed. The `<script>` card says the same. | ADDED |
| R25 | html | Scripts and the head | Module scripts run in strict mode. | Strict mode is a stricter reading of JavaScript. The `<script>` card says the same. | ADDED |
| R26 | html | Command reference | No such section. | The form, input and label cards are for looking a tag up, not for reading in one go. | ADDED |
| R27 | css | Chapter metadata | No `needs` list. | Needs `html` and `web-intro`. | ADDED |
| R28 | css | Chapter metadata | No chapter summary. | Summary states stylesheet parsing before paint, the cascade and zero specificity of `:where()`, content-box width with the 248 px example, flexbox, grid and media queries with the same stylesheet on every device, custom properties, and the match / win / apply question. | ADDED |
| R29 | css | Opening | Style the home-lab pages from HTML. | HTML left you with pages whose markup means something. | ADDED |
| R30 | css | Keep the drawer open | Type `getComputedStyle($0).color`. | `$0` is the element last selected in Elements; `$` and `$$` find matches. | ADDED |
| R31 | css | Style the device table | Run `$('tr.offline').classList.remove('offline')`. | `$` is a Console helper that finds the first match. | ADDED |
| R32 | css | Pseudo-classes: state and position | `:where(...)` adds zero specificity. | Specificity is the weight of a selector, explained in the next section. | ADDED |
| R33 | css | Test selectors before you style with them | The drill names `.server + li` results and three selectors to try. | The selector cards stand in the Command reference, with one-line descriptions of attribute selectors, `:nth-child()`, `:is()` and `:where()`, `:has()`, and `::before` and `::after`. | ADDED |
| R34 | css | The box model | A 200 px wide card with 20 px padding is 248 px on screen. | The drawing uses 20 px padding and a 4 px border, so the card is 248 px; padding alone would make 240 px. | CHANGED |
| R35 | css | Responsive design | Narrow devices download and apply the least. | Narrow devices apply the least; every device still downloads the same stylesheet, because rules inside `@media` are part of that file. | CHANGED |
| R36 | css | Dark and light themes | The choice is saved in `localStorage` (this practice page keeps it in memory only). | `localStorage` is the browser store that keeps a name and a value for a site after the tab closes. | ADDED |
| R37 | css | Newer CSS that replaces old tricks | MDN shows Baseline at the top of each page. | MDN is the Mozilla Developer Network documentation. | ADDED |
| R38 | css | Command reference | No such section. | The selector cards are for looking a selector up, not for reading in one go. | ADDED |

web-intro, What a web server is: no findings.
web-intro, URLs, origins and relative links: no findings.
web-intro, Normalisation and validation: no findings.
web-intro, Relative URLs: no findings.
web-intro, Query strings with URLSearchParams: no findings.
web-intro, A request seen from the browser: no findings.
web-intro, Methods in the browser: no findings.
web-intro, How the browser reacts to status codes: no findings.
web-intro, Headers that change what the browser does: no findings.
web-intro, The life of a page load: no findings.
web-intro, Static, dynamic and API-driven pages: no findings.
web-intro, Origins and the same-origin policy: no findings.
web-intro, Why file:// pages are limited: no findings.
web-intro, Browsers and their DevTools: no findings.
web-intro, An editor: no findings.
web-intro, Your first page: no findings.
web-intro, The practice server and the Network pane: no findings.
web-intro, In the browser: no findings.
web-intro, Without a browser: no findings.
web-intro, Common mistakes: no findings.
web-intro, Practice: A two-page site on your Mac: no findings.
web-intro, Practice: Break it on purpose: a dead link: no findings.
web-intro, Practice: Take a URL apart: no findings.
web-intro, Practice: Query the practice server: no findings.
web-intro, How the web works checkpoint: no findings.
web-intro, Key terms and what comes next: no findings.

html, Keep a server running: no findings.
html, The skeleton of a document: no findings.
html, Optional tags: no findings.
html, Elements, tags and attributes: no findings.
html, What may go inside what: no findings.
html, Comments and character references: no findings.
html, Text, lists and links: no findings.
html, Images: no findings.
html, Forms: how a page sends data: no findings.
html, What the browser actually sends: no findings.
html, Which controls are sent: no findings.
html, The controls: no findings.
html, Built-in validation: no findings.
html, id, class and data-* attributes: no findings.
html, HTML, XML and checking your markup: no findings.
html, Common mistakes: no findings.
html, Practice: Mark up a router status page: no findings.
html, Practice: A device-registration form with validation: no findings.
html, Practice: A question before deleting: no findings.
html, Practice: Break it on purpose: the field that never arrives: no findings.
html, Practice: Fix the nesting: no findings.
html, Practice: Div soup and a screen reader: no findings.
html, Practice: Audit your own pages from Terminal: no findings.
html, HTML checkpoint: no findings.
html, Key terms and what comes next: no findings.

css, How CSS reaches the page: no findings.
css, Anatomy of a rule: no findings.
css, Selectors: choosing the elements: no findings.
css, Combinators: relationships in the tree: no findings.
css, Pseudo-elements: parts that are not in the HTML: no findings.
css, Badges driven by data attributes: no findings.
css, The cascade: which declaration wins: no findings.
css, Specificity: no findings.
css, Inheritance and the global keywords: no findings.
css, Values and units: no findings.
css, Colours: no findings.
css, Display and normal flow: no findings.
css, Flexbox: one-dimensional layout: no findings.
css, Grid: two-dimensional layout: no findings.
css, A dashboard skeleton: no findings.
css, Positioning and stacking: no findings.
css, z-index and stacking contexts: no findings.
css, Custom properties and theming: no findings.
css, Transitions and animation: no findings.
css, Why does it look like that? CSS in DevTools: no findings.
css, A small reset: no findings.
css, Common mistakes: no findings.
css, Practice: Badges from data-state: no findings.
css, Practice: Win the specificity fight without !important: no findings.
css, Practice: Collapse the dashboard: no findings.
css, Practice: Break it on purpose: three silent typos: no findings.
css, Practice: Dark mode with custom properties: no findings.
css, Practice: Line up the cards: no findings.
css, Practice: Serve an external stylesheet and watch the cache: no findings.
css, CSS checkpoint: no findings.
css, Key terms and what comes next: no findings.