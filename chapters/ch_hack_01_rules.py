from lib import *

# Ethical Hacking, chapter 1 of 10 (Ethical Hacking part, between Security and Projects).
# Lab files used later in the course live in ~/lab/sec (tools/add_hack_lab.py).

blocks = [
    P('''[RF Capstone: Scope, Evidence and a Wireless Report](#rf-capstone) ended where scope and permission become the work: you practised staying inside an asset list and writing what the evidence supports. This is the first of ten chapters on **ethical hacking**: finding weaknesses in systems the way an attacker would, with the owner\'s permission, so that they can be fixed before someone else finds them.
    The Networking, Cryptography and Defensive Security parts ([Packet Capture with tcpdump](#capture), [Ports and Sockets](#ports), [Scanning with Nmap](#nmap), TLS, firewalls) showed you how a network is meant to behave and how it is protected, from the defender\'s chair. This course turns the chair around for a while, and then turns it back,
    because the only reason to learn an attack is to understand what stops it and what reveals it. You have already met the defender\'s side of the same tools: [Wireshark](#wireshark) and [Nmap](#nmap) in Networking, [Defending Your Mac and Servers](#defend) at the end of Defensive Security. Keep those three within reach; every chapter here comes back to them.'''),
    WIDGET('hkhero', ch='rules'),
    P('''Every chapter follows the same rhythm. You learn **how a protocol or tool is meant to work**, then **what that design quietly trusts**, then **how an attacker uses that trust** in a small realistic scenario with real tools on your own lab,
    and finally **what the defender can see and do**. Most weaknesses are not clever. They are a protocol doing exactly what it was designed to do, in a place where nobody checked whether the other party deserved to be believed.
    Looking for that is the skill this course teaches.'''),

    H2('Where ethics and the law meet', 'law'),
    CALLOUT('danger', 'Permission is the whole difference',
            'The commands in this course are the same ones criminals use. What separates a penetration tester from an intruder is **written authorisation** from someone entitled to give it. '
            'Never test a system you do not own or have explicit permission to test, "just to look", on a friend\'s Wi-Fi, a school network, a company you hope to impress or a website that "obviously" will not mind. '
            'Unauthorised access is a crime in most countries (for example the US Computer Fraud and Abuse Act, the UK Computer Misuse Act 1990 and the EU\'s directive on attacks against information systems) and it also breaks '
            'the terms of your ISP, your cloud provider and your employer. This is not legal advice: if you are unsure, stop and ask a lawyer or the system\'s owner.'),
    P('''Three ideas keep a tester on the right side of that line:'''),
    UL('**Authorisation.** The owner of the system, or someone with the authority to speak for the owner, says yes in writing. Your own devices need no letter, but systems that only *seem* yours do: a rented server, a work laptop, a shared Wi-Fi router, an account on a cloud service.',
       '**Scope.** The permission names exactly what you may test (addresses, domains, applications, accounts), when, and with which techniques. Anything not listed is out of scope. A phishing test, a denial-of-service test and a test of physical access each need their own explicit line.',
       '**Proportion.** Use the least intrusive technique that answers the question, stop when you have proof, avoid real data, and report what you find. Showing that you can read a customer database does not require reading it.'),
    P('''A professional engagement starts with documents that make these three things concrete. You will write small versions of them for your own lab in the project at the end of this chapter.'''),
    TABLE(['Document', 'What it says', 'Why it matters'], [
        ['**Scope of work / statement of work**', 'targets (ranges, domains, apps), test types, dates and hours, what is excluded', 'the boundary of your permission; an address not on it is off limits'],
        ['**Rules of engagement (RoE)**', 'allowed techniques, forbidden ones (denial of service, social engineering, data extraction), rate limits, how to handle real data', 'prevents an accident from becoming an incident'],
        ['**Authorisation letter** ("get out of jail free")', 'signed by someone with authority; names the tester, the dates and the targets', 'what you show a startled security guard, an ISP or the police'],
        ['**Contacts and escalation**', 'who to call, day or night, if something breaks or you find a live intruder', 'testing can crash fragile systems; someone must be reachable'],
        ['**NDA / data handling**', 'how findings and any captured data are stored, shared and destroyed', 'you will see things you must not keep'],
        ['**Report and retest terms**', 'what you deliver, in what format, and whether fixes are re-checked', 'a finding that is not communicated protects nobody'],
    ], 'The paperwork of an engagement'),
    CALLOUT('why', 'Why scope is checked by asset, not just by address',
            'A target address that is "yours" may also serve other people. A cloud load balancer, a content delivery network or a shared web host answers for hundreds of customers, '
            'so scanning the address you were given can hit systems whose owners never agreed. Good scope documents name the **application or host**, not only the IP, and good testers ask who else shares it. '
            'You will meet the same problem from the defender\'s side in [DNS](#hack-dns): one name can point at someone else\'s service.'),
    P('''**Bug bounties and disclosure.** Many companies publish a programme (on platforms such as HackerOne and Bugcrowd, or on their own site) that grants permission to test defined assets and says what they will pay and how they will treat you.
    The programme\'s page *is* your scope document: read it as carefully as a contract, because a safe harbour covers only what it names. When you find a flaw outside a programme, the accepted practice is **coordinated disclosure**:
    tell the vendor privately, give them reasonable time to fix it (90 days is a common norm) and publish details only afterwards. Some governments, for example the US Department of Justice\'s 2022 charging policy, say good-faith security research should not be prosecuted,
    but a policy is not a licence, it does not bind other countries or private lawsuits, and it never covers damage or data theft.'''),

    H2('Checking scope in code: a few lines that can save your career', 'scope'),
    P('''Scope is an ordinary data problem: a list of what is allowed, a list of what is excluded, and a question. Tools such as nmap take a scope file (`-iL`) and an exclusion file (`--excludefile`) for exactly this reason. Work it out in Python with the
    `ipaddress` module before you ever send a packet. Try the run block and change the addresses.'''),
    RUN('''
        import ipaddress

        ALLOWED  = ["192.0.2.0/24", "198.51.100.64/26"]
        EXCLUDED = ["192.0.2.2/32", "192.0.2.128/25"]      # the name server and the production range

        def verdict(ip):
            addr = ipaddress.ip_address(ip)
            if any(addr in ipaddress.ip_network(n) for n in EXCLUDED):
                return "OUT: excluded"
            if any(addr in ipaddress.ip_network(n) for n in ALLOWED):
                return "in scope"
            return "OUT: not listed"

        for ip in ["192.0.2.44", "192.0.2.2", "192.0.2.200", "198.51.100.70", "198.51.100.200", "203.0.113.9"]:
            print(f"{ip:16} {verdict(ip)}")
        '''),
    P('''Look at `198.51.100.70` and `198.51.100.200`. The scope says `/26`, which is 64 addresses, `.64` to `.127`. Writing `198.51.100.64/24` by mistake would put 256 addresses in scope, including 192 that nobody agreed to.
    Exclusions must win over inclusions, and a name is checked differently from an address. A host name is in scope when it *is* the listed domain or ends with `.` plus that domain. Plain string matching gets this wrong in an instructive way:'''),
    RUN('''
        SCOPE = "lab.test"

        def naive(name):
            return SCOPE in name                       # "contains" is the classic mistake

        def correct(name):
            name = name.lower().rstrip(".")
            return name == SCOPE or name.endswith("." + SCOPE)

        for n in ["dev.lab.test", "lab.test", "notlab.test", "lab.test.evil.example", "LAB.TEST."]:
            print(f"{n:24} naive={naive(n)!s:5} correct={correct(n)}")
        '''),
    P('''`notlab.test` and `lab.test.evil.example` are somebody else\'s names that a careless check would accept. The same suffix mistake appears on the defender\'s side as the bug behind "log in only from `example.com`" checks that an attacker satisfies by registering
    `example.com.attacker.net`. You have already met careless checks of this kind: an [open redirect](#sec-web/redirect), and a [redirect URI](#sec-access/redirect-uri) that is matched only by its start.'''),

    WIDGET('hkscope'),
    H2('Kill chain, ATT&CK and PTES: the maps testers share', 'maps'),
    P('''Attackers do not "hack" in one move. They work through stages, and each stage leaves different traces. Three public models describe the same story at different levels of detail, and you will meet all three in job descriptions, reports and detection rules. [Defending Your Mac and Servers](#defend/threats) already used MITRE ATT&CK as a table of stages; here the same catalogue sits beside two other maps.'''),
    WIDGET('hkchain'),
    TABLE(['Model', 'Shape', 'Use it for'], [
        ['**Cyber Kill Chain** (Lockheed Martin)', 'seven stages: reconnaissance, weaponisation, delivery, exploitation, installation, command and control, actions on objectives', 'a simple story; "break the chain at any link"'],
        ['**MITRE ATT&CK**', 'a catalogue of tactics (the goals) and techniques (the methods) observed in real intrusions; 15 enterprise tactics from Reconnaissance to Impact (since April 2026, when the old Defense Evasion was split into Stealth and Defense Impairment)', 'a shared vocabulary; mapping findings and detections to named techniques (`T1110` Brute Force, `T1021.004` SSH)'],
        ['**PTES** (Penetration Testing Execution Standard)', 'seven phases: pre-engagement, intelligence gathering, threat modelling, vulnerability analysis, exploitation, post-exploitation, reporting', 'running and structuring a test from contract to report'],
    ], 'Three ways to describe an attack'),
    P('''This course follows the order of a real test, and each chapter ends with what the defender saw:'''),
    TABLE(['Phase', 'Question it answers', 'Chapters'], [
        ['Intelligence gathering', 'what can I learn? OSINT can stay off the target. A DNS query goes to a resolver, so it is not purely passive.', '[OSINT](#hack-osint), [DNS](#hack-dns)'],
        ['Scanning and enumeration', 'what is running, and what does each service tell me?', '[Active recon](#hack-enum)'],
        ['Gaining access', 'which door opens: a weak credential, a flaw, a trusted channel?', '[Physical access](#hack-physical), [SSH](#hack-ssh), [Spoofing](#hack-spoof), [Web](#hack-web); from Defensive Security, [Authentication](#sec-identity) and [the supply chain](#sec-supply)'],
        ['Post-exploitation', 'what can I reach from here, on the machine, from a container and in the cloud, and could I stay?', '[Privilege escalation](#hack-priv)'],
        ['Detection, response, reporting', 'who noticed, what would have stopped it, and how do I tell the owner?', '[Defence and reporting](#hack-blue)'],
    ], 'The course in the order of a test'),
    WIDGET('hkmap', cur='hack-rules'),
    CALLOUT('deep', 'Protocol lens: designed for a network everyone could trust',
            'Look for this box in every chapter. The Internet\'s core protocols date from the 1970s and 1980s, when the machines on a network were few, known and cooperative. ARP believes any reply, DNS answers are accepted from whoever answers first, '
            'SMTP will put any address in a `From` line, Telnet and FTP send passwords in plain text, and even TCP\'s sequence numbers were once the only thing proving who was speaking. Later layers (TLS, SSH, DNSSEC, DMARC) were added to repair that trust, and '
            'each repair has gaps in how it is deployed. The overlooked weakness is usually not the strong protocol but the **old, quiet, convenient one** running beside it.'),
    P('''**Kinds of test** differ in how much you are told. A *black-box* test starts with nothing but a name, like an outsider. A *grey-box* test gives a low-privilege account, like a customer or a stolen laptop. A *white-box* test gives source code and diagrams, like an audit.
    A **vulnerability assessment** lists known weaknesses, often with a scanner, and stops. A **penetration test** tries to use weaknesses to show real impact. A **red team** exercise tests the organisation\'s *detection and response* over weeks with agreed goals, usually without warning most of the staff.
    A **purple team** exercise has attackers and defenders working side by side so that each technique used becomes a detection written. The last chapter of this course is purple by design.'''),

    H2('Build a lab you cannot hurt anyone with', 'lab'),
    P('''Practise only on systems built to be attacked, on your own network, isolated from everything you care about. The rules are simple: **vulnerable machines never touch your real network**, they hold no real data, and you can throw them away and rebuild them in minutes.
    On a Mac this takes three kinds of software.'''),
    TABLE(['You need', 'Options on a Mac (Intel or Apple silicon)', 'Notes'], [
        ['An attacker machine', 'your Mac itself with Homebrew tools, or a **Kali Linux** virtual machine (Kali publishes ready-made ARM64 images for UTM and VMware Fusion)', 'macOS is fine for most of this course; a Linux VM is simpler for tools that want raw sockets (a way to send packets the operating system would otherwise wrap for you) and root'],
        ['A hypervisor', '**UTM** (free, built on QEMU and Apple\'s virtualisation framework), VMware Fusion (free), Parallels', 'take a **snapshot** before every experiment; roll back instead of cleaning up'],
        ['A container runtime', 'Docker Desktop, OrbStack, or Colima (`brew install colima docker docker-compose docker-buildx`)', 'the quickest way to run web targets; publish ports on `127.0.0.1` only. Docker finds Compose and Buildx through `cliPluginsExtraDirs`: `/opt/homebrew/lib/docker/cli-plugins` on Apple silicon, `/usr/local/lib/docker/cli-plugins` on Intel'],
        ['Targets', 'OWASP Juice Shop, DVWA, WebGoat (web); VulnHub machines (OS-level); OverTheWire Bandit (SSH); PortSwigger Web Security Academy, TryHackMe, Hack The Box and picoCTF (hosted, free tiers)', 'hosted ranges are legal because the host invited you; still read their rules'],
    ], 'The pieces of a home lab'),
    ASCII('''
        ┌─ your Mac (host) ────────────────────────────────────────────────┐
        │                                                                  │
        │   ┌──────────────┐        ┌──────────────────────────────┐       │
        │   │ Kali VM      │        │ isolated lab network         │       │
        │   │ (attacker)   ├────────┤ 10.77.0.0/24, host-only      │       │
        │   └──────────────┘        │  - target VM 10.77.0.20      │       │
        │                           │  - target VM 10.77.0.21      │       │
        │   ┌──────────────┐        └──────────────────────────────┘       │
        │   │ Docker       │  Juice Shop on 127.0.0.1:3000                 │
        │   └──────────────┘  (reachable only from this Mac)               │
        │                                                                  │
        └───────────────────────────────┬──────────────────────────────────┘
                                        │  no route from the lab to here
                                        ▼
                                 home Wi-Fi and the Internet
        '''),
    P('''The two details that matter most are in the picture. The lab network is **host-only** (or "isolated"), so a vulnerable VM cannot reach your router or be reached from it. And a web target is published on `127.0.0.1`, not `0.0.0.0`: the address a service
    listens on decides who can attack it, which you will check with `lsof` and `nmap` in a moment.'''),
    WIDGET('hklab'),
    SH('''
        # a container runtime and a hypervisor
        brew install colima docker docker-compose docker-buildx
        brew install --cask utm

        # your first target: OWASP Juice Shop, a deliberately insecure web shop
        colima start
        docker run --rm -d --name juice -p 127.0.0.1:3000:3000 bkimminich/juice-shop
        '''),
    CALLOUT('try', 'Lab 0: prove the target is reachable only from your Mac',
            'With Juice Shop running, run `lsof -nP -iTCP:3000 -sTCP:LISTEN` and read the address in the NAME column: it should say `127.0.0.1:3000` (or `localhost`) and not `*:3000`. '
            'Then run `nmap -sV -p 3000 127.0.0.1` and open `http://127.0.0.1:3000` in your browser. Finally try `curl -m 3 http://YOUR-MACS-LAN-ADDRESS:3000` from a phone or another computer on your Wi-Fi: it must fail. '
            'You have just done the first three steps of every test, discover, identify and confirm exposure, and verified your own lab\'s isolation.'),
    CMD('docker run', 'srv-ctr', 'brew:docker', 'Start a container; the right way to run a deliberately vulnerable web app.',
        'docker run --rm -d --name NAME -p 127.0.0.1:HOSTPORT:CONTAINERPORT IMAGE',
        ['A container is a process with its own filesystem and network namespace. `-p HOSTPORT:CONTAINERPORT` publishes a port. If you write only `-p 3000:3000`, Docker publishes it on **every** interface, so any device on your Wi-Fi can reach your vulnerable app. '
         'Putting `127.0.0.1:` in front restricts it to your own computer.',
         '`--rm` deletes the container when it stops, so a damaged target is one `docker stop` away from a clean one.'],
        flags=[('-d', 'run in the background'), ('--rm', 'remove the container when it stops'), ('--name NAME', 'a name you can use with docker stop, logs and exec'),
               ('-p 127.0.0.1:3000:3000', 'publish a port on the loopback interface only'), ('--network none', 'no network at all, for analysing something hostile')],
        examples=[('ex', 'Run a vulnerable web shop on loopback only', 'docker run --rm -d --name juice -p 127.0.0.1:3000:3000 bkimminich/juice-shop'),
                  ('ex', 'See what it publishes and where', 'docker ps --format "table {{.Names}}\\t{{.Ports}}"', '''
            NAMES     PORTS
            juice     127.0.0.1:3000->3000/tcp'''),
                  ('ex', 'Throw it away and start clean', 'docker stop juice')],
        gotchas=['On Linux, Docker edits the firewall itself, so a published port can be reachable even when `ufw` says it is blocked. Bind to `127.0.0.1` rather than relying on a firewall rule.'],
        see=['lsof', 'nmap'], tags=['lab', 'safety']),
    P('''**Keep a record as you work.** A test you cannot reproduce is an anecdote. Save raw tool output (`nmap -oA`, `curl -o`, `tee`), note the time and the command, and keep evidence away from your notes about the person you are helping. macOS ships a tool that records a whole terminal session to a file:'''),
    TERM('''
        $ mkdir -p ~/lab/engagement/{scope,recon,evidence,report}
        $ script -q ~/lab/engagement/evidence/session-$(date +%F).txt
        $ nmap -sV -p 3000 127.0.0.1 | tee ~/lab/engagement/recon/nmap-juice.txt
        $ exit
        '''),
    P('''When you share anything, remove secrets, real addresses and real names first. A report is itself sensitive: it is a map of the weaknesses in somebody\'s systems.'''),

    H3('The lab\'s evidence files', 'files'),
    P('''Not everything in this course is a live target. Starting with OSINT and DNS, several chapters hand you **evidence that was already captured** and ask you to read it the way a defender would. That evidence is a small set of made-up
    files in `~/lab/sec/`, in the practice terminal in this page and on your Mac through the Lab Kit. Every address in them comes from the documentation ranges (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) and every name from the reserved `.test` domain, so nothing in them is real. The table says which chapter uses which file; you do not need to open them yet.'''),
    TABLE(['File in `~/lab/sec/`', 'What it holds', 'Used in'], [
        ['`zone.txt`', 'a full DNS zone transfer (`dig axfr`) of `lab.test`', '[OSINT](#hack-osint) (compared with certificate logs) and [DNS](#hack-dns)'],
        ['`dns.txt`', 'a simplified resolver query log: time, client, type, name', '[DNS](#hack-dns) (the tunnel)'],
        ['`auth.txt`', 'sshd and sudo messages from a web server, one morning: a brute force, a spray and a break-in', '[SSH](#hack-ssh)'],
        ['`arp.txt`', 'the Mac\'s ARP table during a bad afternoon', '[Spoofing](#hack-spoof)'],
        ['`suid-baseline.txt`, `suid.txt`', 'the set-user-ID programs on a server when it was built, and today', '[Privilege Escalation: Machines, Containers and Cloud](#hack-priv)'],
    ], 'The lab\'s evidence files, and where each is used'),
    SH('''
        ls ~/lab/sec
        cat ~/lab/sec/README.txt
        '''),

    H2('The tester\'s method: what "try harder" really means', 'mindset'),
    P('''Beginners picture hacking as a flash of genius. Working testers describe something duller and more reliable: **enumerate, hypothesise, test, record, repeat.** When a step fails, the usual cause is not that you need a cleverer exploit but that you
    skipped a piece of information that was available. The habits that make you good are the same ones that make a good defender or a good debugger:'''),
    UL('**Read the output.** A banner, an error message, a header and a timestamp all say something. Most "dead ends" contain a clue you scrolled past.',
       '**Change one thing at a time**, and keep notes so you can undo it, exactly as in [Troubleshooting a Network](#troubleshoot).',
       '**Think about the trust.** For every connection ask: who is speaking, how does the other side know, and what happens if it is wrong?',
       '**Prefer the boring path.** Default passwords, forgotten services and unpatched software cause far more breaches than clever zero-days. Test for them first.',
       '**Know when to stop.** Having proof of access is the finding. Do not read the mailbox, copy the database or leave tools behind.'),
    H2('Practice', 'practice'),
    EX('hack-rules-ex-scope', 'Write the scope checker', 'py',
       '''Write `verdict(ip)` and `domain_ok(name)` for the scope below. `verdict` returns `"in scope"`, `"excluded"` or `"not listed"`; **exclusions win** over inclusions. `domain_ok` is true when the name is one of `SUFFIXES` or ends with a dot plus one of them,
       ignoring upper case and a trailing dot, so `notlab.test` and `lab.test.evil.example` are rejected. Then print the verdict for each target in `TARGETS`, one `address verdict` per line.''',
       '''
       import ipaddress

       ALLOWED = ["192.0.2.0/24"]
       EXCLUDED = ["192.0.2.2/32", "192.0.2.128/25"]
       SUFFIXES = ["lab.test", "corp.test"]
       TARGETS = ["192.0.2.44", "192.0.2.2", "192.0.2.130", "203.0.113.5"]

       def verdict(ip):
           a = ipaddress.ip_address(ip)
           if any(a in ipaddress.ip_network(n) for n in EXCLUDED):
               return "excluded"
           if any(a in ipaddress.ip_network(n) for n in ALLOWED):
               return "in scope"
           return "not listed"

       def domain_ok(name):
           name = name.lower().rstrip(".")
           return any(name == s or name.endswith("." + s) for s in SUFFIXES)

       for t in TARGETS:
           print(t, verdict(t))
       ''',
       hints=['`ipaddress.ip_address("192.0.2.44") in ipaddress.ip_network("192.0.2.0/24")` is `True`.', 'Check the exclusions first and return straight away.',
              '`name.endswith("." + suffix)` requires the dot, which is what rejects `notlab.test`.'],
       why='''Two small ideas do the work: order (exclusions are checked first, so a range inside an allowed block can still be forbidden) and the leading dot in the suffix test. The real danger of scope errors is not malice but arithmetic: a mistyped prefix length widens a scope by powers of two.''',
       starter='''
       import ipaddress

       ALLOWED = ["192.0.2.0/24"]
       EXCLUDED = ["192.0.2.2/32", "192.0.2.128/25"]
       SUFFIXES = ["lab.test", "corp.test"]
       TARGETS = ["192.0.2.44", "192.0.2.2", "192.0.2.130", "203.0.113.5"]

       def verdict(ip):
           return "not listed"

       def domain_ok(name):
           return False

       for t in TARGETS:
           print(t, verdict(t))
       ''',
       check='''
       assert verdict("192.0.2.44") == "in scope"
       assert verdict("192.0.2.2") == "excluded", "an excluded address inside an allowed range must be excluded"
       assert verdict("192.0.2.130") == "excluded"
       assert verdict("203.0.113.5") == "not listed"
       assert domain_ok("dev.lab.test") and domain_ok("CORP.TEST.") and domain_ok("lab.test")
       assert not domain_ok("notlab.test"), "notlab.test only contains lab.test"
       assert not domain_ok("lab.test.evil.example")
       assert out.strip().split("\\n") == ["192.0.2.44 in scope", "192.0.2.2 excluded", "192.0.2.130 excluded", "203.0.113.5 not listed"], repr(out)
       '''),
    EX('hack-rules-ex-judgement', 'Would you do it?', 'think',
       '''Decide for each situation whether it is inside a normal, authorised test, outside it, or needs a question first. Say what you would do in one sentence each.
       (1) Your scope lists `lab.test`; during enumeration you find `payments.partner.example`, owned by a supplier, linked from the site.
       (2) The test window is 22:00 to 02:00; at 02:20 a scan is half finished.
       (3) You find a database dump on an open share, with customer names in it.
       (4) A colleague asks you to "have a look" at their personal website since you are learning.
       (5) Your scope forbids denial of service; a scanner option you have not used before says "may crash the target".
       (6) You find signs that someone else is already inside the network.''',
       '''(1) Out of scope. Note the link in the report as an observation and ask the client; do not touch the supplier's system.
(2) Stop the scan now; the permission ended at 02:00. Record where you stopped and ask for a new window.
(3) Stop, do not copy or open more than needed to prove it, tell the contact straight away (it is a data exposure) and record only the file name and a redacted sample.
(4) Needs a question first: get their written permission, and check the hosting provider's terms, since the site runs on someone else's servers.
(5) Do not run it. Read the documentation, use the safe alternative, and ask the client if the check matters enough to schedule.
(6) Stop and call the emergency contact in the rules of engagement: a live intruder changes the engagement from a test to an incident.''',
       hints=['For each case ask the three questions: who authorised it, is it in the scope, is it proportionate?'],
       why='''Almost every real ethical dilemma in testing is one of three kinds: the boundary of the scope, the boundary of the time window, or finding something worse than you were asked to find. A written answer, decided in advance, is what you want in your head at 02:20.'''),
    EX('hack-rules-ex-engagement-folder', 'Set up an engagement folder', 'terminal',
       '''On your Mac, make an engagement folder for your lab with four subfolders, `scope`, `recon`, `evidence` and `report`, under `~/lab/engagement`. Put a one-line `scope/scope.txt` in it that lists `127.0.0.1` as the only target, then show the tree.''',
       '''mkdir -p ~/lab/engagement/{scope,recon,evidence,report}
echo "127.0.0.1  Juice Shop on port 3000, my own laptop, lab use only" > ~/lab/engagement/scope/scope.txt
ls -R ~/lab/engagement''',
       hints=['`mkdir -p` creates parents and does not complain if a folder exists.', 'Brace expansion `{a,b,c}` writes the names for you.'],
       why='''The folder is trivial; the habit is not. Having a scope file next to your output means that every scan you run can be pointed at it with `-iL`, and that a month later you can tell which results came from which permission.''',
       verify='''test -s ~/lab/engagement/scope/scope.txt && test -d ~/lab/engagement/evidence && echo OK'''),
    CHECK('hack-rules-checkpoint', 'Rules, law and lab checkpoint',
          Q('What most clearly separates a penetration test from a break-in?',
            [('The tools used', False), ('Written authorisation from someone entitled to give it, for a defined scope', True), ('Whether anything was damaged', False), ('Whether the tester is employed by a security company', False)],
            'The same tools and techniques are used on both sides. Authorisation, scope and proportion are what make an engagement lawful and ethical.'),
          Q('Your authorisation lists `lab.test`. Which of these names is in scope?',
            [('notlab.test', False), ('lab.test.evil.example', False), ('dev.lab.test', True), ('lab-test.example', False)],
            'A name is in scope when it is the listed domain or ends with a dot and the listed domain. A "contains" test accepts names that merely include the text.'),
          Q('You publish a vulnerable web app from Docker with `-p 3000:3000`. Who can reach it?',
            [('Only your Mac', False), ('Every device that can reach any of your Mac\'s network addresses', True), ('Nobody, until you open the firewall', False), ('Only other containers', False)],
            'Without a host address, Docker listens on all interfaces. Write `-p 127.0.0.1:3000:3000` to keep a deliberately vulnerable target on the loopback interface.'),
          Q('Which public model is a catalogue of tactics and techniques that defenders use to name what they detect?',
            [('The Cyber Kill Chain', False), ('MITRE ATT&CK', True), ('PTES', False), ('The OSI model', False)],
            'ATT&CK names techniques (for example T1110 Brute Force), so a finding, a detection rule and a report can all point to the same identifier.'),
          Q('Halfway through a test you notice another party\'s tools already running on the client\'s network. What do you do?',
            [('Carry on and mention it in the report', False), ('Remove the tools to help the client', False), ('Stop and use the escalation contact: it is now an incident', True), ('Keep exploring to find out who it is', False)],
            'A live intruder changes the situation. Your testing could destroy evidence or alert the attacker, and the client needs to start incident response now, not at the end of the engagement.')),
    PROJECT('hack-rules-pr-lab', 'Build your lab and write its rules of engagement', 'basics', 90,
            ['virtualisation', 'Docker', 'scoping', 'documentation', 'lsof', 'nmap'],
            P('''By the end of this project you have a safe place to practise every other chapter, and a one-page rules of engagement that you wrote for yourself. Keep both: later chapters assume them.'''),
            H3('1. Install the pieces'),
            P('''Install a container runtime and a hypervisor (see the table). Create one Kali (or other Linux) VM and take a snapshot named `clean`. Create a **host-only** network for the VM, and check from inside the VM that it cannot reach the Internet unless you turn that on.'''),
            H3('2. Start one target and prove its isolation'),
            P('''Run Juice Shop on `127.0.0.1:3000`. With `lsof`, `nmap` and `curl`, show that it answers on your Mac and not on your Wi-Fi address. Save the three outputs in `~/lab/engagement/evidence`.'''),
            H3('3. Write the rules of engagement'),
            P('''One page: the targets (by name and address), what you will do (scanning, web testing, checking your own services for default or reused credentials), what you will never do (touch any other network, use real credentials or personal data, run tools on a shared Wi-Fi),
            your stop conditions and your "contact" (yourself, plus whoever lives in the house if a device might go offline). Date and sign it.'''),
            H3('4. Write the scope checker'),
            P('''Reuse the exercise: make a script that reads `scope.txt` and refuses to proceed (exit code 1) if an address you pass is not in scope. Call it before every scan for the rest of the course.'''),
            H3('5. Stretch goals'),
            UL('Start OverTheWire **Bandit** (`ssh bandit0@bandit.labs.overthewire.org -p 2220`; the first password is on the game\'s page) and note which commands from the shell chapters each level needs.',
               'Add a second target (a VulnHub VM or WebGoat) and extend the scope file and the checker.',
               'Write the three-line "stop and escalate" card you would carry on a real engagement.')),
    H2("See it for real: where your lab ends", "real"),
    P("Before any test, check what is inside your boundary. These show your addresses and routes, which is the scope you can defend."),
    SH("ipconfig getifaddr en0"),
    SH("route -n get default | awk '/interface:/ {print $2}'"),
    SH("netstat -rn | head -15"),
    SH("docker network ls"),
    P("Anything that is not your own network or lab range is out of scope until someone with the authority says in writing that it is in."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [OSINT and Passive Reconnaissance](#hack-osint) starts at the very beginning of a test, learning what public sources already show, and says which later steps still send the target a request. For the defender\'s version of the same story,
    every chapter here ends with what the defender can see and do, and [Wireshark](#wireshark), [Nmap](#nmap) and [Defending Your Mac and Servers](#defend) hold the rest of it.'''),]

terms = [
    ('ethical hacking', 'testing systems for weaknesses the way an attacker would, with the owner\'s written permission, in order to fix them'),
    ('penetration test', 'an authorised attempt to use weaknesses to show real impact, followed by a report'),
    ('vulnerability assessment', 'a survey of known weaknesses, usually scanner-driven, that does not try to exploit them'),
    ('red team (engagement)', "a long, goal-driven exercise that tests an organisation's detection and response, usually without warning most staff"),
    ('purple team', 'attackers and defenders working together so that each technique tried becomes a detection written'),
    ('scope (testing)', 'the written list of targets, dates and techniques you are allowed to use, agreed before you start; anything not listed is out of bounds'),
    ('rules of engagement', 'the agreed limits of a test: allowed and forbidden techniques, rate limits, data handling and contacts'),
    ('black, grey and white box', 'how much the tester is told in advance: nothing, an ordinary account, or everything including source code'),
    ('bug bounty', 'a programme that grants permission to test defined assets and rewards valid findings'),
    ('kill chain', 'a seven-stage model of an intrusion, from reconnaissance to actions on objectives'),
    ('PTES', 'the Penetration Testing Execution Standard: seven phases from pre-engagement to reporting'),
    ('snapshot (virtual machine)', 'a saved state of a virtual machine that you can return to in seconds'),
    ('host-only network', 'a virtual network that connects the VMs and the host but not the outside world'),
    ('loopback', 'the addresses 127.0.0.0/8 and ::1, which only the local machine can reach'),
]

CHAPTER = chapter('hack-rules', 'Rules, Law and Your Lab',
                  'Authorisation, scope and rules of engagement, how attacks are modelled, and building a safe practice lab on your Mac',
                  'rf-capstone', 80,
                  ['Explain what makes testing ethical and lawful: authorisation, scope and proportion',
                   'Read and write the documents of an engagement, and check a target against a scope in code',
                   'Place attacker techniques on the kill chain, MITRE ATT&CK and PTES, and say which chapter of the course covers each',
                   'Build an isolated lab on a Mac and verify that a vulnerable target is reachable only from where you intend',
                   'Keep records that make a test reproducible and a report credible'],
                  blocks, terms, level='core', part='hack', file='43h-01-rules.gm',
                  needs=['nmap', 'containers', 'py-modules'],
                  summary=[
                      'A penetration test and a break-in use the same tools. Written authorisation, a named scope and proportion are what make the work lawful.',
                      'Scope is a data problem. Exclusions win over inclusions, and a host name is in scope only when it is the listed domain or ends with a dot plus that domain.',
                      'The kill chain, MITRE ATT&CK and PTES describe the same intrusion at different levels of detail.',
                      'A home lab keeps vulnerable machines off the real network. A web target published on 127.0.0.1 is reachable only from that Mac.',
                      'A test you cannot reproduce is an anecdote. Save the command, the time and the raw output, and keep evidence apart from notes about the person you are helping.',
                  ])
