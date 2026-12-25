from lib import *

# Ethical Hacking, chapter 7 of 10. Uses ~/lab/sec/arp.txt mission: hack-spoof-arp.
# Detection and defence focused throughout: no working interception tooling, only protocol mechanics (as
# inert example data), log/table analysis, and hardening. See chapters/ch_hack_05_ssh.py for the trust
# questions this chapter explains the mechanism behind.

ARP_TABLE = '''
ARP_TABLE = [
    ("router.lan",       "192.168.1.1",  "dc:a6:32:7e:41:b8"),
    ("pi.lan",           "192.168.1.50", "dc:a6:32:7e:41:b8"),
    ("nas.lan",          "192.168.1.60", "00:11:32:aa:03:5d"),
    ("printer.lan",      "192.168.1.70", "3c:2a:f4:09:d8:62"),
    ("homeassistant.lan","192.168.1.90", "b8:27:eb:44:19:e0"),
]
'''

blocks = [
    P('''[SSH](#hack-ssh) raised a question it could not answer: a forged host key only works if the attacker can get **onto the path** between you and the server in the first place. This chapter is about how that happens on a local network, what it lets an attacker see and change,
    and why it matters less today than it once did, without mattering not at all. Of everything in this course, spoofing is the clearest case of a protocol doing exactly what it was designed to do, for an audience that no longer deserves the trust it assumes.'''),
    WIDGET('hkhero', ch='spoof'),
    CALLOUT('danger', 'Observe and detect in this chapter; nothing here sends a forged packet',
            'Every example below is inert data to read, not a tool run against a target: a saved ARP table, a time series, a packet\'s *shape* described in a diagram. Interception tools exist (ettercap, bettercap, arpspoof are the common names) and a real engagement sometimes needs them, '
            'under explicit written permission and inside a defined window, because intercepting traffic that is not yours is both a serious breach of trust and, almost everywhere, a crime. This chapter teaches you to recognise the attack and build the detection for it, which is the '
            'skill every defender needs whether or not they ever run the tool.'),
    CALLOUT('deep', 'Protocol lens: whoever answers first, wins',
            'ARP, DHCP and the original unauthenticated DNS all share one design: a question goes out, and the **first believable answer is accepted**, with no signature and often no cross-check against who should be allowed to answer. That design is 40 years old and it has not changed, because changing it would '
            'break compatibility with everything built on top. What has changed is what sits above it: TLS now protects most of what used to be plain text on the wire, so being on the path is far less rewarding than it was in 2010. It is not, however, nothing, which is the thread running through this chapter.'),

    H2('ARP: a question with no way to check the answer', 'arp'),
    P('''[How Networks Work](#networks) introduced ARP: a device that needs a neighbour\'s hardware address broadcasts "who has 192.168.1.1?" and the owner replies "that\'s me, at this MAC". You have already seen the same mechanism in the packets of [Wireshark, case 3](#wireshark/case-arp). Nothing in the protocol proves the reply came from the real owner, and most operating systems will even
    accept a reply that **nobody asked for** (a "gratuitous ARP") and update their cache on the strength of it alone. ARP spoofing exploits exactly that: send a victim an unsolicited reply claiming to be the router, and its outbound traffic now goes to you first. Do the same to the router, claiming to be
    the victim, and you can relay traffic in both directions, reading and optionally altering it before passing it on. That is the mechanism behind the term **man-in-the-middle**: not a single clever trick, but one cheap forgery that moves you onto a path you were never on.'''),
    WIDGET('hkarp'),
    P('''The practice terminal\'s `sec/arp.txt` (one of the lab files listed in [Rules, Law and Your Lab](#hack-rules)) is a Mac\'s ARP cache during exactly this. Read it the way [the DNS chapter](#hack-dns) read a resolver log: look for a MAC that answers for a name that is not its own.'''),
    WIDGET('sim', cwd='~/lab', chapter='hack-spoof'),
    P('''One MAC address answers for two different names and addresses: the router and the Pi. The Pi is claiming the router’s address; `pi.lan` is still the Pi’s own name and MAC. One MAC on two names is a lead, not a verdict: a router using proxy ARP, or one interface with several addresses, can legitimately answer for both. Here the Pi is poisoning the other side’s cache
    to sit on the path. Build the same check as structured data, which is what a monitoring agent would actually run:'''),
    RUN(ARP_TABLE.strip() + '''

from collections import defaultdict

by_mac = defaultdict(list)
for name, ip, mac in ARP_TABLE:
    by_mac[mac].append((name, ip))

for mac, owners in sorted(by_mac.items()):
    if len(owners) > 1:
        print(f"{mac} answers for {len(owners)} identities:", ", ".join(f"{n} ({ip})" for n, ip in owners))
'''),
    TABLE(['Defence', 'What it does'], [
        ['Static ARP entries', 'pin the gateway\'s MAC on the hosts that matter most; a forged reply is then simply ignored'],
        ['arpwatch / arp-scan, run continuously', 'alert on exactly the change the second Practice exercise detects, before you notice symptoms yourself'],
        ['Dynamic ARP Inspection (managed switches)', 'the switch itself learns, from DHCP, which MAC may claim which address, and drops anything else'],
        ['802.1X (port-based network access control)', 'a device must authenticate to the switch before it can send anything at all, which removes most casual spoofing'],
        ['TLS everywhere', 'does not stop the interception, but makes what is intercepted unreadable and untamperable, which is the TLS section below'],
    ], 'Defending against ARP spoofing'),

    H2('MAC flooding and rogue DHCP: two neighbours of ARP spoofing', 'neighbours'),
    P('''ARP is not the only "first answer wins" weak point on a local network, and a defender who only watches for one misses the others.'''),
    TABLE(['Attack', 'What happens', 'Defence'], [
        ['**MAC flooding**', 'a switch\'s address table (CAM table) has limited space; filling it with fake addresses can make the switch fail open and broadcast everything to every port, like an old hub, which removes the isolation switching was meant to provide', 'port security: a limit on how many MAC addresses a switch port will learn'],
        ['**Rogue DHCP**', 'a second DHCP server on the segment answers client requests faster than the real one, handing out an attacker-controlled address as the default gateway and DNS server, which is a single lease away from full traffic interception', 'DHCP snooping: a switch learns which ports are allowed to answer DHCP requests and drops offers from anywhere else'],
    ], 'MAC flooding and rogue DHCP'),
    P('''Notice the shape: both are, like ARP spoofing, an unauthenticated broadcast message that a device accepts because nothing says it should not. The fix in every case is the same idea applied at a different layer: let the **switch**, which sits in a position of actual trust, decide
    who is allowed to say what, instead of trusting every device\'s word for itself.'''),

    H2('TLS: what being on the path still buys an attacker', 'tls'),
    P('''Fifteen years ago, a successful ARP spoof against an office network handed the attacker plain-text email, cookies and sometimes passwords, because most of the web was still HTTP. [Digital Certificates and PKI](#crypto-pki) and [TLS](#tls) cover why that changed: a certificate, checked against a
    browser\'s trusted roots, proves the server is who the domain name says it is, and the session key that follows is derived so that even someone relaying every packet cannot read or quietly modify the payload. An on-path attacker today mostly sees **metadata**, not content:'''),
    TABLE(['An on-path attacker can usually see', 'An on-path attacker usually cannot, against current TLS'], [
        ['Which IP addresses and ports you talk to', 'The content of an HTTPS request or response'],
        ['DNS queries you make, if not yet encrypted (see [DNS](#hack-dns))', 'Modify an HTTPS response without the browser noticing and refusing it'],
        ['The server name in the TLS handshake (SNI: Server Name Indication, the host name the client asks for), unless Encrypted Client Hello is in use (the handshake extension that encrypts that name; [TLS](#tls/identity))', 'Read cookies, tokens or form data sent over HTTPS'],
        ['Traffic volume, timing and rough size (enough for some traffic-analysis attacks)', 'Forge a certificate for a domain it does not control, without a compromised or coerced certificate authority'],
    ], 'What on-path position does and does not give an attacker'),
    WIDGET('hktls'),
    P('''It can still cause real damage short of reading content. Replacing an **unencrypted** redirect or resource (an `http://` login page, or a software update fetched without integrity checking) is still fully live, which is what **SSL stripping** did at scale before **HSTS** (HTTP Strict Transport Security, the `Strict-Transport-Security` header taught in [TLS](#tls/identity) and [Web Security](#sec-web/hsts))
    and browser preload lists closed most of that gap by refusing to ever downgrade a known HTTPS site to plain HTTP. An on-path attacker can also simply **drop or delay** packets, which no amount of encryption prevents; that is a different class of harm (denial of service) and out of scope for a test unless
    your rules of engagement say otherwise.'''),
    CALLOUT('why', 'Why encrypted DNS and encrypted SNI are debated, not universal',
            'If TLS already protects the content, why go further and encrypt the DNS query and the server name too? Because an on-path attacker, or anyone further along the path such as an ISP, still learns **which sites you visit** from the plain-text query and the SNI field, even when they cannot read a single byte '
            'of the page. DNS over HTTPS/TLS and Encrypted Client Hello close that remaining gap, and [the DNS chapter](#hack-dns) covered the trade-off: moving that visibility from your own network, where you might monitor it, to whichever resolver you now trust instead.'),
    P('''A short, make-believe illustration of what each layer stops, using data you are given rather than anything captured live:'''),
    RUN('''
        EXCHANGES = [
            {"label": "plain HTTP, no MITM",        "encrypted": False, "attacker_on_path": False},
            {"label": "plain HTTP, attacker on path", "encrypted": False, "attacker_on_path": True},
            {"label": "HTTPS, attacker on path",      "encrypted": True,  "attacker_on_path": True},
        ]

        def exposure(e):
            if not e["attacker_on_path"]:
                return "nothing extra exposed"
            if not e["encrypted"]:
                return "content fully readable and alterable"
            return "metadata only (addresses, timing, SNI); content protected"

        for e in EXCHANGES:
            print(f"{e['label']:28} -> {exposure(e)}")
        '''),

    H2('IP spoofing and reflection attacks', 'ipspoof'),
    P('''ARP spoofing forges a **local** mapping between an address and a hardware address. A related but different trick forges the **source IP address** inside a packet itself, something the sender of a UDP packet is free to lie about because, unlike TCP, there is no handshake that proves the sender
    can also receive at that address. This matters to a defender for two reasons rather than one. First, it is how **reflection and amplification** work: a small forged request sent to an open service with a large reply (DNS, NTP, memcached have all been used this way) causes that service to flood the
    *forged* address with traffic many times the request\'s size, which is the mechanism behind a class of denial-of-service attack. This course does not cover running one; the only thing worth knowing as a defender is the single standard fix, **BCP 38 / source address validation**: an ISP or network operator
    configures its edge routers to drop any outgoing packet whose source address could not legitimately originate from that network. Second, and more directly testable in your own lab, a service that trusts a client\'s claimed IP address for anything (an allow-list, a "trusted internal network" check, a rate limit
    key) is trusting a field the client can set to whatever it likes unless something upstream has already validated it.'''),
    WIDGET('hkreflect'),
    H2('Practice', 'practice'),
    EX('hack-spoof-ex-identities', 'Which identities are being impersonated?', 'py',
       '''Write `spoofed_identities(table)`, returning a sorted list of the **names** (not MAC addresses) that are being impersonated. `table` is a list of `(name, ip, mac)` triples. A name is impersonated when another entry uses the same MAC and that name is not the owner of the MAC. The Pi’s own MAC is `dc:a6:32:7e:41:b8`, and `pi.lan` is still the Pi’s own name. Do not list a name that still belongs to that MAC. A MAC with only one name is not a finding. Print each impersonated name.''',
       ARP_TABLE.strip() + '''

def spoofed_identities(table):
    by_mac = {}
    for name, ip, mac in table:
        by_mac.setdefault(mac, []).append(name)
    flagged = set()
    for mac, names in by_mac.items():
        if len(names) > 1:
            flagged.update(name for name in names if name != "pi.lan")
    return sorted(flagged)

for name in spoofed_identities(ARP_TABLE):
    print(name)
''',
       hints=['Group names by MAC first, exactly as the run block above groups owners.', 'A MAC with only one name attached is normal and should not appear in the result.'],
       why='''The run block above answers "which MAC is doing this"; this exercise answers "whose identity is being used", which is the half of the question a victim actually cares about, since the real owner of that MAC may not be reachable to ask. Both views come from one grouping operation, read two ways.''',
       starter=ARP_TABLE.strip() + '''

def spoofed_identities(table):
    return []

for name in spoofed_identities(ARP_TABLE):
    print(name)
''',
       check='''
       assert spoofed_identities(ARP_TABLE) == ["router.lan"], spoofed_identities(ARP_TABLE)
       assert spoofed_identities([("a", "10.0.0.1", "aa:aa"), ("b", "10.0.0.2", "bb:bb")]) == [], "no shared MAC, no finding"
       assert out.strip().split("\\n") == ["router.lan"], repr(out)
       '''),
    EX('hack-spoof-ex-history', 'Catch the moment the cache was poisoned', 'py',
       '''`HISTORY` is a time-ordered list of `(time, ip, mac)` observations of one host\'s ARP cache for a single address. Write `changes(history)`, returning a list of `(time, old_mac, new_mac)` for every observation where the MAC for that address is different from the one immediately before it.
       The first observation is a baseline and is never itself a change. Print each change as `TIME: MAC1 -> MAC2`.''',
       '''
       HISTORY = [
           (0,   "192.168.1.1", "a4:2b:b0:5c:11:09"),
           (30,  "192.168.1.1", "a4:2b:b0:5c:11:09"),
           (60,  "192.168.1.1", "a4:2b:b0:5c:11:09"),
           (90,  "192.168.1.1", "dc:a6:32:7e:41:b8"),      # the cache was just overwritten
           (120, "192.168.1.1", "dc:a6:32:7e:41:b8"),
       ]

       def changes(history):
           out = []
           prev = None
           for t, ip, mac in history:
               if prev is not None and mac != prev:
                   out.append((t, prev, mac))
               prev = mac
           return out

       for t, old, new in changes(HISTORY):
           print(f"{t}: {old} -> {new}")
       ''',
       hints=['Keep the previous MAC as you go through the list in order; compare each new one against it.', 'The very first entry sets the baseline and produces no change by itself.'],
       why='''A single snapshot (like `sec/arp.txt`) catches a MITM that is already running. Watching the *same* address over time catches the moment it starts, which is what a tool like arpwatch does continuously, and is normally the faster way to notice. Notice, too, what this detector cannot tell you by itself:
       the real owner replacing a router is indistinguishable from an attacker doing the same thing. A change is a lead to investigate, not a verdict; compare it against a known-good baseline the way [the SSH chapter](#hack-ssh) compared a host key fingerprint.''',
       starter='''
       HISTORY = [
           (0,   "192.168.1.1", "a4:2b:b0:5c:11:09"),
           (30,  "192.168.1.1", "a4:2b:b0:5c:11:09"),
           (60,  "192.168.1.1", "a4:2b:b0:5c:11:09"),
           (90,  "192.168.1.1", "dc:a6:32:7e:41:b8"),
           (120, "192.168.1.1", "dc:a6:32:7e:41:b8"),
       ]

       def changes(history):
           return []

       for t, old, new in changes(HISTORY):
           print(f"{t}: {old} -> {new}")
       ''',
       check='''
       assert changes(HISTORY) == [(90, "a4:2b:b0:5c:11:09", "dc:a6:32:7e:41:b8")], changes(HISTORY)
       assert changes([(0, "x", "aa")]) == [], "a single observation has no prior value to compare"
       assert out.strip() == "90: a4:2b:b0:5c:11:09 -> dc:a6:32:7e:41:b8", repr(out)
       '''),
    CHECK('hack-spoof-checkpoint', 'Spoofing checkpoint',
          Q('Why does an unsolicited ("gratuitous") ARP reply work at all?',
            [('ARP requires a signature that is easy to forge', False), ('Most systems accept and cache an ARP reply even when they never asked the question', True), ('It only works over Wi-Fi', False), ('ARP is encrypted but the key is public', False)],
            'ARP has no authentication built in. A reply nobody requested is still accepted and overwrites the cache, which is the entire mechanism behind ARP spoofing.'),
          Q('In `sec/arp.txt`, one MAC address answers for both `router.lan` and `pi.lan`. What should a defender conclude?',
            [('The router and the Pi are the same device by design', False), ('Nothing: ARP tables often look like this', False), ('The Pi is claiming the router’s address; `pi.lan` is still the Pi’s own name and MAC', True), ('The MAC address is invalid', False)],
            'One MAC on two names is a lead: a router using proxy ARP, or one interface with several addresses, can legitimately answer for both. Shared MACs across different IPs in one cache are still one of the clearest, cheapest signs of ARP spoofing to check for.'),
          Q('An attacker achieves a full on-path position against a site using current HTTPS with HSTS. What can they most reliably still learn?',
            [('The exact text of every page you read', False), ('Which addresses and roughly when you connect to them, even if not the content', True), ('Your login password', False), ('Nothing at all', False)],
            'TLS protects content and prevents silent tampering; it does not hide that a connection happened, to where, roughly how large, and roughly when, which is why DNS and SNI privacy are a separate, newer line of work.'),
          Q('What does DHCP snooping on a managed switch prevent?',
            [('ARP spoofing', False), ('A rogue DHCP server on an unauthorised port from handing out leases', True), ('MAC flooding', False), ('DNS cache poisoning', False)],
            'It is specifically about which switch ports are trusted to answer DHCP requests, which is the control that stops a rogue DHCP server from handing out a forged gateway and DNS address.'),
          Q('Reflection and amplification denial-of-service attacks rely most directly on which protocol property?',
            [('TCP\'s three-way handshake', False), ('UDP allowing a sender to put any source address in a packet, unchecked', True), ('DNSSEC', False), ('TLS session resumption', False)],
            'Because UDP has no handshake, nothing confirms that the sender can receive at the address it claims. A forged source address redirects a service\'s reply to a victim who never asked for it; BCP 38 source-address validation at the network edge is the standard fix.')),
    PROJECT('hack-spoof-pr-watch', 'Build an ARP watcher for your own lab network', 'intermediate', 60,
            ['ARP', 'log analysis', 'network monitoring'],
            P('''Build the detector this chapter described, against your own home network, and decide what you would do with its output.'''),
            H3('1. Baseline'),
            P('''Run `arp -a` on your Mac and record the MAC address of your router and of two or three other devices you can identify with certainty. This is your baseline.'''),
            H3('2. Watch'),
            P('''Write a small script (reusing the `changes` function from the exercise) that runs `arp -a` every 30 seconds for an hour, in your own ordinary use of the network, and records any MAC change for an address you baselined. Expect **zero** findings on a quiet home network: that absence is itself useful information.'''),
            H3('3. Reason about false positives'),
            P('''List three legitimate reasons a device\'s MAC could change (a new phone joining the network and getting an address a previous device held, a router reboot that briefly shows a different interface, a VM migrating between hosts) and say, for each, how you would tell it apart from a spoofing attempt without more data than the ARP table alone gives you.'''),
            H3('4. Write the response plan'),
            P('''One paragraph: if your watcher fires for real, what do you check first (the suspicious device\'s own ARP table and traffic, physical access to the building, other devices\' symptoms), and when do you escalate from "investigate" to "assume compromise and isolate"?''')),
    H2("See it for real: ARP and your gateway", "real"),
    P("ARP poisoning changes one line of one table. Read yours."),
    SH("arp -a"),
    SH("arp -n $(route -n get default | awk '/gateway:/ {print $2}')"),
    SH("sudo tcpdump -i en0 -n -c 20 arp"),
    P("The second prints the MAC your Mac believes belongs to your router. Note it, check it against the label or admin page of the router, and look again if the network ever behaves oddly: it should not change."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [Web and API Attacks](#hack-web). Spoofing is about the network layers underneath a connection; the next chapter moves up to the application itself, where most real incidents actually happen today, and where a single input field can matter as much as an entire network segment.'''),
]

terms = [
    ('ARP spoofing (ARP poisoning)', 'sending a forged ARP reply so that a device updates its cache with the wrong hardware address, and traffic for an IP address goes to the attacker'),
    ('gratuitous ARP', 'an ARP reply sent without a matching request; most systems accept it anyway'),
    ('CAM table', 'a switch\'s table mapping MAC addresses to ports; its limited size is what MAC flooding tries to exhaust'),
    ('MAC flooding', 'overwhelming a switch\'s address table so that it falls back to broadcasting traffic to every port'),
    ('port security', 'a switch setting that limits how many MAC addresses a port may use'),
    ('rogue DHCP server', 'an unauthorised DHCP server answering requests on a network, often to hand out a forged gateway or DNS address'),
    ('DHCP snooping', 'a switch feature that only allows DHCP replies from ports configured as trusted, and records which address belongs to which port'),
    ('SSL stripping', 'silently downgrading a connection from HTTPS to HTTP so its content can be read; largely defeated by HSTS'),
    ('IP spoofing', 'putting a false source address in a packet; possible on UDP because there is no handshake to disprove it'),
    ('reflection / amplification attack', 'using a forged source address so a service\'s large reply floods a victim who never sent the request'),
    ('BCP 38', 'a best-practice standard: network operators drop outgoing packets whose source address could not be theirs'),
]

CHAPTER = chapter('hack-spoof', 'Spoofing and Man-in-the-Middle',
                  'ARP spoofing read from a cache and from a time series, MAC flooding and rogue DHCP, what TLS does and does not hide from an on-path attacker, and forged source addresses',
                  'hack-ssh', 75,
                  ['Explain why ARP, DHCP and old DNS all trust the first believable answer, and what that enables',
                   'Detect ARP spoofing from a single snapshot and from a time series, and say what each method cannot tell you by itself',
                   'Name the switch-level defences (port security, DHCP snooping, 802.1X) and which attack each one stops',
                   'State precisely what current TLS protects an on-path attacker from, and what it still exposes',
                   'Explain, without running one, why UDP source-address forgery enables reflection attacks and what fixes it at the network edge'],
                  blocks, terms, level='intermediate', part='hack', file='43h-08-spoof.gm',
                  needs=['networks', 'wireshark', 'tls'],
                  summary=[
                      'ARP, DHCP and old DNS accept the first believable answer. That design is what spoofing uses.',
                      'A forged ARP reply can put an attacker on the path. One MAC answering for a name that is not its own is a lead, not a verdict.',
                      'MAC flooding and rogue DHCP are the same first-answer gap, one layer up, at the switch.',
                      'TLS keeps the content of a connection private from someone on the path. Addresses, timing and often the server name remain visible.',
                      'UDP lets a sender put any source address in a packet. BCP 38 drops those packets at the network edge.',
                  ])
