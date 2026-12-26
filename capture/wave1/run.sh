#!/bin/bash
# Filtered Wave 1 capture. No tokens, keys, or Trivy databases are written to out/.
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$HERE/out"
rm -rf "$OUT"
mkdir -p "$OUT"
cd "$ROOT"

log() { printf '%s\n' "$*" | tee -a "$OUT/index.txt"; }

run() {
  local name=$1
  shift
  local file="$OUT/$name.txt"
  {
    echo "COMMAND: $*"
    echo "UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    "$@"
    status=$?
    echo "EXIT: $status"
  } >"$file" 2>&1
  log "$name exit $(tail -n 1 "$file")"
}

{
  echo "runner: ubuntu-24.04"
  echo "utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  uname -a
  docker version
  docker compose version
  docker buildx version
} >"$OUT/versions.txt" 2>&1

# --- EDID ---
python3 "$HERE/make_edid.py" | tee "$OUT/edid-build.txt"
run edid-package dpkg -s edid-decode
run edid-panel-a edid-decode "$HERE/edid/nvl-panel-a.bin"
run edid-panel-b edid-decode "$HERE/edid/nvl-panel-b.bin"
sha256sum "$HERE/edid/"*.bin | tee "$OUT/edid-sha256.txt"
cp "$HERE/edid/nvl-panel-a.bin" "$HERE/edid/nvl-panel-b.bin" "$OUT/"

# --- book images ---
run hello-build docker build -t hello:1 "$ROOT/labs/containers/hello"
docker run -d --name hello -p 127.0.0.1:8080:8080 hello:1 >"$OUT/hello-run.txt" 2>&1
sleep 1
run hello-curl curl -sS http://127.0.0.1:8080/
start=$(date +%s%N)
docker stop hello >"$OUT/hello-stop.txt" 2>&1
end=$(date +%s%N)
echo "stop_ms $(( (end - start) / 1000000 ))" | tee -a "$OUT/hello-stop.txt"
docker logs hello >"$OUT/hello-logs.txt" 2>&1
docker rm hello >/dev/null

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
run labapi-build docker build -t labapi:1.0 /tmp/labapi
docker run -d --name labapi -p 127.0.0.1:8081:8080 labapi:1.0 >"$OUT/labapi-run.txt" 2>&1
sleep 1
run labapi-curl curl -sS http://127.0.0.1:8081/health
start=$(date +%s%N)
docker stop labapi >"$OUT/labapi-stop.txt" 2>&1
end=$(date +%s%N)
echo "stop_ms $(( (end - start) / 1000000 ))" | tee -a "$OUT/labapi-stop.txt"
docker rm labapi >/dev/null

# four stop cases
mkdir -p /tmp/stops
cat >/tmp/stops/server.py <<'PY'
import signal, sys, time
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
        server.shutdown()
    signal.signal(signal.SIGTERM, stop)
server.serve_forever()
PY
stop_case() {
  local name=$1 dockerfile=$2
  local dir=/tmp/stops/$name
  mkdir -p "$dir"
  cp /tmp/stops/server.py "$dir/server.py"
  printf '%s\n' "$dockerfile" >"$dir/Dockerfile"
  docker build -t "stop-$name" "$dir" >"$OUT/stop-$name-build.txt" 2>&1
  local extra=()
  [ "$name" = init ] && extra=(--init)
  docker run -d --name "stop-$name" "${extra[@]}" "stop-$name" >/dev/null
  sleep 0.5
  local start end
  start=$(date +%s%N)
  docker stop "stop-$name" >"$OUT/stop-$name.txt" 2>&1
  end=$(date +%s%N)
  echo "stop_ms $(( (end - start) / 1000000 ))" | tee -a "$OUT/stop-$name.txt"
  docker rm "stop-$name" >/dev/null
}
stop_case shell $'FROM python:3.13-slim\nCOPY server.py .\nCMD python server.py ignore'
stop_case exec $'FROM python:3.13-slim\nCOPY server.py .\nCMD ["python", "server.py", "ignore"]'
stop_case handle $'FROM python:3.13-slim\nCOPY server.py .\nCMD ["python", "server.py", "handle"]'
stop_case init $'FROM python:3.13-slim\nCOPY server.py .\nCMD ["python", "server.py", "ignore"]'

# ARG history and provenance
mkdir -p /tmp/argbuild
printf 'FROM python:3.13-slim\nARG NOTE=visible-arg\nRUN echo "$NOTE" > /note\n' >/tmp/argbuild/Dockerfile
run arg-build docker build -t argdemo:1 /tmp/argbuild
run arg-history docker history --no-trunc argdemo:1
run provenance-default docker buildx imagetools inspect argdemo:1
run provenance-max docker build --provenance=mode=max -t argdemo:max /tmp/argbuild

# multi-stage cache
mkdir -p /tmp/stage/src
printf 'one\n' >/tmp/stage/src/payload
cat >/tmp/stage/Dockerfile <<'EOF'
FROM python:3.13-slim AS build
COPY src/payload /payload
RUN cp /payload /built
FROM python:3.13-slim
COPY --from=build /built /built
EOF
run stage-first docker build --no-cache -t stage:1 /tmp/stage
printf 'one\n' >/tmp/stage/src/payload
run stage-unchanged docker build -t stage:1 /tmp/stage
printf 'two\n' >/tmp/stage/src/payload
run stage-changed docker build -t stage:1 /tmp/stage

# cache mount
mkdir -p /tmp/cachemount
printf 'FROM python:3.13-slim\nRUN --mount=type=cache,target=/root/.cache echo cached > /tmp/x\n' >/tmp/cachemount/Dockerfile
run cache-mount docker build --progress=plain -t cachemount:1 /tmp/cachemount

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
run poor-build docker build -t poor:1 /tmp/poor
run good-build docker build -t good:1 /tmp/good
run poor-history docker history poor:1
run good-history docker history good:1
run poor-inspect docker inspect -f '{{.Config.User}} {{json .Config.ExposedPorts}}' poor:1
run good-inspect docker inspect -f '{{.Config.User}} {{json .Config.ExposedPorts}}' good:1
run system-df docker system df
run hello-digest docker image inspect -f '{{index .RepoDigests 0}} {{.Id}}' hello:1
run python-digest docker image inspect -f '{{index .RepoDigests 0}} {{.Id}}' python:3.13-slim

# compose start order
COMPOSE_DIR=/tmp/compose-cap
rm -rf "$COMPOSE_DIR"
mkdir -p "$COMPOSE_DIR"
cp -R "$ROOT/labs/containers/." "$COMPOSE_DIR/"
printf 'capture-only-not-a-real-secret\n' >"$COMPOSE_DIR/db_password.txt"
run compose-healthy docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" up -d --wait
run compose-healthy-ps docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" ps
docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" down -v >/dev/null 2>&1 || true
# short depends_on, capture only
python3 - <<'PY'
from pathlib import Path
p = Path("/tmp/compose-cap/compose.yaml")
text = p.read_text().replace("depends_on:\n      db: {condition: service_healthy}", "depends_on: [db]")
p.write_text(text)
PY
run compose-short docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" up -d
sleep 2
run compose-short-ps docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" ps
run compose-short-web docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" logs web
docker compose -f "$COMPOSE_DIR/compose.yaml" --project-directory "$COMPOSE_DIR" down -v >/dev/null 2>&1 || true

# registry on 5001, then a note about host port 5000
run registry-start docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3
sleep 2
run registry-tag docker tag hello:1 127.0.0.1:5001/hello:1
run registry-push docker push 127.0.0.1:5001/hello:1
run registry-5000 docker run -d --name registry5000 -p 127.0.0.1:5000:5000 registry:3
docker rm -f registry registry5000 >/dev/null 2>&1 || true

# hardened hello
run hello-hardened docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges=true --user 10001 hello:1

# Trivy 0.77.0, checksum verified. Keep headers and counts only.
TRIVY_DIR=/tmp/trivy
mkdir -p "$TRIVY_DIR"
curl -fsSL -o "$TRIVY_DIR/trivy.tgz" https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-64bit.tar.gz
curl -fsSL -o "$TRIVY_DIR/checksums.txt" https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_checksums.txt
(
  cd "$TRIVY_DIR"
  grep 'trivy_0.77.0_Linux-64bit.tar.gz$' checksums.txt | sha256sum -c -
  tar -xzf trivy.tgz trivy
)
run trivy-version "$TRIVY_DIR/trivy" --version
"$TRIVY_DIR/trivy" image --quiet hello:1 >"$OUT/trivy-hello-full.txt" 2>"$OUT/trivy-hello-err.txt" || true
"$TRIVY_DIR/trivy" image --quiet poor:1 >"$OUT/trivy-poor-full.txt" 2>"$OUT/trivy-poor-err.txt" || true
python3 - <<'PY'
from pathlib import Path
out = Path("capture/wave1/out")
for name in ("hello", "poor"):
    text = (out / f"trivy-{name}-full.txt").read_text(errors="replace")
    keep = []
    for line in text.splitlines():
        if line.startswith(("Report Summary", "┌", "│", "├", "└", "Legend", "Total:")) or "Total:" in line or line.startswith("hello:") or line.startswith("poor:"):
            keep.append(line)
    (out / f"trivy-{name}.txt").write_text("\n".join(keep) + "\n")
    (out / f"trivy-{name}-full.txt").unlink()
PY
rm -rf "$TRIVY_DIR" "$HOME/.cache/trivy"

# cloud two-zone containers
docker network create cloudcap >/dev/null
zone() {
  local name=$1 body=$2 hostport=$3
  docker run -d --name "$name" --network cloudcap -p "127.0.0.1:${hostport}:8080" python:3.13-slim \
    python -c "from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b'$body\n')
    def log_message(self,*a): pass
ThreadingHTTPServer(('0.0.0.0',8080),H).serve_forever()"
}
zone cloud-zone-a zone-a 18081
zone cloud-zone-b zone-b 18082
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
docker run -d --name cloud-lb --network cloudcap -p 127.0.0.1:18080:8080 -v /tmp/lb/default.conf:/etc/nginx/conf.d/default.conf:ro nginx:1.27-alpine >/dev/null
sleep 2
run cloud-ps docker ps --format '{{.Names}} {{.Status}} {{.Ports}}'

count() {
  local label=$1
  local ok=0 fail=0 bodies=""
  local i code body
  for i in $(seq 1 20); do
    body=$(curl -sS -o /tmp/cloud-body -w '%{http_code}' http://127.0.0.1:18080/ || true)
    code=$body
    if [ "$code" = 200 ]; then ok=$((ok+1)); bodies="$bodies $(cat /tmp/cloud-body)"; else fail=$((fail+1)); fi
  done
  echo "$label ok=$ok fail=$fail bodies=$(echo $bodies | tr ' ' '\n' | sort | uniq -c | tr '\n' ';')" | tee -a "$OUT/cloud-counts.txt"
  code=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:18080/ || true)
  echo "$label sample_status=$code" | tee -a "$OUT/cloud-counts.txt"
}
: >"$OUT/cloud-counts.txt"
count both-up
docker stop cloud-zone-b >/dev/null
sleep 2
count zone-b-stopped
docker stop cloud-zone-a >/dev/null
sleep 1
count both-stopped
docker rm -f cloud-lb cloud-zone-a cloud-zone-b >/dev/null 2>&1 || true

# comparison: both copies in one zone, then stop that zone
zone cloud-zone-a zone-a 18081
zone cloud-same zone-a 18082
docker run -d --name cloud-lb --network cloudcap -p 127.0.0.1:18080:8080 -v /tmp/lb/default.conf:/etc/nginx/conf.d/default.conf:ro nginx:1.27-alpine >/dev/null || true
# the upstream still names cloud-zone-b, so rebuild the comparison balancer against the two same-zone names
docker rm -f cloud-lb >/dev/null 2>&1 || true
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
docker run -d --name cloud-lb --network cloudcap -p 127.0.0.1:18080:8080 -v /tmp/lb/same.conf:/etc/nginx/conf.d/default.conf:ro nginx:1.27-alpine >/dev/null
sleep 2
count same-zone-up
docker stop cloud-zone-a cloud-same >/dev/null
sleep 1
count same-zone-stopped
docker rm -f cloud-lb cloud-zone-a cloud-same >/dev/null 2>&1 || true
docker network rm cloudcap >/dev/null 2>&1 || true
run cloud-cleanup-ps docker ps -a --format '{{.Names}}'
ss -ltn | grep -E '18080|18081|18082' >"$OUT/cloud-listeners.txt" || echo 'none listening' >"$OUT/cloud-listeners.txt"

# refuse to publish anything that looks like a token
if grep -R -E 'ghp_|github_pat_|AKIA|BEGIN (RSA |OPENSSH )?PRIVATE' "$OUT"; then
  echo 'refusing to publish a capture that contains a secret-shaped string' >&2
  exit 1
fi
log "capture finished"
