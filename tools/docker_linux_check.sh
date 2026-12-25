#!/bin/bash
# Temporary check of the Containers chapter Docker steps on a Linux runner.
# Not part of the book. Do not merge this file.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG="${DOCKER_CHECK_LOG:-/tmp/docker-linux-check.log}"
exec > >(tee "$LOG") 2>&1
trap 'wait' EXIT

fail=0
note() { printf '\n===== %s =====\n' "$1"; }
run() {
  printf '\n$ %s\n' "$*"
  "$@"
  local st=$?
  printf '[exit %s]\n' "$st"
  return 0
}

note "runner"
run docker version
run docker compose version
run uname -a

note "labapi, server still bound to 127.0.0.1 as printed in Server Basics"
LABAPI=/tmp/labapi-printed
rm -rf "$LABAPI"
mkdir -p "$LABAPI"
python3 - "$ROOT" "$LABAPI" <<'PY'
import pathlib, sys
root, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
text = (root / "chapters/ch_1_servers.py").read_text()
start = text.index("API_SERVER = '''") + len("API_SERVER = '''")
end = text.index("'''", start)
(dest / "api_server.py").write_text(text[start:end])
PY
cat > "$LABAPI/Dockerfile" <<'EOF'
FROM python:3.13-slim
RUN useradd --create-home app
WORKDIR /app
COPY api_server.py .
USER app
ENV HOST=0.0.0.0 PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)" || exit 1
CMD ["python", "api_server.py"]
EOF
( cd "$LABAPI" && docker build -t labapi:printed . )
docker rm -f labapi-printed >/dev/null 2>&1 || true
run docker run -d --name labapi-printed -p 127.0.0.1:18080:8080 labapi:printed
sleep 2
printf '\n$ curl -sS -m 5 http://127.0.0.1:18080/health\n'
curl -sS -m 5 http://127.0.0.1:18080/health || true
printf '\n'
run docker logs labapi-printed
run docker rm -f labapi-printed

note "labapi, after the bind-address change the chapter asks for"
LABAPI=/tmp/labapi
rm -rf "$LABAPI"
mkdir -p "$LABAPI"
python3 - "$ROOT" "$LABAPI" <<'PY'
import pathlib, sys
root, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
text = (root / "chapters/ch_1_servers.py").read_text()
start = text.index("API_SERVER = '''") + len("API_SERVER = '''")
end = text.index("'''", start)
src = text[start:end]
old = '    server = ThreadingHTTPServer(("127.0.0.1", 8080), Handler)\n    print("labapi listening on http://127.0.0.1:8080", flush=True)'
new = '    host = os.environ.get("HOST", "127.0.0.1")\n    port = int(os.environ.get("PORT", 8080))\n    server = ThreadingHTTPServer((host, port), Handler)\n    print(f"labapi listening on http://{host}:{port}", flush=True)'
if old not in src:
    raise SystemExit('bind lines not found')
if 'import os\n' not in src:
    src = src.replace('import json\n', 'import json\nimport os\n', 1)
(dest / "api_server.py").write_text(src.replace(old, new, 1))
PY
cp /tmp/labapi-printed/Dockerfile "$LABAPI/Dockerfile"
cd "$LABAPI"
run docker build -t labapi:1.0 .
run docker run -d --name labapi -p 127.0.0.1:8080:8080 labapi:1.0
run docker ps
sleep 2
printf '\n$ curl -s http://127.0.0.1:8080/health\n'
curl -s http://127.0.0.1:8080/health || true
printf '\n'
printf '\n$ timeout 4 docker logs -f labapi\n'
timeout 4 docker logs -f labapi || true
printf '[logs -f stopped by timeout, as a follow cannot end by itself]\n'
run docker stop labapi
run docker rm labapi

note "hello:1 build and start, from labs/containers/hello"
cd "$ROOT/labs/containers/hello"
run docker build -t hello:1 .
run docker run -d --name hello -p 127.0.0.1:8080:8080 hello:1
sleep 2
printf '\n$ curl -s http://127.0.0.1:8080/\n'
curl -s http://127.0.0.1:8080/ || true
printf '\n'
run docker history hello:1

note "compose needs port 8080, so stop and remove hello first, as the chapter says"
run docker stop hello
run docker rm hello

note "compose, from labs/containers"
cd "$ROOT/labs/containers"
run openssl rand -hex 16
openssl rand -hex 16 > db_password.txt
run docker compose up -d --wait
printf '\n$ curl -s localhost:8080\n'
curl -s localhost:8080 || true
printf '\n'
run docker compose down
run docker compose up -d --wait
printf '\n$ curl -s localhost:8080\n'
curl -s localhost:8080 || true
printf '\n'
run docker compose down

note "graceful stop of hello; the chapter transcript stops hello after the compose section"
cd "$ROOT/labs/containers/hello"
run docker run -d --name hello -p 127.0.0.1:8080:8080 hello:1
sleep 2
printf '\n$ curl -w ... localhost:8080/slow &\n'
curl -w '%{http_code} after %{time_total}s\n' localhost:8080/slow &
sleep 0.4
run docker stop -t 10 hello
run docker logs hello
wait || true
run docker rm hello

note "see it for real"
run docker run --rm -d --name web -p 127.0.0.1:8080:80 nginx
sleep 2
printf '\n$ curl -sI http://localhost:8080 | head -3\n'
curl -sI http://localhost:8080 | head -3 || true
run docker ps
printf '\n$ docker exec web nginx -v\n'
docker exec web nginx -v || true
run docker history hello:1
printf '\n$ docker run --rm -i --entrypoint sh hello:1   # chapter shows -it; this runner has no terminal\n'
docker run --rm -i --entrypoint sh hello:1 <<'EOF'
ls -l /app
id
EOF
printf '\n$ docker run --rm -it --entrypoint sh hello:1\n'
docker run --rm -it --entrypoint sh hello:1 </dev/null || true
run docker inspect -f '{{.State.OOMKilled}} {{.State.ExitCode}}' web
run docker stats --no-stream
run docker stop web

note "done"
printf 'log written\n'
exit 0
