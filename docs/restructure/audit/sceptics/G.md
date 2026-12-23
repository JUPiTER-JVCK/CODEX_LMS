# Sceptic, group G

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** ports, nmap, capture, wireshark, tcp

**Tested:**

- G1 C5 with everything that follows it (recipes, two exercises, project, questions, locked box). G2 C6 with `capture/real`. G3 S5: `wireshark/lua-dissector` as chapter `wireshark-lua`: needed (time after C6)? G4 `tcp-project` stays although it needs Wireshark. G5 `nmap` and `ports` between 45 and 180 minutes after C5?

**Result:**

**G1** CHANGE. C5 as U08 lists it. `ports` keeps "Check a port in a loop" (in `nc`). `filtered` stays defined in `ports`, against U08: the box in `states` separates "**closed** from **filtered** ports", and `ports-ex-refused-or-filtered` stays. The locked box moves with `ethics`, before `phases`; only there is "comes before the first `nmap` command" true.
Contradiction: `nmap/nse` is right ("discovery, intrusive"), so "`default`, `safe` and `discovery`" goes.
Not listed:
- Mission `ports-open-ports` (`scan.txt`): `ch` becomes `nmap`.
- `next`, row "Find ports and services": add `#nmap`.
- The warning `nc` needs exists in card `nc-vz`, which C22 drops: "Only scan hosts you own or have permission to test".

**G2** CHANGE. C6 with `capture/real` (five of its six rows use `tshark`, Wireshark or `capinfos`), one exercise, two questions. By the formula: `capture` about 91 minutes, `wireshark` about 144.
Not listed:
- `wireshark` needs its heading "Practice" already in this merge; exercises now hang under `lua-load`.
- Only `capture` has "I/O Graphs" and "Capture options".
- `sudo tshark` (exercise, card) contradicts `setup`: "without running Wireshark as root, which matters". `setup` is right.
- Colours: `wireshark/lab` is right ("dark red RST"), as in `wireshark-ref`; errata first.
- `tcp`, opening: "Everything here can be seen in Wireshark" links only to `#capture`.

**G3** REJECT S5. The condition is not met: `wireshark` has about 144 minutes after C6, under 180. The new chapter would break rule 6 at the other end: `lua-dissector` without the general practice is 33 minutes, with the freezer exercise and two questions about 40, under 45. It would also make a locked box false ("as the setup section at the top of this chapter explains"). Instead retitle the section "Lua dissectors: teaching Wireshark a new protocol", and let `wltest/lua` link back to it.

**G4** KEEP. `tcp-project` stays in `tcp/practice`. Its first line says: come back after [Wireshark](#wireshark); `wireshark/stats` points to it. The content is TCP: "Calculate the bandwidth–delay product. Was the transfer limited by the window, by losses or by the line?" Moving it would cost a redirect and put a second 60-minute project beside `netwatch`, in a chapter about security cases.
Not listed:
- "TCP Stream Graphs" is explained nowhere in the book, so the pointer in `stats` should name that menu.
- The pointer also matters for safety: the locked box "Capture only your own traffic" stands in `capture`, after `tcp`.

**G5** KEEP: both fit, no cut. By the formula today: `ports` 100, `nmap` 130. About 31 minutes leave `ports` (`recipes` 7, `nmap` 9, two exercises 10, two questions 2, the rest 3). After C5: `ports` about 69, `nmap` about 157, at most 161 if no repetition is trimmed. These are sums over today's blocks, not a measured merge. U09's reserve plan (cut off `lan-inventory`) is not needed and would not help: projects count nothing in the formula. The stated times (75 and 100) must change with C5.
