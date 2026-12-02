# Ethical Hacking lab (Docker)

A real, isolated lab for the Ethical Hacking course: one attacker toolbox and four deliberately vulnerable targets on a network that has no route out. It matches the lab the course describes in *Rules, Law and Your Lab* (a `10.77.0.0/24` network, web targets published on `127.0.0.1` only).

**Everything here is vulnerable on purpose. Never run it on a shared network, never publish its ports on anything but `127.0.0.1`, and never point the attacker container at a system that is not one of the four targets.**

## Start

Needs Docker Desktop, OrbStack or Colima (`brew install colima docker docker-compose`).

    cd docker/ethical-lab
    ./lab.sh up        # builds and starts everything (the first run downloads a few hundred MB)
    ./lab.sh verify    # proves the lab is isolated and every target answers
    ./lab.sh shell     # a shell in the attacker container

`./lab.sh help` lists the rest: `logs`, `status`, `reset` (back to a clean state), `down`, `destroy`.

## The network

| Address | Name | What it is | Chapters |
|---|---|---|---|
| `10.77.0.10` | `attacker` | Ubuntu with nmap, dig, whois, curl, nc, ssh, tcpdump, tshark, hydra, sqlmap, nikto, dsniff, and wordlists in `/usr/share/lab-wordlists/` | all |
| `10.77.0.20` | `juice` | OWASP Juice Shop, port 3000 | 9, 11 |
| `10.77.0.21` | `dvwa` | Damn Vulnerable Web Application, port 80 | 9 |
| `10.77.0.22` | `ssh-target` | a weak SSH server with privilege-escalation mistakes, port 22 | 4, 7, 10, 12 |
| `10.77.0.23` | `dns-target` | authoritative DNS for `lab.test`, zone transfers allowed, port 53 | 2, 3, 4 |

Names resolve inside the lab (`juice`, `dvwa`, `ssh-target`, `dns-target`). From your Mac, the web targets are at <http://127.0.0.1:3000> (Juice Shop) and <http://127.0.0.1:8081> (DVWA; log in as `admin` / `password`, then use **Create / Reset Database**). Nothing else is reachable from outside, and the attacker and the targets cannot reach your network or the internet (`./lab.sh verify` checks both).

## Things to try

Run these inside `./lab.sh shell`.

**Recon and DNS (chapters 2 to 4)**

    nmap -sn 10.77.0.0/24
    nmap -sV 10.77.0.20-23
    dig axfr lab.test @10.77.0.23        # the same records as ~/lab/sec/zone.txt in the practice terminal
    dig +short _dmarc.lab.test TXT @10.77.0.23
    nc -v 10.77.0.22 22                   # read the banner

**SSH: brute force, spray and read it from the logs (chapter 7)**

    hydra -L /usr/share/lab-wordlists/users.txt -p password123 ssh://10.77.0.22 -t 4     # spray one password
    hydra -l deploy -P /usr/share/lab-wordlists/passwords.txt ssh://10.77.0.22 -t 4      # brute force one user

On your Mac, `./lab.sh logs ssh-target` shows every failed and accepted attempt: this is the evidence the chapter teaches you to read.

**Privilege escalation (chapter 10)**: log in as `deploy` with the weak password, then find the two mistakes.

    ssh deploy@10.77.0.22                 # password: password123
    find / -perm -4000 -type f 2>/dev/null   # a set-user-ID find
    ls -l /opt/backup.sh                  # writable by everyone, run by root's cron every minute
    cat /home/deploy/notes.txt

The goal is `/root/flag.txt`. The set-user-ID `find` is one way and the backup script is another; both are documented in GTFOBins and in the chapter.

**Web (chapter 9)**: browse Juice Shop and DVWA from your Mac with your browser's developer tools, or from the attacker with `curl`, `nikto` and `sqlmap`.

**Spoofing (chapter 8)**: the containers share one Ethernet segment, so ARP behaves as it does on a real LAN. `ip neigh` shows the table; `arpspoof` (from `dsniff`) works only between lab containers.

## Reset, clean up and what is stored

* `./lab.sh reset` destroys every container and volume and rebuilds, so a damaged target returns to its starting state. It also clears your notes.
* Your notes live in a Docker volume mounted at `~/engagement` in the attacker (with `scope`, `recon`, `evidence` and `report` folders, as in the chapter). `./lab.sh down` keeps them.
* `./lab.sh destroy` removes everything, including the images built here.

## How it is kept safe

* The `lab` network is an internal Docker network: no route to the internet or your own network.
* The only container on both networks is `portal`, an nginx that forwards two TCP ports. It is published on `127.0.0.1` only, so other devices cannot reach it even when `ufw` or the macOS firewall is off.
* The attacker has `NET_RAW` and `NET_ADMIN` so that `tcpdump`, `nmap -sS` and `arpspoof` work; those capabilities apply only inside its container and the isolated network.
* The targets hold no real data. The passwords in this repository are public: do not reuse them anywhere.

## Troubleshooting

* **Port already in use** (`3000` or `8081`): stop what is using it (`lsof -nP -iTCP:3000 -sTCP:LISTEN`) or change the left side of the `ports:` lines in `compose.yaml`.
* **DVWA is slow or exits on Apple Silicon**: the image is amd64 only and runs under emulation. Give Docker more memory, or skip DVWA (`docker compose stop dvwa`) and use Juice Shop.
* **`verify` says a target does not answer**: wait 20 seconds, the web targets take a moment to start, and run it again. `./lab.sh logs juice` shows why if it stays down.
* **Juice Shop image tag**: `compose.yaml` uses the latest `bkimminich/juice-shop`; pin a tag if you need identical challenges across a class.
