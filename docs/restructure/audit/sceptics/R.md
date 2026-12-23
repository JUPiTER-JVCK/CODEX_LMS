# Sceptic, group R

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** rfdev-layers, ble, lowpower, wltest, rf-capstone, wifi, rfdev-wifimon, rfdev-alfa, rfdev-stack, rf-physics, itp-intro

**Tested:**

- R1 C19 with `diagnose` to `wltest`; length of `ble` and `lowpower`. R2 C20. R3 C21 with only `enumeration` moving. R4 C23 with exact limits. R5 Evidence labels: home `rf-physics`.

**Result:**

**R1** CHANGE. C19 as U22 splits it: `ble-*` to `ble`; `stacks`, `wpan-*`, `zigbee-up`, `thread-up` to `lowpower`; `diagnose` to `wltest` after `matrix`. By the formula: `ble` about 125 minutes, `lowpower` about 130, `wltest` 54, so no split.
Not listed:
- The end of `ble-att` ("Subtract 4 bytes of MIC") and `-ex-shape` belong after `ble/encrypt`, which first explains the 4-byte MIC.
- `ble-ex-ad` needs a new prompt and solution too; today's solution raises nothing.
- Merging the counter paragraphs: keep the restarted sender ("ignored") apart from the receiver that forgot ("replayed against").

**R2** CHANGE. Only `machdr` merges into `wifi/frames`, with `-ex-type`. `tags`, `-ex-pmf` and `-ex-elements` stay. `machdr` repeats the 24 bytes. `tags` adds chain, table and parser, and needs a file `wifi` lacks: "the real beacon from packet 3", "Compare it with packet 2". `rf-capstone` F1 cites those packets. Time: `wifi` about 101, `rfdev-wifimon` about 107.
Not listed:
- `tags` needs one bridging sentence: 24 header bytes come first.
- "increases by one for each frame" needs the caveat from `hopping/loss` ("separate counters for the priority classes").

**R3** REJECT C21, including `enumeration`. `rfdev-alfa` keeps `usb` and `enumeration`; `rfdev-stack` stays as it is. Nothing is explained twice, and the order is already right: the chapters are neighbours, and `traffic` links back ("the USB pipes you saw in Know Your Wi-Fi Adapter"). `rfdev-alfa` needs the section: "why `lsusb` can list an adapter that no driver supports" prepares `-ex-kernels`, and `composite` explains the name `2-1:1.3` in its cards and JSON file. The move would cost three redirects, an exercise, three terms and new sentences. Independent of this: "and in Bluetooth" in `enumeration` still has to go.

**R4** CHANGE. Only `rf-capstone/severity` moves to `wltest/report`, with its goal, term and redirect, without the `hack-blue` link. `wltest-ex-finding` asks for a severity before any rule exists. The table "Say how sure you are" stays in `chain`: `findings.csv` directly above uses it, and `wltest` does not repeat it. So no new rows. `itp-intro/report` stays unchanged, without a link: P03 is offered after `wireshark`, so `wltest` would lie ahead.
First settle the contradiction: `wltest`'s "opens with the recorded session" is wrong (`ble/encrypt`: "cannot be replayed"). "Medium" has the reasons. But "active attacker" is too narrow: a recorder suffices (F2).

**R5** KEEP, in a smaller form. The five legend sentences move from `rfdev-alfa/evidence` to the end of the opening of `rf-physics`; the links point to `#rf-physics`, so no new heading or ID is needed. `rfdev-alfa/evidence` keeps heading, table, goal, the rule on [DS], [CR] and [LD], and one sentence with a link. Reason: `rf-physics/waves` already says "stops at 1766 MHz [DS]", four chapters before the legend. "The sources were read in December 2026" may stand with the legend too: `rf-capstone/sources` says "all read in December 2026".
Not listed: the opening of `sdr-basics` uses [DS] before its link in `inside`; the move repairs that.
