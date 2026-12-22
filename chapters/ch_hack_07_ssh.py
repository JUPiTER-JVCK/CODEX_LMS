from lib import *

# Ethical Hacking, chapter 7 of 12. Uses ~/lab/sec/auth.txt missions: hack-ssh-top-source, hack-ssh-who-got-in, hack-ssh-spray.

blocks = [
    P('''[Remote Access with SSH](#ssh) showed how to set up and use SSH. This chapter looks at the same protocol from across the table: what an attacker sees when they reach an SSH service, which of its design decisions get abused, how an SSH connection becomes a path
    further into a network, and what each of those leaves in a log. SSH is the right protocol to study closely, because it is both the most common way to administer a server and the most common thing a scanner finds already open.'''),
    WIDGET('hkhero', ch='ssh'),
    CALLOUT('deep', 'Protocol lens: trust, placed twice',
            'Every SSH connection asks two separate trust questions, and they are easy to confuse. "Is this really the server I think it is?" is answered by the **host key**. "Is this really the user it claims to be?" is answered by **authentication** (a password, a key, or both). '
            'Almost every weakness in this chapter is one of those two questions being skipped, cached carelessly, or answered by a check that trusts the network more than it should.'),

    H2('What a scan of port 22 already tells you', 'recon'),
    P('''[Active Reconnaissance](#hack-enum) covered reading the version banner and treating it as a hypothesis, not a fact. SSH offers one further question before any authentication happens: which **algorithms** does the server offer for key exchange,
    host key type, ciphers and MAC? Servers that still offer old ones (`diffie-hellman-group1-sha1`, `arcfour`, 1024-bit Diffie-Hellman groups) are usually also behind on patches generally, so the algorithm list is a quick, non-intrusive signal.'''),
    TERM('''
        $ ssh -Q kex | tail -6
        mlkem768nistp256-sha256
        curve25519-sha256
        curve25519-sha256@libssh.org
        sntrup761x25519-sha512
        sntrup761x25519-sha512@openssh.com
        mlkem768x25519-sha256
        $ nmap --script ssh2-enum-algos -p 22 192.168.1.50
        PORT   STATE SERVICE
        22/tcp open  ssh
        | ssh2-enum-algos:
        |   kex_algorithms: (10)
        |       mlkem768x25519-sha256
        |       sntrup761x25519-sha512
        |       sntrup761x25519-sha512@openssh.com
        |       curve25519-sha256
        |       curve25519-sha256@libssh.org
        |       ecdh-sha2-nistp256
        |       ecdh-sha2-nistp384
        |       ecdh-sha2-nistp521
        |       ext-info-s
        |       kex-strict-s-v00@openssh.com
        |   server_host_key_algorithms: (5)
        |       ssh-ed25519
        |       ...
        |   encryption_algorithms: (6)
        |       chacha20-poly1305@openssh.com
        |       aes128-gcm@openssh.com
        |       ...
        |_  compression_algorithms: (2)
        '''),
    P('''`ssh -Q kex` (and `-Q cipher`, `-Q key`) lists what your *own* client supports; the nmap script asks a server what it offers. Comparing the two on machines you administer is how you notice that an old appliance still accepts something the current OpenSSH defaults
    dropped years ago. This server is current (OpenSSH 10.6; `...` marks lines left out). Its first choice mixes an elliptic curve with a post-quantum method, so a recorded session stays closed even to a later quantum computer. `kex-strict-s-v00` is not an algorithm at all. It is a signal that the server closes the **Terrapin** hole of 2023, in which somebody on the path could cut messages out of the beginning of a connection unnoticed. A server without that line has not been updated since.'''),

    H2('The host key: proving the server is who it says', 'hostkey'),
    P('''The first time you connect to a new host, SSH shows you a fingerprint and asks you to accept it: this is **trust on first use (TOFU)**. There is no authority vouching for the key, the way a certificate authority vouches for a TLS certificate; you are trusting that nobody intercepted
    that very first connection. Every connection after that is checked silently against `~/.ssh/known_hosts`, and a **changed** key makes the client refuse loudly:'''),
    TERM('''
        $ ssh pi@192.168.1.50
        @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
        @    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @
        @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
        IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
        Someone could be eavesdropping on you right now (man-in-the-middle attack)!
        Offending ECDSA key in /Users/you/.ssh/known_hosts:14
        Host key verification failed.
        '''),
    P('''That warning has an honest explanation most of the time: the server was reinstalled, or its key was rotated on purpose. It also has a dishonest one: something between you and the server is now answering in the server\'s place (see [Spoofing and Man-in-the-Middle](#hack-spoof)
    for how an attacker gets onto that path). The only way to tell them apart is to **verify the new fingerprint out of band**, by phone, by a signed note, or against a value you saved when you built the server, never by just answering "yes" because the prompt is in your way.
    `StrictHostKeyChecking=no` and `ssh -o UserKnownHostsFile=/dev/null`, both common in scripts and CI, turn this whole check off; use them only against disposable hosts whose identity does not matter.'''),
    WIDGET('hktofu'),
    RUN('''
        import hashlib, base64

        def fingerprint(public_key_b64: str) -> str:
            raw = base64.b64decode(public_key_b64)
            digest = hashlib.sha256(raw).digest()
            return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")

        BASELINE = "AAAAC3NzaC1lZDI1NTE5AAAAIJYKvW4WR3VtB2hJ5d1t3Qb5m2kY1pZ3tQ7fJ9m0dX7z"
        seen_today = {
            "pi.lan":  "AAAAC3NzaC1lZDI1NTE5AAAAIJYKvW4WR3VtB2hJ5d1t3Qb5m2kY1pZ3tQ7fJ9m0dX7z",   # unchanged
            "nas.lan": "AAAAC3NzaC1lZDI1NTE5AAAAIO3bY1pcLhzT6H4QdK0vWskR9mE2jJr8tS5oP0nC1wXy",   # different key
        }
        for host, key in seen_today.items():
            print(host, "OK" if key == BASELINE else "HOST KEY CHANGED -- verify before connecting")
        '''),

    H2('Authentication: what gets tried, and what the log sees', 'auth'),
    P('''SSH supports several ways to authenticate, offered in order and tried until one works or the list runs out: public key, then (if enabled) keyboard-interactive and password. A server that still accepts a password at all is a server that can be **guessed against**, and
    because the only cost to a remote attacker is time, Internet-wide background noise against port 22 is constant. `sshd` logs every attempt, successful or not, which is why this is one of the best-understood signals in all of defensive logging.'''),
    P('''Two attack shapes look different in a log, and the difference matters for the response. **Brute force** is one account, many passwords, usually from one source: `MaxAuthTries` (default 6) caps attempts per connection, so the source reconnects repeatedly.
    **Password spraying** is many accounts, one or a few passwords each, often from one source and sometimes from many: it is built to stay under per-account lockout thresholds. The practice terminal\'s `sec/auth.txt` (introduced in [Rules, Law and Your Lab](#hack-rules)) has an example of each,
    from the same two source addresses you have already met.'''),
    WIDGET('hkspray'),
    WIDGET('sim', cwd='~/lab', chapter='hack-ssh'),
    WIDGET('hkauthlog'),
    P('''Work out the classification in code, the way a detection rule would:'''),
    EX('hack-ssh-ex-classify', 'Brute force, spray, or neither?', 'py',
       '''`EVENTS` holds `(source, account, outcome)` triples for one window. Write `classify(events)` returning, per source, one of `"brute-force"` (every attempt is against the **same** account, and there are **5 or more** attempts), `"spray"` (**4 or more distinct accounts**, at most 2 attempts each on average)
       or `"low-volume"` (anything else). Print `SOURCE RESULT`, sorted by source.''',
       '''
       EVENTS = [
           ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"),
           ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"),
           ("198.51.100.77", "admin", "fail"), ("198.51.100.77", "test", "fail"), ("198.51.100.77", "ubuntu", "fail"),
           ("198.51.100.77", "oracle", "fail"), ("198.51.100.77", "postgres", "fail"), ("198.51.100.77", "ftpuser", "fail"),
           ("192.168.1.23", "alice", "ok"),
       ]

       def classify(events):
           by_source = {}
           for src, acct, outcome in events:
               by_source.setdefault(src, []).append(acct)
           result = {}
           for src, accounts in by_source.items():
               distinct = set(accounts)
               if len(distinct) == 1 and len(accounts) >= 5:
                   result[src] = "brute-force"
               elif len(distinct) >= 4 and len(accounts) / len(distinct) <= 2:
                   result[src] = "spray"
               else:
                   result[src] = "low-volume"
           return result

       for src, verdict in sorted(classify(EVENTS).items()):
           print(src, verdict)
       ''',
       hints=['Group attempts by source first, then look at how many distinct accounts appear in that group.', 'A single successful login is one attempt against one account: it is "low-volume" by these rules, which is correct, since the account that logged in is the one to investigate by other means, not by shape.'],
       why='''The shapes are a first triage, not a verdict: a real distributed spray uses many sources, one or two attempts each, which this single-window view would call "low-volume" at every source and only a count across sources would reveal. That is why the exercise after this one asks a different question of the same data.''',
       starter='''
       EVENTS = [
           ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"),
           ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"), ("203.0.113.50", "root", "fail"),
           ("198.51.100.77", "admin", "fail"), ("198.51.100.77", "test", "fail"), ("198.51.100.77", "ubuntu", "fail"),
           ("198.51.100.77", "oracle", "fail"), ("198.51.100.77", "postgres", "fail"), ("198.51.100.77", "ftpuser", "fail"),
           ("192.168.1.23", "alice", "ok"),
       ]

       def classify(events):
           return {}

       for src, verdict in sorted(classify(EVENTS).items()):
           print(src, verdict)
       ''',
       check='''
       r = classify(EVENTS)
       assert r["203.0.113.50"] == "brute-force", r
       assert r["198.51.100.77"] == "spray", r
       assert r["192.168.1.23"] == "low-volume", r
       assert out.strip().split("\\n") == ["192.168.1.23 low-volume", "198.51.100.77 spray", "203.0.113.50 brute-force"], repr(out)
       '''),
    CALLOUT('why', 'Why the account that got in matters more than the shape',
            'In `sec/auth.txt`, `203.0.113.50` fails against `root` four separate times, then returns and succeeds against **`pi`**, the well-known default account of a Raspberry Pi, after only three tries. The shape (one source, one new account, few tries) looks nothing like the brute force '
            'that came before it, and a detector keyed only on volume would miss it. The one signal that never fails is simpler: **any** successful login that follows **any** failures from the same source, on an account that was never the one being hammered, deserves a look, because it usually '
            'means a guessable account was finally tried and worked.'),

    H2('Keys: the stronger method, with its own ways to fail', 'keys'),
    P('''A key pair replaces "something you know" with "something you hold", and it removes the server\'s ability to be guessed against online, since there is no password to try. It does not remove every risk.'''),
    TABLE(['Weakness', 'What goes wrong', 'Defence'], [
        ['No passphrase', 'a stolen private key file is usable immediately', 'always set a passphrase, or use `ssh-agent` with a timeout'],
        ['Weak or old key type', 'short RSA (1024-bit) and DSA keys are within reach of modern computation', 'generate Ed25519 (`ssh-keygen -t ed25519`) or RSA 4096'],
        ['One key, many hosts', 'a single compromised key gives access everywhere it is trusted', 'a separate key per environment, or SSH certificates (below)'],
        ['Leaked private key', 'committed to a repository, left in a backup, copied to a laptop that is later stolen', 'the scanning habits in [OSINT](#hack-osint); revoke and rotate the moment one leaks'],
        ['Unlimited agent forwarding', 'see the next section', 'forward only to hosts you trust, or use `ProxyJump` instead'],
    ], 'Where key-based authentication still goes wrong'),
    P('''**Agent forwarding** (`ssh -A`) lets a second hop use the keys loaded in *your* local `ssh-agent`, without ever copying the private key to the first hop. That is the feature\'s whole point: you can jump from your laptop through a bastion to an internal server using one key that
    never leaves your laptop. The risk is who else can ask your agent. Anyone with root, or your own user\'s privileges, on the **first hop** can use your forwarded agent for the few seconds your session is open, to authenticate as you to anything your key opens, including hosts you never
    intended to reach from there. `ssh-add -l` shows what is currently loaded and forwardable; a server administrator can see that an incoming connection is carrying a forwarded agent in `SSH_AUTH_SOCK`.'''),
    CMD('ssh-add', 'net-remote', 'mac', 'List, add or remove the keys held by your running SSH agent.',
        'ssh-add -l        ssh-add -D        ssh-add ~/.ssh/id_ed25519',
        ['`ssh-agent` holds decrypted private keys in memory so you only type a passphrase once per session; `ssh-add` manages what it holds. `-l` lists the loaded keys by fingerprint (never the key itself); `-D` removes them all, which is the right thing to do before you '
         'forward your agent to a host you are not sure about.',
         'A key added with `ssh-add -c` asks for confirmation (a GUI prompt) every time it is used, including when a remote host asks through a forwarded agent; that turns an invisible use of your key into one you see.'],
        flags=[('-l', 'list fingerprints of loaded keys'), ('-L', 'list full public keys'), ('-D', 'remove every key'), ('-t 3600', 'forget a key after this many seconds'), ('-c', 'confirm every use interactively')],
        examples=[('ex', 'What is my agent currently holding?', 'ssh-add -l', '256 SHA256:4mVq1k0vP8nB2yTe6xWk1sVv5LmP2cUa9HfRoG4iEtU alice@mac (ED25519)'),
                  ('ex', 'Load a key for one hour only, with confirmation on every use', 'ssh-add -t 3600 -c ~/.ssh/id_ed25519')],
        gotchas=['`ssh -A` to a host you do not administer, or one shared with people you do not fully trust, is the one habit in this chapter worth breaking first.'],
        see=['ssh', 'ssh-keygen'], tags=['keys', 'auth']),
    P('''**SSH certificates** solve the "one key, many hosts, no expiry" problem directly: a certificate authority (itself just an SSH key pair, kept offline or in a vault) signs a short-lived certificate for a user or a host. Hosts trust the authority\'s public key once
    (`TrustedUserCAKeys` in `sshd_config`), and every certificate it signs is accepted without ever touching `authorized_keys` again. Because certificates expire in hours, a leaked one stops mattering on its own; because they are logged at issue time, "who had access when" becomes a
    database query instead of an audit of scattered key files. This is how large engineering organisations avoid the slow spread of `authorized_keys` entries that nobody remembers granting.'''),

    H2('Pivoting: SSH as a tunnel', 'pivot'),
    P('''An SSH connection carries more than a shell. **Port forwarding** turns it into a tunnel for other TCP traffic, and the direction of each kind decides what becomes reachable from where. This is a legitimate, everyday administration technique (reaching a database that only
    listens on a server\'s loopback, demoing a local web server to a colleague) and it is also exactly how an intruder, once established on one machine, reaches machines that were never exposed to begin with. The mechanism does not know the difference; only the authorisation does.'''),
    TABLE(['Flag', 'Name', 'You run it on', 'What becomes reachable'], [
        ['`-L LPORT:HOST:HPORT`', 'local forward', 'your machine, connecting out to the SSH server', 'connections to `localhost:LPORT` on your machine arrive at `HOST:HPORT` as seen *from the server*'],
        ['`-R RPORT:HOST:HPORT`', 'remote forward', 'your machine, connecting out to the SSH server', 'connections to `*:RPORT` on **the server** arrive at `HOST:HPORT` as seen *from your machine*'],
        ['`-D LPORT`', 'dynamic forward (SOCKS proxy)', 'your machine', 'anything configured to use `localhost:LPORT` as a SOCKS proxy reaches the network as the server sees it'],
        ['`-J bastion`', 'jump host', 'your machine', 'one `ssh` command hops through `bastion` to the real target, without a separate login step'],
    ], 'The four forwarding flags'),
    ASCII('''
        local forward: ssh -L 9000:db.internal:5432 bastion

           you                      bastion                   db.internal
        ┌────────┐             ┌────────┐             ┌────────┐
        │ :9000  ├─────────────┤  sshd  ├─────────────┤ :5432  │
        └────────┘             └────────┘             └────────┘
        psql -h 127.0.0.1 -p 9000      bastion forwards to db.internal:5432

        remote forward: ssh -R 8080:127.0.0.1:3000 bastion

           you                      bastion
        ┌────────┐             ┌────────┐
        │ :3000  │◄────────────┤ :8080  │
        └────────┘             └────────┘
        a local dev server     anyone who reaches bastion:8080 now reaches your :3000
        '''),
    P('''Read the local-forward picture against the remote-forward one: the first makes something *beyond* the server reachable from you; the second makes something *on you* reachable from anyone who can reach the server. A remote forward is the shape of a classic "phone home" tunnel:
    a foothold on one machine opens a port on a second machine that leads straight back to the attacker\'s own box, through a connection the attacker made outbound (so it crosses NAT and most firewalls without any inbound rule at all).'''),
    WIDGET('hkpivot'),
    EX('hack-ssh-ex-forward', 'Which forward reaches what?', 'py',
       '''Write `reachable(forwards)`, where each forward is a dict with `kind` (`"L"` or `"R"`), `listen_port`, `dest_host` and `dest_port`. For an `"L"` forward, return a pair meaning *"a connection to `localhost:listen_port` on the client reaches `dest_host:dest_port` as the server sees it"*,
       as the string `f"client:{listen_port} -> (via server) -> {dest_host}:{dest_port}"`. For an `"R"` forward, reverse the direction: `f"server:{listen_port} -> (via client) -> {dest_host}:{dest_port}"`. Print one line per forward, in the order given.''',
       '''
       FORWARDS = [
           {"kind": "L", "listen_port": 9000, "dest_host": "db.internal", "dest_port": 5432},
           {"kind": "R", "listen_port": 8080, "dest_host": "127.0.0.1", "dest_port": 3000},
       ]

       def reachable(forwards):
           lines = []
           for f in forwards:
               if f["kind"] == "L":
                   lines.append(f'client:{f["listen_port"]} -> (via server) -> {f["dest_host"]}:{f["dest_port"]}')
               elif f["kind"] == "R":
                   lines.append(f'server:{f["listen_port"]} -> (via client) -> {f["dest_host"]}:{f["dest_port"]}')
           return lines

       for line in reachable(FORWARDS):
           print(line)
       ''',
       hints=['The two kinds only differ in which side is named first and which side is reached through the other.', 'Build the string with an f-string; the dictionary keys tell you what goes where.'],
       why='''Confusing `-L` and `-R` is the single most common SSH tunnelling mistake, and it usually only becomes visible when the forward does not do what was expected. Writing the sentence out in code, once, is a cheap way to make the direction automatic.''',
       starter='''
       FORWARDS = [
           {"kind": "L", "listen_port": 9000, "dest_host": "db.internal", "dest_port": 5432},
           {"kind": "R", "listen_port": 8080, "dest_host": "127.0.0.1", "dest_port": 3000},
       ]

       def reachable(forwards):
           return []

       for line in reachable(FORWARDS):
           print(line)
       ''',
       check='''
       assert reachable(FORWARDS) == ["client:9000 -> (via server) -> db.internal:5432", "server:8080 -> (via client) -> 127.0.0.1:3000"], reachable(FORWARDS)
       assert out.strip().split("\\n") == ["client:9000 -> (via server) -> db.internal:5432", "server:8080 -> (via client) -> 127.0.0.1:3000"], repr(out)
       '''),
    P('''**Defending against unwanted tunnels** does not mean disabling forwarding everywhere; it means deciding, per host, who should be able to open one. `sshd_config` has three settings for exactly this: `AllowTcpForwarding no` on hosts that have no business relaying traffic,
    `GatewayPorts no` (the default) so a remote forward binds to the server\'s loopback only, not every interface, and `PermitOpen` to name the only destinations a forward may reach. None of this is visible from the outside, which is why a forward that should not exist is a configuration
    review finding, not a scan result.'''),

    H2('Hardening and watching: the defender\'s half', 'defend'),
    P('''Most of this chapter\'s weaknesses have a one-line fix in `/etc/ssh/sshd_config`, and the Linux server section of [Defending Your Mac and Servers](#defend/linux) covers several of these from the defender\'s side too. Collected here as a checklist:'''),
    TABLE(['Setting', 'Effect'], [
        ['`PasswordAuthentication no`', 'removes the online-guessing surface entirely; key or certificate only'],
        ['`PermitRootLogin no`', 'forces a named account plus `sudo`, so every privileged action is attributable'],
        ['`MaxAuthTries 3`, `LoginGraceTime 20`', 'shortens how long a connection can be probed before it is dropped'],
        ['`AllowUsers` / `AllowGroups`', 'only listed accounts may use SSH at all, even with a correct key'],
        ['`AllowTcpForwarding no`, `GatewayPorts no`', 'no tunnelling through hosts that do not need it'],
        ['A bastion or jump host, reached only from a VPN or office IP range', 'the service most of the Internet can reach is reduced to one hardened, watched machine'],
        ['`fail2ban` / `sshguard`', 'temporary bans after repeated failures, which shortens a brute force\'s useful window'],
        ['Key rotation and short-lived certificates', 'bounds how long a leaked credential matters'],
    ], 'An sshd_config checklist'),
    P('''And the log line that is worth an alert on its own, from the earlier callout: a successful login immediately following failed attempts against **other** accounts from the **same** source. Here it is as a rule a monitoring system could run continuously:'''),
    RUN('''
        def suspicious_success(events, window_seconds=120):
            """events: list of (time_seconds, source, account, outcome), time-ordered."""
            recent_fails = {}            # source -> list of (time, account) that failed
            findings = []
            for t, src, acct, outcome in events:
                recent_fails.setdefault(src, [])
                recent_fails[src] = [(ft, fa) for ft, fa in recent_fails[src] if t - ft <= window_seconds]
                if outcome == "ok":
                    other_account_fails = [fa for _, fa in recent_fails[src] if fa != acct]
                    if other_account_fails:
                        findings.append((src, acct, len(other_account_fails)))
                else:
                    recent_fails[src].append((t, acct))
            return findings

        EVENTS = [
            (0, "203.0.113.50", "root", "fail"), (5, "203.0.113.50", "root", "fail"), (10, "203.0.113.50", "root", "fail"),
            (620, "203.0.113.50", "pi", "fail"), (624, "203.0.113.50", "pi", "fail"), (629, "203.0.113.50", "pi", "fail"),
            (633, "203.0.113.50", "pi", "ok"),
            (900, "192.168.1.23", "alice", "ok"),
        ]
        for src, acct, n in suspicious_success(EVENTS, window_seconds=700):
            print(f"{src}: logged in as {acct} after failing {n} other account(s) nearby")
        '''),
    EX('hack-ssh-ex-config', 'Write the hardened sshd_config lines', 'terminal',
       '''On your Mac (or inside a Linux VM in your lab) find the active `sshd_config` and print the current value of four settings: `PasswordAuthentication`, `PermitRootLogin`, `MaxAuthTries` and `AllowTcpForwarding`. Then write what you would change each one to, as comments, without
       editing the real file.''',
       '''sudo sshd -T 2>/dev/null | grep -iE '^(passwordauthentication|permitrootlogin|maxauthtries|allowtcpforwarding)'
# proposed:
# PasswordAuthentication no
# PermitRootLogin no
# MaxAuthTries 3
# AllowTcpForwarding no   (unless this host is meant to relay connections)''',
       hints=['`sshd -T` prints the effective configuration (defaults included) without starting the server.', 'Changing `sshd_config` on a machine you rely on for remote access can lock you out; always keep a second session open while you test a change.'],
       why='''`sshd -T` is the safe way to read configuration: it resolves every default, so "not mentioned in the file" does not mean "unknown". Reading before writing, and keeping an open session as a safety net, is standard practice for editing any access-control file on a server you cannot walk up to.'''),
    CHECK('hack-ssh-checkpoint', 'SSH checkpoint',
          Q('A server\'s host key fingerprint has changed since your last visit. What is the correct response?',
            [('Accept it and continue; it probably updated', False), ('Verify the new fingerprint out of band before accepting it', True), ('Delete known_hosts and reconnect', False), ('Switch to HTTP instead', False)],
            'A changed key has an innocent explanation (reinstall, rotation) and a dangerous one (someone answering in the server\'s place). Only an out-of-band check tells them apart; deleting known_hosts just removes the warning.'),
          Q('Why does password spraying use few attempts per account rather than many?',
            [('It is faster that way', False), ('To stay under per-account lockout thresholds while still trying many accounts', True), ('Because SSH blocks repeated attempts on one account', False), ('It is a limitation of the attacker\'s tools', False)],
            'A lockout policy counts failures per account. Trying each account only once or twice, across many accounts, can slip under that threshold entirely.'),
          Q('What does `ssh -A` (agent forwarding) actually send to the next hop?',
            [('A copy of your private key file', False), ('Nothing by itself; it lets that hop ask your local agent to sign with your key for the life of the connection', True), ('Your SSH password', False), ('A new key pair generated for that hop', False)],
            'The private key never leaves your machine. The risk is who else on that hop can use the forwarded access while your session is open, which is why forwarding to a host you do not fully trust is the habit worth dropping first.'),
          Q('You run `ssh -L 9000:db.internal:5432 bastion`. From where can you now reach the database?',
            [('From any machine on the Internet, via bastion\'s public address', False), ('From your own machine, by connecting to localhost:9000', True), ('From bastion only', False), ('From db.internal itself', False)],
            'A local forward opens a port on your own machine, loopback by default. The server relays what arrives there to db.internal:5432 on your behalf.'),
          Q('Which setting most directly removes the ability to brute-force SSH passwords over the network?',
            [('MaxAuthTries 3', False), ('PasswordAuthentication no', True), ('GatewayPorts no', False), ('A longer LoginGraceTime', False)],
            'If no password is ever accepted, there is nothing for a remote guesser to try. The other settings reduce exposure but do not remove it.')),
    PROJECT('hack-ssh-pr-harden', 'Harden SSH on a lab server and prove it', 'intermediate', 80,
            ['sshd_config', 'ssh-keygen', 'fail2ban', 'log analysis'],
            P('''Using a VM in your lab (never a shared or production machine), make the hardening checklist real and show the before-and-after evidence.'''),
            H3('1. Baseline'),
            P('''Run `sudo sshd -T` and save the current value of every setting in the checklist table. Try (from your own attacker machine, against your own VM only) a password login with a wrong password three times and read what `auth.log` or `journalctl -u ssh` records.'''),
            H3('2. Harden'),
            P('''Apply the checklist: key-only authentication, no root login, a short `MaxAuthTries`, and `AllowUsers` naming only the accounts that need SSH. Restart `sshd` from a session you keep open, and only then close your first session.'''),
            H3('3. Prove it'),
            P('''Try a password login again and show it is refused before a password is even requested. Run the classifier exercise against your VM\'s own log for the period you tested.'''),
            H3('4. Add detection'),
            P('''Install `fail2ban` (or `sshguard`) with the SSH jail enabled, trigger three failures from a test address and show the ban appearing in its status. Write the one-paragraph alert rule from this chapter (success after other-account failures) as a cron job or a log query you could schedule.''')),
    H2("See it for real: SSH from both sides", "real"),
    P("Look at SSH as a client, and as a server on your own Mac."),
    H3("The client"),
    SH("ssh -vvv localhost 2>&1 | grep -E \"kex|cipher|host key|Authentications\""),
    P("Swap `localhost` for a host you may use."),
    H3("The server configuration"),
    SH("sudo sshd -T | grep -E \"passwordauthentication|permitrootlogin|pubkeyauthentication|port\""),
    P("The settings your Mac's SSH server really uses, after every config file. Password logins off and key logins on is the normal safe answer."),
    H3("The log"),
    SH("log show --last 1h --predicate 'process == \"sshd\"' --style compact | tail -20"),
    P("Each login attempt, with the user and the address it came from."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Glossary and next steps', 'next'),
    P('''Next: [Spoofing and Man-in-the-Middle](#hack-spoof) answers the question this chapter raised but did not resolve: how does an attacker get onto the path between you and a server at all, so that a forged host key or a forged DNS answer is even possible to present?'''),
    P('''For the defender’s side of jump hosts and forwarding, [P07: How Do I Reach the Machine I Cannot Reach?](#itp-tunnels) builds a bastion lab in which agent forwarding is refused and every listener stays on loopback.'''),
]

terms = [
    ('trust on first use (TOFU)', 'accepting a server\'s key the first time it is seen, with no outside authority to check it against'),
    ('host key', 'the key pair that identifies an SSH server; checked against known_hosts on every connection'),
    ('known_hosts', 'the file that records which host key was seen for each server, so a later change is noticed'),
    ('brute force', 'trying many passwords against one account'),
    ('password spraying', 'trying one or a few passwords across many accounts, to stay under lockout thresholds'),
    ('ssh-agent', 'a background process that holds decrypted private keys in memory for the length of a session'),
    ('agent forwarding', 'letting a later SSH hop use the keys in your local agent, without copying the private key'),
    ('SSH certificate', 'a short-lived credential signed by a trusted authority key, used instead of a long-lived key in authorized_keys'),
    ('local forward (-L)', 'a tunnel that makes something reachable from the server available on the client'),
    ('remote forward (-R)', 'a tunnel that makes something on the client available from the server'),
    ('dynamic forward (-D)', 'a SOCKS proxy over SSH that routes arbitrary connections through the server'),
    ('jump host / bastion', 'a single, hardened, monitored host that SSH access to other hosts is routed through'),
    ('pivoting', 'using access to one machine to reach others that were not directly exposed'),
]

CHAPTER = chapter('hack-ssh', 'SSH, Attack, Pivot, Defend',
                  'Host keys and trust on first use, brute force versus spraying, key and agent risks, SSH certificates, port forwarding as a tunnel, and the sshd_config checklist',
                  'hack-identity', 100,
                  ['Read what an SSH server offers before authenticating, and treat it as a hypothesis the way a banner is one',
                   'Explain the two trust questions SSH asks, and verify a changed host key instead of dismissing the warning',
                   'Tell brute force and password spraying apart in a log, and name the signal that catches both',
                   'Explain what agent forwarding does and does not expose, and when to prefer a certificate over a long-lived key',
                   'Trace a local, remote and dynamic forward to what each makes reachable from where, and harden sshd_config against the chapter\'s weaknesses'],
                  blocks, terms, level='intermediate', part='hack', file='43h-07-ssh.gm')
