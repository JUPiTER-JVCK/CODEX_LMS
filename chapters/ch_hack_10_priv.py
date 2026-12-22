from lib import *

# Ethical Hacking, chapter 10 of 12. Uses ~/lab/sec/suid*.txt mission: hack-priv-suid (already defined).

blocks = [
    P('''Every earlier chapter answered some version of "how do I get in?" This one answers the question that follows it: once you are in, as some account, on some machine, what can you reach that you should not be able to, and what would let you stay? **Privilege escalation** is finding a path from
    the access you have to access you were not meant to have; **post-exploitation** is everything else you do once you are there, legitimately, under your test\'s scope. Both are overwhelmingly about **configuration**, not clever exploits: a permission granted a little too widely, a script that trusts
    something a lower-privileged user can change, a credential left lying around from an earlier session.'''),
    WIDGET('hkhero', ch='priv'),
    CALLOUT('deep', 'A different kind of lens: the kernel enforces what you tell it to',
            'Every earlier chapter\'s "protocol lens" was about a network protocol trusting an unauthenticated message. This chapter\'s version is a permission model trusting a **configuration**: the kernel enforces UID, GID and file permissions with total reliability, so privilege escalation on a well-run '
            'system is almost never "breaking" that enforcement. It is finding the one place someone told the kernel to let a lower-privileged process act with higher privilege, for a reason that made sense once, and never revisited.'),
    P('''Keep two words apart as you work through this chapter. **Horizontal** escalation moves between accounts of similar privilege (from one customer\'s session to another\'s, which is exactly the IDOR pattern from [Web and API Attacks](#hack-web), just inside an operating system instead of an API).
    **Vertical** escalation moves to a more privileged account, almost always root or, on Windows, `SYSTEM` or an administrator. This chapter is mostly about the second kind.'''),

    H2('Enumerate before you escalate', 'enum'),
    P('''[Active Reconnaissance](#hack-enum) applied to a network; the same discipline applies to a single machine once you have a shell on it, low-privileged or not. Nearly every real privilege-escalation path is found by **patiently reading configuration that is already readable**,
    not by writing an exploit. The checklist below is read-only: every command just reports what is already true.'''),
    TABLE(['Check', 'Command', 'What you are looking for'], [
        ['What can I already run as someone else?', '`sudo -l`', 'any rule, especially `NOPASSWD`, naming a program that can read/write arbitrary files or spawn a shell'],
        ['Which programs run with the file owner\'s privilege?', '`find / -perm -4000 -type f 2>/dev/null` (SUID), `-perm -2000` (SGID)', 'anything **not** from the operating system\'s own set, or an old version of something that is'],
        ['What capabilities, short of full root, has a binary been given?', '`getcap -r / 2>/dev/null`', 'a capability such as `cap_setuid` on a program a low-privileged user can run'],
        ['What runs automatically, and as whom?', '`crontab -l`, `/etc/cron.d/`, `systemctl list-timers`, `launchctl list` (macOS)', 'a root job that reads or runs a file a lower-privileged user can write to'],
        ['Is anything in my command search path writable by me, ahead of the real binary?', '`echo $PATH`; see the PATH exercise below', 'a writable directory earlier in PATH than the real one, for a command a privileged script calls unqualified'],
        ['What is in my own and other readable home directories?', 'shell history, `.ssh/`, saved browser profiles, `.aws/credentials`, `.env` files', 'a credential or key left over from an earlier, more privileged session'],
        ['Who else is logged in, and what is running?', '`w`, `ps aux`, `lsof -i`', 'a privileged process you can attach to, or a service only reachable from this box'],
    ], 'A read-only privilege-escalation checklist'),
    CMD('sudo -l', 'sec-audit', 'mac', 'List what the current user is permitted to run with sudo, without running anything.',
        'sudo -l        sudo -l -U OTHERUSER',
        ['`sudo -l` prints the rules in `/etc/sudoers` and `/etc/sudoers.d/` that apply to you: which commands, as which user, and whether a password is required (`NOPASSWD`). A rule that names a specific, narrow script is usually fine. A rule that names an interpreter, an editor, an archiving tool or anything '
         'else general-purpose is a finding, because a program that can read or write arbitrary files, or spawn a sub-shell, running as root under `NOPASSWD`, is root access with one extra step.',
         'The project **GTFOBins** (gtfobins.github.io) catalogues, for a huge list of ordinary Unix programs, exactly what each one can be made to do when run with elevated privilege: read a file, write a file, or get a shell. It is the standard reference for recognising a risky sudo rule (or a risky SUID '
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

    H2('PATH: trusting a name instead of a place', 'path'),
    P('''[How Computers Work](#computers) and [Modules and Packages](#py-modules) already covered `PATH`: when you type a bare command name, the shell searches each directory listed in `PATH`, in order, and runs the **first** match. That is convenient and, when a privileged process does
    the same search, dangerous: if a root cron job or a SUID program calls `tar`, `python3` or any other command **by name, without a full path**, and if any directory earlier in that process\'s `PATH` is writable by a lower-privileged user, that user can drop their own program with the same name there
    and have it run as root the next time the job fires.'''),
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
       run again. This is exactly why [the shell chapters](#py-modules) warned about shadowing a command with a same-named file of your own, told from the other, privileged side.''',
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
    CALLOUT('tip', 'The fix is always the same shape',
            'Every item in this chapter\'s checklist has the identical fix, said three ways: **grant the narrowest privilege that works** (a sudo rule naming one exact script, not an interpreter; SUID removed from anything that does not strictly need it), **never trust an unqualified name** in a script that runs '
            'with elevated privilege (write `/usr/bin/tar`, not `tar`, and set `PATH` explicitly at the top of the script rather than inheriting whatever the caller had), and **compare against a baseline on a schedule**, which is the one habit from this chapter that catches a mistake you have not thought of yet.'),

    WIDGET('hkpath'),
    H2('Windows, briefly', 'windows'),
    P('''This book, and this course, are Mac-first, but a real engagement often includes Windows hosts, and the same three ideas (narrow privilege, trust a path not a name, compare against a baseline) reappear in Windows-specific clothing.'''),
    TABLE(['Weakness', 'What goes wrong'], [
        ['Unquoted service path', 'a service binary path with spaces and no quotes (`C:\\Program Files\\My App\\service.exe`) lets Windows try `C:\\Program.exe` first; dropping a file there, if the directory is writable, runs as the service\'s account'],
        ['Weak service permissions', 'a low-privileged user can reconfigure a service that runs as `SYSTEM` (change its binary path or arguments) instead of merely starting or stopping it'],
        ['AlwaysInstallElevated', 'a registry policy that makes every `.msi` install run as `SYSTEM`, regardless of who launched it'],
        ['Stored or cached credentials', 'the Windows equivalent of a leftover key: saved RDP credentials, a token from a scheduled task configured to "run as" a privileged account'],
    ], 'Common Windows privilege-escalation shapes'),
    P('''`winPEAS` and `PowerUp` are the common enumeration scripts for these, read-only in the same sense as the Linux checklist above: they report what is already configured, which an administrator should run on their own infrastructure as readily as a tester would.'''),

    H2('Once you are there: post-exploitation, on your own scope', 'post'),
    P('''Access to one account on one machine is rarely the goal of a real engagement; it is a vantage point. What you do with it is governed entirely by your [rules of engagement](#hack-rules): on your own lab, practise all of it; on a real test, only what was agreed, and nothing resembling the next
    section\'s "actions on objectives" without the client\'s explicit sign-off.'''),
    UL('**Local credential hunting** is [OSINT\'s secret-scanning](#hack-osint) technique turned inward: the same patterns and the same entropy check that found a leaked key in a public repository find one in `~/.aws/credentials`, a `.env` file, or shell history on the box you are standing on.',
       '**Lateral movement** is [SSH pivoting](#hack-ssh) used for its intended, less innocent purpose: a key or password that works on this machine is worth trying on every machine this machine can reach, which is exactly why reusing one key or password everywhere turns one compromise into many.',
       '**Persistence** (making access survive a reboot or a password change) is covered from the defender\'s side in [Defending Your Mac and Servers](#defend/audit): a cron job, a `launchd` agent, an added SSH key in `authorized_keys`. Finding and removing exactly these is also the defender\'s job during cleanup after a real test.',
       '**Cleanup** matters even in an authorised test: remove any account, key or scheduled task you added, and tell the client what you removed, in the report, so nothing you left behind is mistaken for a real intrusion later.'),
    EX('hack-priv-ex-enumerate', 'Run the checklist on a machine you own', 'terminal',
       '''On your Mac, or inside a Linux VM in your lab, run three checks from this chapter\'s table and save the output: your own `sudo -l`, every SUID binary under `/usr/bin` and `/usr/local/bin`, and your crontab. Note which lines, if any, you would want a second opinion on.''',
       '''sudo -l 2>&1 | tee ~/lab/engagement/recon/sudo-l.txt
find /usr/bin /usr/local/bin -perm -4000 -type f 2>/dev/null | tee ~/lab/engagement/recon/suid.txt
crontab -l 2>&1 | tee ~/lab/engagement/recon/crontab.txt''',
       hints=['`tee` writes to the file and still shows the output on screen.', 'An empty crontab prints `no crontab for you`, which is itself a normal, boring result worth recording.'],
       why='''Reading your own machine's honest answer to each question is the only way to know what "normal" looks like before you need to recognise "not normal" on someone else's, and it is the same engagement-folder habit from [Rules, Law and Your Lab](#hack-rules): evidence saved as you go, not reconstructed from memory afterwards.'''),
    CHECK('hack-priv-checkpoint', 'Privilege escalation checkpoint',
          Q('What makes a sudo rule allowing `NOPASSWD: /usr/bin/vim` a serious finding, even though it names only one program?',
            [('Vim is always insecure', False), ('A general-purpose editor run as root can read or write any file the invoking shell can reach, which is effectively full root access', True), ('NOPASSWD affects every command, not just vim', False), ('It only matters if the user also has SSH access', False)],
            'GTFOBins catalogues exactly this: a program that is powerful enough (an editor, an interpreter, an archiver) grants root in substance even when the sudo rule looks narrow on paper.'),
          Q('Why does comparing today\'s SUID list against a saved baseline work better than reading today\'s list alone?',
            [('It is faster to run', False), ('A system has a large, constantly changing set of SUID binaries', False), ('It turns "is this dangerous?" into "what specifically is new?", which is far easier to investigate', True), ('Baselines are required by law', False)],
            'The normal SUID set is small and stable. A fresh set difference against a trusted baseline points straight at what actually needs an answer, the same technique used for nmap scan diffs and ARP history in earlier chapters.'),
          Q('A root cron job calls `tar` without a full path. A writable, world-accessible directory sits earlier in that job\'s PATH than the real `tar`. What is the risk?',
            [('None, cron jobs cannot be hijacked', False), ('A file named `tar` placed in that writable directory runs as root the next time the job fires', True), ('Only the cron job\'s owner can exploit this', False), ('This only applies to SUID binaries, not cron', False)],
            'PATH search order applies to any process, privileged or not. Whichever `tar` is found first in the search order is the one that runs, regardless of who is supposed to be in control of it.'),
          Q('What is the single consistent fix running through every weakness in this chapter\'s checklist?',
            [('Disable sudo entirely', False), ('Grant only the narrowest privilege actually needed, reference resources by full path rather than by trusted name, and check against a baseline', True), ('Use a different operating system', False), ('Require two-factor authentication for every command', False)],
            'Narrow privilege, explicit paths, and a baseline comparison are three faces of the same idea: do not let a process trust something a lower-privileged actor can quietly change.'),
          Q('Horizontal and vertical privilege escalation differ in that:',
            [('Horizontal is always easier', False), ('Horizontal moves between accounts of similar privilege; vertical moves to a more privileged account', True), ('Vertical only applies to root', False), ('They are two names for the same thing', False)],
            'Reading another customer\'s order (an IDOR) is horizontal; using a SUID binary to become root from an ordinary account is vertical. Both matter, and a report should say which kind each finding is.')),
    PROJECT('hack-priv-pr-escalate', 'Audit a lab VM for privilege-escalation paths', 'intermediate', 80,
            ['sudo -l', 'SUID/SGID enumeration', 'PATH analysis', 'cron and launchd review', 'GTFOBins'],
            P('''Using a VM in your lab (never a shared or production machine), run the full checklist and produce the kind of table a real report would carry.'''),
            H3('1. Enumerate'),
            P('''Run every check in this chapter\'s table on the VM, from a low-privileged account you create for the purpose. Save each command\'s output.'''),
            H3('2. Deliberately introduce one path, and find it'),
            P('''As the VM\'s administrator, add one of the weaknesses from this chapter on purpose: a `NOPASSWD` sudo rule for a program on GTFOBins's list, or a writable directory placed early in a root cron job's PATH. Then, from the low-privileged account, re-run your checklist and confirm you would have found it.'''),
            H3('3. Fix it, and prove the fix'),
            P('''Apply the narrowest-privilege fix, and show the same checklist now reports nothing exploitable.'''),
            H3('4. Write the table'),
            P('''For every finding from step 1 and step 2 (even ones you judge low-risk): what it is, horizontal or vertical, the exact evidence, and the fix. Mark the one you introduced yourself as a control to show your checklist actually works.''')),
    H2("See it for real: privilege on your own Mac", "real"),
    P("These are the places an attacker looks for a way up, read from the inside."),
    SH("sudo -l"),
    SH("find /usr /bin /sbin -perm -4000 -type f 2>/dev/null | head"),
    SH("ls -l /Library/LaunchDaemons"),
    SH("ls /etc/sudoers.d"),
    P("What you may run as root, the programs that run with their owner's privileges whoever starts them (the SUID bit), the services that start as root and any extra `sudo` rules. Each is a question for the owner: why is this here?"),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Glossary and next steps', 'next'),
    P('''Next: [The Modern Attack Surface](#hack-modern) steps back from any one machine to the infrastructure most organisations actually run today: identity providers, cloud consoles, container registries and the software supply chain, where a single misconfigured permission can matter more than
    every technique in this chapter combined.'''),
]

terms = [
    ('privilege escalation', 'moving from the access you have to access you were not meant to have'),
    ('horizontal escalation', 'moving between accounts of similar privilege'),
    ('vertical escalation', 'moving to a more privileged account, typically root, SYSTEM or administrator'),
    ('SUID / SGID', 'file permission bits that make a program run with its owner\'s or group\'s privilege, regardless of who runs it'),
    ('capability (Linux)', 'a specific piece of root\'s power (such as changing UID) granted to a binary without granting all of root'),
    ('GTFOBins', 'a public catalogue of what ordinary Unix programs can be made to do when run with elevated privilege'),
    ('PATH hijacking', 'placing a malicious program earlier in a search path than the real one a privileged process calls by name'),
    ('post-exploitation', 'everything done with access once it is obtained: data of interest, lateral movement, persistence, cleanup'),
    ('lateral movement', 'using access to one machine, or a credential found on it, to reach others'),
    ('persistence', 'making access survive a reboot, a password change or a logout'),
    ('baseline', 'a saved, known-good snapshot of a configuration, used to spot what has changed'),
]

CHAPTER = chapter('hack-priv', 'Privilege Escalation',
                  'A read-only Linux enumeration checklist, sudo and SUID/SGID audits, PATH hijacking, a brief look at Windows equivalents, and local credential hunting, lateral movement and persistence on your own scope',
                  'hack-web', 100,
                  ['Tell horizontal and vertical privilege escalation apart and place a finding correctly',
                   'Read sudo, SUID/SGID, capability and cron configuration for the narrow set of entries that actually grant more privilege than intended',
                   'Explain why calling a command by bare name in a privileged script is a PATH-ordering risk, and find the hijack point in a given PATH',
                   'Recognise the Windows-specific versions of the same three weaknesses: unquoted paths, weak service permissions and stored credentials',
                   'Carry out credential hunting, lateral movement and persistence review only within an engagement\'s scope, and clean up afterward'],
                  blocks, terms, level='intermediate', part='hack', file='43h-10-priv.gm')
