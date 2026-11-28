#!/usr/bin/env python3
"""Add the Ethical Hacking course's lab files and practice-terminal missions to data/book.json.

The files go in ~/lab/sec/ (in the page's practice terminal and, through the Lab Kit, on the reader's Mac). They are plain text
and deliberately not named *.log, so the older chapters' globs (`*.log`, `find -name '*.log'`) are unaffected. Every address, name and
password in them is made up: addresses come from the documentation ranges (RFC 5737), names from the reserved .test domain, and the
hashes are of the weak passwords the course teaches you to break.

Running it twice changes nothing.

usage: python3 tools/add_hack_lab.py            (writes data/book.json)
       python3 tools/add_hack_lab.py --check    (exit 1 if anything would change)
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data/book.json')


def hhmmss(s):
    return '%02d:%02d:%02d' % (s // 3600, s % 3600 // 60, s % 60)


def sec(h, m, s):
    return h * 3600 + m * 60 + s


# ---------------------------------------------------------------------------------------------------------------- auth.txt
def auth_txt():
    ev = []  # (seconds, order, text)

    def add(t, proc, msg):
        ev.append((t, len(ev), 'Oct  7 %s web01 %s: %s' % (hhmmss(t), proc, msg)))

    # a normal morning: alice logs in with her key from her laptop
    add(sec(8, 55, 12), 'sshd[1180]', 'Accepted publickey for alice from 192.168.1.23 port 50412 ssh2: ED25519 SHA256:4mVq1k0vP8nB2yTe6xWk1sVv5LmP2cUa9HfRoG4iEtU')
    add(sec(8, 55, 12), 'sshd[1180]', 'pam_unix(sshd:session): session opened for user alice(uid=1001) by (uid=0)')
    add(sec(9, 10, 41), 'sshd[1180]', 'pam_unix(sshd:session): session closed for user alice')
    # one address hammers root: four connections of six tries each (MaxAuthTries 6)
    for c in range(4):
        port, pid, t0 = 51122 + 8 * c, 2211 + c, sec(9, 14, 8) + 25 * c
        for k in range(6):
            add(t0 + 3 * k, 'sshd[%d]' % pid, 'Failed password for root from 203.0.113.50 port %d ssh2' % port)
        add(t0 + 18, 'sshd[%d]' % pid, 'error: maximum authentication attempts exceeded for root from 203.0.113.50 port %d ssh2 [preauth]' % port)
        add(t0 + 18, 'sshd[%d]' % pid, 'Disconnecting authenticating user root 203.0.113.50 port %d: Too many authentication failures [preauth]' % port)
    # another address walks a list of common account names, one try each
    names = ['admin', 'test', 'ubuntu', 'oracle', 'postgres', 'ftpuser', 'git', 'guest', 'user', 'support', 'deploy', 'jenkins', 'tomcat', 'nagios']
    for i, n in enumerate(names):
        port, pid, t = 33410 + 6 * i, 2301 + i, sec(9, 16, 30) + 7 * i
        add(t, 'sshd[%d]' % pid, 'Invalid user %s from 198.51.100.77 port %d' % (n, port))
        add(t + 1, 'sshd[%d]' % pid, 'Failed password for invalid user %s from 198.51.100.77 port %d ssh2' % (n, port))
        add(t + 2, 'sshd[%d]' % pid, 'Connection closed by invalid user %s 198.51.100.77 port %d [preauth]' % (n, port))
    # the first address comes back, tries the default account of a Raspberry Pi, and gets in
    for k, t in enumerate([sec(9, 20, 48), sec(9, 20, 52), sec(9, 20, 57)]):
        add(t, 'sshd[2377]', 'Failed password for pi from 203.0.113.50 port 40022 ssh2')
    add(sec(9, 21, 3), 'sshd[2377]', 'Accepted password for pi from 203.0.113.50 port 40022 ssh2')
    add(sec(9, 21, 3), 'sshd[2377]', 'pam_unix(sshd:session): session opened for user pi(uid=1000) by (uid=0)')
    add(sec(9, 21, 30), 'sudo', '      pi : TTY=pts/0 ; PWD=/home/pi ; USER=root ; COMMAND=/usr/bin/cat /etc/shadow')
    add(sec(9, 22, 50), 'sudo', '      pi : TTY=pts/0 ; PWD=/home/pi ; USER=root ; COMMAND=/usr/sbin/useradd -m -s /bin/bash support')
    add(sec(9, 23, 11), 'useradd[2390]', 'new user: name=support, UID=1002, GID=1002, home=/home/support, shell=/bin/bash')
    add(sec(9, 23, 40), 'sshd[2412]', 'Accepted publickey for support from 203.0.113.50 port 40311 ssh2: RSA SHA256:Zq8nB3yTe6xWk1sVv5LmP2cUa9HfRoG4iEtXq7JdKhA')
    add(sec(9, 30, 2), 'sshd[2455]', 'Accepted publickey for alice from 192.168.1.23 port 50877 ssh2: ED25519 SHA256:4mVq1k0vP8nB2yTe6xWk1sVv5LmP2cUa9HfRoG4iEtU')
    ev.sort()
    return '\n'.join(e[2] for e in ev) + '\n'


# ---------------------------------------------------------------------------------------------------------------- zone.txt
ZONE = '''; <<>> DiG 9.18.28 <<>> axfr lab.test @ns1.lab.test
; (1 server found)
;; global options: +cmd
lab.test.                    3600 IN SOA   ns1.lab.test. hostmaster.lab.test. 2026100701 7200 900 1209600 3600
lab.test.                    3600 IN NS    ns1.lab.test.
lab.test.                    3600 IN MX    10 mail.lab.test.
lab.test.                    3600 IN TXT   "v=spf1 mx include:_spf.mailer.test ~all"
_dmarc.lab.test.             3600 IN TXT   "v=DMARC1; p=none; rua=mailto:dmarc@lab.test"
default._domainkey.lab.test. 3600 IN TXT   "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA..."
www.lab.test.                300  IN A     192.0.2.10
mail.lab.test.               300  IN A     192.0.2.20
ns1.lab.test.                300  IN A     192.0.2.2
vpn.lab.test.                300  IN A     192.0.2.30
dev.lab.test.                300  IN A     192.0.2.41
staging.lab.test.            300  IN A     192.0.2.42
jenkins.lab.test.            300  IN A     192.0.2.43
backup.lab.test.             300  IN A     192.0.2.44
db1.lab.test.                300  IN A     10.0.0.5
fileserver.lab.test.         300  IN A     10.0.0.8
old-shop.lab.test.           300  IN CNAME shops.saasco.test.
portal.lab.test.             300  IN CNAME lab-portal.cloudapp.test.
_sip._tcp.lab.test.          300  IN SRV   10 60 5060 pbx.lab.test.
pbx.lab.test.                300  IN A     192.0.2.50
lab.test.                    3600 IN SOA   ns1.lab.test. hostmaster.lab.test. 2026100701 7200 900 1209600 3600
;; Query time: 31 msec
;; SERVER: 192.0.2.2#53(ns1.lab.test) (TCP)
;; XFR size: 22 records
'''


# ---------------------------------------------------------------------------------------------------------------- hashes.txt
HASH_USERS = [
    ('alice', 'md5', 'summer2024'), ('bob', 'md5', 'letmein'), ('carol', 'md5', 'Password1'),
    ('dave', 'sha1', 'qwerty123'), ('erin', 'sha1', 'P@ssw0rd'),
    ('frank', 'sha256', 'dragon'), ('grace', 'sha256', 'Spring2026!'), ('heidi', 'sha256', 'x7!Qm2#vLp9$Zt4'),
]


def hashes_txt():
    return ''.join('%s:%s\n' % (u, hashlib.new(a, p.encode()).hexdigest()) for u, a, p in HASH_USERS)


# ---------------------------------------------------------------------------------------------------------------- suid
SUID_BASE = ['/usr/bin/chfn', '/usr/bin/chsh', '/usr/bin/gpasswd', '/usr/bin/mount', '/usr/bin/newgrp', '/usr/bin/passwd', '/usr/bin/su',
             '/usr/bin/sudo', '/usr/bin/umount', '/usr/lib/dbus-1.0/dbus-daemon-launch-helper', '/usr/lib/openssh/ssh-keysign']
SUID_NOW = sorted(SUID_BASE + ['/usr/bin/find', '/usr/local/bin/backup-tool'])


# ---------------------------------------------------------------------------------------------------------------- dns.txt
def dns_txt():
    rows = []
    normal = [('192.168.1.23', 'A', 'www.example.com'), ('192.168.1.23', 'AAAA', 'www.example.com'), ('192.168.1.23', 'A', 'github.com'),
              ('192.168.1.23', 'A', 'api.github.com'), ('192.168.1.60', 'A', 'pool.ntp.org'), ('192.168.1.23', 'A', 'www.apple.com'),
              ('192.168.1.50', 'A', 'security.debian.org'), ('192.168.1.23', 'HTTPS', 'www.cloudflare.com'), ('192.168.1.60', 'A', 'update.example.com'),
              ('192.168.1.23', 'A', 'e2c4a0d4-1b3f-4a9e-9d33-7f2c6b9a1e55.telemetry.vendor.test')]
    t = sec(9, 14, 1)
    for i in range(30):
        c, q, n = normal[i % len(normal)]
        rows.append((t, '%s %s %s %s' % (hhmmss(t), c, q, n)))
        t += 4 + (i * 7) % 5
    # the Pi starts talking to a name server it should have no reason to use, in long machine-made labels
    alphabet = 'abcdefghijklmnopqrstuvwxyz234567'
    t = sec(9, 15, 10)
    for i in range(14):
        h = hashlib.sha256(('chunk%d' % i).encode()).digest() + hashlib.sha256(('tail%d' % i).encode()).digest()
        label = ''.join(alphabet[b % 32] for b in h)[:52]
        label2 = ''.join(alphabet[b % 32] for b in hashlib.sha256(('more%d' % i).encode()).digest())[:6 + i]
        rows.append((t, '%s 192.168.1.50 TXT %s.%s.t.lab-c2.test' % (hhmmss(t), label, label2)))
        t += 2
    rows.sort()
    return ''.join(r[1] + '\n' for r in rows)


# ---------------------------------------------------------------------------------------------------------------- arp.txt
ARP = '''router.lan (192.168.1.1) at dc:a6:32:7e:41:b8 on en0 ifscope [ethernet]
pi.lan (192.168.1.50) at dc:a6:32:7e:41:b8 on en0 ifscope [ethernet]
nas.lan (192.168.1.60) at 0:11:32:aa:3:5d on en0 ifscope [ethernet]
printer.lan (192.168.1.70) at 3c:2a:f4:9:d8:62 on en0 ifscope [ethernet]
homeassistant.lan (192.168.1.90) at b8:27:eb:44:19:e0 on en0 ifscope [ethernet]
? (192.168.1.255) at ff:ff:ff:ff:ff:ff on en0 ifscope [ethernet]
'''

README = '''Security lab (Ethical Hacking course)
=====================================
Everything here is made up. Addresses come from the documentation ranges (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24),
names from the reserved .test domain, and the passwords are the weak ones the course teaches you to break.

auth.txt            sshd and sudo messages from a Debian web server, one morning (a brute force, a spray, a break-in)
zone.txt            a full DNS zone transfer (dig axfr) of lab.test
hashes.txt          user:hash for eight lab accounts (MD5, SHA-1 and SHA-256, unsalted)
suid-baseline.txt   the set-user-ID programs on the server when it was built
suid.txt            the same list today
dns.txt             a simplified resolver query log: time, client, type, name
arp.txt             the Mac's ARP table (arp -a) during a bad afternoon
'''

FILES = {
    'sec/README.txt': README,
    'sec/auth.txt': auth_txt(),
    'sec/zone.txt': ZONE,
    'sec/hashes.txt': hashes_txt(),
    'sec/suid-baseline.txt': '\n'.join(SUID_BASE) + '\n',
    'sec/suid.txt': '\n'.join(SUID_NOW) + '\n',
    'sec/dns.txt': dns_txt(),
    'sec/arp.txt': ARP,
}

# ---------------------------------------------------------------------------------------------------------------- missions
MISSIONS = [
    dict(id='hack-ssh-top-source', ch='hack-ssh', title='Who is hammering the server?',
         goal='In `sec/auth.txt`, count the failed password attempts for each source address and show the busiest address first (count, then address).',
         hint='The address is the fourth field from the end of a `Failed password` line. `uniq -c` counts runs of identical lines, so sort first.',
         solution="grep 'Failed password' sec/auth.txt | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn"),
    dict(id='hack-ssh-who-got-in', ch='hack-ssh', title='Did anyone get in?',
         goal='Print the `Accepted` lines in `sec/auth.txt` that came from outside the home network (not `192.168.1.`).',
         hint='`grep Accepted` first, then `grep -v` to drop the home addresses.',
         solution="grep Accepted sec/auth.txt | grep -v 192.168.1."),
    dict(id='hack-ssh-spray', ch='hack-ssh', title='Brute force or spray?',
         goal='How many different account names did `198.51.100.77` try? Print just the number.',
         hint='Those lines say `Invalid user NAME from ADDRESS`. Select them, take the name, remove duplicates and count.',
         solution="grep 'Invalid user' sec/auth.txt | grep 198.51.100.77 | awk '{print $8}' | sort -u | wc -l | tr -d ' '"),
    dict(id='hack-dns-private', ch='hack-dns', title='Inside addresses in public DNS',
         goal='List the records in `sec/zone.txt` that point at a private `10.` address.',
         hint='The address is the last field. A plain `grep` for ` 10.` finds it.',
         solution="grep ' 10\\.' sec/zone.txt"),
    dict(id='hack-dns-cname', ch='hack-dns', title='Candidates for takeover',
         goal='Print the name and target of every `CNAME` record in `sec/zone.txt`. Each target is a service someone else runs: is the account still there?',
         hint='Select the `CNAME` lines, then print the first and fourth fields.',
         solution="grep CNAME sec/zone.txt | awk '{print $1, $5}'"),
    dict(id='hack-dns-tunnel', ch='hack-dns', title='The longest question',
         goal='In `sec/dns.txt`, print the length of the name in each query, longest first, with the name, and show only the top three.',
         hint='The name is the fourth field. `length($4)` is its length; sort numerically and reverse.',
         solution="awk '{print length($4), $4}' sec/dns.txt | sort -rn | head -3"),
    dict(id='hack-pass-lengths', ch='hack-pass', title='What kind of hash is it?',
         goal='In `sec/hashes.txt`, count how many hashes have each length (print the count and the length).',
         hint='The hash is the second field when the separator is `:`. A hex digest of 32 characters is MD5, 40 is SHA-1 and 64 is SHA-256.',
         solution="awk -F: '{print length($2)}' sec/hashes.txt | sort | uniq -c"),
    dict(id='hack-spoof-arp', ch='hack-spoof', title='Two addresses, one MAC',
         goal='Print the hardware address that appears more than once in `sec/arp.txt`.',
         hint='The MAC is the fourth field. `uniq -d` prints only lines that occur more than once in sorted input.',
         solution="awk '{print $4}' sec/arp.txt | sort | uniq -d"),
    dict(id='hack-priv-suid', ch='hack-priv', title='What is new with the set-user-ID bit?',
         goal='Print the programs listed in `sec/suid.txt` that are not in `sec/suid-baseline.txt`.',
         hint='`comm -13` prints lines only in the second of two sorted files.',
         solution="comm -13 sec/suid-baseline.txt sec/suid.txt"),
    dict(id='hack-web-scanners', ch='hack-web', title='Who is looking for secrets?',
         goal='In `access.log`, count requests per address for the paths `/.env`, `/admin` and `/wp-login.php`, busiest first.',
         hint='Use `grep -E` with the three paths separated by `|`, then count the first field.',
         solution="grep -E ' /(\\.env|admin|wp-login\\.php)' access.log | awk '{print $1}' | sort | uniq -c | sort -rn"),
]


def main():
    check = '--check' in sys.argv
    book = json.load(open(PATH, encoding='utf-8'))
    files = book['fixtures']['files']
    changed = []
    for k, v in FILES.items():
        if files.get(k) != v:
            files[k] = v
            changed.append(k)
    ids = {m['id']: i for i, m in enumerate(book['missions'])}
    for m in MISSIONS:
        if m['id'] in ids:
            if book['missions'][ids[m['id']]] != m:
                book['missions'][ids[m['id']]] = m
                changed.append(m['id'])
        else:
            book['missions'].append(m)
            changed.append(m['id'])
    for c in changed:
        print('+', c)
    print('%d change(s)' % len(changed) if changed else 'nothing to do')
    if check:
        sys.exit(1 if changed else 0)
    if changed:
        json.dump(book, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
