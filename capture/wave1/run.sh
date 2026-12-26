#!/bin/bash
# Filtered Wave 1 capture. No tokens, keys, or Trivy databases are written to out/.
# Every external command has a time limit. A later failure does not discard
# earlier results. SECRET_CHECK_PASSED is written only after the token check.
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$HERE/out"
rm -rf "$OUT"
mkdir -p "$OUT"
cd "$ROOT"

FAILED=0
log() { printf '%s\n' "$*" | tee -a "$OUT/index.txt"; }

run() {
  local name=$1
  local limit=$2
  shift 2
  local file="$OUT/$name.txt"
  local status=0
  {
    echo "COMMAND: $*"
    echo "LIMIT_S: $limit"
    echo "UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    timeout --kill-after=5s "$limit" "$@"
    status=$?
    echo "EXIT: $status"
  } >"$file" 2>&1
  if [ "$status" -ne 0 ]; then
    FAILED=1
    log "$name exit $status"
  else
    log "$name exit 0"
  fi
  return 0
}

wait_http() {
  local url=$1
  local limit=${2:-20}
  local i
  for i in $(seq 1 "$limit"); do
    if timeout --kill-after=2s 2 curl -fsS -o /dev/null "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep 0.2
  done
  return 1
}

{
  echo "runner: ubuntu-24.04"
  echo "utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  timeout --kill-after=5s 20 uname -a
  timeout --kill-after=5s 20 docker version
  timeout --kill-after=5s 20 docker compose version
  timeout --kill-after=5s 20 docker buildx version
} >"$OUT/versions.txt" 2>&1

# --- EDID ---
timeout --kill-after=5s 20 python3 "$HERE/make_edid.py" | tee "$OUT/edid-build.txt"
run edid-package 20 dpkg -s edid-decode
run edid-panel-a 20 edid-decode "$HERE/edid/zxq-panel-a.bin"
run edid-panel-a-check 20 edid-decode --check "$HERE/edid/zxq-panel-a.bin"
run edid-panel-b 20 edid-decode "$HERE/edid/zxq-panel-b.bin"
run edid-panel-b-check 20 edid-decode --check "$HERE/edid/zxq-panel-b.bin"
timeout --kill-after=5s 10 sha256sum "$HERE/edid/"*.bin | tee "$OUT/edid-sha256.txt"
cp "$HERE/edid/zxq-panel-a.bin" "$HERE/edid/zxq-panel-b.bin" "$OUT/"
maker_code=$(timeout --kill-after=5s 30 curl -sS -A 'Mozilla/5.0' -o "$OUT/maker-list.txt" -w '%{http_code}' https://uefi.org/uefi-pnp-export || true)
python3 - "$maker_code" <<'PY' | tee "$OUT/maker-ids.txt"
import sys
from pathlib import Path
code = sys.argv[1]
path = Path("capture/wave1/out/maker-list.txt")
text = path.read_text(errors="replace") if path.exists() else ""
print(f"uefi export http: {code}")
if code != "200" or "NVL" not in text:
    print("runner check: NOT RUN")
    print("earlier fetch on 26 December 2026 listed NVL as Novell Inc, approved 1996-11-29")
    print("earlier fetch on 26 December 2026 did not list ZXQ")
else:
    for maker in ("NVL", "ZXQ"):
        hits = [line.strip() for line in text.splitlines() if maker in line]
        print(f"{maker} hits: {len(hits)}")
        for line in hits[:5]:
            print(line)
PY
rm -f "$OUT/maker-list.txt"
if grep -q 'ZXQ hits:' "$OUT/maker-ids.txt" && ! grep -q 'ZXQ hits: 0' "$OUT/maker-ids.txt"; then
  log "maker id ZXQ is on the UEFI list"
  FAILED=1
fi

# --- book images ---
run hello-build 180 docker build -t hello:1 "$ROOT/labs/containers/hello"
timeout --kill-after=5s 20 docker run -d --name hello -p 127.0.0.1:8080:8080 hello:1 >"$OUT/hello-run.txt" 2>&1
if wait_http http://127.0.0.1:8080/; then
  log "hello answered before the page request"
else
  log "hello did not answer before the page request"
  FAILED=1
fi
run hello-curl 15 curl -sS http://127.0.0.1:8080/
start=$(date +%s%N)
timeout --kill-after=5s 25 docker stop hello >"$OUT/hello-stop.txt" 2>&1
end=$(date +%s%N)
echo "stop_ms $(( (end - start) / 1000000 ))" | tee -a "$OUT/hello-stop.txt"
timeout --kill-after=5s 15 docker logs hello >"$OUT/hello-logs.txt" 2>&1
timeout --kill-after=5s 15 docker rm hello >/dev/null

# labapi from the servers chapter, with the containers bind change
mkdir -p /tmp/labapi
python3 - <<'PY'
from pathlib import Path
text = Path("chapters/ch_1_servers.py").read_text()
start = text.index("API_SERVER = '''") + len("API_SERVER = '''")
end = text.index("'''", start)
src = text[start:end]
src = src.replace(
    'server = ThreadingHTTPServer(("127.0.0.1", 8080), Handler)',
    'import os\n    host = os.environ.get("HOST", "127.0.0.1")\n    port = int(os.environ.get("PORT", 8080))\n    server = ThreadingHTTPServer((host, port), Handler)',
)
Path("/tmp/labapi/api_server.py").write_text(src)
Path("/tmp/labapi/Dockerfile").write_text("""FROM python:3.13-slim
RUN useradd --create-home app
WORKDIR /app
COPY api_server.py .
USER app
ENV HOST=0.0.0.0 PORT=8080
EXPOSE 8080
CMD ["python", "api_server.py"]
""")
PY
run labapi-build 180 docker build -t labapi:1.0 /tmp/labapi
timeout --kill-after=5s 20 docker run -d --name labapi -p 127.0.0.1:8081:8080 labapi:1.0 >"$OUT/labapi-run.txt" 2>&1
if wait_http http://127.0.0.1:8081/health; then
  log "labapi answered before the page request"
else
  log "labapi did not answer before the page request"
  FAILED=1
fi
run labapi-curl 15 curl -sS http://127.0.0.1:8081/health
start=$(date +%s%N)
timeout --kill-after=5s 25 docker stop labapi >"$OUT/labapi-stop.txt" 2>&1
end=$(date +%s%N)
echo "stop_ms $(( (end - start) / 1000000 ))" | tee -a "$OUT/labapi-stop.txt"
timeout --kill-after=5s 15 docker rm labapi >/dev/null

# four stop cases. The handler stops the server from another thread.
mkdir -p /tmp/stops
cat >/tmp/stops/server.py <<'PY'
import signal, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HANDLE = sys.argv[1] == "handle"
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok\n")
    def log_message(self, *args):
        pass
server = ThreadingHTTPServer(("0.0.0.0", 8080), H)
if HANDLE:
    def stop(*_):
        threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, stop)
server.serve_forever()
PY
stop_case() {
  local name=$1 dockerfile=$2 port=$3
  local dir=/tmp/stops/$name
  mkdir -p "$dir"
  cp /tmp/stops/server.py "$dir/server.py"
  printf '%s\n' "$dockerfile" >"$dir/Dockerfile"
  timeout --kill-after=5s 180 docker build -t "stop-$name" "$dir" >"$OUT/stop-$name-build.txt" 2>&1
  local extra=()
  [ "$name" = init ] && extra=(--init)
  timeout --kill-after=5s 20 docker run -d --name "stop-$name" -p "127.0.0.1:${port}:8080" "${extra[@]}" "stop-$name" >/dev/null
  if wait_http "http://127.0.0.1:${port}/"; then
    echo "answered before stop" >"$OUT/stop-$name-ready.txt"
  else
    echo "did not answer before stop" >"$OUT/stop-$name-ready.txt"
    FAILED=1
    log "stop-$name did not answer before the stop"
  fi
  local start end status=0
  start=$(date +%s%N)
  timeout --kill-after=5s 25 docker stop "stop-$name" >"$OUT/stop-$name.txt" 2>&1 || status=$?
  end=$(date +%s%N)
  echo "stop_ms $(( (end - start) / 1000000 ))" | tee -a "$OUT/stop-$name.txt"
  echo "EXIT: $status" | tee -a "$OUT/stop-$name.txt"
  if [ "$status" -ne 0 ]; then
    FAILED=1
    timeout --kill-after=5s 15 docker kill "stop-$name" >/dev/null 2>&1 || true
  fi
  timeout --kill-after=5s 15 docker rm -f "stop-$name" >/dev/null
}
stop_case shell $'FROM python:3.13-slim\nCOPY server.py .\nCMD python server.py ignore' 18101
stop_case exec $'FROM python:3.13-slim\nCOPY server.py .\nCMD ["python", "server.py", "ignore"]' 18102
stop_case handle $'FROM python:3.13-slim\nCOPY server.py .\nCMD ["python", "server.py", "handle"]' 18103
stop_case init $'FROM python:3.13-slim\nCOPY server.py .\nCMD ["python", "server.py", "ignore"]' 18104

# registry first, so provenance can be inspected from the registry
run registry-start 60 docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3
registry_up=0
for _ in $(seq 1 30); do
  code=$(timeout --kill-after=2s 2 curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:5001/v2/ || true)
  if [ "$code" != "000" ] && [ -n "$code" ]; then
    registry_up=1
    break
  fi
  sleep 0.2
done
if [ "$registry_up" -eq 1 ]; then
  log "registry answered"
else
  log "registry did not answer"
  FAILED=1
fi

# ARG history and provenance
mkdir -p /tmp/argbuild
printf 'FROM python:3.13-slim\nARG NOTE=visible-arg\nRUN echo "$NOTE" > /note\n' >/tmp/argbuild/Dockerfile
run arg-build 180 docker build -t argdemo:1 /tmp/argbuild
run arg-history 30 docker history --no-trunc argdemo:1
run provenance-default-tag 20 docker tag argdemo:1 127.0.0.1:5001/argdemo:1
run provenance-default-push 60 docker push 127.0.0.1:5001/argdemo:1
run provenance-default 30 docker buildx imagetools inspect 127.0.0.1:5001/argdemo:1
run provenance-default-json 30 docker buildx imagetools inspect --format '{{json .}}' 127.0.0.1:5001/argdemo:1
# The default docker driver cannot attach provenance. The container driver can,
# and host networking lets that builder reach the registry on 127.0.0.1:5001.
run provenance-builder 90 docker buildx create --name wave1 --driver docker-container --driver-opt network=host --use
run provenance-builder-boot 90 docker buildx inspect --bootstrap
run provenance-max 180 docker buildx build --provenance=mode=max --push -t 127.0.0.1:5001/argdemo:max /tmp/argbuild
run provenance-max-inspect 30 docker buildx imagetools inspect 127.0.0.1:5001/argdemo:max
run provenance-max-json 30 docker buildx imagetools inspect --format '{{json .}}' 127.0.0.1:5001/argdemo:max

# multi-stage cache. The unchanged payload case changes one first-stage
# instruction and leaves the copied file identical.
mkdir -p /tmp/stage/src
printf 'one\n' >/tmp/stage/src/payload
cat >/tmp/stage/Dockerfile <<'EOF'
FROM python:3.13-slim AS build
COPY src/payload /payload
RUN cp /payload /built
FROM python:3.13-slim
COPY --from=build /built /built
EOF
run stage-first 180 docker build --no-cache --progress=plain -t stage:1 /tmp/stage
cat >/tmp/stage/Dockerfile <<'EOF'
FROM python:3.13-slim AS build
COPY src/payload /payload
RUN cp /payload /built && echo first-stage-changed >/dev/null
FROM python:3.13-slim
COPY --from=build /built /built
EOF
run stage-unchanged 180 docker build --progress=plain -t stage:1 /tmp/stage
printf 'two\n' >/tmp/stage/src/payload
run stage-changed 180 docker build --progress=plain -t stage:1 /tmp/stage
python3 - <<'PY' | tee "$OUT/stage-cache.txt"
from pathlib import Path
out = Path("capture/wave1/out")
for name in ("stage-first", "stage-unchanged", "stage-changed"):
    text = (out / f"{name}.txt").read_text(errors="replace")
    print(f"== {name} ==")
    for line in text.splitlines():
        if "CACHED" in line or line.startswith("#") and ("RUN" in line or "COPY" in line or "DONE" in line):
            print(line)
PY

# cache mount
mkdir -p /tmp/cachemount
printf 'FROM python:3.13-slim\nRUN --mount=type=cache,target=/root/.cache echo cached > /tmp/x\n' >/tmp/cachemount/Dockerfile
run cache-mount 180 docker build --progress=plain -t cachemount:1 /tmp/cachemount

# project images
mkdir -p /tmp/poor /tmp/good
printf 'print("poor")\n' >/tmp/poor/app.py
printf 'SECRET=not-a-real-secret\n' >/tmp/poor/.env
cat >/tmp/poor/Dockerfile <<'EOF'
FROM python:3.13
COPY . .
CMD ["python", "app.py"]
EOF
printf 'print("good")\n' >/tmp/good/app.py
printf 'FROM python:3.13-slim\nRUN useradd --system --uid 10001 app\nWORKDIR /app\nCOPY app.py .\nUSER 10001\nCMD ["python", "app.py"]\n' >/tmp/good/Dockerfile
printf '.env\n' >/tmp/good/.dockerignore
run poor-build 180 docker build -t poor:1 /tmp/poor
run good-build 180 docker build -t good:1 /tmp/good
run poor-history 30 docker history poor:1
run good-history 30 docker history good:1
run poor-inspect 20 docker inspect -f '{{.Config.User}} {{json .Config.ExposedPorts}}' poor:1
run good-inspect 20 docker inspect -f '{{.Config.User}} {{json .Config.ExposedPorts}}' good:1
run system-df 30 docker system df
run hello-digest 20 docker image inspect -f '{{.Id}} {{json .RepoDigests}}' hello:1
run python-pull 120 docker pull python:3.13-slim
run python-digest 20 docker image inspect -f '{{.Id}} {{json .RepoDigests}}' python:3.13-slim

# compose start order
COMPOSE_DIR=/tmp/compose-cap
rm -rf "$COMPOSE_DIR"
mkdir -p "$COMPOSE_DIR"
cp -R "$ROOT/labs/containers/." "$COMPOSE_DIR/"
printf 'capture-only-not-a-real-secret\n' >"$COMPOSE_DIR/db_password.txt"
run compose-healthy 180 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" up -d --wait
run compose-healthy-ps 30 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" ps
timeout --kill-after=5s 40 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" down -v >/dev/null 2>&1 || true
python3 - <<'PY'
from pathlib import Path
p = Path("/tmp/compose-cap/compose.yaml")
text = p.read_text().replace("depends_on:\n      db: {condition: service_healthy}", "depends_on: [db]")
p.write_text(text)
PY
run compose-short 120 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" up -d
sleep 2
run compose-short-ps 30 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" ps
run compose-short-web 30 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" logs web
timeout --kill-after=5s 40 docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" down -v >/dev/null 2>&1 || true

run registry-tag 20 docker tag hello:1 127.0.0.1:5001/hello:1
run registry-push 60 docker push 127.0.0.1:5001/hello:1
run registry-5000 60 docker run -d --name registry5000 -p 127.0.0.1:5000:5000 registry:3
timeout --kill-after=5s 20 docker rm -f registry registry5000 >/dev/null 2>&1 || true

# hardened hello: detached, request a page, then stop
timeout --kill-after=5s 20 docker run -d --name hello-hard --read-only --cap-drop ALL --security-opt no-new-privileges=true --user 10001 -p 127.0.0.1:8083:8080 hello:1 >"$OUT/hello-hardened-run.txt" 2>&1
if wait_http http://127.0.0.1:8083/; then
  log "hello-hardened answered"
else
  log "hello-hardened did not answer"
  FAILED=1
  timeout --kill-after=5s 15 docker logs hello-hard >"$OUT/hello-hardened-logs.txt" 2>&1 || true
fi
run hello-hardened 15 curl -sS http://127.0.0.1:8083/
timeout --kill-after=5s 25 docker stop hello-hard >"$OUT/hello-hardened-stop.txt" 2>&1 || true
timeout --kill-after=5s 15 docker rm -f hello-hard >/dev/null 2>&1 || true

# Trivy 0.77.0, checksum verified. Keep headers and counts only.
TRIVY_DIR=/tmp/trivy
mkdir -p "$TRIVY_DIR"
timeout --kill-after=5s 60 curl -fsSL -o "$TRIVY_DIR/trivy.tgz" https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-64bit.tar.gz
timeout --kill-after=5s 60 curl -fsSL -o "$TRIVY_DIR/checksums.txt" https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_checksums.txt
(
  cd "$TRIVY_DIR"
  grep 'trivy_0.77.0_Linux-64bit.tar.gz$' checksums.txt | sha256sum -c -
  tar -xzf trivy.tgz trivy
) >"$OUT/trivy-checksum.txt" 2>&1
run trivy-version 20 "$TRIVY_DIR/trivy" --version
timeout --kill-after=10s 300 "$TRIVY_DIR/trivy" image --quiet hello:1 >"$OUT/trivy-hello-full.txt" 2>"$OUT/trivy-hello-err.txt" || true
timeout --kill-after=10s 300 "$TRIVY_DIR/trivy" image --quiet poor:1 >"$OUT/trivy-poor-full.txt" 2>"$OUT/trivy-poor-err.txt" || true
python3 - <<'PY'
from pathlib import Path
out = Path("capture/wave1/out")
for name in ("hello", "poor"):
    full = out / f"trivy-{name}-full.txt"
    text = full.read_text(errors="replace") if full.exists() else ""
    keep = []
    for line in text.splitlines():
        if line.startswith(("Report Summary", "┌", "│", "├", "└", "Legend", "Total:")) or "Total:" in line or line.startswith("hello:") or line.startswith("poor:"):
            keep.append(line)
    (out / f"trivy-{name}.txt").write_text("\n".join(keep) + "\n")
    if full.exists():
        full.unlink()
PY
rm -rf "$TRIVY_DIR" "$HOME/.cache/trivy"

# cloud two-zone containers. The balancer is nginx. The chapter prints the
# status codes this capture records.
timeout --kill-after=5s 20 docker network create cloudcap >/dev/null
zone() {
  local name=$1 body=$2 hostport=$3
  timeout --kill-after=5s 60 docker run -d --name "$name" --network cloudcap -p "127.0.0.1:${hostport}:8080" python:3.13-slim \
    python -c "from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b'$body\n')
    def log_message(self,*a): pass
ThreadingHTTPServer(('0.0.0.0',8080),H).serve_forever()"
}
zone cloud-zone-a zone-a 18081
zone cloud-zone-b zone-b 18082
wait_http http://127.0.0.1:18081/ || { log "zone a did not answer"; FAILED=1; }
wait_http http://127.0.0.1:18082/ || { log "zone b did not answer"; FAILED=1; }
mkdir -p /tmp/lb
cat >/tmp/lb/default.conf <<'EOF'
upstream zones {
    server cloud-zone-a:8080 max_fails=1 fail_timeout=2s;
    server cloud-zone-b:8080 max_fails=1 fail_timeout=2s;
}
server {
    listen 8080;
    location / {
        proxy_pass http://zones;
        proxy_next_upstream error timeout http_502 http_503 http_504;
    }
}
EOF
timeout --kill-after=5s 60 docker run -d --name cloud-lb --network cloudcap -p 127.0.0.1:18080:8080 -v /tmp/lb/default.conf:/etc/nginx/conf.d/default.conf:ro nginx:1.27-alpine >/dev/null
wait_http http://127.0.0.1:18080/ || { log "balancer did not answer"; FAILED=1; }
run cloud-ps 20 docker ps --format '{{.Names}} {{.Status}} {{.Ports}}'

count() {
  local label=$1
  local ok=0 fail=0 bodies=""
  local i code
  local codes=""
  for i in $(seq 1 20); do
    code=$(timeout --kill-after=2s 20 curl -sS --max-time 15 -o /tmp/cloud-body -w '%{http_code}' http://127.0.0.1:18080/ || true)
    if [ -z "$code" ] || [ "$code" = 000 ]; then code=curl-fail; fi
    codes="$codes $code"
    if [ "$code" = 200 ]; then ok=$((ok+1)); bodies="$bodies $(cat /tmp/cloud-body)"; else fail=$((fail+1)); fi
  done
  echo "$label ok=$ok fail=$fail codes=$(echo $codes | tr ' ' '\n' | sort | uniq -c | tr '\n' ';') bodies=$(echo $bodies | tr ' ' '\n' | sort | uniq -c | tr '\n' ';')" | tee -a "$OUT/cloud-counts.txt"
  timeout --kill-after=2s 20 curl -sS --max-time 15 -D "$OUT/cloud-$label-headers.txt" -o "$OUT/cloud-$label-body.txt" http://127.0.0.1:18080/ || true
  code=$(timeout --kill-after=2s 20 curl -sS --max-time 15 -o /dev/null -w '%{http_code}' http://127.0.0.1:18080/ || true)
  echo "$label sample_status=$code" | tee -a "$OUT/cloud-counts.txt"
}
: >"$OUT/cloud-counts.txt"
count both-up
timeout --kill-after=5s 25 docker stop cloud-zone-b >/dev/null
sleep 2
count zone-b-stopped
timeout --kill-after=5s 25 docker stop cloud-zone-a >/dev/null
sleep 1
count both-stopped
timeout --kill-after=5s 20 docker rm -f cloud-lb cloud-zone-a cloud-zone-b >/dev/null 2>&1 || true

zone cloud-zone-a zone-a 18081
zone cloud-same zone-a 18082
wait_http http://127.0.0.1:18081/ || { log "same-zone a did not answer"; FAILED=1; }
wait_http http://127.0.0.1:18082/ || { log "same-zone copy did not answer"; FAILED=1; }
cat >/tmp/lb/same.conf <<'EOF'
upstream zones {
    server cloud-zone-a:8080 max_fails=1 fail_timeout=2s;
    server cloud-same:8080 max_fails=1 fail_timeout=2s;
}
server {
    listen 8080;
    location / {
        proxy_pass http://zones;
        proxy_next_upstream error timeout http_502 http_503 http_504;
    }
}
EOF
timeout --kill-after=5s 60 docker run -d --name cloud-lb --network cloudcap -p 127.0.0.1:18080:8080 -v /tmp/lb/same.conf:/etc/nginx/conf.d/default.conf:ro nginx:1.27-alpine >/dev/null
wait_http http://127.0.0.1:18080/ || { log "same-zone balancer did not answer"; FAILED=1; }
count same-zone-up
timeout --kill-after=5s 25 docker stop cloud-zone-a cloud-same >/dev/null
sleep 1
count same-zone-stopped
timeout --kill-after=5s 20 docker rm -f cloud-lb cloud-zone-a cloud-same >/dev/null 2>&1 || true
timeout --kill-after=5s 20 docker network rm cloudcap >/dev/null 2>&1 || true
run cloud-cleanup-ps 20 docker ps -a --format '{{.Names}}'
timeout --kill-after=5s 10 ss -ltn | grep -E '18080|18081|18082' >"$OUT/cloud-listeners.txt" || echo 'none listening' >"$OUT/cloud-listeners.txt"

if grep -R -E 'ghp_|github_pat_|AKIA|BEGIN (RSA |OPENSSH )?PRIVATE' "$OUT"; then
  echo 'refusing to publish a capture that contains a secret-shaped string' >&2
  rm -rf "$OUT"
  exit 1
fi
echo "passed $(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$OUT/SECRET_CHECK_PASSED"
if [ "$FAILED" -ne 0 ]; then
  log "capture finished with failures"
  exit 1
fi
log "capture finished"
