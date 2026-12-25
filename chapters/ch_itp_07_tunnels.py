from lib import *
from itp import *

# Field Projects P07. Chapter file 43p-4-itp-07-tunnels.gm. Files: labs/itp/p07-tunnels/ssh_config; the lab itself is docker/itp-lab.
# Labs: itpkit (a), itptunnel, itpagent (src/ws-9-itp-c.js). Facts: docs/itp-facts.md (SSH, tunnels, VNC, Proxmox).

PJ = 'p07-tunnels'

blocks = [
    P('''[P06](#itp-inventory) listed what was listening. This project is the other side: getting to a service on purpose.
    The database, the admin page and the old desktop you need are on a network you cannot reach from where you sit. Usually that is how it should be. One machine, the **bastion** (or jump host), is reachable over SSH, and everything else is reached *through* it. Do that well and you open exactly one door and leave no copies of your keys behind. Do it carelessly and you publish an internal service to a café's Wi-Fi, or hand your SSH agent to whoever has root on the bastion.
    This project builds a small lab with a bastion and two internal hosts. You reach a web page and a desktop that listen only on their own loopback addresses, and you can say, for every leg of the path, who is listening and what can be read.'''),
    about('SSH hosts with jump hosts (ProxyJump, up to 5)', 'local, remote and SOCKS forwards (always bound to 127.0.0.1, ports 1024 to 65535)', 'background tunnels (Settings → Connections)', 'agent forwarding choices (As in ~/.ssh/config, Never, Ask each time, Always)', 'the VNC viewer and “Go through” an SSH host'),
    danger('**Lab only.** Every tunnel in this project goes to the `itp-lab` containers on your own Mac. Tunnelling into a network you do not run can break its owner’s rules even when you have a login: ask first, in writing.',
           '**Publish on 127.0.0.1.** The lab is published on `127.0.0.1:2222` and every forward you make binds to `127.0.0.1`. Never write `0.0.0.0` or `*` in front of a forward, and never set `GatewayPorts yes`.',
           '**No agent forwarding to the bastion.** Use ProxyJump (`-J`). Never use `ssh -A` to a jump host, and never copy a private key onto one.'),

    kit(PJ, 'The <code>ssh_config</code> entries for the three lab hosts. The lab itself is <code>docker/itp-lab</code> in the book’s repository: <code>./lab.sh up</code>, then <code>./lab.sh verify</code>.'),
    toolbox([
        ['Reach a host through another', 'SSH host → Jump hosts (passed as `-o ProxyJump=a,b`, at most 5)', '`ssh -J itp-bastion itp-web`, or `ProxyJump` in `~/.ssh/config`'],
        ['Bring a remote port to your Mac', 'Forward → Local; bound to `127.0.0.1`, port 1024 to 65535', '`ssh -N -L 8088:127.0.0.1:80 itp-web`'],
        ['Offer a port on your Mac to the remote host', 'Forward → Remote', '`ssh -N -R 9000:127.0.0.1:3000 itp-web`'],
        ['Browse as if from the remote network', 'Forward → SOCKS5', '`ssh -N -D 1080 itp-bastion`'],
        ['Keep a tunnel without a terminal open', 'Settings → Connections → Background tunnels (needs key login; not restarted if the connection drops)', '`ssh -f -N -o ExitOnForwardFailure=yes …`, or a launchd job'],
        ['See a remote desktop', 'VNC viewer, with **Go through** an SSH host; or System app (Screen Sharing), the default', '`ssh -N -L 5901:127.0.0.1:5900 itp-vnc`, then `open vnc://127.0.0.1:5901`'],
        ['Decide about your agent', 'Agent forwarding: As in ~/.ssh/config / Never / Ask each time I connect / Always', '`ForwardAgent no` in `~/.ssh/config`'],
    ]),

    H2('The lab', 'lab'),
    ASCII('''
    your Mac                         edge 10.78.0.0/24        inner 10.79.0.0/24 (internal: no route out)
    ┌────────────────────┐           ┌──────────────────┐     ┌───────────────────────────────────┐
    │ ssh, browser,      │  :2222    │ itp-bastion      │     │ itp-web  10.79.0.20               │
    │ VNC viewer         │──────────>│ 10.78.0.10       │────>│   sshd :22, nginx on 127.0.0.1:80 │
    │ (127.0.0.1 only)   │  SSH      │ 10.79.0.10       │ SSH │ itp-vnc  10.79.0.21               │
    └────────────────────┘           │ sshd :22 only    │     │   sshd :22, VNC on 127.0.0.1:5900 │
                                     └──────────────────┘     └───────────────────────────────────┘
    '''),
    P('''Two details make the lab a good teacher. The internal network is a Docker `internal` network, so the internal hosts cannot call out. And the two services listen on their own host’s **loopback** only, so even the bastion cannot reach `10.79.0.20:80`. The only way to the page is an SSH connection to `itp-web` that asks *its* sshd to connect to *its* `127.0.0.1:80`. `./lab.sh verify` checks every one of these claims, including that the bastion refuses agent forwarding.'''),
    SH('cd docker/itp-lab && ./lab.sh up && ./lab.sh verify'),

    H2('Three kinds of forward', 'kinds'),
    P('''Every forward is a listener at one end and a connection at the other, with the SSH connection carrying the bytes in between. The question to ask each time: **where is the listener, and who can reach it?** [SSH tunnels](#ssh/tunnels) draws each of the three kinds.'''),
    TABLE(['Kind', 'Listener', 'Connects to', 'Used for'], [
        ['`-L [bind:]port:host:hostport`', 'your Mac', '`host:hostport`, as seen *from the SSH server*', 'a web page, a database or a desktop on the far side'],
        ['`-R [bind:]port:host:hostport`', 'the SSH server', '`host:hostport`, as seen *from your Mac*', 'letting a remote machine reach a service on your Mac'],
        ['`-D [bind:]port`', 'your Mac (a SOCKS5 proxy)', 'wherever each client asks, from the SSH server', 'browsing a whole internal network'],
    ]),
    WIDGET('itptunnel'),
    P('''Notice the last leg in each picture. Inside SSH the bytes are encrypted; after the SSH server hands them on, they are whatever the protocol is. For `-L 8088:127.0.0.1:80` that leg never leaves `itp-web`, which is ideal. For `-L 8088:10.79.0.30:80` it would cross the internal network in plain HTTP, which may be fine on a network you trust, and is worth knowing either way.'''),
    CALLOUT('gotcha', '“localhost” is relative',
            'In `-L 8088:127.0.0.1:80 itp-web`, `127.0.0.1` means **itp-web’s** loopback, because the far end of the forward is opened by itp-web’s sshd. In `-R 9000:127.0.0.1:3000`, it means **your Mac’s** loopback. Most tunnel confusion is this one fact.'),

    H2('Jump hosts and your keys', 'jump'),
    P('''There are three ways to get from your Mac to `itp-web` through the bastion. Only one of them leaves nothing behind on the bastion.'''),
    WIDGET('itpagent'),
    P('''With **ProxyJump**, your Mac asks the bastion for a plain TCP connection to `10.79.0.20:22` (a `direct-tcpip` channel) and then runs a second, complete SSH session *through* it. The bastion relays encrypted bytes. It never sees your key, your agent or what you type on `itp-web`. It does see that you connected, when, and which address you asked for; its sshd logs each login with the key’s fingerprint (`./lab.sh logs bastion`). Agent forwarding, which [Remote Access with SSH](#ssh/config) explains, is the other tool: it would lend the bastion your agent.'''),
    CALLOUT('mac', 'The same in iTERMiNAL',
            'An SSH host’s **Jump hosts** list becomes `-o ProxyJump=a,b` (up to five; not for Mosh). **Agent forwarding** has four choices: *As in ~/.ssh/config*, *Never* (`ForwardAgent=no`), *Ask each time I connect* (the sheet’s default button is **Don’t Forward**) and *Always* (`-A`). For this project, set the bastion to **Never**. Every forward the app makes is bound to `127.0.0.1`, so the café mistake is not possible from its Forward sheet.'),

    H2('VNC: a desktop through the tunnel', 'vnc'),
    P('''VNC (the RFB protocol) is old and simple. With the usual “VNC authentication”, the server sends a 16-byte challenge that the viewer encrypts with DES, using the password **cut to 8 bytes** as the key. After that, the screen and your keystrokes travel unencrypted. That is acceptable on a loopback address and nowhere else, which is why `itp-vnc` listens on its own `127.0.0.1:5900` and you reach it with a forward:'''),
    SH('ssh -N -L 5901:127.0.0.1:5900 itp-vnc     # then: open vnc://127.0.0.1:5901   (password: itp-lab1)'),
    P('''iTERMiNAL’s viewer says the same thing when you connect directly: *“This connection is not encrypted, and a VNC password protects little on a network others can watch: use “Go through” an SSH host …”*. Choose **Go through → SSH: itp-vnc** and it builds the forward for you. The default **Open with** is the System app (Screen Sharing); the built-in viewer speaks RFB 3.3, 3.7 and 3.8 with no security or VNC authentication.'''),

    H2('Tunnels that outlive the terminal', 'background'),
    P('''A forward that you need every day belongs in configuration, not in your shell history. Plain SSH gives you `LocalForward` in `~/.ssh/config` (the lab’s `itp-web` entry opens `8088` every time you connect) and `ssh -f -N -o ExitOnForwardFailure=yes`, which goes to the background and exits at once if the port is taken, instead of carrying on without the forward.'''),
    P('''iTERMiNAL’s **Background tunnels** (Settings → Connections) keep a named tunnel, the host it goes through, its kind, and whether to **Start when iTERMiNAL opens**. They need key login, because nobody is there to type a password. When a connection drops they are **not** restarted: the row says *“The connection ended. Start it again to reopen it.”* That is a deliberate choice. A tunnel that quietly reconnects forever is one nobody remembers is open. For an overview, open Web Studio: **Network** lists the saved hosts under SSH and the tunnels under Tunnels.'''),
    weak('This lab gives every host one user (`lab`) and one key, and prints the VNC password in its README. The host keys are made when each image is built, so `./lab.sh reset` gives you the “REMOTE HOST IDENTIFICATION HAS CHANGED” warning, which on any real host means *stop and find out why*.',
         'On real systems: a key per person and per device, removed when the person leaves; `AllowTcpForwarding` limited to the people who need it (`PermitOpen` can limit where forwards may go); a VNC server that is never on a network address at all; and host keys checked against a known fingerprint the first time, not just accepted.'),
    H2('Practice', 'practice'),

    PROJECT('itp-tunnels-pr', 'Reach the internal box, and prove nothing else opened', 'intermediate', 90, ['SSH', 'ProxyJump', 'port forwarding', 'VNC', 'least exposure', 'reporting'],
            H3('1. Question and scope'),
            P('''“How do I reach the web page on itp-web and the desktop on itp-vnc from my Mac, and what did each step expose?” Scope: the `itp-lab` containers. Nothing else.'''),
            H3('2. Build and verify the lab'),
            P('''`./lab.sh up`, then `./lab.sh verify`. Save the verify output: it is your “before” evidence that only `127.0.0.1:2222` is published.'''),
            H3('3. The first hop'),
            P('''Add the lab hosts from `ssh_config` to `~/.ssh/config`. `ssh itp-bastion`: compare the host key fingerprint it shows with `./lab.sh ssh itp-bastion ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` before you answer yes. From the bastion, try `wget -T 3 -qO- http://10.79.0.20/` and explain the “Connection refused”.'''),
            H3('4. The web page'),
            P('''`ssh itp-web` (ProxyJump plus LocalForward 8088), then open `http://127.0.0.1:8088/`. Show with `lsof -nP -iTCP:8088 -sTCP:LISTEN` that the listener is on `127.0.0.1`. Repeat with iTERMiNAL’s Forward sheet if you use it.'''),
            H3('5. The desktop'),
            P('''Forward `5901` to itp-vnc’s `127.0.0.1:5900` and connect a viewer. Then try connecting to `10.79.0.21:5900` directly (it will fail for two reasons: write both down).'''),
            H3('6. The agent'),
            P('''Run `ssh -A itp-bastion 'echo $SSH_AUTH_SOCK'` and explain the empty answer (`AllowAgentForwarding no`). Set `ForwardAgent no` for the bastion in your own config anyway: two locks are better than one.'''),
            H3('7. Report'),
            P('''A diagram of the path with every listener and its address; one line per leg saying what is encrypted; the commands you would give a colleague; and a “could not check” line for anything you assumed (for example, who else has root on a real bastion).''')),

    EX('itp-tunnels-ex1', 'A tunnel that fails loudly', 'terminal',
       'Open a background tunnel from `127.0.0.1:8088` on your Mac to port 80 on itp-web’s own loopback. It must exit at once if 8088 is taken, and notice a dead connection within about a minute.',
       'ssh -f -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 127.0.0.1:8088:127.0.0.1:80 itp-web',
       hints=['`-f` goes to the background after login; `-N` runs no remote command.', 'Write the bind address yourself so nobody has to remember the default.'],
       why='This is the command iTERMiNAL builds for an ad-hoc tunnel when there is no shared connection to reuse: `ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30`.'),
    EX('itp-tunnels-ex2', 'Who can reach this forward?', 'py',
       'For each `-L` spec, decide whether the listener is on loopback only (`"loopback"`) or on every address (`"all"`). With no bind address, ssh uses loopback (with GatewayPorts at its default, no). An empty bind address or `*` means all addresses, and so does `0.0.0.0`.',
       '''
       specs = ["8088:127.0.0.1:80", "0.0.0.0:8088:127.0.0.1:80", "*:5901:127.0.0.1:5900",
                "localhost:9000:db.test:5432", ":8080:10.79.0.20:80", "127.0.0.1:15432:127.0.0.1:5432"]

       def reach(spec):
           parts = spec.split(":")
           if len(parts) == 3:
               return "loopback"
           bind = parts[0]
           if bind in ("", "*", "0.0.0.0"):
               return "all"
           if bind in ("localhost", "127.0.0.1"):
               return "loopback"
           return "one address"

       result = [reach(s) for s in specs]
       print(result)
       ''',
       starter='''
       specs = ["8088:127.0.0.1:80", "0.0.0.0:8088:127.0.0.1:80", "*:5901:127.0.0.1:5900",
                "localhost:9000:db.test:5432", ":8080:10.79.0.20:80", "127.0.0.1:15432:127.0.0.1:5432"]

       def reach(spec):
           # three fields: no bind address; four fields: the first is the bind address
           return "loopback"

       result = [reach(s) for s in specs]
       print(result)
       ''',
       check='''
       assert result == ["loopback", "all", "all", "loopback", "all", "loopback"], "Got " + repr(result)
       ''',
       hints=['Count the fields after splitting on `:`.', 'An empty string before the first colon is an empty bind address.'],
       why='A review of someone’s `~/.ssh/config` or a script comes down to this question for every forward.'),

    CHECK('itp-tunnels-check', 'Check your understanding',
          Q('`ssh -L 8088:127.0.0.1:80 itp-web`. Whose 127.0.0.1 is the page on?',
            [('Your Mac’s', False), ('itp-web’s', True), ('The bastion’s', False), ('Any of them', False)],
            'The far end of a -L forward is opened by the SSH server you connected to, so 127.0.0.1 is its own loopback.'),
          Q('Why is ProxyJump safer than `ssh -A` to the bastion?',
            [('It is faster', False), ('The bastion only relays encrypted bytes; it never gets a socket to your agent', True), ('It encrypts twice, so it cannot be broken', False), ('It hides which host you connect to', False)],
            'With -A, root on the bastion can use your agent to log in anywhere your keys open while you stay connected.'),
          Q('Why does itp-vnc listen on 127.0.0.1 only?',
            [('VNC cannot use other addresses', False), ('RFB sends the screen and keystrokes unencrypted, and the password is cut to 8 bytes', True), ('To save memory', False), ('Docker requires it', False)],
            'Loopback plus an SSH forward gives you SSH’s encryption and SSH’s login in front of VNC.'),
          Q('A background tunnel’s connection drops. What does iTERMiNAL do?',
            [('Restarts it forever', False), ('Restarts it six times', False), ('Leaves it stopped and says so, until you start it again', True), ('Deletes it', False)],
            '“The connection ended. Start it again to reopen it.” Auto-reconnect, which is off by default, is for terminal sessions, not saved tunnels.')),


    H2('See it for real', 'real'),
    SH('ssh -G itp-web | grep -iE "^(proxyjump|forwardagent|localforward) "   # what ssh will actually do'),
    SH('lsof -nP -iTCP -sTCP:LISTEN | grep -E ":(8088|5901) "'),
    SH('./lab.sh logs bastion     # “Accepted publickey for lab … ED25519 SHA256:…” for every hop'),
    SH('./lab.sh down'),

    H2('Key terms and what comes next', 'next'),
    P('''To look SSH up again, see [Remote Access with SSH](#ssh); for VPNs and other tunnels, [VPNs and Tunnels](#vpn); for what an attacker does with a foothold on a bastion, [SSH, Attack, Pivot, Defend](#hack-ssh). Next: [P08: Make the terminal do the boring part](#itp-api) drives iTERMiNAL itself from a script.'''),]

terms = [
    ('ProxyJump', 'an SSH option that reaches a host through another by relaying a second SSH session through the first'),
    ('GatewayPorts', 'the sshd setting that decides whether remote forwards may listen on addresses other than loopback'),
    ('RFB', 'the remote framebuffer protocol that VNC speaks; unencrypted unless carried inside something else'),
]

CHAPTER = chapter('itp-tunnels', 'P07: How Do I Reach the Machine I Cannot Reach?',
                  'Build a bastion lab, reach a web page and a desktop that listen only on internal loopback addresses through SSH forwards and ProxyJump, and account for every listener and every leg',
                  'itp-inventory', 90,
                  ['Say for -L, -R and -D where the listener is, who can reach it, and where the connection is opened',
                   'Reach a host through a bastion with ProxyJump, and explain why agent forwarding is the wrong tool',
                   'Keep every forward on 127.0.0.1 and prove it with lsof',
                   'Carry VNC inside SSH, and say what VNC alone exposes',
                   'Run a tunnel that fails loudly, and know what a background tunnel does when the connection drops'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-07-tunnels.gm', section=SECTION,
                  needs=['ssh', 'containers', 'hack-ssh'],
                  summary=[
                      'Every forward is a listener at one end and a connection at the other. Ask where the listener is, and who can reach it.',
                      'ProxyJump leaves the bastion relaying encrypted bytes. Agent forwarding would lend it your agent.',
                      'VNC sends the screen and keystrokes unencrypted. Reach it through SSH, on loopback.',
                      'A tunnel that fails loudly is safer than one that quietly carries on without the forward.',
                  ])
