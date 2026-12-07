#!/usr/bin/env python3
"""itpctl.py: a dependency-free client for iTERMiNAL's local API (newline-delimited JSON over a Unix socket).

    python3 itpctl.py ping
    python3 itpctl.py tab.list
    python3 itpctl.py terminal.send text='ls\n'
    python3 itpctl.py --events events.jsonl        # record every event until Ctrl-C

The token is read from the file the app writes (never put it in this script or in a repository).
Written for the CODEX_LMS Field Projects; checked against iTERMiNAL 6.2.3 (source at 1b734af).
"""
import json
import os
import socket
import sys
import time

SUPPORT = os.path.expanduser('~/Library/Application Support/iTERMiNAL')
SOCK = os.environ.get('ITERMINAL_SOCKET', os.path.join(SUPPORT, 'api.sock'))
TOKEN_FILE = os.path.join(SUPPORT, 'api.token')
MAX_LINE = 1 << 20          # the app refuses a request line longer than this, and closes the connection


class Lines:
    """Turns a stream of byte chunks into complete lines: a read can end in the middle of one."""
    def __init__(self):
        self.buf = b''

    def feed(self, chunk):
        self.buf += chunk
        out = []
        while b'\n' in self.buf:
            line, self.buf = self.buf.split(b'\n', 1)
            if line.strip():
                out.append(line)
        return out


def read_token(path=TOKEN_FILE):
    """The app writes the token file 0600. Refuse one that anybody else can read: it may have been copied or changed."""
    mode = os.stat(path).st_mode & 0o777
    if mode & 0o077:
        sys.exit('%s is mode %o; it should be 600 (chmod 600 it, or turn the API off and on again)' % (path, mode))
    return open(path).read().strip()


class Client:
    def __init__(self, path=SOCK, token=None):
        self.token = token or read_token()
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.connect(path)
        self.lines = Lines()
        self.next_id = 0
        self.pending = []        # messages read while waiting for another reply (events, mostly)

    def send(self, command, **params):
        self.next_id += 1
        rid = str(self.next_id)
        msg = json.dumps({'id': rid, 'token': self.token, 'command': command, 'params': params}).encode() + b'\n'
        if len(msg) - 1 > MAX_LINE:
            raise ValueError('request is over 1 MiB; the app would close the connection')
        self.s.sendall(msg)
        return rid

    def read(self):
        while not self.pending:
            chunk = self.s.recv(65536)
            if not chunk:
                raise ConnectionError('the app closed the connection')
            self.pending += [json.loads(l) for l in self.lines.feed(chunk)]
        return self.pending.pop(0)

    def call(self, command, **params):
        rid = self.send(command, **params)
        while True:
            m = self.read()
            if m.get('id') == rid:
                if not m.get('ok'):
                    raise RuntimeError(m.get('error'))
                return m.get('result')


def parse_params(words):
    out = {}
    for w in words:
        k, _, v = w.partition('=')
        try:
            out[k] = json.loads(v)
        except ValueError:
            out[k] = v.encode().decode('unicode_escape')
    return out


def record(path):
    delay = 1
    while True:
        try:
            c = Client()
            c.call('subscribe', events=['*'])
            delay = 1
            with open(path, 'a') as f:
                while True:
                    m = c.read()
                    if 'event' in m:
                        m['received'] = time.time()
                        f.write(json.dumps(m) + '\n')
                        f.flush()
        except (ConnectionError, FileNotFoundError, ConnectionRefusedError) as e:
            print('disconnected (%s); trying again in %d s' % (e, delay), file=sys.stderr)
            time.sleep(delay)
            delay = min(delay * 2, 30)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--events':
        record(sys.argv[2])
    elif len(sys.argv) > 1:
        print(json.dumps(Client().call(sys.argv[1], **parse_params(sys.argv[2:])), indent=1))
    else:
        print(__doc__)
