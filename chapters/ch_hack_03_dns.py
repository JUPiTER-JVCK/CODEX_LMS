from lib import *

# Ethical Hacking, chapter 3 of 10. Uses ~/lab/sec/zone.txt and ~/lab/sec/dns.txt.

ZONE = '''
ZONE = """
lab.test.            3600 IN TXT "v=spf1 mx include:_spf.mailer.test ~all"
_dmarc.lab.test.     3600 IN TXT "v=DMARC1; p=none; rua=mailto:dmarc@lab.test"
www.lab.test.        300  IN A     192.0.2.10
dev.lab.test.        300  IN A     192.0.2.41
jenkins.lab.test.    300  IN A     192.0.2.43
db1.lab.test.        300  IN A     10.0.0.5
old-shop.lab.test.   300  IN CNAME shops.saasco.test.
mail.lab.test.       300  IN A     192.0.2.20
mx1.lab.test.        300  IN A     192.0.2.20
"""
'''

blocks = [
    P('''[OSINT and Passive Reconnaissance](#hack-osint) collected names from public sources. [DNS](#dns) showed how a name becomes an address. This chapter asks what else a name server tells a stranger, how its answers can be forged or abused, and how a defender uses the same protocol to catch an intruder. DNS deserves a chapter of its own
    because nearly every attack touches it: reconnaissance reads it, phishing impersonates through it, malware calls home over it and a stolen name is a stolen identity.'''),
    WIDGET('hkhero', ch='dns'),
    CALLOUT('deep', 'Protocol lens: the one service every network allows out',
            'A firewall that blocks everything else still lets machines ask the name server a question, because without DNS nothing works. That makes DNS the best-connected, least-inspected channel in most networks, and it is why the same protocol appears below as a source of intelligence, '
            'a target for impersonation and a tunnel for stolen data. As you read, keep asking: *what does this record trust the reader, or the writer, to be?*'),

    H2('What the records give away', 'records'),
    P('''Each record type was invented for a harmless reason and doubles as intelligence. A tester asks for all of them, on every name found in [OSINT](#hack-osint), using ordinary queries that any resolver answers. A DNS query goes to a resolver, so it is not purely passive.'''),
    TABLE(['Record', 'Designed to', 'What an attacker reads from it'], [
        ['`NS`', 'say which servers answer for the zone', 'the DNS provider; a name server that is down or points at a cancelled provider is a takeover target'],
        ['`MX`', 'say where mail goes', 'the mail provider (Google, Microsoft, a filtering gateway); a self-hosted server to attack'],
        ['`TXT`', 'hold arbitrary text', '`v=spf1 include:...` lists every service allowed to send mail; `google-site-verification=`, `atlassian-domain-verification=` and `MS=` strings reveal which SaaS the company uses'],
        ['`CNAME`', 'alias one name to another', 'what a host really is (a cloud app, a CDN, a ticket system); a target that no longer exists is a **takeover** opportunity'],
        ['`SRV`', 'locate a service by name', '`_ldap._tcp.dc._msdcs`, `_kerberos._tcp` and `_sip._tcp` reveal directory servers, domain controllers (see [Authentication](#sec-identity/kerberos)) and phone systems'],
        ['`PTR`', 'map an address back to a name', 'names such as `fw-edge-01.lab.test` or `prod-db-3`, which describe a whole address range'],
        ['`SOA`', 'describe the zone and its serial number', 'the admin contact, and whether the zone changes often (the serial is usually a date)'],
        ['`CAA`', 'say which authorities may issue certificates', 'the certificate authority in use; absence means any may issue'],
        ['`DNSKEY` / `DS`', 'publish DNSSEC keys', 'whether the zone is signed, and with which algorithm'],
    ], 'DNS records as reconnaissance'),
    TERM('''
        $ dig +short NS lab.test
        ns1.lab.test.
        $ dig +short MX lab.test
        10 mail.lab.test.
        $ dig +short TXT lab.test
        "v=spf1 mx include:_spf.mailer.test ~all"
        $ dig +short TXT _dmarc.lab.test
        "v=DMARC1; p=none; rua=mailto:dmarc@lab.test"
        $ dig +short SRV _sip._tcp.lab.test
        10 60 5060 pbx.lab.test.
        '''),
    P('''(These come from the made-up `lab.test` zone; run the same commands against a domain you own.) Two lines in that output matter later in this chapter. The SPF record ends in `~all` and the DMARC policy is `p=none`. Together they say "mail from this domain is not
    checked strictly, and a forged message will not be rejected", which is an invitation, not a defence.'''),

    H2('Zone transfers: asking for everything at once', 'axfr'),
    P('''Secondary name servers stay in sync by asking the primary for a complete copy of the zone, using the **AXFR** request over TCP port 53. The protocol authenticates nothing by itself: the primary decides, by IP address list or by a shared key (TSIG), whom to answer.
    A server configured to give a copy to *anyone* hands over every record in the zone: hosts nobody linked to, internal addresses, test systems, the lot. It is one of the oldest configuration errors in security, and still turns up in audits.'''),
    CMD('dig axfr', 'net-dns', 'mac', 'Ask a name server for a complete copy of a zone (a zone transfer).',
        'dig axfr ZONE @SERVER',
        ['`axfr` makes `dig` open a TCP connection to the server and request the whole zone. If the server allows it, you see every record, the SOA at the start and the end. If not, you get `; Transfer failed.` and a refusal. Try it against **each** name server listed by `dig NS`: they are often configured differently, '
         'and the weakest one decides what a stranger can read.',
         'A refusal is the correct result. Zone transfers should be permitted only to listed secondaries, ideally with TSIG keys. Attempt this only against zones you own or have permission to test.'],
        flags=[('+noall +answer', 'print only the records'), ('-y hmac-sha256:KEYNAME:SECRET', 'sign the request with a TSIG key'), ('ixfr=SERIAL', 'ask only for changes since a serial number (incremental transfer)'), ('+short', 'not useful for axfr; use +noall +answer')],
        examples=[('ex', 'Try every name server of a zone you own', 'for ns in $(dig +short NS lab.test); do echo "== $ns"; dig axfr lab.test @$ns +noall +answer; done'),
                  ('ex', 'A refusal looks like this', 'dig axfr lab.test @ns2.lab.test', '''
            ; <<>> DiG 9.18.28 <<>> axfr lab.test @ns2.lab.test
            ;; global options: +cmd
            ; Transfer failed.''')],
        gotchas=['The answer to "can I transfer?" can differ between a name server\'s IPv4 and IPv6 addresses, or between two servers behind one name. Test them all.'],
        see=['dig', 'host', 'nmap -sL'], tags=['recon', 'dns']),
    P('''The practice terminal holds the result of a successful transfer of `lab.test` in `~/lab/sec/zone.txt`. Read it like a tester: what is there that should not be public?'''),
    WIDGET('sim', cwd='~/lab', chapter='hack-dns'),
    P('''Three things stand out. `db1` and `fileserver` have **private addresses** (`10.0.0.x`) in a public zone, which publishes the shape of the internal network. The names `dev`, `staging`, `jenkins` and `backup` are exactly the systems that are least patched and most trusted.
    And two `CNAME` records point at services that someone else runs, which brings us to the next section. Now audit a zone in code:'''),
    RUN(ZONE.strip() + '''

import ipaddress

RFC1918 = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]

def is_internal(ip):
    return any(ipaddress.ip_address(ip) in net for net in RFC1918)

def parse(text):
    rows = []
    for line in text.strip().splitlines():
        name, ttl, _, rtype, data = line.split(None, 4)
        rows.append((name.rstrip("."), rtype, data.strip().rstrip(".")))
    return rows

for name, rtype, data in parse(ZONE):
    if rtype == "A" and is_internal(data):
        print("private address in a public zone:", name, data)
    if rtype == "CNAME" and not data.endswith(".lab.test"):
        print("alias to someone else's service:", name, "->", data)
'''),

    H2('Subdomain enumeration: finding names the zone will not tell you', 'enum'),
    P('''Most servers refuse transfers, so testers ask a different way: guess. **Subdomain enumeration** takes a wordlist (`www`, `mail`, `dev`, `vpn`, `staging`, thousands more), asks the resolver for `WORD.lab.test` and keeps the names that answer. Passive sources (CT logs, search engines,
    from the last chapter) feed the same list. A defender cannot prevent guessing, only make sure that what answers has no reason to be secret.'''),
    P('''Two traps catch beginners. First, a **wildcard record** (`*.lab.test`) makes *every* guess answer, so the output is meaningless unless you first ask for a name that cannot exist and discard anything that returns the same address. Second, large scans send many queries from your address,
    so they are noisy, and they can look like an attack on the resolver you are using.'''),
    CMD('gobuster dns', 'sec-scan', 'brew:gobuster', 'Guess subdomains from a wordlist and keep the ones that resolve.',
        'gobuster dns --domain DOMAIN -w WORDLIST [--resolver HOST:PORT] [--wildcard]',
        ['Gobuster reads words, builds `WORD.DOMAIN`, queries a resolver and prints the names that resolve. It first checks for a wildcard and stops if it finds one, unless you pass `--wildcard` to continue. It is fast, so give it a resolver you own or a rate limit '
         'rather than hammering a shared one.',
         'Good wordlists come from the [SecLists](https://github.com/danielmiessler/SecLists) project. The collection is large, and one file is enough to begin with: `curl -O https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/DNS/subdomains-top1million-5000.txt`. Combine the results with passive sources and remove duplicates.'],
        flags=[('--domain DOMAIN', 'the domain to test'), ('-w FILE', 'the wordlist'), ('--resolver HOST:PORT', 'ask this name server'), ('-t N', 'threads (fewer are quieter)'), ('-d 200ms', 'wait this long between requests'), ('--wildcard', 'continue even if a wildcard record exists'), ('--check-cname', 'look for aliases as well')],
        examples=[('ex', 'Guess subdomains of a lab domain and show addresses', 'gobuster dns --domain lab.test -w words.txt --resolver 127.0.0.1:5353 -t 10')],
        gotchas=['Older instructions write `-d` for the domain. Since version 3.7 `-d` is the pause between requests.', 'A wildcard answer is not a finding. Compare what you get with the answer for a random name.'],
        see=['dig', 'nmap -sL'], tags=['recon', 'dns']),
    P('''Try the logic yourself in the wildcard exercise in Practice. `resolve(name)` there stands in for a real resolver for a zone that has three real hosts and a wildcard that answers for everything else.'''),
    P('''**Reverse lookups** are the same idea in the other direction. An address block is a smaller search space than a name list, and `PTR` records often describe each machine. `nmap -sL` (a *list scan*) asks the resolver for the names of every address in a range and sends **nothing to the targets**. The query still goes to the resolver, so the lookup is not purely passive:'''),
    CMD('nmap -sL', 'sec-scan', 'brew:nmap', 'List the hosts in a range and their reverse DNS names without sending any probe to them.',
        'nmap -sL [-R] [--dns-servers IP] target',
        ['A list scan does reverse DNS only. It is the quietest way to turn an address range into names, and the names (`vpn-gw`, `prod-db-3`, `printer-2nd-floor`) are often more useful than the addresses. It prints a line for every address, including those with no name.',
         'Add `-n` to skip DNS (a plain listing of the targets, to check your scope file), or `-R` to look up even addresses nmap would otherwise skip.'],
        flags=[('-R', 'always resolve, even for hosts nmap thinks are down'), ('--dns-servers IP', 'use this resolver'), ('-n', 'no DNS: just expand the target list')],
        examples=[('ex', 'Check a scope file before scanning', 'nmap -sL -n -iL ~/lab/engagement/scope/scope.txt'),
                  ('ex', 'Names for a /28 you own', 'nmap -sL 192.168.1.0/28')],
        see=['nmap', 'dig -x'], tags=['recon', 'dns']),

    H2('Dangling records and subdomain takeover', 'takeover'),
    P('''Look again at the two aliases in the zone: `old-shop` points at `shops.saasco.test` and `portal` at `lab-portal.cloudapp.test`. Each is a promise: "this name is run by that provider". Suppose the company cancels the shop service but forgets the DNS record.
    The record now points at **a resource that nobody owns**. If the provider lets anyone register that resource name, an attacker signs up, and `old-shop.lab.test` is now theirs to fill with anything, **under the company\'s own domain**, with its cookies, its reputation and sometimes a valid certificate.
    This is a **subdomain takeover**. Nothing was hacked: a record outlived the thing it described.'''),
    P('''You test for it with two questions. Does the alias target still exist (`dig +short` prints only the answer, so an empty result is not the word NXDOMAIN; read the status line of a normal `dig` to see NXDOMAIN), and does the provider show its "nothing here" page when you fetch it (each service has a fingerprint; the community project *can-i-take-over-xyz* tracks them)?
    The defence is process: **remove the DNS record before you cancel the service**, keep an inventory of records that point outside your zone, and re-check it on a schedule.'''),
    WIDGET('hkzone'),
    CALLOUT('danger', 'Prove it without causing harm',
            'Claiming a dangling resource to demonstrate a takeover is only acceptable where the engagement or bug-bounty rules say so, and then only with a harmless page that names you and the programme. Otherwise the evidence is the DNS answer and the provider\'s error page; stop there, and report.'),

    H2('Tunnelling and exfiltration through DNS', 'tunnel'),
    P('''A name server run by an attacker answers questions about the attacker\'s own domain. If malware inside your network asks a question about `<data>.t.evil.test`, your ordinary resolver forwards it, politely, to the attacker\'s name server, which reads `<data>` and replies with the next instruction.
    No direct connection to the attacker ever appears, and the firewall that blocked everything else lets it pass. A label can be up to 63 characters and a full name up to 253, and because DNS ignores case the data is encoded in a case-free alphabet such as base32.
    Tools such as `iodine` and `dnscat2` build whole tunnels this way. iodine’s published measurements start around 131 kilobits per second downstream, far above a few hundred bytes per second, and that is enough for commands, keys and slow theft.'''),
    RUN('''
        import base64

        def labels(data: bytes, domain: str, size=40):
            enc = base64.b32encode(data).decode().rstrip("=").lower()
            return [enc[i:i + size] + "." + domain for i in range(0, len(enc), size)]

        for q in labels(b"alice:bb834ec54553cd09d92f34ced6aa5c15", "t.lab-c2.test"):
            print(len(q), q)
        '''),
    P('''You do not need that code to be good, only to see the shape it leaves. **Look at the logs for names that are long, random and numerous, asked repeatedly by one client under one parent domain, often as `TXT` or `NULL` records** (which carry the most data per answer).
    The defender\'s measurements are therefore label length, entropy, the count of *distinct* names under one parent and the record types. The practice terminal holds a resolver log with a tunnel in it (`~/lab/sec/dns.txt`); one pipeline finds it.'''),
    TERM('''
        $ awk '{print length($4), $4}' sec/dns.txt | sort -rn | head -3
        86 utgsyaldresyorsi2svmurgdf2kuib7x46w26zyi2x7ppp5a3ubu.szw6wd7kvtebrij5x3h.t.lab-c2.test
        85 jvd3p5bdquhu55xviyqw3ddj5if47ykfjaxnuudhsg663icaojuq.23rz5ustcmqtok5wsh.t.lab-c2.test
        84 5avjv2bmnn6vayuicyap7ycwz74lgtzvoz4342tmfl5jef4eslgn.aa4cthr2wah2revwp.t.lab-c2.test
        $ awk '$3=="TXT" {print $2}' sec/dns.txt | sort | uniq -c
          14 192.168.1.50
        '''),
    P('''Do not trust length alone: a benign cloud service also asks for long names, as one line of that log shows (`e2c4a0d4-...telemetry.vendor.test`). It repeats the *same* name, though, and it is made of hex and hyphens, not unique base32 chunks. A good rule needs two or three signals at once.'''),
    WIDGET('hkdnslog'),
    P('''Detection by volume is only half the answer; the other half is **not letting the question out**. Force every machine to use your own resolver (block outbound port 53 and 853 at the firewall), log every query, and filter known-bad and newly registered domains with a sinkhole such as Pi-hole or a response-policy zone.
    The Pi in the lab is exactly such a resolver, and it is the machine the log shows tunnelling, which is the next lesson: the defender\'s tools sit where the attacker would like to be.'''),

    H2('Forging answers: cache poisoning and why it got hard', 'poison'),
    P('''A resolver caches answers, so a forged answer that it accepts is served to every client until it expires. The resolver accepts a reply if it arrives from the right server, to the right port, with the right **16-bit transaction ID**, before the real answer. In 2008 Dan Kaminsky showed that the attacker can ask for names that cannot be cached
    (`r4nd0m.lab.test`) and so race as often as they like, which meant guessing a 16-bit number, with a fixed source port, within seconds. The fix was to randomise the **source port** as well, adding about 16 more bits. Compute how much each defence helps.'''),
    RUN('''
        def success(bits, forged_per_race, races):
            p = 1 / 2 ** bits                                  # chance that one forged reply matches
            per_race = 1 - (1 - p) ** forged_per_race          # at least one of the replies in a race matches
            return 1 - (1 - per_race) ** races                 # at least one race is won

        cases = [("transaction ID only (fixed port)", 16),
                 ("ID plus random source port", 32),
                 ("also random upper/lower case (0x20), 10 letters", 42)]
        for label, bits in cases:
            chance = success(bits, 200, 10_000) * 100
            print(f"{label:50} {chance:12.6f} % after 10,000 races of 200 forged replies")
        '''),
    WIDGET('hkpoison'),
    P('''Randomisation made forgery by a *remote* attacker impractical; it does nothing against an attacker **on the path** who sees the question and can answer it first. That case (and the spoofing of ARP and DHCP that puts an attacker on the path in the first place) is the topic of
    [Spoofing and Man-in-the-Middle](#hack-spoof). A related trick is **DNS rebinding**: a name can answer one lookup with a public address and a later lookup with a local one, so a check that trusted the first answer can be aimed at a machine the checker can reach. [Web and API Attacks](#hack-web) is the home of that trick. Two newer protections address different halves of the problem, and they are often confused:'''),
    TABLE(['Protection', 'Protects', 'Does not protect'], [
        ['**DNSSEC** (`RRSIG`, `DNSKEY`, `DS`)', 'the **data**: the zone owner signs records, a validating resolver checks the chain from the root, so a forged answer fails even from an on-path attacker', 'the path between you and your resolver (unless you trust it), privacy of the query, and the many zones that are not signed'],
        ['**DoT / DoH** (encrypted DNS)', 'the **transport** between client and resolver: nobody on the Wi-Fi can read or alter the question and answer', 'whether the answer is true, and it moves visibility from your network to the resolver operator (and hides DNS from your own monitoring)'],
    ], 'DNSSEC and encrypted DNS are different things'),
    TERM('''
        $ dig +dnssec +noall +comments +answer lab.test A | grep -E 'flags|RRSIG'
        ;; flags: qr rd ra ad; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1
        lab.test.    300 IN RRSIG A 13 2 300 20261101000000 20261011000000 2371 lab.test. dK2q...
        '''),
    P('''The `ad` flag means *authenticated data*: the resolver validated the signature chain. Seeing it in the answer from a resolver you trust is the evidence. (Output is illustrative; `lab.test` is not signed in reality.) [DNS](#dns/macos) already sketched encrypted DNS and DNSSEC; the table above is what each of them does not protect.'''),

    H2('SPF, DKIM and DMARC: who may speak for a domain?', 'mail'),
    P('''Email was designed with no check that the `From` address is genuine. Three DNS records were added later to repair that, and each has a mode in which it does nothing:'''),
    TABLE(['Record', 'Says', 'Weak setting', 'Result'], [
        ['**SPF** (`TXT v=spf1`)', 'which servers may send mail for the envelope domain', '`~all` (soft fail), `?all` (neutral) or `+all` (anyone)', 'a forged message is flagged at most, not rejected'],
        ['**DKIM** (`selector._domainkey`)', 'the public key that verifies a signature on the message', 'no signing, or a short or shared key', 'nothing proves the content came from the domain'],
        ['**DMARC** (`_dmarc`)', 'what to do when SPF and DKIM do not **align with the visible `From` domain**', '`p=none` (report only)', 'receivers deliver forged mail and send you a report'],
    ], 'The three records that stop spoofed mail'),
    WIDGET('hkmail'),
    RUN('''
        def spoofable(spf, dmarc):
            """Could a stranger send mail that claims this domain and have it delivered?"""
            spf_hard = spf.strip().endswith("-all")
            policy = dict(p.strip().split("=", 1) for p in dmarc.split(";") if "=" in p).get("p", "none")
            if policy in ("quarantine", "reject"):
                return "no: DMARC says " + policy
            if not spf_hard:
                return "yes: SPF is not a hard fail and DMARC is p=" + policy
            return "partly: SPF fails closed, but DMARC is p=none, so receivers decide"

        print(spoofable("v=spf1 mx include:_spf.mailer.test ~all", "v=DMARC1; p=none; rua=mailto:dmarc@lab.test"))
        print(spoofable("v=spf1 mx -all", "v=DMARC1; p=reject; rua=mailto:dmarc@lab.test"))
        print(spoofable("v=spf1 mx -all", "v=DMARC1; p=none"))
        '''),
    P('''[P05: What Does This Phishing Kit Hide?](#itp-decode) reads the message headers an attacker forges and the ones a receiver uses to catch them. The project box at the end of this chapter is the place to start that work.'''),
    H2('Practice', 'practice'),
    EX('hack-dns-ex-wildcard', 'Brute-force subdomains without being fooled', 'py',
       '''Write `enumerate_hosts(domain, words, resolve)` that returns a dictionary of `{name: address}` for the names that **really** exist. First ask `resolve` for a name that cannot exist (for example `zz-no-such-host.DOMAIN`). If it answers, that address is the wildcard
       answer: discard any guess that returns it. Then print the real hosts for `WORDS`, sorted by name, as `name address`.''',
       '''
       ZONE = {"www.lab.test": "192.0.2.10", "dev.lab.test": "192.0.2.41", "vpn.lab.test": "192.0.2.30"}
       WORDS = ["www", "mail", "dev", "vpn", "test", "admin", "api", "staging"]

       def resolve(name):                       # a zone with a wildcard: unknown names answer 192.0.2.99
           return ZONE.get(name, "192.0.2.99")

       def enumerate_hosts(domain, words, resolve):
           wild = resolve("zz-no-such-host." + domain)
           found = {}
           for w in words:
               name = w + "." + domain
               ip = resolve(name)
               if ip is not None and ip != wild:
                   found[name] = ip
           return found

       for name, ip in sorted(enumerate_hosts("lab.test", WORDS, resolve).items()):
           print(name, ip)
       ''',
       hints=['A name that cannot exist is the control sample: whatever it returns is "no real answer".', 'A resolver without a wildcard returns `None` for the control name, and then every answer counts.'],
       why='''This is the whole reason subdomain tools have a wildcard check, and it is the same idea as a negative control in an experiment. Without it, the output lists eight "hosts", five of them imaginary.''',
       starter='''
       ZONE = {"www.lab.test": "192.0.2.10", "dev.lab.test": "192.0.2.41", "vpn.lab.test": "192.0.2.30"}
       WORDS = ["www", "mail", "dev", "vpn", "test", "admin", "api", "staging"]

       def resolve(name):                       # a zone with a wildcard: unknown names answer 192.0.2.99
           return ZONE.get(name, "192.0.2.99")

       def enumerate_hosts(domain, words, resolve):
           return {}

       for name, ip in sorted(enumerate_hosts("lab.test", WORDS, resolve).items()):
           print(name, ip)
       ''',
       check='''
       assert enumerate_hosts("lab.test", WORDS, resolve) == {"www.lab.test": "192.0.2.10", "dev.lab.test": "192.0.2.41", "vpn.lab.test": "192.0.2.30"}
       plain = lambda n: {"www.x.test": "192.0.2.1"}.get(n)
       assert enumerate_hosts("x.test", ["www", "ftp"], plain) == {"www.x.test": "192.0.2.1"}, "with no wildcard, every answer counts"
       assert out.strip().split("\\n") == ["dev.lab.test 192.0.2.41", "vpn.lab.test 192.0.2.30", "www.lab.test 192.0.2.10"], repr(out)
       '''),
    EX('hack-dns-ex-zone-audit', 'Audit a zone', 'py',
       '''Write `audit(zone_text)` that returns a sorted list of findings, one string per finding, from these rules: `non-production NAME` for an `A` record whose first label is `dev`, `staging`, `test`, `jenkins` or `backup`; `private-address NAME ADDRESS` for an `A` record with a private address;
       `external-cname NAME TARGET` for a `CNAME` whose target is not inside `lab.test`; `spf-softfail lab.test` for a SPF `TXT` that ends in `~all` or `?all`; `dmarc-monitor-only NAME` for a DMARC record with `p=none`. Strip trailing dots and quotes. Print the findings.''',
       ZONE.strip() + '''

import ipaddress

RFC1918 = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]

def is_internal(ip):
    return any(ipaddress.ip_address(ip) in net for net in RFC1918)

def audit(zone_text):
    findings = []
    for line in zone_text.strip().splitlines():
        name, ttl, _, rtype, data = line.split(None, 4)
        name, data = name.rstrip("."), data.strip().strip('"').rstrip(".")
        label = name.split(".")[0]
        if rtype == "A":
            if label in ("dev", "staging", "test", "jenkins", "backup"):
                findings.append(f"non-production {name}")
            if is_internal(data):
                findings.append(f"private-address {name} {data}")
        elif rtype == "CNAME" and not data.endswith(".lab.test"):
            findings.append(f"external-cname {name} {data}")
        elif rtype == "TXT":
            if data.startswith("v=spf1") and data.endswith(("~all", "?all")):
                findings.append(f"spf-softfail {name}")
            if data.startswith("v=DMARC1") and "p=none" in data:
                findings.append(f"dmarc-monitor-only {name}")
    return sorted(findings)

for f in audit(ZONE):
    print(f)
''',
       hints=['Split each line into five parts with `line.split(None, 4)`: the data can contain spaces.', 'Do not use `is_private` here: Python also counts the documentation ranges (`192.0.2.0/24`) as private. Test the three RFC 1918 blocks `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16` yourself.', '`str.endswith` accepts a tuple of endings.'],
       why='''Notice the trap in the hint: `is_private` is true for documentation and other reserved ranges too, so a "private address" rule built on it would have flagged every public test address in this zone. The exact blocks matter. Six lines of rules produce the same findings a person would list after reading the zone, and the script can run every week on every zone you own. That is the shape of most defensive tooling: take what a tester notices once and make it a check that never gets tired.''',
       starter=ZONE.strip() + '''

import ipaddress

def audit(zone_text):
    return []

for f in audit(ZONE):
    print(f)
''',
       check='''
       assert audit(ZONE) == ["dmarc-monitor-only _dmarc.lab.test", "external-cname old-shop.lab.test shops.saasco.test", "non-production dev.lab.test", "non-production jenkins.lab.test", "private-address db1.lab.test 10.0.0.5", "spf-softfail lab.test"], audit(ZONE)
       assert audit('lab.test. 3600 IN TXT "v=spf1 mx -all"') == [], "a hard-fail SPF record is fine"
       assert out.strip().split("\\n")[0] == "dmarc-monitor-only _dmarc.lab.test", repr(out)
       '''),
    EX('hack-dns-ex-tunnel', 'Catch the tunnel', 'py',
       '''`LOG` is a resolver log in the format `time client type name`. For each `(client, parent)` pair, where the parent is the last two labels of the name, flag the pair when it has **at least 6 queries**, **every name is different**, and the **average length of the part before the parent is over 25 characters**.
       Print `CLIENT PARENT COUNT` for each flagged pair, sorted. The ordinary lookups and the repeated telemetry name must not be flagged.''',
       '''
       LOG = """
       09:14:01 192.168.1.23 A www.example.com
       09:14:05 192.168.1.23 A github.com
       09:14:54 192.168.1.23 A e2c4a0d4-1b3f-4a9e-9d33-7f2c6b9a1e55.telemetry.vendor.test
       09:15:01 192.168.1.23 A e2c4a0d4-1b3f-4a9e-9d33-7f2c6b9a1e55.telemetry.vendor.test
       09:15:10 192.168.1.50 TXT dq34imfel2ngqpefdt6j52g3zc7melst.wh62mmg.t.lab-c2.test
       09:15:12 192.168.1.50 TXT bmtct5bfbqbuwuvdhg4z3k2d4pnr5mtc.zq2p4xl.t.lab-c2.test
       09:15:14 192.168.1.50 TXT m5kvx3nnqxwcbqqhh2rb5p6dbkdr6gto.p4xlvdn.t.lab-c2.test
       09:15:16 192.168.1.50 TXT qu3vh2z5pjy4gk5wnr7yfl2cozs4xk3a.nenbq2.t.lab-c2.test
       09:15:18 192.168.1.50 TXT 6zjwplc3dnk2h7qosr4fx5gyw2v3tbmc.xvdn.t.lab-c2.test
       09:15:20 192.168.1.50 TXT hk7s3pqy2wt5vzb4gr6dxjf2lqm3cn5a.jd9.t.lab-c2.test
       09:15:22 192.168.1.50 TXT c2gk5vtw3npx7hqfz4rjy6sbm2dl3qka.p4.t.lab-c2.test
       09:15:24 192.168.1.60 A pool.ntp.org
       """

       def parent(name):
           return ".".join(name.split(".")[-2:])

       def flagged(log):
           groups = {}
           for line in log.strip().splitlines():
               _, client, _, name = line.split()
               groups.setdefault((client, parent(name)), []).append(name)
           res = []
           for (client, par), names in groups.items():
               stems = [n[: -len(par) - 1] for n in names]
               if len(names) >= 6 and len(set(names)) == len(names) and sum(map(len, stems)) / len(stems) > 25:
                   res.append((client, par, len(names)))
           return sorted(res)

       for client, par, n in flagged(LOG):
           print(client, par, n)
       ''',
       hints=['Group the names with a dictionary keyed by `(client, parent)`.', 'Remove the parent from the end of a name to get the part that carries the data.', 'The telemetry name is repeated, so `len(set(names))` is smaller than `len(names)` for it.'],
       why='''Each condition removes a false positive: the count removes occasional long names, uniqueness removes retries and repeated telemetry, and length removes ordinary lookups. Real detections add entropy and the record type, and are tuned against a week of your own logs so that the alert fires rarely and means something.''',
       starter='''
       LOG = """
       09:14:01 192.168.1.23 A www.example.com
       09:14:05 192.168.1.23 A github.com
       09:14:54 192.168.1.23 A e2c4a0d4-1b3f-4a9e-9d33-7f2c6b9a1e55.telemetry.vendor.test
       09:15:01 192.168.1.23 A e2c4a0d4-1b3f-4a9e-9d33-7f2c6b9a1e55.telemetry.vendor.test
       09:15:10 192.168.1.50 TXT dq34imfel2ngqpefdt6j52g3zc7melst.wh62mmg.t.lab-c2.test
       09:15:12 192.168.1.50 TXT bmtct5bfbqbuwuvdhg4z3k2d4pnr5mtc.zq2p4xl.t.lab-c2.test
       09:15:14 192.168.1.50 TXT m5kvx3nnqxwcbqqhh2rb5p6dbkdr6gto.p4xlvdn.t.lab-c2.test
       09:15:16 192.168.1.50 TXT qu3vh2z5pjy4gk5wnr7yfl2cozs4xk3a.nenbq2.t.lab-c2.test
       09:15:18 192.168.1.50 TXT 6zjwplc3dnk2h7qosr4fx5gyw2v3tbmc.xvdn.t.lab-c2.test
       09:15:20 192.168.1.50 TXT hk7s3pqy2wt5vzb4gr6dxjf2lqm3cn5a.jd9.t.lab-c2.test
       09:15:22 192.168.1.50 TXT c2gk5vtw3npx7hqfz4rjy6sbm2dl3qka.p4.t.lab-c2.test
       09:15:24 192.168.1.60 A pool.ntp.org
       """

       def parent(name):
           return ".".join(name.split(".")[-2:])

       def flagged(log):
           return []

       for client, par, n in flagged(LOG):
           print(client, par, n)
       ''',
       check='''
       assert flagged(LOG) == [("192.168.1.50", "lab-c2.test", 7)], flagged(LOG)
       assert flagged("09:00:00 10.0.0.1 A a.example.test") == []
       assert out.strip() == "192.168.1.50 lab-c2.test 7", repr(out)
       '''),
    EX('hack-dns-ex-terminal', 'Who is asking for TXT records?', 'terminal',
       '''Use the resolver log `~/lab/sec/dns.txt` (practice terminal, folder `~/lab`). Print how many `TXT` queries each client made, and then the single longest query name.''',
       '''awk '$3=="TXT" {print $2}' sec/dns.txt | sort | uniq -c
awk '{print length($4), $4}' sec/dns.txt | sort -rn | head -1''',
       hints=['Field 3 is the record type and field 2 the client.', '`length($4)` is the number of characters in the name.'],
       why='''Two pipelines turn a log into a lead: *who* (one client sent every TXT query) and *what* (the longest name is machine-made). The next step is not to delete anything but to find out what that machine is, which is the subject of [Detection: Notice in Time](#sec-detect).''',
       verify='''awk '$3=="TXT" {print $2}' sec/dns.txt | sort | uniq -c | grep -q "14 192.168.1.50" && echo OK'''),
    CHECK('hack-dns-checkpoint', 'DNS checkpoint',
          Q('A name server answers an AXFR request from a stranger with the whole zone. What is the correct description?',
            [('Normal behaviour for any public name server', False), ('A misconfiguration: only listed secondaries (ideally with TSIG) should be allowed to transfer', True), ('A feature of DNSSEC', False), ('Only possible over UDP', False)],
            'AXFR is for replication. Anyone who can transfer a zone learns every host in it, including ones never linked to.'),
          Q('`old-shop.lab.test` is a CNAME for a service the company has cancelled. What is the risk?',
            [('None: the record is old', False), ('Someone may register the abandoned name at the provider and serve content under the company\'s domain', True), ('The domain will expire', False), ('DNSSEC will break', False)],
            'A record that outlives the resource it names is a subdomain takeover waiting to happen. Delete the record first when you cancel a service, and inventory records pointing outside your zone.'),
          Q('A subdomain scan prints eight "hosts", all with the same address. What should you suspect?',
            [('Eight servers in one rack', False), ('A wildcard record: unknown names all return one answer', True), ('A DNS tunnel', False), ('DNSSEC', False)],
            'Always test a name that cannot exist. If it answers, remove everything that returns that address.'),
          Q('Which signals together point to DNS tunnelling in a resolver log?',
            [('A single long name', False), ('Many unique, long, random names under one parent from one client, often TXT or NULL queries', True), ('Queries for popular sites', False), ('NXDOMAIN answers', False)],
            'The data must be spread across many different names, each close to the maximum length, because DNS carries little per query. One signal alone has many innocent causes.'),
          Q('DNSSEC and DNS over HTTPS are best described as:',
            [('The same thing under two names', False), ('DNSSEC protects the truth of answers; DoH protects the path to the resolver', True), ('Both only protect the resolver\'s cache', False), ('Replacements for TLS', False)],
            'They solve different problems and complement each other. One without the other leaves a gap.')),
    PROJECT('hack-dns-pr-audit', 'A DNS audit of a zone you own', 'intermediate', 80,
            ['dig', 'zone transfer', 'subdomain enumeration', 'takeover', 'SPF/DKIM/DMARC', 'detection'],
            P('''Audit a domain you own (or the `lab.test` zone in the practice terminal, if you do not own one). Write down every finding with its evidence, and rank them.'''),
            H3('1. Collect'),
            P('''Run `dig` for `NS`, `MX`, `TXT`, `SOA`, `CAA`, and `_dmarc` and the DKIM selector you use. Try `dig axfr` against **each** name server. Save the output in `recon/dns/`.'''),
            H3('2. Enumerate'),
            P('''Combine the names from [certificate logs](#hack-osint), the zone and a small wordlist run through `gobuster dns` (against a resolver you control). Check for a wildcard first. Resolve every name and note where each alias points.'''),
            H3('3. Takeover check'),
            P('''For each `CNAME` that points outside your zone, check that the target resolves and that the provider\'s page is not a "no such site" page. List what you would delete.'''),
            H3('4. Mail'),
            P('''Run your `SPF` and `DMARC` records through the `spoofable` function and say whether a stranger could send as you. Write the record you would publish to change the answer, and the rollout plan (`p=none` with reports first, then `quarantine`, then `reject`).'''),
            H3('5. Detect'),
            P('''Run the tunnel detector on a day of your own resolver log, or on `sec/dns.txt`. Record the false positives and adjust the thresholds until it flags only what you can explain.''')),
    H2("See it for real: DNS as a map", "real"),
    P("Ask the usual questions of a name you may look at, and read what the records give away."),
    SH("dig +short example.com NS"),
    SH("dig +short example.com TXT"),
    SH("dig +short _dmarc.example.com TXT"),
    SH("dig -x 1.1.1.1 +short"),
    P("Name servers, text records (mail policy and verification tokens) and reverse DNS. Run a zone transfer only against a zone you run: `dig AXFR yourzone.test @your-server`."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [Active Reconnaissance](#hack-enum) connects to the services you have discovered and asks each one what it is. For how spoofed DNS answers are really delivered, jump ahead to [Spoofing and Man-in-the-Middle](#hack-spoof).'''),]

terms = [
    ('AXFR', 'a DNS request that asks a server for a complete copy of a zone, used to sync secondary servers'),
    ('zone transfer', 'copying a whole DNS zone between servers; a leak if allowed to strangers'),
    ('TSIG', 'transaction signatures: a shared key that authenticates DNS requests such as zone transfers'),
    ('subdomain enumeration', 'finding the host names under a domain by guessing from wordlists and combining passive sources'),
    ('wildcard record', 'a DNS record (*.example.test) that answers for every name under it, which defeats naive guessing'),
    ('list scan', 'nmap -sL: reverse-resolves a range of addresses without sending probes to them'),
    ('dangling record', 'a DNS record that points at a resource that no longer exists or belongs to someone else'),
    ('subdomain takeover', 'registering the abandoned resource a dangling CNAME points at, and so controlling content under the victim\'s domain'),
    ('DNS tunnelling', 'carrying data inside DNS queries and answers to a name server the attacker controls'),
    ('cache poisoning', 'getting a resolver to store a forged answer, which it then serves to every client'),
    ('Kaminsky attack', 'a 2008 technique that raced forged answers for names that cannot be cached; defeated by source-port randomisation'),
    ('SPF', 'a TXT record listing the servers allowed to send mail for a domain'),
    ('DKIM', 'a signature on each message that receivers verify with a public key in DNS'),
    ('DMARC', 'a policy that tells receivers what to do when mail fails SPF and DKIM alignment with the From domain'),
    ('sinkhole', 'a resolver or policy that answers known-bad names with a harmless address'),
]

CHAPTER = chapter('hack-dns', 'DNS Through an Attacker\'s Eyes',
                  'What records give away, zone transfers, subdomain enumeration and takeover, tunnelling, cache poisoning, DNSSEC, and the DNS records that stop spoofed email',
                  'hack-osint', 125,
                  ['Read what each DNS record type reveals and use it for reconnaissance',
                   'Test for open zone transfers, enumerate subdomains without being fooled by wildcards and spot a dangling record',
                   'Explain how DNS carries data out of a network and write a detector for it',
                   'Explain why cache poisoning became hard, what DNSSEC and encrypted DNS each protect, and what they do not',
                   'Judge from SPF and DMARC whether a domain can be impersonated in mail'],
                  blocks, terms, level='intermediate', part='hack', file='43h-03-dns.gm',
                  needs=['dns', 'hack-osint', 'hack-rules'],
                  summary=[
                      'A DNS query goes to a resolver, so it is not purely passive. Each record type was invented for a harmless reason and doubles as intelligence.',
                      'A name server that answers a zone transfer to anyone hands over every host in the zone. When transfers are refused, testers guess names, and a wildcard makes every guess answer unless a name that cannot exist is tried first.',
                      'A CNAME that outlives the service it named is a subdomain takeover if someone else can register that resource. Remove the record before you cancel the service.',
                      'DNS can carry data out as long, unique names under one parent. Cache poisoning became hard when the source port was randomised. DNSSEC protects the data; encrypted DNS protects the path to the resolver.',
                      'SPF, DKIM and DMARC say who may send mail for a domain, and each has a mode in which it does nothing.',
                  ])
