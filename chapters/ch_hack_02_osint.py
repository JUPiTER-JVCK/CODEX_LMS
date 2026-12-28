from lib import *
import samples

# Ethical Hacking, chapter 2 of 10.

CT = '''
CT = [
    {"cn": "www.lab.test",       "names": "www.lab.test\\nlab.test",            "issuer": "Let's Encrypt R11",  "not_before": "2025-03-02"},
    {"cn": "mail.lab.test",      "names": "mail.lab.test",                     "issuer": "Let's Encrypt R11",  "not_before": "2025-03-02"},
    {"cn": "*.lab.test",         "names": "*.lab.test\\nlab.test",              "issuer": "Sectigo RSA DV",     "not_before": "2025-06-18"},
    {"cn": "vpn.lab.test",       "names": "vpn.lab.test",                      "issuer": "Let's Encrypt R11",  "not_before": "2025-09-30"},
    {"cn": "jenkins.lab.test",   "names": "jenkins.lab.test",                  "issuer": "Let's Encrypt R11",  "not_before": "2025-11-04"},
    {"cn": "dev.lab.test",       "names": "dev.lab.test\\nstaging.lab.test",    "issuer": "Let's Encrypt R11",  "not_before": "2026-01-12"},
    {"cn": "hr-portal.lab.test", "names": "hr-portal.lab.test",                "issuer": "DigiCert TLS RSA",   "not_before": "2026-02-20"},
    {"cn": "grafana.lab.test",   "names": "grafana.lab.test",                  "issuer": "Let's Encrypt R11",  "not_before": "2026-05-09"},
    {"cn": "dev.lab.test",       "names": "dev.lab.test\\nstaging.lab.test",    "issuer": "Let's Encrypt R11",  "not_before": "2026-04-13"},
    {"cn": "old-shop.lab.test",  "names": "old-shop.lab.test",                 "issuer": "Let's Encrypt R11",  "not_before": "2024-11-30"},
]
'''

blocks = [
    P('''[Rules, Law and Your Lab](#hack-rules) left you a written scope and a lab that cannot hurt anyone. A test begins long before the first scan. **Open-source intelligence (OSINT)** is everything you can learn from public sources: registries, search engines, certificate logs, code hosting, job adverts, documents and photographs. When it is done without sending
    the target a single packet it is called **passive reconnaissance**, and it matters for two opposite reasons. For an attacker it is cheap, quiet and legal-looking. For a defender it is the closest thing to an honest mirror: *this is what a stranger already knows about you
    before they have tried anything.* Fetching a page, `robots.txt` or response headers is a request to the target, so those steps are not passive.'''),
    WIDGET('hkhero', ch='osint'),
    CALLOUT('danger', 'Organisations, not individuals',
            'OSINT techniques work equally well on people, and that is where harm happens: stalking, harassment and "doxxing" all start as "just public information". In this course, practise on **your own** domains, accounts and photographs, on organisations that have '
            'engaged you in writing, or on programmes that publish their scope. Do not profile private individuals, even ones in your own scope, beyond what the engagement requires, and never keep personal data longer than the report needs it. '
            'Public does not mean harmless, and it does not mean consenting.'),

    H2('What an attacker wants to know', 'questions'),
    P('''Good reconnaissance is driven by questions, not by tools. Each question below has a public source, and each answer shapes the next step of an attack. Read down the "What it enables" column: it is the attacker\'s reasoning.'''),
    TABLE(['Question', 'Public sources', 'Tools', 'What it enables'], [
        ['Which names and addresses belong to the target?', 'registry data (WHOIS, RDAP), routing data (ASN), DNS, certificate logs', '`whois`, RDAP, `dig`, crt.sh, `subfinder`, `amass`', 'the list of things to scan; forgotten hosts'],
        ['What software do they run?', 'HTTP headers, job adverts, page source, internet scanners', '`curl -I` (a request to the target), Wappalyzer, Shodan, Censys', 'which known flaws to try; which defaults to check'],
        ['Who works there, and how are addresses formed?', 'company site, LinkedIn, conference talks, public email lists', 'theHarvester, Hunter, search engines', 'phishing targets, user names for password attacks'],
        ['What did they leave behind by accident?', 'code hosts, paste sites, search-engine caches, document metadata, backups', 'GitHub search, `gitleaks`, `trufflehog`, `exiftool`, Wayback Machine', 'passwords, API keys, internal names, user names'],
        ['Whose credentials are already out?', 'breach corpora', 'Have I Been Pwned (domain search for owners)', 'credential stuffing against login forms and SSH (see [SSH](#hack-ssh))'],
        ['What do they trust?', 'DNS records, SaaS verification strings, supplier lists, status pages', '`dig TXT`, `dig MX`, page source', 'which third party to attack or impersonate'],
    ], 'Reconnaissance as questions'),

    WIDGET('hkosint'),
    H2('Registration data: WHOIS, RDAP and routing', 'whois'),
    P('''Every domain and every block of Internet addresses has a registered holder. The old **WHOIS** protocol (TCP port 43, a plain-text question and a plain-text answer) has given way to **RDAP**, which returns the same facts as JSON over HTTPS. Since January 2025 the registries of generic domains such as `.com` need not answer WHOIS at all, while many country domains still do.
    Since the GDPR many registrars hide personal names behind a privacy service, but the facts that remain are still useful: the **registrar**, the **name servers** (which reveal the DNS or hosting provider), the dates (a domain created last week and used in an email is suspicious)
    and, for addresses, the **network name and owner** and the **autonomous system (ASN)** that announces them.'''),
    TERM('''
        $ whois lab-example.org | grep -iE '^(registrar:|creation date|registry expiry|name server)'
        Registrar: Example Registrar, Inc.
        Creation Date: 2019-04-02T14:21:07Z
        Registry Expiry Date: 2027-04-02T14:21:07Z
        Name Server: NS1.EXAMPLE-DNS.NET
        Name Server: NS2.EXAMPLE-DNS.NET
        $ curl -s https://rdap.org/domain/example.com | jq -r '.events[] | "\\(.eventAction)  \\(.eventDate)"'
        registration  1995-08-14T04:00:00Z
        last changed  2026-01-16T18:26:50Z
        $ whois -h whois.cymru.com " -v 198.51.100.7"
        AS      | IP             | BGP Prefix       | CC | Registry | Allocated  | AS Name
        64500   | 198.51.100.7   | 198.51.100.0/24  | ZZ | example  | 2012-02-01 | EXAMPLE-NET, Example Network
        '''),
    P('''(The first and third outputs above are abridged and made up. Real registry output varies between registries. The second is the genuine shape of an RDAP answer.) The ASN is the key that unlocks **every address the organisation announces**: a query by AS number lists its prefixes,
    which is a scope list for a scanner and a map of where the organisation hosts things.'''),
    P("A WHOIS query is passive from the *target's* point of view: it talks to the registry, never to the organisation. Do not use it to profile a private person; contact data is redacted for good reasons. An address inside a cloud or hosting provider shows the provider, not the customer. Many unrelated sites share one address. [The card for `whois`](#dns/cmd-whois) has the syntax."),

    H2('Certificate transparency: the guest list of the Internet', 'ct'),
    P('''When a browser trusts a certificate it checks more than a signature: public certificate authorities must write every certificate they issue to **public, append-only Certificate Transparency (CT) logs**. The logs exist so that a mistaken or malicious certificate for your domain cannot stay secret. [Digital Certificates and PKI](#crypto-pki/transparency) is the home of how those logs work; here the question is what an attacker reads from them.
    Anyone can search them. For a reconnaissance, they are a gift: a certificate lists the names it covers, so **every host that ever got a publicly trusted certificate appears, including `staging`, `vpn`, `jenkins` and `hr-portal` that were never linked from a web page**. The site
    crt.sh turns the logs into a search box with a JSON mode.'''),
    WIDGET('hkct'),
    SH('''curl -s 'https://crt.sh/?q=%25.lab.test&output=json' | jq -r '.[].name_value' | sort -u'''),
    P('''The data below is shaped like that output (the `name_value` field puts several names in one string, separated by newlines). Turn it into a host list, and notice what an attacker sees that a visitor to the site does not.'''),
    RUN(CT.strip() + '''

hosts = {}
for c in CT:
    for name in c["names"].split("\\n"):
        if name.startswith("*."):                      # a wildcard says the zone exists, but not which hosts
            continue
        hosts.setdefault(name, c["not_before"])
        hosts[name] = min(hosts[name], c["not_before"])

KEYS = ("dev", "stag", "test", "vpn", "jenkins", "admin", "portal", "grafana", "old", "backup")
for name in sorted(hosts):
    flag = "  <-- look first" if any(k in name.split(".")[0] for k in KEYS) else ""
    print(f"{hosts[name]}  {name}{flag}")
'''),
    P('''Compare this with the zone transfer in the practice terminal (`~/lab/sec/zone.txt`, used in the [next chapter](#hack-dns)): CT shows `hr-portal` and `grafana`, which the zone file lacks, and the zone shows `db1` and `backup`, which never needed a certificate.
    Each source sees what the other cannot, which is why testers combine them.'''),
    CALLOUT('deep', 'Protocol lens: a security feature that publishes your inventory',
            'Certificate Transparency is a defence (it exposes rogue certificates), and the same openness leaks names. Two habits change what a stranger can learn. A **wildcard certificate** (`*.lab.test`) hides individual host names, at the price that '
            'one stolen private key now covers every subdomain. And a *private* certificate authority for internal hosts never writes to the public logs. The defender\'s side of CT is to **watch the logs for your own domains** (crt.sh has an RSS feed; services such as Cert Spotter alert you) '
            'so that a certificate you did not request is a same-day alarm.'),

    H2('Search engines, scanners and the Wayback Machine', 'search'),
    P('''Search engines index more than anyone intended: administrative pages, exported spreadsheets, directory listings and error messages that print file paths. **Operators** narrow the search. The same queries, run against your own domain, are a free audit.'''),
    TABLE(['Operator', 'Meaning', 'Example against your own domain', 'What a hit means'], [
        ['`site:`', 'only this domain', '`site:lab.test`', 'what is indexed at all'],
        ['`filetype:`', 'documents of one type', '`site:lab.test filetype:pdf OR filetype:xlsx`', 'documents with authors, paths and sometimes data'],
        ['`inurl:`', 'a word in the address', '`site:lab.test inurl:admin OR inurl:login`', 'management pages that should not be public'],
        ['`intitle:`', 'a word in the page title', '`site:lab.test intitle:"index of"`', 'an open directory listing'],
        ['`"..."` and `-`', 'an exact phrase; exclude a word', '`"lab.test" "password" -site:lab.test`', 'your name appearing in other people\'s pages and pastes'],
    ], 'Search operators that work on most engines'),
    P('''**Internet-wide scanners** such as Shodan and Censys scan the whole IPv4 space continuously, record the banners and certificates and let anyone search them. That changes the question you should ask. It is not "will someone scan me?" but "what did the scanners
    already record?" A query for your own network (`net:198.51.100.0/24` in Shodan, or `ssl.cert.subject.cn:"lab.test"`) lists every open port, product and version that a stranger could use to choose an attack, without having sent you a packet. The **Wayback Machine** adds time:
    pages and files you later deleted may still be retrievable, and old JavaScript files list API endpoints.'''),
    P('''Two small standards are overlooked in both directions. `robots.txt` was designed to ask well-behaved crawlers to stay away from paths; it is also a **list of the paths the owner would rather not be found**. `security.txt` (RFC 9116, at `/.well-known/security.txt`)
    is the opposite: a place to publish a contact for people who find a flaw. Fetching `robots.txt` is a request to the target. Read it only on a target you are allowed to request, and publish `security.txt` on yours.'''),
    RUN('''
        ROBOTS = """
        User-agent: *
        Disallow: /static/tmp/
        Disallow: /admin-backup/
        Disallow: /internal/reports/
        Allow: /public/
        Sitemap: https://www.lab.test/sitemap.xml
        """

        paths = [l.split(":", 1)[1].strip() for l in ROBOTS.splitlines() if l.strip().lower().startswith("disallow:")]
        print("paths the owner asked robots to skip:")
        for p in sorted(paths):
            print("  ", p)
        '''),

    H2('Secrets that leak from code and documents', 'leaks'),
    P('''Developers push code to public hosts, and secrets travel with it: passwords in config files, API keys in scripts, private keys that were "temporarily" committed. A key removed in the next commit is **still in the history**. Services crawl public repositories for exactly
    these patterns within minutes, so a leaked cloud key is usually abused before its owner notices. Attackers search code hosts for your company name and domain, and defenders run the same scanners on their own repositories before pushing.'''),
    SH('''
        brew install gitleaks trufflehog
        gitleaks git --verbose                               # scan a repository, including its history. detect is the old name
        trufflehog git file://. --only-verified              # also tests whether a found key still works
        git log -p -S'AKIA' -- .                             # search history yourself: who added a string, and when
        '''),
    P('''Scanners use two ideas, and you can build both. A **pattern** matches a known format: AWS access key IDs start `AKIA` and have 20 characters, GitHub personal tokens start `ghp_`, private keys start with a `-----BEGIN ... PRIVATE KEY-----` line.
    An **entropy** check catches secrets with no fixed format: a random token uses many different characters, English words and placeholders such as `changeme` do not. [Codes: Shorter, Safer, Repairable](#codes/entropy) is the home of entropy as a measure; here it is used to spot a secret.'''),
    RUN('''
        import math
        from collections import Counter

        def entropy(s):
            counts = Counter(s)
            return -sum(c / len(s) * math.log2(c / len(s)) for c in counts.values())

        for s in ["changeme", "password123", "your-key-here", "9fT2kQ7vXb1LmZ8pRw4Yc6NdA3sHjE0u"]:
            print(f"{entropy(s):4.2f} bits per character   {s}")
        '''),
    WIDGET('hkentropy'),
    P('''Entropy alone raises false alarms (a long identifier or a hash is also "random") and patterns alone miss custom keys, which is why real tools combine both and why **verifying** a finding (does the key still work?) matters. Try it in the secrets exercise in Practice.'''),
    P('''**Metadata** is the other accidental leak. A photograph from a phone carries the device model and, unless the setting is off, **GPS coordinates**; an Office document or PDF carries the author, the software, sometimes the folder path and the printer; a spreadsheet can still hold a hidden sheet; a deleted sheet is removed when the file is saved.
    `exiftool` reads all of it. `exiftool -all=` can remove metadata from a photo; a PDF keeps the old metadata, so export the PDF afresh, and DOCX or XLSX metadata has to be edited inside the archive because ExifTool only reads those files. On a photo, `-all=` removes the [colour profile](#images/profiles) too.'''),
    WIDGET('hkexif'),
    P('''Where do those tags live? Inside the JPEG, before the picture: a small TIFF structure in the `APP1` segment, with the GPS position in its own directory and, often, a thumbnail made before any crop. Here is one photo taken apart; [File Formats](#formats) explained the structure byte by byte.'''),
    WIDGET('exifmap', b64=samples.jpegs()['photo'], title='One photo, taken apart', sub='A phone-style JPEG: the Exif tags a stranger can read, the thumbnail that still shows what was cropped out, and what is left after stripping. Click any tag to see its bytes.'),
    CMD('exiftool', 'sec-audit', 'brew:exiftool', 'Read metadata in photos, PDFs and Office documents, and remove it from a photo.',
        'exiftool [options] FILE...',
        ['`exiftool` prints every tag it can find. For a photo that usually includes the camera, the time and, if location services were on, the position. For documents it shows the author, the application and the creation and modification dates.',
         'Use it before you publish a file (to see what you are giving away), and on files you collect during a test (to learn user names and software versions). On a Mac, `mdls FILE` shows what Spotlight indexed, including `kMDItemLatitude` and `kMDItemLongitude`.',
         '`exiftool -all=` can remove metadata from a photo; a PDF keeps the old metadata, so export the PDF afresh, and DOCX or XLSX metadata has to be edited inside the archive because ExifTool only reads those files.'],
        flags=[('-gps:all', 'only the GPS tags'), ('-a -G1 -s', 'every tag with its group and short names'), ('-all= FILE', 'remove metadata from a photo (writes a backup `FILE_original` unless `-overwrite_original`)'), ('-csv DIR', 'one row per file, for a whole folder')],
        examples=[('ex', 'Where was this photo taken?', 'exiftool -gps:all photo.jpg', '''
            GPS Latitude                    : 51 deg 30' 26.00" N
            GPS Longitude                   : 0 deg 7' 39.00" W
            GPS Position                    : 51 deg 30' 26.00" N, 0 deg 7' 39.00" W'''),
                  ('ex', 'Who wrote this document?', "exiftool -Author -Creator -Producer -LastModifiedBy report.pdf"),
                  ('ex', 'Strip a copy before you share it', 'cp photo.jpg share.jpg && exiftool -all= -overwrite_original share.jpg')],
        gotchas=['Social media sites usually strip location data from uploaded photos, but email attachments, cloud-storage links and files sent as "original size" keep it.'],
        see=['mdls', 'strings'], tags=['recon', 'privacy']),

    H2('People, job adverts and the shape of an email address', 'people'),
    P('''Humans are the largest attack surface, and they publish themselves. A job advert asking for "experience with Okta, Palo Alto firewalls and Kubernetes on AWS" is a software inventory. A conference talk shows diagrams. A staff page, with a couple of known addresses
    such as `anna.berg@lab.test` and `omar.li@lab.test`, reveals the **address convention** (`first.last@`), so any name becomes a guessable address. This is how phishing lists are built, and it is why an authorised **phishing-awareness test** begins with the same step.
    As a defender, treat the staff list, the technology you advertise and the convention as things you cannot hide, and design controls (multi-factor authentication, mail filtering, rate limits, no guessable `admin@` accounts) on the assumption that an attacker knows them.'''),
    H2('Practice', 'practice'),
    EX('hack-osint-ex-ct', 'Read a certificate log', 'py',
       '''`CT` is a list of certificates in the shape crt.sh returns. Write `hostnames(entries)`, returning a sorted list of the unique host names in the certificates: split `names` on newlines, drop wildcards (`*.`) and the bare domain `lab.test`. Write `first_seen(entries, name)`, the
       earliest `not_before` of any certificate covering `name`. Print each host that contains `dev`, `stag`, `vpn`, `jenkins`, `portal`, `grafana` or `old` in its first label as `NAME first seen DATE`.''',
       CT.strip() + '''

def hostnames(entries):
    found = set()
    for c in entries:
        for n in c["names"].split("\\n"):
            if n != "lab.test" and not n.startswith("*."):
                found.add(n)
    return sorted(found)

def first_seen(entries, name):
    return min(c["not_before"] for c in entries if name in c["names"].split("\\n"))

KEYS = ("dev", "stag", "vpn", "jenkins", "portal", "grafana", "old")
for h in hostnames(CT):
    if any(k in h.split(".")[0] for k in KEYS):
        print(h, "first seen", first_seen(CT, h))
''',
       hints=['`set` removes duplicates; `sorted` makes the order stable.', 'Compare dates as strings: `2025-03-02` sorts correctly in text order.', '`h.split(".")[0]` is the first label, for example `dev` in `dev.lab.test`.'],
       why='''Two certificates covered `dev.lab.test` and `staging.lab.test`; the earliest tells you how long the host has existed, and a new name appearing in the logs tomorrow is a change you can alert on. Text dates in ISO form sort correctly as plain strings, which is why logs and certificates use them.''',
       starter=CT.strip() + '''

def hostnames(entries):
    return []

def first_seen(entries, name):
    return ""

KEYS = ("dev", "stag", "vpn", "jenkins", "portal", "grafana", "old")
for h in hostnames(CT):
    if any(k in h.split(".")[0] for k in KEYS):
        print(h, "first seen", first_seen(CT, h))
''',
       check='''
       assert hostnames(CT) == ["dev.lab.test", "grafana.lab.test", "hr-portal.lab.test", "jenkins.lab.test", "mail.lab.test", "old-shop.lab.test", "staging.lab.test", "vpn.lab.test", "www.lab.test"], hostnames(CT)
       assert first_seen(CT, "dev.lab.test") == "2026-01-12", "use the earliest of the certificates that cover the name"
       assert first_seen(CT, "lab.test") == "2025-03-02"
       lines = out.strip().split("\\n")
       assert lines[0] == "dev.lab.test first seen 2026-01-12", lines
       assert "mail.lab.test" not in out and "www.lab.test" not in out
       assert len(lines) == 7, lines
       '''),
    EX('hack-osint-ex-secrets', 'Find the secrets before an attacker does', 'py',
       '''`ADDED` holds lines added in a commit, as `(path, text)` pairs. Write `scan(lines)` returning a sorted list of `(path, kind)` for every secret. Use these rules: `aws-key` = `AKIA` followed by 16 capital letters or digits; `github-token` = `ghp_` followed by 36 letters or digits;
       `private-key` = a `-----BEGIN ... PRIVATE KEY-----` line; `generic-secret` = a quoted value of at least 20 characters assigned to a name that contains `secret`, `token`, `password` or `key` (any case) **and** whose entropy is at least 3.5 bits per character.
       Placeholders such as `changeme` and `your-key-here`, and ordinary values such as a version number, must not be reported. Print each finding as `PATH KIND`.''',
       '''
       import math, re
       from collections import Counter

       ADDED = [
           ("app/settings.py", 'AWS_ACCESS_KEY_ID = "AKIA7TESTLABKEY00001"'),
           ("app/settings.py", "DEBUG = True"),
           ("app/settings.py", 'DB_PASSWORD = "changeme"'),
           ("deploy/ci.yml", "token: ghp_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"),
           ("docs/README.md", 'Set API_KEY="your-key-here" before running'),
           ("scripts/old.sh", "-----BEGIN OPENSSH PRIVATE KEY-----"),
           ("app/client.js", 'const apiSecret = "9fT2kQ7vXb1LmZ8pRw4Yc6NdA3sHjE0u"'),
           ("app/client.js", 'const version = "1.4.2"'),
       ]

       def entropy(s):
           return -sum(c / len(s) * math.log2(c / len(s)) for c in Counter(s).values())

       def scan(lines):
           found = []
           for path, text in lines:
               if re.search(r"AKIA[0-9A-Z]{16}", text):
                   found.append((path, "aws-key"))
               if re.search(r"ghp_[A-Za-z0-9]{36}", text):
                   found.append((path, "github-token"))
               if re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----", text):
                   found.append((path, "private-key"))
               m = re.search(r"(secret|token|password|key)\\w*\\s*[:=]\\s*[\\"']([^\\"']{20,})[\\"']", text, re.I)
               if m and entropy(m.group(2)) >= 3.5:
                   found.append((path, "generic-secret"))
           return sorted(found)

       for path, kind in scan(ADDED):
           print(path, kind)
       ''',
       hints=['Run each pattern on each line with `re.search`; one line can match more than one rule.', 'The generic rule needs a capture group for the value so that you can measure its entropy.',
              '`(?i)` or `re.I` makes the name match case-insensitive: `apiSecret` contains `Secret`.'],
       why='''Notice what the generic rule does and does not do. It ignores `changeme` (too short and too regular) and the version string (the name is not secret-like), and it catches `apiSecret` because it is both well-named and random. It would also flag a random-looking build ID called `cacheKey`:
       every scanner trades missed secrets against false alarms, which is why the real ones verify a candidate by trying it.''',
       starter='''
       import math, re
       from collections import Counter

       ADDED = [
           ("app/settings.py", 'AWS_ACCESS_KEY_ID = "AKIA7TESTLABKEY00001"'),
           ("app/settings.py", "DEBUG = True"),
           ("app/settings.py", 'DB_PASSWORD = "changeme"'),
           ("deploy/ci.yml", "token: ghp_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"),
           ("docs/README.md", 'Set API_KEY="your-key-here" before running'),
           ("scripts/old.sh", "-----BEGIN OPENSSH PRIVATE KEY-----"),
           ("app/client.js", 'const apiSecret = "9fT2kQ7vXb1LmZ8pRw4Yc6NdA3sHjE0u"'),
           ("app/client.js", 'const version = "1.4.2"'),
       ]

       def entropy(s):
           return -sum(c / len(s) * math.log2(c / len(s)) for c in Counter(s).values())

       def scan(lines):
           return []

       for path, kind in scan(ADDED):
           print(path, kind)
       ''',
       check='''
       assert scan(ADDED) == [("app/client.js", "generic-secret"), ("app/settings.py", "aws-key"), ("deploy/ci.yml", "github-token"), ("scripts/old.sh", "private-key")], scan(ADDED)
       assert scan([("x", 'password = "aaaaaaaaaaaaaaaaaaaaaaaa"')]) == [], "a long run of one character has no entropy"
       assert scan([("x", 'name = "Kq9vXb1LmZ8pRw4Yc6NdA3sHjE0uT2"')]) == [], "the name is not secret-like"
       assert out.strip().split("\\n") == ["app/client.js generic-secret", "app/settings.py aws-key", "deploy/ci.yml github-token", "scripts/old.sh private-key"], repr(out)
       '''),
    EX('hack-osint-ex-gps', 'Where was the photo taken?', 'py',
       '''`exiftool` prints a photo\'s position in degrees, minutes and seconds. Write `to_decimal(text)` that turns `51 deg 30' 26.00" N` into a decimal number of degrees: `degrees + minutes/60 + seconds/3600`, negative for `S` and `W`. Print the pair for `LAT` and `LON`, rounded to four decimal places, in the form `51.5072, -0.1275`.''',
       '''
       import re

       LAT = "51 deg 30' 26.00\\" N"
       LON = "0 deg 7' 39.00\\" W"

       def to_decimal(text):
           m = re.match(r"(\\d+) deg (\\d+)' ([\\d.]+)\\" ([NSEW])", text)
           deg, minutes, seconds, hemi = int(m[1]), int(m[2]), float(m[3]), m[4]
           value = deg + minutes / 60 + seconds / 3600
           return -value if hemi in "SW" else value

       print(f"{to_decimal(LAT):.4f}, {to_decimal(LON):.4f}")
       ''',
       hints=['A regular expression with four groups pulls out the parts: degrees, minutes, seconds and the hemisphere letter.', '`hemi in "SW"` is true for south and west, which are negative.'],
       why='''Four decimal places is about 11 metres. A single holiday photo is harmless; a photo of your desk, your front door or your child’s school, shared as an original file, can be turned into an address by the person who receives it. Strip metadata before you share, or turn location tagging off for the camera.''',
       starter='''
       import re

       LAT = "51 deg 30' 26.00\\" N"
       LON = "0 deg 7' 39.00\\" W"

       def to_decimal(text):
           return 0.0

       print(f"{to_decimal(LAT):.4f}, {to_decimal(LON):.4f}")
       ''',
       check='''
       assert abs(to_decimal("51 deg 30' 26.00\\" N") - 51.507222) < 1e-5
       assert abs(to_decimal("0 deg 7' 39.00\\" W") + 0.1275) < 1e-5, "west is negative"
       assert to_decimal("33 deg 52' 0.00\\" S") < 0
       assert out.strip() == "51.5072, -0.1275", repr(out)
       '''),
    EX('hack-osint-ex-own-photo', 'What does your own photo say about you?', 'terminal',
       '''Pick a photo you took on your phone and sent to yourself as the original file. Show every GPS tag in it, and then make a copy with all metadata removed and prove the copy has none.''',
       '''cp ~/Pictures/photo.jpg /tmp/original.jpg
exiftool -gps:all /tmp/original.jpg
cp /tmp/original.jpg /tmp/share.jpg
exiftool -all= -overwrite_original /tmp/share.jpg
exiftool -gps:all /tmp/share.jpg; echo "exit: $?"''',
       hints=['`exiftool -gps:all FILE` prints nothing, and exits 0, when there are no GPS tags.', 'Work on a copy: `-all=` rewrites the file.'],
       why='''Doing it once to a photograph of your own makes the issue concrete in a way no warning does. The same tool run on a folder of documents you are about to publish (`exiftool -r -Author -Creator DIR`) is a standard pre-release check.''',
       verify='''exiftool -gps:all /tmp/share.jpg | wc -l | tr -d ' ' | grep -qx 0 && echo OK'''),
    CHECK('hack-osint-checkpoint', 'OSINT checkpoint',
          Q('Why is a search of Certificate Transparency logs considered passive reconnaissance?',
            [('It uses stolen data', False), ('It queries a public log, not the target, so the target receives no traffic', True), ('It only shows names that are already linked from the website', False), ('It requires the owner\'s permission', False)],
            'CT logs are public and held by third parties. The target sees nothing, even though the result may list hosts it never advertised. That is why it is quiet, and why defenders should read the same logs.'),
          Q('A company switches to a wildcard certificate for `*.lab.test`. What happens to what CT reveals?',
            [('Nothing changes', False), ('Individual host names no longer appear, but one stolen key now covers every subdomain', True), ('The certificate is no longer logged', False), ('Every subdomain becomes public', False)],
            'A wildcard hides which hosts exist, which is a small privacy gain, and concentrates risk in one private key. It is a trade-off, not a fix.'),
          Q('A developer deletes an API key from a file and commits the change. Is the key safe?',
            [('Yes, it is gone from the project', False), ('No: it is still in the repository history and must be revoked', True), ('Yes, if the repository is private', False), ('Only after the next release', False)],
            'Git keeps every earlier version. The only safe response to a leaked secret is to revoke or rotate it, then clean the history if required.'),
          Q('What does `robots.txt` do to an attacker\'s reconnaissance?',
            [('It blocks them', False), ('It lists paths the owner would rather not be found, so it is often the first file they read', True), ('It encrypts the paths', False), ('Nothing: only search engines read it', False)],
            'It is advice for well-behaved crawlers, not access control. Anything sensitive that is listed there should be protected properly, not hidden by a request.'),
          Q('Which habit most reduces what a photograph reveals when you share it?',
            [('Renaming the file', False), ('Stripping metadata (or switching off location tagging) before sharing', True), ('Using a low resolution', False), ('Sending it by email instead of chat', False)],
            'Location, device and time are stored as tags in the file itself. Removing them, or not recording them, works whatever the file is called or how it travels.')),
    PROJECT('hack-osint-pr-footprint', 'Footprint a domain you own', 'intermediate', 75,
            ['whois', 'RDAP', 'certificate transparency', 'search operators', 'secret scanning', 'reporting'],
            P('''Build the one-page "what a stranger knows about me" report for a domain you own (or one whose owner has given you written permission). If you do not own a domain, use a hosted practice range, or the scope of a public bug-bounty programme, and follow its rules.
            Do everything **passively** where you can: no scans and no logins. An ordinary page view, `curl -I` and a fetch of `robots.txt` are requests to the target, so make them only where the scope allows.'''),
            H3('1. Registration and routing'),
            P('''Record the registrar, dates, name servers and the ASN and prefix that hold the site\'s address. Note anything that shows a personal name.'''),
            H3('2. Names'),
            P('''Collect every host name you can from certificate logs and search engines. Put them in `recon/names.txt` with the source of each. Mark the ones you did not expect.'''),
            H3('3. Technology and people'),
            P('''From page headers, page source, job adverts and staff pages, list the software, the cloud provider and the email convention. Say which facts a phishing author would use first.'''),
            H3('4. Leaks'),
            P('''Search a code host for your domain and organisation name, run `gitleaks` on your own repositories, and run `exiftool -r` over the documents on your website. Record everything, even if it turns out to be harmless.'''),
            H3('5. Reduce and re-check'),
            P('''Choose the three cheapest fixes (for example publish `security.txt`, export three PDFs afresh so the old metadata is gone, set up an alert for new certificates), do them, and repeat the relevant search to show the change. Write one paragraph on what you decided *not* to hide, and why.''')),
    H2("See it for real: passive recon on a public domain", "real"),
    P("Everything here asks public databases, not the target. Practise on `example.com`, `iana.org`, or a domain you own."),
    SH("whois example.com | head -30"),
    SH("dig +short example.com MX"),
    SH("curl -s \"https://crt.sh/?q=example.com&output=json\" | python3 -m json.tool | head -30"),
    P("Registration details, mail servers and every certificate ever logged for the name, which often reveals subdomains."),
    H3("Metadata in a file you own"),
    SH("brew install exiftool"),
    SH("exiftool ~/Pictures/some-photo.jpg | head -30"),
    P("Photos can carry the camera, time and GPS position. Check your own before you post them."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [DNS Through an Attacker\'s Eyes](#hack-dns) takes the names you have just collected and asks the name servers about them. A DNS query goes to a resolver, so it is not purely passive. For the foundations of the protocol see [DNS](#dns); for what certificates are
    and who signs them see [Digital Certificates and PKI](#crypto-pki/transparency).'''),]

terms = [
    ('OSINT', 'open-source intelligence: information gathered from public sources'),
    ('passive reconnaissance', 'learning about a target without sending it any traffic'),
    ('WHOIS', 'a plain-text protocol (TCP 43) that returns the registered holder of a domain or address block'),
    ('RDAP', 'the Registration Data Access Protocol: the JSON-over-HTTPS successor to WHOIS'),
    ('ASN', 'autonomous system number: the identifier of a network that announces address blocks on the Internet'),
    ('crt.sh', 'a free search site for Certificate Transparency logs, with a JSON output'),
    ('Google dork', 'a search query using operators such as site:, filetype: and inurl: to find exposed content'),
    ('Shodan / Censys', 'search engines that continuously scan the Internet and record the banners and certificates they find'),
    ('robots.txt', 'a public file in which a site asks crawlers to avoid certain paths: a request, not access control (RFC 9309); also a list of what the owner would rather not be found'),
    ('security.txt', 'a file at /.well-known/security.txt (RFC 9116) that tells researchers how to report a flaw'),
    ('metadata (files)', 'data about a file stored inside it: author, software, time and sometimes location'),
    ('footprint', 'everything an outsider can learn about an organisation from public sources'),
]

CHAPTER = chapter('hack-osint', 'OSINT and Passive Reconnaissance',
                  'Registry and routing data, certificate transparency, search engines and scanners, leaked secrets and metadata, and what a stranger already knows about you',
                  'hack-rules', 100,
                  ['Turn a target into a list of questions and answer them from public sources, and say which later steps still send the target a request',
                   'Read registration, routing and Certificate Transparency data and combine sources that each see part of the picture',
                   'Find and measure leaked secrets with patterns and entropy, and know why history, not the current file, is what matters',
                   'Explain what metadata in photos and documents reveals, and remove it',
                   'Reduce your own footprint and set up alerts so that new exposure is noticed'],
                  blocks, terms, level='intermediate', part='hack', file='43h-02-osint.gm',
                  needs=['hack-rules', 'crypto-pki', 'dns'],
                  summary=[
                      'OSINT is what public sources already say about an organisation. Passive reconnaissance sends the target no packet. Fetching a page, robots.txt or response headers is a request to the target.',
                      'Registration data, certificate logs, search engines and the zone file each see names the others miss, so testers combine them.',
                      'A secret removed in the next commit is still in the history. Patterns catch known formats; entropy catches secrets with no fixed shape, and a finding is verified before it is trusted.',
                      'Metadata in a photo or a document names the device, the author and sometimes the place. exiftool can strip a photo; a PDF keeps the old metadata, so export it afresh.',
                      'Public does not mean harmless. Practise on your own domains and photographs, or inside a written scope, and never keep personal data longer than the report needs it.',
                  ])
