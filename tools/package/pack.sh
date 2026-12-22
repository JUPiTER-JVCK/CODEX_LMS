#!/bin/bash
# Put the files of a release together: the all-in-one package, the single files and their checksums.
# The job package in .github/workflows/ci.yml runs it, on macOS: ditto keeps the permissions and the signature of the app.
#
# usage: tools/package/pack.sh CODEX_LMS-mac.zip CODEX_LMS.html codex-tui.mjs OUT
set -euo pipefail
mac=$1 html=$2 tui=$3 out=$4
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

mkdir -p "$out" "$work/CODEX_LMS"
out=$(cd "$out" && pwd)
for f in "$mac:CODEX_LMS-mac.zip" "$html:CODEX_LMS.html" "$tui:codex-tui.mjs"; do
  [ "${f%:*}" -ef "$out/${f##*:}" ] || cp "${f%:*}" "$out/${f##*:}"
done

ditto -x -k "$out/CODEX_LMS-mac.zip" "$work/CODEX_LMS"
cp "$out/CODEX_LMS.html" "$here/Start CODEX_LMS.command" "$here/README.txt" "$work/CODEX_LMS/"
chmod +x "$work/CODEX_LMS/Start CODEX_LMS.command"
(cd "$work" && ditto -c -k --keepParent CODEX_LMS "$out/CODEX_LMS-all.zip")

cd "$out"
shasum -a 256 CODEX_LMS-all.zip CODEX_LMS.html CODEX_LMS-mac.zip codex-tui.mjs > SHA256SUMS.txt
shasum -a 256 CODEX_LMS-mac.zip > CODEX_LMS-mac.zip.sha256

# what a reader will do: check the sums, unpack, start
shasum -a 256 -c SHA256SUMS.txt
ditto -x -k CODEX_LMS-all.zip "$work/unpacked"
codesign --verify --deep --strict "$work/unpacked/CODEX_LMS/CODEX_LMS.app"
test -x "$work/unpacked/CODEX_LMS/Start CODEX_LMS.command"
cmp CODEX_LMS.html "$work/unpacked/CODEX_LMS/CODEX_LMS.html"
ls -la
