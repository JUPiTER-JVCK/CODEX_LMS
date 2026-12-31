# CODEX_LMS: From Course to Textbook (version 2)

> **Status:** finished, released in v2.4.3 (PR #83) on 25 December 2026. The state of all plans is in [docs/README.md](../README.md).
> Boxes were not all ticked during the work; the release is the record.

> **For agentic workers:** save this file in the repo as `docs/restructure/PLAN.md` before anything else. It replaces the first version completely. Work through it with the skills and agents named in [section 6](#6-working-with-parallel-agents). Steps use checkboxes for tracking. **Stop at every gate and wait for Gotti's answer in chat.**

**Goal:** Review every chapter and section of CODEX_LMS, then reorder, consolidate and edit the book so that it reads like one college textbook. No exercise, lab, warning or saved progress is lost, and everything that points at the book (links, contents, README, wiki, apps, tests) matches it at the end.

**How:** The order of the book is data (`data/parts.json` and `data/placements.json`), so chapters move first without touching their text. Repeated explanations are then merged so that each concept has one home. The common chapter shape and the line edit come last, once nothing moves any more. Wherever chapters do not depend on each other, several agents work at the same time.

**Tools involved:** Python 3.12 chapter sources and build scripts, plain JavaScript reader (`src/engine.js`), Node 20.19+ terminal reader, SwiftUI app, Playwright tests, Claude Code subagents and worktrees.

**Written against:** `main` at `2cefb87` (22 December 2026): 15 parts, 187 chapters, 2,006 main sections, 916 command cards, 921 practice items.

```
 PHASE 0  Safety net and tools       1 agent
    |
 PHASE 1  Review all 187 chapters    up to 16 agents    --> GATE 1  blueprint
    |
 PHASE 2  Reorder, then features     1, then 4 agents   --> GATE 2  contents page, between the two
    |
 PHASE 3  30 merges and 4 splits     up to 6 agents     --> GATE 3  after the first merge
    |
 PHASE 4  Shape and edit together    up to 6 editors    --> GATE 4  after three chapters
    |
 PHASE 5  Make everything match      5 agents
    |
 PHASE 6  Release                    3 agents           --> GATE 5  final read
```

## Contents

1. [What is wrong today](#1-what-is-wrong-today)
2. [Decisions already made](#2-decisions-already-made)
3. [Rules for every phase](#3-rules-for-every-phase)
4. [Target order](#4-target-order)
5. [Consolidation map](#5-consolidation-map)
6. [Working with parallel agents](#6-working-with-parallel-agents)
7. [What must match the book](#7-what-must-match-the-book)
8. [Phase 0: Safety net and tools](#phase-0-safety-net-and-tools)
9. [Phase 1: Review every chapter](#phase-1-review-every-chapter)
10. [Phase 2: Reorder](#phase-2-reorder)
11. [Phase 3: Consolidate](#phase-3-consolidate)
12. [Phase 4: Shape and edit](#phase-4-shape-and-edit)
13. [Phase 5: Make everything match](#phase-5-make-everything-match)
14. [Phase 6: Release](#phase-6-release)
15. [After the release](#after-the-release)
16. [Traps found while testing](#traps-found-while-testing)
17. [Appendix: Agent definitions](#appendix-agent-definitions)

---

## 1. What is wrong today

These were measured on the built book, not judged from the titles.

| Problem | Evidence |
| --- | --- |
| **Programming is used before it is taught.** | 44 runnable Python blocks and 22 Python exercises come before the first programming chapter (`code-hello`, chapter 016). |
| **Wireless comes 65 chapters before the cryptography it depends on.** | `ble`, `lowpower`, `lora` and `wltest` (041 to 044) work with AES, nonces and replay protection. AES and nonces are taught in `crypto-symmetric` (109), replay protection in `ipsec` (117). |
| **Related chapters are far apart.** | Wireless is split between Networking (040 to 044) and RF (128 to 137). Programming is split by 19 networking chapters. Machine learning and AI are separated by web and servers. |
| **The same thing is explained in several places.** | 234 glossary terms are defined in more than one chapter, 55 of them in three or more. "Exit status" is defined in eight. |
| **There are two books in one.** | The 43 older chapters are long and full of command cards. The 144 newer ones are mostly short and lab-driven. Their section order, headings and spelling differ. |
| **Study times cannot be compared.** | `thinking` has about 9,000 words, counting code and exercises, and states 50 minutes. `structures` has about 2,200 and states 105. |
| **Reference material interrupts the teaching.** | 637 of 916 command cards sit in runs of three or more. `py-basics` has 43 in a row. |
| **Some headings hide the topic.** | "“See above”" is LZ77 compression. "One step back" is the saga pattern. "No" is blocklist matching. A student cannot find these in the contents. |
| **The course does not lead to the projects.** | 16 of the 27 are not mentioned in any course chapter: 5 Field Projects (P05, P08, P11, P12, P13) and 11 build projects (all except B07, B09 and B14). |
| **The glossary heading is empty in the browser.** | 145 chapters have a "Glossary" heading, but the web reader never prints the chapter's terms there. The terminal reader does. |

Two things are healthy today and must stay so: none of the 1,730 links between chapters is broken, and saved progress is stored under IDs that do not depend on the order.

The main problem is order and repetition, not the number of chapters. Only three chapters should disappear. Most of the consolidation happens between sections.

## 2. Decisions already made

Change any of these at Gate 1. After that they are fixed.

Note, 28 December 2026: D7 is replaced. `docs/media/PLAN.md`, decision 1, lets agents write `hardware`.

| # | Decision | Reason |
| --- | --- | --- |
| D1 | The book ends with **189 chapters in 18 parts**. Three chapters are absorbed, four are split, one empty chapter is added (D7), and 30 merges move or trim sections. | Many short chapters are lab-heavy and already take 85 to 120 minutes. Merging them would create three-hour chapters. |
| D2 | The order is **Programming, then Data Representation and Algorithms, then Hardware and Operating Systems, then Networking.** | It is the usual order of a computer science degree. Operating systems are built from queues, heaps, trees and tables, and the exercises in `machine` and `os-internals` are written in Python. |
| D3 | The six machine-learning chapters leave Data and become a part of their own, directly before AI Engineering. `opencv` comes before `ml-neural`. | Linear models, then neural networks, then transformers is one line of argument. `opencv` teaches filters by hand, then the network learns them. |
| D4 | The iTERMiNAL HTTP client chapter (`httpclient`) moves from Web Development to Field Projects and is split in two (S2). | It is a manual for one tool, the Field Projects are where that tool is used, and it is the longest chapter in the book. |
| D5 | Cryptography becomes its own part, before Defensive Security. `sec-privacy` belongs to it. | Security would otherwise have 23 chapters, and Wireless needs the cryptography first. `sec-privacy` is about encrypted messengers and Tor. |
| D6 | **Projects, terminal projects and wireless can be found in two places.** Each keeps its own part and is also listed under the subject it belongs to. The iTERMiNAL Field Projects become a part of their own. | Gotti wants to work on them alone and also meet them where they fit. The chapter exists once, so progress, links and numbers stay the same everywhere. |
| D7 | A new chapter `hardware`, "Hardware", stands between `machine` and `os-internals`. **It stays empty. Gotti writes it later.** | How a processor works, then the real parts, then the software that shares them. |
| D8 | Each part covers one subject. Python is a section of Programming, and all of Networking stays together. | A student should recognise each part as one course. |
| D9 | `scripting` stays in the shell part, between `text` and `system`. | Its introduction says the programming part comes "right after", `system` builds on it, and several Bit chapters say the reader has already met it. |
| D10 | Parts in the web sidebar can be opened and closed. | With the double listings the sidebar would show more than 220 rows at once. |
| D11 | Two chapters get a title that names their topic: `code-hello` "Meet Bit: Your First Program" and `fixes` "Common Mac Errors and Fixes". Nine more are renamed when a merge or split changes what they cover (C1, C5, C6, C7, C13, C15, C16, S1, S2). | The contents list is how students find things. |
| D12 | British spelling throughout. | It already leads 735 to 192 in a sample of 13 word families. |
| D13 | **The 259 warning boxes stay word for word**: 72 `danger`, 87 `warn` and 100 `gotcha` callouts. Any change to their text needs Gotti's approval first. | A softened warning is the most expensive mistake an edit can make. |
| D14 | **Content freeze.** No new chapters and no rewrites on `main` until the release. Urgent fixes are allowed and are copied to `restructure/v2` the same day. New ideas go into `docs/restructure/later.md`. | `main` had 25 commits on 22 December alone. Without a freeze the two versions drift apart. |
| D15 | **Shape and line edit happen in one pass** per part, not two. | The summary of a chapter should be written from its final text, and every chapter is opened once instead of twice. |
| D16 | **Several agents work in parallel**, one lead agent merges. See section 6. | The chapters are separate files, so most of the reading and editing does not depend on other chapters. |

**How the book grows from here:** a part covers one subject. Size alone is no reason to split it, because sections divide a large part and the sidebar can close it. Split a part when it covers two subjects. Links and progress do not contain the part, so a later split breaks nothing.

**Not part of this plan:** new topics (D7 only reserves a place, and [After the release](#after-the-release) lists nine more), new labs, terminal versions of labs, a visual redesign beyond D6, D10 and Task 4.1, new iTERMiNAL features, a bibliography, or retraining the small language model.

## 3. Rules for every phase

1. **Nothing disappears silently.** Every exercise, checkpoint, project, card, lab, code block and table of the baseline is in the new book or in `docs/restructure/ledger.csv` with a reason.
2. **IDs are permanent.** Chapter, heading, exercise, checkpoint, project, mission, puzzle and card IDs keep their value when their content moves. `hack-identity-ex-mfa` keeps that name inside `sec-identity`. Readers' progress is stored under these IDs. The one exception: if a moved heading's ID already exists in its new chapter (`real`, `practice`), give the moved heading a new ID and a redirect.
3. **One concept, one home.** The home explains it. Every other chapter gets at most two sentences and a link.
4. **These are not duplicates:** the gentle version in the Bit chapters and the full version in the Python chapters; an attack and its defence, unless the mechanism itself is explained twice; an entry in Reference.
5. **Moving and rewriting are separate commits.** Prefix commits with `[audit]`, `[move]`, `[merge]`, `[shape]`, `[edit]`, `[match]` or `[tool]`.
6. **Chapters take 45 to 200 minutes** (180 until Gotti raised it on 27 December 2026), measured with the one formula from Phase 1. Orientation, project and Reference chapters are exempt. If a merge would exceed that, propose a split at the gate.
7. **Suspected factual errors go to `docs/restructure/errata.md`.** Do not correct them inside a move or merge.
8. **Practice sites:** only `badssl.com` and `toscrape.com`, each with its local fallback.
9. **One integration pull request at a time**, into `restructure/v2`, opened by the lead. Never commit to `main`.
10. **Warning boxes are locked (D13).** Only three things may change without asking: the target of a link, the title inside a link, and the place where the box stands. Everything else goes into `docs/restructure/locked-changes.md` and waits for Gotti.
11. **Whoever changes something updates what points at it, in the same commit.** Phase 5 checks this. It is not the place to start doing it.
12. **Whoever writes a text does not approve it.** Every merged or edited section is compared with its old version by a different agent.

## 4. Target order

Within a part, chapters appear in the order listed. † marks a chapter that Phase 3 absorbs. Until then it keeps the position shown here. ‡ marks the new, empty chapter. § marks a chapter that Phase 3 creates by a split.

| Part | ID | Title | Chapters | Order |
| ---: | --- | --- | ---: | --- |
| 1 | `start` | Start here | 2 | `welcome`, `setup` |
| 2 | `zsh` | Computers and the Command Line | 7 | `computers`, `zsh-basics`, `files`, `pipes`, `text`, `scripting`, `system` |
| 3 | `code` | Programming | 20 | **First programs:** `code-hello`, `code-vars`, `code-decide`, `code-loops`, `code-funcs`, `code-lists`, `code-dicts`, `code-debug`, `code-objects`, `code-capstone`<br>**Working like a programmer:** `thinking`, `github`<br>**Python:** `py-start`, `py-basics`, `py-flow`, `py-data`, `py-files`, `py-errors`, `py-modules`, `py-oop` |
| 4 | `algo` | Data Representation and Algorithms | 4 | **Data structures and algorithms:** `structures`, `algorithms`<br>**Representing data:** `formats`, `codes` |
| 5 | `found` | Hardware and Operating Systems | 3 | `machine`, `hardware`‡, `os-internals` |
| 6 | `net` | Networking | 17 | **How networks work:** `networks`, `addressing`, `net-local`, `net-reach`<br>**Transport, names and the web:** `ports`, `tcp`, `dns`, `http`, `webproto`<br>**Seeing traffic:** `capture`, `wireshark`, `nmap`<br>**Connecting networks:** `ssh`, `vpn`, `routing`<br>**Putting it to work:** `troubleshoot`, `py-net` |
| 7 | `data` | Databases and Data Analysis | 9 | **Tables and databases:** `csv`, `sql`, `sql-analytics`, `db-engine`, `db-tx`<br>**Analysis:** `stats`, `datascience`, `datamining`, `data-stream` |
| 8 | `web` | Web Development | 15 | **The page:** `web-intro`, `html`, `css`<br>**JavaScript and the browser:** `js-basics`, `js-data`§, `js-deeper`, `devtools`, `dom`, `cookies`<br>**Data and services:** `xml`, `node`, `node-servers`§, `apis`<br>**Larger front ends:** `typescript`, `react` |
| 9 | `srv` | Servers and Cloud | 6 | **Running services:** `servers`, `containers`, `cloud`, `terraform`<br>**Systems at scale:** `distributed`, `reliability` |
| 10 | `mlearn` | Machine Learning | 6 | `ml`, `ml-linear`, `ml-trees`, `ml-unsup`, `opencv`, `ml-neural` |
| 11 | `ai` | AI Engineering | 13 | **Large models:** `ai-foundations`, `ai-transformer`, `ai-train`, `ai-inference`, `ai-images`<br>**Building with models:** `ai-apis`, `ai-context`, `ai-rag`, `ai-agents`, `ai-mcp`, `ai-systems`<br>**Quality and safety:** `ai-evals`, `ai-security` |
| 12 | `cry` | Cryptography | 13 | **Foundations:** `crypto`, `crypto-classical`<br>**Algorithms:** `crypto-hashing`, `crypto-collisions`, `crypto-symmetric`, `crypto-asymmetric`, `crypto-signatures`<br>**Protocols:** `crypto-pki`, `tls`, `ipsec`, `sec-privacy`<br>**Further topics:** `crypto-modern`, `blockchain` |
| 13 | `sec` | Defensive Security | 11 | **Planning:** `sec-threat`, `netsec`, `sec-identity`, `sec-access`§<br>**Systems and applications:** `sec-web`, `sec-memory`, `sec-sandbox`, `sec-supply`, `sec-files`<br>**Watching and responding:** `sec-detect`, `defend` |
| 14 | `rf` | Wireless and Radio | 14 | **Radio:** `rf-physics`, `sdr-basics`, `sdr-signals`, `sdr-decode`<br>**Wi-Fi:** `wifi`, `rfdev-alfa`, `rfdev-stack`, `rfdev-wifimon`<br>**Low-power networks:** `ble`, `lowpower`, `rfdev-layers`†, `lora`, `rfdev-nrf`<br>**Testing and reporting:** `wltest`, `rf-capstone` |
| 15 | `hack` | Ethical Hacking | 10 | `hack-rules`, `hack-osint`, `hack-dns`, `hack-enum`, `hack-physical`, `hack-identity`†, `hack-ssh`, `hack-spoof`, `hack-web`, `hack-priv`, `hack-modern`†, `hack-blue` |
| 16 | `field` | Field Projects (iTERMiNAL) | 16 | `itp-intro`, `httpclient`, `httpclient-explore`§, `itp-magic`, `itp-cert`, `itp-pcap`, `itp-binary`, `itp-decode`, `itp-inventory`, `itp-tunnels`, `itp-api`, `itp-extract`, `itp-triage`, `itp-site`, `itp-phone`, `itp-slow` |
| 17 | `proj` | Build Projects and Capstones | 18 | **Build projects:** `pr-map`, `pr-backup`, `pr-game`, `pr-dns`, `pr-search`, `pr-climate`, `pr-kv`, `pr-digits`, `pr-agent`, `pr-watch`, `pr-ca`, `pr-siem`, `pr-poster`, `pr-chat`, `pr-ship`<br>**Capstones and next steps:** `capstone`, `web-capstone`, `next` |
| 18 | `ref` | Reference | 5 | `cheats`, `cisco`, `wireshark-ref`, `posters`, `fixes` |

**Numbers:** the book counts from 000 (`welcome`). The finished book runs from 000 to 188. A list that starts at 1 shows every chapter one higher.

This order was built on a scratch copy: all 187 chapters and the empty `hardware` chapter were placed, the link test reported 0 problems, and a reader with everything ticked still saw 1,343 of 1,343 items done. Of the 21 browser suites, 19 passed. The other two, `artviz` and `httpclientviz`, failed at places listed in Task 2.2. The merges and splits of Phase 3 were not tried.

| Measure | Today | After reorder |
| --- | ---: | ---: |
| Python exercises before the first programming chapter | 22 | 4 |
| Runnable Python blocks before it | 44 | 11 |
| Chapters that lean on AES before it is taught | 6 | 2 |
| Chapters that lean on nonces before they are taught | 6 | 2 |
| Chapters that lean on replay protection before it is taught | 5 | 1 |
| Chapters that lean on certificates before they are taught | 16 | 13 |

"Lean on" means the term appears at least three times in the text. The two that remain for AES and nonces are the introductory cryptography chapters. Certificates barely improve, because networking needs them early. Merge C7 handles that.

## 5. Consolidation map

`chapter/section` is the route in the reader. "Stays behind" is all that may remain in the old place. Phase 1 may add, change or reject rows, with a reason.

| # | Concept | Home | Moves in | Stays behind |
| --- | --- | --- | --- | --- |
| C1 | Git | `github`, retitled "Git and GitHub" | `thinking/git` as the opening half | One paragraph in `thinking`. `thinking/editors` goes to `files`. |
| C2 | Environment, PATH, exit status | `zsh-basics/env`, `zsh-basics/resolve`, `pipes/control` | `computers/env`, `computers/exit` | One paragraph each in `computers` |
| C3 | Python environments and PyCharm | `py-start` | `setup/pycharm`, the everyday half of `py-modules/pycharm` | `setup` only installs Python. `py-modules/venv` covers pinning and packaging. |
| C4 | ARP, DHCP, routes, lookups | Concepts in `networks`, commands in `net-local` and `dns` | Command walk-throughs and "(intro)" cards from `networks` | `networks` is concepts and pictures only |
| C5 | Port scanning | `nmap` | `ports/nmap`, `ports/ethics`, `ports/footprint` | `ports` ends with sockets and `nc`. Retitle it "Ports and Sockets". |
| C6 | Wireshark and tshark | `wireshark` | `capture/wireshark` | `capture` is `tcpdump`, capture filters and files. Retitle it "Packet Capture with tcpdump". |
| C7 | TLS and certificates | `tls` and `crypto-pki` | Certificate anatomy and `openssl` cards from `http/tls` | `networks/web` becomes a one-page primer on keys and certificates. `ssh`, `vpn`, `http`, `nmap` and `servers` link to it on first use. Retitle `http` "HTTP". |
| C8 | HTTP methods, status codes, timing | `http` | Repeated tables from `web-intro/request`, `apis/rest`, `troubleshoot/timing` | What the browser does differently, what an API designer decides, how to read a slow result |
| C9 | IPsec | `ipsec` | `vpn/ipsec` | One paragraph and its row in the comparison |
| C10 | Containers, infrastructure as code | `containers`, `terraform` | The containers subsection of `cloud/compute`, and `cloud/iac` | One paragraph each in `cloud` |
| C11 | Long-running services | `servers/services` | The server half of `system/services` | `system` keeps what launchd is and how to inspect a job, because `scripting/schedule` and `system` both need it. `scripting/schedule` covers scheduling only. |
| C12 | Inside a language model | `ai-transformer`, `ai-inference`, `ai-rag` | `ai-foundations/attention` and `/contextual-meaning` to the first, `/gguf` to the second, `/retrieval` to the third | `ai-foundations` covers prediction, tokens, embeddings and sampling |
| C13 | Evaluating AI | `ai-evals` | `ai-systems/replay`, `/trials`, `/grader`, `/paired-review` | `ai-systems` covers runtimes, teams of agents and traces. Retitle to match. |
| C14 | Post-quantum cryptography | `crypto-modern` | `crypto-asymmetric/pqc` | Two sentences |
| C15 | Identity | `sec-identity`, retitled "Authentication", and `sec-access` (S3) | From `hack-identity`: `mfa`, `recovery` and `phishing` to the first, `fixation` and `least-priv` to the second. `hack-modern/oauth` to the second. | **`hack-identity` is absorbed.** Together the material takes about 200 minutes, so it needs both chapters. |
| C16 | Privilege in cloud and containers | `hack-priv` | `hack-modern/iam`, `/containers`, `/real`, its checkpoint and its project. `hack-modern/supply` goes to `sec-supply`. | **`hack-modern` is absorbed.** Retitle `hack-priv` "Privilege Escalation: Machines, Containers and Cloud". |
| C17 | XSS and CSRF | `sec-web` | `hack-web/xss-csrf` | A pointer in `hack-web` |
| C18 | Files with two meanings | `sec-files` | `formats/polyglots` | One paragraph in `formats` |
| C19 | BLE and 802.15.4 layers | `ble`, `lowpower` | From `rfdev-layers`: the `ble-*` sections to `ble`; the `wpan-*`, `zigbee-up`, `thread-up`, `stacks` and `diagnose` sections to `lowpower` | **`rfdev-layers` is absorbed.** `lowpower` comes close to 180 minutes, so check rule 6. |
| C20 | 802.11 frames | `wifi` | `rfdev-wifimon/machdr`, `rfdev-wifimon/tags` | `rfdev-wifimon` keeps radiotap, modes and limits |
| C21 | USB detection and drivers | `rfdev-stack` | `rfdev-alfa/usb`, `rfdev-alfa/enumeration` | `rfdev-alfa` keeps hardware, channels and country rules |
| C22 | Command cards that exist twice | The chapter that teaches the command first | `xxd`, `pmset`, `netstat`, `wdutil`, `nettop`, `whois`, `flush DNS cache`, `curl -w`, `ssh-add`, `console.log()`, and the seven cards named "(intro)" or "(first look)" | A link. `export` and `function` also appear twice but are different commands in zsh and JavaScript, so both stay. |
| C23 | Writing a report | One finding: `wltest/report`. A complete test report: `hack-blue/report`. | What `rf-capstone` and `itp-intro/report` explain in general about findings and evidence, to the first | Each keeps its own template or sample report. All links point back to a chapter the reader has had, never forward to `hack-blue`. |
| C24 | Reading a man page | `zsh-basics` | `welcome` | Two sentences and a link in `welcome` |
| C25 | Packet size (MTU) | `net-reach` | The general explanation in `vpn` | `vpn` keeps what a tunnel adds, its calculator and the symptoms |
| C26 | SSH tunnels: local, remote and dynamic forwards, agent forwarding | `ssh/tunnels` | The general explanation in `hack-ssh/pivot` and `itp-tunnels/kinds` | `hack-ssh` keeps how an attacker uses them and what the defender sees. `itp-tunnels` keeps its lab. |
| C27 | Firewalls, IDS and IPS | `netsec/firewalls`, `netsec/ids` | The general explanation in `sec-detect/firewall` and `sec-detect/ids` | `sec-detect` keeps both labs and what an alarm costs |
| C28 | Thinking in threats | `sec-threat` | The general half of `defend/threats` | `defend` keeps the table of attack stages for a Mac and a server |
| C29 | Triage and incident response | `defend/triage`, `defend/ir` | `sec-detect/triage` | One paragraph in `sec-detect` that leads there |
| C30 | A method for debugging | `code-debug` (gentle), `py-errors/loop` (full) | `thinking/debugging` | One paragraph in `thinking` |

Exercises, checkpoints and projects follow the section they practise and keep their IDs.

**Splits**

| # | Chapter | Keeps | New chapter gets |
| --- | --- | --- | --- |
| S1 | `node`, retitled "Node.js Fundamentals" | `what`, `install`, `process`, `modules`, `fs`, `streams`, `child`, `npm`, `debug` | `node-servers`, "Building Servers with Node": `http-server`, `express`, `env`, `cors`, `testing`, `node-modern-runtime` |
| S2 | `httpclient`, retitled "Web Studio: Requests" | `why`, `rules`, `request`, `collections`, `connection`, `reference` | `httpclient-explore`, "Web Studio: Site Explorer and Host Lookup": `extract`, `explore`, `lookup`, `workflows` |
| S3 | `sec-identity`, retitled "Authentication" | `factors`, `totp`, `passkeys`, `kerberos`, `ssh` | `sec-access`, "Authorisation and Sessions": `oauth`, `authorisation`, `sessions` |
| S4 | `js-basics` | `where`, `syntax`, `types`, `variables`, `operators`, `truthiness`, `strings`, `numbers`, `control`, `functions`, `python` | `js-data`, "JavaScript Data: Arrays, Objects and JSON": `arrays`, `objects`, `json`, `dates` |

`js-basics` is on this list because it would be the longest chapter of the book once `node` and `httpclient` are split: about 18,000 words with code and exercises, 3,100 of them on arrays alone.

## 6. Working with parallel agents

### Who does what

```
                              Gotti
                                |  gates, locked warnings, errata
                                v
                  +---------------------------+
                  |  LEAD (main session)      |   the only one who
                  |  restructure/v2           |   - edits shared files
                  +---------------------------+   - builds dist/
                    |        |        |           - merges and opens pull requests
          +---------+        |        +---------+
          v                  v                  v
   +-------------+    +-------------+    +-------------+
   | unit agent  |    | unit agent  |    | unit agent  |   one worktree and one branch each,
   | unit/U05    |    | unit/U06    |    | unit/U07    |   only the chapters of its unit
   +-------------+    +-------------+    +-------------+
          |                  |                  |
          v                  v                  v
   +---------------------------------------------------+
   |  second readers: compare old and new text,        |   read only, never the author
   |  report lost, changed and added claims            |
   +---------------------------------------------------+
```

| Phase | Work in parallel | Agents at once | Must stay in sequence |
| --- | --- | ---: | --- |
| 0 | Nothing | 1 | Tools come before everything else |
| 1 | One reviewer per work unit, then one sceptic per proposed move, merge or drop | up to 16 | The blueprint, written by the lead |
| 2 | After Gate 2: web reader, terminal reader, Apple app and transitions | 4 | Reorder and build first |
| 3 | 19 independent merge groups | up to 6 | The pilot first, cards and glossary last |
| 4 | One editor and one second reader per work unit | up to 6 editors | The pilot first. Waves follow the reading order. |
| 5 | Links, documents, progress, readers, stale wording | 5 | The final run of all checks |
| 6 | Three fresh readers | 3 | Release |

Start with a small number, look at the result, then widen. Read-only agents can run in larger numbers than editing agents, because the lead has to check every edit.

### Work units

Phases 1 and 4 use the same 26 units. No chapter is in two units, so two agents never edit the same chapter. The size counts today's words including code and exercises.

| Unit | Chapters | Size | Unit | Chapters | Size |
| --- | --- | ---: | --- | --- | ---: |
| U01 | Part 1 | 11,000 | U14 | Web: Data and services, Larger front ends | 43,000 |
| U02 | Part 2 | 65,000 | U15 | Part 9 | 24,000 |
| U03 | Programming: First programs | 31,000 | U16 | Part 10 | 16,000 |
| U04 | Programming: Working like a programmer | 13,000 | U17 | Part 11 | 36,000 |
| U05 | Programming: Python | 79,000 | U18 | Cryptography: Foundations, Algorithms | 39,000 |
| U06 | Parts 4 and 5 | 27,000 | U19 | Cryptography: Protocols, Further topics | 27,000 |
| U07 | Networking: How networks work | 34,000 | U20 | Part 13 | 25,000 |
| U08 | Networking: Transport, names and the web | 31,000 | U21 | Wireless: Radio, Wi-Fi | 51,000 |
| U09 | Networking: Seeing traffic | 28,000 | U22 | Wireless: Low-power networks, Testing | 46,000 |
| U10 | Networking: Connecting networks, Putting it to work | 41,000 | U23 | Part 15 | 47,000 |
| U11 | Part 7 | 28,000 | U24 | Part 16 | 53,000 |
| U12 | Web: The page | 36,000 | U25 | Part 17 | 59,000 |
| U13 | Web: JavaScript and the browser | 70,000 | U26 | Part 18 | 34,000 |

An editor takes at most about 40,000 words. Divide larger units between two or three editors in reading order. The commit message names the unit.

### Files only the lead changes

`data/parts.json`, `data/placements.json`, `data/redirects.json`, `data/part_openers.json`, everything in `dist/`, the generated tables in `README.md` and `docs/wiki/`, `docs/restructure/ledger.csv`, `CLAUDE.md`, `src/engine.js`, `src/style.css`.

A unit agent that needs a change there writes it into its own file, `docs/restructure/notes/UNIT.json`: ledger rows, redirects, entries to move under `add` and `art`, new owners of glossary terms, questions. The lead applies the notes when merging. `python3.12 tools/restructure.py unit-check BRANCH` refuses a unit branch that touches a chapter of another unit or a shared file.

### Settings that make this safe

- [ ] `.claude/settings.json`: worktrees branch from the lead's current commit. **Without this they start from `main`, and every agent edits the old book.** The lead has `restructure/v2` checked out and committed before it starts agents.

  ```json
  { "worktree": { "baseRef": "head" } }
  ```

- [ ] `.gitignore`: add `.claude/worktrees/`.
- [ ] Every unit agent begins with these three steps and stops if one fails: check that `git merge-base --is-ancestor COMMIT HEAD` succeeds for the commit the lead names; run `python3.12 tools/chapters.py`, because `data/new/` is ignored by git and missing in a fresh worktree; create its branch `unit/NN`.
- [ ] A unit agent commits chapter sources and its notes file, nothing else. A local build changes `dist/`; it runs `git checkout -- dist` before committing.
- [ ] Browser tests in a worktree use their own port (Task 0.4).

### Which tool for which job

| Job | Use |
| --- | --- |
| Anything a script can decide: links, IDs, counts, spelling, lost numbers | A script, not an agent |
| Same step over many chapters (Phases 1 and 4) | A Claude Code workflow or subagents from `.claude/agents/`. Try it on one unit, look at the result, then run the rest. |
| Different jobs side by side (Phases 2, 3 and 5) | Subagents in worktrees |
| Following this plan | `superpowers:subagent-driven-development` and `superpowers:dispatching-parallel-agents` for the parallel phases, `superpowers:executing-plans` for the others |
| New tools and reader features | `superpowers:test-driven-development` |
| Before saying that something is done | `superpowers:verification-before-completion` |

If the Superpowers plugin is not installed, follow the steps in this file. A workflow cannot stop to ask Gotti a question, so a gate always lies between two runs, never inside one.

**Models and effort:** Opus at effort `high` for the lead, merging, editing and second reading. Inventories, link checks and table updates can run on Sonnet at `medium`. Do not switch on ultracode for the whole session: it turns every task into a large run.

**Pull requests:** units and groups are merged in batches, which comes to about 20 pull requests. One for each part and phase would have been about 60.

**Usage:** parallel agents finish sooner but do not use less. They reach a usage limit faster than one agent would. Commit after every unit, so that an interrupted run continues at the next unit instead of starting again.

Reference: [subagents](https://code.claude.com/docs/en/sub-agents), [worktrees](https://code.claude.com/docs/en/worktrees), [workflows](https://code.claude.com/docs/en/workflows).

## 7. What must match the book

Everything below names a chapter, a title, a number or an address. **`python3.12 tools/consistency.py` checks all rows marked "script" in one run** and is part of CI from Phase 2 on. The other rows are read by an agent in Phase 5.

| # | What | Size today | Check | How |
| --- | --- | --- | --- | --- |
| M1 | Links between chapters | 1,730, of which 196 lead to a section. None is broken. | Every target exists | script (`test/links.py`) |
| M2 | Link texts | 554 links use the full chapter title as their text | The text is the current title | script. `consistency.py --fix` rewrites them after a retitle. |
| M3 | Chapter addresses outside the chapters | 858 in 31 files: wiki, README, tools, tests, `src/`, `labs/` | Every route and section exists. Today's link test does not look at most of these files. | script |
| M4 | Old addresses | 5,898 places in the baseline: chapters, headings, cards, labs, exercises | Each one opens the same content, directly or by redirect | script plus browser |
| M5 | Links that change direction | 28 links in 19 chapters point back today and forward after the reorder | The sentence is still true. Known false: `thinking` to `networks`, `structures` and `algorithms` to `routing`, `ai-train` to `ai-evals`. | script lists, agent fixes |
| M6 | Words about position | 138 phrases such as "next chapter" and "this part", about 50 old part names, 115 phrases such as "you saw" and "you built" | Name and link instead of a position, and the claim is true | script lists, agent fixes |
| M7 | Websites | 210 addresses on 124 sites | Each one answers and still shows what the text says | `test/links.py --outside`, then a look at every address that fails |
| M8 | Links into the repository, sample files, downloads | All `blob/main` and `tree/main` addresses, files under `labs/` and `docker/` | The file exists | script |
| M9 | Saved progress | 1,343 keys for the 921 practice items, because every project step has its own; 36 terminal missions (`m:`); 29 Bit puzzles (`bg:`); last page, values, theme | An old saved state shows everything as done, in all three readers | script plus browser |
| M10 | Progress shown on the page | Total in the sidebar, ticks per chapter, Contents, Practice Hub, terminal reader, Mac app | All show the same numbers, and a chapter listed twice counts once | browser test |
| M11 | Contents | `dist/toc.json`, sidebar, Contents page, previous and next, terminal list, app list, README table, wiki chapter list, Welcome map | All show the same chapters, order, numbers, titles and parts | script |
| M12 | Glossary, Command Atlas, Practice Hub, search | About 1,650 terms, 916 cards, 921 practice items | Each entry leads to the chapter that explains it. Nothing is missing or doubled. | script |
| M13 | Study times, levels, goals, "Before this chapter" | 189 chapters | They describe the text that is there now. Sums per part are right. | script plus agent |
| M14 | Welcome and Where to Go From Here | Map, running threads, "Short on time?", nine tracks, "I can now" checklist | Parts, titles and order are the new ones | agent |
| M15 | README | Counts, part table with "Focus", "What to try first", "Fourteen build projects, thirteen Field Projects", build commands | Everything is true for the new book | script for counts and ranges, agent for text |
| M16 | Wiki in `docs/wiki/` | 14 pages, sidebar and footer. `sync_docs.py` writes tables in five of them, the rest is hand-written. | Every sentence is true, including the seven reading paths and the authoring guide | script for tables, agent for text |
| M17 | Pictures | Four screenshots in `docs/screenshots/`, opening pictures, posters | Screenshots show the new layout. Captions name what is there. | agent |
| M18 | Code, tests and tools that name chapters | The absorbed chapters alone appear in 11 files, for example `src/ws-9-hack-c-rules.js`, `test/hackviz.py`, `test/rf.py`, `test/rfviz.py` | No retired ID is left except in redirects and the ledger | script |
| M19 | References inside the text | "see", "as shown in", figure and lab names, names of files in exercises | The thing named exists under that name | agent |
| M20 | Outside the repository | Published wiki, release downloads, the "About" text on GitHub | Checked after the release (Task 6.3) | lead |

**Fix, do not only report.** A mismatch is repaired in the commit that caused it. What an agent finds later is repaired in the same session and listed in the pull request.

---

## Phase 0: Safety net and tools

**New files:** `CLAUDE.md`, `.claude/settings.json`, `.claude/agents/*.md`, `tools/restructure.py`, `tools/consistency.py`, `test/restructure.py`, `test/consistency.py`, `docs/restructure/{PLAN.md,baseline.json,ledger.csv,errata.md,later.md,locked-changes.md,notes/}`

### Task 0.1: Branch and clean build

- [ ] Check for unfinished work: open pull requests, and branches newer than `main`. Report them and ask before continuing if any of them touches `chapters/` or `data/`. If `main` has moved past `2cefb87`, measure sections 1 and 7 again.
- [ ] Create and push the branch `backup/pre-restructure` at the current `main`. It is the baseline and the way back, and nobody commits to it. A branch and not a tag, because a cloud session cannot push tags. Then create and push `restructure/v2`. The content freeze (D14) starts here.
- [ ] Run `npm ci`, then `python3.12 tools/chapters.py && python3.12 tools/build.py && git diff --stat`.
      Expected: no difference. If `dist/index.html` differs, read [trap 1](#traps-found-while-testing) before doing anything else.
- [ ] Write `CLAUDE.md` with section 3 of this plan, the build commands, the list of files only the lead changes, and the line "The plan is in docs/restructure/PLAN.md. Stop at every gate."

### Task 0.2: The proof that nothing is lost

Create `tools/restructure.py` on top of `build.assemble()` and `build.in_order()`:

| Command | Does |
| --- | --- |
| `snapshot [--name NAME]` | Writes `docs/restructure/baseline.json`: every practice ID, mission ID and Bit puzzle ID, the text of every exercise, card, heading route, term, and a hash of every lab (name and arguments), code block, table, callout, list and paragraph, each with its chapter. Run it on `backup/pre-restructure`, and again as `phase3` when Phase 3 is finished. |
| `read CHAPTER [--cards]` | Prints a chapter as plain text for reviewing. Cards show name and summary only, unless `--cards` is given. |
| `concepts` | Writes `docs/restructure/concepts.json`: for every glossary term, where it first appears and where it is explained, in the target order. |
| `audit` | Exits 1 and lists every main section without a verdict in `docs/restructure/audit/`. |
| `check [--phase N]` | Exits 1 and lists everything that breaks a rule for that phase. |
| `facts OLD NEW CHAPTER` | Compares two commits section by section: numbers with their units, inline code, commands, file names, addresses, link targets, and the words "only", "never", "not", "unless", "except", "must", "before" and "after". Lists what is missing and what is new. Flags a section that lost more than 10% of its words. |
| `unit-check BRANCH` | Refuses a unit branch that touches foreign chapters or shared files. |

`check` covers, from Phase 2 on:

- every baseline item is present or in the ledger (from Phase 4 on, paragraphs, lists and callouts are exempt because the edit rewrites them; `facts` and the second reader take over there)
- **the 259 locked warning boxes are unchanged, in every phase**, apart from link targets, titles inside links and their place
- the closing paragraph of each chapter links to the chapter that really comes next (Reference is exempt, and a project box after that paragraph does not count)
- every project has exactly one box in the course, and that chapter belongs to the part where the project is also listed
- no chapter is listed twice in its own part, and none in more than one other part

From Phase 3 on, also:

- every retired route has a redirect that lands on a live route

From Phase 4 on, also:

- no term is defined twice (`check --terms` runs this one alone)
- every chapter named under "Before this chapter" comes earlier in the book

`ledger.csv` has the columns `item,kind,from,to,action,reason`. `action` is `merged` or `dropped`.

- [ ] Write `test/restructure.py` first. It edits an in-memory copy of the book and asserts that `check` reports: a deleted exercise, a deleted mission, a renamed card, a changed lab argument, one changed word in a warning box, a missing redirect, a duplicate term, a wrong "next" link. It asserts that `facts` reports a changed port number, a dropped "only" and a section cut by 15%. It also asserts that an unchanged book passes.
- [ ] Run it and see it fail. Implement the tool. Run it and see it pass.
- [ ] Run `snapshot` and compare its totals with this plan: 921 practice items with 1,343 progress keys, 36 missions, 29 Bit puzzles, 916 cards, 2,006 main sections, 259 locked boxes. All IDs must be unique.
- [ ] Add `test/restructure.py` to the `classic-site` job in `.github/workflows/ci.yml`. Commit.

### Task 0.3: Give every chapter its own file

43 chapters live only in `data/book.json`, so two agents cannot edit two of them at the same time. Several scripts also insert labs and paragraphs into that file at fixed anchors and fail in CI when an anchor moves.

- [ ] Split it into `data/base/CHAPTER.json`, one file per chapter. `data/book.json` keeps `vars`, `fixtures` and `missions`.
- [ ] Add `load_base()` to `tools/build.py` and use it in every tool that reads chapters from `data/book.json`: `lint_ascii.py`, `fix_ascii.py`, `add_v3_updates.py`, and any other that `grep` finds.
- [ ] Retire `add_labs.py`, `add_figures.py`, `add_xrefs.py`, `add_formats.py`, `add_real.py`, `add_itp.py` and `add_node_v3.py`. Their output is already in the chapters. Remove their CI steps and their mentions in the wiki pages. Keep `add_hack_lab.py` and `add_v3_updates.py`, which must stop importing `add_node_v3`.
- [ ] `add_formats.py` also kept lab data equal to `chapters/samples.py`. Preserve that as a test.
- [ ] Add `BLOCKS(name)` to `chapters/lib.py`. It returns the block list stored in `data/blocks/NAME.json`, so an older section can move into a Python chapter without being retyped.
- [ ] Prove it: `dist/index.html` is byte-identical before and after this task.

### Task 0.4: Make the tests ready for several agents

- [ ] 20 test files have the port 8765 written into them. Two worktrees that test at the same time would both read the book of whichever server started first. Read the port from `CODEX_PORT`, with 8765 as the default, and let each file fail if the served `toc.json` differs from the one in its own checkout.
- [ ] In `ci.yml`, divide the 21 browser suites of `classic-site`, which run one after another today, into four parallel jobs. Give pull requests a `concurrency` group so that a newer push stops the older run.
- [ ] Create the settings of section 6 and the agents of the [appendix](#appendix-agent-definitions).
- [ ] Trial run: start two unit agents on one chapter each. Check that both worktrees contain the latest commit of `restructure/v2`, that `unit-check` accepts them, and that it refuses a branch that edits `data/placements.json`.

### Task 0.5: One command for everything that must match

- [ ] Write `test/consistency.py` first. It plants one mistake for every "script" row of section 7 (a dead route in a wiki page, an old title as link text, a wrong range in the README, a chapter missing from the terminal list, a retired ID in a test) and expects each to be found.
- [ ] Create `tools/consistency.py`. It calls the existing checks (`test/links.py`, `tools/sync_docs.py --check`, `tools/audit_phase9.py`) and adds the missing ones. `--fix` repairs what can be repaired without judgement: link texts after a retitle, generated tables, counts.
- [ ] Extend `tools/sync_docs.py`: the Field Projects page gets its table from the part `field`, and the Curriculum page gets the double listings.
- [ ] Run it on the unchanged book. It must pass before anything moves. Add it to CI and commit.
- [ ] Run `python3 test/links.py --outside` once from a computer with normal internet access. Save the result as `docs/restructure/websites-before.txt`, so that a website that was already dead is not blamed on the restructure.

---

## Phase 1: Review every chapter

Read all 187 chapters. Change nothing.

**In parallel:** one reviewer per work unit. A reviewer who starts in the middle of the book does not know what the reader has learned by then, so the lead first runs `restructure.py concepts` and gives every reviewer that list and the order of section 4.

**Output:** one file per unit, `docs/restructure/audit/UNN.md`, with this record for each chapter:

```markdown
## sec-web: The Browser's Defences
Purpose: one sentence. Would a student miss this chapter if it were gone?
Needs: http, js-basics, cookies            (at most three chapters, all earlier)
Not yet explained when it appears: term (section), ...
Repeats: section -> home of that concept (chapter/section), or "none"
Difficulty: basics | core | intermediate | advanced, and whether today's label is right
Time: stated / by the formula
Transition: does the opening follow from the chapter before it in the new order?
False after the reorder: sentences that claim the reader has already met something

| Section | Verdict | Note |
| --- | --- | --- |
| injection | keep | |
| csp | retitle | "Content Security Policy: if a script gets in anyway" |
```

**Verdicts:** `keep`, `retitle`, `trim` (name the home), `move` (name the target), `merge` (name the partner), `split`, `drop` (only with a reason).

- [ ] **Task 1.1:** Review U06 first, with one agent. Compare the record with the chapters, adjust the instructions, then start the other 25.
- [ ] **Task 1.2:** For every proposed `move`, `merge`, `split` or `drop`, a second agent reads both places and tries to refute the proposal. It is only kept if it survives.
- [ ] **Task 1.3:** Check every row of section 5 against the text in the same way. Confirm, change or reject it with a short reason. Add rows you found.
- [ ] **Task 1.4:** Propose one formula for study time (words of prose, lines of code, exercises, labs) and recalculate all chapters with it. List every chapter outside 45 to 180 minutes.
- [ ] **Task 1.5:** The lead writes `docs/restructure/BLUEPRINT.md`, at most four pages: the final order, the final consolidation map, every difference from this plan and why, the expected chapter count and study hours per part, and the questions only Gotti can answer.

> ### GATE 1
> Send Gotti the blueprint and stop. No chapter moves until he approves it. From here on the blueprint replaces sections 4 and 5.

---

## Phase 2: Reorder

The order comes first and alone, so that Gotti can judge it before anything is built on it. New features follow after the gate.

### Task 2.1: Move the chapters

Data only. The lead does this alone.

- [ ] `data/parts.json`: the 18 parts in the new order, with the IDs and titles from section 4. New IDs are `algo`, `mlearn`, `cry` and `field`. The part `py` goes away. The other IDs keep their value, also where the title changes.
- [ ] Change `py` to `code` in the sources that name it: nine chapters in `data/base/`, and `ch_py_01_structures.py` and `ch_py_02_algorithms.py`. The build checks the part in the source before it applies `placements.json` and stops at "unknown part 'py'".
- [ ] Give `code-hello` and `fixes` their new titles (D11), and run `consistency.py --fix` for the links that use the old ones.
- [ ] `data/placements.json`: give **every** chapter an entry in `move` with `part`, a `file` key that sorts correctly (`0010`, `0020`, ...) and `section: ""`. Rewrite `sections` to match. Leave `art` and `add` alone.
- Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.
- [ ] Create the placeholder `chapters/ch_found_04_hardware.py` exactly like this:

  ```python
  from lib import *

  # Placeholder. Gotti writes this chapter. Do not fill it, merge it or remove it.
  blocks = [
      P('This chapter is being written.'),
      H2('Key terms and what comes next', 'next'),
      P('Next: [Inside the Operating System](#os-internals), the program that shares this hardware among all the others.'),
  ]

  CHAPTER = chapter('hardware', 'Hardware', 'The physical parts of a computer.', 'machine', 0, [], blocks, [],
                    level='core', part='found', file='020a-hardware.gm')
  ```

  Until it has content, it is exempt from the length rule, the common chapter shape, the line edit and the fresh reader. `restructure.py check` still tests its position and its link to the next chapter.
- [ ] Run `python3.12 tools/chapters.py`, then `python3.12 tools/build.py`. The build stops if a section names chapters that are not neighbours.

### Task 2.2: Update what has the old order built in

| File | Change |
| --- | --- |
| The colours of the new parts | In the `DOM` map of `src/engine.js` and in `COLOUR` of `test/artviz.py`: `algo` and `field` take `found`, `mlearn` takes `ai`, `cry` takes `sec`. Add all four to the list in `src/style.css` line 53. In `src/art.add.css`, add `mlearn` and `cry` beside the part whose colour they share. Keep the colour `py`: command cards use it. |
| `apps/tui/src/book.ts`, `DEFAULT_PARTS` | The new list of parts |
| `tools/add_v3_updates.py` | In `OUTCOMES`, add the four new parts, remove `py`, and rewrite the outcome of every part whose content changed. Count `field` as project hours. |
| `src/ws-9-projects.js` | "Only the large ones" must include `field` |
| Welcome chapter, "The map of the book" | "Fifteen parts", the ASCII map, "Running threads" and "Short on time?" |
| `README.md`, part table | One row per part with its new title. `tools/sync_docs.py` finds rows by title and fills in the numbers. |
| `docs/wiki/AI-Engineering-and-Agents.md` | The rows of the concept table in the new chapter order. The audit compares them one by one. |
| `test/rf.py` | The list of older chapters, the RF order, and the neighbours of the RF part |
| `test/httpclientviz.py`, near line 780 | `httpclient` is now in Field Projects, between `itp-intro` and `itp-magic` |
| `apps/tui/test/core.test.ts`, line 65 | Size, order and neighbours of the RF part |
| `apple/Tests/CodexCoreTests/CodexCoreTests.swift`, lines 17 to 33 | 18 parts, the numbers around `rf-physics`, `defend` and `hack-rules`, the sections of `wifi` and `crypto`, and `itp-intro`, which no longer has a section (found by reading, not by running) |

On the scratch copy only places from this table failed: `artviz` (colours of the new parts), `httpclientviz` (it looks for the chapter in Web Development and stops there, so its later checks have not run yet), `rf.py`, `add_v3_updates.py`, and the comparison of README, wiki and Welcome with the book. The terminal tests, the Mac app and the long `examples`, `apex` and `bundle` jobs were not run.

- [ ] Run all browser tests, `npm test` and `consistency.py`. Open the pull request.

> ### GATE 2
> Send Gotti screenshots of the new Contents page. He reads through it once as a student. Fix the order now: it is cheap here and expensive later.

### Task 2.3: Repair the transitions

**After Gate 2, Tasks 2.3 to 2.5 run in parallel:** one agent for the web reader (2.4 and 2.5 share `buildNav()`, so they belong to one agent), one for the terminal reader, one for the Apple app, one for the text.

- [ ] Rewrite each closing link that names the wrong next chapter. `restructure.py check --phase 2` lists them. Write a real bridge: what this chapter leaves open, and how the next one answers it.
- [ ] Go through the lists of M5 and M6. Replace positions with names and links. Where a sentence says "you saw" or "you met", check that the reader really has.
- [ ] Old part names appear about 50 times in the text ("the Python part", "the Learn to Code part"). Replace them with the new part or section.
- [ ] The introduction of `netsec` announces "the two chapters that follow" on TLS and IPsec. They now come before it, in Cryptography.

### Task 2.4: One home, two places to find it

Every chapter keeps exactly one home: one part, one number, one page. A chapter can also be **listed** in a second part. Both entries open the same page and show the same progress.

| Also listed in | Wireless | Projects, and the chapter that ends with a box for them |
| --- | --- | --- |
| Computers and the Command Line |  | B01 `pr-backup` (box in `scripting`) |
| Data Representation and Algorithms |  | P01 `itp-magic` (box in `formats`)<br>B04 `pr-search` (box in `algorithms`)<br>B12 `pr-poster` (box in `formats`) |
| Networking | `wifi`, `ble`, `lowpower`, `lora`, under the heading "Wireless (after Cryptography)" | P03 `itp-pcap` (box in `wireshark`)<br>P07 `itp-tunnels` (box in `ssh`)<br>B03 `pr-dns` (box in `py-net`)<br>`capstone` (box in `py-net`) |
| Databases and Data Analysis |  | P12 `itp-phone` (box in `db-tx`)<br>B05 `pr-climate` (box in `stats`)<br>B06 `pr-kv` (box in `data-stream`) |
| Web Development |  | P08 `itp-api` (box in `apis`)<br>P09 `itp-extract` (box in `xml`)<br>B02 `pr-game` (box in `dom`)<br>B13 `pr-chat` (box in `dom`)<br>`web-capstone` (box in `apis`) |
| Servers and Cloud |  | P13 `itp-slow` (box in `reliability`)<br>B09 `pr-watch` (box in `reliability`)<br>B14 `pr-ship` (box in `servers`) |
| Machine Learning |  | B07 `pr-digits` (box in `ml-neural`) |
| AI Engineering |  | B08 `pr-agent` (box in `ai-security`) |
| Cryptography |  | P02 `itp-cert` (box in `tls`)<br>B10 `pr-ca` (box in `tls`) |
| Defensive Security |  | P04 `itp-binary` (box in `sec-supply`)<br>P06 `itp-inventory` (box in `defend`)<br>P11 `itp-site` (box in `sec-files`)<br>B11 `pr-siem` (box in `sec-detect`) |
| Ethical Hacking | `rfdev-wifimon`, `wltest` | P05 `itp-decode` (box in `hack-dns`)<br>P10 `itp-triage` (box in `hack-priv`) |

The other wireless chapters (radio basics, software-defined radio, adapters, the nRF dongle and the capstone) have no second subject, so they appear only in Wireless and Radio. `pr-map`, `itp-intro`, `httpclient` and `next` also stay in one place.

**The listing**

- [ ] `data/placements.json` gets the key `also`, with the same shape as `sections`: part, then heading, then chapter IDs. `place()` in `tools/build.py` turns it into `chapter.also = {part, group}` and stops the build if the part is unknown, is the chapter's own, or the chapter is listed twice. `toc.json` carries the field too.
- [ ] Web reader (`buildNav()`, `contentsPage()`, chapter header in `src/engine.js`): list these entries after the part's own chapters, under their heading. Update the tick in every entry, not only the first. The section outline opens under the home entry only. The header says "also in Networking".
- [ ] Terminal reader (`sbRows()` in `apps/tui/src/app.ts`): add the same rows. `syncSidebar()` takes the first match, so make it prefer the home entry.
- [ ] Mac and iOS app (`ContentView.swift`, `TOC.swift`): add the same rows. List tags must stay unique, so give the second row a tag of its own that opens the same page.
- [ ] Counts, study hours, chapter numbers, progress and "Next" follow the home part only. Test that Contents still reports the real number of chapters and that the total number of practice items does not change.

**The boxes**

- [ ] The chapter that completes what a project needs ends with a "Project" box: what the reader is ready for, and the link. One box per chapter. If two projects fit, the box names both. Boxes are `callout` blocks (kind `try`) under `add` in `data/placements.json`, in the last section of the chapter.
- [ ] Use the result of Phase 1 for each pair: does the reader have everything the project needs at that point?

**The quick reference for terminal projects**

- [ ] Give the `projfinder` lab an optional `part` argument that preselects a part, and place it near the top of `itp-intro` with `part='field'`. It already shows level, time and finished steps, and can hide finished projects.
- [ ] Add the column "Comes after" to the project tables in `itp-intro` and `pr-map`, filled from the table above.

### Task 2.5: Parts that open and close

- [ ] Write the failing browser test first: on the first visit only the part of the open chapter is open; the state survives a reload; a part opens with the keyboard; on a phone the drawer stays open when a part is tapped.
- [ ] In `buildNav()` of `src/engine.js`, make each part heading a `<button>` with `aria-expanded` and `aria-controls`, and wrap its rows in one container that is hidden when the part is closed.
- [ ] Opening a chapter opens its home part. Other parts stay as the reader left them.
- [ ] Store the open parts next to theme and last page in the saved state. `loaded()` copies only the fields it knows, so add the new one there. An older saved state without the field must still load.
- [ ] Mac and iOS app: use sections that can be collapsed. The app already requires macOS 14 and iOS 17, where SwiftUI's `Section(isExpanded:)` is available. The terminal reader can already collapse parts.
- [ ] Merge the four branches, run every test and `check --phase 2`. Open the second pull request of this phase.

---

## Phase 3: Consolidate

### Task 3.1: Redirects

- [ ] Write the failing tests first: the old routes `#hack-identity`, `#hack-modern/oauth` and `#thinking/git` open the new section. Today an unknown chapter silently opens Welcome.
- [ ] Add `data/redirects.json`, mapping old routes to new ones. Look up the full route first, then the chapter alone. The build fails if a target does not exist or a source is still live.
- [ ] Use it in `route()` and the saved last page in `src/engine.js`, in `chapterFor()` in `apps/tui/src/app.ts`, and in the Apple app wherever it stores a chapter (`apple/App/BookStore.swift`).
- [ ] The "Open in playground" button in `src/engine.js` jumps to `#py-start/playground`. Keep that place alive when C3 changes `py-start`.
- [ ] Extend `test/links.py` to open every redirect, and every one of the 5,898 baseline places.

### Task 3.2: Pilot, C1 and C30

Both change `thinking`, so they belong together.

- [ ] Do both from start to finish with the procedure of Task 3.3, including the second reader. Open the pull request.

> ### GATE 3
> Gotti reads "Git and GitHub" and "Thinking Like a Programmer". The remaining merges follow whatever he changes here.

### Task 3.3: The other merges, in parallel

Two merges can run at the same time only if they share no chapter. Sorted that way, the merges and splits form these groups. Each gets one agent, one worktree and one branch. Start G02 first, because it takes longest, and keep up to six groups running.

| Group | Rows | Chapters |
| --- | --- | --- |
| G01 (pilot) | C1, C30 | `thinking`, `github`, `files`, `code-debug`, `py-errors` |
| G02 | C4, C5, C7, C8, C9, C11, C25, C26 | `networks`, `net-local`, `net-reach`, `dns`, `ports`, `nmap`, `http`, `web-intro`, `apis`, `troubleshoot`, `ssh`, `hack-ssh`, `itp-tunnels`, `vpn`, `ipsec`, `tls`, `crypto-pki`, `servers`, `system`, `scripting` |
| G03 | C2, C24 | `computers`, `zsh-basics`, `pipes`, `welcome` |
| G04 | C3 | `setup`, `py-start`, `py-modules` |
| G05 | C6 | `capture`, `wireshark` |
| G06 | C10 | `cloud`, `containers`, `terraform` |
| G07 | C12 | `ai-foundations`, `ai-transformer`, `ai-inference`, `ai-rag` |
| G08 | C13 | `ai-systems`, `ai-evals` |
| G09 | C14 | `crypto-asymmetric`, `crypto-modern` |
| G10 | C15, C16, S3 | `hack-identity`, `hack-modern`, `sec-identity`, `sec-access`, `hack-priv`, `sec-supply` |
| G11 | C17 | `hack-web`, `sec-web` |
| G12 | C18 | `formats`, `sec-files` |
| G13 | C19 | `rfdev-layers`, `ble`, `lowpower` |
| G14 | C20 | `rfdev-wifimon`, `wifi` |
| G15 | C21 | `rfdev-alfa`, `rfdev-stack` |
| G16 | C23 | `wltest`, `rf-capstone`, `itp-intro`, `hack-blue` |
| G17 | C27, C28, C29 | `netsec`, `sec-detect`, `sec-threat`, `defend` |
| G18 | S1 | `node`, `node-servers` |
| G19 | S2 | `httpclient`, `httpclient-explore` |
| G20 | S4 | `js-basics`, `js-data` |

If the blueprint changes a row, sort the groups again before starting.

For each row:

1. Print both sections side by side with `restructure.py read`. List what only the old place says.
2. `[move]` Relocate the blocks unchanged, with their IDs. Write the entries that have to move under `add` and `art` into the notes file.
3. `[merge]` Combine the two explanations. Keep the clearer one as the base and work in what only the other one says. Remove repeated paragraphs and record them for the ledger. Locked warning boxes move as they are.
4. Write what stays behind, list the redirects, and update goals, terms, `time` and links to the old place.
5. Search the repo for the old chapter ID and list every place for the lead. For the three absorbed chapters that includes `src/ws-9-hack-*.js`, `src/ws-9-art-i.js`, `test/hackviz.py`, `test/rf.py`, `test/rfviz.py` and `docs/wiki/`. A terminal mission names its chapter in the field `ch`, which must follow the mission's section.
6. Run `test/blocks.py` for each changed chapter.
7. A second reader gets the two old sections and the new one, without the author's notes, and lists what is lost, changed or added. The author answers every point.

The lead merges five to seven groups, applies their notes, builds once, runs `check --phase 3`, `consistency.py` and all tests, and opens one pull request for them.

### Task 3.4: The four splits

- [ ] Create `node-servers`, `httpclient-explore`, `sec-access` and `js-data` directly after their originals, in the same section, and move the sections listed under S1 to S4. Exercises follow the section they practise and keep their IDs. "Common mistakes" and "See it for real" are divided the same way. Each chapter ends up with its own exercises and checkpoint. The project `hc-pr-audit` goes with `workflows`.
- [ ] Add a redirect for every moved section, for example `node/express` to `node-servers/express`.
- [ ] Set goals, terms, study time and closing link for both halves.
- [ ] Update `test/httpclientviz.py`, which expects nine exercises and all labs in one chapter.

### Task 3.5: Cards and terms

These touch many chapters, so the lead does them last and alone.

- [ ] C22: remove the double command cards.
- [ ] Give each repeated term one owner, normally the chapter that explains it. Where one word means different things, name the field: "stream (Node.js)", "baseline (CSS)", "scope (testing)".
- [ ] Finish with `check --terms` reporting nothing. Run `snapshot --name phase3`. The edit in Phase 4 is compared with this state.

---

## Phase 4: Shape and edit

Every chapter is opened once. The same agent gives it the common shape and edits its text. From here on nothing moves between chapters: sections that still seem misplaced go to `later.md`.

Every chapter uses this order. Project, Field Project and Reference chapters keep their own shape but get the same head and end.

```
 Title, subtitle, time, level
 After this chapter you can ...        exists today (goals)
 Before this chapter                   new: up to three earlier chapters
 Opening situation                     why anyone needs this
 Sections                              explain, show, try
 Common mistakes
 In short                              new: three to six sentences
 Practice                              exercises, checkpoint, project
 Command reference                     cards that interrupt the text today
 Try it in the practice terminal       where it exists
 See it for real
 Key terms and what comes next         terms now shown in the browser
```

### Task 4.1: Reader features

Write a failing browser test for each, then build it. Check both themes and 390 px width. The terminal reader shows the same information.

- [ ] **Key terms:** the web reader prints `chapter.terms` under the last heading. Rename "Glossary and next steps" to "Key terms and what comes next", and keep each heading's ID.
- [ ] **Before this chapter:** optional field `needs: [chapter ids]`, printed below the goals as links. Values come from the audit.
- [ ] **In short:** optional field `summary: [sentences]`, printed before Practice.
- [ ] **Part openers:** `data/part_openers.json`, 120 to 200 words per part: the question this part answers, what the reader needs, and what they can do afterwards. Shown on the Contents page and above the first chapter of the part.

### Task 4.2: How the text is edited

- **Headings name the topic.** Keep the friendly half after a colon if it helps:

  | Route | Today | Better |
  | --- | --- | --- |
  | `codes/lz` | “See above” | LZ77: replace repeats with references |
  | `codes/huffman` | Short names for frequent things | Huffman coding: short names for frequent things |
  | `os-internals/gc` | Who tidies up? | Garbage collection: who tidies up? |
  | `distributed/saga` | One step back | Sagas: undo a long transaction step by step |
  | `ml-linear/descent` | Walking downhill | Gradient descent: walking downhill |
  | `ml-trees/forest` | Ask a crowd | Random forests: ask a crowd |
  | `pr-dns/no` | No | Blocking: decide what gets no answer |

  `H2()` derives the ID from the text when none is given. **Write the old ID into the call before changing a heading.**
- **A technical term is explained where it first appears**, in the same sentence. Use one word for one thing.
- **A paragraph makes one point.** Compressed or clever sentences get the missing step written out.
- **Tone:** an experienced teacher addressing an adult. Keep the dry humour where it carries the point.
- **Level of detail stays.** This is an edit for clarity. Do not simplify the technical content, and do not shorten a section to hit a length.
- **Each chapter opens from where the last one ended**, and each section from the one before it.
- **British spelling in prose.** Code, commands, product names, quotations, interface labels and locked warning boxes stay as they are.
- **Command cards:** move runs of three or more into "Command reference". A card stays in the text only if the paragraph before it teaches that command. Card IDs stay the same, so links to `#files/cmd-ls` still work.
- **`needs` and `summary` are written last**, from the finished text.
- After an example changes, run `python3.12 test/blocks.py CHAPTER --update`.

The rules above and a list of preferred terms go into `docs/restructure/STYLE.md`. Every editor gets that file and the chapters Gotti approved at Gate 4. That is what keeps six editors sounding like one author.

### Task 4.3: Pilot

- [ ] Bring `files`, `code-hello` and `code-vars` into the new shape and edit them. `files` is an older chapter with 44 command cards, so it tests everything. The two Bit chapters set the voice.

> ### GATE 4
> Gotti reads the three chapters in the browser, together with their lists of changed claims. He approves shape and voice, or changes them. His corrections go into `STYLE.md` before any other chapter is touched.

### Task 4.4: All other units, in waves

Five or six waves in reading order, at most six editors at a time. Every unit goes through the same five steps:

```
 editor --> facts script --> second reader --> editor answers --> lead merges
            numbers, code,   old and new text  every point is     and builds once
            "only", "never"  side by side      fixed or justified for the whole wave
```

1. **Edit** in the unit's own worktree, with separate `[shape]` and `[edit]` commits.
2. **Facts:** `restructure.py facts phase3 unit/NN CHAPTER`. Every missing or new number, command and limiting word is restored or gets a reason. A section that lost more than 10% of its words is looked at again.
3. **Second reader:** an agent that did not write the text compares each section with the version of Phase 3 and lists every claim that is lost, changed or added.
4. **Report:** the result goes into `docs/restructure/changes/UNIT.md`, one line per changed claim: old, new, why. Changes of wording alone are not listed.
5. **Merge:** the lead merges the wave, reads the first and last page of every chapter in it for the transitions between units, runs all checks and opens one pull request.

- [ ] Send Gotti the changed claims of each wave. This is not a gate: work continues, and his corrections are made in the next wave.
- [ ] Changes that would touch a locked warning box wait in `locked-changes.md` until he has answered.

---

## Phase 5: Make everything match

By rule 11 most of this is already right. This phase proves it, and repairs what slipped through. Five agents work side by side, each with its own files, and **each one fixes what it finds**.

| Agent | Rows of section 7 | Works on |
| --- | --- | --- |
| Links | M1 to M4, M7, M8 | Links and redirects in chapters, wiki, README, `labs/`, `docker/`, and all websites |
| Documents | M14 to M17 | Welcome, `next`, README, every wiki page, screenshots |
| Progress and lists | M9 to M12 | Saved states, ticks, totals, Contents, glossary, Command Atlas, Practice Hub, search |
| Readers and code | M11, M18 | Terminal reader, Apple app, tests, tools, names in `src/` |
| Wording | M5, M6, M13, M19 | Sentences that name a position, a figure, a file or a chapter |

- [ ] **Links:** every internal link and all 5,898 old places open the right content. For each website that fails, look at it in a browser first, because some sites refuse programs. Replace a moved page with its new address. If a page is gone, find an equal source or remove the sentence that depends on it, and record that in the ledger. Compare with `websites-before.txt`.
- [ ] **Old progress:** build three saved states from the baseline (everything done, half done, last page in an absorbed chapter) and load each one in the web reader, the terminal reader and the Mac app. Every exercise, project step, mission and Bit puzzle that still exists shows as done. "Continue" opens the right chapter. The total never drops. Two readers that share `state.json` agree.
- [ ] **One list of contents:** sidebar, Contents page, previous and next, terminal reader, Mac app, README, wiki and Welcome show the same 189 chapters.
- [ ] **README:** read it line by line against the new book. Rewrite the "Focus" column and "What to try first". Take four new screenshots, light and dark, with the same names.
- [ ] **Wiki:** read all 14 pages, the sidebar and the footer. Rewrite the seven reading paths. Update `Authoring-Style-Guide.md` to the new chapter shape and `Architecture-Build-and-Testing.md` to the new tools. Keep the page names, because other sites link to them. If one has to change, leave a page under the old name that links to the new one.
- [ ] **Leftovers:** search the whole repo for every retired chapter ID, every old title, every old part name and the numbers "187", "fifteen" and "15 parts". What remains is in the redirects, the ledger or a quotation.
- [ ] The lead merges the five branches and runs `consistency.py`, `check` and every test once more. Then a different agent takes 40 random entries (ten links, ten wiki sentences, ten redirects, ten glossary entries) and checks them by hand in the browser. If it finds a mistake, repeat the row it belongs to.

---

## Phase 6: Release

### Task 6.1: Final checks

- [ ] `restructure.py check` and `consistency.py` pass, and `ledger.csv` has a reason on every line.
- [ ] Every job in `ci.yml` passes on `restructure/v2`, including `examples`, `apex`, `apple-app` and `bundle`.
- [ ] **Fresh readers:** three agents that have not seen this work each read six first chapters of a part and four random chapters, with only the earlier chapters as background. They list every unexplained term, broken transition and repeated explanation. Fix what they find.
- [ ] `locked-changes.md` and `errata.md` have an answer on every line.
- [ ] Copy urgent fixes that reached `main` during the freeze. `git log origin/backup/pre-restructure..origin/main` lists them.

### Task 6.2: Report

- [ ] Write `docs/restructure/REPORT.md`, one page: what moved, what was merged, what was dropped and why, the numbers from sections 1 and 4 measured again, and the result of every row of section 7.

> ### GATE 5
> Gotti approves the merge into `main`. That merge publishes the wiki and a prerelease by itself, so it happens only on his word.

### Task 6.3: After the merge

- [ ] Wait until the CI run on `main` has finished. Open the published wiki and follow every link in its sidebar.
- [ ] Download the prerelease. Open `CODEX_LMS.html` from disk, start the terminal reader and, on a Mac, the app. Open one old address and one old saved state in each.
- [ ] Compare the "About" text and topics of the repository on GitHub with the new book. Suggest changes to Gotti; do not make them without his answer.
- [ ] Remove the worktrees and unit branches. Keep `backup/pre-restructure`: it is the way back. A cloud session cannot delete branches on GitHub, so there Gotti does it.
- [ ] End the content freeze and hand Gotti `later.md`.

---

## After the release

### When Gotti fills the Hardware chapter

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

He may write it at any time, also during the freeze, in `chapters/ch_found_04_hardware.py` or as notes in any form. Then:

- [ ] Bring the text into the common chapter shape (Phase 4), with goals, terms, study time, exercises and an opening picture. Keep his content and ask before adding topics of your own.
- [ ] Link to what other chapters already explain instead of repeating it:

  | Already covered in | Topic |
  | --- | --- |
  | `computers/hardware` | First look at CPU, memory and storage |
  | `machine` | Gates, the processor cycle, buses, caches, flash cells, the GPU idea |
  | `system` | Commands that show what is inside a Mac |
  | `hack-physical` | Firmware, Secure Boot and the boot process |
  | `rfdev-stack` | How a USB device is recognised and gets its driver |

- [ ] If the text needs no Python, Welcome can recommend it as an early stop straight after part 2.
- [ ] If it grows past 180 minutes, propose a split. Hardware and Operating Systems has room for more chapters.

### Reserved places for new chapters

These nine are missing from a computer science book of this size. They are not written during the restructure and do not appear as empty pages. Their places are fixed here so that nothing has to move for them later.

| Priority | Chapter | Place | Why |
| ---: | --- | --- | --- |
| 1 | Memory Management | Part 5, after `os-internals` | One chapter of about 2,700 words covers scheduling, locks, memory, garbage collection, files, connections and debugging |
| 1 | File Systems and I/O | Part 5, after Memory Management | The same |
| 2 | Sorting and Searching | Part 4, after `structures` | Data structures and algorithms have about 5,000 words together |
| 2 | Graph Algorithms | Part 4, after `algorithms` | The same |
| 2 | Dynamic Programming | Part 4, after Graph Algorithms | The same |
| 3 | Discrete Maths | Part 4, before `structures` | Logic, sets, counting and proof are not taught anywhere |
| 3 | Vectors, Matrices and Derivatives | Part 10, before `ml-linear` | Linear models and neural networks use all three |
| 4 | Theory of Computation | Part 4, after Dynamic Programming | Automata and computability do not appear in the book |
| 5 | Software Design and Testing | Part 3, after `github` | Testing is taught for Python only, design not at all |

---

## Traps found while testing

1. **The build can differ without any source change.** In the cloud container Python loads zlib-ng, which compresses the embedded sample files differently, and CI compares `dist/index.html` byte for byte. There, this gave an identical build: `LD_PRELOAD=/lib/x86_64-linux-gnu/libz.so.1 python3.12 tools/chapters.py`, then the same prefix for `tools/build.py`. On a Mac, check that a clean checkout builds without a difference before committing `dist/`.
2. **`dist/index.html` is 22 MB, generated and committed.** Two branches that both contain it always conflict. Only the lead commits it. Rebuild it. Never merge it by hand.
3. **A new worktree starts from `main`** unless `worktree.baseRef` is `"head"`. An agent that starts there edits a book in the old order, and nothing warns it.
4. **`data/new/` is generated and ignored by git**, so it is missing in a new worktree, and the build stops until `tools/chapters.py` has run. Edit `chapters/`, never `data/new/`.
5. **All browser tests use port 8765.** Two agents that test at the same time read the same server (Task 0.4).
6. **The Glossary page keeps the first definition in reading order.** After a reorder, a repeated term can silently show a different definition and link to a different chapter. Task 3.5 removes the cause.
7. **Project progress is stored by position** (`project-id#0`, `#1`, ...), counted from the level 3 headings inside the project block. Do not add, remove or reorder those headings.
8. **Not all progress is in the list of practice items.** Terminal missions are stored as `m:ID` and Bit puzzles as `bg:ID`. A check that only looks at exercises misses them.
9. **`placements.json` addresses its additions by chapter and section.** Moving `thinking/git` without its entry under `add` stops the build.
10. **An Apex lab may stand in only one place.** `tools/apex_labs.py --check` fails if one appears twice. When two sections merge, keep both labs. If one is dropped on purpose, record it in the ledger, then run `tools/apex_labs.py` and `npm run apex`.
11. **`test/links.py` can fail once on a busy machine.** It opens 16 pages at the same time and checks where each one stops scrolling. Run it again before looking for a cause, and do not run it while several agents are building.
12. **Chapter numbers start at 000.** Anything that counts from 1 is off by one.
13. **A cloud session forgets what was not pushed.** Its machine pauses when idle, for example at a gate, and can be replaced later. Commit and push every finished unit, and push everything before stopping at a gate. Most websites are blocked there by default, so run the website check of Task 0.5 on a normal computer.

## Review focus

The seven failures most likely to reach a reader, and the task that tests for each:

1. A returning reader finds finished exercises, missions or puzzles unticked. (Phase 5, old progress)
2. An old bookmark or link from another site opens Welcome. (Task 3.1 and Phase 5, links)
3. A sentence reads better than before but is no longer true. (Task 4.4, facts and second reader)
4. The end of a chapter announces a chapter that is not next, or a text says "you saw" about something that comes later. (Tasks 0.2 and 2.3)
5. The Glossary sends the reader to a chapter that only mentions the term. (Task 3.5)
6. README or wiki describe the old book. (Phase 5, documents)
7. An exercise expects something the reader has not learned yet, such as Python in the shell part. (Phase 1 records it under "Not yet explained", and the fresh readers in Phase 6 check it)

---

## Appendix: Agent definitions

Task 0.4 writes these files. The text below each header is the agent's instruction. The other agents (reviewer, sceptic, the five of Phase 5) follow the same pattern: which files, which output, when to stop.

`.claude/agents/unit-editor.md`

```markdown
---
name: unit-editor
description: Merges, reshapes or edits the chapters of one work unit or merge group of CODEX_LMS.
isolation: worktree
model: inherit
effort: high
disallowedTools: Agent
---
You work on the chapters the lead names, and on no others.

1. Check that the commit the lead names is an ancestor of HEAD. If not, stop and report it.
2. Run python3.12 tools/chapters.py. Create the branch the lead names.
3. Read docs/restructure/PLAN.md sections 3, 5 and 6, and docs/restructure/STYLE.md if it exists.
4. Do the task. Callouts of kind danger, warn and gotcha stay word for word.
5. Write everything that concerns a shared file into docs/restructure/notes/UNIT.json.
6. Run test/blocks.py for each changed chapter, on the port the lead gave you.
7. Run git checkout -- dist, commit, and run tools/restructure.py unit-check on your branch.

Report: branch, chapters changed, questions, and anything you were not sure about.
If a fact looks wrong, write it to your notes under "errata". Do not correct it.
```

`.claude/agents/second-reader.md`

```markdown
---
name: second-reader
description: Compares the old and the new version of a section and reports every claim that was lost, changed or added.
tools: Read, Grep, Glob, Bash
model: inherit
effort: high
---
You did not write this text, and you change no file. You get two commits and a list of chapters.

For each section, read the old version first and write down its claims: facts, numbers, conditions,
warnings, commands, and what a student is told to do or not to do. Then read the new version.

Report in a table: section, old claim, new claim, and one of LOST, CHANGED, ADDED.
A change of wording that means the same is not a finding. A missing "only", "never" or "unless" is.
If a section has no findings, say so. Do not praise and do not summarise.
```

`.claude/agents/fresh-reader.md`

```markdown
---
name: fresh-reader
description: Reads chapters as a student who knows only the earlier ones. For Phase 6.
tools: Read
omitClaudeMd: true
---
You are a student. You know only what is in the files you are given as background.
Read the chapters in order. Write down every place where you meet a term nobody has explained,
where the text refers to something you have not seen, where a chapter does not follow from the
one before it, and where something is explained a second time. Give chapter, section and the words.
```
