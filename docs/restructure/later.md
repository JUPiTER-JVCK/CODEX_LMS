# Later

Ideas recorded during the content freeze (D14) and subsequent reviews.

## Open

| Idea | Where it came from | Size | Current state |
| --- | --- | --- | --- |
| In-page Python Check tab for `code-6-ex-evens`, `code-7-ex-total` and `code-9-ex-drain`: open on JavaScript unless the reader chose Python (default is `"both"`), keep Python text for or teach `apps/tui`, track `py` in `tools/restructure.py`, and add a browser test for the tab, Check button and tick. | Pre-Phase 6 follow-up (PR #131) | Medium | Proposed in [dual-lang-check-proposal.md](../finish/dual-lang-check-proposal.md); deferred until after Phase 6. |

## Done

| Idea | Where it came from | Proof |
| --- | --- | --- |
| The lab's `access.log` and `ips.txt` share four client addresses. `grep -F -f ips.txt access.log \| wc -l` prints 55 (padded on macOS), `comm -12` lists those four IPs, and the exercise "IPs in the log but not in the inventory" returns eight log-only clients. | Phase 4 wave 1, U02c; overlap fixed in expand Task 1B | Expansion Task 1B fixed the fixture overlap. The recorded counts and the four shared addresses are in the original row. |
| The practice terminal now applies redirections left to right, before the command. `test/sim_redir.js` checks `> file 2>&1`, `2>&1 > file`, `sort data.txt > data.txt` and `> a > b`. | Phase 4 wave 1, U02c; fixed 24 December 2026 | The redirection cases pass in `test/sim_redir.js`. |
| The opening picture of code-loops shows roll(3), a command that Bit does not know. The one of code-hello shows roll(3) and deliver(). | Phase 4 wave 1, U03b, audit U03 | Part 5A updated both opening pictures in `src/ws-9-art-f.js`. |
| The opening picture of code-objects calls the robots Bit, Ada and Rex; the text has Bit, Pip and Dot. | Phase 4 wave 1, U03c, U03 audit, carried over from the first try at wave 1 | Part 5A updated the opening picture to Bit, Pip and Dot. |
| algorithms: the opening picture showed merge sort, which this chapter does not teach. Replaced on 24 December 2026 with breadth-first search. | Phase 4 wave 2, Audit U06 | The breadth-first search drawing is in `src/ws-9-art-f.js`. |
| B04 pr-search says the page needs The DOM, which is part 8. The box should say so. | Phase 4 wave 2, Audit U06 | The B04 prerequisites box in `#pr-search` links to The DOM for its page. |
| webproto: a second exercise. The programs that read HTTP/2 frames and Protocol Buffers are only run, never written. | Phase 4 wave 2, Audit U08 | `#webproto/practice` has five exercises including “Read a varint” and “Nine bytes of HTTP/2”. |
| 422 Unprocessable Content is still missing from the http/methods table. | Phase 4 wave 2, Blueprint C8 | `#http/methods` lists 422 Unprocessable Content in the response table. |
| troubleshoot/netdoctor: a link to py-net, where the student could write the same walk in Python. | Phase 4 wave 3, Audit U10 | The chapter’s final paragraph links from the shell diagnosis to `#py-net`. |
| js-data and js-deeper: an opening picture each. Both would be new drawings. | Phase 4 wave 4, Audit U13a | Both chapters now have opening-picture captions in `data/placements.json` and matching scenes. |
| js-deeper, exercise Modules over HTTP: it starts python3 -m http.server 8000 without --bind 127.0.0.1, which the section itself uses. | Phase 4 wave 4, Audit U13a | Part 5A bound the exercise and solution to `127.0.0.1`. |
| welcome/map: the tip 'Short on time?' could give two or three short paths by aim. The one path leaves out zsh-basics, which explains wildcards and quoting. | Phase 4 wave 1, audit U01 | The tip gives three paths by aim. The command-line path includes `zsh-basics`. |
| welcome/legend explains sixteen kinds of elements in one table before the reader has seen most of them. Fewer rows, with the rest where each kind first appears, would shorten the way to setup. | Phase 4 wave 1, audit U01 | The legend table now has seven entries. |
| setup/lab: the box 'Do not create ~/lab yourself' stands in setup/pycharm and would do its work better directly before the Lab Kit. | Phase 4 wave 1, audit U01 | The warning is immediately above the Lab Kit. |
| labScript() in src/engine.js: leave out the first line of the Lab Kit, a comment, or move it into the function, so that pasting it prints no error. Then the sentence on `zsh: command not found: #` in setup/lab goes too. | Phase 4 wave 1, second reader of U01, R4 | Interactive zsh reached `Lab ready:` without a command-not-found error in an empty temporary home. |
| `text/shape` covers eleven tools, but its heading names six. | Phase 4 wave 1, U02c | The heading covers columns, characters and whole files. The ID stays `shape`. |
| `scripting`: a note on which sections are enough for a first reading (first, vars, tests, loops). | Phase 4 wave 1, U02d, audit U02b | The opening links to the four sections for a first reading. |
| The opening picture of code-debug could use the enrgy example of the text. | Phase 4 wave 1, U03d, audit U03 | The drawing shows the `NameError` printed by Python 3.12.16. |
| `github/actions`: the example workflow is for a Node project, and Node comes in part 8. The project `github-project` has a zsh workflow of its own now (E400); the section could show that one first. | Phase 4 wave 1, U04 | The project’s zsh workflow appears first, followed by the Node workflow. |
| `github`: an opening picture for both halves. Today's caption covers only the pull request. | Phase 4 wave 1, Audit U04 | The picture and caption identify the commit history and the pull request. |
| The caption of py-oop shows a generator chain and fits generators, not the chapter as a whole. | Phase 4 wave 2, Audit U05b | The caption starts with classes and identifies the generator chain in the drawing. |
| os-internals/practice: the project says to run each step on a Linux machine. The student has not been given one yet. | Phase 4 wave 2, Audit U06 | The paragraph before the project names the Linux options on a Mac. |
| net-local/hardware still has no transcript of sudo wdutil info. | Phase 4 wave 2, Audit U07 | The hardware section links directly to the `wdutil` card and its transcript. |
| capture: snaplen and promiscuous mode still stand only in the glossary. | Phase 4 wave 3, Audit U09 | The first capture section defines both terms. The glossary keeps their entries. |
| capture/conversation and the trace-url project still fetch example.com. Whether a site fetched once counts under rule 8 is open. | Phase 4 wave 3, Audit U09 | The [31 December 2026 decision](#gate-a-decision) permits these one-off requests. |
| routing and vpn projects need a Linux machine. The vpn project now says so. One shared pointer to where the student gets Linux is still later work. | Phase 4 wave 3, Audit U10 | Both projects link to [the Linux options](#os-internals/practice). |
| datascience, opening picture: how far each point is from the line. The chapter never explains a fitted line. | Phase 4 wave 3, Audit U11 | The distribution section explains how the fitted line in the opening drawing is chosen. |
| xml/mac still fetches developer.apple.com/news/rss/news.rss, which is not a practice site of rule 8 and has no local fallback. | Phase 4 wave 4, Audit U14a | The [31 December 2026 decision](#gate-a-decision) permits this one-off request. |
| cloud: the aws card is marked brew:awscli, but no chapter writes the install command. | Phase 4 wave 4, Audit U15 | The `aws` card gives the full Homebrew command. |
| containers/practice: kind is named, but the book does not say how to install it. | Phase 4 wave 4, Audit U15 | The project gives the full Homebrew command. |
| On a very busy machine, the smooth scroll to a result can be lost in the `winad` and `forensics` labs. | Media plan, Phase 4 | Both browser suites simulate a dropped smooth scroll. Focused Chromium checks reproduced and verified the retry. |
| `computers`: place-value conversion exercise and byte-order lab (`computers-byte-order`). | Phase 4 wave 1, U02b | Added `computers-ex-convert-by-place-value` and `src/ws-byteorder.js` (4B, Chromium verified). |
| `zsh-basics`: missions for practice terminal and `See it for real`. | Phase 4 wave 1, U02b | Added `zsh-basics-quote-path`, `zsh-basics-match-files`, and `zsh-basics#real` (4B). |
| `pipes`: `See it for real`. | Phase 4 wave 1, U02c | Added `pipes#real` with buffered vs `-u` pipe timing (4B). |
| `scripting`: `triage.zsh` options exercise and `See it for real`. | Phase 4 wave 1, U02c, U02d | Added `scripting-ex-triage-with-options` and `scripting#real` (4B). |
| `src/sim.js`: here-documents, `>\|`, `NO_CLOBBER`, `$pipestatus`, `pipefail`, `find -print0`, `sort -z`, `xargs -0`, `join`, `fold`, `fmt`, `xxd`, `base64`. | Phase 4 wave 1, U02c | Implemented and verified in `test/sim_options.js`; updated `pipes#sim` and `text#sim` (4B). |
| `system`: practice-terminal coverage check. | Phase 4 wave 1, U02d | `system#signals` process simulator covers the task; general terminal closed (4B). |
| Bit missions: rework hints of 7 missions. | Phase 4 wave 1, U03b | Hints rewritten as idea + shape with no runnable code; logged in `ledger.csv` (4C). |
| Dual-language versions of `code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain`. | Phase 4 wave 1, U03c | Added Python counterparts under the same completion IDs (4C). |
| `code-debug#real`, `thinking#real`, `thinking-bfs` lab. | Phase 4 wave 1, U03d, U04 | Recorded Python/Node traces, `sort+uniq` vs `set` timings, and added `src/ws-bfs.js` (4C). |
| `github#actions`: align `ghactions` lab to Node 24/26 `check` workflow. | Phase 4 wave 1, U04 | Updated `src/ws-9-dev.js` and `chapters/ch_found_github.py` (4C). |
| `py-files`: Common mistakes (excluding EOF re-read) and `See it for real`. | Phase 4 wave 2, U05b | Added relative-path mistake (`"w"` truncation already on `open()` card) and `lsof` descriptor check (4C). |
| `wireshark#tls`: self-contained loopback HTTPS fixture. | Phase 4 wave 3, Audit U09 | Added `loopback_tls.py` + `fetch.py`/`SSLKEYLOGFILE` run; danger box untouched (4D). |
| `ssh#how`: link to SSH transport lab in `sec-identity`. | Phase 4 wave 3, Audit U10 | Added link to `#sec-identity/ssh` (4D). |
| `stats`: raise power-lab slider to 5,000 trials. | Phase 4 wave 3, Audit U11 | Updated `src/ws-9-stats.js` and `stats#tests` with verified figures (4D). |
| `js-data`: two more checkpoint questions. | Phase 4 wave 4, Audit U13a | Appended Date JSON round-trip and object vs array questions; logged in `ledger.csv` (4D). |
| `dom`: short offline-page / service worker section. | Phase 4 wave 4, Audit U13b | Added `dom#offline` right after `dom#storage` (4D). |
| `node#practice`: exercises on modules, files and npm. | Phase 4 wave 4, Audit U14a | Added `node-ex-module-boundary`, `node-ex-file-errors`, `node-ex-npm-script` (4D). |
| `ml-linear`: project on existing breast cancer dataset. | Phase 4 wave 4, Audit U16 | Added `mllin-pr-compare-linear-models` (4D; verified on `scikit-learn 1.10.0`). |
| `py-basics/operators`: mask anatomy repeated from `computers/numbers`. | Phase 4 wave 2, Audit U05a | Already settled by C33 (`ledger.csv` row `a17af4e6fe3c` merged `computers/numbers` into `py-basics/bitwise-operators-and-network-masks`); `Apply a mask to an address` is the sole copy, so no book change (Phase 5, Gate D). |
| `algorithms/graphs`: four subjects under one heading. | Phase 4 wave 2, Audit U06 | Added explicit permanent IDs to the four `H3` subheadings (`first-things-first-topological-order`, `the-shortest-way-with-a-sense-of-direction`, `connect-everything-cheaply`, `how-much-gets-through`) and linked them from the intro of `graphs` (Phase 5, Gate D). |
| `css`: 205 minutes without a stopping point. | Phase 4 wave 3, U12 | Added a `Good place to stop` tip right before `#css/display`; CSS stays one chapter per P5 (Phase 5, Gate D). |

## Dropped

| Idea | Where it came from | Decision |
| --- | --- | --- |
| `code-lists`, `code-dicts` and `code-objects` have no section 'Common mistakes'. Material for one, tried with Python 3.12 and Node 22, stands in docs/restructure/changes/U03c.md: words borrowed from the other language, `for k, v in d` without .items(), for ... of on an object, a method without self, a class called without new. | Phase 4 wave 1, U03c, The old branch had such sections; ruling for wave 1: none is invented | Wave 1 ruling deferred new Common mistakes sections. |
| vpn and routing have no Common mistakes section. None was invented. | Phase 4 wave 3, U10a | Wave 1 ruling deferred new Common mistakes sections. |
| troubleshoot has no section Common mistakes. None was invented. | Phase 4 wave 3, U10b | Wave 1 ruling deferred new Common mistakes sections. |
| No chapter in U11 had a Common mistakes section, and none was invented. | Phase 4 wave 3, U11 | Wave 1 ruling deferred new Common mistakes sections. |
| xml stays one chapter of 190 minutes. Gotti chose that on 24 December 2026. | Phase 4 wave 4, U14a | Gotti decided on 24 December 2026 to keep XML in one chapter. |
| dom stays one chapter. Gotti chose that on 24 December 2026. On 25 December 2026 the stated time was put back to 205 minutes, matching the formula. | Phase 4 wave 4, U13b | Gotti decided on 24 December 2026 to keep The DOM in one chapter. |
| `welcome` and `setup` `See it for real`. | Gate B (P2) | Approved at Gate B: orientation and already-on-Mac chapters need no separate section. |
| `computers`, `text`, `system`, `code-lists`, `code-dicts`, `code-objects`, `code-capstone` `See it for real`. | Gate B (P3) | Approved at Gate B: existing content already covers each observation. |
| Practice terminal `jq`, `rg`, `fzf`. | Gate B (P4) | Approved at Gate B: separate programs (`fzf` is interactive); kept outside `src/sim.js`. |
| `py-start`, `py-basics`, `py-flow` and `py-data` use addresses, ports and masks as examples. | Phase 4 wave 2, Audit U05a | Closed at Gate D (P5): each example is explained where it stands. |
| C3 and C34: move PyCharm picture, two sentences and exercises between chapters. | Phase 4 wave 2, BLUEPRINT G03 and G04 | Closed at Gate D (P5): moving items would lose reader progress for little gain. |
| `layers`, `handshake`, `dns` and `http` labs stand in `networks` and in their protocol chapters. | Phase 4 wave 2, Audit U07 | Closed at Gate D (P5): overview first, detail later, on purpose. |
| `html/validate` holds the HTML and XML table. | Phase 4 wave 3, Audit U12 | Closed at Gate D (P5): stays in place. |
| `js-data` holds `js-basics-ex-format-a-port-table-with-padstart`. | Phase 4 wave 4, Audit U13a | Closed at Gate D (P5): stays in place to preserve reader progress. |
| `cookies` holds both cookies and tracking. | Phase 4 wave 4, Audit U13b | Closed at Gate D (P5): stays one chapter until it grows. |

## Gate A decision

Gotti approved ordinary one-off requests to the listed public services. Rule 2 applies only to sites readers practise on. This resolves the site policy notes in the backlog rows about Packet Capture, trace-url and XML. The approved public services are `developer.apple.com`, `example.com`, `api.github.com`, `github.com`, `raw.githubusercontent.com`, `captive.apple.com`, `www.apple.com`, `rdap.org`, `www.iana.org`, `stat.ripe.net` and `cloudflare.com`.
Gotti deferred deciding which open rows should become the next plan.
