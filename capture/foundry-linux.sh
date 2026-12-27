#!/usr/bin/env bash
# Capture Foundry Local results on a Linux runner. Print only filtered scores.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-/tmp/foundry-capture}"
mkdir -p "$OUT"
cd "$ROOT/labs/foundry"

foundry --version | tee "$OUT/version.txt"
foundry server start --port 39839 --idle-timeout 0
foundry server status | tee "$OUT/status.txt"

# Catalogue presence. Do not treat this list as the cloud catalogue.
foundry model list | tee "$OUT/model-list.txt"
python3 - << 'PY' | tee "$OUT/aliases.txt"
from pathlib import Path
text = Path("/tmp/foundry-capture/model-list.txt").read_text(errors="replace")
for alias in ("qwen2.5-0.5b", "qwen2.5-1.5b"):
    print(alias, "present" if alias in text else "missing")
PY

for alias in qwen2.5-0.5b qwen2.5-1.5b; do
  echo "download $alias"
  foundry model download "$alias"
  echo "load $alias"
  foundry model load "$alias"
  foundry cache list | tee "$OUT/cache-after-download-$alias.txt"
  foundry model list --loaded | tee "$OUT/loaded-$alias.txt"
done

# The catalog API is under /v1/. Chat may live on another path. Probe, and print only the status.
BASE=""
for candidate in \
  "http://127.0.0.1:39839/v1" \
  "http://127.0.0.1:39839/openai/v1" \
  "http://127.0.0.1:39839"
do
  code=$(curl -sS -o /tmp/foundry-probe.txt -w "%{http_code}" \
    -H "Content-Type: application/json" \
    -d '{"model":"qwen2.5-0.5b","messages":[{"role":"user","content":"Reply with the word ready."}],"temperature":0}' \
    "$candidate/chat/completions" || true)
  echo "probe $candidate/chat/completions $code" | tee -a "$OUT/probe.txt"
  if [ "$code" = "200" ]; then
    BASE="$candidate"
    break
  fi
done
if [ -z "$BASE" ]; then
  echo "no chat path answered" | tee "$OUT/probe.txt"
  exit 1
fi
echo "chat base $BASE" | tee -a "$OUT/probe.txt"
QUESTION="What hour does the library close? Reply with the hour only."

python3 - "$BASE" "$QUESTION" "$OUT/system-messages.txt" << 'PY'
import json, sys, urllib.request
base, question, dest = sys.argv[1], sys.argv[2], sys.argv[3]
systems = [
    ("brief", "You answer briefly."),
    ("hour6", "The library closes at 6. Reply with the hour only."),
]
lines = []
for model in ("qwen2.5-0.5b", "qwen2.5-1.5b"):
    for name, system in systems:
        payload = {
            "model": model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
        }
        req = urllib.request.Request(base + "/chat/completions", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as resp:
            reply = json.loads(resp.read().decode())["choices"][0]["message"]["content"]
        shown = " ".join(reply.split()[:8])
        lines.append("%s %s: %s" % (model, name, shown))
Path = __import__("pathlib").Path
Path(dest).write_text("\n".join(lines) + "\n")
print("\n".join(lines))
PY

for alias in qwen2.5-0.5b qwen2.5-1.5b; do
  for temp in 0 0.8; do
    echo "eval $alias temperature $temp"
    python3 foundry-eval.py --base "$BASE" --model "$alias" --server "Foundry Local" --temperature "$temp" | tee "$OUT/eval-$alias-$temp.txt"
  done
  foundry model unload "$alias"
done

echo "capture finished" | tee "$OUT/done.txt"
