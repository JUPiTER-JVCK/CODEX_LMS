"""Two checkouts can test at the same time: every browser test takes its port from CODEX_PORT and stops if the server on that port
serves another book than its own checkout.

usage: python3 test/port.py        (starts its own servers)
"""
import functools, glob, http.server, os, re, shutil, subprocess, sys, tempfile, threading

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(HERE), 'dist')
problems = []


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok:
        problems.append(text)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(folder):
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=folder))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def ask(port, code='import served; print(served.ORIGIN, served.BASE)'):
    env = {k: v for k, v in os.environ.items() if k != 'CODEX_PORT'} | ({'CODEX_PORT': str(port)} if port else {})
    r = subprocess.run([sys.executable, '-c', code], cwd=HERE, env=env, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


wired = [os.path.basename(p) for p in glob.glob(os.path.join(HERE, '*.py')) if os.path.basename(p) not in ('served.py', 'port.py')
         and re.search(r'(localhost|127\.0\.0\.1):8765', open(p, encoding='utf-8').read())]
expect(not wired, f'no test has a port of the book written into it {sorted(wired)}')
mine = serve(DIST)
code, said = ask(mine.server_port)
expect(code == 0 and f'http://localhost:{mine.server_port}/index.html#' in said, f'CODEX_PORT names the port, and the own book is accepted {said if code else ""}')
_, said = ask(None)
expect('8765' in said, 'without it the port is 8765')
with tempfile.TemporaryDirectory() as tmp:
    for name in ('toc.json', 'index.html'):
        shutil.copy(os.path.join(DIST, name), tmp)
    for name in ('toc.json', 'index.html'):
        with open(os.path.join(tmp, name), encoding='utf-8') as f:
            text = f.read()
        with open(os.path.join(tmp, name), 'w', encoding='utf-8') as f:
            f.write(text.replace('Welcome', 'Willkommen', 1))
        other = serve(tmp)
        code, said = ask(other.server_port)
        expect(code != 0 and name in said and str(other.server_port) in said, f'a server with another {name} is refused')
        with open(os.path.join(tmp, name), 'w', encoding='utf-8') as f:
            f.write(text)
        other.shutdown()
silent = serve(DIST)
silent.shutdown()
silent.server_close()
code, said = ask(silent.server_port)
expect(code != 0 and 'http.server' in said and 'Traceback' not in said, 'without a server the test says how to start one')
print('problems:', len(problems))
sys.exit(1 if problems else 0)
