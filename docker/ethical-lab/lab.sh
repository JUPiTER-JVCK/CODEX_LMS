#!/usr/bin/env bash
# Control script for the Ethical Hacking course lab. Run ./lab.sh help.
set -euo pipefail
cd "$(dirname "$0")"

dc() { docker compose "$@"; }

ok()   { printf '  ok    %s\n' "$1"; }
fail() { printf '  FAIL  %s\n' "$1"; FAILED=1; }

verify() {
  FAILED=0
  echo "Checking the lab is isolated and reachable..."
  for spec in "portal 3000" "portal 8081"; do
    set -- $spec
    addr=$(dc port "$1" "$2" 2>/dev/null || true)
    case "$addr" in
      127.0.0.1:*) ok "port $2 is published on loopback only ($addr)" ;;
      "")          fail "port $2 is not published: is the lab running? (./lab.sh up)" ;;
      *)           fail "port $2 is published on $addr, which other devices can reach" ;;
    esac
  done
  if dc exec -T attacker curl -sS -m 4 -o /dev/null https://example.com 2>/dev/null; then
    fail "the attacker reached the internet: the lab network is not isolated"
  else
    ok "the attacker cannot reach the internet"
  fi
  for spec in "10.77.0.20 3000 juice" "10.77.0.21 80 dvwa" "10.77.0.22 22 ssh-target" "10.77.0.23 53 dns-target"; do
    set -- $spec
    if dc exec -T attacker nc -z -w 5 "$1" "$2" 2>/dev/null; then ok "$3 answers on $1:$2"; else fail "$3 does not answer on $1:$2 (it may still be starting)"; fi
  done
  return "$FAILED"
}

case "${1:-help}" in
  up)      dc up -d --build; echo; dc ps; echo; echo "Next: ./lab.sh verify, then ./lab.sh shell" ;;
  shell)   dc exec attacker bash ;;
  status)  dc ps ;;
  verify)  verify ;;
  logs)    dc logs -f "${2:-ssh-target}" ;;
  reset)   dc down -v; dc up -d --build; echo "Every target is back to its starting state." ;;
  down)    dc down ;;
  destroy) dc down -v --rmi local ;;
  *)
    cat <<'USAGE'
./lab.sh up        build and start the lab
./lab.sh shell     open a shell in the attacker container
./lab.sh verify    check the lab is isolated and every target answers
./lab.sh logs [x]  follow a service's log (default ssh-target: every login attempt)
./lab.sh status    list the containers
./lab.sh reset     throw everything away and start from a clean state (also clears ~/engagement notes)
./lab.sh down      stop the lab, keep your notes
./lab.sh destroy   stop and delete the lab, its notes and the images built here
USAGE
    ;;
esac
