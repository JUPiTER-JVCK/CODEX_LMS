# Later

Ideas recorded during the content freeze (D14) and subsequent reviews.

## Open

| Idea | Where it came from | Size | Current state |
| --- | --- | --- | --- |
| welcome has no section 'See it for real'. As an orientation chapter it may not need one. | Phase 4 wave 1, U01 | Medium |  |
| setup has no section 'See it for real'. The whole chapter happens on the reader's Mac. | Phase 4 wave 1, U01 | Medium |  |
| `computers` and `zsh-basics` have no section "See it for real". | Phase 4 wave 1, U02b | Medium |  |
| `computers`: two or three conversions with pencil and paper; since the Python exercises moved, no exercise on binary numbers is left. | Phase 4 wave 1, U02b, audit U02a | Small |  |
| `computers/numbers`: a small lab for byte order, the only idea of the chapter without one. | Phase 4 wave 1, U02b, audit U02a | Medium |  |
| `zsh-basics`: missions for its practice terminal; `files` and `pipes` have them. | Phase 4 wave 1, U02b, audit U02a | Medium |  |
| `pipes` and `text` have no "See it for real" section. | Phase 4 wave 1, U02c | Medium |  |
| `scripting`: an exercise that turns `triage.zsh` from `pipes` into a tool with options, as `pipes` promises. | Phase 4 wave 1, U02c | Medium |  |
| Missing in `src/sim.js`: here-documents, `>\|`, `find -print0`, `$pipestatus`, and any effect of `setopt pipefail` and `NO_CLOBBER`; the commands `join`, `fold`, `fmt`, `jq`, `xxd`, `base64`, `rg`, `fzf`. When one is mended, the paragraphs in `pipes/sim` and `text/sim` have to follow. | Phase 4 wave 1, U02c, second reader | Large | See `test/sim_options.js` for the option cases already fixed. |
| `scripting` and `system` have no "See it for real" section, and `system` has no practice terminal. | Phase 4 wave 1, U02d, audit U02b | Medium | `system` now has a process simulator. The proposed real-world sections and a general practice terminal are still open. |
| The hints of seven missions (code-3-pick, code-3-wall, code-4-corridor, code-4-trail, code-5-there-back, code-5-walk, code-5-return) give most of the solution in code. Decide whether a hint should stop earlier. | Phase 4 wave 1, U03b, old branch | Medium |  |
| The exercises are fixed to one language: code-6-ex-evens, code-7-ex-total and code-9-ex-drain are JavaScript only. A reader who chose Python alone meets one JavaScript exercise per chapter. A version in both languages would keep the promise of code-hello. | Phase 4 wave 1, U03c, U03 audit, carried over | Medium |  |
| code-lists, code-dicts and code-objects have no 'See it for real'. | Phase 4 wave 1, U03c, STYLE.md, the shape of a chapter | Medium |  |
| code-debug and code-capstone have no "See it for real". An idea for code-debug: read a real error message from a program of the reader's own. | Phase 4 wave 1, U03d, shape in STYLE.md | Medium |  |
| `thinking` has no "See it for real" section. A candidate: time `sort`, `uniq` and a set on a large log on the student's own Mac. | Phase 4 wave 1, U04, chapter shape | Medium |  |
| `thinking/structures`: a small lab for breadth-first search. Text and program are all there is. | Phase 4 wave 1, Audit U04 | Medium |  |
| Lab `ghactions` shows Node 22 and 24 with the jobs lint, test and package, the workflow above it Node 24 and 26 with one job `check`. The text says now that the lab follows a different workflow; giving both the same jobs would be better. | Phase 4 wave 1, Audit U04 | Medium |  |
| py-start, py-basics, py-flow and py-data still use addresses, ports and masks as the familiar examples. Networking now comes later. | Phase 4 wave 2, Audit U05a | Large |  |
| The mask anatomy in py-basics/operators is the same one computers/numbers has. Phase 4 moves nothing between chapters. | Phase 4 wave 2, Audit U05a | Small |  |
| C3 would move the PyCharm picture, two sentences and setup-ex-one-python-file-two-ways. C34 would move three exercises into py-basics and py-data. | Phase 4 wave 2, BLUEPRINT G03 and G04 | Large |  |
| py-files has no Common mistakes and no See it for real. | Phase 4 wave 2, U05b | Medium |  |
| algorithms/graphs holds order, shortest paths, spanning trees and flow under one heading. | Phase 4 wave 2, Audit U06 | Small |  |
| The labs layers, handshake, dns and http each stand in networks and again in the chapter about that protocol. | Phase 4 wave 2, Audit U07 | Large |  |
| wireshark/tls: a small HTTPS server the student can start without crypto-pki. The Python run is now labelled as a recording. | Phase 4 wave 3, Audit U09 | Medium |  |
| ssh/how: the lab SSH transport from sec-identity/ssh would help here. Not moved. | Phase 4 wave 3, Audit U10 | Medium |  |
| stats: one lab for power with a slider up to 5,000 trials. | Phase 4 wave 3, Audit U11 | Small | The lab demonstrates power now. Its slider stops at 1,000 trials. |
| html/validate: the HTML and XML table still stands here. Phase 4 moves nothing between chapters. | Phase 4 wave 3, Audit U12 | Small |  |
| css stays one chapter of 205 minutes. A later cut before display is proposed and was not done. | Phase 4 wave 3, U12 | Large |  |
| js-data still holds js-basics-ex-format-a-port-table-with-padstart. Audit S4 said that exercise stays in js-basics. Phase 4 moves nothing between chapters. | Phase 4 wave 4, Audit U13a | Small |  |
| js-data checkpoint has two questions. The audit said two questions are few, and any more would be new text. | Phase 4 wave 4, Audit U13a | Small |  |
| cookies holds two subjects, the cookie and tracking. If it ever grows, the cut is before learn. | Phase 4 wave 4, Audit U13b | Large |  |
| A short section on service workers and offline pages. The lab in dom/storage is the only place in the book that shows them. | Phase 4 wave 4, Audit U13b | Medium | `#dom/storage` introduces service workers and caching. A dedicated offline-page section remains open. |
| node/practice has two exercises and none on modules, files or npm. | Phase 4 wave 4, Audit U14a | Medium |  |
| ml-linear has one exercise and no project. | Phase 4 wave 4, Audit U16 | Large | The chapter now has five exercises. A project remains open. |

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

## Dropped

| Idea | Where it came from | Decision |
| --- | --- | --- |
| `code-lists`, `code-dicts` and `code-objects` have no section 'Common mistakes'. Material for one, tried with Python 3.12 and Node 22, stands in docs/restructure/changes/U03c.md: words borrowed from the other language, `for k, v in d` without .items(), for ... of on an object, a method without self, a class called without new. | Phase 4 wave 1, U03c, The old branch had such sections; ruling for wave 1: none is invented | Wave 1 ruling deferred new Common mistakes sections. |
| vpn and routing have no Common mistakes section. None was invented. | Phase 4 wave 3, U10a | Wave 1 ruling deferred new Common mistakes sections. |
| troubleshoot has no section Common mistakes. None was invented. | Phase 4 wave 3, U10b | Wave 1 ruling deferred new Common mistakes sections. |
| No chapter in U11 had a Common mistakes section, and none was invented. | Phase 4 wave 3, U11 | Wave 1 ruling deferred new Common mistakes sections. |
| xml stays one chapter of 190 minutes. Gotti chose that on 24 December 2026. | Phase 4 wave 4, U14a | Gotti decided on 24 December 2026 to keep XML in one chapter. |
| dom stays one chapter. Gotti chose that on 24 December 2026. On 25 December 2026 the stated time was put back to 205 minutes, matching the formula. | Phase 4 wave 4, U13b | Gotti decided on 24 December 2026 to keep The DOM in one chapter. |

## Gate A decision

Gotti approved ordinary one-off requests to the listed public services. Rule 2 applies only to sites readers practise on. This resolves the site policy notes in the backlog rows about Packet Capture, trace-url and XML. The approved public services are `developer.apple.com`, `example.com`, `api.github.com`, `github.com`, `raw.githubusercontent.com`, `captive.apple.com`, `www.apple.com`, `rdap.org`, `www.iana.org`, `stat.ripe.net` and `cloudflare.com`.
Gotti deferred deciding which open rows should become the next plan.
