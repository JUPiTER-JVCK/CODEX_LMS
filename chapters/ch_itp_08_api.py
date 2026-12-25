from lib import *
from itp import *

# Field Projects P08. Chapter file 43p-4-itp-08-api.gm. Files: labs/itp/p08-api (itpctl.py, smoke.py, index.html, events.jsonl).
# Labs: itpkit (a), itpwire, itptimeline (src/ws-9-itp-c.js). Facts: docs/itp-facts.md (Scripting API and automations), checked against API/*.swift.

PJ = 'p08-api'

blocks = [
    P('''[P07](#itp-tunnels) reached a host through a bastion. This project drives iTERMiNAL itself from a script.
    Some jobs are the same six clicks every morning: open three tabs in the right folders, start the tests, check that the local site still logs in, look at the result. Each step is easy. Doing them by hand, every day, without missing one, is not. iTERMiNAL can be driven by a script through a **local API**: newline-delimited JSON over a Unix socket on your own Mac. This project writes a small client for it from scratch, records what the app reports, and turns a manual browser check into a smoke test.
    The same API is also the most powerful door into your terminal. A program that can send it commands can type into your shells. So half of this project is about the locks: what they are, what each one stops, and which ones you leave closed.'''),
    about('the local API (Settings → Security → Enable local API, off by default)', 'iterminalctl', 'the event stream (subscribe)', 'host.exec with “Allow scripted commands” (off for every host)', 'the browser pane (browser.open, fill, click, wait, text, screenshot)'),
    P('This project needs the app. The local API socket, the event stream and the browser commands exist only in iTERMiNAL.'),
    danger('**Keep credentials out of repositories and logs.** Use a short-lived Client grant with only the commands this exercise needs. Revoke a grant immediately if its credential leaks.',
           '**Keep `host.exec` off,** except for the one lab host this project uses (`itp-web` from P07). It runs commands on a real machine with no terminal and nobody watching.',
           'Leave **Allow sending input to terminals** off unless the step you are on needs it: with it on, the API can type anything you could, including `sudo`.'),

    kit(PJ, 'A dependency-free Python client (<code>itpctl.py</code>), a browser smoke test that uses it (<code>smoke.py</code>), the page it tests (<code>index.html</code>), and a recorded event stream (<code>events.jsonl</code>).'),
    toolbox([
        ['Turn the API on', 'Settings → Security → Enable local API. Terminal input and browser control stay off until enabled separately', 'not applicable'],
        ['Send one command', '`iterminalctl ping`, `iterminalctl tab.list`', '`python3 itpctl.py ping`'],
        ['Type into a terminal', '`iterminalctl terminal.send text="make test" newline=true`', '`python3 itpctl.py terminal.send text=\'make test\\n\'`'],
        ['Watch what happens', '`iterminalctl subscribe events=session.command.finished`', '`python3 itpctl.py --events events.jsonl`'],
        ['Run a command on a host, no terminal', '`iterminalctl exec --timeout 10 itp-web uptime` (exit 124 timed out, 125 could not run)', '`ssh -o BatchMode=yes itp-web uptime`'],
        ['Drive the browser pane', '`browser.open`, `fill`, `click`, `wait`, `text`, `screenshot path=…`', 'a browser automation tool'],
    ]),

    H2('The door and its locks', 'locks'),
    ASCII('''
    your script                        iTERMiNAL (the same user, the same Mac)
    ┌────────────────┐  one JSON line  ┌────────────────────────────────────────────┐
    │ itpctl.py      │────────────────>│ api.sock (mode 0600, folder 0700)          │
    │ scoped grant   │<────────────────│ credential, expiry and command checks      │
    └────────────────┘  one JSON line  │ switches: terminal input, browser control  │
                                       │ per host: Allow scripted commands          │
                                       └────────────────────────────────────────────┘
    '''),
    TABLE(['Lock', 'What it stops'], [
        ['**Enable local API** is off until you turn it on', 'everything: there is no socket'],
        ['the socket is a file in `~/Library/Application Support/iTERMiNAL/` (folder 0700, socket 0600)', 'other users on the Mac, and anything on the network: a Unix socket has no port'],
        ['**Client grants**, in Settings → Security', 'up to 64 Keychain-backed credentials with command allowlists, optional Space scope (a Space is a workspace in iTERMiNAL) and a lifetime from 60 seconds to 30 days'],
        ['**Allow sending input to terminals**, **Allow controlling the browser pane**', 'extra gates for typing or browser automation. Both default off'],
        ['**Allow scripted commands**, per saved host', 'an additional opt-in for an explicitly authorised host'],
        ['**Allow full access with the shared token**', 'off by default. The shared token starts with help, ping and app.info'],
        ['**Write shared token file for older clients**', 'off by default. The legacy mirror is written as api.token with mode 0600 only if enabled'],
        ['**Emergency Stop**', 'closes active API connections and pauses Automations. The stop persists across launches'],
        ['Limits', '1,048,576 bytes per line, 32 active connections and a 150-second reply deadline. Connection 33 and timed-out requests disconnect silently'],
    ]),
    P("Client grants carry a UUID and a 32-byte base64 secret. A grant label is limited to 64 characters. The server verifies the credential and expiry before checking the command and applicable settings. The reply to a missing, invalid or expired credential is **Unauthorized: missing, invalid or expired credential.** A disallowed command receives **This credential cannot use that command.**"),
    P("A Space grant, limited to one workspace, can subscribe to 16 workspace-verifiable event types. Eight global commands, including connection.list, host.exec and data.open, are unavailable to Space grants. Subscribe only to events you need for the task."),
    P("The native iterminalctl supports --socket PATH, --client UUID, --keychain, --token-stdin, --token VALUE and --no-keychain-prompt. Prefer Keychain or stdin so the credential stays out of command history. The teaching helper supports --token-stdin and ITERMINAL_TOKEN."),
    WIDGET('itpwire'),

    H2('Message framing: lines, not messages', 'framing'),
    P('''A Unix socket is a stream of bytes, not a series of messages. [Python for Networking](#py-net/framing) is the home of that idea. One `recv()` can return half a line, or three and a half. The protocol puts each JSON object on its own line, so the client keeps a buffer, cuts complete lines off the front, and keeps the rest for the next read. The app does the same on its side and refuses a line longer than 1 MiB with one error before closing the connection: without a limit, a client that never sends a newline would make the app buffer forever.'''),

    H2('The event stream: what the app tells you', 'events'),
    P('''After `subscribe`, the connection also receives **events**, objects with `event` and `data` and no `id`. An unscoped credential can see up to 27 event types: sessions starting and exiting, tabs and panes, browser navigation, `http.sent`, `host.exec`, `automation.fired`, and `session.command.finished` with the exit status of each command. That last event comes from OSC 633, a terminal escape sequence that marks the start and end of a command. A client must therefore expect an event while it is waiting for a reply, which is why `itpctl.Client.read()` keeps a queue.'''),
    WIDGET('itptimeline', project=PJ),
    CALLOUT('gotcha', 'No zsh integration, no command events',
            '`session.command.finished` comes from shell integration marks (OSC 633) that iTERMiNAL’s **zsh** integration writes. Each A, C, D, E and P mark carries the same per-launch 128-bit nonce. In bash, fish or a shell with integration turned off, the event never arrives, and a script that waits for it waits forever. Give every wait a timeout.'),

    H2('`host.exec`: commands on a host, with nobody watching', 'exec'),
    P('''`host.exec` runs one command on a saved SSH host and returns its output and exit status, with no terminal at all. It is built to be hard to misuse: the host must have **Allow scripted commands** ticked by you (an imported host never has it); ssh runs with BatchMode and no tty, no stdin, no agent and no forwards; a command is at most 4,000 characters or 100 words; it times out after 30 seconds by default (1 to 120); each stream is cut at 200,000 characters; three can run at once; and **API activity** in Settings → Security records the last 500 outcomes across API commands, including time, client label, command and decision.'''),
    SH('iterminalctl exec --timeout 10 itp-web uptime; echo "exit $?"'),
    P('''Untick the host and run it again: you get *“itp-web doesn't allow scripted commands. Tick “Allow scripted commands” for it in Settings → Connections …”* and exit status 125. Make that refusal part of your report: it is evidence the lock works.'''),
    H2('Practice', 'practice'),
    EX('itp-api-ex1', 'Cut a stream into lines', 'py',
       'Write `feed(chunk)`: add the bytes to a buffer and return the complete lines (without the newline), keeping any partial line for the next call. Skip blank lines.',
       '''
       buf = b""

       def feed(chunk):
           global buf
           buf += chunk
           out = []
           while b"\\n" in buf:
               line, buf = buf.split(b"\\n", 1)
               if line.strip():
                   out.append(line)
           return out

       got = []
       for c in [b'{"id":"1","ok":tr', b'ue}\\n{"event":"tab.created"}\\n\\n{"id"', b':"2","ok":false}\\n']:
           got += feed(c)
       print(got)
       ''',
       starter='''
       buf = b""

       def feed(chunk):
           # a chunk can end in the middle of a line: keep that part in buf
           return chunk.split(b"\\n")

       got = []
       for c in [b'{"id":"1","ok":tr', b'ue}\\n{"event":"tab.created"}\\n\\n{"id"', b':"2","ok":false}\\n']:
           got += feed(c)
       print(got)
       ''',
       check='''
       assert got == [b'{"id":"1","ok":true}', b'{"event":"tab.created"}', b'{"id":"2","ok":false}'], "Got " + repr(got)
       assert buf == b"", "Nothing should be left over"
       ''',
       hints=['Split once at the first newline, keep the rest in `buf`, and loop while a newline remains.'],
       why='This is `Lines` in `itpctl.py`, and the same idea as the app’s RequestLineBuffer. Every line-based protocol over TCP or a Unix socket needs it.'),

    PROJECT('itp-api-pr', 'Make the terminal do the boring part', 'advanced', 120, ['Unix sockets', 'JSON lines', 'events', 'browser automation', 'least privilege', 'secrets handling'],
            H3('1. Question and scope'),
            P('''“Can a script set up my working tabs, run my checks and tell me the result, without weakening my Mac?” Scope: your own Mac, the lab page, and `itp-web` from P07 as the only host allowed scripted commands.'''),
            H3('2. Turn on the least you need'),
            P('''Enable the local API. Turn **off** Allow sending input to terminals and Allow controlling the browser pane for now. Create a scoped grant, pass it with `--token-stdin` or `ITERMINAL_TOKEN`, and treat `api.token` as the optional legacy mirror. Check the socket modes with `ls -la ~/Library/Application\\ Support/iTERMiNAL/`. If you enable the mirror, add `api.token` to your global gitignore before you write any code.'''),
            H3('3. Talk to it'),
            P('''Create a scoped grant, pass it with `--token-stdin` or `ITERMINAL_TOKEN`, then `python3 itpctl.py ping` and `tab.list`. Try `terminal.send` and record the refusal. Then turn terminal input on, send `echo hello from the API` with a newline, and turn it off again.'''),
            H3('4. Record a session'),
            P('''Pass the grant with `--token-stdin` or `ITERMINAL_TOKEN`, run `python3 itpctl.py --events mine.jsonl` in one tab, then work normally in another for five minutes: open a tab, run a failing command, close a pane. Stop the recorder and compare your events with the kit’s `events.jsonl`. Which events did you expect that never came?'''),
            H3('5. A smoke test'),
            P('''Serve the lab page (`python3 -m http.server --bind 127.0.0.1 8000` in the kit folder), allow only the required browser operations in the grant from step 2, pass that grant with `--token-stdin` or `ITERMINAL_TOKEN`, turn browser control on for the test, and run `python3 smoke.py`. Break the page on purpose (rename `#results`) and show that the test fails with a clear message.'''),
            H3('6. One host, scripted'),
            P('''Tick Allow scripted commands for `itp-web` only. Run `iterminalctl exec itp-web uptime` and a command that takes longer than its timeout (`sleep 20` with `--timeout 5`). Record the exit statuses (0, 124) and Settings → Security → API activity. Untick it and record the refusal (125).'''),
            H3('7. Report'),
            P('''Which switches you left on and why; the evidence for each lock (modes, refusals, exit codes); your smoke test’s pass and fail output; and a “could not check” line, for example whether a disconnected observer missed events. Finish by turning off whatever you do not use every day.''')),

    EX('itp-api-ex2', 'Ask the app what it offers', 'terminal',
       'Print the names of every event the app can send, one per line, using iterminalctl and `jq`.',
       "iterminalctl subscribe --raw | head -1 | jq -r '.result.available[]'",
       hints=['The reply to `subscribe` lists the events you subscribed to and every event that is available.', '`--raw` prints the JSON lines as they arrive; `head -1` keeps only the reply.'],
       why='Ask the program, not the documentation: the list in the reply is always the version you are running.'),

    CHECK('itp-api-check', 'Check your understanding',
          Q('Who can connect to `api.sock`?',
            [('Anything on your network', False), ('Programs running as your user on this Mac', True), ('Every user on the Mac', False), ('Only iterminalctl', False)],
            'A Unix socket has no port, and the file and its folder are readable only by you. A scoped grant is the next lock; `api.token` is the optional legacy mirror.'),
          Q('One `recv()` returned `{"id":"1","ok":tr`. What should the client do?',
            [('Report malformed JSON', False), ('Keep it and wait for the rest of the line', True), ('Close the connection', False), ('Add a closing brace', False)],
            'A stream has no message boundaries; only the newline ends a message.'),
          Q('A script waits for `session.command.finished` and hangs. The likeliest cause?',
            [('The token expired', False), ('The shell is not zsh with shell integration, so the event never comes', True), ('Events need a second socket', False), ('The line was over 1 MiB', False)],
            'The event comes from zsh integration marks. And every wait needs a timeout anyway.'),
          Q('`iterminalctl exec web1 uptime` exits 125. What happened?',
            [('uptime failed', False), ('It timed out', False), ('It could not run: for example, the host does not allow scripted commands', True), ('The token is wrong', False)],
            '124 is a timeout, 125 means the command could not run at all; otherwise you get the command’s own exit status.')),


    H2('See it for real', 'real'),
    SH('ls -la ~/Library/Application\\ Support/iTERMiNAL/ | grep -E "api\\.sock"'),
    SH('iterminalctl ping && iterminalctl app.info'),


    H2('Key terms and what comes next', 'next'),
    P('''To look HTTP APIs up again, which this is not, see [Web APIs](#apis); for scripts in general, [Shell Scripting in zsh](#scripting). Next: [P09: Get the data out of the page](#itp-extract) uses the browser and Extract to collect data politely.'''),]

terms = [
    ('Unix domain socket', 'a local socket that is a file: only processes on the same machine with permission on the file can connect'),
    ('newline-delimited JSON', 'one JSON object per line, so a stream can be cut into messages at each newline'),
    ('API token', 'a secret sent with each request to prove the client may use the API'),
    ('event stream', 'messages a server sends without being asked, after the client subscribes'),
    ('smoke test', 'a quick check that the most important path works at all'),
    ('BatchMode', 'an ssh option that never prompts: if a password or a host key decision is needed, it fails instead'),
]

CHAPTER = chapter('itp-api', 'P08: Make the Terminal Do the Boring Part',
                  'Drive iTERMiNAL from a dependency-free Python client over its local socket API, record its events, write a browser smoke test, and account for every lock that keeps the API safe',
                  'itp-tunnels', 120,
                  ['Explain each lock on the local API and what it does and does not stop',
                   'Write a client for a newline-delimited JSON protocol, including line framing and interleaved events',
                   'Record an event stream and react to it with timeouts',
                   'Automate a browser check through the API and make it fail clearly',
                   'Use host.exec on one lab host and read its exit statuses and refusals'],
                  blocks, terms, level='advanced', part='proj', file='43p-4-itp-08-api.gm', section=SECTION,
                  needs=['py-net', 'ssh', 'itp-tunnels'],
                  summary=[
                      'The local API is newline-delimited JSON over a Unix socket. This project needs the app: the socket, the events and the browser commands exist only there.',
                      'Locks stand in between: the API switch, the socket modes, a scoped grant, and the extra gates for terminal input, the browser and host.exec.',
                      'A stream has no message boundaries. The client keeps a buffer and cuts complete lines at each newline.',
                      'After subscribe, events can arrive while a client waits for a reply. Every wait needs a timeout.',
                      'host.exec runs with nobody watching. Leave it off except for the one lab host this project uses.',
                  ])
