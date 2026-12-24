# U09 second-reader report

The second reader compared the unit chapters at e0e9e31 with the first-pass unit HEAD. The reader did not edit the chapters. This numbered report is the reader's own text.

| No. | Chapter | Section | Old claim | New claim | |
|---|---|---|---|---|---|
| R1 | capture | chapter metadata | The chapter named no prerequisite chapters. | It needs `networks`, `ports` and `http`. | ADDED |
| R2 | capture | chapter metadata | There was no chapter summary. | A packet capture copies frames from an interface and shows what crossed the wire, including a SYN that never got an answer. | ADDED |
| R3 | capture | chapter metadata | There was no chapter summary. | `tcpdump` needs `sudo` on a Mac unless a helper such as ChmodBPF has opened the BPF devices. Loopback is the safe place to start. | ADDED |
| R4 | capture | chapter metadata | There was no chapter summary. | A BPF capture filter runs in the kernel and decides what is recorded. Quote it, because zsh treats brackets and `&` as special. The BPF section also names `(`, `)`, and `!` as special in zsh. | ADDED |
| R5 | capture | chapter metadata | There was no chapter summary. | Save to a pcap file and read it later without root. `-n` stops reverse DNS from polluting the capture. | ADDED |
| R6 | capture | chapter metadata | There was no chapter summary. | The next chapter opens the same files in Wireshark, with a second filter language. | ADDED |
| R7 | capture | intro | The opening did not say what the previous chapter had covered. | [HTTP/2, QUIC and HTTP/3](#webproto) ended with the protocols themselves. | ADDED |
| R8 | capture | intro | A packet capture shows the parts no tool summarises: the unanswered SYN, the DNS query that fired twice, and the retransmission. | Those are the parts no higher-level tool summarises. | CHANGED |
| R9 | capture | first | The first loopback capture uses two tabs. The next sentences still send the student to tab two and tab three. | The first loopback capture uses three tabs. | CHANGED |
| R10 | capture | arp | The Mac stores the ARP pair for a few minutes. | The Mac stores the ARP pair for up to 20 minutes. | CHANGED |
| R11 | capture | files | Excluding SSH matters when you capture on a machine you are logged into over SSH. | The same warning adds that SSH is a remote login taught in [Remote Access with SSH](#ssh). | ADDED |
| R12 | capture | files | The byte-by-byte lab is titled P03: What Is Actually on the Wire? | The lab is titled P03: What Happened on the Wire? The link target `#itp-pcap` is unchanged. | CHANGED |
| R13 | wireshark | chapter metadata | The chapter named no prerequisite chapters. | It needs `capture`, `http` and `py-data`. | ADDED |
| R14 | wireshark | chapter metadata | There was no chapter summary. | Wireshark and tshark read a capture. A display filter decides what is shown; a BPF capture filter decides what is saved. | ADDED |
| R15 | wireshark | chapter metadata | There was no chapter summary. | Follow TCP Stream, Conversations, Protocol Hierarchy and Expert Information show the shape of a capture before packets are read one by one. | ADDED |
| R16 | wireshark | chapter metadata | There was no chapter summary. | Clear-text logins, SYN scans, unsolicited ARP replies and long DNS names are visible in packet metadata. | ADDED |
| R17 | wireshark | chapter metadata | There was no chapter summary. | TLS hides the payload. The ClientHello still shows the server name, and a key log from Firefox, Chrome, OpenSSL curl or Python lets you read your own sessions. The TLS section still says the server name is visible unless the site uses Encrypted Client Hello. That unless is missing from the summary. | ADDED |
| R18 | wireshark | chapter metadata | There was no chapter summary. | A Lua dissector turns an unknown protocol into named fields. It must distrust the lengths the packet claims. | ADDED |
| R19 | wireshark | case-cleartext | Cookies marked `Secure` and `HttpOnly` matter. Neither attribute was defined. | `Secure` means sent only over HTTPS. `HttpOnly` means hidden from page scripts. | ADDED |
| R20 | wireshark | case-cleartext | The cookie lesson did not point to another chapter. | [Cookies](#cookies) treats those attributes in full. | ADDED |
| R21 | wireshark | case-scan | The section described the half-open SYN scan and did not point elsewhere for scan types. | [Scanning with Nmap](#nmap/scans) explains the scan types themselves. | ADDED |
| R22 | wireshark | tls | Browsers, curl built with OpenSSL, and Python all honour `SSLKEYLOGFILE`. | Firefox, Chrome, curl built with OpenSSL, and Python honour it. | CHANGED |
| R23 | wireshark | tls | The section did not exclude any browser. | Safari does not honour `SSLKEYLOGFILE`: its TLS library does not write that file. | ADDED |
| R24 | wireshark | tls | The student was told to use the HTTPS server and CA from [Digital Certificates and PKI](#crypto-pki) for the key-log run. | The run below is a recording. The student builds that HTTPS server and its CA in the PKI chapter. Until then, the Firefox command at the end of the section is the walk-through that can be done on the student's own Mac. | CHANGED |
| R25 | wireshark | practice | The ranked-list solution captures with `sudo tshark -i en0 -f 'tcp port 443' -c 200 -w tls.pcap`, then runs `sudo chown $USER tls.pcap`. | The solution captures with `tshark -i en0 -f 'tcp port 443' -c 200 -w tls.pcap` and no `sudo`, then runs `ls -l tls.pcap`. The `chown` step is gone. | CHANGED |
| R26 | wireshark | practice | netwatch, run against the five lab captures, should make each capture produce exactly the alerts its story implies, and the browsing capture none. | The login, scan and ARP captures should each produce the alerts their stories imply. The DNS capture should alert on the names that `suspicious()` finds. The browsing capture should produce none. | CHANGED |
| R27 | wireshark | practice | The DNS detection is `suspicious()` plus more than three suspicious names under the same parent domain. | The DNS detection is `suspicious()` plus more than three names under the same parent domain. The word suspicious is no longer required for that count. | CHANGED |
| R28 | wireshark | practice | The project did not say what the lab DNS capture contains or which names `suspicious()` accepts. | In the lab DNS capture, four names share `t.cdn-sync.net`. `suspicious()` finds two of them, because `2-hnug643uhuytalrsgaxd` has 18% digits and `3-qlrv` is shorter than 16 characters. | ADDED |
| R29 | nmap | chapter metadata | The chapter named no prerequisite chapters. | It needs `ports`, `wireshark` and `addressing`. | ADDED |
| R30 | nmap | chapter metadata | There was no chapter summary. | Scan only networks you own or have written permission to test. Write down the scope first. | ADDED |
| R31 | nmap | chapter metadata | There was no chapter summary. | nmap first decides which hosts are alive, then classifies each port as open, closed, filtered or one of the uncertain states. | ADDED |
| R32 | nmap | chapter metadata | There was no chapter summary. | Without root it uses a connect scan. With sudo it can send SYN, UDP and ARP probes. | ADDED |
| R33 | nmap | chapter metadata | There was no chapter summary. | Keep XML results and compare them with ndiff, using the exit status: 0 means the hosts and ports match. | ADDED |
| R34 | nmap | chapter metadata | There was no chapter summary. | A scan is visible in service logs, firewall logs and a capture. The same traces tell you what your own scans look like. | ADDED |
| R35 | nmap | phases | The nmap card put the anatomy of `sudo`, `-sn` and `{{subnet}}` on the example `nmap -F scanme.nmap.org`. `sudo` was explained as needed for SYN scans and ARP discovery, `-sn` as discovery only with no port scan, and `{{subnet}}` as the network to sweep in CIDR notation. | That anatomy now hangs on `sudo nmap -sn {{subnet}}`. The `scanme.nmap.org` example has no anatomy. | CHANGED |
| R36 | nmap | firewalls | A stateful firewall shows `filtered` in an ACK scan. Stateful was not defined. | A stateful firewall is one that remembers which connections it has already allowed, and it shows `filtered`. | ADDED |
| R37 | nmap | recipes | The weekly baseline scans, compares with the last run, and leaves a file only when something changed. | It scans, compares with the last run, and keeps a file only when `ndiff` exits with status 1. | CHANGED |
| R38 | nmap | recipes | `baseline.sh` ran `ndiff latest.xml "$stamp.xml" > "$stamp.diff" \|\| echo "changes found: see $stamp.diff"`, then removed the diff file if it was empty. Any non-zero `ndiff` status printed "changes found". | The script saves `ndiff`'s status. Status 0 removes the diff file. Status 1 prints "changes found: see $stamp.diff". Any other status prints "ndiff failed with status $rc" to stderr and exits with that status. | CHANGED |
| R39 | nmap | recipes | After the `ndiff` lines, the script always ran `ln -sf "$stamp.xml" latest.xml`. | If `ndiff` fails with a status other than 0 or 1, the script exits before `latest.xml` is updated. | CHANGED |
| R40 | nmap | real | Step 1 runs `nmap -sn 192.168.1.0/24`, with no `sudo`. | Step 1 runs `sudo nmap -sn 192.168.1.0/24`. | CHANGED |
| R41 | nmap | real | On the student's own network, that discovery command uses ARP, which a host firewall cannot block. | As root on the student's own network it uses ARP, which a host firewall cannot block. Without `sudo` it opens TCP connections to ports 80 and 443 instead. | CHANGED |
| R42 | nmap | real | "Everything above can be run for real" came before the practice terminal. The practice terminal was the next section. | The practice terminal now comes before this section, and the same sentence still says everything above can be run for real. The practice terminal says its `nmap` answers for the lab hosts. | CHANGED |

capture / Why capture, and what it can and cannot see: no findings.
capture / Capture filters: BPF: no findings.
capture / Read a real conversation: DNS, then TCP, then HTTP: no findings.
capture / Which process sent that packet?: no findings.
capture / Pipe recipes: no findings.
capture / Common mistakes: no findings.
capture / Practice: no findings.
capture / Try it in the practice terminal: no findings.
capture / Key terms and what comes next: no findings.
capture / terms: no findings.
wireshark / intro: no findings.
wireshark / Wireshark on your Mac: no findings.
wireshark / The packet lab: no findings.
wireshark / Display filters in depth: no findings.
wireshark / Conversations and statistics: no findings.
wireshark / Case 3: ARP spoofing: no findings.
wireshark / Case 4: data leaving through DNS: no findings.
wireshark / Teaching Wireshark a new protocol: Lua dissectors: no findings.
wireshark / See it for real: one capture, three ways to read it: no findings.
wireshark / Key terms and what comes next: no findings.
wireshark / terms: no findings.
nmap / intro: no findings.
nmap / Scanning: rules first: no findings.
nmap / Host discovery: is anything there?: no findings.
nmap / Port states and scan types: no findings.
nmap / Choosing targets, ports and speed: no findings.
nmap / Service and OS detection: no findings.
nmap / The Nmap Scripting Engine: no findings.
nmap / Output you can keep, parse and compare: no findings.
nmap / Reading a result like an auditor: no findings.
nmap / Seeing a scan from the other side: no findings.
nmap / Common mistakes: no findings.
nmap / Practice: no findings.
nmap / Try it in the practice terminal: no findings.
nmap / Key terms and what comes next: no findings.
nmap / terms: no findings.