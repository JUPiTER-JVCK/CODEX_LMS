from lib import *
from itp import *

# Field Projects P06. Chapter file 43p-4-itp-06-inventory.gm. Files: labs/itp/p06-inventory (inventory.yaml, compose.yaml, lsof -F output).
# Labs: itpkit (a), itpexposure, itpinventory (src/ws-9-itp-b.js). Facts: docs/itp-facts.md (Containers, Remote ports, Bonjour, Proxmox, Data panel).

PJ = 'p06-inventory'

blocks = [
    P('''[P05](#itp-decode) took apart what arrived in a mailbox. This project turns to what you expose.
    You cannot protect what you do not know is running. Most home labs and small offices grow one `docker run` and one “quick test server” at a time, and nobody ever writes down what listens where. Then a database turns out to have been reachable from the whole café Wi-Fi for a month.
    This project builds the list: every listening port on your own Mac and lab machines, what owns it, what address it is bound to, and therefore **who can reach it**. Then it compares that with what *should* be true, and the gaps are your findings.'''),
    about('the Containers panel (Docker, Podman or nerdctl; Compose groups; port chips)', 'Remote ports (Settings: Show listening ports, off by default)', 'Bonjour discovery (browse only)', 'the Data panel for YAML and JSON', 'Proxmox guests (optional)'),
    danger('**Scan only your own hosts.** Listing the sockets on your own machine (`lsof`, `ss`) asks your own kernel; nothing is sent anywhere. Port-scanning another machine sends packets to it: do that only to machines you own, and never to a network you do not run, such as an office, a hotel or a café.',
           'If you use the optional Proxmox step, use an API token with read-only rights (the PVEAuditor role) for this project.'),

    kit(PJ, 'A lab inventory to start from (<code>inventory.yaml</code>), a compose file with two risky port mappings, and the listening sockets of the lab Mac as <code>lsof -F</code> printed them.'),
    toolbox([
        ['List this Mac’s listening sockets', 'Remote ports: this Mac (runs `lsof -nP -iTCP -sTCP:LISTEN`, `netstat`, `ps`), refreshed every 5 s while open', '`lsof -nP -iTCP -sTCP:LISTEN`'],
        ['List a remote host’s', 'Remote ports on an SSH host: one BatchMode ssh running `ss -tlnp` (or netstat, or lsof)', '`ssh host ss -tlnp`'],
        ['See containers and their published ports', 'Containers panel; a port chip opens `http://localhost:<port>`; Inspect opens the JSON in the Data panel', '`docker ps --format …`, `docker inspect`'],
        ['Find services that announce themselves', 'Bonjour: `_ssh._tcp`, `_sftp-ssh._tcp`, `_rfb._tcp`, `_http._tcp`', '`dns-sd -B _ssh._tcp`'],
        ['See what an address is', 'Web Studio → Network → Host Lookup: address kind (loopback, private, CGNAT, link-local, public…)', '`ipconfig getifaddr en0`'],
        ['Keep the inventory', 'Data panel: YAML, JSON, TOML; JSONPath; convert between them', 'any editor, `yq`'],
        ['List Proxmox guests', 'Settings → Connections; Web Studio → Network → Proxmox: token, port 8006, guests from the API with addresses from the guest agent', '`pvesh get /nodes/<n>/qemu`'],
    ]),

    H2('Bind addresses: bound to what?', 'bind'),
    P('''A program that listens does so on an **address** and a port. The address decides who can connect, before any firewall or password is involved. [Ports and Sockets](#ports/sockets) has the same three cases under [Where a server listens](#ports/where-a-server-listens). That chapter shows a listener on `::` as `*:8000` on a `tcp6` line, and the glossary of this project says the same. The table below lists the three cases this project reads:'''),
    TABLE(['Bound to', 'lsof shows', 'Who can connect'], [
        ['the loopback address', '`127.0.0.1:5432`, `[::1]:5432`', 'programs on this machine. Binding here does not guarantee that containers cannot reach the service: Docker Desktop may forward `host.docker.internal` to it'],
        ['all addresses', '`*:8000`, `0.0.0.0:8000`, `[::]:8000`', 'anything that can reach any of the machine’s addresses: every network it is on'],
        ['one address', '`10.78.0.23:22`', 'anything that can reach that address (usually one network)'],
    ]),
    WIDGET('itpexposure'),
    P('''Two cases deserve a second look. Inside a container, `127.0.0.1` is the container itself, so a program there does not reach a host service by connecting to `127.0.0.1`. Binding the host service to `127.0.0.1` does not guarantee that containers cannot reach it: Docker Desktop may forward `host.docker.internal` to a service on the Mac’s loopback. And the **internet** reaches a home machine only if the router forwards the port to it, or if IPv6 gives it a public address, or if something asked the router to open a port (UPnP). Never assume the router is a wall.'''),
    CALLOUT('gotcha', 'Docker publishes on all interfaces',
            '`docker run -p 5432:5432` and `ports: ["5432:5432"]` in Compose mean **all host addresses**, and on Linux Docker writes its own firewall rules that bypass `ufw`. Write the address every time you mean less: `-p 127.0.0.1:5432:5432`. The lab’s `compose.yaml` does it right once (`admin`) and wrong twice (`db`, `web`).'),

    H2('From sockets to an inventory', 'inventory'),
    P('''`lsof` with `-F` prints one field per line, prefixed with a letter (`p` process ID, `c` command, `u` user, `f` file descriptor, `n` name), which is easy for a program to read and awkward for people. The lab reads the lab Mac’s output and asks you to decide, row by row, where each service *should* listen.'''),
    WIDGET('itpinventory', project=PJ),
    P('''The Python dev server on `*:8000` is the classic finding: `python3 -m http.server` binds to every address unless you add `--bind 127.0.0.1`, so a folder you meant to look at in your own browser is offered to the whole network. AirPlay Receiver (`ControlCenter` on 5000) is a system service: turn it off in System Settings if you do not use it, or accept it as LAN-only. Postgres is already right: loopback on both IPv4 and IPv6.'''),
    CALLOUT('mac', 'The same in iTERMiNAL',
            'Turn on **Show listening ports** (it is off by default) and open Remote ports. For this Mac it shows each socket with its process and a scope: “this machine only”, “all interfaces” or the address. For an SSH host it runs one `ss -tlnp` over BatchMode ssh. Secrets in command lines are masked. In the Containers panel, each published port is a chip: click it to open the service in the browser panel, or use its menu to open it in the HTTP client. Web Studio has the same list for this Mac under **Network → Sockets**, and **Host Lookup** tells you what kind of address you are looking at.'),

    H2('Proxmox: one more layer (optional)', 'proxmox'),
    P('''If your lab runs on Proxmox, a platform that runs virtual machines, the inventory has a third level: the host, its guests (VMs and containers), and what each guest listens on. iTERMiNAL’s Proxmox settings take an API token (ID and secret, kept in the keychain), connect on port 8006 and list guests with the addresses their guest agent reports. The guest agent is a small service inside the guest that reports those addresses. You enter the token under Settings → Connections and find the guests in Web Studio under **Network → Proxmox**. Because Proxmox uses a self-signed certificate by default, you either trust the system store or **pin** the leaf by its SHA-256 (Fetch Certificate, then Trust This Certificate) after you have compared the fingerprint on the host itself (`pvenode cert info`). That is P02’s lesson, used for real.'''),
    P('''For each guest, add an SSH host and list its sockets the same way. If you have no Proxmox, the `pve-1` entry in `inventory.yaml` shows what the rows would look like.'''),
    H2('Practice', 'practice'),

    PROJECT('itp-inventory-pr', 'What is listening, and who can reach it?', 'intermediate', 90, ['sockets', 'bind addresses', 'containers', 'inventory', 'YAML', 'reporting'],
            H3('1. Question and scope'),
            P('''“What listens on my machines, who can reach each one, and what should change?” Scope: your Mac, your lab containers, and any lab host you own. Nothing is scanned that you do not own.'''),
            H3('2. Collect from this Mac'),
            P('''Run `lsof -nP -iTCP -sTCP:LISTEN` and save the output with the date: `lsof -nP -iTCP -sTCP:LISTEN > listen-$(date +%F).txt`. Compare it with Remote ports. Add UDP: `lsof -nP -iUDP`.'''),
            H3('3. Containers'),
            P('''Start the compose project only on a network you control. In the lab folder, start it (`docker compose -f compose.yaml up -d`) and look at it in the Containers panel and in `docker ps --format '{{.Names}}\\t{{.Ports}}'`. Note which published ports are on `0.0.0.0`, then stop it with `docker compose -f compose.yaml down`.'''),
            H3('4. Other lab hosts'),
            P('''For each lab host you own, list its sockets over SSH (`ssh host 'ss -tlnp'`) or with Remote ports. Use Bonjour to find anything that announces itself that you had forgotten.'''),
            H3('5. Write the inventory'),
            P('''Extend `inventory.yaml` with what you found: host, address, port, process, bind, and **should**. Open it in the Data panel to check it parses, and query it: `$.hosts[*].services[?(@.bind=="*")]` lists everything on all interfaces.'''),
            H3('6. Fix one thing, and prove it'),
            P('''Pick one gap and fix it: change `5432:5432` to `127.0.0.1:5432:5432`, or restart the dev server with `--bind 127.0.0.1`. Show before and after with `lsof`.'''),
            H3('7. Report'),
            P('''The answer: how many listeners, how many open to more than they need, and the three to fix first. Each finding with its evidence line from `lsof` or `ss`, the risk, and the exact fix. Under “could not check”: the router’s port forwards and IPv6 firewall, unless you checked them.''')),

    EX('itp-inventory-ex1', 'Only the risky ones', 'terminal',
       'From `lsof`, print the command and address of every TCP listener bound to all interfaces.',
       "lsof -nP -iTCP -sTCP:LISTEN | awk 'NR>1 && ($9 ~ /^\\*:/ || $9 ~ /^\\[::\\]:/) {print $1, $9}' | sort -u",
       hints=['The NAME column is the ninth. `*:` and `[::]:` mean all addresses.'],
       why='A one-line audit you can run every week. Anything new in its output is a question to answer.'),
    EX('itp-inventory-ex2', 'Parse lsof -F in Python', 'py',
       'Turn this `lsof -F pcn` output into a list of `(command, name)` pairs and print the ones bound to all interfaces.',
       '''
       raw = "p412\\ncsshd\\nf3\\nn*:22\\np2210\\ncpostgres\\nf7\\nn127.0.0.1:5432\\nf8\\nn[::1]:5432\\np1904\\ncpython3\\nf3\\nn*:8000\\n"
       pairs, cmd = [], None
       for line in raw.splitlines():
           if line.startswith("c"):
               cmd = line[1:]
           elif line.startswith("n"):
               pairs.append((cmd, line[1:]))
       for c, n in pairs:
           if n.startswith("*:") or n.startswith("[::]:"):
               print(c, n)
       ''',
       starter='''
       raw = "p412\\ncsshd\\nf3\\nn*:22\\np2210\\ncpostgres\\nf7\\nn127.0.0.1:5432\\nf8\\nn[::1]:5432\\np1904\\ncpython3\\nf3\\nn*:8000\\n"
       pairs = []
       # each line starts with a letter: c is the command, n the address; one process can have several n lines
       for c, n in pairs:
           print(c, n)
       ''',
       check='''
       assert ("postgres", "[::1]:5432") in pairs, "Keep the command for every n line that follows it"
       assert len(pairs) == 4
       assert out.split() == ["sshd", "*:22", "python3", "*:8000"], "Print only the all-interfaces ones. Got: " + repr(out)
       ''',
       hints=['Remember the last `c` you saw; each `n` belongs to it.'],
       why='Machine-readable output is how an inventory stays current: a script can diff this week against last week.'),

    CHECK('itp-inventory-check', 'Check your understanding',
          Q('lsof shows `python3 … *:8000`. Who can connect?',
            [('Only this Mac', False), ('Anything that can reach any of this Mac’s addresses', True), ('Only the internet', False), ('Nobody until a firewall rule allows it', False)],
            '`*` means all addresses. With the macOS firewall off (the default), every network you are on can connect.'),
          Q('Compose says `ports: ["5432:5432"]`. How do you limit it to this machine?',
            [('Add a firewall rule', False), ('Write `127.0.0.1:5432:5432`', True), ('Use port 15432 instead', False), ('Set a strong Postgres password', False)],
            'Bind it where you mean it. A password and a firewall are good second lines, not the first.'),
          Q('A service on the host is bound to `127.0.0.1`. Can a container reach it at `127.0.0.1`?',
            [('Yes', False), ('No: inside the container, 127.0.0.1 is the container itself', True), ('Only with --privileged', False), ('Only for UDP', False)],
            'Containers reach the host through the bridge (on Docker Desktop, `host.docker.internal`).'),
          Q('Your home router does no port forwarding. Is a `*:22` service safe from the internet?',
            [('Always', False), ('Not necessarily: IPv6 can give the Mac a public address, and UPnP can open ports', True), ('Only if the firewall is on', False), ('Yes, because NAT is a firewall', False)],
            'NAT hides IPv4 by accident, not by design. Check IPv6 and UPnP before you rely on it.')),


    H2('See it for real: your own Mac', 'real'),
    SH('lsof -nP -iTCP -sTCP:LISTEN'),
    SH("docker ps --format '{{.Names}}\\t{{.Ports}}'"),
    SH('/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate'),
    SH('dns-sd -B _ssh._tcp local.   # Ctrl-C to stop'),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [P07: How do I reach the machine I cannot reach?](#itp-tunnels) is the other side of this project: getting to a service on purpose, through one well-guarded door. To look scanning from the outside up again, see [Scanning with Nmap](#nmap); for the checklist this inventory feeds, [Defending Your Mac and Servers](#defend).'''),]

terms = [
    ('all interfaces', 'binding to 0.0.0.0 or [::] (shown as *), so every address of the machine accepts connections'),
    ('port publishing', 'mapping a host port to a container port; Docker binds it to all host addresses unless told otherwise'),
    ('UPnP', 'a protocol that lets devices ask a home router to open ports, often enabled by default'),
    ('asset inventory', 'the written list of machines and services you run, kept current'),
]

CHAPTER = chapter('itp-inventory', 'P06: What Is Listening, and Who Can Reach It?',
                  'List every listening port on your own Mac, containers and lab hosts, read its bind address as a reach, compare what is with what should be, and fix the gaps; with an optional Proxmox layer',
                  'itp-decode', 90,
                  ['List a machine’s listening sockets with lsof or ss, locally and over SSH',
                   'Say who can reach a socket from its bind address, the firewall and the router',
                   'Find and fix container ports published on all interfaces',
                   'Keep an inventory in YAML with what should be true, and query it',
                   'Report exposure findings with the evidence line and the exact fix'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-06-inventory.gm', section=SECTION,
                  needs=['ports', 'containers', 'defend'],
                  summary=[
                      'The address a socket is bound to decides who can connect, before any firewall or password.',
                      'Docker publishes a port on all host addresses unless you write the address you mean.',
                      'An inventory lists what listens and what should. The gaps are the findings.',
                      'A home router that does no port forwarding is not a wall: IPv6 and UPnP can still make a service reachable.',
                  ])
