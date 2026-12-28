# Blueprint: what Phases 2 to 6 will build

**Approved by Gotti at Gate 1 on 23 December 2026, with the recommendation for all eight questions in section 1.** This file replaces sections 4 and 5 of [PLAN.md](PLAN.md). Everything else in the plan stays.

**How it came about.** 34 reviewers read all 2,006 main sections ([audit/](audit/)). 18 sceptics then tried to refute every proposal and every row of section 5 ([audit/sceptics/](audit/sceptics/)). The sceptic's report has the exact wording and all the places that have to follow. It is the working paper of whoever does the merge. Where two reports disagree, this file wins.

**The result in one paragraph.** The plan holds. The order changes in one place, and one chapter is added. Of the 34 rows in section 5, eleven are confirmed, one is rejected and 22 change, mostly because less has to move than the plan assumed. Of 2,006 sections, 1,454 stay as they are.

## 1. Questions only Gotti can answer

Each one has a recommendation. "As recommended" is a complete answer.

| # | Question | Recommendation |
| --- | --- | --- |
| Q1 | **One more split?** `js-deeper` takes 240 minutes, the longest chapter in the book. Its second half becomes `js-async`, "Asynchronous JavaScript: Promises and fetch". The book then has 190 chapters. | Yes. Exercises and questions divide evenly. |
| Q2 | **Three chapters stay above 180 minutes:** `css` (205), `dom` (205), `xml` (190). A cut would tear their exercises or a warning box apart. | Leave them whole, as exceptions to rule 6. Since 27 December 2026 the ceiling is 200 minutes, so `xml` is inside it. |
| Q3 | **Six chapters stay below 45 minutes:** `ai-train`, `ai-context`, `ai-security`, `ai-images`, `sec-threat`, `sec-files` (32 to 42). Five of them have a project of 60 to 120 minutes on top. | Leave them, as exceptions. No neighbour shares their subject. |
| Q4 | **`sec-identity` and `sec-access` (S3):** the plan says they must be two because of their length. By the formula one chapter would take about 170 minutes, so the split is a choice. | Split. "Who are you" and "what may you do" are two subjects. |
| Q5 | **New titles for sections.** The reviewers propose 369, because the title hides the topic, for example "One step back" for the saga pattern. | Yes, in Phase 4. The lead strikes out what is only a matter of taste. The friendly half stays after a colon. |
| Q6 | **331 suspected errors** are in [errata.md](errata.md). The first two tables hold 15 that affect safety or data and 18 steps that do not work as written. | Fix these 33 before the release. Fix the others in Phase 4, wherever a source or a test run proves them. You then answer only the doubtful ones. |
| Q7 | **Locked boxes (D13).** Eleven need a decision, see section 6. | As written there. |
| Q8 | **19 difficulty labels** are wrong by the four definitions, see section 6. | Correct them in Phase 4. |

## 2. Final order

The restructure finished at 190 chapters, numbered 000 to 189. The expansion then added `c-memory`, `ml-maths`, `hw-embedded`, `win-ad`, `re-malware` and `forensics`. The media plan adds `sound`, `images`, `video`, `screens`, `circuits` and `streaming`. † is absorbed in Phase 3, ‡ is the empty chapter that Gotti writes, § is created by a split. Hours are study time by the formula in section 5; projects are extra. The live chapter count is the one in Contents.

| Part | ID | Title | Chapters | Hours | Projects | Order |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 1 | `start` | Start here | 2 | 3 | – | `welcome`, `setup` |
| 2 | `zsh` | Computers and the Command Line | 7 | 11 | 3 | `computers`, `zsh-basics`, `files`, `pipes`, `text`, `scripting`, `system` |
| 3 | `code` | Programming | 20 | 38 | 7 | **First programs:** `code-hello`, `code-vars`, `code-decide`, `code-loops`, `code-funcs`, `code-lists`, `code-dicts`, `code-debug`, `code-objects`, `code-capstone`<br>**Working like a programmer:** `thinking`, `github`<br>**Python:** `py-start`, `py-basics`, `py-flow`, `py-data`, `py-files`, `py-errors`, `py-modules`, `py-oop` |
| 4 | `algo` | Data Representation and Algorithms | 7 | 14 | 7 | **Data structures and algorithms:** `structures`, `algorithms`<br>**Representing data:** `formats`, `codes`, `sound`, `images`, `video` |
| 5 | `found` | Hardware and Operating Systems | 8 | 16 | 7 | `machine`, `hardware`‡, `screens`, `hdmi`, `hw-embedded`, `circuits`, `os-internals`, `c-memory` |
| 6 | `net` | Networking | 18 | 35 | 13 | **How networks work:** `networks`, `addressing`, `net-local`, `net-reach`<br>**Transport, names and the web:** `ports`, `tcp`, `dns`, `http`, `webproto`, `streaming`<br>**Seeing traffic:** `capture`, `wireshark`, `nmap`<br>**Connecting networks:** `ssh`, `vpn`, `routing`<br>**Putting it to work:** `troubleshoot`, `py-net` |
| 7 | `data` | Databases and Data Analysis | 9 | 13 | 5 | **Tables and databases:** `csv`, `sql`, `sql-analytics`, `db-engine`, `db-tx`<br>**Analysis:** `datascience`, `stats`, `datamining`, `data-stream` |
| 8 | `web` | Web Development | 16 | 35 | 4 | **The page:** `web-intro`, `html`, `css`<br>**JavaScript and the browser:** `js-basics`, `js-data`§, `js-deeper`, `js-async`§, `devtools`, `dom`, `cookies`<br>**Data and services:** `xml`, `node`, `node-servers`§, `apis`<br>**Larger front ends:** `typescript`, `react` |
| 9 | `srv` | Servers and Cloud | 10 | 10 | 8 | **Running services:** `servers`, `containers`, `docker`, `cloud`, `aws`, `gcp`, `cloudflare`, `terraform`<br>**Systems at scale:** `distributed`, `reliability` |
| 10 | `mlearn` | Machine Learning | 7 | 7 | 3 | `ml`, `ml-maths`, `ml-linear`, `ml-trees`, `ml-unsup`, `opencv`, `ml-neural` |
| 11 | `ai` | AI Engineering | 14 | 13 | 14 | **Large models:** `ai-foundations`, `ai-transformer`, `ai-train`, `ai-inference`, `ai-images`<br>**Building with models:** `ai-apis`, `ai-context`, `ai-rag`, `ai-agents`, `ai-mcp`, `ai-systems`<br>**Quality and safety:** `ai-evals`, `foundry`, `ai-security` |
| 12 | `cry` | Cryptography | 13 | 22 | 3 | **Foundations:** `crypto`, `crypto-classical`<br>**Algorithms:** `crypto-hashing`, `crypto-collisions`, `crypto-symmetric`, `crypto-asymmetric`, `crypto-signatures`<br>**Protocols:** `crypto-pki`, `tls`, `ipsec`, `sec-privacy`<br>**Further topics:** `crypto-modern`, `blockchain` |
| 13 | `sec` | Defensive Security | 14 | 12 | 9 | **Planning:** `sec-threat`, `netsec`, `sec-identity`, `sec-access`§, `win-ad`<br>**Systems and applications:** `sec-web`, `sec-memory`, `sec-sandbox`, `sec-supply`, `sec-files`, `re-malware`<br>**Watching and responding:** `sec-detect`, `forensics`, `defend` |
| 14 | `rf` | Wireless and Radio | 14 | 25 | 2 | **Radio:** `rf-physics`, `sdr-basics`, `sdr-signals`, `sdr-decode`<br>**Wi-Fi:** `wifi`, `rfdev-alfa`, `rfdev-stack`, `rfdev-wifimon`<br>**Low-power networks:** `ble`, `lowpower`, `rfdev-layers`†, `lora`, `rfdev-nrf`<br>**Testing and reporting:** `wltest`, `rf-capstone` |
| 15 | `hack` | Ethical Hacking | 10 | 15 | 16 | `hack-rules`, `hack-osint`, `hack-dns`, `hack-enum`, `hack-physical`, `hack-identity`†, `hack-ssh`, `hack-spoof`, `hack-web`, `hack-priv`, `hack-modern`†, `hack-blue` |
| 16 | `field` | Field Projects (iTERMiNAL) | 16 | 13 | 23 | `itp-intro`, `httpclient`, `httpclient-explore`§, `itp-magic`, `itp-cert`, `itp-pcap`, `itp-binary`, `itp-decode`, `itp-inventory`, `itp-tunnels`, `itp-api`, `itp-extract`, `itp-triage`, `itp-site`, `itp-phone`, `itp-slow` |
| 17 | `proj` | Build Projects and Capstones | 18 | 13 | 44 | **Build projects:** `pr-map`, `pr-backup`, `pr-game`, `pr-dns`, `pr-search`, `pr-climate`, `pr-kv`, `pr-digits`, `pr-agent`, `pr-watch`, `pr-ca`, `pr-siem`, `pr-poster`, `pr-chat`, `pr-ship`<br>**Capstones and next steps:** `capstone`, `web-capstone`, `next` |
| 18 | `ref` | Reference | 5 | 5 | – | `cheats`, `cisco`, `wireshark-ref`, `posters`, `fixes` |

**Together about 278 hours of study and 159 hours of projects.**

**The one change to the plan's order:** `datascience` stays before `stats`, as today. `stats` uses the standard deviation, quartiles and the bootstrap, and `datascience` explains all three.

## 3. Final consolidation map

"Sceptic" names the report with the exact places.

| # | Concept | Home and what happens | Sceptic |
| --- | --- | --- | --- |
| C1 | Git | As planned, `github` takes about 110 minutes. **Changed:** `thinking/editors` goes to `zsh-basics` (its project needs `nano`), `thinking/mistakes` to `github`, "Fix the host counter" to `addressing`. `thinking/blocks` and `/build` shrink. | B, C |
| C2 | Environment, PATH, exit status | Confirmed. | B |
| C3 | PyCharm, environments | **Changed:** `setup` still installs PyCharm, because several chapters before `py-start` need an editor. Its use moves to `py-start`. | A |
| C4 | ARP, DHCP, routes, lookups | **Changed:** `addressing` gives up its commands too. `networks` keeps one `curl -v` transcript. Comes first of the networking merges, because `networks` takes 176 minutes. | F |
| C5 | Port scanning | **Extended:** the `nmap` recipes, two exercises, a project, two questions and the locked box of the opening go along. After it: `ports` about 69 minutes, `nmap` about 157. | G |
| C6 | Wireshark and tshark | Confirmed, with `capture/real`. | G |
| C7 | TLS and certificates | **Changed:** nothing moves into part 12, and both `openssl` cards stay in `http`, because `troubleshoot` and `servers` need them. `networks/web` gets the primer on keys and certificates. `http` keeps its title "HTTP and TLS". | H |
| C8 | HTTP methods, status codes | **Nearly dropped:** `web-intro/request` and `apis/rest` repeat nothing. Only one card in `troubleshoot/timing` goes. | F |
| C9 | IPsec | Confirmed. The older Cisco example stands behind the modern one. | H |
| C10 | Containers | **Changed:** only containers move, as a section of their own. `cloud/iac` stays, because `cloud` uses `terraform destroy` before the chapter on it. | M |
| C11 | Long-running services | **Changed:** nothing moves, `servers/services` shrinks. | D |
| C12 | Inside a language model | Confirmed. | O |
| C13 | Evaluating AI | **Changed:** `replay` stays in `ai-systems`. | O |
| C14 | Post-quantum cryptography | Confirmed. The two sentences that stay name ML-KEM and `X25519MLKEM768`. | H |
| C15 | Identity | Confirmed. `least-priv` becomes one sentence in `sec-identity/kerberos`. | P |
| C16 | Privilege, cloud, containers | Confirmed. `supply` merges into three sections of `sec-supply`. | P |
| C17 | XSS and CSRF | **Changed:** XSS in the page stays in `dom/xss`, which part 8 and a locked box need. `sec-web` is the home of CSRF, CSP and Trusted Types. | K |
| C18 | Files with two meanings | **Changed:** `formats/polyglots` stays. `sec-files` is the home of attack and defence. | [U06](audit/U06.md) |
| C19 | BLE and 802.15.4 layers | **Changed:** `diagnose` goes to `wltest`. `ble` and `lowpower` stay under 135 minutes. | R |
| C20 | 802.11 frames | **Halved:** only `machdr` moves. `tags` belongs to its capture file. | R |
| C21 | USB detection and drivers | **Rejected.** Nothing is explained twice, and the two chapters are neighbours in the right order. | R |
| C22 | Command cards twice | Confirmed, with a home and a list of what survives for each card. `man` stays in `welcome`. | A, D |
| C23 | Writing a report | **Reduced:** only `rf-capstone/severity` moves to `wltest/report`. | R |
| C24 | Reading a man page | **Reversed:** home `welcome`, because `setup` and `computers` need it before `zsh-basics`. | A |
| C25 | Packet size (MTU) | **Extended** from two places to five. | F |
| C26 | SSH tunnels | **Reduced:** only the general part of `hack-ssh/pivot` goes. | F |
| C27 | Firewalls, IDS, IPS | **Changed:** `sec-detect/firewall` moves to `netsec` with its lab. | Q |
| C28, C29 | Threats, incident response | Confirmed with exact limits. The home of the routine is `defend/ir`. | Q |
| C30 | Debugging | **Changed:** four targets instead of two. | C |
| S1 | `node`, `node-servers` | **Changed:** `debug` and the watch mode go to `node-servers`. | L |
| S2 | `httpclient`, `httpclient-explore` | **Changed:** `reference` goes to the second half, now "Web Studio: Extract, Site Explorer and Host Lookup". | S |
| S3 | `sec-identity`, `sec-access` | Confirmed, see Q4. | P |
| S4 | `js-basics`, `js-data` | **Changed:** the comparison with Python goes to `js-data`. | L |
| S6 | `js-deeper`, `js-async` | **New,** see Q1. `js-async` gets `event-loop`, `promises`, `async` and `fetch`. (S5, a chapter on Lua dissectors, was rejected.) | L, G |

**New rows that survived.** Each removes a repetition or puts something before its first use.

| # | Concept | Home |
| --- | --- | --- |
| C31, C32 | JPEG; Dijkstra's method | `formats/jpeg`; `algorithms/graphs` ([U06](audit/U06.md)) |
| C33 | Bit operations; terminal and TTY; processes | `py-basics`; `computers/tty`; `computers/kernel` (B) |
| C34 | Exercises and labs before their time | Three Python exercises to `py-basics` and `py-data`, the process tree to `system`, the labs `gates` and `float` to `machine` and `py-basics` (B) |
| C35 | macOS file formats; SIP | `formats`; `files/perms` (D) |
| C36 | Dataclasses; the `struct` module; the pcap format | `py-oop`; `formats/parse`; `wireshark/lab` (E1) |
| C37 | MAC addresses; bufferbloat; TIME_WAIT | `networks/link`; `tcp/congestion`; `ports/states` (F) |
| C38 | Index order; conditional write; window functions; k-means; saga | `db-engine/plans`; `db-tx/patterns`; `sql/windows`; `datamining`; `distributed/saga` (J) |
| C39 | Opening DevTools; loading scripts; cookie attributes; layout thrashing | `web-intro/tools`; `html/scripts`; `cookies/anatomy`; `dom/perf` (K) |
| C40 | CORS; microtasks; `fetch` and HTTP errors | `web-intro/origins`; `js-async` for the other two (L) |
| C41 | Retry and circuit-breaker lab | `reliability/bulkheads` (M) |
| C42 | Hidden layers; prediction deadline | `ml-neural`; `ml/point-in-time` (N) |
| C43 | MCP; critical path | `ai-mcp`; `ai-systems/critical-path` (O) |
| C44 | Envelope encryption lab; secret sharing; TLS key log | `crypto-symmetric/keys`; `crypto-modern/sharing`; `wireshark/tls` (H) |
| C45 | Evidence labels [DS], [VM], [CR], [LD] | Opening of `rf-physics` (R) |
| C46 | Small ones inside `setup`, `code-vars`, `ml`, `typescript`, `react`, `crypto-hashing` | See A, C, M, N, H |

## 4. Other differences from the plan

- **Merge groups.** The new rows connect more chapters, so the table in Task 3.3 no longer holds. The lead sorts the groups again at the start of Phase 3. The pilot (C1, C30) stays, now with `zsh-basics` and `addressing`.
- **Project boxes (Task 2.4).** B01 `pr-backup` goes from `scripting` to `system`, P11 `itp-site` from `sec-files` to `defend`. P07 needs Docker and B14 needs one finished project of any kind: their boxes say so.
- **Glossary.** Reference keeps only terms that no chapter defines.
- **Phase 4.** In `py-data` some command cards are the only explanation. They stay where they are.

## 5. One formula for study time

Minutes = words / 200 + lines of code / 6 + 0.5 for each program to run + 12 for a coding exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab + 1 for a poster. Command cards count nothing, because they are for looking things up. Projects state their own time. `python3.12 tools/restructure.py time` calculates every chapter. Compared with today's figures, the older chapters take about 1.7 times as long as stated and the newer ones a little less. Phase 4 writes the new times into the chapters.

## 6. Locked boxes and labels

**Locked boxes (Q7).** Moving a box or keeping it in two places needs no approval. These do, and the exact words go into [locked-changes.md](locked-changes.md) before anything changes.

| Box | Problem | Recommendation |
| --- | --- | --- |
| `next/practice-sites` | "Every site below provides systems you are allowed to attack" also stands above Kaggle and Exercism. | Split the table: first the ordinary sites, then the box word for word, then the sites it is true for. |
| `httpclient`, opening | Warns of functions that go to the second half. | Same words in both halves. |
| `rfdev-layers`, opening | The chapter is absorbed; nine other chapters have the same box. | Drop this copy. |
| `hack-priv/real` | After C16 the same box stands there twice. | Drop one. |
| `py-modules/venv` | The same rule (PEP 668) as in `py-start/venv`. | Keep both. |
| `files/perms`, `code-loops/bit`, `wpan-mac`, `hack-physical/boot`, `itp-site`, `welcome/legend` | One sentence in each is wrong or misleading. All are in `errata.md`. | Correct that sentence. You see old and new words first. |

**Labels (Q8).**

- To core: `py-basics`, `web-intro`, `cheats`, `hack-rules`, `sql`, `crypto`, `sec-threat`, `ai-foundations`, `ai-context`.
- To intermediate: `formats`, `cisco`, `wireshark-ref`, `pr-ship`, `rfdev-alfa`, `itp-magic`, `itp-slow`.
- To advanced: `distributed`, `rfdev-stack`, `ipsec`.

## 7. Merge groups, sorted again

This table replaces the one in Task 3.3 of the plan. Inside a wave no two groups share a chapter, so they can run at the same time. The lead brings each wave into the book with one pull request. The pattern is the pilot, which Gotti approved at Gate 3 on 23 December 2026. C21 is rejected and C22 is Task 3.5.

A group changes only its own chapters. A link or a sentence in another chapter that has to follow goes into its notes, and the lead changes it while bringing the group in.

| Group | Wave | Rows | Chapters | Sceptic |
| --- | --- | --- | --- | --- |
| G01 | pilot | C1, C30 (pilot, done) | `thinking`, `github`, `zsh-basics`, `code-debug`, `py-errors`, `addressing`, `troubleshoot` | C |
| G02 | 1 | C4, C7, C8, C9, C25, C37 (MAC addresses) | `networks`, `addressing`, `net-local`, `net-reach`, `http`, `troubleshoot`, `vpn`, `ipsec` | F, H |
| G03 | 1 | C2, C24, C33, C34 | `computers`, `zsh-basics`, `pipes`, `files`, `system`, `machine`, `py-basics`, `py-data` | A, B |
| G04 | 2 | C3, C46 (`setup`, `code-vars`), journal tip and My Values lab | `setup`, `welcome`, `py-start`, `py-modules`, `code-vars` | A, C |
| G05 | 2 | C5, C6, C36 (pcap), C37 (bufferbloat, TIME_WAIT), C44 (TLS key log) | `ports`, `nmap`, `capture`, `wireshark`, `tcp`, `tls`, `itp-pcap` | E1, F, G, H |
| G06 | 2 | C10, C11 | `cloud`, `containers`, `terraform`, `servers` | D, M |
| G07 | 3 | C12 | `ai-foundations`, `ai-transformer`, `ai-inference`, `ai-rag` | O |
| G08 | 3 | C13, C43 | `ai-systems`, `ai-evals`, `ai-agents`, `ai-mcp` | O |
| G09 | 1 | C14, C44 (envelope lab, secret sharing), C46 (`crypto-hashing`) | `crypto-hashing`, `crypto-symmetric`, `crypto-asymmetric`, `crypto-pki`, `crypto-modern` | H |
| G10 | 1 | C15, C16, S3 | `sec-identity`, `sec-access`, `hack-identity`, `hack-modern`, `hack-priv`, `sec-supply` | P |
| G11 | 2 | C17 | `hack-web`, `sec-web` | K |
| G12 | 3 | C18, C31, C32, C35, C36 (dataclasses, `struct`) | `formats`, `sec-files`, `codes`, `algorithms`, `routing`, `files`, `system`, `py-data`, `py-oop`, `py-files`, `py-net` | D, E1; U06 |
| G13 | 1 | C19, C20, C23, C45 | `rf-physics`, `wifi`, `rfdev-alfa`, `rfdev-wifimon`, `ble`, `lowpower`, `rfdev-layers`, `wltest`, `rf-capstone` | R |
| G14 | 3 | C38 | `sql`, `sql-analytics`, `db-engine`, `db-tx`, `distributed`, `datamining`, `ml-unsup` | J |
| G15 | 3 | C42, C46 (`ml`) | `ml`, `ml-linear`, `ml-neural`, `opencv`, `ai-train` | N |
| G16 | 2 | C26 | `ssh`, `hack-ssh`, `itp-tunnels` | F |
| G17 | 1 | C27, C28, C29 | `netsec`, `sec-detect`, `sec-threat`, `defend` | Q |
| G18 | 2 | S1, S4, S6, C40, C41 | `js-basics`, `js-data`, `js-deeper`, `js-async`, `node`, `node-servers`, `apis`, `reliability` | L, M |
| G19 | 3 | S2 | `httpclient`, `httpclient-explore` | S |
| G20 | 3 | C39, C46 (`typescript`, `react`) | `web-intro`, `html`, `css`, `devtools`, `dom`, `cookies`, `typescript`, `react` | K, M |
