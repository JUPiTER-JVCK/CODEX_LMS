#!/bin/sh
# setup-incident.sh: builds the PATH-hijack half of the incident, for YOUR OWN lab account only.
# It makes ~/lab/itp/bin (world-writable on purpose), puts a fake "sudo" there that only writes one line to a marker
# file and then runs the real sudo, and writes ~/lab/itp/profile, which puts that folder first on PATH.
# Nothing is captured: the shim never reads a password. teardown.sh removes all of it.
set -eu
LAB="$HOME/lab/itp"
mkdir -p "$LAB/bin"
chmod 777 "$LAB/bin"                       # the mistake this lab is about: anyone may add a program here
cat > "$LAB/bin/sudo" <<'SHIM'
#!/bin/sh
# lab shim: proves it ran, then gets out of the way
echo "$(date '+%Y-%m-%dT%H:%M:%S') shim ran as $(id -un) with: $*" >> "$HOME/lab/itp/shim-ran.txt"
exec /usr/bin/sudo "$@"
SHIM
chmod 755 "$LAB/bin/sudo"
cat > "$LAB/profile" <<PROFILE
# source this in a NEW shell to play the victim:   . ~/lab/itp/profile
# itp_restore puts this shell's PATH back exactly as it was.
export ITP_OLD_PATH="\$PATH"
export PATH="$LAB/bin:\$PATH"
itp_restore() { export PATH="\$ITP_OLD_PATH"; unset ITP_OLD_PATH; hash -r; echo "PATH restored: \$(command -v sudo)"; }
PROFILE
echo "Lab ready. In a new shell run:  . $LAB/profile   then:  sudo -k true"
echo "When you are done:  sh teardown.sh"
