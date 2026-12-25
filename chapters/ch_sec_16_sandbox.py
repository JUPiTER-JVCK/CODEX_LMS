from more import *

blocks = [
    P('[Memory Safety](#sec-memory) ended with the lesson of threat modelling: assume that something will break, and make sure it does not take everything else with it. Your web server has just been taken over. The attacker can now do everything the server could do. How bad that is was decided long ago, by whoever installed it. If the server ran as the administrator, the whole machine is lost. If it ran in a box with three small holes, the attacker sits in that box, looks at three small holes, and is probably disappointed. This chapter is about building such boxes on Linux and macOS.'),
    H2('What does this program really need?', 'need'),
    P('Every sandbox starts with that question. Write the answer down for a small web server: read the files in one folder, write one log, accept connections on port 443, use some memory. That is all. It never needs to start another program, read your SSH keys, load a kernel module or change the clock. An attacker needs all of these.'),
    TABLE(['Layer', 'Limits', 'A tool on Linux', 'On macOS'], [
        ['User and file rights', 'which files', 'a user of its own, `chmod`', 'the same'],
        ['Pieces of root', 'which privileges', 'capabilities', 'entitlements'],
        ['System calls', 'which requests to the kernel', 'seccomp', 'sandbox profile'],
        ['What it can see', 'files, processes, network', 'namespaces (the walls a container is made of), that is, containers', 'App Sandbox container'],
        ['How much it can use', 'CPU, memory, processes', 'cgroups', 'launchd limits'],
        ['Where it can connect', 'network destinations', 'firewall, network namespace', 'network entitlements'],
    ]),
    H2('Linux capabilities: root in forty pieces', 'capabilities'),
    P('In the old Unix world there were two kinds of processes: root, who may do everything, and all others. A server that wants port 80 needs one privilege of root and used to get all of them. Linux has cut root into about forty **capabilities**. Give the server `CAP_NET_BIND_SERVICE` and nothing else.'),
    LAB('capabilities', 'The server has been broken into. Take capabilities away one at a time until the attacker’s wish list fails and the page is still delivered.'),
    P('One of them, `CAP_SYS_ADMIN`, contains so many powers that it is nearly root again. If a manual asks you to grant it “to make it work”, look for another way.'),
    H2('Seccomp: which questions may it ask the kernel?', 'seccomp'),
    P('Whatever a program does to the outside world goes through a system call. There are several hundred. A typical server uses about fifty. **Seccomp** lets a process give up the rest, for good, before it touches the first byte from a stranger.'),
    LAB('seccomp', 'Write the shortest list with which the program still works. Then let the exploit run into the wall. Leave out one call too many and see how the program itself dies.'),
    EX('secbox-ex-profile', 'Learn a profile', 'py',
       'You recorded what a program does in normal use: a list of system call names for each test run. Write `profile(runs, dangerous)`. Return `(allow, review)`: `allow` is the sorted list of calls seen in at least one run and not in `dangerous`, `review` the sorted list of calls that were seen and are dangerous. Then write `verdict(call, allow)`, which returns `"allow"` or `"kill"`.',
       '''
       def profile(runs, dangerous):
           seen = {call for run in runs for call in run}
           return sorted(seen - set(dangerous)), sorted(seen & set(dangerous))

       def verdict(call, allow):
           return "allow" if call in allow else "kill"
       ''',
       hints=['Sets make this short: union of all runs, then difference and intersection.', 'A call nobody thought of must be refused.'],
       starter='def profile(runs, dangerous):\n    return sorted(set(runs[0])), []\n\ndef verdict(call, allow):\n    return "allow"',
       check='a, r = profile([["read","write"],["read","openat","ptrace"]], {"ptrace","mount"})\nassert a == ["openat","read","write"] and r == ["ptrace"]\nassert verdict("read", a) == "allow" and verdict("execve", a) == "kill"\nassert profile([], {"x"}) == ([], [])',
       why='A list of what is needed is short and stops things nobody thought of. The dangerous calls that a program really uses are not allowed automatically. They are shown to a person, because they are the ones that decide whether the sandbox is worth anything.'),
    P('The weakness of learned profiles is obvious: what the tests did not do is forbidden, including the error handling that runs once a year. Run a new profile in logging mode for a while before you let it kill.'),
    H2('eBPF: programs that run inside the kernel', 'ebpf'),
    P('Sometimes you want the opposite: to put a small program **into** the kernel, in order to count packets, watch system calls or drop an attack before it costs anything. Loading arbitrary code there would be madness. **eBPF** allows it because a checker first proves that the program ends, stays within its memory and calls only permitted functions.'),
    LAB('ebpf', 'Load the filter that drops the flood. Then remove the bounds check and read why the kernel refuses it.'),
    P('Many modern security tools are built on this: they see every program start and every connection, from a place the attacker’s program cannot reach. An attacker with enough privileges can load eBPF programs too, so the right to do so belongs on the list of dangerous capabilities.'),
    H2('Containers are a wall, not a safe', 'containers'),
    P('A [container](#containers) combines the layers above into a convenient package. All containers on a machine share one kernel, though. A hole in the kernel is a hole in every wall. For code from strangers, use a virtual machine, or a runtime that puts a small one round each container.'),
    TABLE(['Setting', 'Effect'], [
        ['`--user 10001`', 'not root, not even inside'],
        ['`--cap-drop ALL --cap-add NET_BIND_SERVICE`', 'one privilege instead of fourteen'],
        ['`--read-only --tmpfs /tmp`', 'the attacker cannot leave anything behind'],
        ['`--security-opt no-new-privileges`', 'programs with the setuid bit give nothing extra'],
        ['`--memory 256m --pids-limit 100`', 'no memory bombs, no fork bombs (a program that starts copies of itself until the machine stops)'],
        ['`--network none`', 'nothing in, nothing out, for jobs that only compute'],
        ['never `--privileged`, never mount `/var/run/docker.sock`', 'both hand over the host'],
    ]),
    H2('A service in a box: systemd', 'systemd'),
    P('You do not need containers for this. On nearly every Linux server, `systemd` starts the services and can put each into a box with a few lines.'),
    FILE('/etc/systemd/system/notes.service.d/box.conf', '''
    [Service]
    DynamicUser=yes
    StateDirectory=notes
    ProtectSystem=strict
    ProtectHome=yes
    PrivateTmp=yes
    PrivateDevices=yes
    NoNewPrivileges=yes
    CapabilityBoundingSet=
    RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
    SystemCallFilter=@system-service
    SystemCallErrorNumber=EPERM
    MemoryMax=300M
    TasksMax=64
    '''),
    SH('''
    systemctl daemon-reload && systemctl restart notes
    systemd-analyze security notes          # a score from 10 (open) to 0 (tight), with one line per setting
    '''),
    P('Read the list from top to bottom as a sentence: this service has a user of its own, one folder to write to, sees no home folders and no devices, can never gain rights, speaks only network and local sockets, uses ordinary system calls, and may not eat the machine. systemd can also open the listening socket itself and hand it to the service, so the service never needs the capability to bind a privileged port.'),
    H2('Privilege separation: give up your rights yourself', 'self'),
    P('The best moment to close a door is known only to the program: after it has opened its files, and before it reads the first byte from a stranger. Browsers work like this. A careful main process holds the rights. The process that decodes pictures and runs scripts, where nearly all holes are found, has almost none and must ask. Attackers then need two holes instead of one.'),
    RUN('''
    # a guard that hands out only what was agreed, and can be tightened but never loosened
    class Box:
        def __init__(self, allowed):
            self._allowed = frozenset(allowed)
        def restrict(self, keep):
            self._allowed &= frozenset(keep)
        def do(self, what):
            if what not in self._allowed:
                raise PermissionError(what)
            return f"done: {what}"

    box = Box({"open config", "listen 443", "read site", "write log"})
    print(box.do("open config"))
    print(box.do("listen 443"))
    box.restrict({"read site", "write log", "start shell"})        # asking for more does not help
    print(box.do("read site"))
    for wish in ["open config", "start shell"]:
        try:
            box.do(wish)
        except PermissionError as refused:
            print("refused:", refused)
    '''),
    P('Linux offers this as **Landlock**, OpenBSD as `pledge` and `unveil`. The pattern is the same everywhere: rights can only shrink.'),
    H2('The App Sandbox: on your Mac', 'macos'),
    P('Applications from the App Store must run in the App Sandbox: a private folder, and everything else only by permission in the form of **entitlements**. Outside the store the sandbox is voluntary. You can look at what any application asks for.'),
    SH('''
    codesign -d --entitlements - --xml /System/Applications/Calculator.app 2>/dev/null | plutil -p -
    '''),
    P('Look for `com.apple.security.app-sandbox`, and for what is allowed besides. On top of this, macOS asks you before a program may read your photos, contacts or the whole disk. Those switches are in System Settings under Privacy & Security. Go through the list once a year. *Full Disk Access* should contain very few names, and a terminal in that list passes the right on to everything started from it.'),
    H2('Practice', 'practice'),
    CHECK('secbox-check', 'Check your understanding',
          Q('A web server needs port 443. What do you give it?', [('One capability, or a socket opened for it by systemd', True), ('Root', False), ('CAP_SYS_ADMIN', False)], 'Give exactly the missing right.'),
          Q('Why is a container not enough for running code from strangers?', [('All containers share the kernel of the host', True), ('Containers have no memory limit', False)], 'One kernel bug opens all of them. Use a virtual machine for hostile code.'),
          Q('When should a program give up its rights?', [('After opening what it needs and before reading foreign data', True), ('When it ends', False)], 'From then on a takeover gains very little.'),
          Q('A tool asks you to mount `/var/run/docker.sock` into its container. What does it get?', [('Control over the whole host', True), ('Read access to logs', False)], 'Whoever controls Docker can start a container that mounts the host’s disk.')),
    PROJECT('secbox-project', 'Box in a small service', 'intermediate', 75, ['Linux', 'systemd', 'least privilege'],
            H3('Start with an open service'), P('On a Linux machine or in a virtual machine, run a small web server as a systemd service. Note the score of `systemd-analyze security`.'),
            H3('Tighten step by step'), P('Add one setting from the file above at a time, restart, and test that it still works. If something breaks, `journalctl -u notes` tells you which call or path was refused.'),
            H3('Play the attacker'), P('Give the service a page that runs a command you type, only on this machine, and try to read `/etc/shadow`, write to `/usr`, open an outgoing connection and start a shell. Write down which setting stopped each attempt. Then remove the page.')),
    H2('See it for real: watch a program ask', 'real'),
    SH('''
    # Linux: every system call of one command, counted
    strace -c -f curl -s https://example.com -o /dev/null
    '''),
    P('Count the different names in the last column. That list, plus a safety margin, is a seccomp profile. The [Docker documentation](https://docs.docker.com/engine/security/seccomp/) shows the one that containers get by default, and `man systemd.exec` explains every line of the file above.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [The Software Supply Chain](#sec-supply). What if the program was malicious before you installed it?'),
]

CHAPTER = chapter('sec-sandbox', 'Sandboxes: Make a Break-In Boring',
                  'Take away everything a program does not need, so that taking it over is worth little.', 'sec-memory', 45,
                  ['List what a program really needs', 'Drop capabilities and filter system calls', 'Harden a service with systemd or a container', 'Read the entitlements of a Mac application'],
                  blocks, [('sandbox', 'an environment in which a program can do only what was granted'),
                           ('capability (Linux)', "one of about forty separate pieces of root's power on Linux (such as changing UID), which a program can be given without all of root"),
                           ('seccomp', 'a filter for the system calls a process may make'),
                           ('eBPF', 'small checked programs that run inside the Linux kernel'),
                           ('entitlement', 'a permission built into the signature of an application on Apple systems'),
                           ('privilege separation', 'splitting a program so that the exposed part has few rights')],
                  part='sec', file='42.08-sandbox.gm',
                  needs=['os-internals', 'containers', 'servers'],
                  summary=[
                      'A sandbox starts by listing what a program really needs, then taking everything else away.',
                      'Linux capabilities cut root into about forty pieces. Give a server the one privilege it needs, not all of root.',
                      'Seccomp lets a process give up system calls it will not use. eBPF puts a checked program into the kernel, the other way round.',
                      'Containers share one kernel, so a hole in the kernel is a hole in every wall. systemd can put a service in a box without a container.',
                      'Privilege separation gives up rights after the program has opened what it needs and before it reads a stranger’s first byte.',
                  ])
