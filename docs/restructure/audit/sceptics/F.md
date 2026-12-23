# Sceptic, group F

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** networks, addressing, net-local, net-reach, dns, wifi, vpn, tcp, ports, http, web-intro, apis, troubleshoot

**Tested:**

- F1 C4 with `addressing` added. F2 C25 in five places. F3 MAC addresses: home `networks/link`. F4 Wi-Fi security paragraph and channel drawing from `networks/link` to `wifi`. F5 C8 reduced to `troubleshoot/timing` and one definition in `apis/paging`.
- F6 Bufferbloat: home `tcp/congestion`. F7 TIME_WAIT: home `ports/states`. F8 C26, with agent forwarding from `hack-ssh/keys` to `ssh`.

**Result:**

**F1 (C4)** CHANGE. As U07 words it, with two corrections.
1. `addressing-ex-read-your-own-network` moves to `net-local/practice`. It runs `netstat -rn -f inet | head` and its solution reads "a `link#` gateway". Once the transcripts leave `networks` and the cards leave `addressing`, nothing before it shows or explains that output. Its "`subnet` widget above" needs a link.
2. `net-local` need not receive "`airport` no longer exists": its `wdutil` card already says "It replaced the `airport` utility". The privacy box may stay.

Also not listed: `http`'s card `curl` ends "See wget, http, curl -v", which would point at itself.

**F2 (C25)** KEEP. Home `net-reach/mtu`. `addressing/mtu` goes. In `troubleshoot/ladder` only the breakdown "Probe the path MTU" goes; the `dig` breakdown keeps the heading, so no redirect. `networks/encapsulation` stays, because only it and `addressing/mtu` derive the 1460 (MSS). In `vpn/mtu` only the explanation of `-D` and `-s` shrinks; keep "28 bytes of IP and ICMP headers", which prepares `max_ping` in `vpn-ex-wg-mtu`.

Not listed: `ipsec/nat` also explains "clamp the TCP MSS", so U10's "stand only here" is wrong for clamping. It stays and gets a link to `vpn/mtu`.

**F3 (new row, MAC addresses)** KEEP. Home `networks/link`; `addressing/layer2` keeps EUI-64. Both places explain the same two bits with the same four addresses in the same program, one chapter apart.

Not listed:
- The names "I/G" and "U/L" stand only in `addressing`. EUI-64 says "flip the U/L bit", so "U/L" has to move into `networks/link` too.
- If the section takes the EUI-64 title, its subheading `eui-64` needs a redirect.
- Do it after C4: `networks` takes 176 minutes today.

The locked box goes to `net-local/neighbours` unchanged. `addressing/mistakes` keeps its line on `0:11:32:aa:3:5d`.

**F4 (new row, Wi-Fi)** CHANGE. Only the security paragraph shrinks, to two sentences and a link: WEP and WPA/TKIP are broken or obsolete, use WPA2 or WPA3. The channel drawing stays in `networks/link`. It is not repeated; it is the reason for "only 1, 6 and 11 do not overlap", and `troubleshoot` advises "change channel" in the same part. Moving it to part 14 would cost new sentences in three chapters. `wifi/air` gets one sentence with a link back, which repairs its caption. `rf-physics/coexistence`, earlier in part 14, already maps channels 1, 6 and 11.

**F5 (C8)** CHANGE, smaller still. Home `http`. `web-intro/request` and `apis/rest` stay whole.
- `troubleshoot/timing`: only the card goes (redirect to `cmd-curl-write-out`). Against U10, the sentence "The values are **cumulative**" stays, with the link: the transcript prints five unlabelled columns, and an exercise and a checkpoint question rest on it. Only this card names "interception" as a cause of slow TLS; keep it there.
- `apis/paging`: only add a link at "Idempotent". "`POST` is not: if a payment request times out ..." must stay, it motivates the key.
- `422` in `http/methods` is new text: `later.md`.

**F6 (new row, bufferbloat)** KEEP, as two links and one glossary entry. Home `tcp/congestion`. Nothing is cut: `net-reach/nq` has one clause ("if its buffers fill under load (bufferbloat)"), its measurement and the `try` box; `tcp` explains cause, lab and remedy. `nq` points ahead, `tcp` links back at `networkQuality`. The term belongs to `tcp`, and `nq` explains it in place, so `net-reach` loses nothing. No goal or checkpoint question of `net-reach` names it.

**F7 (new row, TIME_WAIT)** KEEP. Home `ports/states`. `tcp/numbers` keeps two sentences: closing takes four steps, and the side that closes first remembers the connection. The lab above asks "which side ends up in TIME-WAIT".

What must reach `ports`, beyond the durations U08 names:
- the second reason, "in case its last answer was lost" (both reasons are right);
- the cause, "opens a new connection for every request instead of reusing one".

Contradiction, not listed: `py-net` says "up to a couple of minutes", `tcp` "half a minute on a Mac", `ports` 15000 ms times "a short multiple". For a Mac, `tcp` and `ports` are right. Errata.

**F8 (C26)** CHANGE. Home `ssh/tunnels`. Nothing moves for agent forwarding. U10's "never explained in this chapter" is wrong: the `ssh-agent` card in `ssh/agent` says "With *agent forwarding* (`ssh -A`) the socket is extended to the remote machine ... Anyone with root on that machine can then use your agent". `ssh/config` links there; `hack-ssh/keys` keeps its text plus a link.

`hack-ssh/pivot` loses table and drawing. Not listed: "Read the local-forward picture against the remote-forward one" then needs rewording.

`itp-tunnels/kinds` stays whole, against U24b: three rows, a goal rests on them, and only they show `[bind:]port`, which `itp-tunnels-ex2` tests. Add a link.
