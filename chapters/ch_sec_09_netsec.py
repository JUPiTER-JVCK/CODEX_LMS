from apex import LAB
from lib import *

# Defensive Security: the map of network defences after threat modelling.
# What protects which layer, how firewalls decide, why we segment, what IDS and IPS see, how Wi-Fi and zero trust change the model.

blocks = [
    P('''[Threat Modelling](#sec-threat) left you with a drawing and a dashed line wherever data cross from one zone of trust to another. On a network those lines are the places a control can stand. Cryptography protects data; **network security** decides who may reach it in the first place and what can be seen on the way. This chapter is the map of network security. It starts with the threats a network faces and the idea of **defence in depth**, shows which protection lives at which layer (where TLS, IPsec, Wi-Fi encryption and firewalls each sit), and then
    covers the controls you will actually configure: **firewalls** (with two labs and a rule evaluator you write), **segmentation** and DMZs, **IDS and IPS**, **wireless** security, and **zero trust**. It ends with a table that maps attacks from other chapters, some of them later in the book, to the control that stops them. [TLS](#tls) and [IPsec](#ipsec), already read in Cryptography, go deep on the two big protocols, and two tools from the Networking part show you what these controls look like on the wire: [Wireshark](#wireshark) and [Nmap](#nmap).'''),

    H2('Threats and the layers that stop them', 'model'),
    P('''Every network attack is an attack on one of the goals from [the foundations chapter](#crypto), carried out at some layer. Name the goal and the layer and the right control is usually obvious:'''),
    TABLE(['Goal attacked', 'Typical attack', 'Where it happens', 'Controls'], [
        ['**Confidentiality**', 'eavesdropping, packet capture, clear-text credentials', 'any shared link: Wi-Fi, a hub, a tap, an ISP', 'encryption at the right layer: WPA3, TLS, SSH, IPsec, WireGuard'],
        ['**Integrity / authenticity**', 'spoofing (ARP, DHCP, DNS, IP), man in the middle, session hijack', 'layers 2 to 7', 'authenticated protocols; dynamic ARP inspection (DAI) and DHCP snooping (the switch records which port may answer DHCP); DNSSEC; certificates; signatures'],
        ['**Availability**', 'floods and DoS, resource exhaustion, link cuts', 'layers 3 to 7', 'rate limiting, SYN cookies (a cookie that lets a server survive a flood of half-open connections), anycast and CDNs, redundancy'],
        ['**Access**', 'scanning, exploiting an exposed service, lateral movement after a breach', 'the whole path', 'firewalls, segmentation, patching, least privilege, zero trust'],
    ], 'Threats on a network'),
    P('''No single control is enough, so you use several that fail differently: **defence in depth**. A firewall that drops everything but port 443 does nothing about a vulnerable web application; TLS does nothing about a stolen password; segmentation does nothing about a user who is tricked into running malware. The skill is choosing layers whose failures do not line up.'''),
    TABLE(['Layer', 'Encryption', 'Other defences'], [
        ['7, application', 'SSH; S/MIME and PGP protect single messages', 'web application firewall, proxies, input validation'],
        ['4 to 6, transport and session', 'TLS, DTLS, QUIC (with TLS 1.3 inside)', 'stateful firewalls, SYN cookies, rate limits'],
        ['3, network', 'IPsec, WireGuard', 'packet filters and ACLs, uRPF (unicast reverse-path forwarding: drop a packet whose source could not have arrived on that interface), routing security'],
        ['2, data link', 'WPA3, MACsec (802.1AE)', '802.1X, port security (a limit on addresses per switch port), DHCP snooping (the switch records which port may answer DHCP), dynamic ARP inspection, VLANs'],
        ['1, physical', '–', 'locked rooms and cabinets, disabled ports, cable and tap detection'],
    ], 'What protects each layer'),
    P('''Each kind of encryption protects what is above it and nothing below. **TLS** protects an application's data end to end, but a Wi-Fi attacker still sees the IP addresses, the DNS lookups and the TLS server name. **IPsec** or **WireGuard** hides everything above layer 3, but only between the two tunnel ends. **WPA3** protects the wireless hop only: the access point decrypts it. Pick the layer by asking *which hop do I not trust?*'''),

    H2('Firewalls', 'firewalls'),
    P('''A **firewall** is a policy enforcement point: it looks at traffic crossing it and applies rules to allow, drop or reject it. Where it sits and how much it understands define its kinds:'''),
    TABLE(['Kind', 'What it looks at', 'Strength', 'Limit'], [
        ['**Packet filter** (stateless ACL)', 'each packet alone: addresses, protocol, ports, flags', 'very fast; in every router and switch', 'cannot tell a reply from a new connection, so return traffic needs its own rules'],
        ['**Stateful firewall**', 'packets *and* a table of connections: a reply is allowed because the outbound request was', 'the default today (`pf`, `nftables` with `ct state`, every home router)', 'sees ports, not meaning: a tunnel over 443 passes'],
        ['**Next-generation firewall (NGFW)**', 'application identity (deep packet inspection), users, URLs, sometimes TLS inspection', 'rules like "allow Zoom, deny BitTorrent"', 'cost; blind to traffic it cannot decrypt; inspection breaks end-to-end trust'],
        ['**Web application firewall (WAF)**', 'HTTP requests and responses', 'blocks SQL injection and XSS patterns', 'a patch for bad code, not a substitute for fixing it'],
        ['**Host firewall**', 'traffic to and from one machine, often per program', 'works wherever the machine goes (macOS Application Firewall, Windows Defender Firewall, `ufw`)', 'only as strong as the machine; malware can disable it'],
    ], 'Kinds of firewall'),
    P('''Three rules govern a good rule set. Rules are evaluated **in order and the first match wins**, so specific rules go before general ones. The last rule is **default deny**: anything not explicitly allowed is dropped. And control **egress** (outbound) as well as ingress: most malware needs to call home, and a server that can reach only what it must is a server that cannot exfiltrate easily. (NAT, by the way, is not a firewall: it rewrites addresses; the stateful behaviour that makes it *look* protective is a side effect.)'''),
    P('Whoever puts a general permission above a special prohibition has no prohibition. The first lab uses `iptables`, the older rule language of Linux, and starts with exactly this mistake:'),
    LAB('firewall', 'The attacker gets in although a rule forbids it. Find out why, and repair it by moving one line. Then let the normal traffic through again.'),
    P('''In the second lab, change the rule order, switch the firewall between stateless and stateful, and send packets at it. Pay attention to which rule matched, and to what happens to the *reply* of an allowed connection:'''),
    WIDGET('fwlab'),
    P('''Here is the same logic in about thirty lines. The `decide` function is what every packet filter does; the state table is what turns it into a stateful firewall:'''),
    RUN('''
    import ipaddress

    RULES = [
        ("allow", "tcp", "any",         "10.0.0.5/32", 443),      # the public web server
        ("allow", "tcp", "10.0.1.0/24", "10.0.0.5/32", 22),       # ssh only from the admin subnet
        ("deny",  "any", "any",         "10.0.0.0/24", None),     # nothing else may reach the server network
        ("allow", "any", "10.0.0.0/24", "any",         None),     # the server network may talk out
    ]

    def in_net(addr, net):
        return net == "any" or ipaddress.ip_address(addr) in ipaddress.ip_network(net)

    def decide(rules, pkt):
        for number, (action, proto, src, dst, port) in enumerate(rules, 1):
            if proto in ("any", pkt["proto"]) and in_net(pkt["src"], src) and in_net(pkt["dst"], dst) and (port is None or port == pkt["dport"]):
                return action, number                                          # the FIRST match wins
        return "deny", 0                                                       # default deny

    def show(label, pkt, result):
        print(f"{label:34} {pkt['src']:>12} -> {pkt['dst']:<12} {pkt['proto']}/{pkt['dport']:<5} {result[0]:5} (rule {result[1]})")

    web   = dict(src="203.0.113.9", dst="10.0.0.5", proto="tcp", dport=443)
    ssh_x = dict(src="203.0.113.9", dst="10.0.0.5", proto="tcp", dport=22)
    ssh_a = dict(src="10.0.1.7",    dst="10.0.0.5", proto="tcp", dport=22)
    sql   = dict(src="203.0.113.9", dst="10.0.0.5", proto="tcp", dport=3306)
    for label, p in [("web from the internet", web), ("ssh from the internet", ssh_x), ("ssh from the admin subnet", ssh_a), ("database port from the internet", sql)]:
        show(label, p, decide(RULES, p))

    # A server asks an outside host for an update. The reply comes back to a random high port:
    out = dict(src="10.0.0.9", dst="198.51.100.4", proto="tcp", dport=443, sport=51514)
    reply = dict(src="198.51.100.4", dst="10.0.0.9", proto="tcp", dport=51514)
    print()
    show("request out", out, decide(RULES, out))
    show("reply back, STATELESS", reply, decide(RULES, reply))                     # rule 3 drops it: the update breaks
    state = {(out["dst"], out["dport"], out["src"], out["sport"])}                 # remember the connection the request opened
    allowed = (reply["src"], 443, reply["dst"], reply["dport"]) in state
    print(f"{'reply back, STATEFUL':34} {reply['src']:>12} -> {reply['dst']:<12} tcp/{reply['dport']:<5} {'allow' if allowed else 'deny':5} (found in the state table)")
    '''),
    P('''Real rule sets are written in the firewall's own language. On a Mac that language is `pf`, the same engine as OpenBSD. `pf` evaluates rules from first to last, and the last matching rule decides, unless a rule says `quick`. The sample below starts with `block in all`, and the later `pass` rules are the ones that allow SSH and the web ports. Linux `nftables` uses the first match, like the exercise above. Treat them as teaching samples: load a new `pf` ruleset on your main Mac only after `sudo pfctl -nf file` parses it, and preferably test in a virtual machine, because a mistake can cut you off or interfere with Apple's own rules.'''),
    FILE('pf.conf (sample)', '''
    # Default: drop everything arriving, allow everything leaving, and remember connections
    set skip on lo0
    block in all
    pass out all keep state

    # ssh only from the admin subnet; the web server for everyone
    pass in proto tcp from 192.168.1.0/24 to any port 22 keep state
    pass in proto tcp to any port { 80, 443 } keep state
    '''),
    FILE('nftables.conf (sample)', '''
    table inet filter {
      chain input {
        type filter hook input priority 0; policy drop;          # default deny
        ct state established,related accept                       # replies to connections we started: the "stateful" rule
        iif lo accept
        icmp type echo-request limit rate 5/second accept         # allow ping, but rate-limited
        tcp dport 22 ip saddr 192.168.1.0/24 accept               # ssh only from the admin subnet
        tcp dport { 80, 443 } accept
      }
      chain forward { type filter hook forward priority 0; policy drop; }
      chain output  { type filter hook output  priority 0; policy accept; }
    }
    '''),
    TERM('''
    $ sudo pfctl -nf pf.conf && echo "syntax ok"
    syntax ok
    $ sudo pfctl -sr
    block drop in all
    pass out all flags S/SA keep state
    pass in proto tcp from 192.168.1.0/24 to any port = ssh flags S/SA keep state
    pass in proto tcp from any to any port = http flags S/SA keep state
    pass in proto tcp from any to any port = https flags S/SA keep state
    $ sudo nft list ruleset | head -6
    table inet filter {
        chain input {
            type filter hook input priority filter; policy drop;
            ct state established,related accept
            iif "lo" accept
    '''),
    CALLOUT('tip', 'Test the firewall you built', '''A rule set is a claim. Check it from outside with [the Nmap chapter](#nmap)'s techniques: `nmap -Pn -p- your-host` lists what is reachable, and `nmap -sA` helps tell stateless from stateful filtering. For your own router or a lab, that is the audit; for networks you do not own, you need written permission first.'''),
    H2('Segmentation: limiting the blast radius', 'segmentation'),
    P('''Firewalls are strongest between zones that have different trust. **Network segmentation** splits one flat network into separate subnets or VLANs, with a firewall between them, so a compromised device can reach only its own segment. It does not stop the first break-in; it stops the second step. A flat network turns one infected printer into access to everything.'''),
    ASCII('''
      ⟪r:internet⟫
          │
      ⟪y:perimeter firewall⟫  ◀── default deny inbound; allow only what the DMZ publishes
          │
      ⟪b:DMZ (screened subnet)⟫   web server, mail relay, reverse proxy: reachable from outside, trusted by nobody inside
          │
      ⟪y:internal firewall⟫   ◀── the DMZ may reach the app tier only on the ports it needs; never the reverse
          ├──▶ ⟪g:servers⟫     app and database tier: no direct internet access, patched from a repository
          ├──▶ ⟪g:users⟫       laptops and phones: outbound only, no inbound from other segments
          └──▶ ⟪r:IoT and guests⟫  cameras, TVs, visitors: internet only, isolated from everything else
    '''),
    UL('**DMZ** (screened subnet): the zone for things that must be reachable from outside. Assume anything in it will eventually be compromised, and put nothing sensitive there.',
       '**VLANs and subnets** are the mechanism; the *firewall rules between them* are the security. A VLAN with a router that passes everything is only organisation.',
       '**Microsegmentation** applies the same idea per workload, with host firewalls, cloud security groups and Kubernetes network policies, so even servers in one subnet talk only to what they need.',
       '**At home**, the three-network rule is the best return for the effort: trusted devices, a separate guest network, and a separate network for IoT gadgets that you never trust and cannot patch.',
       '**Verify it.** Scan from each segment to each other with Nmap, and compare the result to the policy you meant to write. Misconfigured segmentation is far more common than no segmentation.'),
    P('''Try it. Pick a policy, take over a host, and see what the attacker can reach. Start with the flat network and click the camera; then try the segmented policies, and finally turn on lateral movement to see how a chain of compromises changes the answer.'''),
    WIDGET('segmentlab'),

    H2('IDS and IPS: watching for the attack', 'ids'),
    P('''Firewalls enforce policy; **intrusion detection systems (IDS)** look for attacks inside the traffic that policy allowed. An **intrusion prevention system (IPS)** is an IDS placed in line, so it can also drop. A **network IDS** (Suricata, Snort, Zeek) watches a mirror of the traffic (a switch **SPAN port** or a network **tap**); a **host IDS** (OSSEC, Wazuh, auditd, file-integrity monitors) watches one machine's logs and files.'''),
    TABLE(['Method', 'How it detects', 'Good at', 'Weak at'], [
        ['**Signature**', 'matches known patterns: a byte sequence, a header combination, a known exploit string', 'known attacks, with few false alarms', 'anything new; slightly modified attacks'],
        ['**Anomaly**', 'learns what is normal and flags deviations: traffic volume, a new destination, an odd DNS pattern', 'new and unusual behaviour', 'false positives; needs a good baseline'],
        ['**Metadata and fingerprints**', 'TLS client fingerprints (JA4), certificate details, flow records (NetFlow/IPFIX), DNS names', 'seeing malware in **encrypted** traffic, without decrypting', 'cannot see inside the payload'],
    ], 'How detection works'),
    P('''Where the sensor sits decides what it can do. A passive IDS watches a copy of the traffic; an inline IPS sits on the path and can drop packets, at the price of being able to block real traffic:'''),
    ASCII('''
      ⟪b:Detection (a copy of the traffic)⟫

       internet ──▶ [ firewall ] ──▶ [ core switch ] ──▶ servers
                                          │
                                          │  SPAN port / network tap: a COPY
                                          ▼
                                   ⟪c:[ IDS sensor ]⟫ ──▶ alerts ──▶ SIEM (a system that collects events from many machines), on-call person

      ⟪b:Prevention (in line)⟫

       internet ──▶ [ firewall ] ──▶ ⟪r:[ IPS ]⟫ ──▶ [ core switch ] ──▶ servers
                                      ⟪d:can drop a packet: a false positive blocks real traffic⟫
    '''),
    P('''A signature is a short rule. This Suricata rule raises an alert when a single source sends five TCP SYN packets to port 22 in a minute. A SYN is the first packet of a connection attempt. `flow:established` would count later packets of a login instead, and one ordinary login sends more than five. It is the network version of the `fail2ban` and log-triage exercises that you will do in [Defending Your Mac and Servers](#defend):'''),
    FILE('local.rules (Suricata)', '''
    alert tcp $EXTERNAL_NET any -> $HOME_NET 22 (msg:"SSH brute force: 5 attempts in 60 seconds"; flow:to_server; flags:S,12; \\
        threshold:type both, track by_src, count 5, seconds 60; classtype:attempted-admin; sid:1000001; rev:1;)
    '''),
    P('''Two honest limitations. First, **encryption blinds a network IDS**: since almost everything is TLS now, the payload is invisible, which is why detection moves towards metadata, endpoints and DNS. Second, **an alert is only useful if someone reads it**: tune out the noise, and send the rest to a place with an owner. A SIEM, explained in [Detection: Notice in Time](#sec-detect/correlation), is that place. The packet cases in [the Wireshark chapter](#wireshark) and [Detection: Notice in Time](#sec-detect), later in this part, show what to look for. [Defence and Reporting](#hack-blue), later in Ethical Hacking, does the same for the attacks of that part, and shows how to write it up.'''),

    H2('Who may join the network: Wi-Fi and 802.1X', 'access'),
    P('''Wireless is the easiest network to attack, because the "cable" is the air. Its security has been rebuilt several times, and the history is a lesson in cipher failure:'''),
    TABLE(['Standard', 'Encryption and authentication', 'Status'], [
        ['**WEP** (1997)', 'RC4 with a 24-bit IV and a static key', '**broken in minutes**: the IV repeats, which is a two-time pad (see [the classical-ciphers chapter](#crypto-classical)). Never use'],
        ['**WPA** (2003)', 'TKIP, a patch over RC4', 'deprecated'],
        ['**WPA2-Personal** (2004)', 'AES-CCMP; a shared passphrase', 'the baseline. A captured handshake can be attacked offline, so the passphrase must be long; KRACK (2017) was fixed by patches'],
        ['**WPA2/3-Enterprise**', '802.1X with EAP: each user or device authenticates to a RADIUS server, with its own keys', 'the right choice for organisations; EAP-TLS uses client certificates'],
        ['**WPA3-Personal** (2018)', 'SAE (a password-authenticated key exchange, based on Dragonfly); forward secrecy', 'resists offline guessing; use where devices support it'],
        ['**Enhanced Open (OWE)**', 'an unauthenticated key exchange for open networks', 'encrypts against passive snooping on a café network, but proves nothing about who runs it'],
    ], 'Wi-Fi security through the years'),
    P('''For wired and wireless alike, **802.1X** is the way to decide *who* may connect: the switch or access point passes the device's credentials to a RADIUS server before it grants network access, and can place it in a VLAN according to the answer. Combined with certificates (PKI chapter), it replaces "anyone with the password" with "this specific, managed device".'''),

    H2('Zero trust: no network is trusted', 'zerotrust'),
    P('''The old model was a castle: a hard perimeter and a trusted inside. It fails because attackers get inside (phishing, a stolen laptop, a compromised supplier), and because the "inside" is now laptops in cafés and services in several clouds. **Zero trust** drops the idea that location equals trust:'''),
    UL('**Verify explicitly:** every request is authenticated and authorised using identity, device health, location and the sensitivity of what is asked for, whether it comes from the office or the café.',
       '**Least privilege:** access is narrow, just in time and re-checked, rather than "on the VPN means everything".',
       '**Assume breach:** segment, encrypt internal traffic, log everything, and design for the day an inside machine is hostile.'),
    P('''In practice that means identity-aware proxies and **ZTNA** (zero-trust network access) in place of a flat VPN, **mutual TLS** between services using certificates from your own CA, short-lived credentials, and device-posture checks. A VPN is still a useful tunnel (see [the VPNs chapter](#vpn)), but "connected to the VPN" stops being a reason to trust a request.'''),

    H2('Other controls worth knowing', 'others'),
    TABLE(['Control', 'What it does', 'Notes'], [
        ['**DNS security**', 'DNSSEC signs records; DoT and DoH encrypt queries; a protective resolver blocks known-bad names (RPZ, sinkholes)', 'DNS is the most abused egress channel: monitor it. See [DNS](#dns) and [DNS Through an Attacker’s Eyes](#hack-dns)'],
        ['**DoS defences**', 'rate limiting, SYN cookies, connection limits, anycast and scrubbing in a CDN', 'volume attacks need capacity you do not own: buy it'],
        ['**Proxies and TLS inspection**', 'an explicit proxy filters and logs outbound web traffic; inspection decrypts it with a locally trusted CA', 'powerful and controversial: it breaks end-to-end encryption, and is a high-value target itself'],
        ['**Email authentication**', 'SPF, DKIM, DMARC', 'see [DNS Through an Attacker’s Eyes](#hack-dns); most intrusions start with email'],
        ['**Monitoring and logging**', 'NetFlow/IPFIX, Zeek logs, firewall logs, DNS logs, to a place an attacker cannot erase', 'you cannot defend what you cannot see; this is also what makes incident response possible'],
        ['**Patching and exposure management**', 'know what is reachable and keep it updated', '[the Nmap chapter](#nmap)\'s exposure report is the audit for this'],
    ], 'More controls'),

    H2('Which control stops which attack?', 'matrix'),
    P('''Here is the whole map in one table. Each row is an attack from another chapter of the book, the weakness that makes it work, and the control that closes it. Links to Ethical Hacking lead ahead, to a later part. Follow the links for the demonstration:'''),
    TABLE(['Attack', 'Why it works', 'Controls', 'Where it is shown'], [
        ['**Clear-text credentials** on the wire', 'HTTP, FTP, Telnet send passwords unprotected', 'TLS or SSH everywhere; HSTS', '[Wireshark, case 1](#wireshark); [TLS](#tls)'],
        ['**ARP spoofing**', 'ARP has no authentication', 'dynamic ARP inspection, port security, 802.1X; encrypted protocols limit the damage', '[Wireshark](#wireshark); [Spoofing and MITM](#hack-spoof), later'],
        ['**Rogue DHCP**', 'any host can answer a DHCP request', 'DHCP snooping on the switch', '[Spoofing and MITM](#hack-spoof), later'],
        ['**MAC flooding**', 'a switch fills its address table with invented hardware addresses', 'port security (limit MACs per port)', '[Spoofing and MITM](#hack-spoof), later'],
        ['**Port scan and service discovery**', 'every open port answers', 'default-deny firewall; IDS; close services', '[Nmap](#nmap); [Active reconnaissance](#hack-enum), later'],
        ['**SSH brute force**', 'passwords can be guessed', 'keys only, `fail2ban`, rate limits, IDS rule', '[SSH](#hack-ssh), later; [Defending](#defend), later in this part'],
        ['**DNS tunnelling / exfiltration**', 'DNS is almost always allowed out', 'egress filtering, DNS monitoring, protective DNS', '[Wireshark, case 4](#wireshark); [DNS attacks](#hack-dns), later'],
        ['**Man in the middle on a café network**', 'an on-path attacker sees and alters traffic', 'TLS with validation; a VPN; WPA3', '[TLS](#tls); [VPNs](#vpn)'],
        ['**Lateral movement**', 'a flat network trusts everything inside', 'segmentation, microsegmentation, zero trust, least privilege', '[Privilege escalation](#hack-priv), later'],
        ['**SYN flood**', 'a flood of half-open TCP connections exhausts a server', 'SYN cookies, rate limits, a CDN', 'this chapter'],
        ['**DNS amplification**', 'an open service answers a small spoofed query with a much larger reply', 'source-address validation (BCP 38), and close or limit the amplifying service', 'this chapter'],
        ['**Hash length extension**', 'SHA-256(secret ‖ message) can be continued without the secret', 'HMAC, not a hash of the secret and the message', '[Hash functions](#crypto-hashing)'],
    ], 'Attacks, weaknesses and controls'),

    H2('Practice', 'practice'),
    EX('netsec-ex-firewall-rules', 'Write the rule evaluator', 'py',
       '''Write `decide(rules, pkt)` for a list of rules `(action, proto, src, dst, port)` where `proto` is `"tcp"`, `"udp"` or `"any"`, `src` and `dst` are CIDR strings or `"any"`, and `port` is a destination port or `None` for any. Rules are checked **in order, first match wins**; if nothing matches the result is `"deny"`. Return a tuple `(action, rule_number)` with 1-based rule numbers, and `0` for the default. Use the `ipaddress` module.''',
       '''
       import ipaddress

       RULES = [
           ("allow", "tcp", "any", "10.0.0.5/32", 443),
           ("allow", "tcp", "10.0.1.0/24", "10.0.0.5/32", 22),
           ("deny", "any", "any", "10.0.0.0/24", None),
           ("allow", "any", "10.0.0.0/24", "any", None),
       ]

       def in_net(addr, net):
           return net == "any" or ipaddress.ip_address(addr) in ipaddress.ip_network(net)

       def decide(rules, pkt):
           for number, (action, proto, src, dst, port) in enumerate(rules, 1):
               if (proto in ("any", pkt["proto"]) and in_net(pkt["src"], src)
                       and in_net(pkt["dst"], dst) and (port is None or port == pkt["dport"])):
                   return action, number
           return "deny", 0

       print(decide(RULES, {"src": "10.0.1.7", "dst": "10.0.0.5", "proto": "tcp", "dport": 22}))
       ''',
       hints=['Loop with `enumerate(rules, 1)` and return as soon as every field of a rule matches.', '`ipaddress.ip_address(a) in ipaddress.ip_network(cidr)` tests CIDR membership; treat `"any"` and `None` as wildcards.'],
       why='''Order is the whole game. Swap rules 2 and 3 and the admin subnet can no longer reach SSH, because the broad deny matches first. Real firewalls add more fields (interface, flags, state), but the algorithm is exactly this loop, and the same shape sits behind ACLs and `iptables` chains. A security group has only allow rules, and their order does not matter.''',
       starter='''
       import ipaddress

       RULES = [
           ("allow", "tcp", "any", "10.0.0.5/32", 443),
           ("allow", "tcp", "10.0.1.0/24", "10.0.0.5/32", 22),
           ("deny", "any", "any", "10.0.0.0/24", None),
           ("allow", "any", "10.0.0.0/24", "any", None),
       ]

       def decide(rules, pkt):
           return "deny", 0
       ''',
       check='''
       P = lambda s, d, pr, dp: {"src": s, "dst": d, "proto": pr, "dport": dp}
       assert decide(RULES, P("203.0.113.9", "10.0.0.5", "tcp", 443)) == ("allow", 1), "Rule 1 allows the web server"
       assert decide(RULES, P("203.0.113.9", "10.0.0.5", "tcp", 22)) == ("deny", 3), "ssh from outside hits the broad deny (rule 3)"
       assert decide(RULES, P("10.0.1.7", "10.0.0.5", "tcp", 22)) == ("allow", 2), "ssh from the admin subnet is allowed by rule 2"
       assert decide(RULES, P("10.0.0.9", "198.51.100.4", "tcp", 443)) == ("allow", 4), "the server network may talk out"
       assert decide(RULES, P("192.0.2.1", "192.0.2.2", "udp", 53)) == ("deny", 0), "no match: default deny, rule number 0"
       assert decide([("allow", "any", "any", "any", None)], P("1.1.1.1", "2.2.2.2", "udp", 1)) == ("allow", 1), "'any' matches every protocol"
       assert decide([("deny", "any", "any", "any", None), ("allow", "any", "any", "any", None)], P("1.1.1.1", "2.2.2.2", "tcp", 1)) == ("deny", 1), "First match wins"
       assert "allow" in out, "Print the decision"
       '''),

    EX('netsec-ex-match-controls', 'Choose the control', 'think',
       '''For each incident, name the **layer** where it happens and the **first control** you would add: (a) a visitor plugs a laptop into a meeting-room socket and reaches the finance servers; (b) the database server was reachable from the internet because of a rule left open; (c) a stolen laptop is used from home to read internal documents; (d) a camera on the IoT network starts scanning the rest of the network; (e) users on café Wi-Fi are redirected to a fake login page.''',
       '''(a) layer 1-2, the access network: 802.1X on the wired ports, or disabled sockets; plus segmentation so a guest port lands in an isolated VLAN
(b) layer 3-4, the perimeter firewall: default deny, and an audit with Nmap from the outside to find what is reachable
(c) identity and device (zero trust): conditional access that checks the device posture (whether the machine is managed and healthy) and requires MFA (multi-factor authentication, a second kind of proof); revoke the device certificate; full-disk encryption limits the damage
(d) segmentation: the IoT VLAN has no route to other segments (deny between zones), and an IDS alert on internal scanning would have caught it
(e) layer 2-7: encrypted, authenticated protocols that detect the fake page (HTTPS with HSTS and a valid certificate), WPA3 or a VPN on untrusted Wi-Fi, and DNS protection''',
       hints=['Ask which layer the attacker needed to be on, and which control would still hold if one other layer failed.'],
       why='''Each answer pairs a control with the layer where the attack lives. If one layer is breached, the next should still hold: that is defence in depth, and the reason no answer above is "a firewall" alone.'''),

    CHECK('netsec-ch-network-security-checkpoint', 'Network security checkpoint',
          Q('A firewall rule set is evaluated first-match-wins. What is the right way to end it?', [('With an allow-all rule', False), ('With a default deny, after the specific allow rules', True), ('With no rule, since the default is always safe', False), ('Rules are evaluated at random', False)],
            'Anything not explicitly allowed should be dropped. Put specific rules first; a broad deny placed too early shadows the allows after it.'),
          Q('What does a stateful firewall do that a stateless packet filter does not?', [('It encrypts traffic', False), ('It tracks connections, so replies to a connection you started are allowed without a rule of their own', True), ('It inspects every web page', False), ('It replaces antivirus', False)],
            'The state table remembers outbound connections, so return traffic matches an existing entry. A stateless filter needs explicit rules for the replies.'),
          Q('What is the main purpose of a DMZ?', [('To store backups', False), ('To hold services that must be reachable from outside, isolated from the internal network, so their compromise does not give direct access inside', True), ('To speed up DNS', False), ('To encrypt traffic', False)],
            'A screened subnet limits the blast radius: assume the DMZ will be breached, and keep it from reaching sensitive systems.'),
          Q('Why is a network IDS less effective than it used to be?', [('Networks are slower', False), ('Most traffic is encrypted with TLS, so it cannot read the payload; detection moves to metadata, endpoints and DNS', True), ('IDS rules are too short', False), ('Switches block mirrors', False)],
            'Signature matching needs to see the bytes. With TLS you can still use fingerprints, flow records and DNS, or inspect at the endpoint.'),
          Q('Why was WEP broken so quickly?', [('Its key was only 8 bits', False), ('It used RC4 with a tiny 24-bit IV that repeats on a busy network, so keystream is reused (a two-time pad)', True), ('It had no encryption', False), ('It used ECB mode', False)],
            'Repeated IVs reuse the RC4 keystream, and the key-recovery attacks on RC4\'s weak key scheduling made it practical in minutes.'),
          Q('What does zero trust change about "being on the VPN"?', [('Nothing', False), ('Network location is no longer a reason to trust a request; identity, device state and least privilege are checked every time', True), ('It bans VPNs', False), ('It trusts internal traffic more', False)],
            'Zero trust verifies explicitly and assumes breach: a VPN is a tunnel, not a credential.')),
]

blocks += [
    H2("See it for real: your own firewall and neighbours", "real"),
    P("Look at the defences and the local network from your Mac."),
    SH("/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate"),
    SH("sudo pfctl -s info | head -8"),
    SH("arp -a"),
    SH("nmap -p 1-1024 localhost"),
    P("The application firewall is the per-app layer, `pfctl` is the packet filter underneath it, `arp -a` lists the neighbours you can see and `nmap` shows what your own Mac exposes."),
    H3("Watch local traffic"),
    SH("sudo tcpdump -i en0 -n -c 20 arp or icmp"),
    P("Ask for 20 packets, then `ping` your router in another tab to watch ARP and ICMP happen."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now map a threat to the layer where it happens and the control that stops it; compare packet filters, stateful firewalls, NGFWs and WAFs and order firewall rules with default deny; design a segmented network with a DMZ; explain what IDS and IPS can and cannot see; and compare Wi-Fi security standards, 802.1X and zero trust."),
    P("A firewall decides which machine may connect. It does not know which person is sitting there, and zero trust asks exactly that. Next: [Authentication: Passwords, Passkeys and Tickets](#sec-identity) is about proving who you are, and the chapter after it about what you may do then. [TLS](#tls) is the control an IDS runs into at the edge of what it can see, [IPsec in Depth](#ipsec) does a similar job one layer lower, and [Wireshark](#wireshark) and [Nmap](#nmap), from the Networking part, show what these controls look like on the wire."),
]

terms = [
    ('defence in depth', 'using several independent layers of control so that one failure does not mean a breach'),
    ('packet filter', 'a firewall that decides on each packet alone, from its addresses, protocol and ports (stateless)'),
    ('stateful firewall', 'a firewall that tracks connections and allows replies to traffic it let out'),
    ('default deny', 'a policy that drops anything not explicitly allowed'),
    ('egress filtering', 'controlling outbound traffic, to stop malware calling home and data leaving'),
    ('NGFW', 'next-generation firewall: application-aware, with user identity and deep packet inspection'),
    ('WAF', 'web application firewall: filters HTTP requests to block injection and similar attacks'),
    ('DMZ', 'demilitarized zone or screened subnet: a segment for services reachable from outside, isolated from the inside'),
    ('segmentation', 'splitting a network into zones separated by firewalls so a breach stays contained'),
    ('IDS / IPS', 'intrusion detection system, and an intrusion prevention system that sits in line and can block'),
    ('signature (detection)', 'a rule that matches something already known'),
    ('anomaly', 'a deviation from what was learned as normal'),
    ('SPAN port', 'a switch port that mirrors other ports\' traffic to a monitoring system'),
    ('802.1X', 'port-based network access control: a device authenticates to a RADIUS server before it gets on the network; EAP carries the login method (EAP-TLS, PEAP and others)'),
    ('WPA3', 'the current Wi-Fi security standard, using SAE for password authentication with forward secrecy'),
    ('zero trust', 'a model that never trusts by network location: every request is verified, with least privilege and assumed breach'),
    ('ZTNA', 'zero-trust network access: identity-aware access to specific applications instead of a broad VPN'),
]

CHAPTER = chapter('netsec', 'Network Security Fundamentals',
                  'Which protection lives at which layer, how firewalls decide, why we segment, what intrusion detection sees, how Wi-Fi security evolved, and what zero trust changes',
                  'sec-threat', 75,
                  ['Map threats to the layer where they happen and the control that stops them, and explain defence in depth',
                   'Compare packet filters, stateful firewalls, NGFWs and WAFs, and write and order firewall rules with default deny',
                   'Design a segmented network with a DMZ and explain how segmentation limits the blast radius',
                   'Explain IDS and IPS detection methods and their limits against encrypted traffic',
                   'Compare Wi-Fi security standards, describe 802.1X, and say what zero trust changes about trust and access'],
                  blocks, terms, part='sec', file='42.01-netsec.gm',
                  needs=['tcp', 'nmap', 'tls'],
                  summary=[
                      'Network security maps each attack to the layer where it happens and to the control that stops it. Several layers that fail differently are defence in depth.',
                      'A firewall looks at traffic crossing it. In the exercise model the first match wins; on a Mac, pf evaluates from first to last and the last matching rule decides, unless a rule says quick.',
                      'Segmentation splits a network so a compromised device can reach only its own segment. A DMZ holds what must be reachable from outside, trusted by nobody inside.',
                      'An IDS watches a copy of allowed traffic; an IPS sits in line and can drop. Encryption hides the payload, so detection moves to metadata, endpoints and DNS.',
                      'Zero trust drops the idea that location equals trust: every request is verified, with least privilege and assumed breach.',
                  ])
