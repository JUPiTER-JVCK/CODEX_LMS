from lib import *

# Ethical Hacking, privilege escalation. Uses ~/lab/sec/suid*.txt mission: hack-priv-suid (already defined).

blocks = [
    P('''[Web and API Attacks](#hack-web) answered "how do I get access?" through the application. This chapter answers the question that follows it: once you are in, as some account, on some machine, what can you reach that you should not be able to, and what would let you stay? **Privilege escalation** is finding a path from
    the access you have to access you were not meant to have; **post-exploitation** is everything else you do once you are there, legitimately, under your test\'s scope. Both are overwhelmingly about **configuration**, not clever exploits: a permission granted a little too widely, a script that trusts
    something a lower-privileged user can change, a credential left lying around from an earlier session. The same question then goes beyond the single machine, to containers and to a cloud account.'''),
    WIDGET('hkhero', ch='priv'),
    CALLOUT('deep', 'A different kind of lens: the kernel enforces what you tell it to',
            'Every earlier chapter\'s "protocol lens" was about a network protocol trusting an unauthenticated message. This chapter\'s version is a permission model trusting a **configuration**: the kernel enforces UID, GID and file permissions with total reliability, so privilege escalation on a well-run '
            'system is almost never "breaking" that enforcement. It is finding the one place someone told the kernel to let a lower-privileged process act with higher privilege, for a reason that made sense once, and never revisited.'),
    P('''Keep two words apart as you work through this chapter. **Horizontal** escalation moves between accounts of similar privilege (from one customer\'s session to another\'s, which is exactly the IDOR pattern from [Web and API Attacks](#hack-web), just inside an operating system instead of an API).
    **Vertical** escalation moves to a more privileged account, almost always root or, on Windows, `SYSTEM` or an administrator. This chapter is mostly about the second kind.'''),

    H2('sudo, SUID and capabilities: enumerate before you escalate', 'enum'),
    P('''[Active Reconnaissance](#hack-enum) applied to a network; the same discipline applies to a single machine once you have a shell on it, low-privileged or not. Nearly every real privilege-escalation path is found by **patiently reading configuration that is already readable**,
    not by writing an exploit. The checklist below is read-only: every command just reports what is already true.'''),
    TABLE(['Check', 'Command', 'What you are looking for'], [
        ['What can I already run as someone else?', '`sudo -l`', 'any rule, especially `NOPASSWD`, naming a program that can read/write arbitrary files or spawn a shell'],
        ['Which programs run with the file owner\'s privilege?', '`find / -perm -4000 -type f 2>/dev/null` (SUID), `-perm -2000` (SGID)', 'anything **not** from the operating system\'s own set, or an old version of something that is'],
        ['What capabilities, short of full root, has a binary been given?', '`getcap -r / 2>/dev/null`', 'a capability such as `cap_setuid` on a program a low-privileged user can run'],
        ['What runs automatically, and as whom?', '`crontab -l`, `/etc/cron.d/`, `systemctl list-timers`, `launchctl list` (macOS)', 'a root job that reads or runs a file a lower-privileged user can write to'],
        ['Is anything in my command search path writable by me, ahead of the real binary?', '`echo $PATH`; see the PATH exercise under [Practice](#hack-priv/practice)', 'a writable directory earlier in PATH than the real one, for a command a privileged script calls unqualified'],
        ['What is in my own and other readable home directories?', 'shell history, `.ssh/`, saved browser profiles, `.aws/credentials`, `.env` files', 'a credential or key left over from an earlier, more privileged session'],
        ['Who else is logged in, and what is running?', '`w`, `ps aux`, `lsof -i`', 'a privileged process you can attach to, or a service only reachable from this box'],
    ], 'A read-only privilege-escalation checklist'),
    CMD('sudo -l', 'sec-audit', 'mac', 'List what the current user is permitted to run with sudo, without running anything.',
        'sudo -l        sudo -l -U OTHERUSER',
        ['`sudo -l` prints the rules in `/etc/sudoers` and `/etc/sudoers.d/` that apply to you: which commands, as which user, and whether a password is required (`NOPASSWD`). A rule that names a specific, narrow script is usually fine. A rule that names an interpreter, an editor, an archiving tool or anything '
         'else general-purpose is a finding, because a program that can read or write arbitrary files, or spawn a sub-shell, running as root under `NOPASSWD`, is root access with one extra step.',
         'The project **GTFOBins** (gtfobins.github.io), a public catalogue of what ordinary Unix programs can be made to do when run with elevated privilege, lists for a huge list of those programs: read a file, write a file, or get a shell. It is the standard reference for recognising a risky sudo rule (or a risky SUID '
         'binary) by name, and the standard reference defenders use to review their own sudoers files before an attacker does.'],
        flags=[('-l', 'list your own rules'), ('-U USER', 'list another user\'s rules, if you are allowed to'), ('-ll', 'a longer listing with the matching rule\'s source file')],
        examples=[('ex', 'What am I allowed to run as root?', 'sudo -l', '''
            User alice may run the following commands on web01:
                (ALL) NOPASSWD: /usr/bin/systemctl restart nginx
                (root) NOPASSWD: /usr/bin/vim /etc/nginx/*''')],
        gotchas=['The second rule in the example looks narrow (one editor, one path pattern) but is a classic finding: an editor run as root can open, and therefore write, any file the shell that spawned it can reach, not only the files matching the pattern on the command line.'],
        see=['sudo', 'visudo'], tags=['privesc', 'audit']),
    CMD('find -perm', 'sec-audit', 'mac', 'Find files by permission bits, the standard way to list every SUID or SGID binary on a system.',
        "find PATH -perm -4000 -type f 2>/dev/null        find PATH -perm -2000 -type f 2>/dev/null",
        ['`-perm -4000` matches files with the SUID bit set (run with the **owner\'s** privilege, usually root, no matter who runs them); `-perm -2000` matches SGID (the **group**\'s privilege). The `2>/dev/null` discards the "Permission denied" noise from directories you cannot read. The result is the '
         'attack surface this part of the chapter is about: every one of these programs is, by design, an exception to "you only have your own privilege".',
         'A system has a **normal, small set** of these (`passwd`, `sudo`, `su`, a handful of others); comparing today\'s list against a saved baseline, the way the practice terminal\'s `sec/suid.txt` and `sec/suid-baseline.txt` do, turns "is this list dangerous?" into "what, specifically, is new?"'],
        flags=[('-perm -4000', 'SUID bit set'), ('-perm -2000', 'SGID bit set'), ('-type f', 'regular files only'), ('-user root', 'owned by root (combine with -perm to narrow further)')],
        examples=[('ex', 'Every SUID binary on the system', 'find / -perm -4000 -type f 2>/dev/null | sort', '''
            /usr/bin/chfn
            /usr/bin/passwd
            /usr/bin/sudo
            /usr/local/bin/backup-tool'''),
                  ('ex', 'Compare with a saved baseline', 'comm -13 <(sort baseline.txt) <(find / -perm -4000 -type f 2>/dev/null | sort)')],
        gotchas=['`/usr/local/bin/backup-tool` in the example is exactly the kind of entry worth stopping on: it is not part of the base operating system, so someone added it, and what it does with root privilege is now a question that needs an answer.'],
        see=['stat', 'getcap'], tags=['privesc', 'audit']),
    P('''The practice terminal\'s `sec/suid-baseline.txt` and `sec/suid.txt` (listed with the other lab files in [Rules, Law and Your Lab](#hack-rules)) are exactly this: the SUID inventory of a lab server when it was built, and the same inventory today.'''),
    WIDGET('sim', cwd='~/lab', chapter='hack-priv'),
    WIDGET('hkbaseline'),

    H2('PATH: trusting a name instead of a place', 'path'),
    P('''[zsh Fundamentals](#zsh-basics/resolve) and [Modules and Packages](#py-modules) already covered `PATH`: when you type a bare command name, the shell searches each directory listed in `PATH`, in order, and runs the **first** match. That is convenient and, when a privileged process does
    the same search, dangerous: if a root cron job or a SUID program calls `tar`, `python3` or any other command **by name, without a full path**, and if any directory earlier in that process\'s `PATH` is writable by a lower-privileged user, that user can drop their own program with the same name there
    and have it run as root the next time the job fires.'''),
    CALLOUT('tip', 'The fix is always the same shape',
            'Every item in this chapter\'s checklist has the identical fix, said three ways: **grant the narrowest privilege that works** (a sudo rule naming one exact script, not an interpreter; SUID removed from anything that does not strictly need it), **never trust an unqualified name** in a script that runs '
            'with elevated privilege (write `/usr/bin/tar`, not `tar`, and set `PATH` explicitly at the top of the script rather than inheriting whatever the caller had), and **compare against a baseline on a schedule**, which is the one habit from this chapter that catches a mistake you have not thought of yet.'),

    WIDGET('hkpath'),
    H2('Windows privilege escalation, briefly', 'windows'),
    P('''This book, and this course, are Mac-first, but a real engagement often includes Windows hosts, and the same three ideas (narrow privilege, trust a path not a name, compare against a baseline) reappear in Windows-specific clothing. A **registry policy** is a setting Windows stores for the whole machine. An **`.msi`** file is a Windows installer package. **RDP** is Remote Desktop, the Windows remote-desktop protocol.'''),
    TABLE(['Weakness', 'What goes wrong'], [
        ['Unquoted service path', 'a service binary path with spaces and no quotes (`C:\\Program Files\\My App\\service.exe`) lets Windows try `C:\\Program.exe` first; dropping a file there, if the directory is writable, runs as the service\'s account'],
        ['Weak service permissions', 'a low-privileged user can reconfigure a service that runs as `SYSTEM` (change its binary path or arguments) instead of merely starting or stopping it'],
        ['AlwaysInstallElevated', 'a registry policy that makes every `.msi` install run as `SYSTEM`, regardless of who launched it'],
        ['Stored or cached credentials', 'the Windows equivalent of a leftover key: saved RDP credentials, a token from a scheduled task configured to "run as" a privileged account'],
    ], 'Common Windows privilege-escalation shapes'),
    P('''`winPEAS` and `PowerUp` are the common enumeration scripts for these, read-only in the same sense as the Linux checklist above: they report what is already configured, which an administrator should run on their own infrastructure as readily as a tester would.'''),

    H2('Containers: one misconfigured flag, the whole host', 'containers'),
    P('''So far this chapter has been about one machine. Most organisations today do not run a rack of servers you could point `nmap` at; they run containers and cloud accounts, stitched together by APIs and automation. The attack surface moved there with them, and so did real breaches: a leaked cloud key, an
    over-broad permission, [a poisoned dependency](#sec-supply) and [a stolen single sign-on session](#sec-access) now cause more damage, more often, than a classic network exploit.'''),
    P('''[Sandboxes](#sec-sandbox/containers) lists the flags that make a container **safer**. They also have risky opposites, and those appear constantly in real manifests because
    they are also the flags that make something "just work" fastest during development.'''),
    TABLE(['Setting', 'Risky value', 'Why it matters', 'Safer default'], [
        ['`privileged`', '`true`', 'the container gets nearly all of the host kernel\'s capabilities: a process that escapes the application can often escape the container entirely', '`false`; grant individual capabilities only if genuinely needed'],
        ['Linux capabilities', '`CAP_SYS_ADMIN`, `CAP_NET_ADMIN` added', 'each one hands back a specific slice of what `privileged` grants wholesale', 'drop all, add back only the one or two actually required'],
        ['`hostNetwork` / `hostPID`', '`true`', 'the container shares the host\'s network namespace or process table, seeing (and reachable from) far more than its own traffic and processes', '`false`: keep the container in its own namespace'],
        ['Volume mounts', 'the Docker socket (`/var/run/docker.sock`) or `/` mounted in', 'a container with the Docker socket can create a new, privileged container and effectively control the whole host', 'mount only the specific paths a container needs, never the socket or the root filesystem'],
        ['Image tag', '`:latest`, or no tag', 'the exact code running is whatever `latest` happened to mean at pull time, which can silently change and cannot be reproduced for an audit', 'pin an exact version or, better, a content digest (`image@sha256:...`)'],
    ], 'Container configuration: safe default vs. risky value'),
    WIDGET('hkcontainer'),
    P('''At the orchestration layer (Kubernetes), the same questions grow a cluster-sized vocabulary: a **pod security standard** restricts the settings above at the cluster level rather than trusting every manifest\'s author to get them right; **RBAC** governs which users and service accounts may
    read secrets, create pods or exec into a running container; and an exposed, unauthenticated **API server** or **etcd** store is a single misrouted firewall rule away from the keys to everything the cluster runs. Tools such as `kube-bench` automate exactly the kind of checklist this
    chapter has been building by hand, against your own cluster. kube-hunter is no longer under active development; the README recommends Trivy.'''),

    H2('Cloud IAM: the SUID binary of the cloud', 'iam'),
    P('''The first half of this chapter was about file permissions that quietly grant more than intended. Cloud **identity and access management (IAM)** is the same idea at the scale of an entire account. [Cloud Computing](#cloud/iam) explains its parts: who (a user, a service, another cloud account) may do
    which **action** to which **resource**, written down in a **policy**. A policy that grants a wildcard action, a wildcard resource, or both, to anything other than a tightly controlled administrator role is the cloud\'s equivalent of a world-writable SUID binary: convenient when it was written,
    and a standing invitation the day any credential that holds it leaks.'''),
    RUN('''
        POLICIES = [
            {"sid": "ReadOwnBucket",  "effect": "Allow", "action": "s3:GetObject",     "resource": "arn:aws:s3:::app-uploads/*"},
            {"sid": "ListAllBuckets", "effect": "Allow", "action": "s3:ListAllMyBuckets", "resource": "*"},
            {"sid": "AdminEverything","effect": "Allow", "action": "*",                "resource": "*"},
            {"sid": "DenyDelete",     "effect": "Deny",  "action": "s3:DeleteObject",  "resource": "*"},
        ]

        def is_overbroad(stmt):
            return stmt["effect"] == "Allow" and (stmt["action"] == "*" or stmt["resource"] == "*") and stmt["action"] != "s3:ListAllMyBuckets"

        for p in POLICIES:
            print(p["sid"], "-- overbroad" if is_overbroad(p) else "-- ok")
        '''),
    P('''`ListAllBuckets` is a deliberately easy case that the function above still has to special-case out: a wildcard **resource** is normal and harmless for an action like `s3:ListAllMyBuckets` that does not operate on any one bucket, which is exactly why real IAM auditing tools (AWS\'s own IAM Access
    Analyzer, or the open-source Prowler and ScoutSuite) maintain large tables of which actions are dangerous *in combination with* which scope, rather than a single blanket rule. Build a closer approximation yourself:'''),
    TABLE(['Cloud mistake', 'Analogue you know already', 'Standard check'], [
        ['Wildcard IAM policy', 'a general-purpose SUID binary ([the checklist](#hack-priv/enum))', 'AWS IAM Access Analyzer, Prowler, ScoutSuite'],
        ['Public storage bucket/blob', 'a world-readable share ([SMB enumeration](#hack-enum))', 'provider console\'s own public-access warnings; S3 bucket names are also guessable from a company\'s naming convention, the same [OSINT](#hack-osint) habit that finds subdomains'],
        ['Long-lived access keys on a laptop or in CI', 'a leaked SSH private key ([OSINT](#hack-osint), [SSH](#hack-ssh))', 'short-lived credentials via [OIDC federation](#sec-supply/pipeline) instead of a stored key; secret scanning on every push'],
        ['An exposed management API or dashboard with default credentials', 'the enumeration checklist in [Active Reconnaissance](#hack-enum)', 'authenticate every management surface; never expose it to the public Internet at all if a VPN or bastion will do'],
    ], 'Cloud weaknesses, read as familiar ideas at scale'),

    CALLOUT('deep', 'Protocol lens: delegation is new surface',
            'Single sign-on, OAuth and federated cloud identity all solve a real problem (one login instead of a hundred passwords) by **delegating trust**: a user authenticates once, and a token stands in for them everywhere they go next. [SSH\'s host keys and certificates](#hack-ssh) asked who proves identity '
            'and for how long; [Web and API Attacks](#hack-web) showed a token proves possession, not intent. Delegated identity multiplies both questions: a stolen token is not one door, it is every door the token was scoped to, and a validation mistake in the handoff (as [OAuth redirects](#sec-access/redirect-uri) showed) '
            'is a new, purely administrative way to steal one.'),
    WIDGET('hkiam'),
    H2('Post-exploitation, on your own scope', 'post'),
    P('''Back to the single machine. Access to one account on one machine is rarely the goal of a real engagement; it is a vantage point. What you do with it is governed entirely by your [rules of engagement](#hack-rules): on your own lab, practise all of it; on a real test, only what was agreed, and nothing resembling the
    "actions on objectives" of [the kill chain](#hack-rules/maps) without the client\'s explicit sign-off.'''),
    UL('**Local credential hunting** is [OSINT\'s secret-scanning](#hack-osint) technique turned inward: the same patterns and the same entropy check that found a leaked key in a public repository find one in `~/.aws/credentials`, a `.env` file, or shell history on the box you are standing on. [Secrets in history](#hack-priv/secrets-in-history) has the command for a whole repository.',
       '**Lateral movement** is [SSH pivoting](#hack-ssh) used for its intended, less innocent purpose: a key or password that works on this machine is worth trying on every machine this machine can reach, which is exactly why reusing one key or password everywhere turns one compromise into many.',
       '**Persistence** (making access survive a reboot or a password change) is covered from the defender\'s side in [Defending Your Mac and Servers](#defend/audit): a cron job, a `launchd` agent, an added SSH key in `authorized_keys`. Finding and removing exactly these is also the defender\'s job during cleanup after a real test.',
       '**Cleanup** matters even in an authorised test: remove any account, key or scheduled task you added, and tell the client what you removed, in the report, so nothing you left behind is mistaken for a real intrusion later.'),
    H2('Practice', 'practice'),
    EX('hack-priv-ex-suid-diff', 'The same question, as a set operation', 'py',
       '''`BASELINE` and `NOW` are the two SUID lists as Python sets. Print every path that is in `NOW` but not `BASELINE`, one per line, sorted.''',
       '''
       BASELINE = {"/usr/bin/chfn", "/usr/bin/chsh", "/usr/bin/gpasswd", "/usr/bin/mount", "/usr/bin/newgrp",
                   "/usr/bin/passwd", "/usr/bin/su", "/usr/bin/sudo", "/usr/bin/umount",
                   "/usr/lib/dbus-1.0/dbus-daemon-launch-helper", "/usr/lib/openssh/ssh-keysign"}
       NOW = BASELINE | {"/usr/bin/find", "/usr/local/bin/backup-tool"}

       for path in sorted(NOW - BASELINE):
           print(path)
       ''',
       hints=['`NOW - BASELINE` is set difference: everything in `NOW` that is not in `BASELINE`.'],
       why='''This is the identical operation `ndiff` performs on two nmap scans (see the [Nmap](#nmap) chapter), and the terminal mission a moment ago did with `comm -13`. Three different tools, three different data shapes, one idea: a baseline plus a set difference is how "what changed?" gets answered cheaply, whenever
       you can get the two snapshots into the same shape. `find` on its own finding `/usr/bin/find` in the result above is not a coincidence worth missing either: a SUID copy of `find` is one of the best-documented entries in GTFOBins, because `find`'s own `-exec` option will run anything, as root.''',
       starter='''
       BASELINE = {"/usr/bin/chfn", "/usr/bin/chsh", "/usr/bin/gpasswd", "/usr/bin/mount", "/usr/bin/newgrp",
                   "/usr/bin/passwd", "/usr/bin/su", "/usr/bin/sudo", "/usr/bin/umount",
                   "/usr/lib/dbus-1.0/dbus-daemon-launch-helper", "/usr/lib/openssh/ssh-keysign"}
       NOW = BASELINE | {"/usr/bin/find", "/usr/local/bin/backup-tool"}

       # print the new paths, sorted, one per line
       ''',
       check='''
       assert out.strip().split("\\n") == ["/usr/bin/find", "/usr/local/bin/backup-tool"], repr(out)
       '''),
    EX('hack-priv-ex-path', 'Is this PATH exploitable?', 'py',
       '''`ENTRIES` lists a process\'s PATH directories, in search order, each paired with whether an ordinary user can write to it. Write `hijack_point(entries, real_dir)`, returning the **first** writable directory that comes **before** `real_dir` in the list, or `None` if there is not one. Print the result
       for the example, and say in a comment what command placed in that directory would achieve.''',
       '''
       ENTRIES = [
           ("/usr/local/sbin", False),
           ("/opt/tools/bin", True),          # a shared folder an admin made writable for convenience
           ("/usr/bin", False),
           ("/usr/local/bin", False),
       ]

       def hijack_point(entries, real_dir):
           for directory, writable in entries:
               if directory == real_dir:
                   return None
               if writable:
                   return directory
           return None

       print(hijack_point(ENTRIES, "/usr/bin"))
       # a file named the same as whatever unqualified command the root job runs (e.g. "tar"), placed in
       # /opt/tools/bin, would run instead of the real /usr/bin/tar the next time that job fires as root.
       ''',
       hints=['Walk the list in order; the first writable directory you meet before reaching `real_dir` is the answer.', 'If `real_dir` comes first, or no directory before it is writable, there is nothing to report: return `None`.'],
       why='''The vulnerability is entirely in the **order**: `/opt/tools/bin` being writable is harmless on its own, and being searched *before* the system directories is harmless on its own; together, for any command a privileged process calls by bare name, they are a root shell waiting for that process to
       run again. This is exactly why [the PATH section](#hack-priv/path) and [zsh Fundamentals](#zsh-basics/resolve) warned about shadowing a command with a same-named file of your own, told from the other, privileged side.''',
       starter='''
       ENTRIES = [
           ("/usr/local/sbin", False),
           ("/opt/tools/bin", True),
           ("/usr/bin", False),
           ("/usr/local/bin", False),
       ]

       def hijack_point(entries, real_dir):
           return None

       print(hijack_point(ENTRIES, "/usr/bin"))
       ''',
       check='''
       assert hijack_point(ENTRIES, "/usr/bin") == "/opt/tools/bin", hijack_point(ENTRIES, "/usr/bin")
       assert hijack_point(ENTRIES, "/usr/local/sbin") is None, "nothing writable comes before the first entry"
       assert hijack_point([("/a", True)], "/a") is None, "the real directory is reached first, so there is nothing to hijack before it"
       assert out.strip() == "/opt/tools/bin", repr(out)
       '''),
    EX('hack-modern-ex-container', 'Audit a set of container specs', 'py',
       '''`SPECS` is a list of dicts with `name`, `privileged` (bool), `capabilities` (list of strings), `host_network` (bool), `volumes` (list of host-path strings) and `image` (a string, possibly ending `:latest` or with no tag at all, i.e. no colon). Write `findings(spec)` returning a list of short
       strings for one spec, using these rules: `"privileged"` if `privileged` is true; `"capability: X"` for each capability in `{"SYS_ADMIN", "NET_ADMIN"}` that appears; `"host network"` if `host_network` is true; `"docker socket mounted"` if `/var/run/docker.sock` is among `volumes`; `"unpinned image"`
       if the image has no tag or is tagged `latest`. Print `NAME: finding1, finding2, ...` for every spec that has at least one finding, in the order given.''',
       '''
       SPECS = [
           {"name": "web",      "privileged": False, "capabilities": [],               "host_network": False, "volumes": ["/app/data"],              "image": "nginx:1.27"},
           {"name": "ci-agent", "privileged": True,  "capabilities": ["SYS_ADMIN"],     "host_network": False, "volumes": ["/var/run/docker.sock"],   "image": "ci-runner:latest"},
           {"name": "metrics",  "privileged": False, "capabilities": ["NET_ADMIN"],     "host_network": True,  "volumes": [],                         "image": "metrics-agent"},
           {"name": "cache",    "privileged": False, "capabilities": [],                "host_network": False, "volumes": ["/tmp/cache"],              "image": "redis:7.4"},
       ]

       def findings(spec):
           out = []
           if spec["privileged"]:
               out.append("privileged")
           for cap in ("SYS_ADMIN", "NET_ADMIN"):
               if cap in spec["capabilities"]:
                   out.append(f"capability: {cap}")
           if spec["host_network"]:
               out.append("host network")
           if "/var/run/docker.sock" in spec["volumes"]:
               out.append("docker socket mounted")
           tag = spec["image"].split(":")[-1] if ":" in spec["image"] else None
           if tag is None or tag == "latest":
               out.append("unpinned image")
           return out

       for spec in SPECS:
           f = findings(spec)
           if f:
               print(f"{spec['name']}: {', '.join(f)}")
       ''',
       hints=['Check each rule independently and append to a list; a spec can have several findings.', 'An image with no colon at all (`"metrics-agent"`) has no tag either, which should count the same as `:latest`.'],
       why='''The check lists four findings. `ci-agent` collects those four from one spec, and that is realistic: a build agent is exactly the kind of container that accumulates "just this once" permissions, because something in a build pipeline always seems to need one more capability. Each finding on its own might be
       defensible with a reason; four together on one container, holding the Docker socket, is a single compromised build step away from full control of the host it runs on.''',
       starter='''
       SPECS = [
           {"name": "web",      "privileged": False, "capabilities": [],               "host_network": False, "volumes": ["/app/data"],              "image": "nginx:1.27"},
           {"name": "ci-agent", "privileged": True,  "capabilities": ["SYS_ADMIN"],     "host_network": False, "volumes": ["/var/run/docker.sock"],   "image": "ci-runner:latest"},
           {"name": "metrics",  "privileged": False, "capabilities": ["NET_ADMIN"],     "host_network": True,  "volumes": [],                         "image": "metrics-agent"},
           {"name": "cache",    "privileged": False, "capabilities": [],                "host_network": False, "volumes": ["/tmp/cache"],              "image": "redis:7.4"},
       ]

       def findings(spec):
           return []

       for spec in SPECS:
           f = findings(spec)
           if f:
               print(f"{spec['name']}: {', '.join(f)}")
       ''',
       check='''
       assert findings(SPECS[0]) == [], "a pinned, unprivileged, unmounted container has nothing to flag"
       assert findings(SPECS[1]) == ["privileged", "capability: SYS_ADMIN", "docker socket mounted", "unpinned image"], findings(SPECS[1])
       assert findings(SPECS[2]) == ["capability: NET_ADMIN", "host network", "unpinned image"], findings(SPECS[2])
       assert out.strip().split("\\n") == [
           "ci-agent: privileged, capability: SYS_ADMIN, docker socket mounted, unpinned image",
           "metrics: capability: NET_ADMIN, host network, unpinned image",
       ], repr(out)
       '''),
    EX('hack-modern-ex-iam', 'Audit an IAM policy for over-broad grants', 'py',
       '''Write `audit(policy)`, where `policy` is a list of statement dicts with `sid`, `effect`, `action` (a list of action strings) and `resource` (a list of resource strings). Flag a statement when `effect` is `"Allow"` **and** either `action` contains `"*"` **or** `resource` contains `"*"`,
       **unless** every action in the statement is in the harmless set `{"s3:ListAllMyBuckets", "iam:ListUsers", "sts:GetCallerIdentity"}` (read-only, account-wide, never resource-scoped actions). Return the sorted list of flagged `sid`s, and print them.''',
       '''
       HARMLESS_WILDCARD_ACTIONS = {"s3:ListAllMyBuckets", "iam:ListUsers", "sts:GetCallerIdentity"}

       POLICY = [
           {"sid": "ReadUploads",    "effect": "Allow", "action": ["s3:GetObject"],                      "resource": ["arn:aws:s3:::app-uploads/*"]},
           {"sid": "ListBuckets",    "effect": "Allow", "action": ["s3:ListAllMyBuckets"],                "resource": ["*"]},
           {"sid": "FullAdmin",      "effect": "Allow", "action": ["*"],                                  "resource": ["*"]},
           {"sid": "WideDeploy",     "effect": "Allow", "action": ["ec2:RunInstances", "ec2:TerminateInstances"], "resource": ["*"]},
           {"sid": "DenyProd",       "effect": "Deny",  "action": ["*"],                                  "resource": ["arn:aws:s3:::prod-*"]},
       ]

       def audit(policy):
           flagged = []
           for stmt in policy:
               if stmt["effect"] != "Allow":
                   continue
               wildcard = "*" in stmt["action"] or "*" in stmt["resource"]
               if wildcard and not set(stmt["action"]) <= HARMLESS_WILDCARD_ACTIONS:
                   flagged.append(stmt["sid"])
           return sorted(flagged)

       for sid in audit(POLICY):
           print(sid)
       ''',
       hints=['`set(stmt["action"]) <= HARMLESS_WILDCARD_ACTIONS` is true only when every action in the statement is in the harmless set.', 'A `Deny` statement is never a privilege risk by itself, however broad it is: skip it before checking for wildcards.'],
       why='''`WideDeploy` is the finding most beginners miss: it names specific actions, not `*`, but a wildcard **resource** lets it start or terminate *any* instance in the account, which is exactly as broad in practice as `ec2:*` would be. Reading "no wildcard action" as "this is fine" is the IAM
       equivalent of trusting a sudo rule because it only names one program, as [the checklist](#hack-priv/enum) warned: the scope the privilege applies to matters exactly as much as the privilege itself.''',
       starter='''
       HARMLESS_WILDCARD_ACTIONS = {"s3:ListAllMyBuckets", "iam:ListUsers", "sts:GetCallerIdentity"}

       POLICY = [
           {"sid": "ReadUploads",    "effect": "Allow", "action": ["s3:GetObject"],                      "resource": ["arn:aws:s3:::app-uploads/*"]},
           {"sid": "ListBuckets",    "effect": "Allow", "action": ["s3:ListAllMyBuckets"],                "resource": ["*"]},
           {"sid": "FullAdmin",      "effect": "Allow", "action": ["*"],                                  "resource": ["*"]},
           {"sid": "WideDeploy",     "effect": "Allow", "action": ["ec2:RunInstances", "ec2:TerminateInstances"], "resource": ["*"]},
           {"sid": "DenyProd",       "effect": "Deny",  "action": ["*"],                                  "resource": ["arn:aws:s3:::prod-*"]},
       ]

       def audit(policy):
           return []

       for sid in audit(POLICY):
           print(sid)
       ''',
       check='''
       assert audit(POLICY) == ["FullAdmin", "WideDeploy"], audit(POLICY)
       assert "ListBuckets" not in audit(POLICY), "a wildcard resource is harmless for an account-wide, non-scoped action"
       assert "DenyProd" not in audit(POLICY), "a Deny statement is not a privilege-escalation risk"
       assert out.strip().split("\\n") == ["FullAdmin", "WideDeploy"], repr(out)
       '''),
    CHECK('hack-modern-checkpoint', 'Container and cloud checkpoint',
          Q('An IAM statement grants two specific EC2 actions, but its resource field is `"*"`. Why is this still a serious finding?',
            [('It is not a finding; only wildcard actions matter', False), ('A wildcard resource lets those actions apply to every instance in the account, which is as broad in effect as granting all EC2 actions', True), ('Resource wildcards are always ignored by cloud providers', False), ('Only Deny statements use resource wildcards', False)],
            'Scope matters as much as the action list. Two named actions applied to everything in the account is still an account-wide capability, which is easy to miss when scanning for the word "wildcard" only in the action field.'),
          Q('A build-agent container mounts `/var/run/docker.sock` and runs as `privileged: true`. What does this combination most directly enable?',
            [('Faster builds, with no added risk', False), ('A compromised build step can create a new privileged container and effectively control the host the container runs on', True), ('Nothing beyond what any container can already do', False), ('It only affects network traffic', False)],
            'The Docker socket lets a container control the Docker daemon itself, and privileged mode removes most of the isolation that would otherwise limit the damage, together amounting to host-level control from inside a single build job.'),
          Q('Why does OIDC federation for a CI/CD pipeline reduce risk compared with a stored long-lived cloud access key?',
            [('It makes builds run faster', False), ('The pipeline receives a credential that expires in minutes and is issued fresh per run, instead of a permanent key that is valuable for as long as it remains unnoticed in a secrets store', True), ('It removes the need for any cloud permissions', False), ('It encrypts the build logs', False)],
            'This is the SSH certificate lesson again: a credential that expires quickly bounds how long a leak matters, whereas a long-lived key is a standing risk from the moment it is created until someone notices it leaked.')),
    EX('hack-priv-ex-enumerate', 'Run the checklist on a machine you own', 'terminal',
       '''On your Mac, or inside a Linux VM in your lab, run three checks from [the checklist](#hack-priv/enum) and save the output: your own `sudo -l`, every SUID binary under `/usr/bin` and `/usr/local/bin`, and your crontab. Note which lines, if any, you would want a second opinion on.''',
       '''sudo -l 2>&1 | tee ~/lab/engagement/recon/sudo-l.txt
find /usr/bin /usr/local/bin -perm -4000 -type f 2>/dev/null | tee ~/lab/engagement/recon/suid.txt
crontab -l 2>&1 | tee ~/lab/engagement/recon/crontab.txt''',
       hints=['`tee` writes to the file and still shows the output on screen.', 'An empty crontab prints `no crontab for you`, which is itself a normal, boring result worth recording.'],
       why='''Reading your own machine's honest answer to each question is the only way to know what "normal" looks like before you need to recognise "not normal" on someone else's, and it is the same engagement-folder habit from [Rules, Law and Your Lab](#hack-rules): evidence saved as you go, not reconstructed from memory afterwards.'''),
    CHECK('hack-priv-checkpoint', 'Privilege escalation checkpoint',
          Q('What makes a sudo rule allowing `NOPASSWD: /usr/bin/vim` a serious finding, even though it names only one program?',
            [('Vim is always insecure', False), ('A root editor can read and write files the invoking user could not reach', True), ('NOPASSWD affects every command, not just vim', False), ('It only matters if the user also has SSH access', False)],
            'GTFOBins catalogues exactly this: a program that is powerful enough (an editor, an interpreter, an archiver) grants root in substance even when the sudo rule looks narrow on paper.'),
          Q('Why does comparing today\'s SUID list against a saved baseline work better than reading today\'s list alone?',
            [('It is faster to run', False), ('A system has a large, constantly changing set of SUID binaries', False), ('It turns "is this dangerous?" into "what specifically is new?", which is far easier to investigate', True), ('Baselines are required by law', False)],
            'The normal SUID set is small and stable. A fresh set difference against a trusted baseline points straight at what actually needs an answer, the same technique used for nmap scan diffs and ARP history in earlier chapters.'),
          Q('A root cron job calls `tar` without a full path. A writable, world-accessible directory sits earlier in that job\'s PATH than the real `tar`. What is the risk?',
            [('None, cron jobs cannot be hijacked', False), ('A file named `tar` placed in that writable directory runs as root the next time the job fires', True), ('Only the cron job\'s owner can exploit this', False), ('This only applies to SUID binaries, not cron', False)],
            'PATH search order applies to any process, privileged or not. Whichever `tar` is found first in the search order is the one that runs, regardless of who is supposed to be in control of it.'),
          Q('What is the single consistent fix running through every weakness in the privilege-escalation checklist?',
            [('Disable sudo entirely', False), ('Grant only the narrowest privilege actually needed, reference resources by full path rather than by trusted name, and check against a baseline', True), ('Use a different operating system', False), ('Require two-factor authentication for every command', False)],
            'Narrow privilege, explicit paths, and a baseline comparison are three faces of the same idea: do not let a process trust something a lower-privileged actor can quietly change.'),
          Q('Horizontal and vertical privilege escalation differ in that:',
            [('Horizontal is always easier', False), ('Horizontal moves between accounts of similar privilege; vertical moves to a more privileged account', True), ('Vertical only applies to root', False), ('They are two names for the same thing', False)],
            'Reading another customer\'s order (an IDOR) is horizontal; using a SUID binary to become root from an ordinary account is vertical. Both matter, and a report should say which kind each finding is.')),
    PROJECT('hack-priv-pr-escalate', 'Audit a lab VM for privilege-escalation paths', 'intermediate', 80,
            ['sudo -l', 'SUID/SGID enumeration', 'PATH analysis', 'cron and launchd review', 'GTFOBins'],
            P('''Using a VM in your lab (never a shared or production machine), run the full checklist and produce the kind of table a real report would carry.'''),
            H3('1. Enumerate'),
            P('''Run every check in [the checklist](#hack-priv/enum) on the VM, from a low-privileged account you create for the purpose. Save each command\'s output.'''),
            H3('2. Deliberately introduce one path, and find it'),
            P('''As the VM\'s administrator, add one of the weaknesses from this chapter on purpose: a `NOPASSWD` sudo rule for a program on GTFOBins's list, or a writable directory placed early in a root cron job's PATH. Then, from the low-privileged account, re-run your checklist and confirm you would have found it.'''),
            H3('3. Fix it, and prove the fix'),
            P('''Apply the narrowest-privilege fix, and show the same checklist now reports nothing exploitable.'''),
            H3('4. Write the table'),
            P('''For every finding from step 1 and step 2 (even ones you judge low-risk): what it is, horizontal or vertical, the exact evidence, and the fix. Mark the one you introduced yourself as a control to show your checklist actually works.''')),
    PROJECT('hack-modern-pr-audit', 'Audit a cloud or container setup you control', 'intermediate', 90,
            ['IAM review', 'container configuration', 'OAuth app review', 'dependency review'],
            P('''Pick whichever of these you actually have: a personal cloud account, a container you run at home, or a project with real dependencies. Apply the checklists to it and write down what you find, exactly as earlier projects asked you to for a network or a host. Steps 1 and 2 use this chapter, steps 3 and 4 two chapters of Defensive Security.'''),
            H3('1. Identity and access'),
            P('''List every IAM user, role or policy in your account (or, if you have none, use the `audit` function on a policy you write yourself to describe what you *think* a small application should be allowed to do). Flag anything wildcard, and narrow it.'''),
            H3('2. Containers'),
            P('''Run `docker inspect` on every container you have running and extract `Privileged`, `CapAdd` and `Mounts`. Apply the `findings` function\'s rules by hand, and fix anything that is not strictly required.'''),
            H3('3. Third-party app access'),
            P('''This step is about [consent phishing](#sec-access/redirect-uri). Open the connected-apps or third-party-access page for one account you use real SSO with (Google, Microsoft, GitHub all have one) and read the permission every connected app actually holds. Revoke anything you do not recognise or no longer use.'''),
            H3('4. Dependencies'),
            P('''[The Software Supply Chain](#sec-supply/lock) explains what this check finds and what it misses. Run `npm audit` (or the equivalent for your language) on a real project, read every finding rather than only the summary count, and update or replace the one dependency you are least confident about, pinning its version explicitly afterward.''')),
    H2("See it for real: privilege on your own Mac", "real"),
    P("These are the places an attacker looks for a way up, read from the inside."),
    SH("sudo -l"),
    SH("find /usr /bin /sbin -perm -4000 -type f 2>/dev/null | head"),
    SH("ls -l /Library/LaunchDaemons"),
    SH("ls /etc/sudoers.d"),
    P("What you may run as root, the programs that run with their owner's privileges whoever starts them (the SUID bit), the services that start as root and any extra `sudo` rules. Each is a question for the owner: why is this here?"),
    H3("Containers", "real-containers"),
    SH("docker run --rm alpine id"),
    SH("docker image history alpine"),
    P("The first shows the user a container runs as by default (root); the second lists every layer that went into the image."),
    H3("Secrets in history"),
    SH("git log -p -S'password' --all | head -40"),
    P("Search your own repository's whole history for a word. A secret deleted from a file still sits in earlier commits."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [Defence and Reporting](#hack-blue) turns everything this course has covered around one more time, towards detection and response, and asks you to write the one document that makes a test worth having done: the report.'''),
]

terms = [
    ('privilege escalation', 'moving from the access you have to access you were not meant to have'),
    ('horizontal escalation', 'moving between accounts of similar privilege'),
    ('vertical escalation', 'moving to a more privileged account, typically root, SYSTEM or administrator'),
    ('SUID / SGID', 'file permission bits that make a program run with its owner\'s or group\'s privilege, regardless of who runs it'),
    ('GTFOBins', 'a public catalogue of what ordinary Unix programs can be made to do when run with elevated privilege'),
    ('PATH hijacking', 'placing a malicious program with a familiar name earlier in a search path than the real one that a process, often a privileged one, calls by name'),
    ('post-exploitation', 'everything done with access once it is obtained: data of interest, lateral movement, persistence, cleanup'),
    ('lateral movement', 'using access to one machine, or a credential found on it, to reach others'),
    ('privileged container', 'a container run with nearly all of the host kernel\'s capabilities, removing most of the isolation containers normally provide'),
    ('image digest', 'a cryptographic hash identifying an exact container image, unlike a mutable tag such as latest'),
    ('RBAC (role-based access control)', 'in Kubernetes, the rules governing which users and service accounts may act on which cluster resources'),
]

CHAPTER = chapter('hack-priv', 'Privilege Escalation: Machines, Containers and Cloud',
                  'A read-only Linux enumeration checklist, sudo and SUID/SGID audits, PATH hijacking, a brief look at Windows equivalents, risky container flags, over-broad cloud IAM policies, and local credential hunting, lateral movement and persistence on your own scope',
                  'hack-web', 105,
                  ['Tell horizontal and vertical privilege escalation apart and place a finding correctly',
                   'Read sudo, SUID/SGID, capability and cron configuration for the narrow set of entries that actually grant more privilege than intended',
                   'Explain why calling a command by bare name in a privileged script is a PATH-ordering risk, and find the hijack point in a given PATH',
                   'Recognise the Windows-specific versions of the same three weaknesses: unquoted paths, weak service permissions and stored credentials',
                   'Recognise the container flags (privileged, host namespaces, socket mounts, unpinned images) that turn a sandbox into a path to the host',
                   'Audit an IAM policy for over-broad grants, including a wildcard resource paired with named actions',
                   'Carry out credential hunting, lateral movement and persistence review only within an engagement\'s scope, and clean up afterward'],
                  blocks, terms, level='intermediate', part='hack', file='43h-10-priv.gm',
                  needs=['files', 'defend', 'hack-ssh'],
                  summary=[
                      'Privilege escalation is a path from the access you have to access you were not meant to have. It is usually configuration, not a clever exploit.',
                      'Read sudo, SUID, capabilities, cron and PATH. Compare today’s SUID list with a saved baseline: the question becomes what is new.',
                      'A writable folder early in PATH is harmless until a privileged process calls a command by name without a full path.',
                      'A container flag or a cloud IAM wildcard repeats the same idea: something that grants more than the job needs.',
                      'What you do with access stays inside the rules of engagement. Clean up, and write what you removed into the report.',
                  ])
