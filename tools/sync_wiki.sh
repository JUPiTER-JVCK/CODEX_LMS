#!/usr/bin/env bash
# Preview or copy the in-repo wiki pages into a separate Git wiki checkout.
set -euo pipefail
mode=preview
if [[ ${1:-} == --apply ]]; then
    mode=apply
    shift
fi
if [[ $# != 1 ]]; then
    echo "Usage: tools/sync_wiki.sh [--apply] /path/to/CODEX_LMS.wiki" >&2
    exit 2
fi

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
destination=$(cd -- "$1" && pwd -P)
if [[ "$destination" == "$root" || "$destination" == "$root/"* ||
      "$(git -C "$destination" rev-parse --show-toplevel)" != "$destination" ]]; then
    echo "Choose the root of a separate Git checkout." >&2
    exit 2
fi
ref=$(git -C "$root" rev-parse HEAD)
python3 - "$root" "$destination" "$ref" "$mode" <<'PY'
import re
import sys
from pathlib import Path
from urllib.parse import quote

root, destination = map(Path, sys.argv[1:3])
ref, mode = sys.argv[3:]
source = root / "docs/wiki"
pages = {path.name: path for path in source.glob("*.md")}
if "Home.md" not in pages:
    sys.exit("docs/wiki/Home.md is missing")

def rewrite(match):
    opening, path, fragment = match.groups()
    if path in pages:
        return f"{opening}{quote(Path(path).stem)}{fragment or ''})"
    if path.startswith(("../", "./")):
        target = (source / path).resolve()
        relative = target.relative_to(root)
        if not target.exists():
            raise ValueError(f"Missing repository link: {path}")
        view = "tree" if target.is_dir() else "blob"
        path = f"https://github.com/JUPiTER-JVCK/CODEX_LMS/{view}/{ref}/{quote(relative.as_posix())}"
        return f"{opening}{path}{fragment or ''})"
    return match[0]

outputs = {}
for name, path in sorted(pages.items()):
    target = destination / name
    if target.is_symlink() or (target.exists() and not target.is_file()):
        sys.exit(f"Refusing to replace {target}")
    outputs[target] = re.sub(r"(\]\()([^#()\n]+)(#[^()\n]*)?\)", rewrite, path.read_text(encoding="utf-8"))

for target, content in outputs.items():
    if target.exists() and target.read_text(encoding="utf-8") == content:
        continue
    print(f"{'Copying' if mode == 'apply' else 'Would copy'} {target.name}")
    if mode == "apply":
        target.write_text(content, encoding="utf-8")
PY
