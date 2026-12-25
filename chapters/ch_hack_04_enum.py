from lib import *

# Ethical Hacking, chapter 4 of 10.

BANNERS = '''
BANNERS = [
    "SSH-2.0-OpenSSH_8.4p1 Debian-5+deb11u3",
    "SSH-2.0-OpenSSH_9.8p1",
    "SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.5",
    "220 (vsFTPd 2.3.4)",
    "220 mail.lab.test ESMTP Postfix (Debian/GNU)",
]
'''

blocks = [
    P('''[DNS Through an Attacker\'s Eyes](#hack-dns) left you with names, records and a zone. Passive reconnaissance told you what exists. **Active reconnaissance** connects to it, and **enumeration** is the patient part that follows: for each service that answers, extract everything it will volunteer (its version, its users, its shares, its paths, its configuration)
    until you understand what it is and how it could go wrong. The [Scanning with Nmap](#nmap) chapter found the open ports; this chapter is about what to do next with each one. It is where most real tests are won, and almost never with anything clever.'''),
    WIDGET('hkhero', ch='enum'),
    CALLOUT('danger', 'This part touches the target',
            'Everything from here on sends packets to someone\'s machine. Do it only inside your written scope, in your agreed window, at a rate the target can bear. Run the commands in this chapter against your own lab (the `127.0.0.1` Juice Shop, your VMs, devices you own), not against a neighbour\'s printer or your employer\'s server.'),

    H2('From an open port to a plan', 'plan'),
    P('''A port number is a rumour (it is why `nmap -sV` in [Scanning with Nmap](#nmap/versions) reads banners at all): a service on 8080 may be a web proxy, an admin console or a build server. Enumeration replaces rumours with facts, in a loop: **identify** the protocol, **ask** it politely for what it exposes, **record** the answer, and **decide** what to try next. The table is the starting
    checklist for the services you will meet most. Notice how few of the "attacks" are attacks at all: most are a normal question asked by someone who should not be allowed to.'''),
    P('''**SMB** is the Windows file-sharing protocol. A **null session** is an anonymous connection with no user name or password. **SMB signing** is a check that each message really came from the other party. **LDAP** (Lightweight Directory Access Protocol) is the directory of users, groups and machines. An **anonymous bind** asks that directory questions with no login, and `namingContexts` is the list of directory roots it will name. **Network-level authentication** on RDP asks for credentials before a full desktop session starts.'''),
    WIDGET('hkloop'),
    TABLE(['Port', 'Service', 'First questions to ask', 'Often found', 'Fix'], [
        ['21', 'FTP', 'banner; anonymous login; writable directories', 'anonymous access; plain-text passwords', 'SFTP instead; disable anonymous'],
        ['22', 'SSH', 'version; offered key exchange, ciphers and authentication methods (see [SSH](#hack-ssh))', 'password login enabled; old versions', 'keys only; patching'],
        ['25', 'SMTP', 'banner; `EHLO` features; `VRFY`/`EXPN`; open relay', 'user names confirmed by `VRFY`', 'disable `VRFY`; authenticate relay'],
        ['53', 'DNS', 'zone transfer, version.bind (see [DNS](#hack-dns))', 'open AXFR; recursion for anyone', 'restrict both'],
        ['80, 443, 8080', 'HTTP(S)', 'headers, cookies, `robots.txt`, certificate names, directories, virtual hosts', 'admin pages; default credentials; backup files', 'remove or protect; patching'],
        ['111, 2049', 'RPC, NFS', '`showmount -e`: which exports, to whom', 'a share exported to everyone', 'export to named hosts only'],
        ['139, 445', 'SMB', 'null session; share list; signing required?', 'world-readable shares; guest access', 'disable guest; require signing'],
        ['161/udp', 'SNMP', 'try the community strings `public` and `private`', 'default read community; full device inventory', 'SNMPv3, or restrict by source'],
        ['389, 636', 'LDAP', 'anonymous bind; the base `namingContexts`', 'anonymous read of the directory', 'require authentication'],
        ['3306, 5432, 6379, 27017', 'MySQL, PostgreSQL, Redis, MongoDB', 'is it reachable at all? does it demand a password?', 'a database open to the network, Redis with no password', 'bind to localhost; firewall; authenticate'],
        ['3389, 5900', 'RDP, VNC', 'is it exposed? is network-level authentication on?', 'remote desktop on the Internet', 'VPN or gateway only'],
    ], 'A first enumeration checklist'),
    P('''The mechanical part of this checklist can be generated from scan results, which saves time and makes sure no port is skipped. Try it on a greppable nmap result (`-oG`):'''),

    H2('Banners: what a service says about itself', 'banners'),
    P('''Many protocols begin with the server announcing itself. SSH sends its version before anything else, FTP and SMTP greet with a line of text, and HTTP puts a `Server` header on every response. You can read a banner with nothing more than a TCP connection: that is the whole use of `nc`
    in the [Ports and Sockets](#ports) chapter. `nmap -sV` automates it and adds probes for services that stay silent until asked.'''),
    TERM('''
        $ nc -nv 192.168.1.50 22
        Connection to 192.168.1.50 port 22 [tcp/*] succeeded!
        SSH-2.0-OpenSSH_9.2p1 Debian-2+deb12u3
        $ curl -sI http://192.168.1.50/ | head -4
        HTTP/1.1 200 OK
        Server: nginx/1.22.1
        Content-Type: text/html
        X-Powered-By: PHP/8.2.7
        $ printf 'EHLO test\\r\\nVRFY root\\r\\nQUIT\\r\\n' | nc -w 3 192.168.1.60 25
        '''),
    P('''A banner is a claim, not a measurement. It can **overstate**: a custom banner or a hardened server may hide or fake its version. And it can **mislead the other way**: Debian and Ubuntu fix security problems by patching the old version rather than upgrading, so `OpenSSH_9.6p1 Ubuntu-3ubuntu13.5` may already contain the fix
    for a flaw that affects "OpenSSH 9.6p1". Treat a version as a **hypothesis**, look up what the distribution\'s package changelog says, and where it is safe and authorised, test the behaviour instead of reading the label.'''),
    CALLOUT('deep', 'Protocol lens: the greeting nobody turned off',
            'Banners exist because early protocols assumed the client was a person at a keyboard who wanted to know what they had reached. The cure is cheap and incomplete: `ServerTokens Prod` in Apache, `server_tokens off` in nginx and `DebianBanner no` in OpenSSH shorten what is said. '
            'That is hygiene, not security: the real defence is to patch, because a scanner can usually fingerprint a service by *how* it behaves even when it is silent about *what* it is.'),

    H2('Web services: where most of the surface is', 'http'),
    P('''Most targets are web applications, so web enumeration is the largest part of the work. Do it in layers, from the quietest to the noisiest.'''),
    UL('**Read what is already there.** The headers (`Server`, `X-Powered-By`, `Set-Cookie`), the page source, `robots.txt`, `sitemap.xml`, `/.well-known/`, JavaScript files (which list API routes) and the TLS certificate (`openssl s_client -connect host:443 -servername host | openssl x509 -noout -subject -ext subjectAltName`, for the other names it covers).',
       '**Recognise the stack from small details.** Cookie names are fingerprints: `PHPSESSID` means PHP, `JSESSIONID` Java, `connect.sid` Express, `laravel_session` Laravel, `csrftoken` Django. Error pages, favicon hashes and default files do the same.',
       '**Check the usual mistakes by name.** `/.git/HEAD` (an exposed repository: the entire source), `/.env`, `/backup.zip`, `/server-status`, `/admin`, `/phpinfo.php` and the default paths of the framework you found.',
       '**Then guess.** A directory brute force requests thousands of paths from a wordlist and keeps the interesting answers (`200`, `301`, `401`, `403`). It is loud, which is exactly how a defender spots it.'),
    WIDGET('hkweblayers'),
    CMD('ffuf', 'sec-scan', 'brew:ffuf', 'Fast web fuzzer: request many variations of a URL and keep the answers that look interesting.',
        'ffuf -u URL/FUZZ -w WORDLIST [-mc CODES] [-fc CODES] [-t N] [-rate N]',
        ['`ffuf` replaces the word `FUZZ` in a URL, header or body with each line of a wordlist and reports the responses that match your filters. Use it to find hidden directories and files (`/FUZZ`), virtual hosts (`-H "Host: FUZZ.lab.test"`) and parameters.',
         'Lines that are all alike (the same size, word count and status) are noise: a site that answers `200` for every path needs `-fs SIZE` to drop its "not found" page. Always begin with a small wordlist and a low `-rate`; a big scan is noisy and can be a denial of service on a small server.'],
        flags=[('-u URL', 'target with FUZZ where the word goes'), ('-w FILE', 'wordlist (SecLists `Discovery/Web-Content` is the usual source)'), ('-mc 200,301,401,403', 'keep only these status codes'), ('-fs SIZE', 'filter out responses of this size'),
               ('-t 10', 'number of concurrent requests'), ('-rate 20', 'requests per second at most'), ('-H "Host: FUZZ.lab.test"', 'fuzz a header, for virtual hosts'), ('-o out.json', 'save the results')],
        examples=[('ex', 'Directories on your own lab target, gently', 'ffuf -u http://127.0.0.1:3000/FUZZ -w ~/lab/words.txt -mc 200,301,403 -t 10 -rate 20', '''
            admin                   [Status: 403, Size: 287, Words: 20, Lines: 10, Duration: 4ms]
            ftp                     [Status: 200, Size: 11062, Words: 1255, Lines: 357, Duration: 6ms]
            .git/HEAD               [Status: 200, Size: 23, Words: 2, Lines: 2, Duration: 3ms]'''),
                  ('ex', 'Virtual hosts that share one address', 'ffuf -u http://127.0.0.1:8080/ -H "Host: FUZZ.lab.test" -w subdomains.txt -fs 1534')],
        gotchas=['A `403` is not "nothing there": it says the path exists and you are not allowed. A `404` that comes back as a `200` page with "not found" text needs a size filter.'],
        see=['curl -I', 'gobuster dns', 'nmap'], tags=['web', 'enumeration']),
    P('''**The defender sees every one of those requests.** A brute force leaves a block of `404`s from one address in seconds, asking for `/admin`, `/.env`, `/wp-login.php` and `/backup.zip` in turn. The practice terminal\'s `access.log` is a small web server log with some of that in it:'''),

    H2('File shares, SNMP, mail and directories', 'services'),
    P('''Older office protocols are the best-stocked part of most networks and the least looked after. They were designed for trusted LANs, so many default to **answering anyone**. Each command below is a single polite question; run them only against devices you own.'''),
    CMD('smbclient -L', 'sec-scan', 'brew:samba', 'List the shares a Windows or Samba file server offers, with no password.',
        'smbclient -L //HOST -N        smbutil view -N //HOST',
        ['`-L` asks the server for its share list, and `-N` skips the password prompt so that you try an anonymous ("null") session. A server that answers lists its shares and often its comment text, domain and software version. Then try to connect to each share the same way (`smbclient //HOST/share -N`) and see what is readable.',
         'On a Mac, `smbutil view -N //HOST` is built in and does the share list; `smbutil` also shows the negotiated protocol. Look at whether **SMB signing** is required: without it, a machine in the middle can relay authentication (see [Spoofing](#hack-spoof)).'],
        flags=[('-L //HOST', 'list shares'), ('-N', 'no password (anonymous)'), ('-U USER', 'try a user name'), ('-m SMB3', 'force a protocol version'), ('-c "ls"', 'run one command on a share and exit')],
        examples=[('ex', 'What does the NAS share with the whole network?', 'smbclient -L //192.168.1.60 -N', '''
            	Sharename       Type      Comment
            	---------       ----      -------
            	public          Disk      Shared files
            	backups         Disk
            	IPC$            IPC       IPC Service (nas Samba 4.17.12)
            SMB1 disabled -- no workgroup available'''),
                  ('ex', 'The same, with the macOS built-in', 'smbutil view -N //192.168.1.60')],
        gotchas=['A share named `backups` that lists without a password is a finding even if it is empty today. Note which shares are writable: a writable share is an upload point.'],
        see=['nmap', 'nc'], tags=['enumeration', 'smb']),
    CMD('snmpwalk', 'sec-scan', 'brew:net-snmp', 'Read a device\'s management data over SNMP, using a community string as the "password".',
        'snmpwalk -v2c -c COMMUNITY HOST [OID]',
        ['SNMP lets monitoring systems read (and sometimes change) a device\'s settings: interfaces, addresses, routing and ARP tables, running processes, installed software. Versions 1 and 2c authenticate with a **community string** sent in clear text over UDP. The defaults, `public` for read and `private` for write, are still found on printers, switches and cameras.',
         'A read-only community on a router returns its routing table and the ARP table of every neighbour: a map of the whole network. A *write* community can change the configuration. SNMPv3 adds real authentication and encryption.'],
        flags=[('-v2c', 'protocol version 2c'), ('-c STRING', 'the community string'), ('-On', 'show numeric OIDs'), ('system', 'walk only the system group: description, uptime, contact, name')],
        examples=[('ex', 'The system group of a router you own', 'snmpwalk -v2c -c public 192.168.1.1 system', '''
            SNMPv2-MIB::sysDescr.0 = STRING: Linux router 5.15.0 #1 SMP aarch64
            SNMPv2-MIB::sysName.0 = STRING: router
            SNMPv2-MIB::sysContact.0 = STRING: admin@lab.test
            SNMPv2-MIB::sysLocation.0 = STRING: hallway cupboard''')],
        gotchas=['SNMP is UDP, so a scan with only TCP never sees it. `sudo nmap -sU -p 161 --open HOST` checks.'],
        see=['nmap -sU'], tags=['enumeration', 'udp']),
    TABLE(['Service', 'One question', 'What a "yes" means'], [
        ['**SMTP**', '`VRFY root` or `RCPT TO:<name@lab.test>`', 'the server confirms which user names exist, a list for password attacks and phishing'],
        ['**NFS**', '`showmount -e HOST`', 'an exported directory with no host restriction: mount it and read it'],
        ['**LDAP**', '`ldapsearch -x -H ldap://HOST -s base namingContexts`', 'anonymous read of the directory: users, groups, machines'],
        ['**Redis**', '`redis-cli -h HOST PING`', '`PONG` without a password: full read and write of the data, often a path to the host'],
        ['**Bonjour / mDNS**', '`dns-sd -B _ssh._tcp local`', 'devices announce their names and services to the whole LAN without being asked'],
    ], 'More one-line questions'),
    CALLOUT('deep', 'Protocol lens: services that announce themselves',
            'Not all enumeration is asking. Bonjour (mDNS), UPnP/SSDP and NetBIOS were built so that a printer or laptop could be found without any setup, so they **broadcast**: names, models, services, sometimes the user\'s full name in the host name ("Maria\'s MacBook Pro"). '
            'A tester who only listens on the network learns the inventory without sending a probe. Try `dns-sd -B _services._dns-sd._udp local` on your own network and read how much is announced, then decide which of those services should leave the building at all.'),

    H2('Which door, and which chapter', 'doors'),
    P('''Every row in this chapter\'s tables has been one answer to a single underlying question: **given a target, which door is actually open, and what does opening it take?** It is worth laying that question out explicitly before going further, because the rest of this course is organised around
    exactly this map.'''),
    WIDGET('hkdoors'),
    TABLE(['You are looking at', 'Is it a...', 'The door is...', 'Covered in'], [
        ['An address that answers on port 22, 80, 443...', 'service running on a **host**', 'a network credential or a flaw in that service', '[SSH](#hack-ssh), [Web and API](#hack-web)'],
        ['An address that answers on port 23, 80 or SNMP\'s 161, and is a gateway or switch', 'service running on **network infrastructure**', 'the same as above, but compromising it can expose every host behind it', 'this chapter\'s SNMP row, [Spoofing](#hack-spoof)'],
        ['A login prompt you can reach, but have no credential for', 'an **authentication boundary**', 'a weak or reused credential, a session flaw, or a recovery-flow gap, never a cracked hash in this course', '[Authentication](#sec-identity), [Authorisation and Sessions](#sec-access/sessions)'],
        ['A machine you can physically touch, or a USB port you can reach', 'not a network question at all', 'an unlocked session, an unrestricted port, or an unencrypted disk', '[Physical and Local Access](#hack-physical)'],
        ['A foothold you already have, on one account or one host', 'a **post-access** question', 'a misconfigured permission, not a new door', '[Privilege Escalation: Machines, Containers and Cloud](#hack-priv)'],
    ], 'From "what answered" to "which chapter"'),
    P('''That table is also the direct answer to a question worth stating once, plainly: a port being open on a *router* rather than a *server* changes what compromising it gets you (everything behind it, rather than one host), but it does not change *how* you reach it, which is still "find the
    service, then find its weakness", exactly as this chapter has practised. Whether the next step after that is a shell over SSH, a browser hitting a web app, or a USB cable at the device itself depends entirely on which of the five rows above you are actually standing in front of, not on which
    sounds more advanced.'''),
    H2('Practice', 'practice'),
    EX('hack-enum-ex-plan', 'Turn a scan into an enumeration plan', 'py',
       '''`SCAN` holds two hosts in nmap\'s greppable format. Write `ports(line)` returning the sorted list of **open** TCP port numbers on a `Host:` line (ignore `closed` and `filtered`). `PLAYBOOK` maps a port to the first command to run. Print the plan as `ADDRESS:PORT  COMMAND`, hosts in
       the order given and ports ascending, with `{host}` replaced by the address. Ports with no playbook entry print `ADDRESS:PORT  (research this service)`.''',
       '''
       import re

       SCAN = """
       Host: 192.168.1.50 (pi.lan)\\tPorts: 22/open/tcp//ssh///, 80/open/tcp//http///, 8080/filtered/tcp//http-proxy///
       Host: 192.168.1.60 (nas.lan)\\tPorts: 22/open/tcp//ssh///, 445/open/tcp//microsoft-ds///, 5000/open/tcp//upnp///, 9100/closed/tcp//jetdirect///
       """

       PLAYBOOK = {
           22: "nc -nv {host} 22",
           80: "curl -sI http://{host}/",
           445: "smbclient -L //{host} -N",
       }

       def ports(line):
           return sorted(int(p) for p, state in re.findall(r"(\\d+)/(\\w+)/tcp", line) if state == "open")

       for line in SCAN.strip().splitlines():
           host = line.split()[1]
           for port in ports(line):
               cmd = PLAYBOOK.get(port, "(research this service)")
               print(f"{host}:{port}  {cmd.format(host=host)}")
       ''',
       hints=['`re.findall(r"(\\d+)/(\\w+)/tcp", line)` returns `(port, state)` pairs.', 'The address is the second word on the line.', '`dict.get(key, default)` handles the ports with no entry.'],
       why='''A playbook turns experience into a checklist: the next time you see a port, you do not decide whether to look at it. That is also how the commercial scanners work, and why a tester’s skill shows in what is on the list and in how carefully each entry is run. Note that the filtered port 8080 and the closed 9100 are ignored: you only enumerate what answered.''',
       starter='''
       import re

       SCAN = """
       Host: 192.168.1.50 (pi.lan)\\tPorts: 22/open/tcp//ssh///, 80/open/tcp//http///, 8080/filtered/tcp//http-proxy///
       Host: 192.168.1.60 (nas.lan)\\tPorts: 22/open/tcp//ssh///, 445/open/tcp//microsoft-ds///, 5000/open/tcp//upnp///, 9100/closed/tcp//jetdirect///
       """

       PLAYBOOK = {
           22: "nc -nv {host} 22",
           80: "curl -sI http://{host}/",
           445: "smbclient -L //{host} -N",
       }

       def ports(line):
           return []

       for line in SCAN.strip().splitlines():
           host = line.split()[1]
           for port in ports(line):
               cmd = PLAYBOOK.get(port, "(research this service)")
               print(f"{host}:{port}  {cmd.format(host=host)}")
       ''',
       check='''
       assert ports(SCAN.strip().splitlines()[0]) == [22, 80], "a filtered port is not open"
       assert ports(SCAN.strip().splitlines()[1]) == [22, 445, 5000], "a closed port is not open"
       assert out.strip().split("\\n") == ["192.168.1.50:22  nc -nv 192.168.1.50 22", "192.168.1.50:80  curl -sI http://192.168.1.50/", "192.168.1.60:22  nc -nv 192.168.1.60 22", "192.168.1.60:445  smbclient -L //192.168.1.60 -N", "192.168.1.60:5000  (research this service)"], repr(out)
       '''),
    EX('hack-enum-ex-banners', 'Read the banners with care', 'py',
       '''`BANNERS` are lines read from five services. Write `assess(banner)` returning one of these strings. For OpenSSH from 8.5 up to but **not including** 9.8 (the range affected by CVE-2024-6387, "regreSSHion"): `in CVE-2024-6387 range` and, if the banner shows `Debian` or `Ubuntu`, add `; distro build, check the package changelog`.
       For other OpenSSH versions: `outside CVE-2024-6387 range`. For `vsFTPd 2.3.4`: `backdoored release (CVE-2011-2523)`. Anything else: `no version to assess`. Print `BANNER -> RESULT` for each.''',
       BANNERS.strip() + '''

import re

def assess(banner):
    m = re.search(r"OpenSSH_(\\d+)\\.(\\d+)", banner)
    if m:
        version = (int(m[1]), int(m[2]))
        if (8, 5) <= version < (9, 8):
            note = "in CVE-2024-6387 range"
            if "Debian" in banner or "Ubuntu" in banner:
                note += "; distro build, check the package changelog"
            return note
        return "outside CVE-2024-6387 range"
    if "vsFTPd 2.3.4" in banner:
        return "backdoored release (CVE-2011-2523)"
    return "no version to assess"

for b in BANNERS:
    print(b, "->", assess(b))
''',
       hints=['Compare versions as tuples of integers: `(9, 6) < (9, 8)` is true, whereas as text `"9.10" < "9.8"`.', 'Test the specific cases first (vsFTPd), then the general ones.', '`re.search(r"OpenSSH_(\\d+)\\.(\\d+)", text)` gives the major and minor numbers.'],
       why='''Two lessons are packed into five lines. Version comparison must be numeric (`9.10` is newer than `9.8`, which text comparison gets backwards), and the "distro build" note records the reason a version string alone cannot settle the question. The vsFTPd line is real history: in 2011 the download site for 2.3.4 was briefly replaced with a copy containing a backdoor, so that exact version number became evidence.''',
       starter=BANNERS.strip() + '''

import re

def assess(banner):
    return "no version to assess"

for b in BANNERS:
    print(b, "->", assess(b))
''',
       check='''
       assert assess("SSH-2.0-OpenSSH_8.4p1 Debian-5+deb11u3") == "outside CVE-2024-6387 range"
       assert assess("SSH-2.0-OpenSSH_9.8p1") == "outside CVE-2024-6387 range", "9.8 contains the fix"
       assert assess("SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.5") == "in CVE-2024-6387 range; distro build, check the package changelog"
       assert assess("SSH-2.0-OpenSSH_9.10p1") == "outside CVE-2024-6387 range", "compare versions as numbers"
       assert assess("SSH-2.0-OpenSSH_9.0p1") == "in CVE-2024-6387 range"
       assert assess("220 (vsFTPd 2.3.4)") == "backdoored release (CVE-2011-2523)"
       assert assess("220 mail.lab.test ESMTP Postfix (Debian/GNU)") == "no version to assess"
       assert len(out.strip().split("\\n")) == 5, repr(out)
       '''),
    EX('hack-enum-ex-weblog', 'Who is feeling for doors?', 'terminal',
       '''In the practice terminal (or on your Mac, in `~/lab`) use `access.log`. Count the responses with a status starting `4` for each client address, show the three busiest, and then print the paths that the busiest address asked for, each with how many times.''',
       '''awk '$9 ~ /^4/ {print $1}' access.log | sort | uniq -c | sort -rn | head -3
top=$(awk '$9 ~ /^4/ {print $1}' access.log | sort | uniq -c | sort -rn | head -1 | awk '{print $2}')
grep "^$top " access.log | awk '{print $7}' | sort | uniq -c | sort -rn''',
       hints=['In this log format the status code is field 9 and the path is field 7.', '`uniq -c` counts runs of identical lines, so sort first.', 'Command substitution `$(...)` lets you reuse the top address.'],
       why='''A client that gets a lot of 4xx answers is guessing. The paths tell you what it is looking for (`/.env`, `/admin`, `/wp-login.php`), which tells you what it expects the site to be. The same pipeline, scheduled and turned into an alert, is the cheapest web-scanner detector there is.''',
       verify='''awk '$9 ~ /^4/ {print $1}' access.log | sort | uniq -c | sort -rn | head -1 | grep -q . && echo OK'''),
    CHECK('hack-enum-checkpoint', 'Enumeration checkpoint',
          Q('Why is a version in a banner a hypothesis rather than a fact?',
            [('Banners are encrypted', False), ('It can be hidden or faked, and distributions patch old versions without changing the number', True), ('Banners only show the operating system', False), ('Nmap cannot read them', False)],
            'The banner tells you what the service says. A package changelog or a safe behavioural test tells you what it is. Treat the number as a lead.'),
          Q('A directory brute force against your site would most visibly appear in the web server log as:',
            [('A single `200` response', False), ('A burst of `404`s (and some `403`/`301`s) from one address asking for common paths', True), ('Only failed logins', False), ('Nothing: such scans are invisible', False)],
            'Guessing means many requests for names that mostly do not exist. The pattern is easy to count, and a rate limit or ban list reacts to it.'),
          Q('You can list a NAS\'s shares with `smbclient -L //nas -N` and no password. What is the finding?',
            [('Nothing: listing is harmless', False), ('Anonymous access is enabled, so check which shares are readable or writable and require authentication', True), ('SMB is encrypted', False), ('The NAS is a honeypot', False)],
            'A null session proves the server answers strangers. What matters next is what the shares contain and whether any accepts a write.'),
          Q('A UDP service your TCP scan never reported turns up later. Which is most likely?',
            [('SNMP on port 161', True), ('SSH on port 22', False), ('HTTPS on port 443', False), ('SMTP on port 25', False)],
            'SNMP, DNS, NTP, DHCP, mDNS and VPN protocols are UDP. A scan that checks only TCP misses them, and SNMP\'s default community strings make it a classic overlooked source of data.'),
          Q('Which action best reduces what an attacker learns from enumeration?',
            [('Hiding the banners and doing nothing else', False), ('Exposing less (close ports, restrict by source, remove anonymous access) and patching what remains', True), ('Renaming the server', False), ('Blocking ping', False)],
            'Hiding banners is hygiene. A smaller attack surface and current software are what change the outcome.')),
    PROJECT('hack-enum-pr-lab', 'Enumerate your lab like a tester, then watch yourself do it', 'intermediate', 90,
            ['nmap', 'banner grabbing', 'ffuf', 'SMB', 'SNMP', 'log analysis'],
            P('''Enumerate the lab you built in [Rules, Law and Your Lab](#hack-rules) (Juice Shop on loopback, and any VM you added) from start to finish, and then read the evidence it left on the server. Keep all output in `engagement/recon`.'''),
            H3('1. Scan and plan'),
            P('''Run `nmap -sV -sC -oA recon/scan 127.0.0.1` (and against each VM in scope). Parse the greppable output with the playbook script from the exercise, and extend the playbook with two ports of your own choice.'''),
            H3('2. Enumerate the web service'),
            P('''Collect headers, cookies, `robots.txt`, JavaScript routes and the certificate names. Then run `ffuf` with a small wordlist and `-rate 20`. Note every `200`, `301`, `401` and `403`, and one false positive you had to filter.'''),
            H3('3. Look from the defender\'s side'),
            P('''The access log is a file under `logs/`, so read that file rather than expecting it in `docker logs`. Find your scan with the awk pipeline from the log exercise. How many requests did it make, how fast, and how long would your first alert rule have taken to notice?'''),
            H3('4. Write the table'),
            P('''For each service, one row: port, product and version (with how you know), the finding, how serious it is, and the fix. Mark anything that depends on a banner you have not verified.''')),
    H2("See it for real: enumerate your own Mac", "real"),
    P("What an attacker would list is what you should be able to list first."),
    SH("sudo lsof -nP -iTCP -sTCP:LISTEN"),
    SH("nmap -sV -p- localhost"),
    SH("nc -v localhost 22"),
    SH("curl -sI http://localhost:8000"),
    P("Compare the inside view (`lsof`) with the outside view (`nmap`), grab a banner from each service and note what each one reveals about itself. Skip any command whose service you do not run."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: the table above named doors this course has not opened yet. [Physical and Local Access](#hack-physical) covers the one that has nothing to do with the network. The login itself you know from [Authentication](#sec-identity). After that, the course returns to the network vector in depth,
    starting with [SSH, Attack, Pivot and Defend](#hack-ssh).'''),]

terms = [
    ('active reconnaissance', 'learning about a target by sending it traffic: scans, connections and requests'),
    ('enumeration', 'extracting detailed information from a service: version, users, shares, paths and settings'),
    ('banner grabbing', 'connecting to a port to read what the service announces'),
    ('backported fix', 'a security patch applied to an old version by a distribution, so the version number does not change'),
    ('directory brute force', 'requesting many paths from a wordlist and keeping the ones that exist'),
    ('virtual host', 'one web server answering for several names, chosen by the Host header'),
    ('null session', 'an anonymous connection to a Windows or Samba service, with no user name or password'),
    ('community string', 'the shared "password" of SNMP versions 1 and 2c, sent in clear text'),
    ('SNMP', 'Simple Network Management Protocol: reads (and sometimes sets) the configuration of network devices'),
    ('false positive', 'something flagged that is not a real finding'),
    ('playbook', 'a standard list of first steps for each kind of service'),
]

CHAPTER = chapter('hack-enum', 'Active Reconnaissance',
                  'Turning open ports into understanding: banners and why they mislead, web, SMB, SNMP and mail enumeration, and how every question shows up in the defender\'s logs',
                  'hack-dns', 65,
                  ['Turn scan results into a repeatable enumeration plan for each service',
                   'Read banners as hypotheses, and say why distribution patching and hardening both make versions misleading',
                   'Enumerate web services in layers, from the quiet reading of headers to rate-limited fuzzing',
                   'Ask SMB, SNMP, SMTP, NFS, LDAP and Bonjour their one-line questions on your own devices and say what each answer means',
                   'Recognise enumeration in a server log and reduce what an outsider can learn'],
                  blocks, terms, level='intermediate', part='hack', file='43h-04-enum.gm',
                  needs=['nmap', 'http', 'hack-rules'],
                  summary=[
                      'A port number is a rumour. Enumeration replaces it with facts: identify the protocol, ask what it exposes, record the answer, and decide what to try next.',
                      'A banner is a claim. It can be hidden or faked, and a distribution may patch an old version without changing the number.',
                      'Web enumeration goes from headers and page source to a rate-limited guess of paths. The defender sees every one of those requests in the log.',
                      'Older office protocols were built for trusted networks, so many answer anyone: a null session, a default SNMP community string, an anonymous LDAP bind.',
                      'A port open on a router is still reached by finding the service and then its weakness. Compromising it can expose every host behind it.',
                  ])
