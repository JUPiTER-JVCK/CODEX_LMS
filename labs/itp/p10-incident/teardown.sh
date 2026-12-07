#!/bin/sh
# teardown.sh: removes everything setup-incident.sh made. Open a new shell afterwards so PATH is clean again.
set -eu
LAB="$HOME/lab/itp"
rm -f "$LAB/bin/sudo" "$LAB/profile" "$LAB/shim-ran.txt"
rmdir "$LAB/bin" 2>/dev/null || true
echo "Removed the shim and the lab profile. Close any shell that sourced the profile."
