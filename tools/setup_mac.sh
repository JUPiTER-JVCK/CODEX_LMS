#!/bin/bash
# Sets up a Mac to build and test CODEX_LMS.
# Run inside the clone: bash tools/setup_mac.sh
# It downloads missing tools into ~/codex-tools and builds the book on the current branch.
# It does not use Homebrew: on Intel Macs that now compiles nearly everything from source.
# It commits and pushes nothing, uses no sudo and changes no system setting.
set -euo pipefail

VENV="$HOME/codex-venv"
TOOLS="$HOME/codex-tools"
step() { printf '\n== %s\n' "$*"; }
warn() { printf 'WARNING: %s\n' "$*"; WARNED=1; }
stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
WARNED=0
# get NAME URL SHA256: download into $TOOLS/NAME, check it, unpack it. Skipped when already there.
get() {
  local dir="$TOOLS/$1" tmp
  if [ -f "$dir/.ok" ] && [ "$(cat "$dir/.ok")" = "$3" ]; then return 0; fi
  echo "downloading $1"
  tmp="$(mktemp -d)"
  curl -fL --retry 3 --progress-bar -o "$tmp/file" "$2" || stop "could not download $2"
  [ "$(shasum -a 256 "$tmp/file" | cut -d' ' -f1)" = "$3" ] || stop "wrong checksum for $2"
  mkdir -p "$dir"
  case "$2" in
    *.zip) unzip -qo "$tmp/file" -d "$dir" ;;
    *) tar -xzf "$tmp/file" -C "$dir" --strip-components 1 ;;
  esac
  echo "$3" > "$dir/.ok"
  rm -r "$tmp"
}
node_ok() { command -v node >/dev/null && command -v npm >/dev/null && node -e 'const [a,b]=process.versions.node.split(".").map(Number); process.exit(a>20||(a===20&&b>=19)?0:1)'; }

step "1/7 This Mac"
[ "$(uname -s)" = Darwin ] || stop "this script is for macOS"
sw_vers; uname -m
case "$(uname -m)" in
  x86_64) UV_ARCH=x86_64; UV_SUM=07fdb9ee2c47f75a690aa112499a47795d16f4d4c6003e1fb039d129a7f75f45
          NODE_ARCH=x64; NODE_SUM=c31d8e8e0312aa534472f9bbc08745cc00df11ec32038a29a52c34a486478741 ;;
  arm64)  UV_ARCH=aarch64; UV_SUM=9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1
          NODE_ARCH=arm64; NODE_SUM=3c50870c74752340f1413be9b5005f1b1d71dbbe8e1a890a9425568614a75b5b ;;
  *) stop "unknown processor: $(uname -m)" ;;
esac

step "2/7 Xcode"
if xcodebuild -version 2>/dev/null; then
  xcrun simctl list runtimes 2>/dev/null | grep -i ios || warn "no iOS simulator runtime. Xcode > Settings > Components"
else
  warn "full Xcode is not selected, so Phase 3 cannot run. Install Xcode, open it once, then run this again"
fi

step "3/7 Tools"
if ! command -v uv >/dev/null; then
  get uv "https://github.com/astral-sh/uv/releases/download/0.14.0/uv-$UV_ARCH-apple-darwin.tar.gz" "$UV_SUM"
  export PATH="$TOOLS/uv:$PATH"
fi
if ! command -v xcodegen >/dev/null; then
  get xcodegen "https://github.com/yonaskolb/XcodeGen/releases/download/2.49.1/xcodegen.zip" \
    85a9fc411a8d0c1679093b9cd56f6cc4d6b360758eb8a0819cc730e10730f63b
  export PATH="$TOOLS/xcodegen/xcodegen/bin:$PATH"
fi
if ! node_ok; then
  get node "https://nodejs.org/dist/v22.24.0/node-v22.24.0-darwin-$NODE_ARCH.tar.gz" "$NODE_SUM"
  export PATH="$TOOLS/node/bin:$PATH"
  node_ok || stop "Node does not run"
fi
uv --version; echo "xcodegen $(xcodegen --version)"; echo "node $(node --version)"
command -v gh >/dev/null || warn "gh is missing. Download it from https://cli.github.com"
gh auth status >/dev/null 2>&1 || warn "gh is not logged in. Run: gh auth login"

step "4/7 Check the clone"
cd "$(git rev-parse --show-toplevel 2>/dev/null)" || stop "run this inside the CODEX_LMS clone"
[ -f tools/build.py ] || stop "this is not CODEX_LMS: $PWD"
[ -z "$(git status --porcelain --untracked-files=no)" ] || stop "there are uncommitted changes here"
git log -1 --format='%h %s'
case "$(git config user.email || true)" in
  *@users.noreply.github.com) echo "commit address: GitHub no-reply" ;;
  *) warn "commits here do not use the GitHub no-reply address. Set it for this clone before you commit" ;;
esac

step "5/7 Python and Node packages"
export UV_PYTHON_INSTALL_DIR="$HOME/uvpy"
uv python install --no-bin 3.12
PY="$(uv python find --managed-python 3.12)"
[ -x "$VENV/bin/python3.12" ] || "$PY" -m venv "$VENV"
. "$VENV/bin/activate"
# Every shell that activates the environment finds the downloaded tools too.
for t in uv/uv xcodegen/xcodegen/bin/xcodegen node/bin/node node/bin/npm node/bin/npx; do
  [ -x "$TOOLS/$t" ] || continue
  printf '#!/bin/bash\nexport PATH="%s:$PATH"\nexec "%s" "$@"\n' "$(dirname "$TOOLS/$t")" "$TOOLS/$t" > "$VENV/bin/$(basename "$t")"
  chmod +x "$VENV/bin/$(basename "$t")"
done
python3.12 -c 'import sys, zlib; print("Python", sys.version.split()[0], "zlib", zlib.ZLIB_RUNTIME_VERSION)'
python3.12 -m pip install -q --disable-pip-version-check --only-binary=:all: playwright==1.63.0 cryptography
npm ci --no-audit --no-fund

step "6/7 Test browsers"
python3.12 -m playwright install chromium webkit || warn "the browser download failed"
python3.12 - <<'PY' || warn "a test browser does not start"
import sys
from playwright.sync_api import sync_playwright
bad = 0
with sync_playwright() as p:
    for name in ('chromium', 'webkit'):
        try:
            b = getattr(p, name).launch(); print(name, 'ok', b.version); b.close()
        except Exception as e:
            bad = 1; print(name, 'FAILED', str(e)[:300])
sys.exit(bad)
PY

step "7/7 Untouched build"
python3.12 tools/chapters.py | tail -1
python3.12 tools/build.py
if git diff --quiet -- dist; then echo "OK: dist/ is unchanged"
else git diff --stat -- dist; stop "dist/ differs. Do not commit it. See 'If something goes wrong' in the plan"; fi

if [ "$WARNED" = 1 ]; then printf '\nReady, but read the WARNING lines above.\n'; else printf '\nReady.\n'; fi
printf 'In every new shell run:  source %s/bin/activate\n' "$VENV"
