#!/usr/bin/env bash
# Control script for the Field Projects tunnel lab (P07). Run ./lab.sh help.
set -euo pipefail
cd "$(dirname "$0")"

export ITP_KEYS="${ITP_KEYS:-$HOME/lab/itp/keys}"
KEY="$ITP_KEYS/itp_lab_ed25519"
CFG="$(cd ../../labs/itp/p07-tunnels && pwd)/ssh_config"

dc() { docker compose "$@"; }
ok()   { printf '  ok    %s\n' "$1"; }
fail() { printf '  FAIL  %s\n' "$1"; FAILED=1; }
# The checks use their own copy of the book's ssh_config, pointed at $ITP_KEYS, with a known_hosts file of their own.
# ProxyJump passes -F on to the jump connection, so both hops see the same settings.
LABCFG="$ITP_KEYS/ssh_config.verify"
labcfg() {
  { printf 'UserKnownHostsFile %s/known_hosts\nStrictHostKeyChecking accept-new\nBatchMode yes\nConnectTimeout 8\n\n' "$ITP_KEYS"
    sed "s#~/lab/itp/keys#$ITP_KEYS#" "$CFG"; } > "$LABCFG"
}
lab_ssh() { labcfg; ssh -F "$LABCFG" "$@"; }

keys() {
  mkdir -p "$ITP_KEYS"; chmod 700 "$ITP_KEYS"
  if [ -f "$KEY" ]; then echo "Lab key already exists: $KEY"
  else ssh-keygen -q -t ed25519 -N '' -C itp-lab -f "$KEY"; echo "Made a new lab key: $KEY (used for this lab only)"; fi
}

verify() {
  FAILED=0
  echo "Checking the lab is isolated and reachable..."
  addr=$(dc port bastion 22 2>/dev/null || true)
  case "$addr" in
    127.0.0.1:*) ok "the bastion's SSH is published on loopback only ($addr)" ;;
    "")          fail "the bastion is not published: is the lab running? (./lab.sh up)" ;;
    *)           fail "the bastion is published on $addr, which other devices can reach" ;;
  esac
  if lab_ssh itp-bastion true 2>/dev/null; then ok "key login to itp-bastion works"; else fail "cannot log in to itp-bastion with $KEY"; fi
  if lab_ssh itp-web 'wget -qO- http://127.0.0.1/ | grep -q itp-web' 2>/dev/null; then ok "itp-web (10.79.0.20) answers through ProxyJump, and its nginx serves on its loopback"; else fail "itp-web does not answer through the bastion"; fi
  if lab_ssh itp-vnc 'nc -z 127.0.0.1 5900' 2>/dev/null; then ok "itp-vnc (10.79.0.21) answers through ProxyJump, and VNC listens on its loopback"; else fail "itp-vnc does not answer, or VNC is not up yet"; fi
  if lab_ssh itp-bastion 'nc -z -w 3 10.79.0.20 80' 2>/dev/null; then fail "port 80 on itp-web is reachable from the bastion: nginx should listen on loopback only"; else ok "nginx on itp-web is not reachable from the network, only through a tunnel"; fi
  if dc exec -T web wget -q -T 4 -O /dev/null http://example.com 2>/dev/null; then fail "itp-web reached the internet: the inner network is not isolated"; else ok "the internal hosts cannot reach the internet"; fi
  # A real tunnel, as P07 builds it: -L on this machine's loopback to itp-web's own 127.0.0.1:80.
  if lab_ssh -f -N -o ExitOnForwardFailure=yes -o ControlPath=none -L 127.0.0.1:18088:127.0.0.1:80 itp-web 2>/dev/null; then
    sleep 1
    if curl -fsS -m 5 http://127.0.0.1:18088/ 2>/dev/null | grep -q itp-web; then ok "a -L tunnel (127.0.0.1:18088 -> itp-web 127.0.0.1:80) carries the page"; else fail "the -L tunnel opened but the page did not come through"; fi
    pkill -f 'L 127.0.0.1:18088:127.0.0.1:80' 2>/dev/null || true
  else fail "could not open a -L tunnel to itp-web"; fi
  # Agent forwarding: start a throwaway agent holding only the lab key, ask for -A, and look for a socket on the bastion.
  eval "$(ssh-agent -s)" >/dev/null; ssh-add -q "$KEY" 2>/dev/null || true
  if lab_ssh -A -o ForwardAgent=yes itp-bastion 'test -n "${SSH_AUTH_SOCK:-}"' 2>/dev/null; then fail "the bastion accepted agent forwarding"; else ok "the bastion refuses agent forwarding, even when asked with -A"; fi
  ssh-agent -k >/dev/null 2>&1 || true
  return "$FAILED"
}

case "${1:-help}" in
  keys)    keys ;;
  up)      keys; dc up -d --build; echo; dc ps; echo; echo "Next: ./lab.sh verify, then: ssh -F $CFG itp-web" ;;
  ssh)     shift; lab_ssh "${@:-itp-bastion}" ;;
  status)  dc ps ;;
  verify)  verify ;;
  logs)    dc logs -f "${2:-bastion}" ;;
  reset)   dc down; dc up -d --build; echo "Every host is back to its starting state." ;;
  down)    dc down ;;
  destroy) dc down --rmi local; echo "The lab is gone. Your lab key stays in $ITP_KEYS; delete that folder when you are done with P07." ;;
  *)
    cat <<'USAGE'
./lab.sh keys      make the lab key in ~/lab/itp/keys (up does this for you)
./lab.sh up        build and start the bastion, itp-web and itp-vnc
./lab.sh verify    check: loopback only, key login, ProxyJump, no internet, no agent forwarding
./lab.sh ssh [h]   ssh to a lab host with the lab's ssh_config (default itp-bastion)
./lab.sh logs [x]  follow a service's log (default bastion: every login and its key fingerprint)
./lab.sh status    list the containers
./lab.sh reset     rebuild every host from a clean state
./lab.sh down      stop the lab
./lab.sh destroy   stop the lab and delete the images built here
USAGE
    ;;
esac
