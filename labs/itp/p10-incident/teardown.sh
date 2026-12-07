#!/bin/sh
# teardown.sh: removes everything setup-incident.sh made. The profile's itp_restore puts a shell's PATH back.
set -eu
LAB="$HOME/lab/itp"
rm -f "$LAB/bin/sudo" "$LAB/profile" "$LAB/shim-ran.txt"
rmdir "$LAB/bin" 2>/dev/null || true
echo "Removed the shim and the lab profile."
echo "In any shell that sourced the profile, run itp_restore (or close it). Check: command -v sudo  ->  /usr/bin/sudo"
