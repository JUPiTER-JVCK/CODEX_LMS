# Restructure report

25 December 2026. Measured on the built book of this branch.

## What moved

The book is 18 parts and 190 chapters, numbered 000 to 189. Programming comes before data representation, then hardware and operating systems, then networking. Machine learning is its own part, before AI engineering. Cryptography is its own part, before defensive security. Wireless is one part. The iTERMINAL field projects are one part. `hardware` stands between `machine` and `os-internals` and is still empty. `PLAN.md` still says 189 chapters, 000 to 188, and 1,343 progress keys. Those plan sentences were left as they are. The book is the count that matches.

## What was merged

The blueprint keeps merges C1 to C46, with C21 rejected. Phase 3 applied them. The ledger now has 1,041 rows marked merged, 310 marked changed, and 6 marked dropped. Splits: `node-servers`, `httpclient-explore`, `sec-access`, `js-data`, and `js-async`.

## What was dropped, and why

- `security association` in `vpn`: `ipsec` defines the term.
- The opening picture of absorbed `hack-modern`: the subjects now stand in three chapters, and `hack-priv` has its own picture.
- A second key-log recipe in `tls/real`: `wireshark/tls` has the walk-through.
- The CORS playground introduction and the same two playground requests in `node/cors`: `web-intro/origins` already runs them.
- Two GET requests in `apis/fetch`: `js-async/fetch` runs them.

## Section 1, measured again

| Measure | Old book | Now |
| --- | ---: | ---: |
| Runnable Python blocks before `code-hello` | 44 | 9 |
| Exercises before `code-hello` whose text names Python | 22 | 6 |
| Chapters with AES at least three times before `crypto-symmetric` | 6 | 2 (`crypto`, `crypto-classical`) |
| Chapters with nonce at least three times before `crypto-symmetric` | 6 | 2 (the same two) |
| Chapters with replay at least three times before `ipsec` | 5 | 4 (`devtools`, `react`, `ai-systems`, `crypto-hashing`) |
| Chapters with certificate at least three times before `tls` | 16 | 12 |
| Glossary terms defined in more than one chapter | 234 | `check --terms`: none defined twice |
| Command cards in runs of three or more | 637 of 916 | 628 of 893; longest run 43, in `py-basics` |
| Chapters with a Glossary heading | 145 | 0 |
| Build and field projects not linked from a course chapter | 16 of 27 | 0 of 33, counting a `#id` link |
| Study time different from the formula | `thinking` 50, `structures` 105 | 34 chapters, all Hardware, field projects, build projects, or `next`. Formula outside 45 to 180: `css` 205, `dom` 205, `xml` 190, `ai-train` 40, `ai-images` 35, `ai-security` 40, `sec-threat` 35, `sec-files` 40 |

## Section 4, measured again

190 chapters, 18 parts, 1,346 progress keys, 924 practice items, 893 command cards, 36 missions, 29 puzzles, 374 redirects, 258 locked boxes, 1,633 terms and 1,697 definitions. The target table in `PLAN.md` section 4 was replaced by the blueprint: 190 chapters, 000 to 189.

## Section 7

| Row | Result |
| --- | --- |
| M1 to M4, M8, M9, M11, M13, M15, M16, M18 | `consistency.py`: problems 0. `test/links.py` on this build: problems 0, including 6,085 old places and 374 redirects. |
| M5, M6, M12 | The script lists 71, 378 and 46 places to read. Those places were read in Phase 5. They were not read again in this phase. |
| M7 | Outside links were not checked in this phase. |
| M10 | Browser progress suites passed on the Phase 5 head `0230a7d`. They were not rerun locally in this phase. |
| M14, M17, M19 | Read in Phase 5. Not read again in this phase. |
| M20 | After the merge into `main`. Not started. |

`restructure.py check --phase 6`: nothing is missing. `ledger.csv` has a reason on every line. `errata.md` and `locked-changes.md` have an answer on every line. `git log origin/backup/pre-restructure..origin/main` is empty, so no freeze fix had to be copied.

Phase 5 pull request 80, head `0230a7d`: every CI job that runs on a pull request succeeded. `wiki` and `prerelease` were skipped, because they run on `main`. The merge commit `20d561f` has the same tree as that head. It has no check run of its own. Pull request 81, head `cb97aae`: every CI job that runs on a pull request succeeded. `wiki` and `prerelease` were skipped, because they run on `main`.

Locally in this phase: `npm test` passed (Apex 2,414, widgets 30, terminal reader 83). `test/links.py` passed. Browser suites, `blocks.py --all`, the Apex shares in the browser, projects, and the Apple app were not rerun locally.

Three fresh readers read 30 chapters: the first chapter of each part except empty `hardware`, and 12 chapters chosen with seed 20261225. They listed 1,353 lines. Two first uses were missing and were added: `schema` and the byte order mark in `csv`, and `command -v` in `setup`. A second reader compared those words with the rest of each chapter and passed. The other lines were checked as goals, later-chapter links, terms the same chapter then teaches, or key-term lists. The book was not rewritten for those lines. `structures` opens from `py-data`, which is earlier; the chapter before it is `py-oop`. `opencv` opens from `ml-unsup`, which is the chapter before it. `pr-poster` ends by pointing to `pr-chat`.

## Still open

E129 was not reproduced. The Safari check of the cookie presets was not run. The Stanford link `https://nlp.stanford.edu/IR-book/` did not open on this Mac. Gotti said those three can wait, and they stay open. E415 uses the glossary sentence Gotti gave. E185: `search.py` counts ranks from 1, and the printed scores are the old ranks shifted by one. E295: the loopback sentences say that binding to `127.0.0.1` does not guarantee containers cannot reach the service, because Docker Desktop may forward `host.docker.internal` to it. The checkpoint answer is unchanged. The repository description still says 14 parts and 119 chapters. Gotti approved changing only those counts to 18 parts and 190 chapters, in Task 6.3.

The wireless chapters and the Wireshark chapter now say that the printed tshark output was produced with 4.2, and what a current 5.0 install prints differently. The printed transcripts are unchanged. The Thread display-filter table names `wpan.aux_sec.frame_counter` for tshark 4.2 and `mle.aux_sec.frame_counter` for tshark 5.0. `replay_lab.lua` reads whichever of those two names the installed tshark has. `wltest` is 60 minutes, the formula rounded to the nearest five.

On this Mac, tshark 4.2.2 matched every wireless chapter command except `tshark -r wifi-wpa2.pcap -Y udp | wc -l`, where macOS `wc -l` prints `       0` and the chapter prints `0`. The Thread filter and `replay_lab.lua` flagged the expected packets on tshark 4.2.2 and on tshark 5.0.1. On tshark 5.0.1, `test/wireless.py` still fails the printed transcripts, the BLE field map for packet 14, and the malformed-packet check for packet 14. `test/luadissector.py` on 5.0.1 failed 9 of 14. Those transcripts stay until CI moves off 4.2.
