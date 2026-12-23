# Sceptic, group Q

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** sec-detect, netsec, defend, sec-threat, sec-files, hack-web

**Tested:**

- Q1 C27 with `sec-detect/firewall` moving to `netsec/firewalls`. Q2 C28. Q3 C29 with `defend/ir` as home. Q4 `sec-threat` (35 minutes), `sec-supply` (40) and `sec-files` (35) are under 45 minutes: leave, or merge something after C16, C18 and C28? Q5 Project box P11 (`itp-site`) at `defend`, not `sec-files`.

**Result:**

**Q1 (C27)** KEEP, with an exact place. Home `netsec/firewalls` and `/ids`. `sec-detect/firewall` moves with its lab, to **before** `fwlab`, not behind it. `sec-detect/ids` keeps lab, behaviour, pyramid.
Deciding text: the chapters contradict each other. `sec-detect`: "The first detector is also the simplest". `netsec`, rightly: "Firewalls enforce policy", IDS looks "inside the traffic that policy allowed". Behind `fwlab`, the lab would separate it from "Here is the same logic in about thirty lines", which uses `fwlab`'s rules.
Times: `netsec` about 72, `sec-detect` about 51.
Not listed: `netsec/ids` sends readers to `#hack-blue` for "what to look for"; `sec-detect` comes sooner.

**Q2 (C28)** CHANGE. Assets, the four attackers and "attack surface" move to `sec-threat/questions`, below the table. The FileVault example stays in `defend/threats` as its second sentence, with the link. Stages, ATT&CK and cookie note stay.
Deciding text: `secth-project` asks "who does what, and what happens then", but `sec-threat` never lists attackers. "Full-disk encryption beats the laptop thief" prepares `defend`'s checkpoint ("A stolen laptop is powered off").
Not listed:
- Only this paragraph explains "attack surface" in running text; its term moves too (also defined in `nmap`).
- `defend`'s opening: "think in threats rather than tools"
- `next` also defines "threat model".

**Q3 (C29)** CHANGE. Home `defend/ir`. From `sec-detect/triage` it takes: search everywhere for the same address and file (in step 3, after disconnecting), "Lock the account" (step 4), blame nobody (step 6). `sec-detect` keeps one paragraph: check the raw events, isolate but leave running, then write the missing rule; link.
Deciding text: "Then write the rule. The last step closes the circle" is this chapter's subject, and `defend` teaches no rule writing. So U20's third point stays.
Not listed: `secdet-project` asks "what whoever sees the alarm should do"; the paragraph must prepare that.

**Q4** REJECT any merge. Leave all three chapters and record `sec-threat` and `sec-files` as exceptions to rule 6.
By the formula: `sec-threat` 33, `sec-files` 36, both nearly unchanged by C28 and C18. `sec-supply` rises from 41 to about 47 with C16 (group P's estimate).
The formula leaves out projects: 75 minutes in `sec-threat`, 90 in `sec-files`. No neighbour shares their subject. `hack-web/uploads` (24) would fill `sec-files`, but C18 leaves its table and exercise there as the attacker's side.
Not listed: six chapters in `ai` are also under 45. Decide them all together at the gate.

**Q5 (P11)** KEEP. One box in `defend` names P06 and P11; `sec-files` gets none.
Deciding text: the project's method is `defend`'s baseline: "It turns "is anything wrong?" into "what changed?"". `itp-site/compare` does this with `shasum -c` and `comm`. `sec-files` prepares one table row, "a program in disguise". `sec-web/csp` is read by then.
Not listed:
- PLAN Task 2.4, row Defensive Security, and the "Comes after" column in `itp-intro`.
- `defend`'s last paragraph already links P06 and P10. When it becomes the box, P10 leaves it, because its box is in `hack-priv`.
