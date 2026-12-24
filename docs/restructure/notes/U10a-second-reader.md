# U10a second-reader report

The second reader compared the unit chapters at e0e9e31 with the first-pass unit HEAD. The reader did not edit the chapters. This numbered report is the reader's own text.

| No. | Chapter | Section | Old claim | New claim | Status |
|---|---|---|---|---|---|
| R1 | ssh | chapter | Study time is 90. No `needs`. No `summary`. | Study time is 95. Needs `networks`, `scripting`, `ports`. | CHANGED |
| R2 | ssh | chapter | No chapter summary. | SSH encrypts one connection and authenticates the server by its host key, which `known_hosts` remembers after the first visit. | ADDED |
| R3 | ssh | chapter | No chapter summary. | A key pair replaces the password: the private key stays on the Mac, and `ssh-agent` holds it unlocked so the passphrase is typed rarely. | ADDED |
| R4 | ssh | chapter | No chapter summary. | `~/.ssh/config` turns long commands into aliases, including a jump through a bastion with `ProxyJump`. | ADDED |
| R5 | ssh | chapter | No chapter summary. | `scp`, `sftp` and `rsync` copy over the same login. A trailing slash on an `rsync` source copies the contents, and `--delete` needs a dry run first. | ADDED |
| R6 | ssh | chapter | No chapter summary. | A port forward carries another TCP service: `-L` listens on the Mac, `-R` on the server, `-D` is a SOCKS proxy. | ADDED |
| R7 | ssh | chapter | No chapter summary. | Harden a server only after the key works in a second session: passwords off, root login off, and `AllowUsers` set. | ADDED |
| R8 | ssh | opener | SSH is named as the protocol that manages machines the student will run. | Nmap finds the service that listens on almost every server, and that service is SSH. | ADDED |
| R9 | ssh | how | Since OpenSSH 10 the default key exchange is `mlkem768x25519-sha256`, which adds a post-quantum method to `curve25519-sha256`, the standard before. | From OpenSSH 9.0 the default was already the post-quantum hybrid `sntrup761x25519-sha512@openssh.com`. Since OpenSSH 10 the default is `mlkem768x25519-sha256`, which pairs a post-quantum method with `curve25519-sha256`. | CHANGED |
| R10 | ssh | how | A Diffie-Hellman style exchange is named; the steps are not spelled out. | Each side keeps a secret and sends a public value, and both compute the same shared secret. | ADDED |
| R11 | ssh | how | An elliptic curve and a post-quantum method are not defined. | An elliptic curve here is a public-key method with short keys. A post-quantum method is meant to stay hard even for a future quantum computer. | ADDED |
| R12 | ssh | how | The server signs the exchange with its host key, a key pair as in the TLS primer. | Signing makes a value only the private key can produce, and anyone can check it with the public key. | ADDED |
| R13 | ssh | how | Every byte is encrypted and integrity-checked, typically with `chacha20-poly1305` or AES-GCM. | Those are authenticated ciphers: they hide the bytes and detect any change. | ADDED |
| R14 | ssh | how | Multiplexing is named only as the reason tunnels and `ControlMaster` are cheap. | Multiplexing means sharing one connection among the channels. | ADDED |
| R15 | ssh | known-hosts | Look up a hashed host with `ssh-keygen -F` below. | Look up a hashed host with `ssh-keygen -F` in the command reference. | CHANGED |
| R16 | ssh | keys | A key pair replaces the password with mathematics. | A key pair is two keys that belong together, as in the TLS primer. | ADDED |
| R17 | ssh | agent | The cards for `ssh-keygen`, `ssh-agent`, `ssh-add` and `ssh-copy-id` sit in this section, including: never accept an overwrite of `~/.ssh/id_ed25519`; `-R` removes the key, not the problem; prefer `ProxyJump` to `-A`; anyone with root can use a forwarded agent; with no `-i`, `ssh-copy-id` may install a key you did not intend, so always name the file. | Those cards are not in this section. A paragraph says the four commands do the daily work and the cards are in Keys and the agent. | LOST |
| R18 | ssh | agent | No short account of the four daily commands in this section. | `ssh-keygen` makes and inspects keys and looks hosts up in `known_hosts`. `ssh-agent` holds unlocked private keys in memory. `ssh-add` loads, lists or removes keys. `ssh-copy-id` appends a public key and sets safe permissions. | ADDED |
| R19 | ssh | ssh | An exit status of 255 always means `ssh` itself failed. Any other number came from the remote command. | 255 usually means `ssh` itself failed. Any other number came from the remote command. A remote command can also end with 255, so 255 alone does not prove that `ssh` failed. | CHANGED |
| R20 | ssh | ssh | The `ssh` card in the next section still says the exit status is the remote command’s status, or 255 for an `ssh` failure. | That card sentence is unchanged, while this section now says 255 alone does not prove `ssh` failed. | CHANGED |
| R21 | ssh | whose-shell-expands-what | `ssh pi htop` or `ssh pi sudo nano /etc/hosts` fail with “Pseudo-terminal will not be allocated” or garbled output, because a remote command gets no terminal by default. | Those commands often fail or print garbled output: `htop` needs a terminal, and `sudo` may refuse without one. “Pseudo-terminal will not be allocated” appears when a terminal was asked for and the local input is not one, for example `ssh -t` in a pipe. | CHANGED |
| R22 | ssh | jump-hosts-reaching-a-machine-behind-another | The jump host sees only ciphertext and never holds the student’s keys, which is why `ProxyJump` is safer than agent forwarding. | The jump host sees only ciphertext and never holds the student’s keys. The “safer than agent forwarding” clause is gone from this sentence. | CHANGED |
| R23 | ssh | jump-hosts-reaching-a-machine-behind-another | Agent forwarding is not explained in this section. The `ssh-agent` card said anyone with root on the remote machine can use the forwarded agent, and to prefer `ProxyJump`. | Agent forwarding (`ssh -A` or `ForwardAgent`) lends the first hop the keys in the local agent. The private key stays on the Mac. Anyone who can use the student’s account, or root, on the first hop can ask the agent to sign while the session is open. Prefer `ProxyJump`. | ADDED |
| R24 | ssh | scp | A bare `host:` means the remote home directory. | A bare `host:` means the remote home folder. Unix still calls that a directory in paths and messages. | ADDED |
| R25 | ssh | recipes | The recipe ranks source IPs of failed password attempts. | The recipe ranks source addresses. `journalctl` reads the journal. Linux services come later in the book. | ADDED |
| R26 | ssh | hardening | The drop-in paragraph does not say what `systemctl` is. The danger box already uses `sudo systemctl reload ssh`. | `systemctl` is the command that starts, stops and reloads those Linux services. | ADDED |
| R27 | ssh | practice | Checkpoint: 255 is reserved for failures of `ssh` itself. Statuses from 0 to 254 come from the remote command. | When the host cannot be reached, `ssh` reports 255. A reachable remote command usually returns its own status, often 0 to 254, but a remote command may also return 255. | CHANGED |
| R28 | ssh | reference | No command-reference section. | The cards of `ssh-keygen`, `ssh-agent`, `ssh-add` and `ssh-copy-id` are for looking a command up after the lesson. | ADDED |
| R29 | ssh | ref-agent | These four cards were not in a reference section. | The four cards appear here with the same commands, flags, examples and gotchas they had under ssh-agent, including never accept a blind overwrite, `-R` does not remove the cause of a host-key change, prefer `ProxyJump` to `-A`, and always name the key file for `ssh-copy-id`. | ADDED |
| R30 | ssh | your-keys-and-what-you-already-trust | `ssh-keygen -lf ~/.ssh/id_ed25519.pub`. The first command shows the fingerprint of the public key. | `ssh-keygen -lf ~/.ssh/id_ed25519_lab.pub`. The first command shows the fingerprint of the lab public key. | CHANGED |
| R31 | ssh | glossary-and-next-steps | Next is VPNs and Tunnels. Later, Troubleshooting puts every tool from this part to work on where the network is broken. | Next is VPNs and Tunnels. After that, Switching and Routing shows how those packets find a way. The Troubleshooting pointer is gone. | CHANGED |
| R32 | vpn | chapter | No `needs`. No `summary`. | Needs `ssh`, `net-reach`, `addressing`. | ADDED |
| R33 | vpn | chapter | No chapter summary. | A VPN encrypts the path from the Mac to the VPN server. Whoever runs that server can see what the café and the ISP could have seen. | ADDED |
| R34 | vpn | chapter | No chapter summary. | A tunnel wraps an inner packet inside an outer one. Extra headers force a smaller MTU. A PMTU black hole is small packets working while large ones hang. | ADDED |
| R35 | vpn | chapter | No chapter summary. | WireGuard names peers by public key. `AllowedIPs` is both the route and the access list. `wg show` proves a handshake and rising transfer counts. | ADDED |
| R36 | vpn | chapter | No chapter summary. | IPsec is the common language of routers from different makers. OpenVPN can look like HTTPS on TCP 443. PPTP is broken. | ADDED |
| R37 | vpn | chapter | No chapter summary. | A green icon is not proof. Check DNS, IPv6 and the route of a real destination, and use a kill switch if a dropped tunnel must not fall back. | ADDED |
| R38 | vpn | wireguard | The glance table names Curve25519, Noise “IK”, BLAKE2s, HKDF and an optional pre-shared key, without defining them. | A Noise “IK” handshake is a short exchange in which the initiator already knows the responder’s public key. Curve25519 is the elliptic-curve key exchange. BLAKE2s is the hash. HKDF turns shared secrets into session keys. A pre-shared key is an extra secret both ends already know, mixed into that handshake. | ADDED |
| R39 | vpn | wg-config | The Pi config comment says the `PostUp` lines let the Pi forward packets and hide them behind its own address. `sysctl` and `iptables ... MASQUERADE` are not explained in prose. | `sysctl -w net.ipv4.ip_forward=1` lets the Pi forward packets that are not for itself. `iptables ... MASQUERADE` is NAT: it rewrites the source to the Pi’s own address so the home LAN can answer. NAT was already met in How Networks Work. | ADDED |
| R40 | vpn | handshakes | The heading is “Setting up a tunnel, step by step”. | The heading is “Handshakes: how both ends agree on keys”. The section id is still `handshakes`. | CHANGED |
| R41 | vpn | handshakes | An exposed WireGuard server is a smaller target than an exposed SSL VPN appliance. | An SSL VPN appliance is a commercial gateway that speaks TLS. | ADDED |
| R42 | vpn | safety | A mesh service sees the device list. | A mesh service joins devices through a provider and sees the device list. | ADDED |
| R43 | vpn | practice | The project says to start WireGuard with `sudo systemctl enable --now wg-quick@wg0`. It does not say the project needs Linux, `apt` or `systemctl`. | `systemctl` is the Linux service manager. This project needs a Linux machine, `apt` and that command. | ADDED |
| R44 | vpn | next | After Troubleshooting, the Wireshark chapter lets the student see tunnels from the outside, and the Nmap chapter covers scanning what the tunnel exposes. | Those Wireshark and Nmap pointers are gone. The student can now say what a VPN hides, build a WireGuard tunnel and check it for leaks. | LOST |
| R45 | vpn | next | No closing statement of what the student can now do. | The student can now say what a VPN hides, build a WireGuard tunnel and check it for leaks. | ADDED |
| R46 | routing | chapter | No `needs`. No `summary`. | Needs `addressing`, `networks`, `algorithms`. | ADDED |
| R47 | routing | chapter | No chapter summary. | Spanning tree keeps spare cables unused so a broadcast cannot circle. A VLAN is a number on a frame, and only ports with that number receive it. | ADDED |
| R48 | routing | chapter | No chapter summary. | A router searches every matching route and keeps the longest prefix. The same rule is why a more precise hijack wins. | ADDED |
| R49 | routing | chapter | No chapter summary. | Inside one organisation, distance vector spreads rumours of distance, and OSPF floods a map and runs Dijkstra’s method. | ADDED |
| R50 | routing | chapter | No chapter summary. | Between organisations, BGP announces address ranges and the chain of networks. RPKI checks who may announce a range, not every step of the path. | ADDED |
| R51 | routing | chapter | No chapter summary. | Anycast puts one address in many places. MPLS forwards on a label, and VXLAN wraps a customer frame. NTP sets a clock from four timestamps. | ADDED |
| R52 | routing | opener | The chapter opens with the packet to Japan. | A VPN carries packets to another network, and those packets still have to find a way. | ADDED |
| R53 | routing | lan | The VLAN paragraph does not define access port, trunk or native VLAN. The lab already tells the student to follow a frame through an access port and a trunk and to change the native VLAN. | An access port belongs to one VLAN and sends frames untagged. A trunk carries several VLANs on one cable and tags each frame. The native VLAN is the one VLAN a trunk may send untagged. | ADDED |
| R54 | routing | lan | The “Two exits” subsection has only the VRRP lab. It does not say what VRRP is. | Two routers can share one exit address. VRRP, the Virtual Router Redundancy Protocol, lets the second take that address when the first fails. | ADDED |
| R55 | routing | forwarding | The ECMP lab already says that if several ways are equally good, use them all but keep each conversation on one. The name ECMP is not in the prose. | When several routes are equally good, ECMP, equal-cost multi-path, uses them all and keeps each conversation on one path. | ADDED |
| R56 | routing | learning | The first school believes in rumour. The second distributes facts. The names distance vector and OSPF are not in this section. | The first school is distance vector, which believes in rumour. The second is OSPF, Open Shortest Path First, which distributes facts. | ADDED |
| R57 | routing | learning | Dijkstra’s method is the same one that finds the way in a map application. | Dijkstra’s method is one the student already used on graphs. A router runs the same search on the map of its own organisation. The map-application comparison is gone. | CHANGED |
| R58 | routing | anycast | The heading is “One address in a hundred places”. The body never uses the name anycast. | The heading is “Anycast: one address in a hundred places”. | ADDED |
| R59 | routing | overlays | Providers attach a short label; the name MPLS is not in this section. | MPLS, Multiprotocol Label Switching, attaches a short label at the entrance, and inside only the label is read. | ADDED |
| R60 | routing | overlays | The data-centre solution is a packet in a packet with the customer number on the envelope. The name VXLAN is not in this section. | VXLAN wraps the customer’s Ethernet frame in a UDP packet, with the customer number on the envelope. | ADDED |
| R61 | routing | time | The network supplies the right time. The name NTP is not in this section. | NTP, the Network Time Protocol, supplies that time. | ADDED |
| R62 | routing | practice | The project says to install containerlab and describe four routers with FRRouting, and to use `vtysh`. It does not define container, FRRouting or `vtysh`. | A container is a Linux process kept apart from the rest of the machine; Containers explains them later. FRRouting is a routing suite. `vtysh` is the FRRouting shell. | ADDED |
| R63 | routing | glossary-and-next-steps | Next: Troubleshooting a Network. | A packet can get stuck in a loop, take a lying route, or vanish because an envelope made it too large. Next: Troubleshooting a Network finds the layer that failed. | ADDED |

ssh / remote-login: no findings.
ssh / the-public-key-and-the-server-side: no findings.
ssh / config: no findings.
ssh / matching-rules-that-surprise-people: no findings.
ssh / copy: no findings.
ssh / sftp: no findings.
ssh / rsync: no findings.
ssh / tunnels: no findings.
ssh / local-forward-l-bring-a-remote-service-to-your-mac: no findings.
ssh / remote-forward-r-publish-a-local-service-on-the-server: no findings.
ssh / dynamic-forward-d-a-socks-proxy: no findings.
ssh / tmux: no findings.
ssh / mistakes: no findings.
ssh / real: no findings.
ssh / the-handshake-narrated: no findings.
vpn / what: no findings.
vpn / tunnel: no findings.
vpn / mtu: no findings.
vpn / wg-keys: no findings.
vpn / wg-up: no findings.
vpn / ipsec: no findings.
vpn / openvpn: no findings.
vpn / choose: no findings.
vpn / leaks: no findings.
vpn / wire: no findings.
vpn / sim: no findings.
vpn / real: no findings.
routing / bgp: no findings.
routing / real: no findings.