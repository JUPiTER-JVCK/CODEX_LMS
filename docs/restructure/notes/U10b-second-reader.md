# U10b second-reader report

The second reader compared the unit chapters at e0e9e31 with the first-pass unit HEAD. The reader did not edit the chapters. This numbered report is the reader's own text.

R1–R36 are the claim changes. Sections with only spelling or link-title updates are listed after the table.

| No. | Chapter | Section | Old claim | New claim | Status |
|---|---|---|---|---|---|
| R1 | troubleshoot | chapter | Study time is 90 minutes. | Study time is 95 minutes. | CHANGED |
| R2 | troubleshoot | chapter | No prerequisite list. | Prerequisites are `scripting`, `dns` and `http`. | ADDED |
| R3 | troubleshoot | chapter | No chapter summary. | Summary: test bottom-up and fix the first failure; `169.254.0.0/16` means DHCP did not answer; `dig` working while `ping` or `curl` fails on a name is a system-resolver problem because those tools do not use `dig`'s direct query; `Connection refused` is a live host with nothing on that port; a time-out is silence from a drop or a host that does not answer; `curl -w` times are cumulative and the largest step between neighbours is the slow phase; `netdoctor.zsh` walks that order, stops at the first broken layer, and prints a suggested fix. | ADDED |
| R4 | troubleshoot | opening | The chapter opens on the symptom. | `[Switching and Routing](#routing)` showed how a packet finds its way; the diagnosis starts when it does not arrive. | ADDED |
| R5 | troubleshoot | opening | Everything that changes system state carries a `WARN` and a way back. | Commands that need `sudo`, and commands that can cut the connection, are marked. Turning the Wi-Fi radio off is undone by turning it on again. | CHANGED |
| R6 | troubleshoot | method | Divide and conquer is what the `trouble` flowchart does. | The flowchart starts from the symptom, and when nothing works it tests from the bottom of the stack upward. | CHANGED |
| R7 | troubleshoot | ladder | The full table of curl exit statuses is in `[HTTP and the web](#http)`. | `[HTTP and TLS](#http)` names exit status `0`, `22`, `28`, `35` and `60` in several places, has no single table of curl exit statuses, and does not list `6` or `7`. The meanings of `(6)`, `(7)`, `(28)`, `(35)`, `(60)` and HTTP status in this paragraph are unchanged. | CHANGED |
| R8 | troubleshoot | signatures | For a `169.254.x.x` address, renew the lease and see `[Common Mac Errors and Fixes](#fixes)`, then look at the router. | Renew the lease and see this chapter’s `[Fixes, from gentle to drastic](#troubleshoot/fixes)`, then look at the router. | CHANGED |
| R9 | troubleshoot | signatures | Small traffic works and large transfers hang; probe with Don’t Fragment and shrink the payload. The sample shows `ping -c 1 -D -s 1472 1.1.1.1` printing `Message too long`, then payload 1452 passing. | A device further along the path that drops the oversized packet and sends nothing back is an MTU black hole: the ping times out. The sample run is the local case. `Message too long` means this Mac’s own interface refused the packet, because 1472 + 28 is larger than that interface’s MTU. | CHANGED |
| R10 | troubleshoot | signatures | The usual fix lives in the router or tunnel (MSS clamping), not on the Mac. | The usual fix lives in the router or tunnel, not on the Mac: MSS clamping lowers the TCP segment size so packets fit the smaller MTU. | ADDED |
| R11 | troubleshoot | signatures | Happy Eyeballs: try both and use the winner. | Happy Eyeballs: the browser tries IPv6 and IPv4 and uses the one that answers first. | CHANGED |
| R12 | troubleshoot | practice | `dig` and `curl` bypass the system proxy and, for `dig`, the macOS resolver. Browsers use both, so a proxy, PAC file or split-DNS entry can break only them. | `dig` asks a nameserver itself and ignores the system proxy and the macOS resolver. `curl` uses that resolver, so a split-DNS entry can break `curl` as well as Safari. A proxy or a PAC file is what can break the browser while `curl` still works. | CHANGED |
| R13 | py-net | chapter | Study time is 138 minutes. | Study time is 140 minutes. | CHANGED |
| R14 | py-net | chapter | Goal: send and receive UDP datagrams and see why silence is the only error you get. | Goal: send and receive UDP datagrams, and say what an unconnected socket sees when nobody is listening. | CHANGED |
| R15 | py-net | chapter | No prerequisite list. | Prerequisites are `py-modules`, `tcp` and `ports`. | ADDED |
| R16 | py-net | chapter | No chapter summary. | Summary: a socket is the kernel endpoint; a TCP server binds, listens and accepts, and each accept returns a new socket for one client; TCP is a byte stream and the receiver needs a delimiter or a length prefix; `recv()` returning `b""` means the peer closed its sending side; UDP sends datagrams; an unconnected socket that hears nothing has timed out and does not see the ICMP refusal unless the socket is connected; threads suit network waiting because a blocked socket call releases the GIL; a shared dict needs a lock, and `sendall` to a client that does not read can hold that lock; `portscan.py` resolves the host, refuses an address that is not loopback, private or link-local, and tests ports in a thread pool. | ADDED |
| R17 | py-net | opening | The chapter opens on the programs to be built. | `[Troubleshooting a Network](#troubleshoot)` walked the stack with shell tools; the programs come next. | ADDED |
| R18 | py-net | socket | This section holds the command cards for `socket.socket()`, `bind()`, `listen()`, `accept()`, `connect()`, `create_connection()`, `sendall()`, `recv()`, `settimeout()`, `connect_ex()`, `sendto()`/`recvfrom()`, `getaddrinfo()`, `setsockopt()` and `makefile()`, including “Always use `with`”, privileged ports, `SO_REUSEADDR`, and `b""` meaning the peer closed its sending side. | Those cards are not in this section. The section says the calls are in the Command reference and gives a short list: `socket()` creates the socket; `bind()` claims a local address and port; `listen()` marks a server socket passive; `accept()` returns a new connected socket; `create_connection()` tries every address a name resolves to; `sendall()` sends every byte; `recv()` returns up to the number asked for, or `b""` when the peer has closed; `settimeout()` limits a blocking call; `connect_ex()` returns an error number; `sendto()` and `recvfrom()` handle one UDP datagram; `getaddrinfo()` resolves a name the way the system does; `SO_REUSEADDR` lets a restarted server claim its port during `TIME_WAIT`; `makefile()` reads line by line. | LOST |
| R19 | py-net | udp | UDP never tells the sender that nobody is listening. DNS clients rely on timeouts and retries for that reason. | This unconnected socket never hears that nobody is listening: a send to a closed loopback port, then `recvfrom`, waits and times out. DNS clients rely on time-outs and retries for that reason. | CHANGED |
| R20 | py-net | udp | The break-it callout does not mention ICMP. | The kernel does answer a closed UDP port with an ICMP “port unreachable” message, as `[Ports and Sockets](#ports)` says. The UDP card notes that `connect()` on the socket makes the next `send` or `recv` raise `ConnectionRefusedError`. | ADDED |
| R21 | py-net | threads | Each connection runs in its own daemon thread. The sentence does not say what daemon means. | Each connection runs in its own daemon thread, a thread that ends when the main thread exits. | ADDED |
| R22 | py-net | threads | The server never blocks on a slow client for long: a failed `sendall` removes that client from the dict. | A client that stops reading is not a failed client. `sendall` can wait inside `with lock:` with no time-out until that client reads or the connection breaks, and while it waits the other clients, and a new client, hear nothing. A `sendall` that fails with `OSError` removes that client from the dict. | CHANGED |
| R23 | py-net | clients | This section holds the cards for `urllib.parse.urlsplit()`, `urllib.request.urlopen()` and `http.client.HTTPConnection`, including “Never splice user text into a URL by hand”, “Always pass `timeout=`”, `HTTPError` as a readable response, `URLError`, `Request`, the macOS `CERTIFICATE_VERIFY_FAILED` gotcha, `HTTPSConnection`, and reading the whole body before the next request. | Those three cards are not in this section. The section says they are in the Command reference and restates: `urlsplit()` splits a URL and `parse_qs`, `urlencode` and `quote` handle the query; `urlopen()` fetches a URL; pass `timeout=` because the default is to wait forever; status 400 or above raises `HTTPError`; `HTTPConnection` sends one request at a time on a connection you control, and `urllib` is built on it. The `ssl.create_default_context()` card stays in this section. | LOST |
| R24 | py-net | async | Compared with the thread pool, both finish in about one timeout. | On loopback a closed port refuses at once, so both finish quickly. Against a host that drops packets, the pool takes about five seconds for 1,024 ports, 100 workers and a 0.5 second time-out, and this scan waits on the same time-outs. | CHANGED |
| R25 | py-net | async | Real code uses an `asyncio.Semaphore` to cap concurrency. | Real code uses an `asyncio.Semaphore`, a counter that lets only a fixed number of tasks run at once, to cap concurrency. | ADDED |
| R26 | py-net | reference | No Command reference section. | New section: look up the socket calls and the three HTTP client calls here; the sections above say what each one is for. | ADDED |
| R27 | py-net | reference | No command cards in this section. | The fourteen socket cards and the three HTTP client cards from the old `socket` and `clients` sections are here. Card text matches the old cards, apart from spelling and R28. | ADDED |
| R28 | py-net | reference | `SO_REUSEADDR`: closed connections sit in `TIME_WAIT` for up to a couple of minutes. | Closed connections sit in `TIME_WAIT` for about half a minute on a Mac. | CHANGED |

troubleshoot / five: no findings.
troubleshoot / timing: no findings.
troubleshoot / fixes: no findings.
troubleshoot / netdoctor: no findings.
troubleshoot / cases: no findings.
troubleshoot / real: no findings.
troubleshoot / sim: no findings.
troubleshoot / glossary-and-next-steps: no findings.
py-net / echo: no findings.
py-net / framing: no findings.
py-net / struct: no findings.
py-net / pool: no findings.
py-net / subprocess: no findings.
py-net / monitor: no findings.
py-net / scapy: no findings.
py-net / mistakes: no findings.
py-net / practice: no findings.
py-net / project: no findings.
py-net / real: no findings.
py-net / glossary-and-next-steps: no findings.