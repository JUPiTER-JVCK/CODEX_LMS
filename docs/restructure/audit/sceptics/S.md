# Sceptic, group S

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** httpclient, itp-* , pr-*, capstone, next, cheats, fixes, posters

**Tested:**

- S1 S2 of the plan with `reference` going to the second half; is the title right? S2 The locked danger box of `httpclient` in both openings. Further proposals of U24b, U25a, U25b, U26 follow here.
- S3 Box B01 `pr-backup` from `scripting` to `system`. S4 Box B05 `pr-climate` from `stats` to `datascience` (the order `datascience`, `stats` is decided: then which end?). S5 `itp-inventory/bind` shrinks, home `ports/sockets`. S6 The glossary of `cheats`: may Reference keep terms that a chapter defines? S7 `next/practice-sites`: split the table so that the locked box stands only above the rows it is true for. S8 The labels proposed in U24a to U26 (`itp-magic`, `itp-slow`, `pr-ship`, `cheats`, `cisco`, `wireshark-ref`, capstones).

**Result:**

**S1** CHANGE. S2 of the plan stands. `reference` (with `notdo`) goes to `httpclient-explore`, before Practice. Titles: "Web Studio: Requests" and "Web Studio: Extract, Site Explorer and Host Lookup". `crawl` stays in `extract` (U24a's change 3 rejected).
Decided by: 9 of 12 settings and 8 of 14 limits belong to the second half; `request/send` has the other three settings. Extract is the section that `csv/clean` and `itp-extract` point to. After `sources`, `crawl` would separate the map from its commands; after `never` it comes too late for `hcmap`'s "who may fetch what?", which needs "the longest rule wins".
Not listed: `docs/wiki/Field-Projects-and-iTERMiNAL.md` line 21, `tools/audit_phase9.py` line 94.

**S2** KEEP, as a question for Gotti. The `danger` box "Use it on what is yours" stands unchanged in both openings.
Decided by: "Send requests only to systems you own or are allowed to test" is needed in the first half, "**Crawl** and **Download** send many requests" in the second. Dividing the box would be a new wording. A second copy changes no word, but rule 10 names only link target, link title and place, so he should say yes. By its code, `check` reports only missing or changed boxes, not a second copy. The baseline already has identical boxes ("Receive only what you may receive" in three chapters).

**S3** KEEP. Box B01 at the end of `system`, not `scripting`. One sentence in the box: an external disk is enough; skip the program in `dedup` and the exercise until `py-data`.
Decided by: the script calls `osascript`, and the job needs Full Disk Access for `/bin/zsh`. `system/protections` explains that permission ("the broad TCC grant"); `scripting/schedule` only names it. `osascript` is not in `scripting` at all. The part stays the same, so its "also listed" entry does not change.
Not listed: the row in the table of Task 2.4, and "Comes after" in `pr-map` (`system`).

**S4** CHANGE. With `datascience` before `stats`, the box stays at the end of `stats`, as in the plan. No move.
Decided by: the project needs both chapters, and `stats` is now the second. `stats/tests`: the bootstrap "is explained in [Data Science](#datascience)". The range of 95% comes from `stats/intervals`.
Still to do: `pr-climate/trend`, "You know this from [Statistics](#stats)" -> `datascience/resampling`; add `datascience` to "You need".
Not listed: neither chapter computes a slope, and "Compute" asks for one. The box should say that `slope()` is in `climate.py`.

**S5** REJECT. The table in `itp-inventory/bind` stays. Only a link to `ports/sockets#where-a-server-listens` is added; the new title "Bind addresses: bound to what?" can stay.
Decided by: it is the key for reading `lsof` in this project. It has `[::]:8000`, a spelling that `ports` never shows and that `itp-inventory-ex1` filters for. Steps 5 and 6 and the first checkpoint question rest on the same three rows. The student reads it ten parts after `ports`. The gain is three rows; the cost is a ledger line and new sentences. U24b itself calls it "the weakest of my proposals".

**S6** KEEP the rule without an exception: Reference keeps only terms that no chapter defines. `cheats` loses all seven, `wireshark-ref` keeps `tcp.stream`, `fixes` keeps CRLF, `posters` gets "signature (file)" and "header (file)".
Decided by: the web Glossary shows only the first definition in reading order, so those of Reference, the last part, never appear there. `cheats` has no glossary heading that would stand empty. No ledger lines are needed while another chapter defines the term.
Not listed: before `cisco` loses "wildcard mask", `addressing` should take over its clearer half: "0 bits must match, 1 bits are ignored".

**S7** CHANGE. Split the table, but the order matters: first the ten ordinary rows, then the box, then Bandit, picoCTF, TryHackMe and Hack The Box, Web Security Academy, Gandalf.
Decided by: "Every site **below** provides systems you are **allowed** to attack". If the ordinary table came second, the sentence would still cover it. SadServers and Killercoda (machines to repair) and Cryptopals (your own code) belong to the ordinary rows.
Not listed: one ledger line (`table 93fde809db74`, merged); one sentence before the first table that sends beginners to Bandit ("Start here"); E014 in `errata.md`, which does not give the order.

**S8** KEEP all. `itp-magic`, `itp-slow`, `pr-ship`, `cisco`, `wireshark-ref`: intermediate. `cheats`: core. `capstone`, `web-capstone`: stay intermediate.
Decided by: `itp-magic` applies `formats`, itself intermediate by U06, and ends in the student's own report. `itp-slow-ex1` and `prship-ex-links` ask for programs. `wsref-ex-translate` asks for filters of one's own. The capstones combine taught chapters, and `pr-agent` (210 minutes) is intermediate too.
Not listed: the level also stands in the projects `itp-magic-pr`, `itp-slow-pr`, `prship-project` (three `changed` lines) and, for P01 and P13, in the table of `itp-intro/map` (one `merged` line).
