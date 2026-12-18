#!/usr/bin/env python3
"""itpctl.py: a dependency-free client for iTERMiNAL's local API (newline-delimited JSON over a Unix socket).

    python3 itpctl.py ping
    python3 itpctl.py tab.list
    python3 itpctl.py terminal.send text='ls\n'
    python3 itpctl.py --events events.jsonl        # record every event until Ctrl-C

Pass a scoped credential via --token-stdin or ITERMINAL_TOKEN. api.token is a legacy fallback
only if its mirror has been enabled in the app. The shared token has discovery access by default.
Written for the CODEX_LMS Field Projects; checked against iTERMiNAL v7.2.7 (source at 61a8054).
"""
import argparse
from contextlib import closing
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
    """Read the optional legacy mirror, refusing credentials readable by other users."""
    with open(path, encoding='utf-8') as f:
        mode = os.fstat(f.fileno()).st_mode & 0o777
        if mode & 0o077:
            sys.exit('%s is mode %o; the mirror must be readable by its owner only' % (path, mode))
        return f.read().strip()


def credential(stdin=None):
    if stdin is not None:
        token = stdin.readline().strip()
    else:
        token = os.environ.get('ITERMINAL_TOKEN')
        if token is None:
            try:
                token = read_token()
            except FileNotFoundError:
                sys.exit('No credential. Provide a scoped grant via --token-stdin or ITERMINAL_TOKEN; the api.token mirror is opt-in.')
    if not token:
        sys.exit('The credential is empty.')
    return token


class Client:
    def __init__(self, path=SOCK, token=None):
        self.token = credential() if token is None else token
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.s.connect(path)
        except OSError:
            self.s.close()
            raise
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

    def close(self):
        self.s.close()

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


def record(path, token=None):
    delay = 1
    while True:
        try:
            with closing(Client(token=token)) as c, open(path, 'a', encoding='utf-8') as f:
                c.call('subscribe', events=['*'])
                delay = 1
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


def main():
    parser = argparse.ArgumentParser(description='Run one iTERMiNAL local API command or record events.')
    parser.add_argument('--token-stdin', action='store_true', help='read the credential from the first line of stdin')
    parser.add_argument('--events', metavar='FILE', help='record permitted events to this file')
    parser.add_argument('command', nargs='?')
    parser.add_argument('params', nargs='*', metavar='key=value')
    args = parser.parse_args()
    if args.events and args.command:
        parser.error('choose --events or a command')
    if not args.events and not args.command:
        parser.print_help()
        return
    token = credential(sys.stdin) if args.token_stdin else None
    if args.events:
        record(args.events, token)
    else:
        with closing(Client(token=token)) as client:
            print(json.dumps(client.call(args.command, **parse_params(args.params)), indent=1))


if __name__ == '__main__':
    main()
