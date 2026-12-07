# Field Projects tunnel lab (Docker)

The lab for **P07 · Reach the internal box: jump hosts, tunnels and a desktop** in the Field Projects section. It has three small Alpine hosts:

- **A bastion.** It is the only host your Mac can reach, at SSH `127.0.0.1:2222`.
- **Two internal hosts.** Only the bastion can reach them.
- **One service on each internal host.** Each listens on that host's own loopback, so a tunnel is the only way to reach it.

**Rules for this lab:**

- It is for your own Mac only.
- Docker publishes the bastion on `127.0.0.1` and nowhere else.
- Never change that line in `compose.yaml` to `0.0.0.0`.
- The lab key is for this lab only. Never put it in `authorized_keys` anywhere else.

## Start

You need Docker Desktop, OrbStack or Colima (`brew install colima docker docker-compose`) and the `ssh` that ships with macOS.

    cd docker/itp-lab
    ./lab.sh up        # makes ~/lab/itp/keys/itp_lab_ed25519 if missing, then builds and starts the three hosts
    ./lab.sh verify    # proves loopback-only publishing, key login, ProxyJump, a working -L tunnel, no internet, no agent forwarding

Then copy the hosts from `labs/itp/p07-tunnels/ssh_config` into your `~/.ssh/config` (or use `ssh -F` with that file) and run:

    ssh itp-bastion                                  # the first hop
    ssh itp-web                                      # ProxyJump through the bastion; also opens LocalForward 8088
    open http://127.0.0.1:8088/                      # the internal page, through the tunnel
    ssh -N -L 5901:127.0.0.1:5900 itp-vnc            # then connect a VNC viewer to 127.0.0.1:5901

`./lab.sh help` lists the other commands: `ssh`, `logs`, `status`, `reset`, `down` and `destroy`.

## The network

| Address | Name | What it is |
|---|---|---|
| `127.0.0.1:2222` on your Mac → `10.78.0.10` / `10.79.0.10` | `itp-bastion` | sshd only. It has key login, `AllowTcpForwarding yes` and `AllowAgentForwarding no`. |
| `10.79.0.20` | `itp-web` | sshd, plus nginx on **its own** `127.0.0.1:80` |
| `10.79.0.21` | `itp-vnc` | sshd, plus an X desktop served by x11vnc on **its own** `127.0.0.1:5900` |

- **`10.79.0.0/24` (`inner`) is a Docker `internal` network.** It has no route to your network or to the internet.
- **`10.78.0.0/24` (`edge`) exists only so Docker can publish the bastion's port.**
- **Every host uses one login:** user `lab`, key only, with passwords switched off.
- **The VNC password is `itp-lab1`.** It is a lab value. VNC passwords are cut to 8 bytes, and the RFB session itself is not encrypted, so the server listens on loopback and you reach it only through SSH.

## What this lab deliberately makes weak

These choices keep the lab small. On real systems, do the opposite.

- **One key and one user for every host.** On real systems, use a key per person, revoke keys when people leave, and use separate accounts.
- **The VNC password is printed here.** It protects nothing on its own. The tunnel is the protection.
- **The host keys are made when each image is built.** `./lab.sh reset` rebuilds the hosts, so you will see the "host key changed" warning that you should take seriously everywhere else. For this lab only, clear the old key with `ssh-keygen -R "[127.0.0.1]:2222"`, and do the same for `10.79.0.20` and `10.79.0.21`.

## Where things are

- `compose.yaml`: the three services and the two networks.
- `node/sshd_config`: the bastion's sshd settings. The internal hosts use copies of it.
- `web/`: nginx bound to loopback, and the page you should see through the tunnel.
- `vnc/start.sh`: Xvfb, an xterm, and x11vnc started with `-localhost`.
- `lab.sh`: the commands, plus `verify`.

The checks in `verify` use their own copy of `ssh_config`, kept in `~/lab/itp/keys/ssh_config.verify`, and their own `known_hosts`, so they do not touch your `~/.ssh`.
